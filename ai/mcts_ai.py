"""
Monte Carlo Tree Search (MCTS) AI implementation.
Built on unified AI interface for consistent behavior.
"""

import time
import random
import math
import threading
from typing import Optional, List, Dict, Any, Tuple
from .unified_ai import AIPlayerInterface
from core.game_base import GameBase, Player, Move, GameState, Position


class MCTSNode:
    """Node for Monte Carlo Tree Search."""

    def __init__(self, move: Optional[Move] = None, parent=None, player=Player.PLAYER1):
        self.move = move
        self.parent = parent
        self.children = []
        self.visit_count = 0
        self.value_sum = 0.0
        self.player = player
        self.untried_moves = []

    @property
    def is_fully_explored(self) -> bool:
        """Check if node has been fully explored."""
        return len(self.untried_moves) == 0

    @property
    def value(self) -> float:
        """Average value from all visits."""
        return self.value_sum / max(self.visit_count, 1)

    @property
    def uct_score(self, exploration_weight: float = 1.0) -> float:
        """Calculate UCT (Upper Confidence Bound) score."""
        if self.visit_count == 0:
            return float('inf')

        exploitation = self.value / self.visit_count
        exploration = exploration_weight * math.sqrt(math.log(self.parent.visit_count) / self.visit_count) if self.parent else 0
        return exploitation + exploration

    def select_child(self, exploration_weight: float = 1.0) -> 'MCTSNode':
        """Select child using UCT formula."""
        if not self.children:
            return None

        # UCT selection
        best_child = max(self.children, key=lambda child: child.uct_score(exploration_weight))

        return best_child

    def add_child(self, move: Move, player: Player):
        """Add a child node."""
        child_node = MCTSNode(move, self, player)
        self.children.append(child_node)
        self.untried_moves.remove(move)


class MCTSAI(AIPlayerInterface):
    """Monte Carlo Tree Search AI with neural network guidance."""

    def __init__(self, player: Player, name: str = "MCTS",
                 simulations: int = 1000, exploration_weight: float = 1.0,
                 time_limit: float = 5.0):
        super().__init__(player, name)
        self.simulations = simulations
        self.exploration_weight = exploration_weight
        self.time_limit = time_limit
        self.nodes_created = 0

    def get_move(self, game: GameBase) -> Optional[Move]:
        """Get best move using MCTS."""
        if game.is_game_over():
            return None

        self.set_game_state(game, "THINKING")

        start_time = time.time()
        root = MCTSNode(player=self.player)

        # Run MCTS simulations
        for _ in range(self.simulations):
            if time.time() - start_time > self.time_limit:
                break

            node = root
            path = [node]

            # Selection phase - follow promising path
            while not node.is_fully_explored():
                child = node.select_child(self.exploration_weight)
                if child:
                    path.append(child)
                    node = child

            # Expansion phase - try new move
            valid_moves = game.get_valid_moves(self.player)
            untried = [move for move in valid_moves if move not in node.untried_moves]

            if untried:
                # Add exploration noise
                move = random.choice(untried)
            elif node.children:
                # Select from existing children
                child = node.select_child(0.1)  # Lower exploration for final move
                move = child.move
            else:
                # Random move from all valid
                move = random.choice(valid_moves) if valid_moves else None

            # Make move on temporary game copy
            if move:
                game_copy = game.copy()
                if game_copy.make_move(move):
                    new_node = MCTSNode(move, node, self.player)
                    node.add_child(move, self.player)
                    node = new_node
                    path.append(node)

            # Backpropagation phase
            value = self._evaluate_position(game)
            for node in reversed(path):
                node.visit_count += 1
                node.value_sum += value

            self.nodes_created += len(path)

        # Select final move
        if root.children:
            final_child = max(root.children, key=lambda child: child.value)
            final_move = final_child.move

            self.set_game_state(game, "READY")
            print(f"[{self.name}] Nodes explored: {self.nodes_created}, Selected move: {final_move}")

            return final_move

    def _evaluate_position(self, game: GameBase) -> float:
        """Simple position evaluation - can be enhanced with neural network."""
        # Material and positional evaluation
        current_player = game.get_current_player()
        board = game.get_board_representation()

        if hasattr(game, 'STONE1'):  # Gomoku
            my_stone = game.STONE1 if current_player == Player.PLAYER1 else game.STONE2
            score = self._evaluate_gomoku(board, my_stone)
        else:  # Amazon or fallback
            score = self._simple_evaluation(game)

        # Normalize score to [-1, 1] range
        return max(-1.0, min(1.0, score))

    def _evaluate_gomoku(self, board, my_stone) -> float:
        """Gomoku position evaluation."""
        score = 0.0

        # Material count
        my_pieces = (board == my_stone).sum()

        # Check for winning patterns (5 in a row)
        # Horizontal
        for row in board:
            consecutive = 0
            for col in row:
                if col == my_stone:
                    consecutive += 1
                else:
                    consecutive = 0
                if consecutive >= 5:
                    return 1.0  # Win

        # Vertical
        for col in range(len(board[0])):
            consecutive = 0
            for row in board:
                if row[col] == my_stone:
                    consecutive += 1
                else:
                    consecutive = 0
                if consecutive >= 5:
                    return 1.0  # Win

        # Diagonal
        for i in range(-4, 5):
            consecutive = 0
            for j in range(5):
                row, col = i + j if i >= 0 else j
                if 0 <= row < len(board) and 0 <= col < len(board[0]):
                    if board[row][col] == my_stone:
                        consecutive += 1
                    else:
                        consecutive = 0
                else:
                    consecutive = 0
                if consecutive >= 5:
                    return 1.0  # Win

        # Mobility score
        mobility = len(game.get_valid_moves(self.player))

        # Material advantage
        if score < 0.9 and score > -0.9:
            return score + mobility * 0.1  # Add small mobility bonus
        else:
            return score + mobility * 0.05

    def _simple_evaluation(self, game: GameBase) -> float:
        """Very simple evaluation function for fallback."""
        try:
            current_player = game.get_current_player()
            board = game.get_board_representation()

            # Simple material difference
            if hasattr(board, 'shape'):
                player_pieces = (board == current_player.value).sum()
                total_pieces = (board != 0).sum()
                score = (player_pieces - total_pieces / 2) / (total_pieces / 2 + 1)

            # Fallback evaluation
            else:
                score = random.random() * 0.1 - 0.05  # Small random component

            # Ensure score is in reasonable range
            return max(-1.0, min(1.0, score))

        except Exception as e:
            print(f"[{self.name}] Evaluation error: {e}")
            return 0.0