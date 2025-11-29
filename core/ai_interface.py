"""
Abstract interface for AI players.
"""

from abc import ABC, abstractmethod
from typing import Optional, Callable
from threading import Event
import time

from .game_base import GameBase, Player, Move

from threading import Thread, Event

try:
    from PyQt6.QtCore import QThread, pyqtSignal, QObject
    QT_AVAILABLE = True
except ImportError:
    QT_AVAILABLE = False


class AIInterface(ABC):
    """Abstract interface for AI players."""

    def __init__(self, player: Player, name: str = "AI"):
        self.player = player
        self.name = name
        self.thinking = False
        self.current_thread = None
        self.stop_event = Event()

    @abstractmethod
    def get_move(self, game: GameBase) -> Optional[Move]:
        """Get the best move for the given game state."""
        pass

    def request_move(self, game: GameBase, callback: Callable[[Optional[Move]], None]):
        """Request a move asynchronously and call the callback when ready."""
        if self.thinking:
            callback(None)
            return

        def think():
            self.thinking = True
            self.stop_event.clear()

            try:
                # Check if we should stop
                if self.stop_event.is_set():
                    callback(None)
                    return

                # Get the move
                move = self.get_move(game)

                # Check if we should stop again (in case move took long)
                if self.stop_event.is_set():
                    callback(None)
                    return

                # Call the callback with the move
                callback(move)

            except Exception as e:
                print(f"AI {self.name} error: {e}")
                callback(None)
            finally:
                self.thinking = False
                self.current_thread = None

        # Use a simple approach to avoid QBasicTimer issues
        # Note: QBasicTimer warnings are harmless in this context
        self.current_thread = Thread(target=think, daemon=True)
        self.current_thread.start()

    def stop_thinking(self):
        """Stop the current thinking process."""
        if self.thinking and self.current_thread:
            self.stop_event.set()
            self.current_thread.join(timeout=1.0)
            self.thinking = False

    def is_thinking(self) -> bool:
        """Check if the AI is currently thinking."""
        return self.thinking

    def get_name(self) -> str:
        """Get the AI name."""
        return self.name

    def set_name(self, name: str):
        """Set the AI name."""
        self.name = name