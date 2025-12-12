import unittest
import numpy as np
from axiom_zero.environment.verification_env import VerificationEnvironment
from axiom_zero.environment.proof_state import ProofStateEncoder, ProofGoalAnalyzer

class TestVerificationEnvironment(unittest.TestCase):
    
    def setUp(self):
        self.env = VerificationEnvironment(
            max_steps=20,
            use_mock_verifier=True,
            state_dim=64
        )
    
    def test_environment_reset(self):
        state, info = self.env.reset()
        
        self.assertEqual(state.shape[0], 64)
        self.assertIn("step_count", info)
        self.assertEqual(info["step_count"], 0)
    
    def test_environment_step(self):
        state, info = self.env.reset()
        
        action = 0
        next_state, reward, done, truncated, info = self.env.step(action)
        
        self.assertEqual(next_state.shape[0], 64)
        self.assertIsInstance(reward, (int, float))
        self.assertIsInstance(done, bool)
        self.assertIsInstance(truncated, bool)
        self.assertEqual(info["step_count"], 1)
    
    def test_legal_actions(self):
        state, _ = self.env.reset()
        legal_actions = self.env.get_legal_actions(state)
        
        self.assertIsInstance(legal_actions, list)
        self.assertGreater(len(legal_actions), 0)
    
    def test_episode_completion(self):
        state, _ = self.env.reset()
        
        total_reward = 0
        done = False
        steps = 0
        max_steps = 20
        
        while not done and steps < max_steps:
            action = np.random.choice(self.env.get_legal_actions(state))
            state, reward, done, truncated, info = self.env.step(action)
            total_reward += reward
            steps += 1
            
            if truncated:
                break
        
        self.assertGreater(steps, 0)
        self.assertLessEqual(steps, max_steps)

class TestProofStateEncoder(unittest.TestCase):
    
    def setUp(self):
        self.encoder = ProofStateEncoder(embedding_dim=128)
    
    def test_encode_state(self):
        proof_state = {
            "goal": "∀ (n : ℕ), n + 0 = n",
            "hypotheses": ["h1 : assumption"],
            "tactics_applied": [],
            "is_complete": False
        }
        
        state_vector = self.encoder.encode(proof_state)
        
        self.assertEqual(state_vector.shape[0], 128)
        self.assertTrue(np.all(np.isfinite(state_vector)))

class TestProofGoalAnalyzer(unittest.TestCase):
    
    def test_classify_equality_goal(self):
        goal = "∀ (n : ℕ), n + 0 = n"
        goal_type = ProofGoalAnalyzer.classify_goal(goal)
        self.assertEqual(goal_type, "equality")
    
    def test_classify_arithmetic_goal(self):
        goal = "∀ (a b : ℕ), a + b = b + a"
        goal_type = ProofGoalAnalyzer.classify_goal(goal)
        self.assertIn(goal_type, ["arithmetic", "equality"])
    
    def test_classify_implication_goal(self):
        goal = "A → B"
        goal_type = ProofGoalAnalyzer.classify_goal(goal)
        self.assertEqual(goal_type, "implication")
    
    def test_compute_difficulty(self):
        simple_goal = "n = n"
        complex_goal = "∀ (x : ℕ), ∃ (y : ℕ), x + y = 10 ∧ y > 0"
        
        simple_difficulty = ProofGoalAnalyzer.compute_goal_difficulty(simple_goal, ["h1", "h2"])
        complex_difficulty = ProofGoalAnalyzer.compute_goal_difficulty(complex_goal, [])
        
        self.assertGreater(complex_difficulty, simple_difficulty)

if __name__ == "__main__":
    unittest.main()
