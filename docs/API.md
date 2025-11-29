# API Reference

This document provides detailed API reference for the Board Game Framework.

## Core Framework

### GameBase

Abstract base class for all game implementations.

#### Methods

```python
def __init__(self, board_size: Tuple[int, int] = (8, 8))
```
Initialize a new game instance.

```python
def get_valid_moves(self, player: Player = None) -> List[Move]
```
Get all valid moves for the specified player.

```python
def make_move(self, move: Move) -> bool
```
Execute a move. Returns True if the move was valid and executed.

```python
def undo_move(self, move: Move) -> bool
```
Undo a move. Returns True if the move was successfully undone.

```python
def is_valid_move(self, move: Move) -> bool
```
Check if a move is valid according to the game rules.

```python
def evaluate_position(self, player: Player) -> float
```
Evaluate the current position for the specified player. Used by AI.

```python
def get_game_state(self) -> GameState
```
Get the current state of the game (ongoing, win, draw).

```python
def copy(self) -> 'GameBase'
```
Create a deep copy of the current game state.

```python
def get_board_representation(self) -> Any
```
Get a representation of the board for display purposes.

### GameEngine

Main coordinator for game components.

#### Methods

```python
def __init__(self, game: GameBase)
```
Initialize the game engine with a game instance.

```python
def register_ai(self, player: Player, ai: AIInterface)
```
Register an AI player for the specified player.

```python
def make_move(self, move: Move) -> bool
```
Make a move in the game.

```python
def make_ai_move(self, player: Player, callback: Callable = None)
```
Request an AI move for the specified player.

```python
def add_move_callback(self, callback: Callable[[Move], None])
```
Add a callback that gets called when a move is made.

```python
def add_state_change_callback(self, callback: Callable[[GameState], None])
```
Add a callback that gets called when the game state changes.

```python
def reset(self)
```
Reset the game to the initial state.

```python
def get_game_info(self) -> Dict[str, Any]
```
Get comprehensive game information.

### AIInterface

Abstract interface for AI implementations.

#### Methods

```python
def __init__(self, player: Player, name: str = "AI")
```
Initialize the AI for a specific player.

```python
def get_move(self, game: GameBase) -> Optional[Move]
```
Calculate and return the best move for the current position.

```python
def request_move(self, game: GameBase, callback: Callable[[Optional[Move]], None])
```
Request a move asynchronously.

```python
def stop_thinking(self)
```
Stop the current calculation process.

```python
def is_thinking(self) -> bool
```
Check if the AI is currently calculating a move.

### GameFactory

Factory for creating game instances.

#### Methods

```python
@classmethod
def register_game(cls, name: str, game_class: Type[GameBase])
```
Register a new game type.

```python
@classmethod
def create_game(cls, name: str, **kwargs) -> GameBase
```
Create an instance of the specified game.

```python
@classmethod
def get_available_games(cls) -> List[str]
```
Get a list of available game types.

```python
@classmethod
def get_game_info(cls, name: str) -> Dict
```
Get information about a specific game type.

## AI System

### MinimaxAI

Advanced AI using minimax with alpha-beta pruning.

#### Methods

```python
def __init__(self, player: Player, depth: int = 4, name: str = "MinimaxAI")
```
Initialize the minimax AI.

```python
def set_depth(self, depth: int)
```
Set the maximum search depth.

```python
def set_time_limit(self, time_limit: float)
```
Set the maximum thinking time in seconds.

```python
def get_stats(self) -> Dict[str, Any]
```
Get search statistics from the last calculation.

#### Configuration Options

- `depth`: Maximum search depth (default: 4)
- `max_time`: Maximum thinking time in seconds (default: 5.0)
- `use_iterative_deepening`: Enable iterative deepening search (default: True)
- `use_quiescence_search`: Enable quiescence search (default: False)

### RandomAI

Simple AI that makes random valid moves.

#### Methods

```python
def __init__(self, player: Player, name: str = "RandomAI")
```
Initialize the random AI.

