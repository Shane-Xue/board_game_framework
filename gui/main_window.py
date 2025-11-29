"""
Main application window for the Board Game Framework.
"""

import sys
import traceback
from typing import Dict, Any, Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QMenuBar, QStatusBar, QMessageBox, QFileDialog,
    QSplitter, QApplication, QLabel, QTabWidget,
    QDialog, QFormLayout, QLineEdit, QComboBox, QSpinBox,
    QPushButton, QCheckBox, QSlider, QGroupBox, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QSize, QObject
from PyQt6.QtGui import QAction, QIcon, QPixmap, QFont

from core.game_factory import GameFactory
from core.game_engine import GameEngine
from core.game_base import Player, GameBase
from .game_widget import GameWidget
from .control_panel import ControlPanel
from ai.minimax_ai import MinimaxAI
from ai.random_ai import RandomAI
from audio.music_manager import MusicManager


class NewGameDialog(QDialog):
    """Dialog for configuring a new game."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("New Game")
        self.setModal(True)
        self.resize(400, 300)

        layout = QFormLayout()

        # Game selection
        self.game_combo = QComboBox()
        available_games = GameFactory.get_available_games()
        self.game_combo.addItems(available_games)
        layout.addRow("Game:", self.game_combo)

        # Board size
        self.board_width_spin = QSpinBox()
        self.board_width_spin.setRange(5, 20)
        self.board_width_spin.setValue(10)
        layout.addRow("Board Width:", self.board_width_spin)

        self.board_height_spin = QSpinBox()
        self.board_height_spin.setRange(5, 20)
        self.board_height_spin.setValue(10)
        layout.addRow("Board Height:", self.board_height_spin)

        # Get all available AI models (call the static method from MainWindow)
        available_ai_types = MainWindow.get_available_ai_types()

        # AI settings
        ai_group = QGroupBox("AI Settings")
        ai_layout = QFormLayout()

        self.player1_human_checkbox = QCheckBox("Human Player")
        self.player1_human_checkbox.setChecked(True)
        ai_layout.addRow("Player 1:", self.player1_human_checkbox)

        self.player1_ai_combo = QComboBox()
        self.player1_ai_combo.addItems(available_ai_types)
        ai_layout.addRow("AI Type:", self.player1_ai_combo)

        self.player1_depth_spin = QSpinBox()
        self.player1_depth_spin.setRange(1, 6)
        self.player1_depth_spin.setValue(3)
        ai_layout.addRow("AI Depth:", self.player1_depth_spin)

        self.player2_human_checkbox = QCheckBox("Human Player")
        ai_layout.addRow("Player 2:", self.player2_human_checkbox)

        self.player2_ai_combo = QComboBox()
        # Use same available AI types for player 2
        self.player2_ai_combo.addItems(available_ai_types)
        ai_layout.addRow("AI Type:", self.player2_ai_combo)

        self.player2_depth_spin = QSpinBox()
        self.player2_depth_spin.setRange(1, 6)
        self.player2_depth_spin.setValue(3)
        ai_layout.addRow("AI Depth:", self.player2_depth_spin)

        ai_group.setLayout(ai_layout)
        layout.addRow(ai_group)

        # Buttons
        buttons = QHBoxLayout()
        self.ok_button = QPushButton("Start Game")
        self.cancel_button = QPushButton("Cancel")
        buttons.addWidget(self.ok_button)
        buttons.addWidget(self.cancel_button)
        layout.addRow(buttons)

        self.setLayout(layout)

        # Connect signals
        self.ok_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        self.player1_human_checkbox.toggled.connect(self._update_ai_enabled)
        self.player2_human_checkbox.toggled.connect(self._update_ai_enabled)

        # Initial state
        self._update_ai_enabled()

    def _update_ai_enabled(self):
        """Enable/disable AI controls based on human checkbox."""
        player1_is_human = self.player1_human_checkbox.isChecked()
        player2_is_human = self.player2_human_checkbox.isChecked()

        self.player1_ai_combo.setEnabled(not player1_is_human)
        self.player1_depth_spin.setEnabled(not player1_is_human)

        self.player2_ai_combo.setEnabled(not player2_is_human)
        self.player2_depth_spin.setEnabled(not player2_is_human)

    def get_game_settings(self) -> Dict[str, Any]:
        """Get the game settings from the dialog."""
        return {
            'game_type': self.game_combo.currentText(),
            'board_size': (self.board_width_spin.value(), self.board_height_spin.value()),
            'player1_human': self.player1_human_checkbox.isChecked(),
            'player1_ai_type': self.player1_ai_combo.currentText(),
            'player1_ai_depth': self.player1_depth_spin.value(),
            'player2_human': self.player2_human_checkbox.isChecked(),
            'player2_ai_type': self.player2_ai_combo.currentText(),
            'player2_ai_depth': self.player2_depth_spin.value()
        }


class TrainingDialog(QDialog):
    """Dialog for configuring AI training."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("AI Training")
        self.setModal(True)
        self.resize(500, 350)

        layout = QFormLayout()

        # Game selection for training
        self.game_combo = QComboBox()
        from core.game_factory import GameFactory
        available_games = GameFactory.get_available_games()
        self.game_combo.addItems(available_games)
        layout.addRow("Game to Train:", self.game_combo)

        # Training type selection
        self.training_type_combo = QComboBox()
        self.training_type_combo.addItems(["GPU Self-Play (AlphaZero)", "Classic AI vs AI"])
        layout.addRow("Training Type:", self.training_type_combo)

        # Training parameters for GPU self-play
        self.gpu_group = QGroupBox("GPU Self-Play Settings")
        gpu_layout = QFormLayout()

        self.iterations_spin = QSpinBox()
        self.iterations_spin.setRange(1, 1000)
        self.iterations_spin.setValue(50)
        gpu_layout.addRow("Training Iterations:", self.iterations_spin)

        self.games_per_iteration_spin = QSpinBox()
        self.games_per_iteration_spin.setRange(1, 100)
        self.games_per_iteration_spin.setValue(20)
        gpu_layout.addRow("Games per Iteration:", self.games_per_iteration_spin)

        self.monte_carlo_simulations_spin = QSpinBox()
        self.monte_carlo_simulations_spin.setRange(50, 2000)
        self.monte_carlo_simulations_spin.setValue(400)
        gpu_layout.addRow("MCTS Simulations:", self.monte_carlo_simulations_spin)

        self.gpu_group.setLayout(gpu_layout)
        layout.addRow(self.gpu_group)

        # Training parameters for classic AI vs AI
        self.classic_group = QGroupBox("Classic AI vs AI Settings")
        classic_layout = QFormLayout()

        self.num_games_spin = QSpinBox()
        self.num_games_spin.setRange(10, 10000)
        self.num_games_spin.setValue(1000)
        self.num_games_spin.setSingleStep(100)
        classic_layout.addRow("Number of Games:", self.num_games_spin)

        self.ai1_depth_spin = QSpinBox()
        self.ai1_depth_spin.setRange(1, 6)
        self.ai1_depth_spin.setValue(3)
        classic_layout.addRow("AI 1 Depth:", self.ai1_depth_spin)

        self.ai2_depth_spin = QSpinBox()
        self.ai2_depth_spin.setRange(1, 6)
        self.ai2_depth_spin.setValue(3)
        classic_layout.addRow("AI 2 Depth:", self.ai2_depth_spin)

        self.concurrent_games_spin = QSpinBox()
        self.concurrent_games_spin.setRange(1, 8)
        self.concurrent_games_spin.setValue(4)
        classic_layout.addRow("Concurrent Games:", self.concurrent_games_spin)

        self.classic_group.setLayout(classic_layout)
        layout.addRow(self.classic_group)

        # Progress
        self.progress_bar = QProgressBar()
        layout.addRow("Progress:", self.progress_bar)

        # Model save location
        from pathlib import Path
        model_location_layout = QHBoxLayout()
        self.model_location_label = QLabel("models/")
        self.browse_location_button = QPushButton("Browse...")
        self.browse_location_button.clicked.connect(self.browse_model_location)
        model_location_layout.addWidget(QLabel("Model Save Location:"))
        model_location_layout.addWidget(self.model_location_label)
        model_location_layout.addWidget(self.browse_location_button)
        layout.addRow(model_location_layout)

        # Training status label
        self.status_label = QLabel("Ready to start training")
        layout.addRow("Status:", self.status_label)

        # Store model directory
        self.model_directory = Path("models")

        # Buttons
        buttons = QHBoxLayout()
        self.start_button = QPushButton("Start Training")
        self.stop_button = QPushButton("Stop")
        self.stop_button.setEnabled(False)
        buttons.addWidget(self.start_button)
        buttons.addWidget(self.stop_button)
        layout.addRow(buttons)

        self.setLayout(layout)

        # Connect signals
        self.start_button.clicked.connect(self.start_training)
        self.stop_button.clicked.connect(self.stop_training)
        self.training_type_combo.currentTextChanged.connect(self._update_visibility)

        # Initialize visibility
        self._update_visibility()

        self.trainer = None
        self.training_thread = None

    def closeEvent(self, event):
        """Handle dialog close event."""
        if self.training_thread and self.training_thread.isRunning():
            self.stop_training()
        super().closeEvent(event)

    def browse_model_location(self):
        """Browse for model save location."""
        from PyQt6.QtWidgets import QFileDialog
        selected_dir = QFileDialog.getExistingDirectory(self, "Select Model Save Directory")
        if selected_dir:
            self.model_directory = Path(selected_dir)
            self.model_location_label.setText(str(self.model_directory))

    def _update_visibility(self):
        """Update visibility of settings groups based on training type."""
        is_gpu = self.training_type_combo.currentText() == "GPU Self-Play (AlphaZero)"
        self.gpu_group.setVisible(is_gpu)
        self.classic_group.setVisible(not is_gpu)

    def start_training(self):
        """Start the AI training."""
        try:
            # Get selected game type
            game_type = self.game_combo.currentText()
            from core.game_factory import GameFactory
            game_class = GameFactory._games[game_type]

            is_gpu_training = self.training_type_combo.currentText() == "GPU Self-Play (AlphaZero)"

            if is_gpu_training:
                # GPU Self-Play Training
                from ai.gpu_selfplay_trainer import GPUSelfPlayTrainer
                self.trainer = GPUSelfPlayTrainer(game_class, str(self.model_directory))

                # Create worker for GPU training
                self.training_thread = QThread()
                self.training_worker = GPUTrainingWorker(self.trainer,
                                                        self.iterations_spin.value(),
                                                        self.games_per_iteration_spin.value())
                self.training_worker.moveToThread(self.training_thread)

                # Update UI for GPU training
                max_progress = self.iterations_spin.value() * self.games_per_iteration_spin.value()
                self.status_label.setText("Starting GPU Self-Play training...")

            else:
                # Classic AI vs AI Training
                from ai.ai_trainer import AITrainer
                self.trainer = AITrainer(game_class)

                # Create worker for classic training
                self.training_thread = QThread()
                self.training_worker = TrainingWorker(self.trainer,
                                                    self.num_games_spin.value(),
                                                    self.ai1_depth_spin.value(),
                                                    self.ai2_depth_spin.value(),
                                                    self.concurrent_games_spin.value())
                self.training_worker.moveToThread(self.training_thread)

                # Update UI for classic training
                max_progress = self.num_games_spin.value()
                self.status_label.setText("Starting classic AI vs AI training...")

            # Connect signals
            self.training_worker.progress_updated.connect(self.update_progress)
            self.training_worker.status_updated.connect(self.update_status)
            self.training_worker.training_finished.connect(self.training_finished)
            self.training_thread.started.connect(self.training_worker.run)

            # Update UI
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            self.progress_bar.setRange(0, max_progress)
            self.progress_bar.setValue(0)

            # Start thread
            self.training_thread.start()

        except Exception as e:
            QMessageBox.critical(self, "Training Error", f"Failed to start training: {e}")
            print(f"Training start error: {e}")
            import traceback
            traceback.print_exc()

    def stop_training(self):
        """Stop the AI training."""
        try:
            if self.trainer:
                self.trainer.stop_training()

            if self.training_thread and self.training_thread.isRunning():
                self.training_thread.quit()
                self.training_thread.wait(5000)  # Wait up to 5 seconds
                if self.training_thread.isRunning():
                    self.training_thread.terminate()
                    self.training_thread.wait(2000)  # Force kill if still running

            self.status_label.setText("Training stopped by user")
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)

        except Exception as e:
            print(f"Error stopping training: {e}")
            self.status_label.setText(f"Error stopping training: {e}")

    def update_progress(self, progress):
        """Update the progress bar."""
        self.progress_bar.setValue(progress)

    def update_status(self, status):
        """Update the status label."""
        self.status_label.setText(status)

    def training_finished(self):
        """Handle training completion."""
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.status_label.setText("Training completed!")
        QMessageBox.information(self, "Training Complete", "AI training has completed!")


