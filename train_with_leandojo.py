import argparse
import yaml
import numpy as np
from pathlib import Path
from tqdm import tqdm
import torch

from axiom_zero import AlphaZeroAgent, VerificationEnvironment, PythonParser, LeanGenerator
from axiom_zero.verifier.leandojo_verifier import LeanDojoVerifier, LeanDojoDataLoader, LEANDOJO_AVAILABLE
from axiom_zero.parser.ir import IntermediateRepresentation

class LeanDojoTrainer:
    
    def __init__(self, config: dict):
        self.config = config
        
        if not LEANDOJO_AVAILABLE:
            raise RuntimeError("LeanDojo not available. Run: pip install lean-dojo")
        
        self.state_dim = config.get("state_dim", 256)
        self.action_dim = config.get("action_dim", 50)
        
        self.agent = AlphaZeroAgent(
            state_dim=self.state_dim,
            action_dim=self.action_dim,
            hidden_dim=config.get("hidden_dim", 256),
            num_residual_blocks=config.get("num_residual_blocks", 10),
            num_simulations=config.get("num_simulations", 800),
            c_puct=config.get("c_puct", 1.4),
            learning_rate=config.get("learning_rate", 0.001),
            batch_size=config.get("batch_size", 256)
        )
        
        self.verifier = LeanDojoVerifier(
            repo_path=config.get("lean_repo_path"),
            timeout=config.get("verification_timeout", 30)
        )
        
        self.env = VerificationEnvironment(
            max_steps=config.get("max_steps", 50),
            use_mock_verifier=False,
            state_dim=self.state_dim
        )
        
        self.env.verifier = self.verifier
        
        self.data_loader = LeanDojoDataLoader(
            repo_path=config.get("lean_repo_path")
        )
        
        self.num_episodes = config.get("num_episodes", 1000)
        self.training_iterations = config.get("training_iterations", 10)
        self.checkpoint_frequency = config.get("checkpoint_frequency", 100)
        self.checkpoint_dir = Path(config.get("checkpoint_dir", "checkpoints_leandojo"))
        self.checkpoint_dir.mkdir(exist_ok=True)
        
        self.use_curriculum = config.get("use_curriculum", True)
        
        self.episode_rewards = []
        self.episode_lengths = []
        self.success_rate = []
        
        self.training_dataset = []
    
    def load_training_data(self):
        print("\n" + "=" * 60)
        print("LOADING MATHLIB4 TRAINING DATA")
        print("=" * 60)
        
        max_examples = self.config.get("max_training_examples", 1000)
        self.training_dataset = self.data_loader.create_training_examples(max_examples)
        
        print(f"Loaded {len(self.training_dataset)} theorem examples")
        
        if self.use_curriculum:
            self.training_dataset.sort(key=lambda x: len(x[1]))
            print("Sorted by difficulty (curriculum learning)")
        
        return len(self.training_dataset) > 0
    
    def train(self):
        print("=" * 60)
        print("AXIOM ZERO - LEANDOJO TRAINING")
        print("=" * 60)
        print(f"Episodes: {self.num_episodes}")
        print(f"State Dim: {self.state_dim}, Action Dim: {self.action_dim}")
        print(f"Using real Lean 4 verification via LeanDojo")
        print("=" * 60)
        
        if not self.load_training_data():
            print("\n⚠ Warning: No training data loaded. Using default goals.")
        
        for episode in tqdm(range(self.num_episodes), desc="Training Episodes"):
            if self.training_dataset and episode < len(self.training_dataset):
                theorem_statement, tactics, _ = self.training_dataset[episode]
                self.env.goal = theorem_statement
                print(f"\n[Episode {episode}] Goal: {theorem_statement[:100]}")
            
            episode_reward, episode_length, success = self._run_episode(episode)
            
            self.episode_rewards.append(episode_reward)
            self.episode_lengths.append(episode_length)
            self.success_rate.append(1.0 if success else 0.0)
            
            if (episode + 1) % 10 == 0:
                losses = self.agent.train(num_iterations=self.training_iterations)
                
                if (episode + 1) % 50 == 0:
                    avg_reward = np.mean(self.episode_rewards[-50:])
                    avg_length = np.mean(self.episode_lengths[-50:])
                    avg_success = np.mean(self.success_rate[-50:])
                    
                    print(f"\n[Episode {episode + 1}]")
                    print(f"  Avg Reward: {avg_reward:.3f}")
                    print(f"  Avg Length: {avg_length:.1f}")
                    print(f"  Success Rate: {avg_success:.2%}")
                    print(f"  Total Loss: {losses['total_loss']:.4f}")
            
            if (episode + 1) % self.checkpoint_frequency == 0:
                checkpoint_path = self.checkpoint_dir / f"agent_episode_{episode + 1}.pt"
                self.agent.save_checkpoint(str(checkpoint_path))
                print(f"\nCheckpoint saved: {checkpoint_path}")
        
        final_checkpoint = self.checkpoint_dir / "agent_final.pt"
        self.agent.save_checkpoint(str(final_checkpoint))
        
        print("\n" + "=" * 60)
        print("TRAINING COMPLETE")
        print(f"Final checkpoint: {final_checkpoint}")
        print("=" * 60)
        
        self._print_summary()
    
    def _run_episode(self, episode_num: int) -> tuple:
        state, info = self.env.reset()
        episode_reward = 0.0
        episode_length = 0
        done = False
        
        temperature = max(0.1, 1.0 - episode_num / (self.num_episodes * 0.7))
        
        while not done:
            action, action_probs = self.agent.select_action(
                state, self.env, temperature=temperature
            )
            
            next_state, reward, done, truncated, info = self.env.step(action)
            
            value = reward
            if not done and not truncated:
                _, future_value = self.agent.evaluate(next_state)
                value = reward + 0.99 * future_value
            
            action_probs_array = np.zeros(self.action_dim)
            if action < self.action_dim:
                action_probs_array[action] = 1.0
            
            self.agent.store_game_data(state, action_probs_array, value)
            
            state = next_state
            episode_reward += reward
            episode_length += 1
            
            if truncated:
                break
        
        success = info.get("is_complete", False)
        
        return episode_reward, episode_length, success
    
    def _print_summary(self):
        print("\n" + "=" * 60)
        print("TRAINING SUMMARY")
        print("=" * 60)
        
        if self.episode_rewards:
            print(f"Total Episodes: {len(self.episode_rewards)}")
            print(f"Average Reward: {np.mean(self.episode_rewards):.3f}")
            print(f"Max Reward: {np.max(self.episode_rewards):.3f}")
            print(f"Average Episode Length: {np.mean(self.episode_lengths):.1f}")
            print(f"Overall Success Rate: {np.mean(self.success_rate):.2%}")
            
            recent_success = np.mean(self.success_rate[-100:]) if len(self.success_rate) >= 100 else np.mean(self.success_rate)
            print(f"Recent Success Rate (last 100): {recent_success:.2%}")
        
        print("=" * 60)

