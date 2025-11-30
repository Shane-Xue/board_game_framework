"""
Player profile management system for saving and loading AI configurations.
"""

import json
import time
from typing import Dict, List, Any, Optional
from pathlib import Path
from dataclasses import dataclass, asdict
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QListWidget, QComboBox, QSpinBox,
    QGroupBox, QFormLayout, QMessageBox, QTabWidget
)
from PyQt6.QtCore import Qt


@dataclass
class PlayerProfile:
    """Represents a player configuration profile."""
    name: str
    ai_type: str
    ai_depth: int
    description: str
    created_at: float
    last_used: float
    games_played: int
    wins: int
    losses: int
    draws: int
    win_rate: float
    custom_settings: Dict[str, Any]

    def __post_init__(self):
        """Calculate win rate if not provided."""
        if self.games_played > 0:
            self.win_rate = (self.wins / self.games_played) * 100
        else:
            self.win_rate = 0.0

    @classmethod
    def create_default(cls, name: str) -> 'PlayerProfile':
        """Create a default player profile."""
        return cls(
            name=name,
            ai_type="Minimax",
            ai_depth=3,
            description=f"Default profile for {name}",
            created_at=time.time(),
            last_used=time.time(),
            games_played=0,
            wins=0,
            losses=0,
            draws=0,
            win_rate=0.0,
            custom_settings={}
        )


class PlayerProfileManager:
    """Manages player profiles with persistence."""

    def __init__(self, profiles_dir: str = "player_profiles"):
        """Initialize profile manager."""
        self.profiles_dir = Path(profiles_dir)
        self.profiles_dir.mkdir(exist_ok=True)
        self.profiles_file = self.profiles_dir / "profiles.json"
        self.profiles: Dict[str, PlayerProfile] = {}
        self.load_profiles()

    def load_profiles(self):
        """Load profiles from file."""
        try:
            if self.profiles_file.exists():
                with open(self.profiles_file, 'r') as f:
                    data = json.load(f)

                for name, profile_data in data.items():
                    self.profiles[name] = PlayerProfile(**profile_data)

                print(f"Loaded {len(self.profiles)} player profiles")
            else:
                # Create default profiles
                self.create_default_profiles()
        except Exception as e:
            print(f"Error loading profiles: {e}")
            self.create_default_profiles()

    def create_default_profiles(self):
        """Create default player profiles."""
        default_profiles = [
            ("Beginner", "Random", 1, "Easy AI for beginners"),
            ("Intermediate", "Minimax", 3, "Balanced AI for casual play"),
            ("Advanced", "Minimax", 5, "Strong AI for experienced players"),
            ("Expert", "Minimax", 6, "Very strong AI for experts")
        ]

        for name, ai_type, depth, description in default_profiles:
            profile = PlayerProfile(
                name=name,
                ai_type=ai_type,
                ai_depth=depth,
                description=description,
                created_at=time.time(),
                last_used=time.time(),
                games_played=0,
                wins=0,
                losses=0,
                draws=0,
                win_rate=0.0,
                custom_settings={}
            )
            self.profiles[name] = profile

        self.save_profiles()

    def save_profiles(self):
        """Save profiles to file."""
        try:
            # Create backup
            backup_file = self.profiles_file.with_suffix('.json.bak')
            if self.profiles_file.exists():
                import shutil
                shutil.copy2(self.profiles_file, backup_file)

            # Save current profiles
            profiles_data = {name: asdict(profile) for name, profile in self.profiles.items()}
            with open(self.profiles_file, 'w') as f:
                json.dump(profiles_data, f, indent=2, default=str)

            print(f"Saved {len(self.profiles)} player profiles")
        except Exception as e:
            print(f"Error saving profiles: {e}")

    def get_profile(self, name: str) -> Optional[PlayerProfile]:
        """Get a profile by name."""
        return self.profiles.get(name)

    def save_profile(self, profile: PlayerProfile):
        """Save or update a profile."""
        profile.last_used = time.time()
        self.profiles[profile.name] = profile
        self.save_profiles()

    def delete_profile(self, name: str) -> bool:
        """Delete a profile by name."""
        if name in self.profiles:
            del self.profiles[name]
            self.save_profiles()
            return True
        return False

    def get_all_profiles(self) -> List[PlayerProfile]:
        """Get all profiles, sorted by last used."""
        return sorted(
            self.profiles.values(),
            key=lambda p: p.last_used,
            reverse=True
        )

    def get_profile_names(self) -> List[str]:
        """Get all profile names."""
        return list(self.profiles.keys())

    def update_profile_stats(self, name: str, won: bool, lost: bool, draw: bool):
        """Update profile statistics after a game."""
        if name in self.profiles:
            profile = self.profiles[name]
            profile.games_played += 1
            if won:
                profile.wins += 1
            if lost:
                profile.losses += 1
            if draw:
                profile.draws += 1

            # Recalculate win rate
            if profile.games_played > 0:
                profile.win_rate = (profile.wins / profile.games_played) * 100

            profile.last_used = time.time()
            self.save_profiles()


