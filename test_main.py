#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test entry point for Board Game Framework.
This version uses minimal imports for maximum compatibility.
"""

import sys
import os

def main():
    """Simple test main function."""
    print("=" * 60)
    print("BOARD GAME FRAMEWORK v1.0.0 - TEST VERSION")
    print("=" * 60)
    print()

    # Basic Python environment info
    print("Python version:", sys.version.split()[0])
    print("Python executable:", sys.executable)
    print("Current working directory:", os.getcwd())
    print("Python path:", sys.path[:3])
    print()

    # Test PyQt6
    try:
        from PyQt6.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout
        from PyQt6.QtCore import Qt
        print("✓ PyQt6 available")
        qt_version = Qt.PYQT_VERSION_STR
        print("  Qt version:", qt_version)
    except ImportError as e:
        print("✗ PyQt6 not available:", str(e))
        return 1

    # Test pygame
    try:
        import pygame
        print("✓ pygame available:", pygame.version.ver)
    except ImportError as e:
        print("✗ pygame not available:", str(e))

    # Test numpy
    try:
        import numpy
        print("✓ numpy available:", numpy.__version__)
    except ImportError as e:
        print("✗ numpy not available:", str(e))

    # Test core components
    try:
        from core.game_base import GameBase, Player
        from core.game_factory import GameFactory
        print("✓ Core components available")
        print("  Available games:", GameFactory.get_available_games())
    except Exception as e:
        print("✗ Core components error:", str(e))
        return 1

    # Test main application modules
    print()
    print("Testing GUI components...")

    try:
        from gui.main_window import MainWindow
        print("✓ MainWindow can be imported")
    except ImportError as e:
        print("✗ MainWindow import failed:", str(e))

    try:
        from games.amazon_game import AmazonGame
        print("✓ AmazonGame can be imported")
    except ImportError as e:
        print("✗ AmazonGame import failed:", str(e))

    try:
        from games.gomoku_game import GomokuGame
        print("✓ GomokuGame can be imported")
    except ImportError as e:
        print("✗ GomokuGame import failed:", str(e))

    try:
        from ai.minimax_ai import MinimaxAI
        print("✓ MinimaxAI can be imported")
    except ImportError as e:
        print("✗ MinimaxAI import failed:", str(e))

    try:
        from ai.ai_trainer import AITrainer
        print("✓ AITrainer can be imported")
    except ImportError as e:
        print("✗ AITrainer import failed:", str(e))

    print()
    print("TEST COMPLETE - Basic functionality verified")
    print("For full features, run with main.py after installing dependencies")
    print()
    print("=" * 60)

    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)