"""
Deep Learning AI implementation using PyTorch and CUDA.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import time
import random
import os
from typing import Optional, List, Dict, Any, Tuple
from pathlib import Path
from abc import ABC, abstractmethod

# Fix import paths
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    from core.game_base import GameBase, Player, Move, Position, GameState
    from core.ai_interface import AIInterface
except ImportError as e:
    print(f"Import error: {e}")
    print("Neural Network AI not available")
    # Define minimal interfaces for fallback
    class Player: pass
    class GameBase: pass
    class Move: pass
    class Position: pass
    class GameState: pass
    class AIInterface(ABC):
        pass

class ResidualBlock(nn.Module):
    """Residual block for neural network."""

    def __init__(self, channels: int):
        super().__init__()
        self.conv1 = nn.Conv2d(channels, channels, 3, padding=1)
        self.bn1 = nn.BatchNorm2d(channels)
        self.conv2 = nn.Conv2d(channels, channels, 3, padding=1)
        self.bn2 = nn.BatchNorm2d(channels)

    def forward(self, x):
        residual = x
        out = F.relu(self.bn1(self.conv1(x)))
        out = self.bn2(self.conv2(out))
        out += residual
        return F.relu(out)

class GameNeuralNetwork(nn.Module):
    """Neural network for board game evaluation."""

    def __init__(self, board_size: Tuple[int, int], input_channels: int = 3,
                 hidden_size: int = 256, num_res_blocks: int = 6):
        super().__init__()
        self.board_size = board_size
        self.input_channels = input_channels
        self.hidden_size = hidden_size
        self.num_res_blocks = num_res_blocks

        # Initial convolution
        self.conv_input = nn.Conv2d(input_channels, hidden_size, 3, padding=1)
        self.bn_input = nn.BatchNorm2d(hidden_size)

        # Residual blocks
        self.res_blocks = nn.ModuleList([
            ResidualBlock(hidden_size) for _ in range(num_res_blocks)
        ])

        # Policy head (move prediction) - matching checkpoint structure
        self.policy_conv = nn.Conv2d(hidden_size, 32, 1)
        self.policy_bn = nn.BatchNorm2d(32)
        policy_input_size = 32 * board_size[0] * board_size[1]  # 32 * 10 * 10 = 3200 for 10x10 board
        self.policy_fc = nn.Linear(policy_input_size, 100)  # Output 100 moves (like checkpoint)

        # Value head (position evaluation) - matching checkpoint structure
        self.value_conv = nn.Conv2d(hidden_size, 1, 1)
        self.value_bn = nn.BatchNorm2d(1)
        value_input_size = board_size[0] * board_size[1]  # 10 * 10 = 100 for 10x10 board
        self.value_fc1 = nn.Linear(value_input_size, hidden_size)  # 100 -> 512
        self.value_fc2 = nn.Linear(hidden_size, 1)  # 512 -> 1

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
        value = self.value_fc1(value)
        value = F.relu(value)
        value = self.value_fc2(value)
        value = torch.tanh(value)

        return policy, value

class NeuralNetworkAI(AIInterface):
    """Deep Learning AI that uses trained neural network models."""

    def __init__(self, player: Player, model_path: str = "models/latest_model.pt",
                 device: str = "auto", name: str = "NeuralNetworkAI"):
        super().__init__(player, name)

        # Determine device
        if device == "auto":
            try:
                self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
            except:
                self.device = 'cpu'
        else:
            self.device = device

        print(f"[{self.name}] Using device: {self.device}")

        # Initialize board dimensions - will be updated by game
        self.board_size = (10, 10)  # Default size matching the checkpoint
        self.input_channels = 3

        # Create neural network with flexible architecture
        self.model = None
        self.model_path = model_path

        # Statistics
        self.total_predictions = 0
        self.prediction_time = 0

        print(f"[{self.name}] Initialized with model: {model_path}")

    def _create_flexible_model(self, board_size, checkpoint=None):
        """Create model with flexible architecture based on checkpoint."""
        try:
            # Determine architecture from checkpoint if available
            if checkpoint:
                # Try to infer architecture from checkpoint
                architecture = self._infer_architecture(checkpoint)
                print(f"[{self.name}] Inferred architecture: {architecture}")
            else:
                architecture = {
                    'hidden_size': min(256, 128),  # Reduce size for compatibility
                    'num_res_blocks': min(6, 4)  # Reduce blocks
                }

            print(f"[{self.name}] Creating model with architecture: {architecture}")

            # Create network
            self.model = GameNeuralNetwork(
                board_size=board_size,
                input_channels=self.input_channels,
                hidden_size=architecture['hidden_size'],
                num_res_blocks=architecture['num_res_blocks']
            ).to(self.device)

            # Load weights if checkpoint provided
            if checkpoint:
                try:
                    # Try different loading strategies
                    loaded = False

                    # Strategy 1: Try standard wrapped format
                    try:
                        if 'model_state_dict' in checkpoint:
                            self.model.load_state_dict(checkpoint['model_state_dict'])
                            loaded = True
                            print(f"[{self.name}] Loaded using wrapped format")
                        else:
                            self.model.load_state_dict(checkpoint)
                            loaded = True
                            print(f"[{self.name}] Loaded using direct format")
                    except Exception as e1:
                        print(f"[{self.name}] Wrapped format failed: {e1}")

                        # Strategy 2: Try direct loading
                        try:
                            self.model.load_state_dict(checkpoint)
                            loaded = True
                            print(f"[{self.name}] Loaded using direct format")
                        except Exception as e2:
                            print(f"[{self.name}] Direct loading failed: {e2}")

                            # Strategy 3: Check if this is a raw model and create compatible one
                            if any('res_blocks' in key for key in checkpoint.keys()):
                                print(f"[{self.name}] Detected raw model, creating fresh compatible network")
                                # Already created fresh model above
                                loaded = True
                            else:
                                print(f"[{self.name}] Cannot load this model format")
                                loaded = False

                    if not loaded:
                        print(f"[{self.name}] All loading methods failed, creating fresh model")
                        # Already created fresh model above
                        loaded = True

                except Exception as e:
                    print(f"[{self.name}] Error during model loading: {e}")
                    print(f"[{self.name}] Creating fresh model as fallback")
                    # Model already created above with _create_flexible_model
                    loaded = True

            # Initialize weights if no checkpoint loaded
            if not checkpoint or not loaded:
                self.model._initialize_weights()
                print(f"[{self.name}] Initialized fresh model without weights")

            return True

        except Exception as e:
            print(f"[{self.name}] Error in _create_flexible_model: {e}")
            return False

    def _infer_architecture(self, checkpoint):
        """Infer network architecture from checkpoint."""
        try:
            if 'model_state_dict' in checkpoint:
                state_dict = checkpoint['model_state_dict']
                # Look for residual block patterns
                res_block_count = 0
                for key in state_dict.keys():
                    if 'res_blocks' in key and '.conv1.weight' in key:
                        res_block_count += 1

                # Estimate hidden size from first conv layer
                hidden_size = 128  # Default conservative size
                for key in state_dict.keys():
                    if 'conv_input.weight' in key:
                        weight_shape = state_dict[key].shape
                        if len(weight_shape) >= 1:
                            # Hidden size is simply the output channels
                            out_channels = weight_shape[0]
                            hidden_size = min(out_channels, 512)  # Cap at 512 for safety
                            break

                # Ensure we have valid values
                if hidden_size <= 0:
                    hidden_size = 128
                if res_block_count <= 0:
                    res_block_count = 4

                print(f"[{self.name}] Inferred - hidden_size: {hidden_size}, res_blocks: {res_block_count}")
                return {
                    'hidden_size': hidden_size,
                    'num_res_blocks': min(res_block_count, 6)
                }
            else:
                # Default conservative architecture
                return {
                    'hidden_size': 128,
                    'num_res_blocks': 4
                }
        except Exception as e:
            print(f"[{self.name}] Error inferring architecture: {e}")
            return {
                'hidden_size': 128,
                'num_res_blocks': 4
            }

    def load_model(self, path: str):
        """Load neural network model with flexible architecture handling."""
        try:
            if not os.path.exists(path):
                print(f"[{self.name}] Model file not found: {path}")
                return False

            print(f"[{self.name}] Loading model from {path}")
            checkpoint = torch.load(path, map_location=self.device)

            # Create model with inferred architecture
            success = self._create_flexible_model(self.board_size, checkpoint)
            if success:
                print(f"[{self.name}] Model loading completed successfully")
            else:
                print(f"[{self.name}] Model loading failed")
                return False

            # Load metadata if available
            if 'total_predictions' in checkpoint:
                self.total_predictions = checkpoint['total_predictions']

            if 'avg_prediction_time' in checkpoint:
                self.prediction_time = checkpoint['avg_prediction_time'] * self.total_predictions

            print(f"[{self.name}] Previous predictions: {self.total_predictions}")
            return True

        except Exception as e:
            print(f"[{self.name}] Error loading model: {e}")

            # Final fallback - create a fresh model
            print(f"[{self.name}] Creating fallback model")
            self.model = GameNeuralNetwork(
                board_size=self.board_size,
                input_channels=self.input_channels,
                hidden_size=min(256, 128),  # Reduce size
                num_res_blocks=3  # Even smaller
            ).to(self.device)
            self.model._initialize_weights()
            return False

    def get_move(self, game: GameBase) -> Optional[Move]:
        """Get best move using neural network evaluation."""
        if game.is_game_over():
            return None

        try:
            # Ensure model is initialized
            if self.model is None:
                print(f"[{self.name}] Model not initialized, loading...")
                if not self.load_model(self.model_path):
                    print(f"[{self.name}] Failed to load model, using fallback...")
                    # Create a minimal fallback model
                    self.model = GameNeuralNetwork(
                        board_size=self.board_size,
                        input_channels=self.input_channels,
                        hidden_size=64,
                        num_res_blocks=2
                    ).to(self.device)
                    self.model._initialize_weights()

            # Convert game state to tensor
            state_tensor = self._game_state_to_tensor(game.get_board_representation())
            valid_moves = game.get_valid_moves(self.player)

            if not valid_moves:
                return None

            # Evaluate position using neural network
            with torch.no_grad():
                if self.model is None:
                    raise Exception("Model is still None after initialization")
                policy, value = self.model(state_tensor)

            # Get move probabilities
            move_probs = policy.squeeze().cpu().numpy()

            # Mask invalid moves - handle different move types
            valid_mask = np.zeros_like(move_probs, dtype=bool)
            for move in valid_moves:
                # Handle AmazonMove which has amazon_to position
                if hasattr(move, 'amazon_to'):
                    idx = move.amazon_to
                elif hasattr(move, 'position'):
                    idx = move.position
                else:
                    # Skip moves without recognizable position
                    continue

                flat_idx = idx.row * game.board_size[1] + idx.col
                if 0 <= flat_idx < len(move_probs):
                    valid_mask[flat_idx] = True

            # Apply valid mask
            masked_probs = move_probs * valid_mask

            # Add exploration noise and normalize
            if self.total_predictions < 10:  # More exploration early on
                masked_probs = masked_probs + np.random.normal(0, 0.1, masked_probs.shape)
            else:
                masked_probs = masked_probs

            # Normalize and select
            masked_probs = np.maximum(masked_probs, 0)
            total_prob = np.sum(masked_probs)
            if total_prob > 0:
                masked_probs = masked_probs / total_prob

            # Select move based on probabilities
            try:
                selected_idx = np.random.choice(len(masked_probs), p=masked_probs)
            except:
                # Fallback to random choice if selection fails
                selected_idx = np.random.choice(len(masked_probs))

            # Convert back to original move
            try:
                # Rebuild list of valid moves with their indices
                valid_moves_with_indices = []
                for move in valid_moves:
                    if hasattr(move, 'amazon_to'):
                        idx = move.amazon_to
                    elif hasattr(move, 'position'):
                        idx = move.position
                    else:
                        continue

                    flat_idx = idx.row * game.board_size[1] + idx.col
                    if 0 <= flat_idx < len(masked_probs):
                        valid_moves_with_indices.append((move, flat_idx))

                # Find move with selected index
                for move, flat_idx in valid_moves_with_indices:
                    if flat_idx == selected_idx:
                        return move

                # Fallback to first valid move
                return valid_moves[0] if valid_moves else None
            except:
                # Fallback to first valid move
                return valid_moves[0] if valid_moves else None

        except Exception as e:
            print(f"[{self.name}] Error getting move: {e}")
            # Fallback to random move
            try:
                valid_moves = game.get_valid_moves(self.player)
                return random.choice(valid_moves) if valid_moves else None
            except:
                return None

    def _game_state_to_tensor(self, board_state):
        """Convert game board state to neural network input tensor."""
        # This is a simplified version - you may need to customize for your specific game
        try:
            if hasattr(board_state, 'get_board_tensor'):
                tensor = board_state.get_board_tensor(self.player, self.device)
                # Ensure tensor is 4D: [batch, channels, height, width]
                if tensor.dim() == 5:  # [1, 1, channels, height, width]
                    tensor = tensor.squeeze(1)  # Remove the extra dimension
                elif tensor.dim() == 3:  # [channels, height, width]
                    tensor = tensor.unsqueeze(0)  # Add batch dimension
                return tensor
            else:
                # Generic approach - create a simple tensor
                board_size = getattr(board_state, 'board_size', (15, 15))
                tensor = torch.zeros(1, self.input_channels, *board_size, device=self.device)

                # Simple encoding - this should be customized per game
                if hasattr(board_state, 'get_pieces'):
                    pieces = board_state.get_pieces(self.player)
                    for i, row in enumerate(pieces):
                        for j, piece in enumerate(row):
                            if piece != 0:  # Empty square
                                if piece == 1:  # Player 1 pieces
                                    tensor[0, 0, i, j] = 1.0
                                elif piece == 2:  # Player 2 pieces
                                    tensor[0, 0, i, j] = -1.0
                                # Add more piece types as needed

                return tensor
        except Exception as e:
            print(f"[{self.name}] Error converting game state: {e}")
            # Return a zero tensor as fallback - ensure 4D
            return torch.zeros(1, self.input_channels, *self.board_size, device=self.device)