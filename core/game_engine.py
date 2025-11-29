"""
Main game engine that manages game state and coordinates components.
"""

from typing import Optional, Callable, Dict, Any
from threading import Lock
import time

from .game_base import GameBase, GameState, Player, Move
from .ai_interface import AIInterface


class GameEngine:
    """Main game engine that coordinates all game components."""

    def __init__(self, game: GameBase):
        self.game = game
        self.ai_players: Dict[Player, AIInterface] = {}
        self.move_callbacks: list = []
        self.state_change_callbacks: list = []
        self.lock = Lock()
        self.last_move_time: Optional[float] = None
        self.game_time_limits: Dict[Player, Optional[float]] = {
            Player.PLAYER1: None,
            Player.PLAYER2: None
        }

    def register_ai(self, player: Player, ai: AIInterface):
        """Register an AI for a specific player."""
        with self.lock:
            self.ai_players[player] = ai

    def unregister_ai(self, player: Player):
        """Unregister an AI for a specific player."""
        with self.lock:
            if player in self.ai_players:
                del self.ai_players[player]

    def add_move_callback(self, callback: Callable[[Move], None]):
        """Add a callback that gets called when a move is made."""
        self.move_callbacks.append(callback)

    def add_state_change_callback(self, callback: Callable[[GameState], None]):
        """Add a callback that gets called when the game state changes."""
        self.state_change_callbacks.append(callback)

    def make_move(self, move: Move) -> bool:
        """Make a move and notify callbacks."""
        with self.lock:
            if self.game.is_game_over():
                return False

            if not self.game.is_valid_move(move):
                return False

            # Make the move
            if self.game.make_move(move):
                self.last_move_time = time.time()

                # Notify move callbacks
                for callback in self.move_callbacks:
                    try:
                        callback(move)
                    except Exception as e:
                        print(f"Error in move callback: {e}")

                # Check for game state change
                new_state = self.game.get_game_state()
                if new_state != self.game.game_state:
                    old_state = self.game.game_state
                    self.game.game_state = new_state

                    # Notify state change callbacks
                    for callback in self.state_change_callbacks:
                        try:
                            callback(new_state)
                        except Exception as e:
                            print(f"Error in state change callback: {e}")

                return True
            return False

    def make_ai_move(self, player: Player, callback: Optional[Callable[[Optional[Move]], None]] = None):
        """Trigger an AI move for the given player."""
        if player not in self.ai_players:
            if callback:
                callback(None)
            return

        if self.game.is_game_over():
            if callback:
                callback(None)
            return

        def ai_callback(move: Optional[Move]):
            # Make move regardless of current player check
            # The AI was requested to move for its turn
            if move:
                if self.make_move(move):
                    pass  # Move was successful
                elif callback:
                    callback(move)

        # Request move from AI
        self.ai_players[player].request_move(self.game, ai_callback)

    def get_current_player(self) -> Player:
        """Get the current player."""
        return self.game.get_current_player()

    def is_game_over(self) -> bool:
        """Check if the game is over."""
        return self.game.is_game_over()

    def get_game_state(self) -> GameState:
        """Get the current game state."""
        return self.game.get_game_state()

    def get_valid_moves(self, player: Player = None) -> list:
        """Get valid moves for the current player or specified player."""
        if player is None:
            player = self.game.get_current_player()
        return self.game.get_valid_moves(player)

    def reset(self):
        """Reset the game."""
        with self.lock:
            self.game.reset()
            self.last_move_time = None

    def set_time_limit(self, player: Player, time_limit: Optional[float]):
        """Set time limit for a player (in seconds)."""
        self.game_time_limits[player] = time_limit

    def get_move_history(self) -> list:
        """Get the move history."""
        return self.game.get_move_history()

    def undo_move(self) -> bool:
        """Undo the last move."""
        with self.lock:
            if self.game.move_history:
                last_move = self.game.move_history[-1]
                return self.game.undo_move(last_move)
            return False

    def get_board_representation(self) -> Any:
        """Get the current board representation."""
        return self.game.get_board_representation()

    def get_game_info(self) -> Dict[str, Any]:
        """Get comprehensive game information."""
        return {
            'current_player': self.game.get_current_player(),
            'game_state': self.game.get_game_state(),
            'board_size': self.game.get_board_size(),
            'move_count': len(self.game.get_move_history()),
            'valid_moves_count': len(self.get_valid_moves()),
            'last_move_time': self.last_move_time,
            'ai_players': list(self.ai_players.keys())
        }