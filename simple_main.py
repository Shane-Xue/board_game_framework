#!/usr/bin/env python3
"""
Simple main entry point for Board Game Framework.
This version avoids complex import chains for maximum compatibility.
"""

import sys
import os
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

def check_dependencies():
    """Check if required dependencies are available."""
    missing_deps = []

    # Check PyQt6
    try:
        import PyQt6.QtCore
        print(f"✓ PyQt6 {PyQt6.QtCore.QT_VERSION_STR} available")
    except ImportError:
        missing_deps.append("PyQt6")
        print("✗ PyQt6 not available")

    # Check pygame
    try:
        import pygame
        print(f"✓ pygame {pygame.version.ver} available")
    except ImportError:
        missing_deps.append("pygame")
        print("✗ pygame not available")

    # Check numpy
    try:
        import numpy
        print(f"✓ numpy {numpy.__version__} available")
    except ImportError:
        missing_deps.append("numpy")
        print("✗ numpy not available")

    if missing_deps:
        print(f"\n❌ Missing dependencies: {', '.join(missing_deps)}")
        print("Please install with: pip install " + " ".join(missing_deps))
        return False

    print("\n✅ All dependencies available!")
    return True

def run_simple_app():
    """Run a simple version of the application."""
    try:
        from PyQt6.QtWidgets import QApplication, QMessageBox, QWidget, QVBoxLayout, QLabel, QPushButton
        from PyQt6.QtCore import Qt, QTimer
        from PyQt6.QtGui import QFont

        # Simple import check
        print("Attempting to create simple application...")

        # Create application
        app = QApplication(sys.argv)
        app.setApplicationName("Board Game Framework")

        # Create main window
        main_window = QWidget()
        main_window.setWindowTitle("Board Game Framework - Simple Version")
        main_window.setMinimumSize(800, 600)

        # Create layout
        layout = QVBoxLayout(main_window)

        # Add title
        title = QLabel("Board Game Framework")
        title_font = QFont("Arial", 16, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Add status
        status = QLabel("✅ All dependencies loaded successfully!\n\nThis is a simplified version for testing.\n\nGames available:")
        status.setWordWrap(True)
        layout.addWidget(status)

        # Add game list
        from core.game_factory import GameFactory
        available_games = GameFactory.get_available_games()

        games_text = QLabel(f"• {chr(10).join(f'  {game}' for game in available_games)}")
        games_text.setWordWrap(True)
        layout.addWidget(games_text)

        # Add controls
        controls_layout = QHBoxLayout()

        test_btn = QPushButton("Test Amazon's Game")
        test_btn.clicked.connect(lambda: test_amazons_game())
        controls_layout.addWidget(test_btn)

        gomoku_btn = QPushButton("Test Gomoku")
        gomoku_btn.clicked.connect(lambda: test_gomoku_game())
        controls_layout.addWidget(gomoku_btn)

        layout.addLayout(controls_layout)

        # Add exit button
        exit_btn = QPushButton("Exit")
        exit_btn.clicked.connect(app.quit)
        layout.addWidget(exit_btn)

        main_window.setLayout(layout)
        main_window.show()

        print("✅ Simple application started successfully!")
        return app.exec()

    except Exception as e:
        error_msg = f"Error starting application: {e}"
        print(f"❌ {error_msg}")

        # Show error dialog if possible
        try:
            QMessageBox.critical(None, "Error", error_msg)
        except:
            print(f"Critical error: {error_msg}")

        return 1

def test_amazons_game():
    """Test Amazon's Game with minimal dependencies."""
    try:
        # Simple console-based Amazon's Game
        from games.amazon_game import AmazonGame

        game = AmazonGame((8, 8))  # Smaller board for faster testing
        game.reset()

        print("=== Amazon's Game Test ===")
        print("Board size:", game.board_size)
        print("Current player:", game.current_player)
        print("Valid moves:", len(game.get_valid_moves()))
        print("\nBasic rules:")
        print("- Move amazon like chess queen")
        print("- Shoot arrow to block square")
        print("- Last player to move wins")

        return game

    except Exception as e:
        print(f"Error testing Amazon's Game: {e}")
        return None

def test_gomoku_game():
    """Test Gomoku with minimal dependencies."""
    try:
        # Simple console-based Gomoku
        from games.gomoku_game import GomokuGame

        game = GomokuGame((9, 9))  # Smaller board for faster testing
        game.reset()

        print("=== Gomoku Test ===")
        print("Board size:", game.board_size)
        print("Current player:", game.current_player)
        print("Valid moves:", len(game.get_valid_moves()))
        print("\nBasic rules:")
        print("- Place stones on intersections")
        print("- First to 5 in a row wins")
        print("- Lines can be horizontal, vertical, or diagonal")

        return game

    except Exception as e:
        print(f"Error testing Gomoku: {e}")
        return None

def main():
    """Main entry point."""
    print("Board Game Framework v1.0.0 - Simple Version")
    print("=" * 50)

    # Check dependencies
    if not check_dependencies():
        print("❌ Cannot start without required dependencies")
        return 1

    # Run simple application
    try:
        exit_code = run_simple_app()
        print(f"\n👋 Application finished with exit code: {exit_code}")
        return exit_code

    except Exception as e:
        print(f"\n💥 Fatal error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())