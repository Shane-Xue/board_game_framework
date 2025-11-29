# User Guide

This guide helps you get started with the Board Game Framework.

## Installation

### System Requirements

- **Operating System**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python**: 3.8 or higher
- **Memory**: 2GB RAM minimum (4GB recommended)
- **Storage**: 500MB free space for installation
- **Graphics**: Graphics card with OpenGL 2.0+ support

### Installing from Source

1. **Clone or download the project:**
   ```bash
   git clone <repository-url>
   cd board_game_framework
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # Linux/macOS
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python main.py
   ```

### Installing from Pre-built Executable

1. **Download the appropriate package:**
   - Windows: `BoardGameFramework-v1.0.0-x64.zip`
   - macOS: `BoardGameFramework-v1.0.0-arm64.tar.gz`
   - Linux: `BoardGameFramework-v1.0.0-x64.tar.gz`

2. **Extract the package:**
   ```bash
   unzip BoardGameFramework-v1.0.0-x64.zip  # Windows
   tar -xzf BoardGameFramework-v1.0.0-x64.tar.gz  # Linux/macOS
   ```

3. **Run the application:**
   - Windows: Double-click `run.bat` or `BoardGameFramework.exe`
   - Linux/macOS: Run `./run.sh` or `./BoardGameFramework`

## Getting Started

### First Game

1. **Launch the application** and click **New Game** from the **Game** menu.

2. **Configure your game:**
   - **Game Type**: Choose between Amazon's Game or Gomoku
   - **Board Size**: Adjust the board dimensions
   - **Player Settings**: Set human/AI players and difficulty

3. **Start playing!** The game board will appear and you can begin making moves.

### Basic Controls

#### Game Controls

- **New Game**: Start a fresh game with new settings
- **Reset Game**: Restart the current game with same settings
- **Undo Move**: Take back the last move (for both human and AI)
- **Resign**: Give up the current game
- **Pass**: Pass your turn (in games that support it)

#### Board Interaction

- **Click**: Select pieces and make moves
- **Right-click**: Cancel current selection
- **Scroll**: Zoom in/out on the board
- **Hover**: Highlight positions and show move hints

### Playing Amazon's Game

#### Rules

Amazon's Game is played on a 10×10 board with each player controlling 4 amazons (queen-like pieces).

**Objective**: Be the last player to make a valid move.

**How to Play:**
1. **Move an Amazon**: Move one amazon like a chess queen (any distance horizontally, vertically, or diagonally)
2. **Shoot an Arrow**: After moving, shoot an arrow to any reachable square
3. **Block Squares**: Arrows permanently block squares for movement
4. **Winning**: The player who cannot move loses

**Strategy Tips:**
- Control territory while limiting opponent mobility
- Create safe paths for your amazons
- Use arrows to divide the board
- Plan moves several turns ahead

#### Controls

1. **Select Amazon**: Click on one of your amazons (white pieces for Player 1)
2. **Choose Destination**: Click on a highlighted valid square to move
3. **Shoot Arrow**: Click on a highlighted square to place the blocking arrow
4. **Complete Turn**: The move is executed and play passes to opponent

#### Visual Indicators

- **Green Dots**: Valid move destinations
- **Yellow Highlight**: Currently selected amazon
- **Orange Circles**: Last move made
- **Gray Squares**: Blocked squares (arrows)

### Playing Gomoku

#### Rules

Gomoku (Five in a Row) is played on a 15×15 board where players place stones to form lines of five.

**Objective**: Be the first player to create a line of exactly 5 stones in any direction.

**How to Play:**
1. **Place Stones**: Players alternate placing stones on empty intersections
2. **Form Lines**: Create horizontal, vertical, or diagonal lines of 5 stones
3. **Win**: First player to create a 5-stone line wins
4. **Draw**: If the board fills up with no winner, it's a draw

**Strategy Tips:**
- Balance offense and defense
- Watch for opponent's threats (3-in-a-row, 4-in-a-row)
- Create multiple threats simultaneously
- Control the center of the board

#### Controls

1. **Place Stone**: Click on any empty intersection to place your stone
2. **Observe Patterns**: The game automatically highlights potential winning lines
3. **Plan Ahead**: Consider opponent's possible responses

#### Visual Indicators

- **Black Stones**: Player 1 (traditional first player)
- **White Stones**: Player 2
- **Orange Highlight**: Last stone placed
- **Grid Lines**: Board intersections for stone placement

## AI Configuration

### AI Types

#### Random AI
- **Description**: Makes random valid moves
- **Difficulty**: Easy
- **Speed**: Very fast
- **Best for**: Learning game rules, casual play

#### Minimax AI
- **Description**: Uses minimax algorithm with alpha-beta pruning
- **Difficulty**: Adjustable via search depth
- **Speed**: Variable (depends on depth and position complexity)
- **Best for**: Challenging gameplay, learning strategy

### AI Settings

