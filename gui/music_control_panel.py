"""
Music Control Panel with playlist support and playback controls.
Provides a rich interface for music management with progress tracking.
"""

import os
from typing import Optional, Dict, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QSlider, QComboBox, QListWidget, QListWidgetItem,
    QGroupBox, QCheckBox, QFileDialog, QProgressBar, QSplitter,
    QFrame, QScrollArea, QSpinBox, QTabWidget
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QThread, QObject
from PyQt6.QtGui import QFont, QIcon, QPixmap

from audio.enhanced_music_manager import EnhancedMusicManager


class MusicPlayerWidget(QWidget):
    """Compact music player widget with controls."""

    play_next_requested = pyqtSignal()
    play_previous_requested = pyqtSignal()
    volume_changed = pyqtSignal(float)

    def __init__(self, music_manager: EnhancedMusicManager):
        super().__init__()
        self.music_manager = music_manager
        self.setup_ui()
        self.setup_timer()

    def setup_ui(self):
        """Setup the music player UI."""
        layout = QVBoxLayout()

        # Current track info
        self.track_label = QLabel("No track playing")
        self.track_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.track_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.track_label)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)  # Default range
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("0:00 / 0:00")
        layout.addWidget(self.progress_bar)

        # Playback controls
        controls_layout = QHBoxLayout()

        self.previous_btn = QPushButton("⏮")
        self.previous_btn.clicked.connect(self.play_previous_requested.emit)
        self.previous_btn.setToolTip("Previous Track")
        controls_layout.addWidget(self.previous_btn)

        self.play_pause_btn = QPushButton("▶")
        self.play_pause_btn.clicked.connect(self.toggle_playback)
        self.play_pause_btn.setToolTip("Play/Pause")
        controls_layout.addWidget(self.play_pause_btn)

        self.next_btn = QPushButton("⏭")
        self.next_btn.clicked.connect(self.play_next_requested.emit)
        self.next_btn.setToolTip("Next Track")
        controls_layout.addWidget(self.next_btn)

        layout.addLayout(controls_layout)

        # Volume control
        volume_layout = QHBoxLayout()
        volume_layout.addWidget(QLabel("🔊"))

        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(50)
        self.volume_slider.valueChanged.connect(self.on_volume_changed)
        volume_layout.addWidget(self.volume_slider)

        self.volume_label = QLabel("50%")
        volume_layout.addWidget(self.volume_label)

        layout.addLayout(volume_layout)

        self.setLayout(layout)

    def setup_timer(self):
        """Setup timer for progress updates."""
        self.progress_timer = QTimer()
        self.progress_timer.timeout.connect(self.update_progress)

    def toggle_playback(self):
        """Toggle between play and pause."""
        if self.music_manager.is_playing:
            self.music_manager.stop_background_music()
            self.play_pause_btn.setText("▶")
            self.progress_timer.stop()
        else:
            self.music_manager.play_background_music()
            self.play_pause_btn.setText("⏸")
            self.progress_timer.start(1000)  # Update every second

    def on_volume_changed(self, value):
        """Handle volume change."""
        volume = value / 100.0
        self.volume_label.setText(f"{value}%")
        self.music_manager.set_volume(volume)
        self.volume_changed.emit(volume)

    def update_progress(self):
        """Update progress bar (simulated since pygame doesn't provide position)."""
        if self.music_manager.is_playing:
            # Simulate progress (in a real implementation, you'd get actual position)
            current = self.progress_bar.value() + 2
            if current >= self.progress_bar.maximum():
                current = 0  # Reset for loop
            self.progress_bar.setValue(current)

    def update_track_info(self, track_name: str):
        """Update current track display."""
        if track_name:
            self.track_label.setText(f"Now: {track_name}")
        else:
            self.track_label.setText("No track playing")

    def set_playing_state(self, is_playing: bool):
        """Set the playing state of controls."""
        self.play_pause_btn.setText("⏸" if is_playing else "▶")
        if is_playing:
            self.progress_timer.start(1000)
        else:
            self.progress_timer.stop()


