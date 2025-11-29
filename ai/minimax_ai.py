"""
Minimax AI implementation with alpha-beta pruning and multithreading support.
"""

import time
import random
from typing import Optional, List, Tuple, Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Event

from core.game_base import GameBase, Player, Move, GameState
from core.ai_interface import AIInterface


class MinimaxAI(AIInterface):
    """Minimax AI with alpha-beta pruning and iterative deepening."""

    def __init__(self, player: Player, depth: int = 4, name: str = "MinimaxAI"):
        super().__init__(player, name)
        self.depth = depth
        self.max_time = 5.0  # Maximum thinking time in seconds
        self.use_iterative_deepening = True
        self.use_quiescence_search = False
        self.transposition_table: Dict[str, Tuple[float, int, int, Optional[Move]]] = {}
        self.killer_moves: Dict[int, List[Move]] = {}
        self.stop_event = Event()
        self.nodes_searched = 0
        self.search_start_time = 0

    def set_depth(self, depth: int):
        """Set the maximum search depth."""
        self.depth = depth

    def set_time_limit(self, time_limit: float):
        """Set the maximum thinking time."""
        self.max_time = time_limit

    def get_move(self, game: GameBase) -> Optional[Move]:
        """Get the best move using minimax with alpha-beta pruning."""
        if game.is_game_over():
            return None

        self.search_start_time = time.time()
        self.nodes_searched = 0
        self.stop_event.clear()

        # Get all valid moves
        valid_moves = game.get_valid_moves(self.player)
        if not valid_moves:
            return None

        # Sort moves for better alpha-beta pruning
        valid_moves = self._sort_moves(game, valid_moves)

        # Use iterative deepening if enabled
        if self.use_iterative_deepening:
            return self._iterative_deepening(game, valid_moves)
        else:
            return self._minimax(game, self.depth, float('-inf'), float('inf'), True)[1]

    def _iterative_deepening(self, game: GameBase, valid_moves: List[Move]) -> Optional[Move]:
        """Perform iterative deepening search."""
        best_move = None

        for depth in range(1, self.depth + 1):
            if self.stop_event.is_set() or time.time() - self.search_start_time > self.max_time:
                break

            score, move = self._minimax(game, depth, float('-inf'), float('inf'), True)
            if move is not None:
                best_move = move

        return best_move

    def _minimax(self, game: GameBase, depth: int, alpha: float, beta: float, maximizing: bool) -> Tuple[float, Optional[Move]]:
        """Minimax algorithm with alpha-beta pruning."""
        # Check time limit
        if self.stop_event.is_set() or time.time() - self.search_start_time > self.max_time:
            return 0, None

        self.nodes_searched += 1

        # Check for terminal state or depth limit
        if depth == 0 or game.is_game_over():
            return self._evaluate_position(game), None

        # Get current player
        current_player = game.get_current_player()
        is_maximizing_player = (current_player == self.player)

        # Try transposition table
        board_hash = self._hash_board(game)
        if board_hash in self.transposition_table:
            tt_score, tt_depth, tt_flag, tt_move = self.transposition_table[board_hash]
            if tt_depth >= depth:
                if tt_flag == 0:  # Exact
                    return tt_score, tt_move
                elif tt_flag == 1 and tt_score > alpha:  # Lower bound
                    alpha = tt_score
                elif tt_flag == -1 and tt_score < beta:  # Upper bound
                    beta = tt_score

        # Get valid moves
        valid_moves = game.get_valid_moves(current_player)
        if not valid_moves:
            score = self._evaluate_position(game)
            self._store_transposition(board_hash, score, depth, 0, None)
            return score, None

        # Sort moves for better pruning
        valid_moves = self._sort_moves(game, valid_moves)

        best_move = None

        if is_maximizing_player:
            max_eval = float('-inf')
            for move in valid_moves:
                if self.stop_event.is_set():
                    break

                # Make move
                game_copy = game.copy()
                if game_copy.make_move(move):
                    eval_score, _ = self._minimax(game_copy, depth - 1, alpha, beta, False)
                    eval_score += self._get_move_ordering_bonus(move, depth)

                    if eval_score > max_eval:
                        max_eval = eval_score
                        best_move = move

                    alpha = max(alpha, eval_score)
                    if beta <= alpha:
                        self._store_killer_move(depth, move)
                        break  # Alpha-beta pruning

            # Store in transposition table
            flag = 0 if max_eval > alpha and max_eval < beta else 1
            self._store_transposition(board_hash, max_eval, depth, flag, best_move)

            return max_eval, best_move
        else:
            min_eval = float('inf')
            for move in valid_moves:
                if self.stop_event.is_set():
                    break

                # Make move
                game_copy = game.copy()
                if game_copy.make_move(move):
                    eval_score, _ = self._minimax(game_copy, depth - 1, alpha, beta, True)
                    eval_score -= self._get_move_ordering_bonus(move, depth)

                    if eval_score < min_eval:
                        min_eval = eval_score
                        best_move = move

                    beta = min(beta, eval_score)
                    if beta <= alpha:
                        self._store_killer_move(depth, move)
                        break  # Alpha-beta pruning

            # Store in transposition table
            flag = 0 if min_eval > alpha and min_eval < beta else -1
            self._store_transposition(board_hash, min_eval, depth, flag, best_move)

            return min_eval, best_move

    def _evaluate_position(self, game: GameBase) -> float:
        """Evaluate the current position."""
        # Use the game's own evaluation function
        base_score = game.evaluate_position(self.player)

        # Add time pressure evaluation
        time_elapsed = time.time() - self.search_start_time
        if time_elapsed > self.max_time * 0.8:
            # Hurry up - return current best evaluation
            return base_score

        # Add small randomness to avoid repetitive play
        return base_score + random.uniform(-0.1, 0.1)

    def _sort_moves(self, game: GameBase, moves: List[Move]) -> List[Move]:
        """Sort moves for better alpha-beta pruning."""
        move_scores = []

        for move in moves:
            # Prefer killer moves
            score = 0
            if move in self.killer_moves.get(self.depth, []):
                score += 1000

            # Check transposition table for move ordering
            game_copy = game.copy()
            if game_copy.make_move(move):
                board_hash = self._hash_board(game_copy)
                if board_hash in self.transposition_table:
                    tt_score, _, _, _ = self.transposition_table[board_hash]
                    score += tt_score * 100

            move_scores.append((score, move))

        # Sort by score (descending)
        move_scores.sort(key=lambda x: x[0], reverse=True)
        return [move for _, move in move_scores]

    def _get_move_ordering_bonus(self, move: Move, depth: int) -> float:
        """Get bonus for move ordering."""
        if move in self.killer_moves.get(depth, []):
            return 0.1
        return 0

    def _hash_board(self, game: GameBase) -> str:
        """Create a hash of the current board state."""
        # Simple hash implementation - can be improved
        board_repr = game.get_board_representation()
        return str(board_repr) + str(game.get_current_player())

    def _store_transposition(self, board_hash: str, score: float, depth: int, flag: int, move: Optional[Move]):
        """Store position in transposition table."""
        if len(self.transposition_table) > 100000:  # Limit table size
            self.transposition_table.clear()

        self.transposition_table[board_hash] = (score, depth, flag, move)

    def _store_killer_move(self, depth: int, move: Move):
        """Store killer move for current depth."""
        if depth not in self.killer_moves:
            self.killer_moves[depth] = []

        if move not in self.killer_moves[depth]:
            self.killer_moves[depth].append(move)
            if len(self.killer_moves[depth]) > 2:  # Keep only 2 killer moves
                self.killer_moves[depth].pop(0)

    def stop_thinking(self):
        """Stop the current thinking process."""
        super().stop_thinking()
        self.stop_event.set()

    def get_stats(self) -> Dict[str, Any]:
        """Get search statistics."""
        return {
            'nodes_searched': self.nodes_searched,
            'search_time': time.time() - self.search_start_time,
            'depth': self.depth,
            'transposition_table_size': len(self.transposition_table)
        }