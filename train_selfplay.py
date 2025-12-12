import argparse
import yaml
import numpy as np
from pathlib import Path
from tqdm import tqdm
import json

from axiom_zero.agent.proof_agent import ProofAgent
from axiom_zero.datasets.leandojo_dataset import LeanDojoDataset
from axiom_zero.datasets.minif2f_dataset import MiniF2FDataset
from axiom_zero.verifier.leandojo_verifier import LeanDojoVerifier, LEANDOJO_AVAILABLE

class SelfPlayTrainer:
    """
    Self-play training loop (AlphaZero-style)
    Matches the exact architecture specified by user
    """
    
    def __init__(self, config: dict):
        self.config = config
        
        print("=" * 60)
        print("AXIOM ZERO - SELF-PLAY TRAINING")
        print("=" * 60)
        
        self.agent = ProofAgent(
            state_dim=config.get("state_dim", 256),
            action_dim=config.get("action_dim", 100),
            hidden_dim=config.get("hidden_dim", 512),
            num_residual_blocks=config.get("num_residual_blocks", 20),
            num_simulations=config.get("num_simulations", 800),
            c_puct=config.get("c_puct", 1.4),
            learning_rate=config.get("learning_rate", 0.001),
            batch_size=config.get("batch_size", 256)
        )
        
        if LEANDOJO_AVAILABLE:
            self.lean_compiler = LeanDojoVerifier(timeout=config.get("verification_timeout", 30))
            print("✓ Using LeanDojo verifier")
        else:
            from axiom_zero.verifier.lean_verifier import MockLeanVerifier
            self.lean_compiler = MockLeanVerifier()
            print("⚠ Using mock verifier (LeanDojo not available)")
        
        self.dataset = self._load_dataset(config)
        
        self.num_iterations = config.get("num_iterations", 1000)
        self.proofs_per_iteration = config.get("proofs_per_iteration", 100)
        self.training_batches = config.get("training_batches", 10)
        
        self.checkpoint_dir = Path(config.get("checkpoint_dir", "checkpoints_selfplay"))
        self.checkpoint_dir.mkdir(exist_ok=True)
        
        self.checkpoint_frequency = config.get("checkpoint_frequency", 100)
        
        self.stats = {
            "iteration": [],
            "success_rate": [],
            "avg_proof_length": [],
            "loss_policy": [],
            "loss_value": []
        }
    
    def _load_dataset(self, config: dict) -> LeanDojoDataset:
        """Load dataset (primary: LeanDojo, backup: miniF2F)"""
        
        dataset_type = config.get("dataset", "leandojo")
        
        if dataset_type == "leandojo" and LEANDOJO_AVAILABLE:
            print("\nLoading LeanDojo dataset (150K+ theorems)...")
            dataset = LeanDojoDataset(
                repo_path=config.get("lean_repo_path"),
                max_theorems=config.get("max_theorems", 150000)
            )
            dataset.load()
            
            stats = dataset.get_statistics()
            print(f"✓ Dataset loaded: {stats['total_theorems']} theorems")
            print(f"  Completion rate: {stats['completion_rate']:.1%}")
            print(f"  Difficulty distribution: {stats['difficulty_distribution']}")
            
            return dataset
        
        else:
            print("\nLoading miniF2F dataset (backup)...")
            dataset = MiniF2FDataset()
            dataset.load()
            print(f"✓ Dataset loaded: {len(dataset)} problems")
            return dataset
    
    def train(self):
        """
        Self-play training loop (exactly as specified)
        
        for iteration in range(1000):
            # Generate games (proof attempts)
            for theorem in dataset:
                trajectory = agent.search_proof(theorem)
                if trajectory.success:
                    replay_buffer.add(trajectory)
            
            # Train networks
            for batch in replay_buffer:
                loss_policy = cross_entropy(policy, batch.actions)
                loss_value = mse(value, batch.rewards)
                update_networks(loss_policy + loss_value)
        """
        
        print("\n" + "=" * 60)
        print("STARTING SELF-PLAY TRAINING")
        print("=" * 60)
        print(f"Iterations: {self.num_iterations}")
        print(f"Proofs per iteration: {self.proofs_per_iteration}")
        print(f"Dataset size: {len(self.dataset)}")
        print("=" * 60 + "\n")
        
        for iteration in range(self.num_iterations):
            print(f"\n{'='*60}")
            print(f"ITERATION {iteration + 1}/{self.num_iterations}")
            print(f"{'='*60}")
            
            successful_trajectories = 0
            total_proof_steps = []
            
            temperature = max(0.1, 1.0 - iteration / (self.num_iterations * 0.75))
            
            theorem_indices = np.random.choice(
                len(self.dataset),
                size=min(self.proofs_per_iteration, len(self.dataset)),
                replace=False
            )
            
            for idx in tqdm(theorem_indices, desc="Generating proof attempts"):
                theorem = self.dataset[idx]
                
                initial_state = self.dataset.to_proof_state(theorem)
                
                trajectory = self.agent.search_proof(
                    initial_state,
                    self.lean_compiler,
                    max_steps=self.config.get("max_steps", 50),
                    temperature=temperature
                )
                
                if trajectory.success:
                    self.agent.replay_buffer.add_trajectory(trajectory)
                    successful_trajectories += 1
                    total_proof_steps.append(len(trajectory.states))
                else:
                    self.agent.replay_buffer.add_trajectory(trajectory)
            
            success_rate = successful_trajectories / self.proofs_per_iteration
            avg_steps = np.mean(total_proof_steps) if total_proof_steps else 0
            
            print(f"\nProof Generation Results:")
            print(f"  Success rate: {success_rate:.2%} ({successful_trajectories}/{self.proofs_per_iteration})")
            print(f"  Avg proof length: {avg_steps:.1f} steps")
            print(f"  Replay buffer size: {len(self.agent.replay_buffer)}")
            
            print(f"\nTraining networks...")
            losses = self.agent.train(num_iterations=self.training_batches)
            
            print(f"  Policy loss: {losses['policy_loss']:.4f}")
            print(f"  Value loss: {losses['value_loss']:.4f}")
            print(f"  Total loss: {losses['total_loss']:.4f}")
            
            self.stats["iteration"].append(iteration + 1)
            self.stats["success_rate"].append(success_rate)
            self.stats["avg_proof_length"].append(avg_steps)
            self.stats["loss_policy"].append(losses['policy_loss'])
            self.stats["loss_value"].append(losses['value_loss'])
            
            if (iteration + 1) % self.checkpoint_frequency == 0:
                self._save_checkpoint(iteration + 1)
            
            if (iteration + 1) % 10 == 0:
                self._print_progress()
        
        self._save_checkpoint("final")
        self._save_statistics()
        
        print("\n" + "=" * 60)
        print("SELF-PLAY TRAINING COMPLETE")
        print("=" * 60)
        self._print_final_summary()
    
    def _save_checkpoint(self, iteration):
        """Save agent checkpoint"""
        checkpoint_path = self.checkpoint_dir / f"agent_iter_{iteration}.pt"
        self.agent.save_checkpoint(str(checkpoint_path))
        print(f"\n✓ Checkpoint saved: {checkpoint_path}")
    
    def _save_statistics(self):
        """Save training statistics"""
        stats_path = self.checkpoint_dir / "training_stats.json"
        with open(stats_path, 'w') as f:
            json.dump(self.stats, f, indent=2)
        print(f"✓ Statistics saved: {stats_path}")
    
    def _print_progress(self):
        """Print training progress"""
        if len(self.stats["success_rate"]) >= 10:
            recent_success = np.mean(self.stats["success_rate"][-10:])
            recent_loss = np.mean(self.stats["loss_policy"][-10:])
            
            print(f"\n{'='*60}")
            print(f"PROGRESS (Last 10 iterations)")
            print(f"{'='*60}")
            print(f"  Success rate: {recent_success:.2%}")
            print(f"  Avg policy loss: {recent_loss:.4f}")
            print(f"{'='*60}")
    
    def _print_final_summary(self):
        """Print final training summary"""
        print("\nTRAINING SUMMARY:")
        print(f"  Total iterations: {len(self.stats['iteration'])}")
        print(f"  Final success rate: {self.stats['success_rate'][-1]:.2%}")
        print(f"  Best success rate: {max(self.stats['success_rate']):.2%}")
        print(f"  Avg proof length: {self.stats['avg_proof_length'][-1]:.1f}")
        print(f"  Total proofs attempted: {self.agent.total_proofs_attempted}")
        print(f"  Successful proofs: {self.agent.successful_proofs}")
        print(f"  Overall success rate: {self.agent.successful_proofs / max(1, self.agent.total_proofs_attempted):.2%}")