class MusicPlaylistWidget(QWidget):
    """Playlist management widget."""

    track_selected = pyqtSignal(str)
    playlist_loaded = pyqtSignal(str)

    def __init__(self, music_manager: EnhancedMusicManager):
        super().__init__()
        self.music_manager = music_manager
        self.setup_ui()
        self.load_music_library()

    def setup_ui(self):
        """Setup the playlist UI."""
        layout = QVBoxLayout()

        # Genre selection
        genre_layout = QHBoxLayout()
        genre_layout.addWidget(QLabel("Genre:"))

        self.genre_combo = QComboBox()
        self.genre_combo.addItems(["All", "Classical", "Ambient", "Electronic", "Game Theme", "Custom"])
        self.genre_combo.currentTextChanged.connect(self.on_genre_changed)
        genre_layout.addWidget(self.genre_combo)

        layout.addLayout(genre_layout)

        # Playback options
        options_layout = QHBoxLayout()

        self.playlist_mode = QCheckBox("Playlist Mode")
        self.playlist_mode.toggled.connect(self.on_playlist_mode_toggled)
        options_layout.addWidget(self.playlist_mode)

        self.shuffle_checkbox = QCheckBox("Shuffle")
        self.shuffle_checkbox.toggled.connect(self.on_shuffle_toggled)
        options_layout.addWidget(self.shuffle_checkbox)

        self.loop_checkbox = QCheckBox("Loop")
        self.loop_checkbox.toggled.connect(self.on_loop_toggled)
        options_layout.addWidget(self.loop_checkbox)

        layout.addLayout(options_layout)

        # Track list
        self.track_list = QListWidget()
        self.track_list.itemDoubleClicked.connect(self.on_track_double_clicked)
        self.track_list.setAlternatingRowColors(True)
        layout.addWidget(self.track_list)

        # Custom playlist controls
        custom_layout = QHBoxLayout()

        self.add_files_btn = QPushButton("Add Files")
        self.add_files_btn.clicked.connect(self.add_custom_files)
        custom_layout.addWidget(self.add_files_btn)

        self.save_playlist_btn = QPushButton("Save Playlist")
        self.save_playlist_btn.clicked.connect(self.save_current_playlist)
        custom_layout.addWidget(self.save_playlist_btn)

        self.load_playlist_btn = QPushButton("Load Playlist")
        self.load_playlist_btn.clicked.connect(self.load_custom_playlist)
        custom_layout.addWidget(self.load_playlist_btn)

        layout.addLayout(custom_layout)

        self.setLayout(layout)

    def load_music_library(self):
        """Load available music tracks."""
        self.track_list.clear()
        all_tracks = self.music_manager.get_all_tracks()

        for genre, tracks in all_tracks.items():
            if tracks:
                # Add genre header
                header = QListWidgetItem(f"📁 {genre.upper()} ({len(tracks)} tracks)")
                header.setFont(QFont("Arial", 9, QFont.Weight.Bold))
                header.setBackground(Qt.GlobalColor.lightGray)
                header.setFlags(header.flags() & ~Qt.ItemFlag.ItemIsSelectable)
                self.track_list.addItem(header)

                # Add tracks
                for track_path in tracks:
                    track_name = os.path.basename(track_path)
                    item = QListWidgetItem(f"  🎵 {track_name}")
                    item.setData(Qt.ItemDataRole.UserRole, track_path)
                    item.setToolTip(f"Path: {track_path}")
                    self.track_list.addItem(item)

    def on_genre_changed(self, genre_text):
        """Handle genre selection change."""
        if genre_text == "All":
            self.load_music_library()
        else:
            self.filter_by_genre(genre_text.lower())

    def filter_by_genre(self, genre: str):
        """Filter track list by genre."""
        self.track_list.clear()
        tracks = self.music_manager.music_files.get(genre, [])

        for track_path in tracks:
            track_name = os.path.basename(track_path)
            item = QListWidgetItem(f"🎵 {track_name}")
            item.setData(Qt.ItemDataRole.UserRole, track_path)
            self.track_list.addItem(item)

    def on_track_double_clicked(self, item):
        """Handle double-click on track."""
        track_path = item.data(Qt.ItemDataRole.UserRole)
        if track_path and os.path.exists(track_path):
            self.track_selected.emit(track_path)

    def on_playlist_mode_toggled(self, checked):
        """Handle playlist mode toggle."""
        self.music_manager.set_playlist_mode(checked)
        self.load_music_library()

    def on_shuffle_toggled(self, checked):
        """Handle shuffle toggle."""
        self.music_manager.set_shuffle(checked)

    def on_loop_toggled(self, checked):
        """Handle loop toggle."""
        self.music_manager.set_loop(checked)

    def add_custom_files(self):
        """Add custom music files."""
        files, _ = QFileDialog.getOpenFileNames(
            self, "Add Music Files", "",
            "Audio Files (*.mp3 *.wav *.ogg *.flac)"
        )

        for file_path in files:
            if self.music_manager.add_custom_track(file_path):
                print(f"Added custom track: {os.path.basename(file_path)}")

        self.load_music_library()

    def save_current_playlist(self):
        """Save current track selection as playlist."""
        selected_tracks = []
        for i in range(self.track_list.count()):
            item = self.track_list.item(i)
            track_path = item.data(Qt.ItemDataRole.UserRole)
            if track_path:
                selected_tracks.append(track_path)

        if selected_tracks:
            playlist_name, ok = QFileDialog.getSaveFileName(
                self, "Save Playlist", "", "Playlist Files (*.m3u)"
            )
            if ok and playlist_name:
                if self.music_manager.create_playlist_from_tracks(selected_tracks,
                                                               os.path.basename(playlist_name)):
                    print(f"Saved playlist: {playlist_name}")

    def load_custom_playlist(self):
        """Load a custom playlist."""
        playlist_file, _ = QFileDialog.getOpenFileName(
            self, "Load Playlist", "", "Playlist Files (*.m3u)"
        )

        if playlist_file:
            if self.music_manager.load_playlist(playlist_file):
                self.playlist_loaded.emit(playlist_file)
                self.load_music_library()


