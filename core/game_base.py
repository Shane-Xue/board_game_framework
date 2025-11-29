"""
Abstract base classes for board game implementations.
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import List, Tuple, Optional, Any, Dict
import copy


class Player(Enum):
    """Represents a player in the game."""
    PLAYER1 = 1
    PLAYER2 = 2

    def opposite(self) -> 'Player':
        """Return the opposite player."""
        return Player.PLAYER2 if self == Player.PLAYER1 else Player.PLAYER1


class GameState(Enum):
    """Represents the current state of the game."""
    ONGOING = "ongoing"
    PLAYER1_WIN = "player1_win"
    PLAYER2_WIN = "player2_win"
    DRAW = "draw"


class Position:
    """Represents a position on the game board."""

    def __init__(self, row: int, col: int):
        self.row = row
        self.col = col

    def __eq__(self, other) -> bool:
        return isinstance(other, Position) and self.row == other.row and self.col == other.col

    def __hash__(self) -> int:
        return hash((self.row, self.col))

    def __repr__(self) -> str:
        return f"Position({self.row}, {self.col})"

    def copy(self) -> 'Position':
        """Create a copy of this position."""
        return Position(self.row, self.col)


class Move:
    """Represents a move in the game."""

    def __init__(self, player: Player, data: Any):
        self.player = player
        self.data = data  # Game-specific move data

    def __repr__(self) -> str:
        return f"Move({self.player}, {self.data})"


class GameBase(ABC):
    """Abstract base class for all board games."""

    def __init__(self, board_size: Tuple[int, int] = (8, 8)):
        self.board_size = board_size
        self.current_player = Player.PLAYER1
        self.game_state = GameState.ONGOING
        self.move_history: List[Move] = []
        self._board = self._initialize_board()

    @abstractmethod
    def _initialize_board(self) -> Any:
        """Initialize the game board. Returns game-specific board representation."""
        pass

    @abstractmethod
    def get_valid_moves(self, player: Player = None) -> List[Move]:
        """Get all valid moves for the given player."""
        pass

    @abstractmethod
    def make_move(self, move: Move) -> bool:
        """Make a move. Returns True if move was valid and made."""
        pass

    @abstractmethod
    def undo_move(self, move: Move) -> bool:
        """Undo a move. Returns True if move was undone."""
        pass

    @abstractmethod
    def is_valid_move(self, move: Move) -> bool:
        """Check if a move is valid."""
        pass

    @abstractmethod
    def evaluate_position(self, player: Player) -> float:
        """Evaluate the current position for the given player. Used by AI."""
        pass

    @abstractmethod
    def get_game_state(self) -> GameState:
        """Get the current game state."""
        pass

    @abstractmethod
    def copy(self) -> 'GameBase':
        """Create a deep copy of the game."""
        pass

    @abstractmethod
    def get_board_representation(self) -> Any:
        """Get a representation of the board for display purposes."""
        pass

    def get_current_player(self) -> Player:
        """Get the current player."""
        return self.current_player

    def switch_player(self):
        """Switch the current player."""
        self.current_player = self.current_player.opposite()

    def is_game_over(self) -> bool:
        """Check if the game is over."""
        return self.game_state != GameState.ONGOING

    def get_move_history(self) -> List[Move]:
        """Get the move history."""
        return self.move_history.copy()

    def reset(self):
        """Reset the game to initial state."""
        self.current_player = Player.PLAYER1
        self.game_state = GameState.ONGOING
        self.move_history.clear()
        self._board = self._initialize_board()

    def get_board_size(self) -> Tuple[int, int]:
        """Get the board size."""
        return self.board_size

    def is_position_on_board(self, position: Position) -> bool:
        """Check if a position is on the board."""
        return (0 <= position.row < self.board_size[0] and
                0 <= position.col < self.board_size[1])