"""
GPU Self-Play Training System with PyTorch and CUDA.
Implements AlphaZero-style self-play training for board games.
"""

import torch
import torch.nn.functional as F
import numpy as np
import time
import json
import pickle
import random
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import deque
import threading
from dataclasses import dataclass

# Fix import paths
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    from core.game_base import GameBase, Player, Move, GameState
    from core.game_engine import GameEngine
    from ai.neural_network_ai import NeuralNetworkAI, GameNeuralNetwork
    from ai.ai_trainer import TrainingGame
    IMPORTS_AVAILABLE = True
except ImportError as e:
    print(f"Import error: {e}")
    print("Running with fallback functionality...")
    IMPORTS_AVAILABLE = False

# Import backup system
try:
    sys.path.insert(0, str(PROJECT_ROOT.parent))  # Add parent directory to path
    from model_weights_backup import create_training_backup, ModelWeightsBackup
    BACKUP_AVAILABLE = True
except ImportError as e:
    print(f"Backup system import error: {e}")
    print("Continuing without automatic backups...")
    BACKUP_AVAILABLE = False


@dataclass
class TrainingExample:
    """Single training example from self-play."""
    state: np.ndarray
    policy: np.ndarray  # Move probabilities from MCTS
    value: float  # Game outcome from perspective of current player


@dataclass
class MCTSNode:
    """Monte Carlo Tree Search node."""
    state: np.ndarray
    player: Player
    policy: np.ndarray = None
    visit_count: int = 0
    value_sum: float = 0.0
    children: Dict[str, 'MCTSNode'] = None
    parent: 'MCTSNode' = None

    def __post_init__(self):
        if self.children is None:
            self.children = {}

    @property
    def value(self) -> float:
        """Average value from all visits."""
        return self.value_sum / max(self.visit_count, 1)

    def is_expanded(self) -> bool:
        """Check if node has been expanded."""
        return len(self.children) > 0

    def select_child(self, temperature: float = 1.0) -> 'MCTSNode':
        """Select child using PUCT formula."""
        if not self.children:
            return None

        # Calculate exploration scores
        exploration_scores = []
        for move_str, child in self.children.items():
            if child.visit_count == 0:
                exploration_scores.append((float('inf'), move_str))
            else:
                # PUCT formula
                exploration = temperature * np.sqrt(np.log(self.visit_count) / child.visit_count)
                score = child.value + exploration
                exploration_scores.append((score, move_str))

        # Select child with highest score
        exploration_scores.sort(reverse=True)
        best_move_str = exploration_scores[0][1]
        return self.children[best_move_str]

    def get_action_probs(self, temperature: float = 1.0) -> np.ndarray:
        """Get action probabilities for this node."""
        if not self.children:
            return None

        visits = np.array([child.visit_count for child in self.children.values()])

        if temperature == 0:
            # Select most visited action
            probs = np.zeros_like(visits, dtype=float)
            probs[np.argmax(visits)] = 1.0
        else:
            # Apply temperature
            visits = visits ** (1.0 / temperature)
            total = np.sum(visits)
            probs = visits / total if total > 0 else np.ones_like(visits) / len(visits)

        return probs


