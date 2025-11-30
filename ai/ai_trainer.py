"""
AI training system using self-play and reinforcement learning.
"""

import json
import time
from typing import List, Dict, Any, Optional, Tuple
from threading import Thread, Event, Lock
from concurrent.futures import ThreadPoolExecutor, as_completed
import pickle
from pathlib import Path

from core.game_base import GameBase, Player, Move, GameState
from core.game_engine import GameEngine
from core.ai_interface import AIInterface
from .minimax_ai import MinimaxAI

# Import backup system
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).parent.parent
try:
    sys.path.insert(0, str(PROJECT_ROOT.parent))  # Add parent directory to path
    from model_weights_backup import create_training_backup, ModelWeightsBackup
    BACKUP_AVAILABLE = True
except ImportError as e:
    print(f"Backup system import error: {e}")
    BACKUP_AVAILABLE = False


class TrainingGame:
    """Represents a single training game."""

    def __init__(self, game_engine: GameEngine):
        self.game_engine = game_engine
        self.moves: List[Tuple[Player, Move, Any]] = []  # (player, move, position_data)
        self.winner: Optional[Player] = None
        self.game_data: Dict[str, Any] = {}

    def add_move(self, player: Player, move: Move, position_data: Any):
        """Add a move to the game record."""
        self.moves.append((player, move, position_data))

    def set_winner(self, winner: Optional[Player]):
        """Set the winner of the game."""
        self.winner = winner

    def to_training_data(self) -> List[Dict[str, Any]]:
        """Convert game to training examples."""
        training_data = []
        game_value = 0.5  # Default for draw

        if self.winner == Player.PLAYER1:
            game_value = 1.0
        elif self.winner == Player.PLAYER2:
            game_value = 0.0

        for i, (player, move, position_data) in enumerate(self.moves):
            # Alternate perspective for different players
            perspective_value = game_value if player == Player.PLAYER1 else 1.0 - game_value

            example = {
                'position': position_data,
                'move': move.data if hasattr(move, 'data') else str(move),
                'player': player.value,
                'move_number': i,
                'total_moves': len(self.moves),
                'game_value': perspective_value,
                'was_winning_move': (i == len(self.moves) - 1 and player == self.winner)
            }

            training_data.append(example)

        return training_data


