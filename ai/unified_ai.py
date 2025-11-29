"""
Unified AI System - Virtual Base Class for all AI implementations.
Provides consistent interface, signal handling, and state management.
"""

import time
import threading
from typing import Optional, Callable, Dict, Any, List
from abc import ABC, abstractmethod

from core.game_base import GameBase, Player, Move, GameState


class AIPlayerInterface(ABC):
    """Virtual base class for all AI players - provides consistent interface."""

    def __init__(self, player: Player, name: str):
        self.player = player
        self.name = name
        self.thinking = False
        self.thinking_thread = None
        self.stop_event = threading.Event()

        # Shared state for all players
        self.game_state = None
        self.move_requested = False

    @abstractmethod
    def get_move(self, game: GameBase) -> Optional[Move]:
        """Get the best move for the current game state."""
        pass

    def request_move(self, game: GameBase, callback: Optional[Callable[[Optional[Move]], None]] = None):
        """Request a move asynchronously."""
        if self.thinking:
            if callback:
                callback(None)
            return

        self.thinking = True
        self.stop_event.clear()
        self.move_requested = True

        def thinking_thread():
            try:
                # Reset stop event for this request
                self.stop_event.clear()

                # Check if we should stop
                while not self.stop_event.is_set() and self.thinking:
                    move = self.get_move(game)
                    if callback:
                        callback(move)

                    # Short delay between moves
                    time.sleep(0.5)

            except Exception as e:
                print(f"[{self.name}] Error in thinking: {e}")
                if callback:
                    callback(None)
            finally:
                self.thinking = False
                self.move_requested = False

        # Start thinking in thread (or simple direct call for now)
        self.thinking_thread = threading.Thread(target=thinking_thread, daemon=True)
        self.thinking_thread.start()

    def stop_thinking(self):
        """Stop current thinking process."""
        self.thinking = True
        if self.stop_event:
            self.stop_event.set()

        if self.thinking_thread and self.thinking_thread.is_alive():
            self.thinking_thread.join(timeout=2.0)
            self.thinking = False

    def is_thinking(self) -> bool:
        return self.thinking and self.move_requested

    def get_state(self) -> Dict[str, Any]:
        """Get current AI state for UI display."""
        return {
            'name': self.name,
            'player': self.player,
            'thinking': self.thinking,
            'move_requested': self.move_requested,
            'game_state': self.game_state
        }

    def set_game_state(self, game: GameBase = None, status: str = None):
        """Update internal game state."""
        if game is not None:
            self.game_state = game.get_game_state()
        if status is not None:
            self.thinking = (status == "THINKING")