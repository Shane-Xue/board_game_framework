"""
Deep Learning AI implementation using PyTorch and CUDA.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import time
import random
from typing import Optional, List, Dict, Any, Tuple
from pathlib import Path

# Fix import paths
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    from core.game_base import GameBase, Player, Move, Position
    from core.ai_interface import AIInterface
except ImportError as e:
    print(f"Import error: {e}")
    print("Neural Network AI not available")
    # Define minimal interfaces for fallback
    class Player: pass
    class GameBase: pass
    class Move: pass
    class Position: pass
    class AIInterface: pass


class GameNeuralNetwork(nn.Module):
    """Neural network for board game evaluation."""

    def __init__(self, board_size: Tuple[int, int], input_channels: int = 3,
                 hidden_size: int = 256, num_res_blocks: int = 6):
        super().__init__()
        self.board_size = board_size
        self.input_channels = input_channels
        self.hidden_size = hidden_size

        # Initial convolution
        self.conv_input = nn.Conv2d(input_channels, hidden_size, 3, padding=1)
        self.bn_input = nn.BatchNorm2d(hidden_size)

        # Residual blocks
        self.res_blocks = nn.ModuleList([
            ResidualBlock(hidden_size) for _ in range(num_res_blocks)
        ])

        # Policy head (move prediction)
        self.policy_conv = nn.Conv2d(hidden_size, 32, 1)
        self.policy_bn = nn.BatchNorm2d(32)
        self.policy_fc = nn.Linear(32 * board_size[0] * board_size[1],
                                     board_size[0] * board_size[1])

        # Value head (position evaluation)
        self.value_conv = nn.Conv2d(hidden_size, 1, 1)
        self.value_bn = nn.BatchNorm2d(1)
        self.value_fc1 = nn.Linear(board_size[0] * board_size[1], hidden_size)
        self.value_fc2 = nn.Linear(hidden_size, 1)

        self._initialize_weights()

    def _initialize_weights(self):
        """Initialize network weights."""
        for module in self.modules():
            if isinstance(module, nn.Conv2d):
                nn.init.kaiming_normal_(module.weight, mode='fan_out', nonlinearity='relu')
                if module.bias is not None:
                    nn.init.constant_(module.bias, 0)
            elif isinstance(module, nn.BatchNorm2d):
                nn.init.constant_(module.weight, 1)
                nn.init.constant_(module.bias, 0)
            elif isinstance(module, nn.Linear):
                nn.init.normal_(module.weight, 0, 0.01)
                nn.init.constant_(module.bias, 0)

    def forward(self, x):
        """Forward pass through network."""
        # Initial convolution
        x = F.relu(self.bn_input(self.conv_input(x)))

        # Residual blocks
        for res_block in self.res_blocks:
            x = res_block(x)

        # Policy head
        policy = F.relu(self.policy_bn(self.policy_conv(x)))
        policy = policy.view(policy.size(0), -1)
        policy = self.policy_fc(policy)
        policy = F.log_softmax(policy, dim=1)

        # Value head
        value = F.relu(self.value_bn(self.value_conv(x)))
        value = value.view(value.size(0), -1)
        value = F.relu(self.value_fc1(value))
        value = torch.tanh(self.value_fc2(value))

        return policy, value


class ResidualBlock(nn.Module):
    """Residual block for deep neural networks."""

    def __init__(self, channels: int):
        super().__init__()
        self.conv1 = nn.Conv2d(channels, channels, 3, padding=1)
        self.bn1 = nn.BatchNorm2d(channels)
        self.conv2 = nn.Conv2d(channels, channels, 3, padding=1)
        self.bn2 = nn.BatchNorm2d(channels)

    def forward(self, x):
        """Forward pass with residual connection."""
        residual = x
        out = F.relu(self.bn1(self.conv1(x)))
        out = self.bn2(self.conv2(out))
        out += residual
        return F.relu(out)


class NeuralNetworkAI(AIInterface):
    """Deep Learning AI using neural network and MCTS."""

    def __init__(self, player: Player, model_path: Optional[str] = None,
                 device: Optional[str] = None, name: str = "NeuralAI"):
        super().__init__(player, name)

        # Setup device (GPU if available)
        if device is None:
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        else:
            self.device = torch.device(device)

        print(f"[{name}] Using device: {self.device}")

        # Initialize model
        from games.gomoku_game import GomokuGame  # Default to Gomoku
        default_game = GomokuGame()
        self.model = GameNeuralNetwork(default_game.board_size).to(self.device)

        # Load model if path provided
        if model_path and Path(model_path).exists():
            self.load_model(model_path)
        else:
            print(f"[{name}] Starting with random weights")

        # Training/inference parameters
        self.monte_carlo_simulations = 200  # Number of MCTS simulations
        self.temperature = 1.0  # Exploration parameter
        self.dirichlet_alpha = 0.3  # Exploration noise

        # Statistics
        self.total_predictions = 0
        self.prediction_time = 0

    def get_move(self, game: GameBase) -> Optional[Move]:
        """Get best move using neural network + MCTS."""
        print(f"[{self.name}] get_move called, player: {self.player}")

        if game.is_game_over():
            return None

        start_time = time.time()

        # Convert game state to neural network input
        board_tensor = self._game_to_tensor(game)

        # Get valid moves
        valid_moves = game.get_valid_moves(self.player)
        if not valid_moves:
            return None

        # Use neural network + MCTS for move selection
        best_move = self._mcts_search(game, board_tensor, valid_moves)

        # Update statistics
        self.total_predictions += 1
        self.prediction_time += time.time() - start_time

        return best_move

    def _game_to_tensor(self, game: GameBase) -> torch.Tensor:
        """Convert game state to tensor for neural network."""
        board_rep = game.get_board_representation()

        # Create multi-channel input
        # Channel 0: Current player's pieces
        # Channel 1: Opponent's pieces
        # Channel 2: Empty squares (or move history for more advanced versions)

        channels = []

        # Current player pieces
        if hasattr(game, 'STONE1'):  # Gomoku
            current_stone = game.STONE1 if self.player == Player.PLAYER1 else game.STONE2
            channel0 = (board_rep == current_stone).astype(np.float32)
            channels.append(channel0)

            # Opponent pieces
            opp_stone = game.STONE2 if self.player == Player.PLAYER1 else game.STONE1
            channel1 = (board_rep == opp_stone).astype(np.float32)
            channels.append(channel1)

            # Empty squares
            channel2 = (board_rep == game.EMPTY).astype(np.float32)
            channels.append(channel2)
        else:
            # Generic implementation for other games
            player_pieces = (board_rep != 0).astype(np.float32)
            empty_squares = (board_rep == 0).astype(np.float32)
            channels.extend([player_pieces, empty_squares, np.zeros_like(board_rep, dtype=np.float32)])

        # Stack channels and add batch dimension
        tensor = np.stack(channels, axis=0)
        tensor = torch.from_numpy(tensor).unsqueeze(0).to(self.device)

        return tensor

    def _mcts_search(self, game: GameBase, board_tensor: torch.Tensor,
                      valid_moves: List[Move]) -> Optional[Move]:
        """Monte Carlo Tree Search with neural network guidance."""

        # For now, use simple neural network prediction
        # TODO: Implement full MCTS with neural network policy/value

        self.model.eval()
        with torch.no_grad():
            policy, value = self.model(board_tensor)

            # Convert policy to probabilities
            policy_probs = F.softmax(policy.squeeze(0), dim=0).cpu().numpy()
            position_value = value.item()

        # Mask invalid moves
        move_scores = []
        board_size = game.board_size

        for move in valid_moves:
            if hasattr(move, 'position'):  # Gomoku
                pos = move.position
                flat_idx = pos.row * board_size[1] + pos.col
                score = policy_probs[flat_idx]

                # Add position value
                score += position_value * 0.1

                # Add positional bonus (prefer center)
                center_row, center_col = board_size[0] // 2, board_size[1] // 2
                dist_from_center = abs(pos.row - center_row) + abs(pos.col - center_col)
                positional_bonus = max(0, 5 - dist_from_center) * 0.01
                score += positional_bonus

                move_scores.append((score, move))
            else:
                # Fallback for other game types
                score = random.random() + position_value * 0.1
                move_scores.append((score, move))

        # Sort by score and add some randomness for exploration
        move_scores.sort(key=lambda x: x[0], reverse=True)

        # Apply temperature - higher temperature = more exploration
        if self.temperature > 0.1:
            # Normalize scores to probabilities
            scores = [score for score, _ in move_scores[:min(5, len(move_scores))]]
            if scores:
                max_score = max(scores)
                exp_scores = [np.exp((score - max_score) / self.temperature) for score in scores]
                total = sum(exp_scores)
                probs = [s/total for s in exp_scores]

                # Sample from top moves
                selected_idx = np.random.choice(min(len(probs), len(move_scores)), p=probs)
                return move_scores[selected_idx][1]

        # Return best move (low temperature = greedy)
        return move_scores[0][1] if move_scores else None

    def save_model(self, path: str):
        """Save neural network model."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        checkpoint = {
            'model_state_dict': self.model.state_dict(),
            'player': self.player,
            'name': self.name,
            'total_predictions': self.total_predictions,
            'avg_prediction_time': self.prediction_time / max(self.total_predictions, 1),
            'device': str(self.device)
        }

        torch.save(checkpoint, path)
        print(f"[{self.name}] Model saved to {path}")

    def load_model(self, path: str):
        """Load neural network model."""
        checkpoint = torch.load(path, map_location=self.device)

        self.model.load_state_dict(checkpoint['model_state_dict'])

        # Load metadata if available
        if 'total_predictions' in checkpoint:
            self.total_predictions = checkpoint['total_predictions']
        if 'avg_prediction_time' in checkpoint:
            self.prediction_time = checkpoint['avg_prediction_time'] * self.total_predictions

        print(f"[{self.name}] Model loaded from {path}")
        print(f"[{self.name}] Previous predictions: {self.total_predictions}")

    def train_step(self, training_data: List[Dict[str, Any]],
                   learning_rate: float = 0.001):
        """Train the neural network on batch of data."""
        if not training_data:
            return

        self.model.train()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=learning_rate)

        total_loss = 0
        num_batches = 0

        # Process training data in batches
        batch_size = 32
        for i in range(0, len(training_data), batch_size):
            batch = training_data[i:i+batch_size]

            # Prepare batch data
            states = []
            target_policies = []
            target_values = []

            for example in batch:
                # Convert state to tensor
                state_tensor = self._dict_to_tensor(example['position'])
                states.append(state_tensor)

                # Target policy (move distribution)
                target_policy = torch.zeros(game.board_size[0] * game.board_size[1])
                if 'move' in example and hasattr(example['move'], 'position'):
                    pos = example['move'].position
                    flat_idx = pos.row * game.board_size[1] + pos.col
                    target_policy[flat_idx] = 1.0
                target_policies.append(target_policy)

                # Target value (game outcome)
                target_value = example.get('game_value', 0.0)
                target_values.append(target_value)

            # Stack batch tensors
            states_batch = torch.stack(states).to(self.device)
            target_policies_batch = torch.stack(target_policies).to(self.device)
            target_values_batch = torch.tensor(target_values, dtype=torch.float32).unsqueeze(1).to(self.device)

            # Forward pass
            predicted_policies, predicted_values = self.model(states_batch)

            # Calculate losses
            policy_loss = F.kl_div(predicted_policies, target_policies_batch, reduction='batchmean')
            value_loss = F.mse_loss(predicted_values, target_values_batch)

            total_loss_batch = policy_loss + value_loss

            # Backward pass
            optimizer.zero_grad()
            total_loss_batch.backward()
            optimizer.step()

            total_loss += total_loss_batch.item()
            num_batches += 1

        avg_loss = total_loss / max(num_batches, 1)
        print(f"[{self.name}] Training loss: {avg_loss:.4f}")

        return avg_loss

    def _dict_to_tensor(self, position_data: Any) -> torch.Tensor:
        """Convert position data (from training) to tensor."""
        # This is a simplified implementation
        # In practice, you'd need to handle different position data formats
        if isinstance(position_data, np.ndarray):
            # Convert numpy array to tensor
            if position_data.ndim == 2:
                # Single channel board
                channels = [
                    (position_data != 0).astype(np.float32),  # Player pieces
                    (position_data == 0).astype(np.float32),  # Empty squares
                    np.zeros_like(position_data, dtype=np.float32)  # Third channel
                ]
                tensor = np.stack(channels, axis=0)
                return torch.from_numpy(tensor).to(self.device)

        # Fallback - create random tensor
        from games.gomoku_game import GomokuGame
        default_game = GomokuGame()
        return torch.zeros(3, default_game.board_size[0], default_game.board_size[1]).to(self.device)

    def get_stats(self) -> Dict[str, Any]:
        """Get AI statistics."""
        return {
            'total_predictions': self.total_predictions,
            'avg_prediction_time': self.prediction_time / max(self.total_predictions, 1),
            'device': str(self.device),
            'model_parameters': sum(p.numel() for p in self.model.parameters()),
            'model_size_mb': sum(p.numel() * p.element_size() for p in self.model.parameters()) / (1024*1024)
        }

    def stop_thinking(self):
        """Stop current thinking process."""
        super().stop_thinking()
        # Could add MCTS interruption logic here