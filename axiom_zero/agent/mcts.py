import math
import numpy as np
from typing import List, Optional, Tuple, Dict, Any
from dataclasses import dataclass, field

@dataclass
class MCTSNode:
    state: Any
    parent: Optional['MCTSNode'] = None
    children: Dict[Any, 'MCTSNode'] = field(default_factory=dict)
    visit_count: int = 0
    value_sum: float = 0.0
    prior: float = 0.0
    action: Any = None
    is_terminal: bool = False
    
    @property
    def value(self) -> float:
        if self.visit_count == 0:
            return 0.0
        return self.value_sum / self.visit_count
    
    def is_expanded(self) -> bool:
        return len(self.children) > 0
    
    def best_child(self, c_puct: float = 1.4) -> 'MCTSNode':
        best_score = -float('inf')
        best_child = None
        
        for child in self.children.values():
            score = self._ucb_score(child, c_puct)
            if score > best_score:
                best_score = score
                best_child = child
        
        return best_child
    
    def _ucb_score(self, child: 'MCTSNode', c_puct: float) -> float:
        exploitation = child.value
        
        exploration = c_puct * child.prior * math.sqrt(self.visit_count) / (1 + child.visit_count)
        
        return exploitation + exploration

class MCTS:
    
    def __init__(
        self,
        neural_network,
        num_simulations: int = 800,
        c_puct: float = 1.4,
        temperature: float = 1.0,
        dirichlet_alpha: float = 0.3,
        dirichlet_epsilon: float = 0.25
    ):
        self.neural_network = neural_network
        self.num_simulations = num_simulations
        self.c_puct = c_puct
        self.temperature = temperature
        self.dirichlet_alpha = dirichlet_alpha
        self.dirichlet_epsilon = dirichlet_epsilon
    
    def search(self, root_state: Any, environment) -> Tuple[Any, List[float]]:
        root = MCTSNode(state=root_state)
        
        self._add_exploration_noise(root, environment)
        
        for _ in range(self.num_simulations):
            node = root
            search_path = [node]
            
            while node.is_expanded() and not node.is_terminal:
                node = node.best_child(self.c_puct)
                search_path.append(node)
            
            value = 0.0
            if not node.is_terminal:
                value = self._expand_node(node, environment)
            else:
                value = environment.get_terminal_value(node.state)
            
            self._backpropagate(search_path, value)
        
        action, action_probs = self._select_action(root)
        
        return action, action_probs
    
    def _expand_node(self, node: MCTSNode, environment) -> float:
        legal_actions = environment.get_legal_actions(node.state)
        
        if len(legal_actions) == 0:
            node.is_terminal = True
            return environment.get_terminal_value(node.state)
        
        policy_logits, value = self.neural_network.predict(node.state)
        
        policy_probs = self._softmax(policy_logits)
        
        for action in legal_actions:
            action_idx = environment.action_to_index(action)
            prior = policy_probs[action_idx] if action_idx < len(policy_probs) else 1.0 / len(legal_actions)
            
            next_state = environment.get_next_state(node.state, action)
            child = MCTSNode(
                state=next_state,
                parent=node,
                prior=prior,
                action=action
            )
            node.children[action] = child
        
        return value
    
    def _backpropagate(self, search_path: List[MCTSNode], value: float):
        for node in reversed(search_path):
            node.value_sum += value
            node.visit_count += 1
            value = -value
    
    def _select_action(self, root: MCTSNode) -> Tuple[Any, List[float]]:
        visit_counts = []
        actions = []
        
        for action, child in root.children.items():
            visit_counts.append(child.visit_count)
            actions.append(action)
        
        if len(visit_counts) == 0:
            return None, []
        
        if self.temperature == 0:
            action_idx = np.argmax(visit_counts)
            action_probs = [0.0] * len(visit_counts)
            action_probs[action_idx] = 1.0
        else:
            visit_counts = np.array(visit_counts, dtype=np.float32)
            visit_counts = visit_counts ** (1.0 / self.temperature)
            action_probs = visit_counts / np.sum(visit_counts)
            action_idx = np.random.choice(len(actions), p=action_probs)
        
        return actions[action_idx], action_probs.tolist()
    
    def _add_exploration_noise(self, root: MCTSNode, environment):
        actions = environment.get_legal_actions(root.state)
        
        if len(actions) == 0:
            return
        
        noise = np.random.dirichlet([self.dirichlet_alpha] * len(actions))
        
        for i, action in enumerate(actions):
            if action in root.children:
                child = root.children[action]
                child.prior = (1 - self.dirichlet_epsilon) * child.prior + self.dirichlet_epsilon * noise[i]
    
    def _softmax(self, logits: np.ndarray) -> np.ndarray:
        exp_logits = np.exp(logits - np.max(logits))
        return exp_logits / np.sum(exp_logits)
