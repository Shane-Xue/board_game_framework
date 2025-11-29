"""
Sound effects manager for game events.
"""

import os
from typing import Dict, List, Optional
import threading

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


class SoundEffects:
    """Manages sound effects for game events."""

    def __init__(self):
        self.is_initialized = False
        self.volume = 0.7
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.enabled = True

        # Try to initialize pygame mixer if not already initialized
        if PYGAME_AVAILABLE:
            try:
                if not pygame.mixer.get_init():
                    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
                self.is_initialized = True
                self.load_sound_files()
            except Exception as e:
                print(f"Failed to initialize sound effects: {e}")
                self.is_initialized = False

    def load_sound_files(self):
        """Load sound effect files."""
        # Create sounds directory if it doesn't exist
        sounds_dir = os.path.join(os.path.dirname(__file__), '..', 'assets', 'sounds')
        os.makedirs(sounds_dir, exist_ok=True)

        # Define sound effects and their expected filenames
        sound_files = {
            'move': ['move.wav', 'move.mp3', 'move.ogg'],
            'capture': ['capture.wav', 'capture.mp3', 'capture.ogg'],
            'illegal_move': ['illegal.wav', 'illegal.mp3', 'illegal.ogg'],
            'game_over': ['game_over.wav', 'game_over.mp3', 'game_over.ogg'],
            'victory': ['victory.wav', 'victory.mp3', 'victory.ogg'],
            'defeat': ['defeat.wav', 'defeat.mp3', 'defeat.ogg'],
            'select': ['select.wav', 'select.mp3', 'select.ogg'],
            'arrow_shoot': ['arrow.wav', 'arrow.mp3', 'arrow.ogg'],
            'stone_place': ['stone.wav', 'stone.mp3', 'stone.ogg'],
            'ui_click': ['click.wav', 'click.mp3', 'click.ogg'],
            'notification': ['notification.wav', 'notification.mp3', 'notification.ogg']
        }

        # Load available sound files
        for effect_name, filenames in sound_files.items():
            for filename in filenames:
                filepath = os.path.join(sounds_dir, filename)
                if os.path.exists(filepath):
                    try:
                        sound = pygame.mixer.Sound(filepath)
                        self.sounds[effect_name] = sound
                        print(f"Loaded sound effect: {effect_name} from {filename}")
                        break
                    except Exception as e:
                        print(f"Error loading sound {filepath}: {e}")

        # Create generated sounds for missing effects
        self.create_generated_sounds(sounds_dir)

        print(f"Loaded {len(self.sounds)} sound effects")

    def create_generated_sounds(self, sounds_dir: str):
        """Create generated sound effects for missing files."""
        try:
            # Import here to avoid dependency if not needed
            import numpy as np

            sample_rate = 22050

            # Generate simple sound effects
            sound_configs = {
                'move': {'frequency': 440, 'duration': 0.1, 'type': 'sine'},
                'capture': {'frequency': 330, 'duration': 0.2, 'type': 'square'},
                'illegal_move': {'frequency': 220, 'duration': 0.3, 'type': 'sawtooth'},
                'select': {'frequency': 880, 'duration': 0.05, 'type': 'sine'},
                'arrow_shoot': {'frequency': 660, 'duration': 0.15, 'type': 'triangle'},
                'stone_place': {'frequency': 550, 'duration': 0.08, 'type': 'sine'},
                'ui_click': {'frequency': 1000, 'duration': 0.03, 'type': 'square'},
                'notification': {'frequency': 770, 'duration': 0.25, 'type': 'sine'}
            }

            for effect_name, config in sound_configs.items():
                if effect_name not in self.sounds:
                    # Generate the sound
                    t = np.linspace(0, config['duration'], int(sample_rate * config['duration']), False)

                    if config['type'] == 'sine':
                        wave = np.sin(config['frequency'] * t * 2 * np.pi)
                    elif config['type'] == 'square':
                        wave = np.sign(np.sin(config['frequency'] * t * 2 * np.pi))
                    elif config['type'] == 'sawtooth':
                        wave = (2 * (config['frequency'] * t - np.floor(config['frequency'] * t + 0.5)))
                    elif config['type'] == 'triangle':
                        wave = 2 * np.abs(2 * (config['frequency'] * t - np.floor(config['frequency'] * t + 0.5))) - 1
                    else:
                        wave = np.sin(config['frequency'] * t * 2 * np.pi)

                    # Apply envelope (fade in/out)
                    fade_samples = int(0.01 * sample_rate)
                    wave[:fade_samples] *= np.linspace(0, 1, fade_samples)
                    wave[-fade_samples:] *= np.linspace(1, 0, fade_samples)

                    # Convert to 16-bit integers
                    wave = (wave * 8192).astype(np.int16)  # Lower volume for effects

                    # Create stereo sound
                    stereo_wave = np.zeros((len(wave), 2), dtype=np.int16)
                    stereo_wave[:, 0] = wave
                    stereo_wave[:, 1] = wave

                    # Save as WAV file
                    import wave
                    sound_path = os.path.join(sounds_dir, f'{effect_name}_generated.wav')
                    with wave.open(sound_path, 'w') as wav_file:
                        wav_file.setnchannels(2)
                        wav_file.setsampwidth(2)
                        wav_file.setframerate(sample_rate)
                        wav_file.writeframes(stereo_wave.tobytes())

                    # Load the generated sound
                    sound = pygame.mixer.Sound(sound_path)
                    self.sounds[effect_name] = sound
                    print(f"Generated sound effect: {effect_name}")

        except ImportError:
            print("NumPy not available for sound generation")
        except Exception as e:
            print(f"Error generating sound effects: {e}")

    def play_sound(self, effect_name: str, volume_override: float = None):
        """Play a sound effect."""
        if not self.is_initialized or not self.enabled:
            return

        if effect_name not in self.sounds:
            print(f"Sound effect not found: {effect_name}")
            return

        try:
            sound = self.sounds[effect_name]
            if volume_override is not None:
                sound.set_volume(max(0.0, min(1.0, volume_override)))
            else:
                sound.set_volume(self.volume)

            # Play sound in a separate thread to avoid blocking
            threading.Thread(target=sound.play, daemon=True).start()

        except Exception as e:
            print(f"Error playing sound {effect_name}: {e}")

    def set_volume(self, volume: float):
        """Set master volume for sound effects (0.0 to 1.0)."""
        self.volume = max(0.0, min(1.0, volume))

    def enable(self, enabled: bool = True):
        """Enable or disable sound effects."""
        self.enabled = enabled

    def disable(self):
        """Disable sound effects."""
        self.enabled = False

    def is_available(self, effect_name: str) -> bool:
        """Check if a sound effect is available."""
        return effect_name in self.sounds

    def get_available_effects(self) -> List[str]:
        """Get list of available sound effects."""
        return list(self.sounds.keys())

    def preload_sounds(self, effect_names: List[str]):
        """Preload specific sound effects."""
        for effect_name in effect_names:
            if effect_name in self.sounds:
                try:
                    # Preload by getting the length
                    _ = self.sounds[effect_name].get_length()
                except Exception as e:
                    print(f"Error preloading sound {effect_name}: {e}")

    def cleanup(self):
        """Cleanup sound resources."""
        self.sounds.clear()