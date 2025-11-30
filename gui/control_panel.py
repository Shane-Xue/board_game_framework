"""
Control panel for game settings and AI configuration.
"""

from typing import Dict, Any
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QCheckBox, QSpinBox, QSlider,
                             QGroupBox, QProgressBar, QComboBox,
                             QTabWidget, QFormLayout)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from .player_profiles import get_profile_manager, select_player_profile, update_profile_stats


class ControlPanel(QWidget):
    """Control panel for game settings and information."""

    # Signals
    new_game_requested = pyqtSignal()
    reset_game_requested = pyqtSignal()
    undo_move_requested = pyqtSignal()
    music_toggled = pyqtSignal(bool)
    ai_settings_changed = pyqtSignal(dict)
    batch_games_requested = pyqtSignal(dict)
    batch_games_stop_requested = pyqtSignal()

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

        # Player profiles tab
        self.profiles_tab = self.create_player_profiles_tab()
        self.tab_widget.addTab(self.profiles_tab, "Profiles")

        # Enhanced audio settings tab
        self.audio_settings_tab = self.create_enhanced_audio_tab()
        self.tab_widget.addTab(self.audio_settings_tab, "Audio")

        # Statistics tab
        self.statistics_tab = self.create_statistics_tab()
        self.tab_widget.addTab(self.statistics_tab, "Stats")

        # Batch games tab
        self.batch_games_tab = self.create_batch_games_tab()
        self.tab_widget.addTab(self.batch_games_tab, "Batch")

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

        # Get available AI types from unified configuration
        from ai.ai_config import get_available_ai_types
        available_ai_types = get_available_ai_types()

        self.p1_ai_type = QComboBox()
        self.p1_ai_type.addItems(available_ai_types)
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
        self.p2_ai_type.addItems(available_ai_types)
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

        print(f"[ControlPanel] Applying AI settings: {settings}")
        self.ai_settings_changed.emit(settings)

        # Update status display immediately
        self.update_ai_display(settings)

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

    def create_batch_games_tab(self) -> QWidget:
        """Create the batch games configuration tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Batch configuration group
        config_group = QGroupBox("Batch Configuration")
        config_layout = QFormLayout()

        # Number of games
        self.num_games_spin = QSpinBox()
        self.num_games_spin.setRange(10, 10000)
        self.num_games_spin.setValue(100)
        self.num_games_spin.setSingleStep(10)
        config_layout.addRow("Number of Games:", self.num_games_spin)

        # Game type
        self.batch_game_combo = QComboBox()
        from core.game_factory import GameFactory
        available_games = GameFactory.get_available_games()
        self.batch_game_combo.addItems(available_games)
        config_layout.addRow("Game Type:", self.batch_game_combo)

        # Side switching
        self.side_switch_checkbox = QCheckBox("Enable Side Switching")
        self.side_switch_checkbox.setChecked(True)
        config_layout.addRow("", self.side_switch_checkbox)

        # Concurrent games
        self.concurrent_games_spin = QSpinBox()
        self.concurrent_games_spin.setRange(1, 8)
        self.concurrent_games_spin.setValue(4)
        config_layout.addRow("Concurrent Games:", self.concurrent_games_spin)

        # Output directory
        self.output_dir_label = QLabel("batch_results")
        self.browse_output_button = QPushButton("Browse...")
        self.browse_output_button.clicked.connect(self.browse_output_directory)

        output_layout = QHBoxLayout()
        output_layout.addWidget(QLabel("Output Directory:"))
        output_layout.addWidget(self.output_dir_label)
        output_layout.addWidget(self.browse_output_button)
        config_layout.addRow(output_layout)

        config_group.setLayout(config_layout)
        layout.addWidget(config_group)

        # AI configuration group
        ai_config_group = QGroupBox("AI Configuration")
        ai_config_layout = QFormLayout()

        # Get available AI types from unified configuration
        from ai.ai_config import get_available_ai_types
        available_ai_types = get_available_ai_types()

        # Player 1 AI
        self.p1_ai_combo = QComboBox()
        self.p1_ai_combo.addItems(available_ai_types)
        ai_config_layout.addRow("Player 1 AI:", self.p1_ai_combo)

        self.p1_depth_spin = QSpinBox()
        self.p1_depth_spin.setRange(1, 6)
        self.p1_depth_spin.setValue(3)
        ai_config_layout.addRow("Player 1 Depth:", self.p1_depth_spin)

        # Player 2 AI
        self.p2_ai_combo = QComboBox()
        self.p2_ai_combo.addItems(available_ai_types)
        ai_config_layout.addRow("Player 2 AI:", self.p2_ai_combo)

        self.p2_depth_spin = QSpinBox()
        self.p2_depth_spin.setRange(1, 6)
        self.p2_depth_spin.setValue(3)
        ai_config_layout.addRow("Player 2 Depth:", self.p2_depth_spin)

        ai_config_group.setLayout(ai_config_layout)
        layout.addWidget(ai_config_group)

        # Progress group
        progress_group = QGroupBox("Batch Progress")
        progress_layout = QVBoxLayout()

        self.batch_progress_bar = QProgressBar()
        progress_layout.addWidget(self.batch_progress_bar)

        self.batch_status_label = QLabel("Ready to start batch games")
        progress_layout.addWidget(self.batch_status_label)

        # Batch statistics
        self.batch_stats_label = QLabel("No batch games run yet")
        self.batch_stats_label.setWordWrap(True)
        progress_layout.addWidget(self.batch_stats_label)

        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)

        # Control buttons
        button_layout = QHBoxLayout()

        self.start_batch_button = QPushButton("Start Batch Games")
        self.start_batch_button.clicked.connect(self.start_batch_games)
        button_layout.addWidget(self.start_batch_button)

        self.stop_batch_button = QPushButton("Stop Batch")
        self.stop_batch_button.clicked.connect(self.stop_batch_games)
        self.stop_batch_button.setEnabled(False)
        button_layout.addWidget(self.stop_batch_button)

        self.export_results_button = QPushButton("Export Results")
        self.export_results_button.clicked.connect(self.export_batch_results)
        button_layout.addWidget(self.export_results_button)

        layout.addLayout(button_layout)
        layout.addStretch()

        # Store batch runner reference
        self.batch_runner = None
        self.batch_results = None

        return widget

    def browse_output_directory(self):
        """Browse for output directory."""
        from PyQt6.QtWidgets import QFileDialog
        selected_dir = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if selected_dir:
            self.output_dir_label.setText(selected_dir)

    def start_batch_games(self):
        """Start batch games with current configuration."""
        config = {
            'num_games': self.num_games_spin.value(),
            'game_type': self.batch_game_combo.currentText(),
            'side_switch': self.side_switch_checkbox.isChecked(),
            'concurrent_games': self.concurrent_games_spin.value(),
            'output_dir': self.output_dir_label.text(),
            'ai1_type': self.p1_ai_combo.currentText(),
            'ai1_depth': self.p1_depth_spin.value(),
            'ai2_type': self.p2_ai_combo.currentText(),
            'ai2_depth': self.p2_depth_spin.value()
        }

        # Update UI
        self.start_batch_button.setEnabled(False)
        self.stop_batch_button.setEnabled(True)
        self.batch_progress_bar.setRange(0, config['num_games'])
        self.batch_progress_bar.setValue(0)
        self.batch_status_label.setText("Starting batch games...")

        # Emit signal to main window
        self.batch_games_requested.emit(config)

    def stop_batch_games(self):
        """Stop currently running batch games."""
        self.batch_status_label.setText("Stopping batch games...")
        self.batch_games_stop_requested.emit()

    def update_batch_progress(self, progress_data):
        """Update batch progress."""
        if 'games_completed' in progress_data:
            self.batch_progress_bar.setValue(progress_data['games_completed'])
            completion_rate = progress_data.get('completion_rate', 0)
            elapsed_time = progress_data.get('elapsed_time', 0)

            status_text = f"Progress: {completion_rate:.1f}% ({progress_data['games_completed']}/{progress_data['total_games']})"

            if elapsed_time > 0:
                games_per_sec = progress_data['games_completed'] / elapsed_time
                status_text += f" - {games_per_sec:.2f} games/sec"

            self.batch_status_label.setText(status_text)

    def batch_games_completed(self, results):
        """Handle batch games completion."""
        self.batch_results = results

        # Update UI
        self.start_batch_button.setEnabled(True)
        self.stop_batch_button.setEnabled(False)
        self.batch_progress_bar.setValue(results.get('total_games', 0))

        # Update statistics display
        stats_text = f"Batch completed!\n\n"
        stats_text += f"Total games: {results.get('total_games', 0)}\n"
        stats_text += f"Player 1 wins: {results.get('player1_wins', 0)} ({results.get('player1_win_rate', 0):.1f}%)\n"
        stats_text += f"Player 2 wins: {results.get('player2_wins', 0)} ({results.get('player2_win_rate', 0):.1f}%)\n"
        stats_text += f"Draws: {results.get('draws', 0)} ({results.get('draw_rate', 0):.1f}%)\n"
        stats_text += f"Avg moves per game: {results.get('avg_moves', 0):.1f}\n"
        stats_text += f"Total time: {results.get('total_time', 0):.2f} seconds"

        self.batch_stats_label.setText(stats_text)
        self.batch_status_label.setText("Batch games completed!")

    def export_batch_results(self):
        """Export batch results to file."""
        if not self.batch_results:
            self.batch_status_label.setText("No batch results to export")
            return

        from PyQt6.QtWidgets import QFileDialog
        from json import dump

        filename, _ = QFileDialog.getSaveFileName(
            self, "Export Batch Results",
            f"batch_results_{int(time.time())}.json",
            "JSON Files (*.json);;All Files (*)"
        )

        if filename:
            try:
                with open(filename, 'w') as f:
                    dump(self.batch_results, f, indent=2, default=str)
                self.batch_status_label.setText(f"Results exported to {filename}")
            except Exception as e:
                self.batch_status_label.setText(f"Export failed: {e}")

    def create_player_profiles_tab(self) -> QWidget:
        """Create the player profiles configuration tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Player 1 Profile
        p1_group = QGroupBox("Player 1 Profile")
        p1_layout = QFormLayout()

        self.p1_profile_combo = QComboBox()
        self.p1_profile_combo.setMinimumWidth(200)
        p1_layout.addRow("Profile:", self.p1_profile_combo)

        self.p1_select_profile_button = QPushButton("Select Profile")
        self.p1_select_profile_button.clicked.connect(self.select_p1_profile)
        p1_layout.addRow("", self.p1_select_profile_button)

        self.p1_profile_info = QLabel("No profile selected")
        self.p1_profile_info.setWordWrap(True)
        p1_layout.addRow("Info:", self.p1_profile_info)

        p1_group.setLayout(p1_layout)
        layout.addWidget(p1_group)

        # Player 2 Profile
        p2_group = QGroupBox("Player 2 Profile")
        p2_layout = QFormLayout()

        self.p2_profile_combo = QComboBox()
        self.p2_profile_combo.setMinimumWidth(200)
        p2_layout.addRow("Profile:", self.p2_profile_combo)

        self.p2_select_profile_button = QPushButton("Select Profile")
        self.p2_select_profile_button.clicked.connect(self.select_p2_profile)
        p2_layout.addRow("", self.p2_select_profile_button)

        self.p2_profile_info = QLabel("No profile selected")
        self.p2_profile_info.setWordWrap(True)
        p2_layout.addRow("Info:", self.p2_profile_info)

        p2_group.setLayout(p2_layout)
        layout.addWidget(p2_group)

        # Profile management buttons
        management_group = QGroupBox("Profile Management")
        management_layout = QVBoxLayout()

        button_layout = QHBoxLayout()

        self.new_profile_button = QPushButton("New Profile")
        self.new_profile_button.clicked.connect(self.create_new_profile)
        button_layout.addWidget(self.new_profile_button)

        self.edit_profile_button = QPushButton("Edit Profile")
        self.edit_profile_button.clicked.connect(self.edit_current_profile)
        button_layout.addWidget(self.edit_profile_button)

        self.manage_profiles_button = QPushButton("Manage All Profiles")
        self.manage_profiles_button.clicked.connect(self.manage_profiles)
        button_layout.addWidget(self.manage_profiles_button)

        management_layout.addLayout(button_layout)
        management_group.setLayout(management_layout)
        layout.addWidget(management_group)

        # Profile statistics
        stats_group = QGroupBox("Profile Statistics")
        stats_layout = QVBoxLayout()

        self.profile_stats_label = QLabel("No profile statistics available")
        self.profile_stats_label.setWordWrap(True)
        stats_layout.addWidget(self.profile_stats_label)

        self.refresh_stats_button = QPushButton("Refresh Statistics")
        self.refresh_stats_button.clicked.connect(self.refresh_profile_stats)
        stats_layout.addWidget(self.refresh_stats_button)

        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        # Load existing profiles
        self.load_available_profiles()

        # Store profile selections
        self.p1_current_profile = None
        self.p2_current_profile = None

        layout.addStretch()
        return widget

    def load_available_profiles(self):
        """Load available player profiles."""
        try:
            profile_manager = get_profile_manager()
            profiles = profile_manager.get_all_profiles()
            profile_names = [p.name for p in profiles]

            # Update both combo boxes
            current_p1 = self.p1_profile_combo.currentText() if self.p1_profile_combo.count() > 0 else ""
            current_p2 = self.p2_profile_combo.currentText() if self.p2_profile_combo.count() > 0 else ""

            self.p1_profile_combo.clear()
            self.p2_profile_combo.clear()

            self.p1_profile_combo.addItems(["No Profile"] + profile_names)
            self.p2_profile_combo.addItems(["No Profile"] + profile_names)

            # Restore selections
            if current_p1:
                index = self.p1_profile_combo.findText(current_p1)
                if index >= 0:
                    self.p1_profile_combo.setCurrentIndex(index)

            if current_p2:
                index = self.p2_profile_combo.findText(current_p2)
                if index >= 0:
                    self.p2_profile_combo.setCurrentIndex(index)

        except Exception as e:
            print(f"Error loading profiles: {e}")

    def select_p1_profile(self):
        """Select Player 1 profile."""
        profile = select_player_profile(
            current_profile=self.p1_current_profile.name if self.p1_current_profile else "",
            parent=self
        )
        if profile:
            self.set_p1_profile(profile)

    def select_p2_profile(self):
        """Select Player 2 profile."""
        profile = select_player_profile(
            current_profile=self.p2_current_profile.name if self.p2_current_profile else "",
            parent=self
        )
        if profile:
            self.set_p2_profile(profile)

    def set_p1_profile(self, profile):
        """Set Player 1 profile."""
        self.p1_current_profile = profile
        index = self.p1_profile_combo.findText(profile.name)
        if index >= 0:
            self.p1_profile_combo.setCurrentIndex(index)

        # Update AI settings
        self.p1_ai_enabled.setChecked(True)
        self.p1_ai_type.setCurrentText(profile.ai_type)
        self.p1_ai_depth.setValue(profile.ai_depth)

        # Update info
        info_text = f"Profile: {profile.name}\n"
        info_text += f"AI: {profile.ai_type} (depth {profile.ai_depth})\n"
        if profile.games_played > 0:
            info_text += f"Stats: {profile.wins}-{profile.losses}-{profile.draws} "
            info_text += f"({profile.win_rate:.1f}% win rate)"
        else:
            info_text += "Stats: No games played yet"

        self.p1_profile_info.setText(info_text)

        # Emit AI settings change
        self.emit_ai_settings_changed()

    def set_p2_profile(self, profile):
        """Set Player 2 profile."""
        self.p2_current_profile = profile
        index = self.p2_profile_combo.findText(profile.name)
        if index >= 0:
            self.p2_profile_combo.setCurrentIndex(index)

        # Update AI settings
        self.p2_ai_enabled.setChecked(True)
        self.p2_ai_type.setCurrentText(profile.ai_type)
        self.p2_ai_depth.setValue(profile.ai_depth)

        # Update info
        info_text = f"Profile: {profile.name}\n"
        info_text += f"AI: {profile.ai_type} (depth {profile.ai_depth})\n"
        if profile.games_played > 0:
            info_text += f"Stats: {profile.wins}-{profile.losses}-{profile.draws} "
            info_text += f"({profile.win_rate:.1f}% win rate)"
        else:
            info_text += "Stats: No games played yet"

        self.p2_profile_info.setText(info_text)

        # Emit AI settings change
        self.emit_ai_settings_changed()

    def create_new_profile(self):
        """Create a new player profile."""
        profile = select_player_profile(parent=self)
        if profile:
            self.load_available_profiles()

    def edit_current_profile(self):
        """Edit the currently selected profile."""
        # Determine which tab is active and edit that profile
        current_widget = self.tab_widget.currentWidget()
        if current_widget == self.profiles_tab:
            # Edit the profile from the active player
            if self.p1_profile_combo.hasFocus() or self.p1_profile_info.hasFocus():
                if self.p1_current_profile:
                    profile = select_player_profile(
                        current_profile=self.p1_current_profile.name,
                        parent=self
                    )
                    if profile:
                        self.set_p1_profile(profile)
            elif self.p2_current_profile:
                profile = select_player_profile(
                    current_profile=self.p2_current_profile.name,
                    parent=self
                )
                if profile:
                    self.set_p2_profile(profile)

    def manage_profiles(self):
        """Open profile management dialog."""
        from .player_profiles import ProfileSelectorDialog
        profile_manager = get_profile_manager()
        dialog = ProfileSelectorDialog(profile_manager, parent=self)
        dialog.exec()
        self.load_available_profiles()

    def refresh_profile_stats(self):
        """Refresh profile statistics display."""
        stats_text = "Available Profiles:\n\n"
        try:
            profile_manager = get_profile_manager()
            profiles = profile_manager.get_all_profiles()

            if not profiles:
                stats_text = "No profiles available."
            else:
                for profile in profiles[:10]:  # Show top 10
                    stats_text += f"{profile.name}:\n"
                    stats_text += f"  AI: {profile.ai_type} (depth {profile.ai_depth})\n"
                    if profile.games_played > 0:
                        stats_text += f"  Record: {profile.wins}-{profile.losses}-{profile.draws} "
                        stats_text += f"({profile.win_rate:.1f}%)\n"
                    else:
                        stats_text += f"  Record: No games\n"
                    stats_text += "\n"

                if len(profiles) > 10:
                    stats_text += f"... and {len(profiles) - 10} more profiles"

        except Exception as e:
            stats_text = f"Error loading profile statistics: {e}"

        self.profile_stats_label.setText(stats_text)

    def emit_ai_settings_changed(self):
        """Emit AI settings change signal."""
        settings = {
            'player1': {
                'enabled': self.p1_ai_enabled.isChecked(),
                'type': self.p1_ai_type.currentText(),
                'depth': self.p1_ai_depth.value(),
                'profile': self.p1_current_profile.name if self.p1_current_profile else None
            },
            'player2': {
                'enabled': self.p2_ai_enabled.isChecked(),
                'type': self.p2_ai_type.currentText(),
                'depth': self.p2_ai_depth.value(),
                'profile': self.p2_current_profile.name if self.p2_current_profile else None
            }
        }
        self.ai_settings_changed.emit(settings)

    def update_profile_statistics(self, player1_won: bool, player2_won: bool, is_draw: bool):
        """Update profile statistics after a game."""
        if self.p1_current_profile:
            update_profile_stats(
                self.p1_current_profile.name,
                won=player1_won,
                lost=player2_won,
                draw=is_draw
            )
        if self.p2_current_profile:
            update_profile_stats(
                self.p2_current_profile.name,
                won=player2_won,
                lost=player1_won,
                draw=is_draw
            )
        # Refresh display
        self.refresh_profile_stats()