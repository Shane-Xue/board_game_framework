"""
Random AI implementation for testing and demonstration.
"""

import random
from typing import Optional

from core.game_base import GameBase, Player, Move
from core.ai_interface import AIInterface


class RandomAI(AIInterface):
    """Simple random move AI."""

    def __init__(self, player: Player, name: str = "RandomAI"):
        super().__init__(player, name)

    def get_move(self, game: GameBase) -> Optional[Move]:
        """Get a random valid move."""
        if game.is_game_over():
            return None

        valid_moves = game.get_valid_moves(self.player)
        if not valid_moves:
            return None

        return random.choice(valid_moves)