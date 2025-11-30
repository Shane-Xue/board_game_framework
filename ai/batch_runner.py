"""
Batch game runner for AI vs AI testing with side switching and statistics.
"""

import json
import time
import threading
from pathlib import Path
from typing import Dict, List, Any, Optional, Type
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, asdict

from core.game_base import GameBase, Player, GameState
from core.game_engine import GameEngine
from core.ai_interface import AIInterface
from .ai_config import create_ai


@dataclass
class GameResult:
    """Result of a single game."""
    game_number: int
    winner: Optional[Player]
    total_moves: int
    game_time: float
    ai1_name: str
    ai2_name: str
    board_size: tuple
    final_state: GameState
    moves_history: List[Dict[str, Any]]


@dataclass
class BatchStatistics:
    """Statistics for a batch of games."""
    total_games: int
    player1_wins: int
    player2_wins: int
    draws: int
    player1_win_rate: float
    player2_win_rate: float
    draw_rate: float
    avg_moves_per_game: float
    total_time: float
    games_per_second: float
    side_switching_enabled: bool
    detailed_stats: Dict[str, Any]


class BatchGameRunner:
    """Runs batches of AI vs AI games with comprehensive statistics."""

    def __init__(self, game_class: Type[GameBase], output_dir: str = "batch_results",
                 concurrent_games: int = 4, board_size: tuple = (10, 10)):
        """Initialize batch game runner.

        Args:
            game_class: The game class to use (e.g., AmazonGame, GomokuGame)
            output_dir: Directory to save results
            concurrent_games: Number of games to run concurrently
            board_size: Board dimensions (width, height)
        """
        self.game_class = game_class
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.concurrent_games = concurrent_games
        self.board_size = board_size

        # Statistics tracking
        self.results: List[GameResult] = []
        self.start_time: float = 0
        self.stop_event = threading.Event()
        self.progress_callback: Optional[callable] = None

    def create_ai(self, ai_type: str, player: Player, depth: int = 3, name: str = "") -> AIInterface:
        """Create an AI instance using the unified AI configuration system."""
        ai_name = name or f"{ai_type}_{player.name}"

        # Use the unified AI configuration system
        ai_instance = create_ai(ai_type, player, depth)
        if ai_instance:
            print(f"[BatchRunner] Created AI: {ai_type} -> {ai_name}")
        else:
            print(f"[BatchRunner] Failed to create AI: {ai_type}")

        return ai_instance

    def play_single_game(self, game_num: int, ai1_type: str, ai2_type: str,
                        ai1_depth: int, ai2_depth: int, side_switch: bool) -> GameResult:
        """Play a single game and return the result."""
        # Create game instance
        game = self.game_class(self.board_size)
        game_engine = GameEngine(game)

        # Determine AI assignments for this game
        if side_switch and game_num % 2 == 1:
            # Switch sides for odd-numbered games
            ai1_player = Player.PLAYER2
            ai2_player = Player.PLAYER1
            ai1_name = f"{ai1_type}_P2"
            ai2_name = f"{ai2_type}_P1"
        else:
            # Normal assignment
            ai1_player = Player.PLAYER1
            ai2_player = Player.PLAYER2
            ai1_name = f"{ai1_type}_P1"
            ai2_name = f"{ai2_type}_P2"

        # Create AIs
        ai1 = self.create_ai(ai1_type, ai1_player, ai1_depth, ai1_name)
        ai2 = self.create_ai(ai2_type, ai2_player, ai2_depth, ai2_name)

        # Register AIs with game engine
        game_engine.register_ai(ai1_player, ai1)
        game_engine.register_ai(ai2_player, ai2)

        # Track game statistics
        moves_history = []
        game_start_time = time.time()
        move_count = 0

        # Play the game
        while not game_engine.is_game_over() and not self.stop_event.is_set():
            current_player = game_engine.get_current_player()
            ai = ai1 if current_player == ai1_player else ai2

            # Get move
            move = ai.get_move(game)
            if move is None:
                break

            # Record move data
            move_data = {
                'move_number': move_count,
                'player': current_player.value,
                'ai_name': ai.name,
                'move': str(move),
                'timestamp': time.time() - game_start_time
            }
            moves_history.append(move_data)

            # Make move
            if not game_engine.make_move(move):
                break

            move_count += 1

        # Get final game state
        final_state = game_engine.get_game_state()
        game_time = time.time() - game_start_time

        # Determine winner
        winner = None
        if final_state == GameState.PLAYER1_WIN:
            winner = Player.PLAYER1
        elif final_state == GameState.PLAYER2_WIN:
            winner = Player.PLAYER2

        # Create result
        result = GameResult(
            game_number=game_num,
            winner=winner,
            total_moves=move_count,
            game_time=game_time,
            ai1_name=ai1.name,
            ai2_name=ai2.name,
            board_size=self.board_size,
            final_state=final_state,
            moves_history=moves_history
        )

        return result

    def calculate_statistics(self) -> BatchStatistics:
        """Calculate comprehensive statistics from game results."""
        if not self.results:
            return BatchStatistics(
                total_games=0, player1_wins=0, player2_wins=0, draws=0,
                player1_win_rate=0, player2_win_rate=0, draw_rate=0,
                avg_moves_per_game=0, total_time=0, games_per_second=0,
                side_switching_enabled=False, detailed_stats={}
            )

        total_games = len(self.results)
        player1_wins = sum(1 for r in self.results if r.winner == Player.PLAYER1)
        player2_wins = sum(1 for r in self.results if r.winner == Player.PLAYER2)
        draws = total_games - player1_wins - player2_wins

        total_time = time.time() - self.start_time if self.start_time > 0 else 0
        avg_moves = sum(r.total_moves for r in self.results) / total_games
        games_per_sec = total_games / total_time if total_time > 0 else 0

        # Calculate win rates
        p1_win_rate = (player1_wins / total_games) * 100
        p2_win_rate = (player2_wins / total_games) * 100
        draw_rate = (draws / total_games) * 100

        # Detailed statistics
        detailed_stats = {
            'shortest_game': min(r.total_moves for r in self.results),
            'longest_game': max(r.total_moves for r in self.results),
            'fastest_game': min(r.game_time for r in self.results),
            'slowest_game': max(r.game_time for r in self.results),
            'avg_game_time': sum(r.game_time for r in self.results) / total_games,
            'moves_per_second': sum(r.total_moves for r in self.results) / total_time if total_time > 0 else 0,
            'unique_end_states': len(set(r.final_state for r in self.results)),
            'ai1_first_wins': sum(1 for r in self.results if r.winner == Player.PLAYER1 and r.game_number % 2 == 0),
            'ai2_first_wins': sum(1 for r in self.results if r.winner == Player.PLAYER2 and r.game_number % 2 == 0),
            'ai1_second_wins': sum(1 for r in self.results if r.winner == Player.PLAYER1 and r.game_number % 2 == 1),
            'ai2_second_wins': sum(1 for r in self.results if r.winner == Player.PLAYER2 and r.game_number % 2 == 1),
        }

        return BatchStatistics(
            total_games=total_games,
            player1_wins=player1_wins,
            player2_wins=player2_wins,
            draws=draws,
            player1_win_rate=p1_win_rate,
            player2_win_rate=p2_win_rate,
            draw_rate=draw_rate,
            avg_moves_per_game=avg_moves,
            total_time=total_time,
            games_per_second=games_per_sec,
            side_switching_enabled=any(r.game_number % 2 == 1 for r in self.results),
            detailed_stats=detailed_stats
        )

    def save_results(self, stats: BatchStatistics):
        """Save batch results to files."""
        timestamp = int(time.time())

        # Save statistics summary
        stats_file = self.output_dir / f"batch_stats_{timestamp}.json"
        with open(stats_file, 'w') as f:
            json.dump(asdict(stats), f, indent=2, default=str)

        # Save detailed game results
        results_file = self.output_dir / f"batch_results_{timestamp}.json"
        results_data = [asdict(result) for result in self.results]
        with open(results_file, 'w') as f:
            json.dump(results_data, f, indent=2, default=str)

        # Save latest results for easy access
        latest_stats_file = self.output_dir / "latest_batch_stats.json"
        with open(latest_stats_file, 'w') as f:
            json.dump(asdict(stats), f, indent=2, default=str)

        latest_results_file = self.output_dir / "latest_batch_results.json"
        with open(latest_results_file, 'w') as f:
            json.dump(results_data, f, indent=2, default=str)

    def run_batch(self, num_games: int, ai1_type: str = "Minimax", ai2_type: str = "Minimax",
                 ai1_depth: int = 3, ai2_depth: int = 3, side_switch: bool = True,
                 progress_callback: Optional[callable] = None) -> Dict[str, Any]:
        """Run a batch of games and return comprehensive results.

        Args:
            num_games: Number of games to play
            ai1_type: Type of AI for first player
            ai2_type: Type of AI for second player
            ai1_depth: Search depth for first AI (if applicable)
            ai2_depth: Search depth for second AI (if applicable)
            side_switch: Whether to switch sides between games
            progress_callback: Optional callback for progress updates

        Returns:
            Dictionary containing comprehensive results and statistics
        """
        print(f"Starting batch of {num_games} games...")
        print(f"AI 1: {ai1_type} (depth: {ai1_depth})")
        print(f"AI 2: {ai2_type} (depth: {ai2_depth})")
        print(f"Side switching: {'Enabled' if side_switch else 'Disabled'}")
        print(f"Concurrent games: {self.concurrent_games}")

        self.start_time = time.time()
        self.progress_callback = progress_callback
        self.stop_event.clear()
        self.results.clear()

        completed_games = 0

        try:
            with ThreadPoolExecutor(max_workers=self.concurrent_games) as executor:
                # Submit all games
                futures = []
                for game_num in range(num_games):
                    if self.stop_event.is_set():
                        break

                    future = executor.submit(
                        self.play_single_game,
                        game_num, ai1_type, ai2_type, ai1_depth, ai2_depth, side_switch
                    )
                    futures.append(future)

                # Process completed games
                for future in as_completed(futures):
                    if self.stop_event.is_set():
                        break

                    try:
                        result = future.result()
                        self.results.append(result)
                        completed_games += 1

                        # Progress callback
                        if self.progress_callback:
                            progress_data = {
                                'games_completed': completed_games,
                                'total_games': num_games,
                                'completion_rate': (completed_games / num_games) * 100,
                                'elapsed_time': time.time() - self.start_time
                            }
                            self.progress_callback(progress_data)

                        # Console progress update
                        if completed_games % max(1, num_games // 20) == 0:  # Update every 5%
                            progress_pct = (completed_games / num_games) * 100
                            elapsed = time.time() - self.start_time
                            rate = completed_games / elapsed if elapsed > 0 else 0
                            print(f"Progress: {progress_pct:.1f}% ({completed_games}/{num_games}) "
                                  f"- {rate:.2f} games/sec")

                    except Exception as e:
                        print(f"Error in game {completed_games + 1}: {e}")
                        continue

            # Calculate final statistics
            stats = self.calculate_statistics()

            # Save results
            self.save_results(stats)

            print(f"\nBatch completed successfully!")
            print(f"Results saved to: {self.output_dir}")

            # Return results as dictionary
            return {
                'total_games': stats.total_games,
                'player1_wins': stats.player1_wins,
                'player2_wins': stats.player2_wins,
                'draws': stats.draws,
                'player1_win_rate': stats.player1_win_rate,
                'player2_win_rate': stats.player2_win_rate,
                'draw_rate': stats.draw_rate,
                'avg_moves': stats.avg_moves_per_game,
                'total_time': stats.total_time,
                'games_per_second': stats.games_per_second,
                'detailed_stats': stats.detailed_stats,
                'output_directory': str(self.output_dir),
                'side_switching': stats.side_switching_enabled
            }

        except Exception as e:
            print(f"Error during batch execution: {e}")
            import traceback
            traceback.print_exc()
            return {'error': str(e)}

        finally:
            self.stop_event.set()

    def stop_batch(self):
        """Stop the current batch execution."""
        print("Stopping batch execution...")
        self.stop_event.set()

    def get_latest_results(self) -> Optional[Dict[str, Any]]:
        """Load the latest batch results."""
        latest_file = self.output_dir / "latest_batch_stats.json"
        if latest_file.exists():
            try:
                with open(latest_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading latest results: {e}")
        return None