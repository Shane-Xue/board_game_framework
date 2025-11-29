"""
Main game widget that combines the board and game controls.
"""

from typing import Optional, Dict, Any
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal, QTimer

from core.game_base import GameBase, Move
from core.game_engine import GameEngine
from .game_board import GameBoard
from games.amazon_game import AmazonMove
from games.gomoku_game import GomokuMove


class GameWidget(QWidget):
    """Main widget for displaying and interacting with a game."""

    def __init__(self, game: GameBase, game_engine: GameEngine, parent=None):
        super().__init__(parent)
        self.game = game
        self.game_engine = game_engine

        # Game-specific state
        self.selected_position = None
        self.amazon_move_state = "select_amazon"  # For Amazon's Game
        self.pending_amazon_move = None

        self.setup_ui()
        self.connect_signals()
        self.update_display()

    def setup_ui(self):
        """Setup the widget UI."""
        layout = QVBoxLayout(self)

        # Game info header
        info_layout = QHBoxLayout()
        self.game_title_label = QLabel(type(self.game).__name__)
        self.game_title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        info_layout.addWidget(self.game_title_label)

        info_layout.addStretch()

        self.current_player_label = QLabel("Current: Player 1")
        info_layout.addWidget(self.current_player_label)

        layout.addLayout(info_layout)

        # Game board
        self.board = GameBoard(self.game)
        self.board.update_geometry()
        layout.addWidget(self.board, alignment=Qt.AlignmentFlag.AlignCenter)

        # Game-specific controls
        self.setup_game_controls(layout)

    def setup_game_controls(self, layout):
        """Setup game-specific control buttons."""
        controls_layout = QHBoxLayout()

        # Add pass button for games that support it
        if hasattr(self.game, 'pass_turn'):
            self.pass_button = QPushButton("Pass Turn")
            self.pass_button.clicked.connect(self.pass_turn)
            controls_layout.addWidget(self.pass_button)

        # Add resign button
        self.resign_button = QPushButton("Resign")
        self.resign_button.clicked.connect(self.resign_game)
        controls_layout.addWidget(self.resign_button)

        controls_layout.addStretch()

        layout.addLayout(controls_layout)

    def connect_signals(self):
        """Connect signals and slots."""
        self.board.move_requested.connect(self.handle_move_request)
        self.board.position_clicked.connect(self.handle_position_clicked)

        # Connect to game engine
        self.game_engine.add_move_callback(self.on_move_made)
        self.game_engine.add_state_change_callback(self.on_game_state_changed)

    def handle_move_request(self, move: Move):
        """Handle a move request from the board."""
        if self.game.is_valid_move(move):
            self.game_engine.make_move(move)
        else:
            # Show error message
            self.show_message("Invalid Move", "That move is not valid.")

    def handle_position_clicked(self, position):
        """Handle clicking on a board position."""
        game_name = type(self.game).__name__

        if "Amazon" in game_name:
            self.handle_amazon_click(position)
        elif "Gomoku" in game_name:
            self.handle_gomoku_click(position)
        else:
            # Generic handling
            self.handle_generic_click(position)

    def handle_amazon_click(self, position):
        """Handle clicking for Amazon's Game."""
        from games.amazon_game import AmazonGame

        board_rep = self.game.get_board_representation()
        piece_type = board_rep[position.row, position.col]

        if self.amazon_move_state == "select_amazon":
            # Select an amazon to move
            current_player = self.game.get_current_player()
            amazon_type = AmazonGame.AMAZON1 if current_player == current_player.PLAYER1 else AmazonGame.AMAZON2

            if piece_type == amazon_type:
                self.selected_position = position
                self.amazon_move_state = "select_destination"
                self.board.set_selected_position(position)

                # Show valid destinations
                valid_moves = self.game.get_valid_moves()
                valid_destinations = []
                for move in valid_moves:
                    if move.amazon_from == position:
                        valid_destinations.append(move)

                # Convert to simple position list for highlighting
                self.board.set_valid_moves(valid_destinations)

        elif self.amazon_move_state == "select_destination":
            # Select destination for amazon
            if piece_type == AmazonGame.EMPTY:
                # Create partial move
                self.pending_amazon_move = (self.selected_position, position)
                self.amazon_move_state = "select_arrow"
                self.board.set_selected_position(position)

                # Show valid arrow targets
                valid_moves = self.game.get_valid_moves()
                valid_arrows = []
                for move in valid_moves:
                    if (move.amazon_from == self.pending_amazon_move[0] and
                        move.amazon_to == self.pending_amazon_move[1]):
                        valid_arrows.append(move)

                self.board.set_valid_moves(valid_arrows)

            else:
                # Invalid destination, go back to amazon selection
                self.reset_amazon_selection()

        elif self.amazon_move_state == "select_arrow":
            # Select arrow target
            if piece_type == AmazonGame.EMPTY:
                # Complete the move
                amazon_from, amazon_to = self.pending_amazon_move
                current_player = self.game.get_current_player()

                move = AmazonMove(current_player, amazon_from, amazon_to, position)
                self.handle_move_request(move)

            self.reset_amazon_selection()

    def handle_gomoku_click(self, position):
        """Handle clicking for Gomoku."""
        from games.gomoku_game import GomokuGame

        board_rep = self.game.get_board_representation()
        if board_rep[position.row, position.col] == GomokuGame.EMPTY:
            current_player = self.game.get_current_player()
            move = GomokuMove(current_player, position)
            self.handle_move_request(move)

    def handle_generic_click(self, position):
        """Handle clicking for generic games."""
        # This would need to be adapted based on the specific game
        pass

    def reset_amazon_selection(self):
        """Reset the Amazon move selection state."""
        self.amazon_move_state = "select_amazon"
        self.selected_position = None
        self.pending_amazon_move = None
        self.board.set_selected_position(None)
        self.board.set_valid_moves([])

    def on_move_made(self, move: Move):
        """Handle a move being made."""
        self.update_display()
        self.reset_amazon_selection()

        # Highlight the last move
        self.board.set_last_move(move)

        # Trigger AI move if needed
        current_player = self.game_engine.get_current_player()
        if current_player in self.game_engine.ai_players:
            # Small delay for better UX
            QTimer.singleShot(500, lambda: self.trigger_ai_move(current_player))

    def on_game_state_changed(self, state):
        """Handle game state change."""
        self.update_display()

        if state.value != "ongoing":
            # Game over
            if state.value == "player1_win":
                message = "Player 1 wins!"
            elif state.value == "player2_win":
                message = "Player 2 wins!"
            else:
                message = "Game is a draw!"

            self.show_message("Game Over", message)

    def trigger_ai_move(self, player):
        """Trigger an AI move for the specified player."""
        self.game_engine.make_ai_move(player)

    def update_display(self):
        """Update the display with current game state."""
        current_player = self.game.get_current_player()
        self.current_player_label.setText(f"Current: {current_player.name}")

        # Update board display
        self.board.update()

    def pass_turn(self):
        """Pass the turn (if supported)."""
        if hasattr(self.game, 'pass_turn'):
            self.game.pass_turn()
            self.update_display()

    def resign_game(self):
        """Resign from the current game."""
        from core.game_base import GameState

        current_player = self.game.get_current_player()
        if current_player == Player.PLAYER1:
            self.game.game_state = GameState.PLAYER2_WIN
        else:
            self.game.game_state = GameState.PLAYER1_WIN

        self.on_game_state_changed(self.game.game_state)

    def show_message(self, title: str, message: str):
        """Show a message to the user."""
        from PyQt6.QtWidgets import QMessageBox

        msg_box = QMessageBox()
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg_box.exec()

    def reset_game(self):
        """Reset the game to initial state."""
        self.game_engine.reset()
        self.reset_amazon_selection()
        self.update_display()