class GPUSelfPlayTrainer:
    """GPU-accelerated self-play trainer with AlphaZero-style learning."""

    def __init__(self, game_class, model_dir: str = "models", enable_backup: bool = True):
        self.game_class = game_class
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(exist_ok=True)
        self.enable_backup = enable_backup and BACKUP_AVAILABLE

        # Training parameters
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"[GPU Trainer] Using device: {self.device}")

        # Initialize neural network
        sample_game = game_class()
        self.model = GameNeuralNetwork(
            board_size=sample_game.board_size,
            hidden_size=512,
            num_res_blocks=8
        ).to(self.device)

        print(f"[GPU Trainer] Neural network initialized with {self.count_parameters()} parameters")

        # Training hyperparameters
        self.learning_rate = 0.001
        self.weight_decay = 1e-4
        self.monte_carlo_simulations = 400
        self.temperature_threshold = 30  # Move number to switch from exploration to exploitation
        self.dirichlet_alpha = 0.3
        self.value_weight = 1.0
        self.policy_weight = 1.0

        # Training buffer
        self.training_buffer: deque = deque(maxlen=1000000)  # 1M examples
        self.batch_size = 512
        self.epochs_per_iteration = 10

        # Optimizer
        self.optimizer = torch.optim.Adam(
            self.model.parameters(),
            lr=self.learning_rate,
            weight_decay=self.weight_decay
        )

        # Statistics
        self.training_stats = {
            'iteration': 0,
            'total_games': 0,
            'total_positions': 0,
            'training_time': 0,
            'model_updates': 0,
            'avg_game_length': 0,
            'win_rates': {'player1': 0, 'player2': 0, 'draw': 0},
            'loss_history': []
        }

        # Threading
        self.stop_event = threading.Event()
        self.lock = threading.Lock()

    def count_parameters(self) -> int:
        """Count total parameters in model."""
        return sum(p.numel() for p in self.model.parameters())

    def train_self_play(self, num_iterations: int = 100,
                       games_per_iteration: int = 20,  # Reduced from 100 to 20
                       progress_callback: Optional[callable] = None):
        """Run self-play training loop."""
        print(f"[GPU Trainer] Starting self-play training: {num_iterations} iterations, {games_per_iteration} games each")
        print(f"[GPU Trainer] GPU Available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"[GPU Trainer] GPU Device: {torch.cuda.get_device_name(0)}")
            print(f"[GPU Trainer] GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")

        # Create backup before training starts
        if self.enable_backup:
            print("[GPU Trainer] Creating backup of model weights before training...")
            backup_path = create_training_backup(
                models_dir=str(self.model_dir),
                backup_dir="model_backups",
                cleanup=True
            )
            if backup_path:
                print(f"[GPU Trainer] Backup created: {backup_path}")
            else:
                print("[GPU Trainer] Backup failed, continuing without backup")

        start_time = time.time()
        self.stop_event.clear()

        for iteration in range(num_iterations):
            if self.stop_event.is_set():
                break

            iteration_start = time.time()
            print(f"\n[GPU Trainer] === Iteration {iteration + 1}/{num_iterations} ===")

            # 1. Generate self-play games
            training_examples = self._generate_selfplay_games(games_per_iteration)

            # 2. Train neural network on collected examples
            loss = self._train_neural_network(training_examples)

            # 3. Update statistics
            self._update_stats(iteration, len(training_examples), loss)

            # 4. Save model checkpoint
            if (iteration + 1) % 10 == 0 or iteration == num_iterations - 1:
                self._save_checkpoint(iteration + 1)

            iteration_time = time.time() - iteration_start
            print(f"[GPU Trainer] Iteration {iteration + 1} completed in {iteration_time:.1f}s")

            # Progress callback
            if progress_callback:
                progress_callback(self.training_stats)

            # Memory cleanup
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

        total_time = time.time() - start_time
        print(f"\n[GPU Trainer] Training completed in {total_time:.1f}s")
        print(f"[GPU Trainer] Final statistics: {self._format_stats()}")

        # Final save
        self._save_checkpoint('final')

    def _generate_selfplay_games(self, num_games: int) -> List[TrainingExample]:
        """Generate self-play games using MCTS + neural network."""
        print(f"[GPU Trainer] Generating {num_games} self-play games...")

        training_examples = []
        game_stats = {'p1_wins': 0, 'p2_wins': 0, 'draws': 0}

        # Progress reporting
        print(f"[GPU Trainer] 0/{num_games} games completed...")

        with ThreadPoolExecutor(max_workers=min(4, num_games)) as executor:
            futures = [executor.submit(self._play_selfplay_game, i) for i in range(num_games)]

            for i, future in enumerate(as_completed(futures)):
                if self.stop_event.is_set():
                    break

                try:
                    game_examples, result = future.result()
                    training_examples.extend(game_examples)

                    # Update game statistics
                    if result == 'player1':
                        game_stats['p1_wins'] += 1
                    elif result == 'player2':
                        game_stats['p2_wins'] += 1
                    else:
                        game_stats['draws'] += 1

                    # Progress update EVERY game (for better UI feedback)
                    progress = (i + 1) / num_games * 100
                    print(f"[GPU Trainer] Progress: {progress:.1f}% - {i+1}/{num_games} games "
                          f"(P1: {game_stats['p1_wins']}, P2: {game_stats['p2_wins']}, Draws: {game_stats['draws']})")

                    # Update training stats for progress callback
                    self.training_stats['current_games_in_iteration'] = i + 1
                    self.training_stats['total_games_in_iteration'] = num_games
                    self.training_stats['current_game_progress'] = progress

                except Exception as e:
                    print(f"[GPU Trainer] Error in game {i}: {e}")

        # Final statistics
        total_games = game_stats['p1_wins'] + game_stats['p2_wins'] + game_stats['draws']
        if total_games > 0:
            p1_win_rate = game_stats['p1_wins'] / total_games * 100
            p2_win_rate = game_stats['p2_wins'] / total_games * 100
            draw_rate = game_stats['draws'] / total_games * 100
            print(f"[GPU Trainer] Game Results - P1: {p1_win_rate:.1f}%, P2: {p2_win_rate:.1f}%, Draws: {draw_rate:.1f}%")

        # Add to training buffer
        with self.lock:
            self.training_buffer.extend(training_examples)

        return training_examples

        # Report statistics
        total_games = game_stats['p1_wins'] + game_stats['p2_wins'] + game_stats['draws']
        if total_games > 0:
            p1_win_rate = game_stats['p1_wins'] / total_games * 100
            p2_win_rate = game_stats['p2_wins'] / total_games * 100
            draw_rate = game_stats['draws'] / total_games * 100
            print(f"[GPU Trainer] Game results - P1: {p1_win_rate:.1f}%, P2: {p2_win_rate:.1f}%, Draw: {draw_rate:.1f}%")

        return training_examples

    def _play_selfplay_game(self, game_id: int) -> Tuple[List[TrainingExample], str]:
        """Play a single self-play game."""
        game = self.game_class()
        game_engine = GameEngine(game)

        game_examples = []
        move_number = 0

        while not game_engine.is_game_over():
            current_player = game_engine.get_current_player()

            # Get board state as tensor
            board_tensor = self._game_to_tensor(game)

            # Run MCTS to get move probabilities
            action_probs = self._mcts_search(game, board_tensor, move_number)

            # Convert action probabilities to training format
            policy_vector = self._action_probs_to_policy(game, action_probs)

            # Create training example
            state = game.get_board_representation().copy()
            training_example = TrainingExample(
                state=state,
                policy=policy_vector,
                value=0.0  # Will be set at end of game
            )
            game_examples.append(training_example)

            # Select move
            move = self._select_move(game, action_probs, move_number)

            # Make move
            if not game_engine.make_move(move):
                break

            move_number += 1

        # Determine game result and set values
        final_state = game_engine.get_game_state()
        game_result = self._game_state_to_result(final_state)

        # Set values for all training examples
        for i, example in enumerate(game_examples):
            # Alternate perspective for different players
            player = Player.PLAYER1 if i % 2 == 0 else Player.PLAYER2
            if game_result == 'draw':
                example.value = 0.0
            elif (game_result == 'player1' and player == Player.PLAYER1) or \
                 (game_result == 'player2' and player == Player.PLAYER2):
                example.value = 1.0
            else:
                example.value = -1.0

        return game_examples, game_result

    def _mcts_search(self, game: GameBase, board_tensor: torch.Tensor,
                      move_number: int) -> Dict[str, float]:
        """Monte Carlo Tree Search with neural network guidance."""
        root = MCTSNode(
            state=game.get_board_representation(),
            player=game.get_current_player()
        )

        # Get neural network predictions for root
        self.model.eval()
        with torch.no_grad():
            policy_logits, value = self.model(board_tensor)
            policy_probs = F.softmax(policy_logits, dim=1).cpu().numpy().flatten()

        # Add Dirichlet noise to root policy for exploration
        if move_number < self.temperature_threshold:
            noise = np.random.dirichlet([self.dirichlet_alpha] * len(policy_probs))
            policy_probs = 0.75 * policy_probs + 0.25 * noise

        root.policy = policy_probs

        # Run simulations
        for simulation in range(self.monte_carlo_simulations):
            if self.stop_event.is_set():
                break

            # Selection and expansion
            node = root
            search_path = [node]

            while node.is_expanded():
                node = node.select_child(temperature=1.0)
                search_path.append(node)

            # Expand leaf node using neural network
            if not self._is_terminal_state(node):
                self._expand_node(node)

            # Backup values
            self._backup_values(search_path)

        # Return final action probabilities
        temp = 1.0 if move_number < self.temperature_threshold else 0.1
        return self._node_to_action_probs(root, game, temp)

    def _expand_node(self, node: MCTSNode):
        """Expand node using neural network predictions."""
        # Create game from node state
        game = self.game_class()
        game._board = node.state.copy()
        game.current_player = node.player

        # Get neural network prediction
        board_tensor = self._game_to_tensor(game)
        self.model.eval()
        with torch.no_grad():
            policy_logits, value = self.model(board_tensor)
            policy_probs = F.softmax(policy_logits, dim=1).cpu().numpy().flatten()
            node_value = value.item()

        # Mask invalid moves
        valid_moves = game.get_valid_moves()
        valid_mask = np.zeros_like(policy_probs, dtype=bool)

        for move in valid_moves:
            if hasattr(move, 'position'):  # Gomoku
                pos = move.position
                flat_idx = pos.row * game.board_size[1] + pos.col
                valid_mask[flat_idx] = True

        # Apply mask and normalize
        policy_probs[~valid_mask] = 0
        if np.sum(policy_probs) > 0:
            policy_probs = policy_probs / np.sum(policy_probs)
        else:
            # Fallback to uniform distribution over valid moves
            policy_probs = valid_mask.astype(float)
            if np.sum(policy_probs) > 0:
                policy_probs = policy_probs / np.sum(policy_probs)

        # Create child nodes
        for i, move in enumerate(valid_moves):
            if hasattr(move, 'position'):
                pos = move.position
                flat_idx = pos.row * game.board_size[1] + pos.col
                if flat_idx < len(policy_probs):
                    # Make move to get new state
                    child_game = game.copy()
                    if child_game.make_move(move):
                        child_node = MCTSNode(
                            state=child_game.get_board_representation(),
                            player=child_game.get_current_player()
                        )
                        child_node.parent = node
                        node.children[str(flat_idx)] = child_node

        node.value_sum = node_value
        node.visit_count = 1

    def _backup_values(self, search_path: List[MCTSNode]):
        """Backup values through search path."""
        node_value = search_path[-1].value

        for node in reversed(search_path):
            node.value_sum += node_value
            node.visit_count += 1

    def _node_to_action_probs(self, root: MCTSNode, game: GameBase,
                             temperature: float) -> Dict[str, float]:
        """Convert MCTS node to action probabilities."""
        action_probs = {}

        if not root.children:
            return action_probs

        # Get visit counts for all children
        visit_counts = []
        move_indices = []

        for move_str, child in root.children.items():
            visit_counts.append(child.visit_count)
            move_indices.append(move_str)

        # Apply temperature
        if temperature == 0:
            # Select most visited action
            max_idx = np.argmax(visit_counts)
            probs = np.zeros(len(visit_counts))
            probs[max_idx] = 1.0
        else:
            # Apply temperature to visit counts
            visit_counts = np.array(visit_counts, dtype=float)
            visit_counts = visit_counts ** (1.0 / temperature)
            total = np.sum(visit_counts)
            probs = visit_counts / total if total > 0 else np.ones_like(visit_counts) / len(visit_counts)

        # Create action probability dictionary
        for i, move_idx in enumerate(move_indices):
            action_probs[move_idx] = float(probs[i])

        return action_probs

    def _action_probs_to_policy(self, game: GameBase,
                               action_probs: Dict[str, float]) -> np.ndarray:
        """Convert action probabilities to policy vector."""
        policy = np.zeros(game.board_size[0] * game.board_size[1])

        for move_str, prob in action_probs.items():
            try:
                idx = int(move_str)
                if 0 <= idx < len(policy):
                    policy[idx] = prob
            except (ValueError, IndexError):
                continue

        return policy

    def _select_move(self, game: GameBase, action_probs: Dict[str, float],
                    move_number: int) -> Move:
        """Select move from action probabilities."""
        if not action_probs:
            # Fallback to random valid move
            valid_moves = game.get_valid_moves()
            return random.choice(valid_moves) if valid_moves else None

        # Get valid moves
        valid_moves = game.get_valid_moves()

        # Filter action probs to valid moves
        valid_probs = []
        for move in valid_moves:
            if hasattr(move, 'position'):
                pos = move.position
                flat_idx = pos.row * game.board_size[1] + pos.col
                prob = action_probs.get(str(flat_idx), 0.0)
                valid_probs.append((prob, move))

        if not valid_probs:
            # Fallback to random
            return random.choice(valid_moves)

        # Sort by probability and sample
        valid_probs.sort(reverse=True)

        # Temperature-based selection
        temp = 1.0 if move_number < self.temperature_threshold else 0.1
        if temp < 0.2:
            return valid_probs[0][1]  # Best move
        else:
            # Sample from top moves
            top_moves = valid_probs[:min(5, len(valid_probs))]
            probs = [prob for prob, _ in top_moves]
            total = sum(probs)
            if total > 0:
                probs = [p/total for p in probs]
                selected_idx = np.random.choice(len(top_moves), p=probs)
                return top_moves[selected_idx][1]

    def _train_neural_network(self, training_examples: List[TrainingExample]) -> float:
        """Train neural network on batch of examples."""
        if len(training_examples) < self.batch_size:
            return 0.0

        self.model.train()
        total_loss = 0.0
        num_batches = 0

        # Sample from training buffer
        if len(self.training_buffer) > self.batch_size:
            examples = random.sample(list(self.training_buffer),
                                 min(len(self.training_buffer), 10000))
        else:
            examples = training_examples

        for epoch in range(self.epochs_per_iteration):
            # Shuffle examples
            random.shuffle(examples)

            for i in range(0, len(examples), self.batch_size):
                batch = examples[i:i + self.batch_size]
                if len(batch) < self.batch_size // 2:
                    continue

                # Prepare batch
                states, target_policies, target_values = self._prepare_batch(batch)

                # Forward pass
                policy_logits, predicted_values = self.model(states)

                # Calculate losses
                policy_loss = F.cross_entropy(policy_logits, target_policies)

                # Ensure tensors have compatible shapes to avoid broadcasting
                predicted_values_reshaped = predicted_values.squeeze()
                target_values_reshaped = target_values

                # Handle different tensor shapes
                if predicted_values_reshaped.dim() > 1 and target_values_reshaped.dim() > 1:
                    if predicted_values_reshaped.shape[-1] != target_values_reshaped.shape[-1]:
                        # Take last dimension if they don't match
                        predicted_values_reshaped = predicted_values_reshaped[..., -1]
                        target_values_reshaped = target_values_reshaped[..., -1]

                value_loss = F.mse_loss(predicted_values_reshaped, target_values_reshaped)
                total_loss_batch = self.policy_weight * policy_loss + self.value_weight * value_loss

                # Backward pass
                self.optimizer.zero_grad()
                total_loss_batch.backward()

                # Gradient clipping
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)

                self.optimizer.step()

                total_loss += total_loss_batch.item()
                num_batches += 1

        avg_loss = total_loss / max(num_batches, 1)
        print(f"[GPU Trainer] Neural network training loss: {avg_loss:.4f}")
        return avg_loss

    def _prepare_batch(self, examples: List[TrainingExample]) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """Prepare batch for neural network training."""
        states = []
        target_policies = []
        target_values = []

        for example in examples:
            # Convert state to tensor
            state = example.state
            if isinstance(state, np.ndarray):
                # Create 3-channel input
                player_pieces = (state != 0).astype(np.float32)
                empty_squares = (state == 0).astype(np.float32)

                # Third channel: move history or player indicator
                third_channel = np.ones_like(state, dtype=np.float32)  # Simplified

                state_tensor = np.stack([player_pieces, empty_squares, third_channel], axis=0)
            else:
                state_tensor = np.zeros((3, 15, 15), dtype=np.float32)  # Fallback

            states.append(state_tensor)
            target_policies.append(example.policy)
            target_values.append(example.value)

        # Convert to tensors
        states = torch.from_numpy(np.stack(states)).to(self.device)
        target_policies = torch.from_numpy(np.stack(target_policies)).to(self.device)
        target_values = torch.from_numpy(np.array(target_values, dtype=np.float32)).unsqueeze(1).to(self.device)

        return states, target_policies, target_values

    def _game_to_tensor(self, game: GameBase) -> torch.Tensor:
        """Convert game state to tensor for neural network."""
        board_rep = game.get_board_representation()

        if isinstance(board_rep, np.ndarray):
            # Create 3-channel input
            current_player = game.get_current_player()

            # Channel 0: Current player's pieces
            if hasattr(game, 'STONE1'):  # Gomoku
                my_stone = game.STONE1 if current_player == Player.PLAYER1 else game.STONE2
                channel0 = (board_rep == my_stone).astype(np.float32)
            else:
                channel0 = (board_rep != 0).astype(np.float32)

            # Channel 1: Opponent's pieces
            if hasattr(game, 'STONE1'):
                opp_stone = game.STONE2 if current_player == Player.PLAYER1 else game.STONE1
                channel1 = (board_rep == opp_stone).astype(np.float32)
            else:
                channel1 = np.zeros_like(board_rep, dtype=np.float32)

            # Channel 2: Empty squares
            channel2 = (board_rep == 0).astype(np.float32)

            # Stack and add batch dimension
            state_tensor = np.stack([channel0, channel1, channel2], axis=0)
            return torch.from_numpy(state_tensor).unsqueeze(0).to(self.device)

        # Fallback
        return torch.zeros(1, 3, 15, 15).to(self.device)

    def _is_terminal_state(self, node: MCTSNode) -> bool:
        """Check if node represents a terminal game state."""
        # Simple check - in practice, you'd check the game state
        # For now, assume non-terminal
        return False

    def _game_state_to_result(self, game_state: GameState) -> str:
        """Convert GameState to string result."""
        if game_state == GameState.PLAYER1_WIN:
            return 'player1'
        elif game_state == GameState.PLAYER2_WIN:
            return 'player2'
        else:
            return 'draw'

    def _update_stats(self, iteration: int, num_examples: int, loss: float):
        """Update training statistics."""
        self.training_stats['iteration'] = iteration + 1
        self.training_stats['total_games'] += 100  # Approximate
        self.training_stats['total_positions'] += num_examples
        self.training_stats['training_time'] += time.time()  # Simplified
        self.training_stats['model_updates'] = iteration + 1
        self.training_stats['loss_history'].append(loss)

    def _save_checkpoint(self, iteration: int):
        """Save model checkpoint."""
        checkpoint_path = self.model_dir / f"neural_model_iter_{iteration}.pt"
        self.training_stats['loss_history'] = self.training_stats['loss_history'][-100:]  # Keep last 100

        checkpoint = {
            'iteration': iteration,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'training_stats': self.training_stats,
            'model_config': {
                'board_size': (15, 15),  # Default for Gomoku
                'hidden_size': 512,
                'num_res_blocks': 8
            }
        }

        torch.save(checkpoint, checkpoint_path)
        print(f"[GPU Trainer] Checkpoint saved: {checkpoint_path}")

        # Also save as latest
        latest_path = self.model_dir / "latest_model.pt"
        torch.save(checkpoint, latest_path)

        # Save training statistics
        stats_path = self.model_dir / f"training_stats_iter_{iteration}.json"
        with open(stats_path, 'w') as f:
            json.dump(self.training_stats, f, indent=2)

    def load_checkpoint(self, path: str):
        """Load model checkpoint."""
        checkpoint_path = Path(path)
        if not checkpoint_path.exists():
            print(f"[GPU Trainer] Checkpoint not found: {path}")
            return False

        checkpoint = torch.load(checkpoint_path, map_location=self.device)

        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])

        if 'training_stats' in checkpoint:
            self.training_stats.update(checkpoint['training_stats'])

        print(f"[GPU Trainer] Checkpoint loaded: {path}")
        return True

    def _format_stats(self) -> str:
        """Format training statistics for display."""
        stats = self.training_stats
        return (f"Iteration: {stats['iteration']}, "
                f"Games: {stats['total_games']}, "
                f"Positions: {stats['total_positions']}, "
                f"Updates: {stats['model_updates']}")

    def stop_training(self):
        """Stop training process."""
        print("[GPU Trainer] Stopping training...")
        self.stop_event.set()

    def get_model_for_play(self) -> NeuralNetworkAI:
        """Get a copy of the model for playing games."""
        ai = NeuralNetworkAI(
            player=Player.PLAYER1,
            model_path=str(self.model_dir / "latest_model.pt"),
            device=str(self.device),
            name="TrainedNeuralAI"
        )
        return ai