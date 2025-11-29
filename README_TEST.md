# Board Game Framework - Test Version

## Quick Start

### Method 1: Simple Batch File
```cmd
chcp 65001 >nul
setlocal EnableDelayedExpansion

call start_game.bat
```

### Method 2: Direct Python
```cmd
python main.py
```

## Dependencies

Both methods require:
- Python 3.8+
- PyQt6
- NumPy
- Pygame

## Testing Your Setup

1. Run `start_game.bat` to test dependency checking
2. If all checks pass, you'll see "All dependencies available"
3. Run the batch file directly with Python
4. Try the full featured version with `python main.py`

## Issues to Check

1. **Python Path**: Make sure Python is in system PATH
2. **Dependencies**: Ensure PyQt6, NumPy, and Pygame are installed
3. **Unicode**: Console should handle Unicode characters properly

## Features

✅ **Basic Application**: Working window with Amazon's Game and Gomoku
✅ **Background Music**: 2199 music files from your M:\Converted library

## Next Steps

1. Use `python main.py` for the full featured application
2. Add your own music to `assets/music/` subdirectories:
   - ambient/ for calm gameplay
   - electronic/ for energetic sessions
   - game_theme/ for immersive gaming

## Known Limitations

- **Console Encoding**: Windows console may have Unicode encoding issues with certain characters
- **Linux Build**: The pyinstaller builds were interrupted by a missing file (likely a macOS-specific issue)

Enjoy your Board Game Framework! 🎮