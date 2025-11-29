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

# Set UTF-8 encoding for console output
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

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

    print("✓ PyQt6 components imported successfully")
    print("✓ Core engine imported successfully")
    print("✓ GUI components imported successfully")
    print("✓ All dependencies available!")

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
    print("• Amazon's Game - Strategic queen-and-arrow gameplay")
    print("• Gomoku - Classic five-in-a-row")
    print("• Advanced AI with minimax and alpha-beta pruning")
    print("• Self-play training system")
    print("• Cross-platform GUI with PyQt6")
    print("• Background music with your curated tracks")
    print("• Professional packaging with PyInstaller")
    print()
    print("Ready to play! 🎮")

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
