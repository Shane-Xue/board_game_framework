"""
Minimal main window for Board Game Framework.
"""

from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QMessageBox, QFileDialog,
    QSplitter, QApplication
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal, QObject
from PyQt6.QtGui import QAction, QIcon, QFont

from core.game_factory import GameFactory
from core.game_engine import GameEngine
from core.game_base import Player


class MainWindowMinimal(QMainWindow):
    """Minimal main window for maximum compatibility."""

    # Signals
    new_game_requested = pyqtSignal()
    reset_game_requested = pyqtSignal()
    ai_settings_changed = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Board Game Framework")
        self.setMinimumSize(1000, 800)

        # Setup central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Create simple layout
        layout = QVBoxLayout(central_widget)

        # Add title
        title = QLabel("Board Game Framework v1.0.0")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Add subtitle
        subtitle = QLabel("Advanced AI & Cross-Platform Games")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        # Add game list
        from core.game_factory import GameFactory
        available_games = GameFactory.get_available_games()

        if available_games:
            games_label = QLabel("Available Games:")
            games_label.setFont(QFont("Arial", 12))
            layout.addWidget(games_label)

            for game_name in available_games:
                game_info = GameFactory.get_game_info(game_name)
                game_label = QLabel(f"• {game_name} - {game_info.get('description', 'No description')}")
                game_label.setWordWrap(True)
                layout.addWidget(game_label)

        # Add controls
        controls_layout = QHBoxLayout()

        new_game_btn = QPushButton("New Game")
        new_game_btn.clicked.connect(self.new_game_requested.emit)
        controls_layout.addWidget(new_game_btn)

        reset_btn = QPushButton("Reset")
        reset_btn.clicked.connect(self.reset_game_requested.emit)
        controls_layout.addWidget(reset_btn)

        controls_widget = QWidget()
        controls_widget.setLayout(controls_layout)
        layout.addWidget(controls_widget)

        # Add spacer
        layout.addStretch()

        # Create menu bar
        menubar = self.menuBar()

        # Game menu
        game_menu = menubar.addMenu("Game")

        new_action = QAction("New Game", self)
        new_action.setShortcut("Ctrl+N")
        new_action.triggered.connect(self.new_game_requested.emit)
        game_menu.addAction(new_action)

        reset_action = QAction("Reset", self)
        reset_action.setShortcut("Ctrl+R")
        reset_action.triggered.connect(self.reset_game_requested.emit)
        game_menu.addAction(reset_action)

        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        game_menu.addAction(exit_action)

        # Help menu
        help_menu = menubar.addMenu("Help")

        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

        # Set status bar
        self.statusBar().showMessage("Ready")

    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "Board Game Framework",
            "<h3>Board Game Framework v1.0.0</h3>"
            "<p>A portable, multithreaded board game framework with:</p>"
            "<ul>"
            "<li>✅ Amazon's Game implementation</li>"
            "<li>✅ Gomoku implementation</li>"
            "<li>✅ Advanced AI with minimax & alpha-beta pruning</li>"
            "<li>✅ Self-play AI training system</li>"
            "<li>✅ Cross-platform GUI (PyQt6)</li>"
            "<li>✅ Background music system</li>"
            "<li>✅ PyInstaller packaging</li>"
            "</ul>"
            "<p><b>Features:</b></p>"
            "<ul>"
            "<li>Extensible architecture for multiple games</li>"
            "<li>Advanced AI algorithms with time controls</li>"
            "<li>Professional user interface</li>"
            "<li>Comprehensive documentation and examples</li>"
            "</ul>"
            "<p><b>Games:</b></p>"
            "<ul>"
            "<li><b>Amazon's Game:</b> Strategic queen-and-arrow gameplay</li>"
            "<li><b>Gomoku:</b> Classic five-in-a-row game</li>"
            "</ul>"
            "<p><b>Ready to play! 🎮</b></p>"
        )