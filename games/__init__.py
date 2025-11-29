"""
Game implementations for the board game framework.
"""

from .amazon_game import AmazonGame
from .gomoku_game import GomokuGame

# Register games with the factory
from core.game_factory import GameFactory

GameFactory.register_game("amazon", AmazonGame)
GameFactory.register_game("gomoku", GomokuGame)

__all__ = ['AmazonGame', 'GomokuGame']