class MusicControlPanel(QWidget):
    """Main music control panel with player and playlist."""

    music_settings_changed = pyqtSignal(dict)

    def __init__(self, music_manager: Optional[EnhancedMusicManager] = None):
        super().__init__()
        self.music_manager = music_manager or EnhancedMusicManager()
        self.setup_ui()
        self.connect_signals()

        # Initialize music system
        if self.music_manager.initialize():
            print("Music system initialized successfully")
        else:
            print("Failed to initialize music system")

    def setup_ui(self):
        """Setup the main control panel UI."""
        layout = QVBoxLayout()

        # Title
        title = QLabel("Music Control")
        title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Create splitter for player and playlist
        splitter = QSplitter(Qt.Orientation.Vertical)

        # Music player widget
        self.player_widget = MusicPlayerWidget(self.music_manager)
        splitter.addWidget(self.player_widget)

        # Playlist widget
        self.playlist_widget = MusicPlaylistWidget(self.music_manager)
        splitter.addWidget(self.playlist_widget)

        # Set splitter sizes (player smaller, playlist larger)
        splitter.setSizes([150, 400])

        layout.addWidget(splitter)

        # Status bar
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("color: gray; font-size: 9px;")
        layout.addWidget(self.status_label)

        self.setLayout(layout)

    def connect_signals(self):
        """Connect all signals."""
        # Player signals
        self.player_widget.play_next_requested.connect(self.next_track)
        self.player_widget.play_previous_requested.connect(self.previous_track)
        self.player_widget.volume_changed.connect(self.on_volume_changed)

        # Playlist signals
        self.playlist_widget.track_selected.connect(self.play_track)
        self.playlist_widget.playlist_loaded.connect(self.on_playlist_loaded)

    def toggle_music(self, enabled: bool):
        """Toggle music playback."""
        if enabled:
            self.player_widget.toggle_playback()
            self.status_label.setText("Music enabled")
        else:
            self.music_manager.stop_background_music()
            self.player_widget.set_playing_state(False)
            self.status_label.setText("Music disabled")

    def play_track(self, track_path: str):
        """Play a specific track."""
        if self.music_manager._play_track(track_path):
            self.player_widget.update_track_info(os.path.basename(track_path))
            self.player_widget.set_playing_state(True)
            self.status_label.setText(f"Playing: {os.path.basename(track_path)}")

    def next_track(self):
        """Play next track."""
        if self.music_manager.next_track():
            self.update_display()

    def previous_track(self):
        """Play previous track."""
        if self.music_manager.previous_track():
            self.update_display()

    def on_volume_changed(self, volume: float):
        """Handle volume change."""
        settings = {'volume': volume}
        self.music_settings_changed.emit(settings)
        self.status_label.setText(f"Volume: {int(volume * 100)}%")

    def on_playlist_loaded(self, playlist_path: str):
        """Handle playlist loading."""
        self.status_label.setText(f"Loaded playlist: {os.path.basename(playlist_path)}")
        self.update_display()

    def update_display(self):
        """Update the display with current music status."""
        status = self.music_manager.get_status()

        if status['current_track']:
            self.player_widget.update_track_info(status['current_track'])
        else:
            self.player_widget.update_track_info("No track playing")

        self.player_widget.set_playing_state(status['playing'])

        # Update status with additional info
        if status['playing']:
            if status['playlist_mode']:
                info = f"Track {status['current_index'] + 1}/{status['total_tracks']}"
            else:
                info = f"Genre: {status['genre']}"
            self.status_label.setText(f"Playing | {info}")

    def get_music_settings(self) -> Dict:
        """Get current music settings."""
        status = self.music_manager.get_status()
        return {
            'enabled': status['playing'],
            'volume': status['volume'],
            'genre': status['genre'],
            'playlist_mode': status['playlist_mode'],
            'shuffle': status['shuffle'],
            'loop': status['loop']
        }

    def apply_music_settings(self, settings: Dict):
        """Apply music settings."""
        if 'volume' in settings:
            self.player_widget.volume_slider.setValue(int(settings['volume'] * 100))

        if 'genre' in settings:
            genre_map = {
                'classical': 'Classical',
                'ambient': 'Ambient',
                'electronic': 'Electronic',
                'game_theme': 'Game Theme',
                'custom': 'Custom'
            }
            genre_text = genre_map.get(settings['genre'], 'All')
            self.playlist_widget.genre_combo.setCurrentText(genre_text)

        if 'playlist_mode' in settings:
            self.playlist_widget.playlist_mode.setChecked(settings['playlist_mode'])

        if 'shuffle' in settings:
            self.playlist_widget.shuffle_checkbox.setChecked(settings['shuffle'])

        if 'loop' in settings:
            self.playlist_widget.loop_checkbox.setChecked(settings['loop'])