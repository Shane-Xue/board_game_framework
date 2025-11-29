"""
Enhanced Music Manager with Playlist Support.
Supports custom music files, playlist management, and user-friendly interface.
"""

import os
import random
import json
from typing import List, Optional, Dict
try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


class EnhancedMusicManager:
    """Enhanced music manager with playlist support."""

    def __init__(self):
        self.is_initialized = False
        self.current_track = None
        self.current_index = 0
        self.is_playing = False
        self.volume = 0.5
        self.stop_event = None
        self.play_thread = None

        # Music file storage
        self.music_files = self._scan_music_directories()
        self.current_genre = 'ambient'  # Default genre
        self.playlist = []
        self.playlist_mode = False  # False = single track, True = playlist
        self.shuffle = False
        self.loop = False  # Whether to loop current track

        # Statistics
        self.tracks_played = 0

    def _scan_music_directories(self) -> Dict[str, List[str]]:
        """Scan all available music directories."""
        music_files = {
            'classical': [],
            'ambient': [],
            'electronic': [],
            'game_theme': [],
            'custom': []
        }

        # Scan directories in priority order
        music_dirs = [
            "assets/music/converted",  # High priority
            "assets/music",            # Standard
            "assets/music/classical",
            "assets/music/ambient",
            "assets/music/electronic",
            "assets/music/game_theme"
        ]

        for music_dir in music_dirs:
            if os.path.exists(music_dir):
                # Scan each category
                if music_dir.endswith("converted"):
                    # Converted directory - all types mixed
                    for file in os.listdir(music_dir):
                        if file.endswith(('.mp3', '.wav', '.ogg')):
                            category = self._categorize_music_file(file)
                            if category:
                                music_files[category].append(os.path.join(music_dir, file))
                else:
                    # Original directory - check subdirectories
                    for file in os.listdir(music_dir):
                        file_path = os.path.join(music_dir, file)
                        if file.endswith(('.mp3', '.wav', '.ogg')):
                            category = self._categorize_music_file(file)
                            if category:
                                music_files[category].append(file_path)

        total_tracks = sum(len(tracks) for tracks in music_files.values())
        print(f"Music scan complete: {total_tracks} tracks found")

        return music_files

    def _categorize_music_file(self, filename: str) -> Optional[str]:
        """Categorize music file by naming convention."""
        filename_lower = filename.lower()
        if 'classical' in filename_lower or 'symphony' in filename_lower:
            return 'classical'
        elif 'ambient' in filename_lower or 'atmosphere' in filename_lower:
            return 'ambient'
        elif 'electronic' in filename_lower or 'synth' in filename_lower:
            return 'electronic'
        elif 'theme' in filename_lower or 'soundtrack' in filename_lower:
            return 'game_theme'
        else:
            return 'custom'

    def initialize(self):
        """Initialize the music system."""
        if not PYGAME_AVAILABLE:
            print("Pygame not available, music disabled")
            return False

        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            self.is_initialized = True
            self._build_playlist()
            print(f"Enhanced music system initialized - {len(self.playlist)} tracks in playlist")
            return True
        except Exception as e:
            print(f"Failed to initialize audio system: {e}")
            return False

    def _build_playlist(self):
        """Build playlist from all available tracks."""
        self.playlist = []
        current_genre = self.music_files.get(self.current_genre, [])

        if self.playlist_mode:
            # Use genre-specific tracks
            self.playlist = current_genre.copy()
        else:
            # Use all available tracks
            for genre_tracks in self.music_files.values():
                self.playlist.extend(genre_tracks)

        if self.shuffle:
            random.shuffle(self.playlist)

        print(f"Playlist built: {len(self.playlist)} tracks, mode={'playlist' if self.playlist_mode else 'single'}")

    def get_all_tracks(self) -> Dict[str, List[str]]:
        """Get all available tracks organized by genre."""
        return self.music_files

    def add_custom_track(self, file_path: str):
        """Add a custom music track to the collection."""
        if os.path.exists(file_path) and file_path.endswith(('.mp3', '.wav', '.ogg')):
            filename = os.path.basename(file_path)
            category = self._categorize_music_file(filename)
            if category:
                self.music_files[category].append(file_path)
                self.music_files['custom'].append(file_path)
                print(f"Added custom track: {filename}")

                # Rebuild playlist if needed
                if self.playlist_mode and self.current_genre == category:
                    self._build_playlist()
                return True
        return False

    def create_playlist_from_tracks(self, track_paths: List[str], name: str) -> bool:
        """Create a custom playlist from selected tracks."""
        if not track_paths:
            return False

        try:
            # Create custom playlist file
            playlist_path = f"playlists/{name}.m3u"
            os.makedirs("playlists", exist_ok=True)

            # Write M3U playlist file
            with open(playlist_path, 'w', encoding='utf-8') as f:
                f.write("#EXTM3U\n")
                for track_path in track_paths:
                    track_name = os.path.basename(track_path).replace('\\', '/')
                    f.write(f"{track_name}\n")
                f.write("\n")

            print(f"Created custom playlist: {name} with {len(track_paths)} tracks")
            return True

        except Exception as e:
            print(f"Failed to create playlist: {e}")
            return False

    def load_playlist(self, playlist_path: str) -> bool:
        """Load a custom playlist."""
        if not os.path.exists(playlist_path):
            return False

        try:
            with open(playlist_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            # Parse M3U playlist format
            if lines and lines[0].startswith("#EXTM3U"):
                track_paths = []
                for line in lines[1:]:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        # Convert back to full path
                        for music_dir in ["assets/music", "assets/music/converted"]:
                            full_path = os.path.join(music_dir, line)
                            if os.path.exists(full_path):
                                track_paths.append(full_path)
                                break

                if track_paths:
                    self.playlist = track_paths
                    self.current_index = 0
                    print(f"Loaded playlist: {len(track_paths)} tracks")
                    return True

        except Exception as e:
            print(f"Failed to load playlist: {e}")
            return False

    def set_genre(self, genre: str):
        """Set current genre and rebuild playlist."""
        if genre != self.current_genre:
            self.current_genre = genre
            self.current_index = 0
            self._build_playlist()

    def set_playlist_mode(self, enabled: bool):
        """Enable/disable playlist mode."""
        self.playlist_mode = enabled
        self._build_playlist()

    def set_shuffle(self, enabled: bool):
        """Enable/disable shuffle in playlist mode."""
        self.shuffle = enabled
        if self.playlist_mode:
            random.shuffle(self.playlist)

    def set_loop(self, enabled: bool):
        """Enable/disable loop for single track playback."""
        self.loop = enabled
        if self.loop and not self.playlist_mode:
            # Loop only makes sense for single track mode
            self.stop_background_music()

    def play_background_music(self):
        """Play background music."""
        if not self.is_initialized:
            return

        # Stop current playback
        self.stop_background_music()

        if not self.playlist:
            return

        try:
            # Select track based on mode
            if self.playlist_mode and self.playlist:
                # Playlist mode
                track_path = self.playlist[self.current_index % len(self.playlist)]
            else:
                # Single track mode - use genre
                genre_tracks = self.music_files.get(self.current_genre, [])
                if genre_tracks:
                    track_path = random.choice(genre_tracks)
                else:
                    print(f"No tracks available for genre: {self.current_genre}")
                    return

            # Play track
            self._play_track(track_path)
            self.is_playing = True
            self.tracks_played += 1

        except Exception as e:
            print(f"Music playback error: {e}")

    def _play_track(self, track_path: str):
        """Play a single track."""
        try:
            if not os.path.exists(track_path):
                print(f"Track not found: {track_path}")
                return False

            # Load and play the track
            pygame.mixer.music.load(track_path)
            pygame.mixer.music.set_volume(self.volume)  # Set volume after loading
            pygame.mixer.music.play(-1)  # Loop indefinitely

            self.current_track = os.path.basename(track_path)
            self.is_playing = True
            print(f"Now playing: {self.current_track} (volume: {self.volume:.2f})")
            return True

        except Exception as e:
            print(f"Failed to play track: {e}")
            self.is_playing = False
            return False

    def stop_background_music(self):
        """Stop background music."""
        if self.is_initialized:
            try:
                pygame.mixer.music.stop()
                self.is_playing = False
                print("Background music stopped")
            except Exception as e:
                print(f"Error stopping music: {e}")
                self.is_playing = False

    def next_track(self):
        """Skip to next track in playlist."""
        if self.playlist_mode and self.playlist:
            self.current_index = (self.current_index + 1) % len(self.playlist)
            track_path = self.playlist[self.current_index]
            return self._play_track(track_path)
        return False

    def previous_track(self):
        """Go to previous track in playlist."""
        if self.playlist_mode and self.playlist:
            self.current_index = (self.current_index - 1) % len(self.playlist)
            track_path = self.playlist[self.current_index]
            return self._play_track(track_path)
        return False

    def set_volume(self, volume: float):
        """Set music volume (0.0 to 1.0)."""
        if 0.0 <= volume <= 1.0:
            self.volume = volume
            if self.is_initialized:
                try:
                    pygame.mixer.music.set_volume(volume)
                    print(f"Volume set to {volume:.2f}")
                except Exception as e:
                    print(f"Failed to set volume: {e}")

    def get_status(self) -> Dict[str, any]:
        """Get current music status."""
        return {
            'initialized': self.is_initialized,
            'playing': self.is_playing,
            'current_track': self.current_track,
            'current_index': self.current_index,
            'total_tracks': len(self.playlist),
            'genre': self.current_genre,
            'playlist_mode': self.playlist_mode,
            'shuffle': self.shuffle,
            'loop': self.loop,
            'volume': self.volume,
            'tracks_played': self.tracks_played
        }