def load_config(config_path: str) -> dict:
    """Load configuration from YAML file"""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def main():
    parser = argparse.ArgumentParser(description="Self-play training for Axiom Zero")
    parser.add_argument("--config", type=str, default="configs/selfplay.yaml",
                        help="Path to config file")
    parser.add_argument("--iterations", type=int, default=None,
                        help="Override number of iterations")
    parser.add_argument("--dataset", type=str, choices=["leandojo", "minif2f"], default=None,
                        help="Override dataset choice")
    
    args = parser.parse_args()
    
    if Path(args.config).exists():
        config = load_config(args.config)
    else:
        print(f"Config file not found: {args.config}")
        print("Using default configuration...")
        config = {
            "state_dim": 256,
            "action_dim": 100,
            "hidden_dim": 512,
            "num_residual_blocks": 20,
            "num_simulations": 800,
            "c_puct": 1.4,
            "learning_rate": 0.001,
            "batch_size": 256,
            "num_iterations": 1000,
            "proofs_per_iteration": 100,
            "training_batches": 10,
            "max_steps": 50,
            "checkpoint_frequency": 100,
            "checkpoint_dir": "checkpoints_selfplay",
            "dataset": "leandojo",
            "lean_repo_path": None,
            "max_theorems": 150000,
            "verification_timeout": 30
        }
    
    if args.iterations is not None:
        config["num_iterations"] = args.iterations
    
    if args.dataset is not None:
        config["dataset"] = args.dataset
    
    trainer = SelfPlayTrainer(config)
    trainer.train()

if __name__ == "__main__":
    main()
