"""
Music manager for background music playback.
"""

import os
import random
from typing import List, Optional, Dict
from threading import Thread, Event
import time

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


class MusicManager:
    """Manages background music playback."""

    def __init__(self):
        self.is_initialized = False
        self.current_track: Optional[str] = None
        self.is_playing = False
        self.volume = 0.5
        self.music_files: Dict[str, List[str]] = {
            'classical': [],
            'ambient': [],
            'electronic': [],
            'game_theme': []
        }
        self.current_genre = 'ambient'
        self.playlist_mode = True
        self.shuffle = True
        self.stop_event = Event()
        self.play_thread: Optional[Thread] = None

        # Try to initialize pygame mixer
        if PYGAME_AVAILABLE:
            try:
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
                self.is_initialized = True
                self.load_music_files()
            except Exception as e:
                print(f"Failed to initialize audio system: {e}")
                self.is_initialized = False

    def load_music_files(self):
        """Load available music files."""
        # Check for converted music directory first
        converted_music_dir = r"M:\Converted"
        music_dir = os.path.join(os.path.dirname(__file__), '..', 'assets', 'music')

        # Use converted directory if available, otherwise use assets directory
        if os.path.exists(converted_music_dir):
            music_dir = converted_music_dir
            print(f"Using music from converted directory: {music_dir}")
        else:
            os.makedirs(music_dir, exist_ok=True)
            print(f"Using music from assets directory: {music_dir}")

        # Search for music files
        for root, dirs, files in os.walk(music_dir):
            for file in files:
                if file.lower().endswith(('.mp3', '.wav', '.ogg', '.flac')):
                    file_path = os.path.join(root, file)
                    file_lower = file.lower()

                    # Categorize by filename
                    if any(keyword in file_lower for keyword in ['classical', 'piano', 'orchestra']):
                        self.music_files['classical'].append(file_path)
                    elif any(keyword in file_lower for keyword in ['ambient', 'chill', 'relax']):
                        self.music_files['ambient'].append(file_path)
                    elif any(keyword in file_lower for keyword in ['electronic', 'synth', 'techno']):
                        self.music_files['electronic'].append(file_path)
                    else:
                        self.music_files['game_theme'].append(file_path)

        # If no files found, create placeholder message
        for genre in self.music_files:
            if not self.music_files[genre]:
                print(f"No music files found for genre: {genre}")

        print(f"Loaded music files: {sum(len(files) for files in self.music_files.values())} total")

    def play_background_music(self, genre: str = None):
        """Start playing background music."""
        if not self.is_initialized:
            return False

        if genre:
            self.current_genre = genre

        if not self.music_files[self.current_genre]:
            return False

        # Stop current playback
        self.stop_music()

        # Start playback in a separate thread
        self.stop_event.clear()
        self.play_thread = Thread(target=self._music_loop, daemon=True)
        self.play_thread.start()

        return True

    def _music_loop(self):
        """Main music playback loop."""
        playlist = self.music_files[self.current_genre].copy()

        if self.shuffle:
            random.shuffle(playlist)

        while not self.stop_event.is_set() and playlist:
            track = playlist.pop(0)

            try:
                # Load and play track
                pygame.mixer.music.load(track)
                pygame.mixer.music.set_volume(self.volume)
                pygame.mixer.music.play()

                self.current_track = track
                self.is_playing = True

                # Wait for track to finish or stop event
                while not self.stop_event.is_set() and pygame.mixer.music.get_busy():
                    time.sleep(0.5)

                self.current_track = None
                self.is_playing = False

                # If playlist is exhausted and we're in playlist mode, reshuffle
                if not playlist and self.playlist_mode:
                    playlist = self.music_files[self.current_genre].copy()
                    if self.shuffle:
                        random.shuffle(playlist)

            except Exception as e:
                print(f"Error playing music track {track}: {e}")
                continue

    def stop_music(self):
        """Stop background music playback."""
        self.stop_event.set()

        if self.is_initialized:
            pygame.mixer.music.stop()

        if self.play_thread and self.play_thread.is_alive():
            self.play_thread.join(timeout=2.0)

        self.current_track = None
        self.is_playing = False

    def pause_music(self):
        """Pause music playback."""
        if self.is_initialized and self.is_playing:
            pygame.mixer.music.pause()
            self.is_playing = False

    def resume_music(self):
        """Resume music playback."""
        if self.is_initialized and not self.is_playing and self.current_track:
            pygame.mixer.music.unpause()
            self.is_playing = True

    def set_volume(self, volume: float):
        """Set music volume (0.0 to 1.0)."""
        self.volume = max(0.0, min(1.0, volume))
        if self.is_initialized:
            pygame.mixer.music.set_volume(self.volume)

    def next_track(self):
        """Skip to the next track."""
        if not self.is_playing or not self.play_thread or not self.play_thread.is_alive():
            return

        # Signal current track to stop
        if self.is_initialized:
            pygame.mixer.music.stop()

    def set_genre(self, genre: str):
        """Change music genre."""
        if genre in self.music_files:
            self.current_genre = genre
            if self.is_playing:
                self.play_background_music()

    def get_available_genres(self) -> List[str]:
        """Get list of available genres with music."""
        return [genre for genre, files in self.music_files.items() if files]

    def get_current_track_info(self) -> Dict[str, str]:
        """Get information about the currently playing track."""
        if self.current_track:
            return {
                'file': os.path.basename(self.current_track),
                'path': self.current_track,
                'genre': self.current_genre
            }
        return {}

    def create_sample_music(self):
        """Create sample music files if none exist."""
        if not PYGAME_AVAILABLE:
            return

        try:
            # Create simple generated music using pygame sound generation
            # This is a placeholder - in a real implementation, you might
            # want to include actual music files or use a music generation library

            sample_dir = os.path.join(os.path.dirname(__file__), '..', 'assets', 'music')
            os.makedirs(sample_dir, exist_ok=True)

            # Create a simple ambient sound
            sample_rate = 22050
            duration = 30  # seconds
            frequency = 440  # Hz

            # Generate simple sine wave (placeholder)
            import numpy as np
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            wave = np.sin(frequency * t * 2 * np.pi) * 0.1

            # Convert to 16-bit integers
            wave = (wave * 32767).astype(np.int16)

            # Create stereo sound
            stereo_wave = np.zeros((len(wave), 2), dtype=np.int16)
            stereo_wave[:, 0] = wave
            stereo_wave[:, 1] = wave

            # Save as WAV file
            import wave
            sample_path = os.path.join(sample_dir, 'ambient_sample.wav')
            with wave.open(sample_path, 'w') as wav_file:
                wav_file.setnchannels(2)
                wav_file.setsampwidth(2)
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(stereo_wave.tobytes())

            print(f"Created sample music file: {sample_path}")

        except ImportError:
            print("NumPy not available for sample music generation")
        except Exception as e:
            print(f"Error creating sample music: {e}")

    def cleanup(self):
        """Cleanup resources."""
        self.stop_music()
        if self.is_initialized:
            pygame.mixer.quit()