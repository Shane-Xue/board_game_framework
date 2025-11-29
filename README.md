# Board Game Framework

A portable, multithreaded board game framework with GUI, AI, and extensible game implementations.

## Features

- **Portable Framework**: Easy-to-extend architecture for multiple board games
- **Multithreaded AI**: Non-blocking AI with adjustable difficulty levels
- **Cross-platform GUI**: Modern interface using PyQt6
- **Background Music**: Immersive gaming experience
- **Self-Play Training**: AI can improve by playing against itself
- **Static Packaging**: Distributable executables without Python dependencies

## Currently Supported Games

- **Amazon's Game** (main implementation)
- **Gomoku** (demonstration of extensibility)

## Architecture

```
board_game_framework/
├── core/                   # Core framework classes
├── games/                  # Game implementations
├── ai/                     # AI engine and algorithms
├── gui/                    # User interface components
├── audio/                  # Music and sound effects
├── utils/                  # Utilities and helpers
└── training/               # Self-play training system
```

## Requirements

- Python 3.8+
- PyQt6
- NumPy
- PyInstaller (for packaging)
- pygame (for audio)

## Quick Start

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python main.py
   ```

## Building Static Executable

Windows:
```powershell
.\scripts\build.ps1
```

Linux/Mac:
```bash
chmod +x scripts/build.sh
./scripts/build.sh
```

## Game Rules

### Amazon's Game
- Two players control 4 amazons each
- Amazons move like chess queens
- After moving, an amazon shoots an arrow to block a square
- No amazon can cross a blocked square or arrow
- Last player to make a valid move wins

### Gomoku
- Two players take turns placing stones
- First to get 5 in a row (horizontal, vertical, or diagonal) wins
- Played on a 15x15 or 19x19 board

## License

MIT License - see LICENSE file for details.