class GPUTrainingWorker(QObject):
    """Worker for GPU self-play training in a separate thread."""

    progress_updated = pyqtSignal(int)
    status_updated = pyqtSignal(str)
    training_finished = pyqtSignal()

    def __init__(self, trainer, num_iterations, games_per_iteration):
        super().__init__()
        self.trainer = trainer
        self.num_iterations = num_iterations
        self.games_per_iteration = games_per_iteration

    def run(self):
        """Run the GPU training process."""
        try:
            def progress_callback(stats):
                # Check if training should stop
                if hasattr(self.trainer, 'stop_event') and self.trainer.stop_event.is_set():
                    return False  # Signal to stop training

                # Calculate total games completed (iterations * games_per_iteration + current games in iteration)
                current_iteration = stats.get('iteration', 0)
                current_games_in_iter = stats.get('current_games_in_iteration', 0)
                games_per_iteration = stats.get('total_games_in_iteration', self.games_per_iteration)

                # Total progress = completed iterations * games_per_iteration + current games in this iteration
                total_games_completed = (current_iteration - 1) * games_per_iteration + current_games_in_iter

                # Send game-level progress (more granular)
                self.progress_updated.emit(total_games_completed)

                # Send status update with more details
                status = f"Iteration {current_iteration}/{self.num_iterations}"
                status += f" | Game {current_games_in_iter}/{games_per_iteration}"
                status += f" | Total Games: {stats.get('total_games', 0)}"
                status += f" | Positions: {stats.get('total_positions', 0)}"
                if 'loss_history' in stats and stats['loss_history']:
                    status += f" | Loss: {stats['loss_history'][-1]:.4f}"
                self.status_updated.emit(status)
                return True  # Continue training

            # Start GPU training
            self.status_updated.emit("Starting GPU Self-Play training...")
            self.trainer.train_self_play(
                num_iterations=self.num_iterations,
                games_per_iteration=self.games_per_iteration,
                progress_callback=progress_callback
            )

        except Exception as e:
            error_msg = f"Training error: {e}"
            print(error_msg)
            self.status_updated.emit(error_msg)
        finally:
            self.training_finished.emit()