class AITrainer:
    """AI trainer using self-play and reinforcement learning."""

    def __init__(self, game_class, output_dir: str = "training_data", models_dir: str = "models", enable_backup: bool = True):
        self.game_class = game_class
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.models_dir = Path(models_dir)
        self.enable_backup = enable_backup and BACKUP_AVAILABLE

        self.training_games: List[TrainingGame] = []
        self.stats = {
            'games_played': 0,
            'player1_wins': 0,
            'player2_wins': 0,
            'draws': 0,
            'total_moves': 0,
            'training_time': 0
        }
        self.lock = Lock()
        self.stop_event = Event()

        # Training parameters
        self.batch_size = 100
        self.max_games = 10000
        self.concurrent_games = 4
        self.save_interval = 50

    def train_self_play(self, num_games: int = 1000,
                       ai1_depth: int = 3,
                       ai2_depth: int = 3,
                       progress_callback: Optional[callable] = None) -> List[Dict[str, Any]]:
        """Train AI through self-play games."""
        print(f"Starting self-play training with {num_games} games...")
        start_time = time.time()

        # Create backup before training starts
        if self.enable_backup:
            print("[AI Trainer] Creating backup of model weights before training...")
            backup_path = create_training_backup(
                models_dir=str(self.models_dir),
                backup_dir="model_backups",
                cleanup=True
            )
            if backup_path:
                print(f"[AI Trainer] Backup created: {backup_path}")
            else:
                print("[AI Trainer] Backup failed, continuing without backup")

        self.stats['games_played'] = 0
        self.stop_event.clear()

        with ThreadPoolExecutor(max_workers=self.concurrent_games) as executor:
            futures = []

            for game_num in range(num_games):
                if self.stop_event.is_set():
                    break

                future = executor.submit(
                    self._play_training_game,
                    game_num,
                    ai1_depth,
                    ai2_depth
                )
                futures.append(future)

                # Process completed games
                if len(futures) >= self.concurrent_games * 2:
                    completed = [f for f in futures if f.done()]
                    for future in completed:
                        try:
                            training_game = future.result()
                            self._process_training_game(training_game)
                            futures.remove(future)
                        except Exception as e:
                            print(f"Error in training game: {e}")

                # Progress callback
                if progress_callback and self.stats['games_played'] % 10 == 0:
                    progress_callback(self.stats)

            # Wait for remaining games
            for future in as_completed(futures):
                try:
                    training_game = future.result()
                    self._process_training_game(training_game)
                except Exception as e:
                    print(f"Error in training game: {e}")

        self.stats['training_time'] = time.time() - start_time
        print(f"Training completed in {self.stats['training_time']:.2f} seconds")
        print(self._get_stats_string())

        # Save training data
        self._save_training_data()

        return [training_data for training_data in self.training_games]

    def _play_training_game(self, game_num: int, ai1_depth: int, ai2_depth: int) -> TrainingGame:
        """Play a single training game."""
        # Create game
        game = self.game_class()
        game_engine = GameEngine(game)

        # Create AIs
        ai1 = MinimaxAI(Player.PLAYER1, depth=ai1_depth, name=f"AI1_G{game_num}")
        ai2 = MinimaxAI(Player.PLAYER2, depth=ai2_depth, name=f"AI2_G{game_num}")

        game_engine.register_ai(Player.PLAYER1, ai1)
        game_engine.register_ai(Player.PLAYER2, ai2)

        training_game = TrainingGame(game_engine)

        # Play game
        while not game_engine.is_game_over():
            current_player = game_engine.get_current_player()
            ai = ai1 if current_player == Player.PLAYER1 else ai2

            # Get position data before move
            position_data = game.get_board_representation()

            # Make AI move
            move = ai.get_move(game)
            if move is None:
                break

            # Record move
            training_game.add_move(current_player, move, position_data)

            # Execute move
            if not game_engine.make_move(move):
                break

        # Set winner
        final_state = game_engine.get_game_state()
        if final_state == GameState.PLAYER1_WIN:
            training_game.set_winner(Player.PLAYER1)
        elif final_state == GameState.PLAYER2_WIN:
            training_game.set_winner(Player.PLAYER2)
        else:
            training_game.set_winner(None)  # Draw

        return training_game

    def _process_training_game(self, training_game: TrainingGame):
        """Process a completed training game."""
        with self.lock:
            self.training_games.append(training_game)

            # Update statistics
            self.stats['games_played'] += 1
            self.stats['total_moves'] += len(training_game.moves)

            if training_game.winner == Player.PLAYER1:
                self.stats['player1_wins'] += 1
            elif training_game.winner == Player.PLAYER2:
                self.stats['player2_wins'] += 1
            else:
                self.stats['draws'] += 1

            # Save progress
            if self.stats['games_played'] % self.save_interval == 0:
                self._save_training_data()
                print(f"Games played: {self.stats['games_played']}, "
                      f"P1 wins: {self.stats['player1_wins']}, "
                      f"P2 wins: {self.stats['player2_wins']}, "
                      f"Draws: {self.stats['draws']}")

    def _save_training_data(self):
        """Save training data to files."""
        timestamp = int(time.time())

        # Save statistics
        stats_file = self.output_dir / f"training_stats_{timestamp}.json"
        with open(stats_file, 'w') as f:
            json.dump(self.stats, f, indent=2)

        # Save training games
        games_file = self.output_dir / f"training_games_{timestamp}.pkl"
        with open(games_file, 'wb') as f:
            pickle.dump(self.training_games[-self.batch_size:], f)

        # Save individual training examples
        all_examples = []
        for game in self.training_games:
            all_examples.extend(game.to_training_data())

        examples_file = self.output_dir / f"training_examples_{timestamp}.json"
        with open(examples_file, 'w') as f:
            json.dump(all_examples, f, indent=2)

    def _get_stats_string(self) -> str:
        """Get formatted statistics string."""
        total = self.stats['games_played']
        if total == 0:
            return "No games played"

        p1_win_rate = (self.stats['player1_wins'] / total) * 100
        p2_win_rate = (self.stats['player2_wins'] / total) * 100
        draw_rate = (self.stats['draws'] / total) * 100
        avg_moves = self.stats['total_moves'] / total

        return (f"Total games: {total}, "
                f"P1 wins: {p1_win_rate:.1f}%, "
                f"P2 wins: {p2_win_rate:.1f}%, "
                f"Draws: {draw_rate:.1f}%, "
                f"Avg moves: {avg_moves:.1f}")

    def stop_training(self):
        """Stop the training process."""
        self.stop_event.set()

    def load_training_data(self, file_path: str):
        """Load training data from file."""
        with open(file_path, 'rb') as f:
            self.training_games.extend(pickle.load(f))

    def get_training_examples(self) -> List[Dict[str, Any]]:
        """Get all training examples from completed games."""
        examples = []
        for game in self.training_games:
            examples.extend(game.to_training_data())
        return examples

    def evaluate_ai(self, ai1: AIInterface, ai2: AIInterface, num_games: int = 100) -> Dict[str, Any]:
        """Evaluate two AIs against each other."""
        print(f"Evaluating AI performance with {num_games} games...")

        results = {
            'player1_wins': 0,
            'player2_wins': 0,
            'draws': 0,
            'total_games': 0
        }

        for i in range(num_games):
            game = self.game_class()
            game_engine = GameEngine(game)

            # Alternate which AI is player 1
            if i % 2 == 0:
                game_engine.register_ai(Player.PLAYER1, ai1)
                game_engine.register_ai(Player.PLAYER2, ai2)
                p1_name = ai1.get_name()
                p2_name = ai2.get_name()
            else:
                game_engine.register_ai(Player.PLAYER1, ai2)
                game_engine.register_ai(Player.PLAYER2, ai1)
                p1_name = ai2.get_name()
                p2_name = ai1.get_name()

            # Play game
            while not game_engine.is_game_over():
                current_player = game_engine.get_current_player()
                ai = ai1 if current_player == Player.PLAYER1 else ai2
                if i % 2 == 1:
                    ai = ai2 if current_player == Player.PLAYER1 else ai1

                move = ai.get_move(game)
                if move is None:
                    break
                game_engine.make_move(move)

            # Record result
            final_state = game_engine.get_game_state()
            results['total_games'] += 1

            if final_state == GameState.PLAYER1_WIN:
                results['player1_wins'] += 1
            elif final_state == GameState.PLAYER2_WIN:
                results['player2_wins'] += 1
            else:
                results['draws'] += 1

        # Calculate win rates
        total = results['total_games']
        if total > 0:
            results['player1_win_rate'] = (results['player1_wins'] / total) * 100
            results['player2_win_rate'] = (results['player2_wins'] / total) * 100
            results['draw_rate'] = (results['draws'] / total) * 100

        print(f"Evaluation complete:")
        print(f"{p1_name} (P1): {results['player1_win_rate']:.1f}%")
        print(f"{p2_name} (P2): {results['player2_win_rate']:.1f}%")
        print(f"Draws: {results['draw_rate']:.1f}%")

        return results