#### Search Depth
- **Range**: 1-6 levels
- **Effect**: Higher depth = stronger AI but slower thinking
- **Recommendations**:
  - Beginner: Depth 2-3
  - Intermediate: Depth 3-4
  - Advanced: Depth 4-5
  - Expert: Depth 5-6

#### Time Limit
- **Range**: 1-30 seconds
- **Effect**: Maximum time AI can spend thinking per move
- **Usage**: Useful for time controls and faster games

### Customizing AI Difficulty

1. **Open Control Panel**: Click the **AI** tab in the right panel
2. **Select Player**: Choose Player 1 or Player 2 settings
3. **Configure Settings**:
   - Enable/disable AI for each player
   - Select AI type (Random/Minimax)
   - Set search depth
   - Adjust time limits
4. **Apply Settings**: Click **Apply AI Settings**

## Audio Settings

### Background Music

#### Music Types
- **Classical**: Traditional instrumental pieces
- **Ambient**: Calming, atmospheric music
- **Electronic**: Modern electronic compositions
- **Game Theme**: Gaming-specific soundtracks

#### Music Controls
1. **Enable/Disable**: Toggle background music on/off
2. **Volume**: Adjust music volume (0-100%)
3. **Genre Selection**: Choose music type
4. **Track Control**: Skip to next track

### Sound Effects