class TrainingWorker(QObject):
    """Worker for AI training in a separate thread."""

    progress_updated = pyqtSignal(int)
    training_finished = pyqtSignal()

    def __init__(self, trainer, num_games, ai1_depth, ai2_depth, concurrent_games):
        super().__init__()
        self.trainer = trainer
        self.num_games = num_games
        self.ai1_depth = ai1_depth
        self.ai2_depth = ai2_depth
        self.concurrent_games = concurrent_games

    def run(self):
        """Run the training process."""
        def progress_callback(stats):
            self.progress_updated.emit(stats['games_played'])

        try:
            self.trainer.train_self_play(
                self.num_games,
                self.ai1_depth,
                self.ai2_depth,
                progress_callback
            )
        except Exception as e:
            print(f"Training error: {e}")
        finally:
            self.training_finished.emit()


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Board Game Framework")
        self.setMinimumSize(1200, 800)

        # Initialize components
        self.game_engine: Optional[GameEngine] = None
        self.current_game: Optional[GameBase] = None
        self.music_manager = MusicManager()

        # Setup UI
        self.setup_ui()
        self.setup_menu()
        self.setup_status_bar()

        # Start with welcome screen
        self.show_welcome_message()

    @staticmethod
    def get_available_ai_types() -> list:
        """Get all available AI types that can be instantiated."""
        ai_types = []

        # Basic AIs
        ai_types.extend(["Random", "Minimax"])

        # Check for advanced AIs
        try:
            from ai.advanced_minimax_ai import AdvancedMinimaxAI
            ai_types.append("Advanced Minimax")
        except ImportError:
            pass

        try:
            from ai.mcts_ai import MCTSAI
            ai_types.append("MCTS")
        except ImportError:
            pass

        try:
            from ai.neural_network_ai import NeuralNetworkAI
            ai_types.append("Neural Network")
        except ImportError:
            pass

        try:
            from ai.unified_ai import UnifiedAI
            ai_types.append("Unified AI")
        except ImportError:
            pass

        return sorted(ai_types)

    def setup_ui(self):
        """Setup the main UI components."""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QVBoxLayout(central_widget)

        # Create splitter for game area and controls
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Game widget (will be created when game starts)
        self.game_widget = None

        # Control panel
        self.control_panel = ControlPanel()
        self.control_panel.new_game_requested.connect(self.show_new_game_dialog)
        self.control_panel.reset_game_requested.connect(self.reset_game)
        self.control_panel.undo_move_requested.connect(self.undo_move)
        self.control_panel.music_toggled.connect(self.toggle_music)
        self.control_panel.ai_settings_changed.connect(self.update_ai_settings)

        splitter.addWidget(self.control_panel)

        main_layout.addWidget(splitter)

        # Set splitter sizes
        splitter.setSizes([800, 400])

    def setup_menu(self):
        """Setup the menu bar."""
        menubar = self.menuBar()

        # Game menu
        game_menu = menubar.addMenu("Game")

        new_action = QAction("New Game", self)
        new_action.setShortcut("Ctrl+N")
        new_action.triggered.connect(self.show_new_game_dialog)
        game_menu.addAction(new_action)

        reset_action = QAction("Reset Game", self)
        reset_action.setShortcut("Ctrl+R")
        reset_action.triggered.connect(self.reset_game)
        game_menu.addAction(reset_action)

        game_menu.addSeparator()

        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        game_menu.addAction(exit_action)

        # AI menu
        ai_menu = menubar.addMenu("AI")

        training_action = QAction("Training Mode", self)
        training_action.triggered.connect(self.show_training_dialog)
        ai_menu.addAction(training_action)

        # View menu
        view_menu = menubar.addMenu("View")

        # Help menu
        help_menu = menubar.addMenu("Help")

        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about_dialog)
        help_menu.addAction(about_action)

        rules_action = QAction("Game Rules", self)
        rules_action.triggered.connect(self.show_rules_dialog)
        help_menu.addAction(rules_action)

    def setup_status_bar(self):
        """Setup the status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self.status_label = QLabel("Ready")
        self.status_bar.addWidget(self.status_label)

        # Game info label
        self.game_info_label = QLabel("")
        self.status_bar.addPermanentWidget(self.game_info_label)

    def show_welcome_message(self):
        """Show welcome message when no game is active."""
        self.status_label.setText("Welcome! Select 'New Game' to start playing.")

    def show_new_game_dialog(self):
        """Show the new game configuration dialog."""
        dialog = NewGameDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            settings = dialog.get_game_settings()
            self.start_new_game(settings)

    def start_new_game(self, settings: Dict[str, Any]):
        """Start a new game with the given settings."""
        try:
            # Create game
            game_type = settings['game_type']
            game_class = GameFactory._games[game_type]
            self.current_game = game_class(settings['board_size'])

            # Create game engine
            self.game_engine = GameEngine(self.current_game)

            # Create game widget
            if self.game_widget:
                self.game_widget.deleteLater()

            self.game_widget = GameWidget(self.current_game, self.game_engine)

            # Add to splitter
            splitter = self.centralWidget().findChild(QSplitter)
            if splitter:
                splitter.insertWidget(0, self.game_widget)
            else:
                # Fallback
                self.centralWidget().layout().insertWidget(0, self.game_widget)

            # Setup AIs with unified interface
            print(f"[MainWindow] Setting up AIs with settings: {settings}")
            self._setup_ais(settings)

            # Connect signals with proper debugging
            print(f"[MainWindow] Connecting move callback...")
            self.game_engine.add_move_callback(self.on_move_made)
            print(f"[MainWindow] Connecting state change callback...")
            self.game_engine.add_state_change_callback(self.on_game_state_changed)

            # Trigger first AI move if needed (with debugging)
            current_player = self.game_engine.get_current_player()
            print(f"[MainWindow] Current player: {current_player}")
            if current_player in self.game_engine.ai_players:
                print(f"[MainWindow] Triggering AI move for {current_player}")
                # Use a safer approach - trigger AI move directly in the main thread
                QTimer.singleShot(500, self._trigger_ai_move_for_current_player)
            else:
                print(f"[MainWindow] {current_player} is not AI, human player detected")

            # Update status
            self.update_status()
            self.status_label.setText(f"{game_type} game started!")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to start game: {e}")
            print(traceback.format_exc())
            

    def _setup_ais(self, settings: Dict[str, Any]):
        """Setup AI players based on settings."""
        # Clear existing AIs
        self.game_engine.unregister_ai(Player.PLAYER1)
        self.game_engine.unregister_ai(Player.PLAYER2)

        # Setup Player 1 AI
        if not settings['player1_human']:
            ai = self.create_ai(Player.PLAYER1, settings['player1_ai_type'],
                             settings['player1_ai_depth'], "P1")
            if ai:
                self.game_engine.register_ai(Player.PLAYER1, ai)
                print(f"[MainWindow] Created AI for Player 1: {ai.name}")

        # Setup Player 2 AI
        if not settings['player2_human']:
            ai = self.create_ai(Player.PLAYER2, settings['player2_ai_type'],
                             settings['player2_ai_depth'], "P2")
            if ai:
                self.game_engine.register_ai(Player.PLAYER2, ai)
                print(f"[MainWindow] Created AI for Player 2: {ai.name}")

    def create_ai(self, player: Player, ai_type: str, depth: int, suffix: str):
        """Create an AI instance based on type."""
        try:
            if ai_type == "Random":
                from ai.random_ai import RandomAI
                return RandomAI(player, f"Random_{suffix}")

            elif ai_type == "Minimax":
                from ai.minimax_ai import MinimaxAI
                return MinimaxAI(player, depth, f"Minimax_{suffix}")

            elif ai_type == "Advanced Minimax":
                from ai.advanced_minimax_ai import AdvancedMinimaxAI
                return AdvancedMinimaxAI(player, depth, f"AdvMinimax_{suffix}")

            elif ai_type == "MCTS":
                from ai.mcts_ai import MCTSAI
                return MCTSAI(player, f"MCTS_{suffix}", simulations=1000, time_limit=5.0)

            elif ai_type == "Neural Network":
                from ai.neural_network_ai import NeuralNetworkAI
                from pathlib import Path
                import torch

                model_dir = Path("models")
                model_path = model_dir / "latest_model.pt"

                device = 'cuda' if torch.cuda.is_available() else 'cpu'
                return NeuralNetworkAI(
                    player=player,
                    model_path=str(model_path) if model_path.exists() else None,
                    device=device,
                    name=f"Neural_{suffix}"
                )

            elif ai_type == "Unified AI":
                from ai.unified_ai import UnifiedAI
                return UnifiedAI(player, f"Unified_{suffix}", strategy="adaptive")

            else:
                # Fallback to Minimax
                from ai.minimax_ai import MinimaxAI
                return MinimaxAI(player, depth, f"DefaultMinimax_{suffix}")

        except Exception as e:
            print(f"[MainWindow] Failed to create AI {ai_type} for Player {player}: {e}")
            # Fallback to Random AI
            from ai.random_ai import RandomAI
            return RandomAI(player, f"Fallback_{suffix}")

    def _trigger_ai_move_for_current_player(self):
        """Safely trigger AI move for current player."""
        if not self.game_engine:
            return

        current_player = self.game_engine.get_current_player()
        if current_player in self.game_engine.ai_players:
            print(f"[MainWindow] Triggering AI move for {current_player}")
            # Use a direct call to avoid QTimer threading issues
            self.game_engine.make_ai_move(current_player)

    def on_move_made(self, move):
        """Handle a move being made."""
        self.update_status()

        # Trigger AI move if it's AI's turn with a short delay
        if self.game_engine:
            current_player = self.game_engine.get_current_player()
            if current_player in self.game_engine.ai_players:
                # Use a safer QTimer approach - call our wrapper method
                QTimer.singleShot(100, self._trigger_ai_move_for_current_player)

    def on_game_state_changed(self, state):
        """Handle game state change."""
        if state != state.ONGOING:
            winner_text = ""
            if state == state.PLAYER1_WIN:
                winner_text = "Player 1 wins!"
            elif state == state.PLAYER2_WIN:
                winner_text = "Player 2 wins!"
            else:
                winner_text = "Game is a draw!"

            QMessageBox.information(self, "Game Over", winner_text)

    def reset_game(self):
        """Reset the current game."""
        if self.game_engine:
            self.game_engine.reset()
            self.update_status()
            self.status_label.setText("Game reset!")

            # Trigger first AI move if needed
            current_player = self.game_engine.get_current_player()
            if current_player in self.game_engine.ai_players:
                QTimer.singleShot(500, self._trigger_ai_move_for_current_player)

    def undo_move(self):
        """Undo the last move."""
        if self.game_engine and self.game_engine.undo_move():
            self.update_status()
            self.status_label.setText("Move undone!")

            # Trigger AI move if it's AI's turn
            current_player = self.game_engine.get_current_player()
            if current_player in self.game_engine.ai_players:
                QTimer.singleShot(500, self._trigger_ai_move_for_current_player)
        else:
            self.status_label.setText("Cannot undo move!")

    def update_status(self):
        """Update the game status display."""
        if self.game_engine:
            info = self.game_engine.get_game_info()
            status_text = f"Current: {info['current_player'].name} | "
            status_text += f"State: {info['game_state'].value} | "
            status_text += f"Moves: {info['move_count']}"

            self.game_info_label.setText(status_text)

            # Update control panel
            self.control_panel.update_game_info(info)

    def toggle_music(self, enabled):
        """Toggle background music."""
        if enabled:
            self.music_manager.play_background_music()
        else:
            self.music_manager.stop_music()

    def update_ai_settings(self, settings):
        """Update AI settings."""
        if not self.game_engine:
            return

        # Apply AI settings for player 1
        if settings.get('player1', {}).get('enabled', False):
            if 'type' in settings['player1']:
                ai_type = settings['player1']['type']

                if ai_type == 'Neural Network':
                    try:
                        from ai.neural_network_ai import NeuralNetworkAI
                        from pathlib import Path
                        import torch
                        model_dir = Path("models")
                        model_path = model_dir / "latest_model.pt"

                        ai = NeuralNetworkAI(
                            player=Player.PLAYER1,
                            model_path=str(model_path) if model_path.exists() else None,
                            device='cuda' if torch.cuda.is_available() else 'cpu',
                            name="NeuralAI_P1"
                        )
                        print(f"[Main Window] Created Neural Network AI for Player 1: {ai.get_stats()}")
                    except Exception as e:
                        print(f"[Main Window] Failed to create Neural Network AI: {e}")
                        # Fallback to Minimax AI
                        from ai.minimax_ai import MinimaxAI
                        ai = MinimaxAI(
                            Player.PLAYER1,
                            depth=settings['player1'].get('depth', 3),
                            name="MinimaxAI_P1_Fallback"
                        )
                else:
                    # Fallback to Minimax AI
                    from ai.minimax_ai import MinimaxAI
                    ai = MinimaxAI(
                        Player.PLAYER1,
                        depth=settings['player1'].get('depth', 3),
                        name="MinimaxAI_P1"
                    )

                self.game_engine.register_ai(Player.PLAYER1, ai)
                print(f"[Main Window] Player 1 AI updated: {ai.name}")

        # Apply AI settings for player 2
        if settings.get('player2', {}).get('enabled', False):
            if 'type' in settings['player2']:
                ai_type = settings['player2']['type']

                if ai_type == 'Neural Network':
                    try:
                        from ai.neural_network_ai import NeuralNetworkAI
                        from pathlib import Path
                        import torch
                        model_dir = Path("models")
                        model_path = model_dir / "latest_model.pt"

                        ai = NeuralNetworkAI(
                            player=Player.PLAYER2,
                            model_path=str(model_path) if model_path.exists() else None,
                            device='cuda' if torch.cuda.is_available() else 'cpu',
                            name="NeuralAI_P2"
                        )
                        print(f"[Main Window] Created Neural Network AI for Player 2: {ai.get_stats()}")
                    except Exception as e:
                        print(f"[Main Window] Failed to create Neural Network AI: {e}")
                        # Fallback to Minimax AI
                        from ai.minimax_ai import MinimaxAI
                        ai = MinimaxAI(
                            Player.PLAYER2,
                            depth=settings['player2'].get('depth', 3),
                            name="MinimaxAI_P2_Fallback"
                        )
                else:
                    # Fallback to Minimax AI
                    from ai.minimax_ai import MinimaxAI
                    ai = MinimaxAI(
                        Player.PLAYER2,
                        depth=settings['player2'].get('depth', 3),
                        name="MinimaxAI_P2"
                    )

                self.game_engine.register_ai(Player.PLAYER2, ai)
                print(f"[Main Window] Player 2 AI updated: {ai.name}")

        # Update control panel display
        if hasattr(self, 'control_panel'):
            self.control_panel.update_ai_display(settings)

    def show_training_dialog(self):
        """Show the training dialog."""
        dialog = TrainingDialog(self)
        dialog.exec()

    def show_about_dialog(self):
        """Show the about dialog."""
        QMessageBox.about(self, "About Board Game Framework",
                         "Board Game Framework v1.0\n\n"
                         "A portable, multithreaded board game framework with AI support.\n\n"
                         "Features:\n"
                         "• Multiple game implementations\n"
                         "• Advanced AI with minimax and alpha-beta pruning\n"
                         "• Self-play training\n"
                         "• Cross-platform GUI\n"
                         "• Background music\n\n"
                         "Created with PyQt6 and Python.")

    def show_rules_dialog(self):
        """Show game rules dialog."""
        if self.current_game:
            game_type = type(self.current_game).__name__
            rules_text = ""

            if "Amazon" in game_type:
                rules_text = """Amazon's Game Rules:

1. Each player has 4 amazons that move like chess queens
2. On each turn:
   - Move one amazon to any reachable square
   - Shoot an arrow to block a square
3. Amazons cannot move through or land on blocked squares or arrows
4. The last player to make a valid move wins

Strategy tip: Control territory while limiting your opponent's mobility!"""
            elif "Gomoku" in game_type:
                rules_text = """Gomoku (Five in a Row) Rules:

1. Players take turns placing stones on the board
2. First player to get exactly 5 stones in a row wins
3. Winning lines can be horizontal, vertical, or diagonal
4. If the board fills up with no winner, the game is a draw

Strategy tip: Balance offense and defense - watch for your opponent's threats!"""

            QMessageBox.information(self, f"{game_type} Rules", rules_text)
        else:
            QMessageBox.information(self, "Game Rules",
                                  "Please start a game first to see its rules.")

    def closeEvent(self, event):
        """Handle application close event."""
        self.music_manager.stop_music()
        super().closeEvent(event)