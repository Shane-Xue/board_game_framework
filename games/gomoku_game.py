"""
Gomoku (Five in a Row) game implementation.
Gomoku is a two-player strategy game where players take turns placing stones.
"""

from typing import List, Tuple, Optional, Any
from copy import deepcopy
import numpy as np

from core.game_base import GameBase, Player, Move, Position, GameState


class GomokuMove(Move):
    """Represents a move in Gomoku (placing a stone)."""

    def __init__(self, player: Player, position: Position):
        super().__init__(player, position)
        self.position = position

    def __repr__(self) -> str:
        return f"GomokuMove({self.player}, {self.position})"


class GomokuGame(GameBase):
    """
    Gomoku (Five in a Row) implementation.

    Rules:
    - Players take turns placing stones on the board
    - First player to get 5 stones in a row (horizontal, vertical, or diagonal) wins
    - Standard board sizes: 15x15 or 19x19
    """

    DEFAULT_BOARD_SIZE = (15, 15)  # Standard Gomoku is played on 15x15

    # Stone types
    EMPTY = 0
    STONE1 = 1  # Player 1 (Black traditionally, but we'll use Black)
    STONE2 = 2  # Player 2 (White traditionally)

    # Win condition
    WIN_LENGTH = 5

    def __init__(self, board_size: Tuple[int, int] = (15, 15)):
        super().__init__(board_size)
        self._move_cache: dict = {}
        self._win_cache: dict = {}

    def _initialize_board(self) -> np.ndarray:
        """Initialize the Gomoku board."""
        return np.zeros(self.board_size, dtype=int)

    def get_valid_moves(self, player: Player = None) -> List[GomokuMove]:
        """Get all valid moves for the given player."""
        if player is None:
            player = self.current_player

        # Check cache first
        cache_key = (player, tuple(self._board.tobytes()))
        if cache_key in self._move_cache:
            return self._move_cache[cache_key]

        # Get all empty squares
        empty_positions = np.where(self._board == self.EMPTY)
        moves = []

        for row, col in zip(empty_positions[0], empty_positions[1]):
            position = Position(row, col)
            moves.append(GomokuMove(player, position))

        # Cache the results
        self._move_cache[cache_key] = moves
        return moves

    def make_move(self, move: Move) -> bool:
        """Make a move on the board."""
        if not isinstance(move, GomokuMove):
            return False

        if not self.is_valid_move(move):
            return False

        # Clear cache since board will change
        self._move_cache.clear()
        self._win_cache.clear()

        # Place stone
        stone_type = self.STONE1 if move.player == Player.PLAYER1 else self.STONE2
        self._board[move.position.row, move.position.col] = stone_type

        # Add to move history
        self.move_history.append(move)

        # Check for win
        if self._check_win(move.position, stone_type):
            self.game_state = GameState.PLAYER1_WIN if move.player == Player.PLAYER1 else GameState.PLAYER2_WIN
        elif self._is_board_full():
            self.game_state = GameState.DRAW

        # Switch player
        self.switch_player()

        return True

    def undo_move(self, move: Move) -> bool:
        """Undo a move."""
        if not isinstance(move, GomokuMove):
            return False

        # Clear cache
        self._move_cache.clear()
        self._win_cache.clear()

        # Remove stone
        self._board[move.position.row, move.position.col] = self.EMPTY

        # Remove from move history
        if self.move_history:
            self.move_history.pop()

        # Reset game state to ongoing
        self.game_state = GameState.ONGOING

        # Switch player back
        self.switch_player()

        return True

    def is_valid_move(self, move: Move) -> bool:
        """Check if a move is valid."""
        if not isinstance(move, GomokuMove):
            return False

        if move.player != self.current_player:
            return False

        # Check if position is on board and empty
        if not self.is_position_on_board(move.position):
            return False

        return self._board[move.position.row, move.position.col] == self.EMPTY

    def evaluate_position(self, player: Player) -> float:
        """Evaluate the current position for the given player."""
        if self.is_game_over():
            if self.game_state == GameState.PLAYER1_WIN:
                return 100000.0 if player == Player.PLAYER1 else -100000.0
            elif self.game_state == GameState.PLAYER2_WIN:
                return 100000.0 if player == Player.PLAYER2 else -100000.0
            else:  # Draw
                return 0.0

        my_stone = self.STONE1 if player == Player.PLAYER1 else self.STONE2
        opp_stone = self.STONE2 if player == Player.PLAYER1 else self.STONE1

        # CRITICAL FIX: Check for immediate wins
        win_score = self._check_immediate_wins(player, my_stone)
        if win_score != 0:
            return win_score

        # CRITICAL FIX: Check opponent immediate wins (must block)
        opponent = Player.PLAYER2 if player == Player.PLAYER1 else Player.PLAYER1
        opp_win_score = self._check_immediate_wins(opponent, opp_stone)
        if opp_win_score != 0:
            return -opp_win_score * 0.9  # Block opponent's win

        my_score = 0
        opp_score = 0
        center_row, center_col = self.board_size[0] // 2, self.board_size[1] // 2

        # Evaluate all patterns with positional bonuses
        for row in range(self.board_size[0]):
            for col in range(self.board_size[1]):
                if self._board[row, col] == my_stone:
                    pos_score = self._evaluate_position_at(Position(row, col), my_stone, opp_stone)
                    # Positional bonus: center is better than edges
                    dist_from_center = abs(row - center_row) + abs(col - center_col)
                    positional_bonus = max(0, 10 - dist_from_center)
                    my_score += pos_score + positional_bonus
                elif self._board[row, col] == opp_stone:
                    pos_score = self._evaluate_position_at(Position(row, col), opp_stone, my_stone)
                    dist_from_center = abs(row - center_row) + abs(col - center_col)
                    positional_bonus = max(0, 10 - dist_from_center)
                    opp_score += pos_score + positional_bonus

        # Normalize and return difference
        return (my_score - opp_score) / max(my_score + opp_score, 1) * 100

    def _check_immediate_wins(self, player: Player, stone_type: int) -> float:
        """Check if player can win immediately."""
        for row in range(self.board_size[0]):
            for col in range(self.board_size[1]):
                if self._board[row, col] == self.EMPTY:
                    # Temporarily place stone
                    self._board[row, col] = stone_type
                    can_win = self._check_win(Position(row, col), stone_type)
                    # Undo move
                    self._board[row, col] = self.EMPTY
                    if can_win:
                        return 50000.0  # High priority for winning move
        return 0.0

    def _evaluate_position_at(self, position: Position, my_stone: int, opp_stone: int) -> float:
        """Evaluate a position's pattern value."""
        score = 0

        # Check all four directions
        directions = [
            (0, 1),   # Horizontal
            (1, 0),   # Vertical
            (1, 1),   # Diagonal \
            (1, -1)   # Diagonal /
        ]

        for dr, dc in directions:
            pattern = self._get_pattern(position, dr, dc, my_stone, opp_stone)
            score += self._evaluate_pattern(pattern)

        return score

    def _get_pattern(self, position: Position, dr: int, dc: int,
                    my_stone: int, opp_stone: int, length: int = 9) -> Tuple:
        """Get a pattern centered at the position in the given direction."""
        pattern = []
        center = length // 2

        for i in range(length):
            row = position.row + (i - center) * dr
            col = position.col + (i - center) * dc

            if 0 <= row < self.board_size[0] and 0 <= col < self.board_size[1]:
                if self._board[row, col] == my_stone:
                    pattern.append('M')  # My stone
                elif self._board[row, col] == opp_stone:
                    pattern.append('O')  # Opponent stone
                else:
                    pattern.append('.')  # Empty
            else:
                pattern.append('X')  # Out of bounds

        return tuple(pattern)

    def _evaluate_pattern(self, pattern: Tuple) -> float:
        """Evaluate a pattern and return its value."""
        # Convert to string for easier matching
        pattern_str = ''.join(pattern)

        # Winning patterns
        if 'MMMMM' in pattern_str:
            return 100000

        # Open four (can win in one move)
        if '.MMMM.' in pattern_str:
            return 10000
        if 'MMMM.' in pattern_str or '.MMMM' in pattern_str:
            return 1000

        # Four with one blocked end
        if 'XMMMM.' in pattern_str or '.MMMMX' in pattern_str:
            return 500

        # Open three
        if '.MMM.' in pattern_str:
            return 500
        if 'MMM..' in pattern_str or '..MMM' in pattern_str:
            return 100

        # Three with one blocked end
        if 'XMMM.' in pattern_str or '.MMMX' in pattern_str:
            return 50

        # Open two
        if '.MM.' in pattern_str:
            return 50
        if 'MM...' in pattern_str or '...MM' in pattern_str:
            return 10

        return 1

    def get_game_state(self) -> GameState:
        """Get the current game state."""
        if self.game_state != GameState.ONGOING:
            return self.game_state

        # Check if board is full (draw)
        if self._is_board_full():
            return GameState.DRAW

        return GameState.ONGOING

    def copy(self) -> 'GomokuGame':
        """Create a deep copy of the game."""
        new_game = GomokuGame(self.board_size)
        new_game._board = self._board.copy()
        new_game.current_player = self.current_player
        new_game.game_state = self.game_state
        new_game.move_history = self.move_history.copy()
        return new_game

    def get_board_representation(self) -> np.ndarray:
        """Get a representation of the board for display purposes."""
        return self._board.copy()

    def _check_win(self, last_position: Position, stone_type: int) -> bool:
        """Check if the last move created a winning condition."""
        # Check cache first
        cache_key = (last_position.row, last_position.col, stone_type, tuple(self._board.tobytes()))
        if cache_key in self._win_cache:
            return self._win_cache[cache_key]

        # Check all four directions
        directions = [
            (0, 1),   # Horizontal
            (1, 0),   # Vertical
            (1, 1),   # Diagonal \
            (1, -1)   # Diagonal /
        ]

        for dr, dc in directions:
            if self._count_in_direction(last_position, dr, dc, stone_type) >= self.WIN_LENGTH:
                self._win_cache[cache_key] = True
                return True

        self._win_cache[cache_key] = False
        return False

    def _count_in_direction(self, position: Position, dr: int, dc: int, stone_type: int) -> int:
        """Count consecutive stones in a direction."""
        count = 1  # Count the stone at position

        # Count forward direction
        row, col = position.row + dr, position.col + dc
        while (0 <= row < self.board_size[0] and
               0 <= col < self.board_size[1] and
               self._board[row, col] == stone_type):
            count += 1
            row += dr
            col += dc

        # Count backward direction
        row, col = position.row - dr, position.col - dc
        while (0 <= row < self.board_size[0] and
               0 <= col < self.board_size[1] and
               self._board[row, col] == stone_type):
            count += 1
            row -= dr
            col -= dc

        return count

    def _is_board_full(self) -> bool:
        """Check if the board is full."""
        return np.all(self._board != self.EMPTY)

    def get_last_move(self) -> Optional[GomokuMove]:
        """Get the last move made."""
        if self.move_history:
            return self.move_history[-1]
        return None

    def get_stone_positions(self, player: Player) -> List[Position]:
        """Get positions of all stones for the given player."""
        stone_type = self.STONE1 if player == Player.PLAYER1 else self.STONE2
        positions = np.where(self._board == stone_type)
        return [Position(row, col) for row, col in zip(positions[0], positions[1])]

    def reset(self):
        """Reset the game to initial state."""
        super().reset()
        self._move_cache.clear()
        self._win_cache.clear()

    def __str__(self) -> str:
        """String representation of the board."""
        symbols = {
            self.EMPTY: '.',
            self.STONE1: 'B',  # Black
            self.STONE2: 'W'   # White
        }

        board_str = "   " + " ".join(f"{i:2}" for i in range(self.board_size[1])) + "\n"
        for row in range(self.board_size[0]):
            board_str += f"{row:2} "
            for col in range(self.board_size[1]):
                cell = self._board[row, col]
                board_str += f" {symbols[cell]}"
            board_str += "\n"

        return board_str

    def get_moves_around_last_move(self, distance: int = 2) -> List[GomokuMove]:
        """Get valid moves around the last move for more efficient AI."""
        if not self.move_history:
            # First move, play near center
            center_row, center_col = self.board_size[0] // 2, self.board_size[1] // 2
            center_pos = Position(center_row, center_col)
            if self._board[center_row, center_col] == self.EMPTY:
                return [GomokuMove(self.current_player, center_pos)]
            return self.get_valid_moves()

        last_move = self.get_last_move()
        if not last_move:
            return self.get_valid_moves()

        moves = []
        center = last_move.position

        # Get moves within distance of last move
        for row in range(max(0, center.row - distance), min(self.board_size[0], center.row + distance + 1)):
            for col in range(max(0, center.col - distance), min(self.board_size[1], center.col + distance + 1)):
                if self._board[row, col] == self.EMPTY:
                    position = Position(row, col)
                    moves.append(GomokuMove(self.current_player, position))

        # If no nearby moves, get all valid moves
        if not moves:
            moves = self.get_valid_moves()

        return moves