### AITrainer

System for training AIs through self-play.

#### Methods

```python
def __init__(self, game_class, output_dir: str = "training_data")
```
Initialize the trainer for a specific game type.

```python
def train_self_play(self, num_games: int = 1000,
                   ai1_depth: int = 3, ai2_depth: int = 3,
                   progress_callback: Callable = None) -> List[Dict]
```
Train AIs by playing games against each other.

```python
def evaluate_ai(self, ai1: AIInterface, ai2: AIInterface,
               num_games: int = 100) -> Dict[str, Any]
```
Evaluate two AIs against each other.

```python
def get_training_examples(self) -> List[Dict[str, Any]]
```
Get all training examples from completed games.

## Game Implementations

### AmazonGame

Implementation of Amazon's Game.

#### Constants

```python
DEFAULT_BOARD_SIZE = (10, 10)  # Standard board size
EMPTY = 0                       # Empty square
AMAZON1 = 1                     # Player 1 amazon
AMAZON2 = 2                     # Player 2 amazon
ARROW = 3                       # Arrow/blocking square
```

#### Methods

```python
def __init__(self, board_size: Tuple[int, int] = (10, 10))
```
Initialize Amazon's Game with specified board size.

```python
def get_amazon_positions(self, player: Player) -> List[Position]
```
Get positions of all amazons for the specified player.

```python
def get_last_move(self) -> Optional[AmazonMove]
```
Get the last move made in the game.

#### AmazonMove

Represents a move in Amazon's Game.

```python
def __init__(self, player: Player,
             amazon_from: Position, amazon_to: Position, arrow_target: Position)
```
Create a new Amazon move.

### GomokuGame

Implementation of Gomoku (Five in a Row).

#### Constants

```python
DEFAULT_BOARD_SIZE = (15, 15)  # Standard board size
EMPTY = 0                       # Empty intersection
STONE1 = 1                      # Player 1 stone (black)
STONE2 = 2                      # Player 2 stone (white)
WIN_LENGTH = 5                  # Stones needed to win
```

#### Methods

```python
def __init__(self, board_size: Tuple[int, int] = (15, 15))
```
Initialize Gomoku with specified board size.

```python
def get_moves_around_last_move(self, distance: int = 2) -> List[GomokuMove]
```
Get valid moves near the last move for efficient AI.

```python
def get_stone_positions(self, player: Player) -> List[Position]
```
Get positions of all stones for the specified player.

#### GomokuMove

Represents a move in Gomoku.

```python
def __init__(self, player: Player, position: Position)
```
Create a new Gomoku move (placing a stone).

## GUI System

### GameBoard

Interactive game board widget.

#### Methods

```python
def __init__(self, game: GameBase, parent=None)
```
Initialize the game board.

```python
def set_cell_size(self, size: int)
```
Set the size of board cells.

```python
def set_selected_position(self, position: Optional[Position])
```
Set the currently selected position.

```python
def set_valid_moves(self, moves: List[Move])
```
Set the list of valid moves to highlight.

```python
def set_last_move(self, move: Optional[Move])
```
Set the last move to highlight.

```python
def set_colors(self, color_scheme: Dict[str, QColor])
```
Set custom colors for the board.

#### Signals

```python
move_requested = pyqtSignal(object)
hover_position_changed = pyqtSignal(object)
```

### MainWindow

Main application window.

#### Methods

```python
def __init__(self)
```
Initialize the main window.

```python
def start_new_game(self, settings: Dict[str, Any])
```
Start a new game with specified settings.

```python
def reset_game(self)
```
Reset the current game.

```python
def show_about_dialog(self)
```
Show the about dialog.

## Audio System

### MusicManager

Manages background music playback.

#### Methods

```python
def __init__(self)
```
Initialize the music manager.

```python
def play_background_music(self, genre: str = None)
```
Start playing background music.

```python
def stop_music(self)
```
Stop music playback.