#### Available Effects
- **Move**: Piece movement sounds
- **Capture**: Piece capture sounds
- **Illegal Move**: Error notification sounds
- **Game Over**: Victory/defeat sounds
- **UI Clicks**: Interface interaction sounds
- **Arrow Shoot** (Amazon's Game specific)
- **Stone Place** (Gomoku specific)

#### Sound Effect Controls
1. **Enable/Disable**: Toggle sound effects on/off
2. **Volume**: Adjust effect volume (0-100%)
3. **Mute**: Silent mode for all audio

## Game Statistics

### Tracking Information

The framework tracks various statistics to help you improve:

#### Game Statistics
- **Total Games**: Number of games played
- **Player 1 Wins**: Games won by Player 1
- **Player 2 Wins**: Games won by Player 2
- **Draws**: Games ending in a draw
- **Average Moves**: Average moves per game

#### AI Performance
- **Nodes Searched**: Number of positions analyzed
- **Search Time**: Time spent thinking per move
- **Search Depth**: Actual search depth achieved
- **Transposition Table Size**: Memory used for position caching

### Viewing Statistics

1. **Open Statistics Tab**: Click **Stats** in the control panel
2. **Review Data**: Examine your performance metrics
3. **Reset Statistics**: Clear all accumulated data
4. **Export Data**: Save statistics to file (future feature)

## AI Training

### Self-Play Training

Train AI by having it play against itself.

#### Training Setup

1. **Open Training Dialog**: **AI** → **Training Mode**
2. **Configure Training**:
   - **Number of Games**: How many self-play games to run
   - **AI Depths**: Search depths for both AI players
   - **Concurrent Games**: Number of games to simulate simultaneously
3. **Start Training**: Click **Start Training**

#### Training Progress

- **Progress Bar**: Shows training completion percentage
- **Game Count**: Current number of games completed
- **Performance Stats**: Win rates and move statistics
- **Stop Training**: Cancel training early

#### Training Results

After training completes:
- **Statistics**: Win/loss/draw ratios
- **Move Analysis**: Common patterns and strategies
- **Training Data**: Saved for future AI improvement

## Advanced Features

### Custom Game Configurations

#### Board Sizes
- **Amazon's Game**: 8×8 to 20×20 (standard: 10×10)
- **Gomoku**: 9×9 to 19×19 (standard: 15×15)

#### Custom Rules
The framework can be extended to support:
- Different win conditions
- Special pieces or moves
- Modified starting positions
- Time controls

### Save and Load Games

#### Save Game
1. **Save Current Game**: **Game** → **Save Game**
2. **Choose Location**: Select save location and filename
3. **Game State**: Current board position, move history, and settings saved

#### Load Game
1. **Load Previous Game**: **Game** → **Load Game**
2. **Select File**: Choose saved game file
3. **Resume Play**: Continue from saved position

### Keyboard Shortcuts

#### General Shortcuts
- **Ctrl+N**: New Game
- **Ctrl+R**: Reset Game
- **Ctrl+Q**: Exit Application
- **F1**: Help
- **F11**: Toggle Fullscreen

#### Game Shortcuts
- **Ctrl+Z**: Undo Move
- **Space**: Pass Turn (when available)
- **Escape**: Cancel current selection

#### UI Shortcuts
- **Tab**: Switch between UI panels
- **+/-**: Zoom in/out
- **Arrow Keys**: Navigate board (when applicable)

## Troubleshooting

### Common Issues

#### Application Won't Start
**Problem**: Double-clicking executable does nothing
**Solutions**:
- Check if Python is installed (source version)
- Verify all dependencies are installed
- Try running from command line for error messages
- Check system requirements

#### AI Thinking Too Long
**Problem**: AI takes very long to make moves
**Solutions**:
- Reduce AI search depth
- Set shorter time limits
- Use Random AI for faster games
- Close other applications to free CPU resources

#### Audio Not Working
**Problem**: No music or sound effects
**Solutions**:
- Check if audio is enabled in settings
- Verify system audio is not muted
- Install audio drivers if missing
- Try different audio output devices

#### Performance Issues
**Problem**: Slow or laggy interface
**Solutions**:
- Reduce board size
- Lower AI search depth
- Close other applications
- Update graphics drivers
- Disable visual effects

#### Crashes or Errors
**Problem**: Application crashes with error message
**Solutions**:
- Note the error message
- Check system compatibility
- Reinstall the application
- Report issue with system details

### Getting Help

#### Documentation
- **User Guide**: This document
- **API Reference**: For developers
- **Architecture Guide**: System design details

#### Support Channels
- **GitHub Issues**: Report bugs and feature requests
- **Community Forum**: Get help from other users
- **Email Support**: Direct contact for technical issues

#### Debug Information

To help diagnose issues, collect this information:
1. **System Information**: OS, version, hardware specs
2. **Python Version**: `python --version` (source install)
3. **Error Messages**: Exact text of any error dialogs
4. **Reproduction Steps**: How to reproduce the issue

## Tips and Tricks

### Gameplay Tips

#### Amazon's Game
- **Corner Control**: Corners are strong positions
- **Mobility is Key**: Keep your amazons mobile
- **Arrow Placement**: Use arrows strategically to divide the board
- **Think Ahead**: Plan your amazon positions several moves ahead

#### Gomoku
- **Center Control**: The center offers the most opportunities
- **Multiple Threats**: Create two threats at once
- **Defense First**: Block opponent's 3-in-a-row threats
- **Pattern Recognition**: Learn common winning patterns

### UI Tips
- **Zoom**: Use mouse wheel to zoom for better visibility
- **Hints**: Enable move hints to learn valid moves
- **Themes**: Customize colors for better contrast
- **Save Often**: Save games in progress to avoid losing progress

### Performance Tips
- **Background Apps**: Close unnecessary applications
- **AI Settings**: Adjust AI depth for your hardware
- **Visual Effects**: Disable animations on slower systems
- **Board Size**: Smaller boards run faster

### Learning Tips
- **Start Easy**: Begin with Random AI to learn rules
- **Gradual Difficulty**: Increase AI depth as you improve
- **Review Games**: Watch AI vs AI games to learn strategies
- **Practice**: Regular play improves pattern recognition

## Keyboard Commands Reference

### Game Controls
| Command | Shortcut | Description |
|---------|----------|-------------|
| New Game | Ctrl+N | Start a new game |
| Reset Game | Ctrl+R | Reset current game |
| Undo Move | Ctrl+Z | Undo last move |
| Quit | Ctrl+Q | Exit application |
| Pass Turn | Space | Pass turn (when available) |
| Cancel | Escape | Cancel current selection |

### View Controls
| Command | Shortcut | Description |
|---------|----------|-------------|
| Fullscreen | F11 | Toggle fullscreen mode |
| Zoom In | + or Ctrl+Wheel Up | Zoom in on board |
| Zoom Out | - or Ctrl+Wheel Down | Zoom out on board |
| Help | F1 | Show help dialog |

### Navigation
| Command | Shortcut | Description |
|---------|----------|-------------|
| Next Panel | Tab | Switch between UI panels |
| Previous Panel | Shift+Tab | Switch to previous panel |

## FAQ

### General Questions

**Q: Can I play against a friend on the same computer?**
A: Yes! Set both players as human in the new game dialog.

**Q: Can I add my own games to the framework?**
A: Yes, if you have programming knowledge. See the API documentation for details.

**Q: Does this work on mobile devices?**
A: Currently, it's designed for desktop platforms, but mobile support is planned.

**Q: Can I change the board colors?**
A: Yes, color themes can be customized through the settings or by modifying the configuration files.

### Technical Questions

**Q: Why does the AI sometimes take a long time to think?**
A: AI thinking time depends on search depth and position complexity. Lower the depth or set time limits.

**Q: Can I use this without an internet connection?**
A: Yes, the framework works completely offline.

**Q: How much memory does it use?**
A: Typically 50-200MB depending on board size and AI settings.

### Game-Specific Questions

**Q: What's the standard board size for Amazon's Game?**
A: The traditional size is 10×10, but sizes from 8×8 to 20×20 are supported.

**Q: Can I change who goes first in Gomoku?**
A: Yes, Player 1 (black) traditionally goes first, but this can be modified in the settings.

**Q: Are there time limits for moves?**
A: Time limits can be set for AI players through the AI configuration panel.

---

**Enjoy your gaming experience with the Board Game Framework!**