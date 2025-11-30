#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Board Game Framework - Main Entry Point
A portable, multithreaded board game framework with AI and GUI.
"""

import sys
import os
import io
from pathlib import Path

# Simple solution: keep original stdout/stderr for debugging
# Don't wrap them to avoid I/O issues

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

# Parse command line arguments
def parse_arguments():
    """Parse command line arguments."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Board Game Framework - A portable board game framework with AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python main.py                          # Launch GUI
  python main.py --batch                  # Run batch games with default settings
  python main.py --batch --games 1000     # Run 1000 batch games
  python main.py --batch --game gomoku    # Run batch games with specific game
  python main.py --batch --side-switch    # Run with side switching enabled
        """
    )

    parser.add_argument('--batch', action='store_true',
                       help='Run batch AI vs AI games without GUI')
    parser.add_argument('--games', type=int, default=100,
                       help='Number of games to run in batch mode (default: 100)')
    parser.add_argument('--game', type=str, default='amazon',
                       choices=['amazon', 'gomoku'],
                       help='Game type for batch mode (default: amazon)')
    parser.add_argument('--side-switch', action='store_true',
                       help='Switch sides between games to ensure fairness')
    parser.add_argument('--ai1', type=str, default='Minimax',
                       help='AI type for player 1 (default: Minimax)')
    parser.add_argument('--ai2', type=str, default='Minimax',
                       help='AI type for player 2 (default: Minimax)')
    parser.add_argument('--depth1', type=int, default=3,
                       help='AI depth for player 1 (default: 3)')
    parser.add_argument('--depth2', type=int, default=3,
                       help='AI depth for player 2 (default: 3)')
    parser.add_argument('--concurrent', type=int, default=4,
                       help='Number of concurrent games (default: 4)')
    parser.add_argument('--output', type=str, default='batch_results',
                       help='Output directory for batch results (default: batch_results)')

    return parser.parse_args()

# Batch game runner
def run_batch_games(args):
    """Run batch games with specified parameters."""
    print("=" * 60)
    print("BOARD GAME FRAMEWORK - BATCH MODE")
    print("=" * 60)

    # Import batch game runner
    try:
        from core.game_factory import GameFactory
        from ai.batch_runner import BatchGameRunner
        from core.ai_interface import AIInterface

        # Get game class
        available_games = GameFactory.get_available_games()
        if args.game not in available_games:
            print(f"Error: Game '{args.game}' not available.")
            print(f"Available games: {available_games}")
            return 1

        game_class = GameFactory._games[args.game]

        print(f"Game: {args.game}")
        print(f"Number of games: {args.games}")
        print(f"Side switching: {'Enabled' if args.side_switch else 'Disabled'}")
        print(f"AI 1: {args.ai1} (depth: {args.depth1})")
        print(f"AI 2: {args.ai2} (depth: {args.depth2})")
        print(f"Concurrent games: {args.concurrent}")
        print(f"Output directory: {args.output}")
        print("-" * 60)

        # Create batch runner
        runner = BatchGameRunner(
            game_class=game_class,
            output_dir=args.output,
            concurrent_games=args.concurrent
        )

        # Run batch games
        results = runner.run_batch(
            num_games=args.games,
            ai1_type=args.ai1,
            ai2_type=args.ai2,
            ai1_depth=args.depth1,
            ai2_depth=args.depth2,
            side_switch=args.side_switch
        )

        # Display final results
        print("\n" + "=" * 60)
        print("BATCH GAMES COMPLETED")
        print("=" * 60)
        print(f"Total games played: {results['total_games']}")
        print(f"AI 1 ({args.ai1}) wins: {results['player1_wins']} ({results['player1_win_rate']:.1f}%)")
        print(f"AI 2 ({args.ai2}) wins: {results['player2_wins']} ({results['player2_win_rate']:.1f}%)")
        print(f"Draws: {results['draws']} ({results['draw_rate']:.1f}%)")
        print(f"Average moves per game: {results['avg_moves']:.1f}")
        print(f"Total time: {results['total_time']:.2f} seconds")
        print(f"Games per second: {results['games_per_second']:.2f}")

        if results.get('detailed_stats'):
            print("\nDetailed Statistics:")
            for key, value in results['detailed_stats'].items():
                print(f"  {key}: {value}")

        return 0

    except ImportError as e:
        print(f"Error: Failed to import required modules: {e}")
        return 1
    except Exception as e:
        print(f"Error during batch execution: {e}")
        import traceback
        traceback.print_exc()
        return 1

# Check if running in batch mode
if len(sys.argv) > 1:
    args = parse_arguments()
    if args.batch:
        # Run in batch mode
        exit_code = run_batch_games(args)
        sys.exit(exit_code)

# Enable high DPI support
os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"
os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1.5"

# Set high DPI support for better display
os.environ["QT_ENABLE_HIGH_DPI_SCALING"] = "1"
os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1.5"

try:
    # Enable high DPI display
    from PyQt6.QtCore import Qt, pyqtSignal
    from PyQt6.QtWidgets import QApplication, QMessageBox
    from PyQt6.QtGui import QFont

    # Import main components
    from gui.main_window import MainWindow

    print("[OK] PyQt6 components imported successfully")
    print("[OK] Core engine imported successfully")
    print("[OK] GUI components imported successfully")
    print("[OK] All dependencies available!")

    # Create and show application
    app = QApplication(sys.argv)
    app.setApplicationName("Board Game Framework")
    app.setApplicationVersion("1.0.0")

    # Set application font
    app.setFont(QFont("Arial", 10))

    # Create main window
    main_window = MainWindow()

    # Show welcome message
    main_window.show()
    print("Board Game Framework started successfully!")
    print("Features available:")
    print("- Amazon's Game - Strategic queen-and-arrow gameplay")
    print("- Gomoku - Classic five-in-a-row")
    print("- Advanced AI with minimax and alpha-beta pruning")
    print("- Self-play training system")
    print("- Cross-platform GUI with PyQt6")
    print("- Background music with your curated tracks")
    print("- Professional packaging with PyInstaller")
    print()
    print("Ready to play!")

    # Start the event loop
    exit_code = app.exec()

    print(f"Application finished with exit code: {exit_code}")
    sys.exit(exit_code)

except ImportError as e:
    print("✗ Failed to import required dependencies")
    print(f"Import error: {e}")
    print()
    print("Please install missing dependencies:")
    print("pip install PyQt6 numpy pygame")
    print()
    print("For detailed installation instructions, see README.md")
    print("=" * 50)

    sys.exit(1)
