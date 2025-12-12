import unittest
import numpy as np
from axiom_zero.agent.alphazero_agent import AlphaZeroAgent, ReplayBuffer
from axiom_zero.agent.mcts import MCTS, MCTSNode
from axiom_zero.environment.verification_env import VerificationEnvironment

class TestAlphaZeroAgent(unittest.TestCase):
    
    def setUp(self):
        self.state_dim = 64
        self.action_dim = 20
        self.agent = AlphaZeroAgent(
            state_dim=self.state_dim,
            action_dim=self.action_dim,
            hidden_dim=64,
            num_residual_blocks=2,
            num_simulations=50
        )
    
    def test_agent_initialization(self):
        self.assertEqual(self.agent.state_dim, self.state_dim)
        self.assertEqual(self.agent.action_dim, self.action_dim)
        self.assertIsNotNone(self.agent.network)
        self.assertIsNotNone(self.agent.mcts)
    
    def test_network_forward_pass(self):
        state = np.random.randn(self.state_dim).astype(np.float32)
        policy_logits, value = self.agent.network.predict(state)
        
        self.assertEqual(len(policy_logits), self.action_dim)
        self.assertIsInstance(value, float)
        self.assertGreaterEqual(value, -1.0)
        self.assertLessEqual(value, 1.0)
    
    def test_replay_buffer(self):
        buffer = ReplayBuffer(capacity=100)
        
        for i in range(50):
            state = np.random.randn(self.state_dim)
            policy = np.random.rand(self.action_dim)
            policy = policy / policy.sum()
            value = np.random.uniform(-1, 1)
            
            buffer.add(state, policy, value)
        
        self.assertEqual(len(buffer), 50)
        
        states, policies, values = buffer.sample(10)
        self.assertEqual(states.shape[0], 10)
        self.assertEqual(policies.shape[0], 10)
        self.assertEqual(values.shape[0], 10)
    
    def test_agent_training(self):
        for i in range(20):
            state = np.random.randn(self.state_dim)
            policy = np.random.rand(self.action_dim)
            policy = policy / policy.sum()
            value = np.random.uniform(-1, 1)
            
            self.agent.store_game_data(state, policy, value)
        
        losses = self.agent.train(num_iterations=2)
        
        self.assertIn("total_loss", losses)
        self.assertIn("policy_loss", losses)
        self.assertIn("value_loss", losses)
        self.assertGreaterEqual(losses["total_loss"], 0)

class TestMCTS(unittest.TestCase):
    
    def test_mcts_node_creation(self):
        state = {"goal": "test", "hypotheses": []}
        node = MCTSNode(state=state)
        
        self.assertEqual(node.state, state)
        self.assertEqual(node.visit_count, 0)
        self.assertEqual(node.value_sum, 0.0)
        self.assertIsNone(node.parent)
    
    def test_mcts_node_value(self):
        node = MCTSNode(state={})
        self.assertEqual(node.value, 0.0)
        
        node.visit_count = 10
        node.value_sum = 5.0
        self.assertEqual(node.value, 0.5)

if __name__ == "__main__":
    unittest.main()