def load_config(config_path: str) -> dict:
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def main():
    parser = argparse.ArgumentParser(description="Train Axiom Zero with LeanDojo")
    parser.add_argument("--config", type=str, default="configs/leandojo.yaml",
                        help="Path to config file")
    parser.add_argument("--episodes", type=int, default=None,
                        help="Override number of training episodes")
    parser.add_argument("--checkpoint-dir", type=str, default=None,
                        help="Override checkpoint directory")
    parser.add_argument("--lean-repo", type=str, default=None,
                        help="Path to Lean repository")
    
    args = parser.parse_args()
    
    if Path(args.config).exists():
        config = load_config(args.config)
    else:
        print(f"Config file not found: {args.config}")
        print("Using default LeanDojo configuration...")
        config = {
            "state_dim": 256,
            "action_dim": 50,
            "hidden_dim": 256,
            "num_residual_blocks": 10,
            "num_simulations": 800,
            "c_puct": 1.4,
            "learning_rate": 0.001,
            "batch_size": 256,
            "num_episodes": 1000,
            "training_iterations": 10,
            "max_steps": 50,
            "checkpoint_frequency": 100,
            "checkpoint_dir": "checkpoints_leandojo",
            "lean_repo_path": None,
            "verification_timeout": 30,
            "max_training_examples": 1000,
            "use_curriculum": True
        }
    
    if args.episodes is not None:
        config["num_episodes"] = args.episodes
    
    if args.checkpoint_dir is not None:
        config["checkpoint_dir"] = args.checkpoint_dir
    
    if args.lean_repo is not None:
        config["lean_repo_path"] = args.lean_repo
    
    trainer = LeanDojoTrainer(config)
    trainer.train()

if __name__ == "__main__":
    main()