```python
def set_volume(self, volume: float)
```
Set music volume (0.0 to 1.0).

```python
def set_genre(self, genre: str)
```
Change music genre.

```python
def get_available_genres(self) -> List[str]
```
Get list of available music genres.

### SoundEffects

Manages sound effects for game events.

#### Methods

```python
def __init__(self)
```
Initialize the sound effects manager.

```python
def play_sound(self, effect_name: str, volume_override: float = None)
```
Play a specific sound effect.

```python
def set_volume(self, volume: float)
```
Set master volume for sound effects.

```python
def enable(self, enabled: bool = True)
```
Enable or disable sound effects.

```python
def get_available_effects(self) -> List[str]
```
Get list of available sound effects.

## Data Structures

### Player

Enumeration for player representation.

```python
class Player(Enum):
    PLAYER1 = 1
    PLAYER2 = 1

    def opposite(self) -> 'Player':
        """Return the opposite player."""
```

### GameState

Enumeration for game states.

```python
class GameState(Enum):
    ONGOING = "ongoing"
    PLAYER1_WIN = "player1_win"
    PLAYER2_WIN = "player2_win"
    DRAW = "draw"
```

### Position

Represents a position on the board.

```python
def __init__(self, row: int, col: int)
```
Create a new position.

```python
def copy(self) -> 'Position'
```
Create a copy of this position.

### Move

Base class for game moves.

```python
def __init__(self, player: Player, data: Any)
```
Create a new move.

## Events and Callbacks

### Game Engine Callbacks

```python
def on_move_made(move: Move)
```
Called when a move is made.

```python
def on_game_state_changed(state: GameState)
```
Called when the game state changes.

### AI Callbacks

```python
def ai_move_callback(move: Optional[Move])
```
Called when an AI finishes calculating a move.

## Configuration

### Game Configuration

```python
game_settings = {
    'game_type': 'amazon',           # Game type
    'board_size': (10, 10),          # Board dimensions
    'player1_human': True,           # Player 1 is human
    'player1_ai_type': 'Minimax',   # AI type for player 1
    'player1_ai_depth': 3,           # AI depth for player 1
    'player2_human': False,          # Player 2 is human
    'player2_ai_type': 'Random',    # AI type for player 2
    'player2_ai_depth': 2            # AI depth for player 2
}
```

### AI Configuration

```python
ai_settings = {
    'enabled': True,                 # AI enabled
    'type': 'Minimax',              # AI algorithm
    'depth': 4,                     # Search depth
    'time_limit': 5.0,              # Time limit in seconds
}
```

### Audio Configuration

```python
audio_settings = {
    'music_enabled': True,          # Background music enabled
    'music_volume': 0.5,            # Music volume (0.0-1.0)
    'music_genre': 'ambient',       # Music genre
    'sfx_enabled': True,            # Sound effects enabled
    'sfx_volume': 0.7               # SFX volume (0.0-1.0)
}
```

## Error Handling

### Exceptions

```python
class InvalidMoveError(Exception):
    """Raised when an invalid move is attempted."""

class GameOverError(Exception):
    """Raised when attempting to move after game is over."""

class AIError(Exception):
    """Raised when AI calculation fails."""

class ConfigurationError(Exception):
    """Raised when configuration is invalid."""
```

### Error Codes

```python
ERROR_INVALID_MOVE = 1001
ERROR_GAME_OVER = 1002
ERROR_AI_TIMEOUT = 1003
ERROR_INVALID_CONFIG = 1004
```

## Performance Monitoring

### Statistics

```python
def get_performance_stats() -> Dict[str, Any]:
    return {
        'games_played': int,
        'total_thinking_time': float,
        'average_move_time': float,
        'ai_nodes_searched': int,
        'memory_usage': float,
    }
```

### Profiling

```python
def enable_profiling():
    """Enable performance profiling."""

def get_profiling_data() -> Dict:
    """Get collected profiling data."""
```