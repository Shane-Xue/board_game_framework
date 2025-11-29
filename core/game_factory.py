"""
Factory for creating game instances.
"""

from typing import Dict, Type, List
from .game_base import GameBase

class GameFactory:
    """Factory class for creating game instances."""

    _games: Dict[str, Type[GameBase]] = {}

    @classmethod
    def register_game(cls, name: str, game_class: Type[GameBase]):
        """Register a game class with the factory."""
        cls._games[name] = game_class

    @classmethod
    def create_game(cls, name: str, **kwargs) -> GameBase:
        """Create an instance of the specified game."""
        if name not in cls._games:
            raise ValueError(f"Game '{name}' not registered. Available games: {list(cls._games.keys())}")
        return cls._games[name](**kwargs)

    @classmethod
    def register_game(cls, name: str, game_class: Type[GameBase]):
        """Register a game class with the factory."""
        cls._games[name] = game_class

    @classmethod
    def get_available_games(cls) -> List[str]:
        """Get a list of all available games."""
        return list(cls._games.keys())

    @classmethod
    def get_game_info(cls, name: str) -> Dict:
        """Get information about a specific game."""
        if name not in cls._games:
            raise ValueError(f"Game '{name}' not registered.")
        game_class = cls._games[name]
        return {
            'name': name,
            'class': game_class.__name__,
            'module': game_class.__module__,
            'description': getattr(game_class, '__doc__', 'No description available'),
            'default_board_size': getattr(game_class, 'DEFAULT_BOARD_SIZE', None),
        }

    @classmethod
    def get_all_games_info(cls) -> Dict[str, Dict]:
        """Get information about all registered games."""
        return {name: cls.get_game_info(name) for name in cls._games.keys()}

# Auto-register available games when module is imported
def _auto_register_games():
    """Auto-register all available games."""
    try:
        from games.amazon_game import AmazonGame
        GameFactory.register_game('amazon', AmazonGame)
    except ImportError:
        pass

    try:
        from games.gomoku_game import GomokuGame
        GameFactory.register_game('gomoku', GomokuGame)
    except ImportError:
        pass

    try:
        from games.shogi_game import ShogiGame
        GameFactory.register_game('shogi', ShogiGame)
    except ImportError:
        pass

    try:
        from games.chinese_chess_game import ChineseChessGame
        GameFactory.register_game('chinese_chess', ChineseChessGame)
    except ImportError:
        pass

    try:
        from games.chushogi_game import ChuShogiGame
        GameFactory.register_game('chushogi', ChuShogiGame)
    except ImportError:
        pass

    # Auto-register games on module import
_auto_register_games()