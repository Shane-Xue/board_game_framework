"""
Advanced Minimax AI with Alpha-Beta Pruning and Iterative Deepening.
Built on unified AI interface for consistent behavior.
"""

import time
import threading
from typing import Optional, List, Tuple, Dict, Any
from .unified_ai import AIPlayerInterface
from core.game_base import GameBase, Player, Move


class AlphaBetaNode:
    """Node for alpha-beta pruning search."""

    def __init__(self, move: Move, score: float):
        self.move = move
        self.score = score
        self.children = []
        self.best_child = None
        self.alpha = -1.0  # Will be set based on player

    def add_child(self, node: 'AlphaBetaNode'):
        self.children.append(node)

    def update_best_child(self):
        if self.children:
            self.best_child = max(self.children, key=lambda child: child.score)


class AdvancedMinimaxAI(AIPlayerInterface):
    """Advanced Minimax AI with alpha-beta pruning and iterative deepening."""

    def __init__(self, player: Player, max_depth: int = 6, name: str = "AdvancedMinimax"):
        super().__init__(player, name)
        self.max_depth = max_depth
        self.nodes_explored = 0
        self.cutoffs_applied = 0

    def get_move(self, game: GameBase) -> Optional[Move]:
        """Get best move using alpha-beta pruning."""
        if game.is_game_over():
            return None

        start_time = time.time()
        self.set_game_state(game, "THINKING")

        # Set alpha based on player
        alpha = 1.0 if self.player == Player.PLAYER1 else -1.0

        # Iterative deepening
        best_move = None
        for depth in range(1, self.max_depth + 1):
            score, move = self._alpha_beta_search(game, depth, alpha, float('-inf'), float('inf'))
            if move is not None:
                best_move = move
                # Print depth reached for debugging
                print(f"[{self.name}] Depth {depth}: score={score:.2f}, move={move}")

        self.nodes_explored = self.get_nodes_count()

        end_time = time.time()
        self.set_game_state(game, "READY")

        if best_move:
            print(f"[{self.name}] Final move: {best_move}, nodes: {self.nodes_explored}, time: {end_time-start_time:.2f}s")
            return best_move
        return None

    def _alpha_beta_search(self, game: GameBase, depth: int, alpha: float,
                       beta: float) -> Tuple[float, Optional[Move]]:
        """Alpha-beta pruning algorithm."""
        best_score = beta
        best_move = None

        def search_recursive(current_depth: int, current_alpha: float, current_beta: float) -> Tuple[float, Optional[Move]]:
            if current_depth == 0 or game.is_game_over():
                return self._evaluate_position(game), None

            current_player = game.get_current_player()

            # Check if it's our turn
            is_maximizing = (current_player == self.player)

            if is_maximizing:
                current_alpha = max(current_alpha, alpha)
            else:
                current_alpha = min(current_beta, alpha)

            valid_moves = game.get_valid_moves(current_player)
            if not valid_moves:
                return beta, None

            # Order moves for better pruning
            ordered_moves = self._order_moves_for_search(valid_moves, game)

            for move in ordered_moves:
                # Make move
                if not game.make_move(move):
                    continue

                # Evaluate position
                score = self._evaluate_position(game)

                # Alpha-beta cutoff
                if is_maximizing:
                    new_beta = min(beta, score)
                    if score >= new_beta:
                        game.undo_move()
                        return beta, None
                else:
                    new_alpha = max(alpha, score)
                    if score <= new_alpha:
                        game.undo_move()
                        return alpha, None

                # Recursive search
                new_alpha, new_beta = current_alpha, current_beta
                child_score, child_move = search_recursive(current_depth - 1, new_alpha, new_beta)

                # Update best score
                if is_maximizing and child_score > best_score:
                    best_score = child_score
                    best_move = child_move
                elif not is_maximizing and child_score < best_score:
                    best_score = child_score
                    child_score, best_move = search_recursive(current_depth - 1, new_alpha, new_beta)

                # Undo move for next iteration
                game.undo_move()

            return best_score, best_move

        return search_recursive(depth, alpha, beta)

    def _order_moves_for_search(self, moves: List[Move], game: GameBase) -> List[Move]:
        """Order moves for better alpha-beta pruning."""
        # Simple implementation - can be enhanced per game type
        if hasattr(moves[0], 'position'):
            # For games with position-based moves
            return sorted(moves, key=lambda m: (m.position.row, m.position.col))
        else:
            # For other move types
            return moves

    def _evaluate_position(self, game: GameBase) -> float:
        """Simple position evaluation."""
        if hasattr(game, 'get_score'):
            return game.get_score(self.player)

        # Fallback evaluation
        return self._simple_evaluation(game)

    def _simple_evaluation(self, game: GameBase) -> float:
        """Simple evaluation function."""
        current_player = game.get_current_player()
        board = game.get_board_representation()

        if hasattr(board, 'shape'):
            # Gomoku-style evaluation
            return self._evaluate_gomoku_position(board, current_player)
        else:
            # Amazon-style evaluation
            return self._evaluate_amazon_position(board, current_player)

    def _evaluate_gomoku_position(self, board, player: Player) -> float:
        """Gomoku position evaluation."""
        # Material count evaluation
        my_pieces = (board == 1 if player == Player.PLAYER1 else 2).sum()
        opp_pieces = (board == 2 if player == Player.PLAYER1 else 1).sum()

        score = (my_pieces - opp_pieces) * 10
        return score if player == Player.PLAYER1 else -score

    def _evaluate_amazon_position(self, board, player: Player) -> float:
        """Amazon position evaluation."""
        # Mobility and territory control
        valid_moves = game.get_valid_moves(player)
        mobility_score = len(valid_moves)

        # Simple material and positional evaluation
        if hasattr(board, 'shape'):
            my_pieces = (board == 1 if player == Player.PLAYER1 else 2).sum()
            score = mobility_score * 5 + my_pieces * 10
        else:
            score = mobility_score * 5

        return score if player == Player.PLAYER1 else -score

    def get_nodes_count(self) -> int:
        """Estimate nodes explored (for debugging)."""
        return self.nodes_explored