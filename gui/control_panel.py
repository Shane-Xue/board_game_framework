"""
Control panel for game settings and AI configuration.
"""

from typing import Dict, Any
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QCheckBox, QSpinBox, QSlider,
                             QGroupBox, QProgressBar, QComboBox,
                             QTabWidget, QFormLayout)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer


class ControlPanel(QWidget):
    """Control panel for game settings and information."""

    # Signals
    new_game_requested = pyqtSignal()
    reset_game_requested = pyqtSignal()
    undo_move_requested = pyqtSignal()
    music_toggled = pyqtSignal(bool)
    ai_settings_changed = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.setup_timer()

    def setup_ui(self):
        """Setup the control panel UI."""
        layout = QVBoxLayout(self)

        # Create tabbed interface
        self.tab_widget = QTabWidget()

        # Game controls tab
        self.game_controls_tab = self.create_game_controls_tab()
        self.tab_widget.addTab(self.game_controls_tab, "Game")

        # AI settings tab
        self.ai_settings_tab = self.create_ai_settings_tab()
        self.tab_widget.addTab(self.ai_settings_tab, "AI")

        # Enhanced audio settings tab
        self.audio_settings_tab = self.create_enhanced_audio_tab()
        self.tab_widget.addTab(self.audio_settings_tab, "Audio")

        # Statistics tab
        self.statistics_tab = self.create_statistics_tab()
        self.tab_widget.addTab(self.statistics_tab, "Stats")

        layout.addWidget(self.tab_widget)

        # Bottom controls
        bottom_layout = self.create_bottom_controls()
        layout.addLayout(bottom_layout)

    def create_game_controls_tab(self) -> QWidget:
        """Create the game controls tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Game information
        info_group = QGroupBox("Game Information")
        info_layout = QFormLayout()

        self.current_player_label = QLabel("Player 1")
        info_layout.addRow("Current Player:", self.current_player_label)

        self.game_state_label = QLabel("Ongoing")
        info_layout.addRow("Game State:", self.game_state_label)

        self.move_count_label = QLabel("0")
        info_layout.addRow("Move Count:", self.move_count_label)

        self.valid_moves_label = QLabel("0")
        info_layout.addRow("Valid Moves:", self.valid_moves_label)

        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # Game controls
        controls_group = QGroupBox("Game Controls")
        controls_layout = QVBoxLayout()

        # New game button
        self.new_game_button = QPushButton("New Game")
        self.new_game_button.clicked.connect(self.new_game_requested.emit)
        controls_layout.addWidget(self.new_game_button)

        # Reset game button
        self.reset_game_button = QPushButton("Reset Game")
        self.reset_game_button.clicked.connect(self.reset_game_requested.emit)
        controls_layout.addWidget(self.reset_game_button)

        # Undo move button
        self.undo_move_button = QPushButton("Undo Move")
        self.undo_move_button.clicked.connect(self.undo_move_requested.emit)
        controls_layout.addWidget(self.undo_move_button)

        controls_group.setLayout(controls_layout)
        layout.addWidget(controls_group)

        # AI status
        ai_group = QGroupBox("AI Status")
        ai_layout = QVBoxLayout()

        self.ai_status_label = QLabel("No AI active")
        ai_layout.addWidget(self.ai_status_label)

        self.ai_thinking_progress = QProgressBar()
        self.ai_thinking_progress.setVisible(False)
        ai_layout.addWidget(self.ai_thinking_progress)

        ai_group.setLayout(ai_layout)
        layout.addWidget(ai_group)

        layout.addStretch()
        return widget

    def create_ai_settings_tab(self) -> QWidget:
        """Create the AI settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Player 1 AI settings
        p1_group = QGroupBox("Player 1 AI")
        p1_layout = QFormLayout()

        self.p1_ai_enabled = QCheckBox("Enable AI")
        p1_layout.addRow(self.p1_ai_enabled)

        self.p1_ai_type = QComboBox()
        self.p1_ai_type.addItems(["Random", "Minimax", "Neural Network"])
        p1_layout.addRow("AI Type:", self.p1_ai_type)

        self.p1_ai_depth = QSpinBox()
        self.p1_ai_depth.setRange(1, 6)
        self.p1_ai_depth.setValue(3)
        p1_layout.addRow("Search Depth:", self.p1_ai_depth)

        self.p1_time_limit = QSpinBox()
        self.p1_time_limit.setRange(1, 30)
        self.p1_time_limit.setValue(5)
        self.p1_time_limit.setSuffix(" sec")
        p1_layout.addRow("Time Limit:", self.p1_time_limit)

        p1_group.setLayout(p1_layout)
        layout.addWidget(p1_group)

        # Player 2 AI settings
        p2_group = QGroupBox("Player 2 AI")
        p2_layout = QFormLayout()

        self.p2_ai_enabled = QCheckBox("Enable AI")
        p2_layout.addRow(self.p2_ai_enabled)

        self.p2_ai_type = QComboBox()
        self.p2_ai_type.addItems(["Random", "Minimax", "Neural Network"])
        p2_layout.addRow("AI Type:", self.p2_ai_type)

        self.p2_ai_depth = QSpinBox()
        self.p2_ai_depth.setRange(1, 6)
        self.p2_ai_depth.setValue(3)
        p2_layout.addRow("Search Depth:", self.p2_ai_depth)

        self.p2_time_limit = QSpinBox()
        self.p2_time_limit.setRange(1, 30)
        self.p2_time_limit.setValue(5)
        self.p2_time_limit.setSuffix(" sec")
        p2_layout.addRow("Time Limit:", self.p2_time_limit)

        p2_group.setLayout(p2_layout)
        layout.addWidget(p2_group)

        # AI Analysis settings
        analysis_group = QGroupBox("Analysis")
        analysis_layout = QFormLayout()

        self.show_analysis_checkbox = QCheckBox("Show Move Analysis")
        analysis_layout.addRow(self.show_analysis_checkbox)

        self.show_variations_checkbox = QCheckBox("Show Variations")
        analysis_layout.addRow(self.show_variations_checkbox)

        self.auto_play_checkbox = QCheckBox("Auto-play Mode")
        analysis_layout.addRow(self.auto_play_checkbox)

        analysis_group.setLayout(analysis_layout)
        layout.addWidget(analysis_group)

        # Apply button
        apply_button = QPushButton("Apply AI Settings")
        apply_button.clicked.connect(self.apply_ai_settings)
        layout.addWidget(apply_button)

        layout.addStretch()
        return widget

    def create_enhanced_audio_tab(self) -> QWidget:
        """Create the enhanced audio settings tab with full music control."""
        from .music_control_panel import MusicControlPanel
        from audio.enhanced_music_manager import EnhancedMusicManager

        # Create enhanced music manager and control panel
        self.music_manager = EnhancedMusicManager()
        self.music_control_panel = MusicControlPanel(self.music_manager)

        # Connect music control signals
        self.music_control_panel.music_settings_changed.connect(self.on_music_settings_changed)

        # Store references for backward compatibility
        self.music_enabled = None  # Not used in enhanced mode
        self.music_volume_slider = self.music_control_panel.player_widget.volume_slider
        self.music_type = self.music_control_panel.playlist_widget.genre_combo

        return self.music_control_panel

    def create_audio_settings_tab(self) -> QWidget:
        """Create the basic audio settings tab (fallback)."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Music settings
        music_group = QGroupBox("Background Music")
        music_layout = QFormLayout()

        self.music_enabled = QCheckBox("Enable Background Music")
        self.music_enabled.toggled.connect(self.music_toggled.emit)
        music_layout.addRow(self.music_enabled)

        self.music_volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.music_volume_slider.setRange(0, 100)
        self.music_volume_slider.setValue(50)
        music_layout.addRow("Volume:", self.music_volume_slider)

        self.music_type = QComboBox()
        self.music_type.addItems(["Classical", "Ambient", "Electronic", "Game Theme"])
        music_layout.addRow("Music Type:", self.music_type)

        music_group.setLayout(music_layout)
        layout.addWidget(music_group)

        # Sound effects settings
        sfx_group = QGroupBox("Sound Effects")
        sfx_layout = QFormLayout()

        self.sfx_enabled = QCheckBox("Enable Sound Effects")
        sfx_layout.addRow(self.sfx_enabled)

        self.sfx_volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.sfx_volume_slider.setRange(0, 100)
        self.sfx_volume_slider.setValue(70)
        sfx_layout.addRow("Volume:", self.sfx_volume_slider)

        sfx_group.setLayout(sfx_layout)
        layout.addWidget(sfx_group)

        layout.addStretch()
        return widget

    def on_music_settings_changed(self, settings: dict):
        """Handle music settings changes from enhanced control panel."""
        # Emit music toggle signal if enabled state changed
        if 'enabled' in settings:
            self.music_toggled.emit(settings['enabled'])

        # You could add more sophisticated handling here
        # For now, just log the settings change
        print(f"Music settings changed: {settings}")

    def create_statistics_tab(self) -> QWidget:
        """Create the statistics tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Game statistics
        game_stats_group = QGroupBox("Game Statistics")
        game_stats_layout = QFormLayout()

        self.total_games_label = QLabel("0")
        game_stats_layout.addRow("Total Games:", self.total_games_label)

        self.player1_wins_label = QLabel("0")
        game_stats_layout.addRow("Player 1 Wins:", self.player1_wins_label)

        self.player2_wins_label = QLabel("0")
        game_stats_layout.addRow("Player 2 Wins:", self.player2_wins_label)

        self.draws_label = QLabel("0")
        game_stats_layout.addRow("Draws:", self.draws_label)

        self.avg_moves_label = QLabel("0")
        game_stats_layout.addRow("Average Moves:", self.avg_moves_label)

        game_stats_group.setLayout(game_stats_layout)
        layout.addWidget(game_stats_group)

        # AI performance
        ai_stats_group = QGroupBox("AI Performance")
        ai_stats_layout = QFormLayout()

        self.nodes_searched_label = QLabel("0")
        ai_stats_layout.addRow("Nodes Searched:", self.nodes_searched_label)

        self.search_time_label = QLabel("0.0s")
        ai_stats_layout.addRow("Search Time:", self.search_time_label)

        self.search_depth_label = QLabel("0")
        ai_stats_layout.addRow("Search Depth:", self.search_depth_label)

        ai_stats_group.setLayout(ai_stats_layout)
        layout.addWidget(ai_stats_group)

        # Reset statistics button
        reset_stats_button = QPushButton("Reset Statistics")
        reset_stats_button.clicked.connect(self.reset_statistics)
        layout.addWidget(reset_stats_button)

        layout.addStretch()
        return widget

    def create_bottom_controls(self) -> QHBoxLayout:
        """Create bottom control buttons."""
        layout = QHBoxLayout()

        # Pause/Resume button
        self.pause_button = QPushButton("Pause")
        self.pause_button.clicked.connect(self.toggle_pause)
        layout.addWidget(self.pause_button)

        layout.addStretch()

        # Save/Load buttons
        self.save_button = QPushButton("Save Game")
        self.save_button.clicked.connect(self.save_game)
        layout.addWidget(self.save_button)

        self.load_button = QPushButton("Load Game")
        self.load_button.clicked.connect(self.load_game)
        layout.addWidget(self.load_button)

        return layout

    def setup_timer(self):
        """Setup update timer for refreshing information."""
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_info)
        self.update_timer.start(1000)  # Update every second

    def update_info(self):
        """Update the displayed information."""
        # This would update based on the current game state
        pass

    def update_game_info(self, info: Dict[str, Any]):
        """Update game information display."""
        self.current_player_label.setText(info['current_player'].name)
        self.game_state_label.setText(info['game_state'].value)
        self.move_count_label.setText(str(info['move_count']))
        self.valid_moves_label.setText(str(info['valid_moves_count']))

        # Update AI status
        ai_players = info.get('ai_players', [])
        if ai_players:
            self.ai_status_label.setText(f"AI active: {', '.join([p.name for p in ai_players])}")
        else:
            self.ai_status_label.setText("No AI active")

    def apply_ai_settings(self):
        """Apply the AI settings."""
        settings = {
            'player1': {
                'enabled': self.p1_ai_enabled.isChecked(),
                'type': self.p1_ai_type.currentText(),
                'depth': self.p1_ai_depth.value(),
                'time_limit': self.p1_time_limit.value()
            },
            'player2': {
                'enabled': self.p2_ai_enabled.isChecked(),
                'type': self.p2_ai_type.currentText(),
                'depth': self.p2_ai_depth.value(),
                'time_limit': self.p2_time_limit.value()
            }
        }

        self.ai_settings_changed.emit(settings)

    def toggle_pause(self):
        """Toggle pause state."""
        if self.pause_button.text() == "Pause":
            self.pause_button.setText("Resume")
            # Pause game logic here
        else:
            self.pause_button.setText("Pause")
            # Resume game logic here

    def save_game(self):
        """Save the current game."""
        from PyQt6.QtWidgets import QFileDialog, QMessageBox
        import json
        from pathlib import Path

        try:
            # Get parent main window to access game engine
            parent = self.parent()
            while parent and not hasattr(parent, 'game_engine'):
                parent = parent.parent()

            if not parent or not parent.game_engine:
                QMessageBox.warning(self, "Save Error", "No game is currently active.")
                return

            # Get save location
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save Game",
                str(Path("saved_games") / "game_save.json"),
                "JSON Files (*.json);;All Files (*)"
            )

            if not file_path:
                return

            # Get game state
            game_engine = parent.game_engine
            game_data = {
                'game_type': type(parent.current_game).__name__,
                'board_size': parent.current_game.board_size,
                'current_player': game_engine.get_current_player().name,
                'move_history': getattr(game_engine, 'move_history', []),
                'game_state': game_engine.get_game_state().value,
                'moves': game_engine.get_move_count()
            }

            # Save to file
            with open(file_path, 'w') as f:
                json.dump(game_data, f, indent=2)

            QMessageBox.information(self, "Save Complete", f"Game saved to {file_path}")

        except Exception as e:
            QMessageBox.critical(self, "Save Error", f"Failed to save game: {e}")

    def load_game(self):
        """Load a saved game."""
        from PyQt6.QtWidgets import QFileDialog, QMessageBox
        import json
        from pathlib import Path

        try:
            # Get file to load
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "Load Game",
                str(Path("saved_games")),
                "JSON Files (*.json);;All Files (*)"
            )

            if not file_path:
                return

            # Load game data
            with open(file_path, 'r') as f:
                game_data = json.load(f)

            # Get parent main window
            parent = self.parent()
            while parent and not hasattr(parent, 'start_new_game'):
                parent = parent.parent()

            if not parent:
                QMessageBox.warning(self, "Load Error", "Could not find main window.")
                return

            # Create game settings from saved data
            settings = {
                'game_type': game_data['game_type'],
                'board_size': tuple(game_data['board_size']),
                'player1_human': True,
                'player2_human': True,  # Load as human vs human by default
                'player1_ai_type': 'Random',
                'player1_ai_depth': 3,
                'player2_ai_type': 'Random',
                'player2_ai_depth': 3
            }

            # Start new game with saved settings
            parent.start_new_game(settings)

            # Note: For full restoration, we'd need to restore the exact move history
            # This is a simplified version that starts a new game with the same settings
            QMessageBox.information(self, "Load Complete",
                f"Game loaded from {file_path}\n\nNote: Starting new game with saved settings.\nFull move history restoration not yet implemented.")

        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Failed to load game: {e}")

    def reset_statistics(self):
        """Reset all statistics."""
        self.total_games_label.setText("0")
        self.player1_wins_label.setText("0")
        self.player2_wins_label.setText("0")
        self.draws_label.setText("0")
        self.avg_moves_label.setText("0")
        self.nodes_searched_label.setText("0")
        self.search_time_label.setText("0.0s")
        self.search_depth_label.setText("0")

    def update_ai_progress(self, progress: int):
        """Update AI thinking progress."""
        self.ai_thinking_progress.setValue(progress)
        if progress > 0:
            self.ai_thinking_progress.setVisible(True)
        else:
            self.ai_thinking_progress.setVisible(False)

    def show_ai_thinking(self, is_thinking: bool):
        """Show/hide AI thinking indicator."""
        if is_thinking:
            self.ai_status_label.setText("AI is thinking...")
            self.ai_thinking_progress.setVisible(True)
        else:
            self.ai_thinking_progress.setVisible(False)
            # Status will be updated by update_game_info

    def update_ai_display(self, settings: Dict[str, Any]):
        """Update AI settings display."""
        # Update AI status label
        status_text = "AI Status: "

        if settings.get('player1', {}).get('enabled', False):
            ai_type = settings['player1'].get('type', 'Unknown')
            status_text += f"P1: {ai_type}"

        if settings.get('player2', {}).get('enabled', False):
            ai_type = settings['player2'].get('type', 'Unknown')
            if 'P1:' in status_text:
                status_text += f", P2: {ai_type}"
            else:
                status_text += f"P2: {ai_type}"

        if 'P1:' not in status_text and 'P2:' not in status_text:
            status_text += "No AI enabled"

        self.ai_status_label.setText(status_text)