class ProfileSelectorDialog(QDialog):
    """Dialog for selecting and managing player profiles."""

    def __init__(self, profile_manager: PlayerProfileManager, current_profile: str = "", parent=None):
        super().__init__(parent)
        self.profile_manager = profile_manager
        self.current_profile = current_profile
        self.selected_profile = None
        self.setup_ui()

    def setup_ui(self):
        """Setup the dialog UI."""
        self.setWindowTitle("Select Player Profile")
        self.setModal(True)
        self.resize(500, 400)

        layout = QVBoxLayout(self)

        # Profile list
        self.profile_list = QListWidget()
        self.populate_profile_list()
        self.profile_list.itemDoubleClicked.connect(self.accept_selection)
        layout.addWidget(QLabel("Available Profiles:"))
        layout.addWidget(self.profile_list)

        # Profile details
        details_group = QGroupBox("Profile Details")
        details_layout = QFormLayout()

        self.name_label = QLabel("")
        details_layout.addRow("Name:", self.name_label)

        self.ai_type_label = QLabel("")
        details_layout.addRow("AI Type:", self.ai_type_label)

        self.depth_label = QLabel("")
        details_layout.addRow("AI Depth:", self.depth_label)

        self.description_label = QLabel("")
        self.description_label.setWordWrap(True)
        details_layout.addRow("Description:", self.description_label)

        self.stats_label = QLabel("")
        self.stats_label.setWordWrap(True)
        details_layout.addRow("Statistics:", self.stats_label)

        details_group.setLayout(details_layout)
        layout.addWidget(details_group)

        # Buttons
        button_layout = QHBoxLayout()

        self.new_button = QPushButton("New Profile")
        self.new_button.clicked.connect(self.create_new_profile)
        button_layout.addWidget(self.new_button)

        self.edit_button = QPushButton("Edit Profile")
        self.edit_button.clicked.connect(self.edit_selected_profile)
        button_layout.addWidget(self.edit_button)

        self.delete_button = QPushButton("Delete Profile")
        self.delete_button.clicked.connect(self.delete_selected_profile)
        button_layout.addWidget(self.delete_button)

        button_layout.addStretch()

        self.select_button = QPushButton("Select")
        self.select_button.clicked.connect(self.accept_selection)
        button_layout.addWidget(self.select_button)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)

        layout.addLayout(button_layout)

        # Connect selection change
        self.profile_list.currentRowChanged.connect(self.on_selection_changed)

        # Select current profile if exists
        if self.current_profile:
            items = self.profile_list.findItems(self.current_profile, Qt.MatchFlag.MatchExactly)
            if items:
                self.profile_list.setCurrentItem(items[0])

    def populate_profile_list(self):
        """Populate the profile list."""
        self.profile_list.clear()
        profiles = self.profile_manager.get_all_profiles()

        for profile in profiles:
            # Format profile name with stats
            display_name = f"{profile.name}"
            if profile.games_played > 0:
                display_name += f" ({profile.win_rate:.1f}% win rate, {profile.games_played} games)"
            else:
                display_name += " (new)"

            self.profile_list.addItem(display_name)

    def on_selection_changed(self, row):
        """Handle profile selection change."""
        if 0 <= row < len(self.profile_manager.get_all_profiles()):
            profile = self.profile_manager.get_all_profiles()[row]
            self.selected_profile = profile
            self.update_profile_details(profile)

    def update_profile_details(self, profile: PlayerProfile):
        """Update the profile details display."""
        self.name_label.setText(profile.name)
        self.ai_type_label.setText(profile.ai_type)
        self.depth_label.setText(str(profile.ai_depth))
        self.description_label.setText(profile.description)

        stats_text = f"Games played: {profile.games_played}\n"
        if profile.games_played > 0:
            stats_text += f"Wins: {profile.wins}, Losses: {profile.losses}, Draws: {profile.draws}\n"
            stats_text += f"Win rate: {profile.win_rate:.1f}%\n"
        else:
            stats_text += "No games played yet\n"

        stats_text += f"Created: {time.strftime('%Y-%m-%d %H:%M', time.localtime(profile.created_at))}\n"
        stats_text += f"Last used: {time.strftime('%Y-%m-%d %H:%M', time.localtime(profile.last_used))}"

        self.stats_label.setText(stats_text)

    def accept_selection(self):
        """Accept the selected profile."""
        if self.selected_profile:
            self.accept()
        else:
            QMessageBox.warning(self, "No Selection", "Please select a profile first.")

    def create_new_profile(self):
        """Create a new profile."""
        dialog = ProfileEditDialog(self.profile_manager, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            profile = dialog.get_profile()
            if profile:
                self.profile_manager.save_profile(profile)
                self.populate_profile_list()

    def edit_selected_profile(self):
        """Edit the selected profile."""
        if self.selected_profile:
            dialog = ProfileEditDialog(
                self.profile_manager,
                existing_profile=self.selected_profile,
                parent=self
            )
            if dialog.exec() == QDialog.DialogCode.Accepted:
                profile = dialog.get_profile()
                if profile:
                    self.profile_manager.save_profile(profile)
                    self.populate_profile_list()

    def delete_selected_profile(self):
        """Delete the selected profile."""
        if self.selected_profile:
            reply = QMessageBox.question(
                self, "Delete Profile",
                f"Are you sure you want to delete the profile '{self.selected_profile.name}'?\n"
                f"This cannot be undone!",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.profile_manager.delete_profile(self.selected_profile.name)
                self.populate_profile_list()
                if self.selected_profile == self.profile_manager.get_profile(self.current_profile):
                    self.current_profile = ""

    def get_selected_profile(self) -> Optional[PlayerProfile]:
        """Get the selected profile."""
        return self.selected_profile


class ProfileEditDialog(QDialog):
    """Dialog for creating or editing a player profile."""

    def __init__(self, profile_manager: PlayerProfileManager,
                 existing_profile: Optional[PlayerProfile] = None, parent=None):
        super().__init__(parent)
        self.profile_manager = profile_manager
        self.existing_profile = existing_profile
        self.setup_ui()

    def setup_ui(self):
        """Setup the dialog UI."""
        self.setWindowTitle("Edit Player Profile" if self.existing_profile else "New Player Profile")
        self.setModal(True)
        self.resize(400, 300)

        layout = QFormLayout(self)

        # Profile name
        self.name_edit = QLineEdit()
        if self.existing_profile:
            self.name_edit.setText(self.existing_profile.name)
            self.name_edit.setEnabled(False)  # Don't allow editing name
        layout.addRow("Profile Name:", self.name_edit)

        # AI type
        self.ai_type_combo = QComboBox()
        self.ai_type_combo.addItems(["Random", "Minimax"])
        if self.existing_profile:
            self.ai_type_combo.setCurrentText(self.existing_profile.ai_type)
        layout.addRow("AI Type:", self.ai_type_combo)

        # AI depth
        self.depth_spin = QSpinBox()
        self.depth_spin.setRange(1, 6)
        self.depth_spin.setValue(3)
        if self.existing_profile:
            self.depth_spin.setValue(self.existing_profile.ai_depth)
        layout.addRow("AI Depth:", self.depth_spin)

        # Description
        self.description_edit = QLineEdit()
        if self.existing_profile:
            self.description_edit.setText(self.existing_profile.description)
        layout.addRow("Description:", self.description_edit)

        # Buttons
        button_layout = QHBoxLayout()

        self.ok_button = QPushButton("Save")
        self.ok_button.clicked.connect(self.accept)
        button_layout.addWidget(self.ok_button)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)

        layout.addRow(button_layout)

    def get_profile(self) -> Optional[PlayerProfile]:
        """Get the created/edited profile."""
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Invalid Name", "Please enter a profile name.")
            return None

        # Check for duplicate names (only for new profiles)
        if not self.existing_profile:
            existing = self.profile_manager.get_profile(name)
            if existing:
                QMessageBox.warning(self, "Duplicate Name",
                                 f"A profile with name '{name}' already exists.")
                return None

        if self.existing_profile:
            # Update existing profile
            profile = self.existing_profile
            profile.ai_type = self.ai_type_combo.currentText()
            profile.ai_depth = self.depth_spin.value()
            profile.description = self.description_edit.text()
            profile.last_used = time.time()
        else:
            # Create new profile
            profile = PlayerProfile(
                name=name,
                ai_type=self.ai_type_combo.currentText(),
                ai_depth=self.depth_spin.value(),
                description=self.description_edit.text(),
                created_at=time.time(),
                last_used=time.time(),
                games_played=0,
                wins=0,
                losses=0,
                draws=0,
                win_rate=0.0,
                custom_settings={}
            )

        return profile


# Global profile manager instance
_global_profile_manager = None

def get_profile_manager() -> PlayerProfileManager:
    """Get the global profile manager instance."""
    global _global_profile_manager
    if _global_profile_manager is None:
        _global_profile_manager = PlayerProfileManager()
    return _global_profile_manager

def select_player_profile(current_profile: str = "", parent=None) -> Optional[PlayerProfile]:
    """Show dialog to select a player profile."""
    manager = get_profile_manager()
    dialog = ProfileSelectorDialog(manager, current_profile, parent)
    if dialog.exec() == QDialog.DialogCode.Accepted:
        return dialog.get_selected_profile()
    return None

def update_profile_stats(player_name: str, won: bool, lost: bool, draw: bool):
    """Update player profile statistics after a game."""
    manager = get_profile_manager()
    manager.update_profile_stats(player_name, won, lost, draw)