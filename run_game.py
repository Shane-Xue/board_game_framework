#!/usr/bin/env python3
"""
Simple launcher to start the full Board Game Framework.
"""

import sys
import os

def main():
    """Start the full Board Game Framework."""
    print("Starting Board Game Framework...")
    print("=" * 50)
    print("Starting full featured application...")

    try:
        # Change to the full featured version
        # Simple version check without verbose imports
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtGui import QFont
    except ImportError as e:
        print(f"❌ Failed to import full featured version: {e}")
        print("💡 This is normal if you don't have all dependencies installed")
        print("📦 To get full features, run:")
        print("   pip install PyQt6 numpy pygame")
        print("Then try again.")
        sys.exit(1)

    # If imports successful, start the full featured application
    try:
        app = None
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtGui import QFont
        from core.game_factory import GameFactory
        from core.game_engine import GameEngine
        from games.amazon_game import AmazonGame
        from games.gomoku_game import GomokuGame
        from gui.main_window import MainWindow

        print("🚀 Loading Board Game Framework...")

        # Create QApplication
        app = QApplication(sys.argv)
        app.setApplicationName("Board Game Framework")
        app.setFont(QFont("Arial", 10))

        # Create main window with full features
        window = MainWindow()

        # Game Factory and Engine
        available_games = GameFactory.get_available_games()
        print(f"📦 Available games: {available_games}")

        # Choose default game or get from command line
        game_type = "amazon"  # Default to Amazon's Game
        if len(sys.argv) > 1:
            if sys.argv[1] in available_games:
                game_type = sys.argv[1]
            else:
                print(f"⚠️ Unknown game: {sys.argv[1]}")
                print(f"Available games: {available_games}")
                sys.exit(1)

        # Create game
        print(f"🎲 Starting {game_type} game...")
        game = GameFactory.create_game(game_type, board_size=(10, 10))
        engine = GameEngine(game)

        # Add sample AIs for demonstration
        from ai.minimax_ai import MinimaxAI
        ai1 = MinimaxAI(Player.PLAYER1, depth=3, name="Minimax Player 1")
        ai2 = MinimaxAI(Player.PLAYER2, depth=3, name="Minimax Player 2")

        engine.register_ai(Player.PLAYER1, ai1)
        engine.register_ai(Player.PLAYER2, ai2)

        print("✅ Game engine created with AI players")
        print("🤖 Player 1: MinimaxAI (depth=3)")
        print("🤖 Player 2: MinimaxAI (depth=3)")

        # Show the window
        window.show()

        print("✅ Full featured application started!")
        print("🎮 Game Controls:")
        print("   • Click on pieces to move them")
        print("   • AI will play automatically")
        print("   • Menu → New Game to change games")
        print("   • Use Ctrl+Q to exit")

        # Start the application
        exit_code = app.exec()

        print(f"✅ Application finished with exit code: {exit_code}")

    except Exception as e:
        print(f"❌ Failed to start application: {e}")
        print("💡 Please check that all dependencies are installed")
        sys.exit(1)

if __name__ == "__main__":
    main()