"""
Comprehensive statistics system for AI performance analysis and game analytics.
"""

import json
import time
import math
import statistics
from typing import Dict, List, Any, Optional, Tuple, Union
from pathlib import Path
from dataclasses import dataclass, asdict
from collections import defaultdict, Counter
import pickle

from core.game_base import Player, GameState, Move
from core.game_engine import GameEngine


@dataclass
class GameStatistics:
    """Statistics for a single game."""
    game_id: str
    timestamp: float
    game_type: str
    board_size: Tuple[int, int]
    player1_type: str
    player2_type: str
    winner: Optional[Player]
    final_state: GameState
    total_moves: int
    game_duration: float
    moves_per_minute: float
    unique_positions: int
    position_repetitions: int
    opening_moves: List[str]
    endgame_phase: int
    critical_positions: int
    blunders: int
    good_moves: int
    avg_move_time: float
    position_complexity: float


@dataclass
class AIPerformanceStats:
    """Performance statistics for an AI player."""
    ai_name: str
    ai_type: str
    total_games: int
    wins: int
    losses: int
    draws: int
    win_rate: float
    avg_moves_per_game: float
    avg_game_duration: float
    avg_moves_per_minute: float
    opening_success_rate: float
    endgame_success_rate: float
    blunder_rate: float
    good_move_rate: float
    avg_position_complexity: float
    elo_rating: float
    consistency_score: float
    adaptability_score: float


@dataclass
class MatchStatistics:
    """Statistics for a match or series of games."""
    match_id: str
    timestamp: float
    game_type: str
    total_games: int
    player1_stats: AIPerformanceStats
    player2_stats: AIPerformanceStats
    head_to_head_record: Dict[str, int]
    avg_game_duration: float
    avg_moves_per_game: float
    total_unique_positions: int
    position_diversity: float
    game_length_distribution: Dict[str, int]
    outcome_distribution: Dict[str, float]
    time_to_win: Dict[str, float]
    critical_move_frequency: float
    overall_match_quality: float
    statistical_significance: float


class StatisticsCollector:
    """Collects and analyzes game statistics."""

    def __init__(self, output_dir: str = "statistics"):
        """Initialize statistics collector."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        self.game_stats: List[GameStatistics] = []
        self.ai_stats: Dict[str, AIPerformanceStats] = {}
        self.match_stats: List[MatchStatistics] = []

        # Position database for pattern analysis
        self.position_database: Dict[str, int] = defaultdict(int)
        self.opening_book: Dict[str, List[str]] = defaultdict(list)
        self.pattern_library: Dict[str, float] = {}

        # Temporary storage for current game
        self.current_game_data: Dict[str, Any] = {}
        self.move_history: List[Dict[str, Any]] = []

    def start_game_collection(self, game_id: str, game_type: str, board_size: Tuple[int, int],
                              player1_type: str, player2_type: str):
        """Start collecting statistics for a new game."""
        self.current_game_data = {
            'game_id': game_id,
            'timestamp': time.time(),
            'game_type': game_type,
            'board_size': board_size,
            'player1_type': player1_type,
            'player2_type': player2_type,
            'start_time': time.time(),
            'move_times': [],
            'positions': [],
            'moves': [],
            'unique_positions': set(),
            'position_repetitions': 0,
            'complexity_scores': []
        }
        self.move_history = []

    def record_move(self, move: Move, player: Player, position_data: Any,
                    move_time: float = 0.0):
        """Record a move during the game."""
        if not self.current_game_data:
            return

        # Calculate position complexity
        complexity = self._calculate_position_complexity(position_data)

        move_data = {
            'move_number': len(self.move_history) + 1,
            'player': player,
            'move': move,
            'position_data': position_data,
            'move_time': move_time,
            'timestamp': time.time() - self.current_game_data['start_time'],
            'complexity': complexity,
            'is_critical': self._is_critical_position(position_data),
            'is_blunder': False,  # To be determined later
            'is_good_move': False   # To be determined later
        }

        self.move_history.append(move_data)
        self.current_game_data['moves'].append(move)
        self.current_game_data['move_times'].append(move_time)
        self.current_game_data['positions'].append(position_data)
        self.current_game_data['complexity_scores'].append(complexity)

        # Track unique positions
        position_key = self._get_position_key(position_data)
        if position_key in self.current_game_data['unique_positions']:
            self.current_game_data['position_repetitions'] += 1
        else:
            self.current_game_data['unique_positions'].add(position_key)

        # Update position database
        self.position_database[position_key] += 1

    def end_game_collection(self, final_state: GameState, winner: Optional[Player] = None):
        """End game collection and compile statistics."""
        if not self.current_game_data:
            return

        game_duration = time.time() - self.current_game_data['start_time']
        total_moves = len(self.move_history)

        # Analyze moves for quality
        self._analyze_move_quality()

        # Create game statistics
        game_stats = GameStatistics(
            game_id=self.current_game_data['game_id'],
            timestamp=self.current_game_data['timestamp'],
            game_type=self.current_game_data['game_type'],
            board_size=self.current_game_data['board_size'],
            player1_type=self.current_game_data['player1_type'],
            player2_type=self.current_game_data['player2_type'],
            winner=winner,
            final_state=final_state,
            total_moves=total_moves,
            game_duration=game_duration,
            moves_per_minute=(total_moves / game_duration * 60) if game_duration > 0 else 0,
            unique_positions=len(self.current_game_data['unique_positions']),
            position_repetitions=self.current_game_data['position_repetitions'],
            opening_moves=self._get_opening_moves(),
            endgame_phase=self._get_endgame_phase(),
            critical_positions=sum(1 for m in self.move_history if m.get('is_critical', False)),
            blunders=sum(1 for m in self.move_history if m.get('is_blunder', False)),
            good_moves=sum(1 for m in self.move_history if m.get('is_good_move', False)),
            avg_move_time=statistics.mean(self.current_game_data['move_times']) if self.current_game_data['move_times'] else 0,
            position_complexity=statistics.mean(self.current_game_data['complexity_scores']) if self.current_game_data['complexity_scores'] else 0
        )

        self.game_stats.append(game_stats)

        # Update AI statistics
        self._update_ai_statistics(game_stats)

        # Update opening book
        self._update_opening_book(game_stats)

        # Clear current game data
        self.current_game_data = {}
        self.move_history = []

        return game_stats

    def get_ai_statistics(self, ai_name: str) -> Optional[AIPerformanceStats]:
        """Get statistics for a specific AI."""
        return self.ai_stats.get(ai_name)

    def get_match_statistics(self, player1: str, player2: str,
                           game_type: str) -> Optional[MatchStatistics]:
        """Get head-to-head statistics between two AIs."""
        # Filter games between these players
        relevant_games = [
            game for game in self.game_stats
            if ((game.player1_type == player1 and game.player2_type == player2) or
                (game.player1_type == player2 and game.player2_type == player1))
            and game.game_type == game_type
        ]

        if not relevant_games:
            return None

        # Calculate head-to-head record
        h2h_record = {'player1_wins': 0, 'player2_wins': 0, 'draws': 0}
        for game in relevant_games:
            if game.winner is None:
                h2h_record['draws'] += 1
            elif ((game.winner == Player.PLAYER1 and game.player1_type == player1) or
                  (game.winner == Player.PLAYER2 and game.player2_type == player1)):
                h2h_record['player1_wins'] += 1
            else:
                h2h_record['player2_wins'] += 1

        # Calculate other statistics
        avg_duration = statistics.mean([game.game_duration for game in relevant_games])
        avg_moves = statistics.mean([game.total_moves for game in relevant_games])

        # Game length distribution
        game_lengths = [game.total_moves for game in relevant_games]
        length_dist = self._calculate_distribution(game_lengths, bins=['short', 'medium', 'long'])

        # Outcome distribution
        total_games = len(relevant_games)
        outcome_dist = {
            'player1_wins': h2h_record['player1_wins'] / total_games * 100,
            'player2_wins': h2h_record['player2_wins'] / total_games * 100,
            'draws': h2h_record['draws'] / total_games * 100
        }

        # Time to win analysis
        wins_by_p1 = [game for game in relevant_games
                     if ((game.winner == Player.PLAYER1 and game.player1_type == player1) or
                         (game.winner == Player.PLAYER2 and game.player2_type == player1))]
        wins_by_p2 = [game for game in relevant_games
                     if ((game.winner == Player.PLAYER1 and game.player1_type == player2) or
                         (game.winner == Player.PLAYER2 and game.player2_type == player2))]

        time_to_win = {
            'player1': statistics.mean([game.game_duration for game in wins_by_p1]) if wins_by_p1 else 0,
            'player2': statistics.mean([game.game_duration for game in wins_by_p2]) if wins_by_p2 else 0
        }

        return MatchStatistics(
            match_id=f"{player1}_vs_{player2}_{int(time.time())}",
            timestamp=time.time(),
            game_type=game_type,
            total_games=total_games,
            player1_stats=self._calculate_ai_stats_from_games(relevant_games, player1),
            player2_stats=self._calculate_ai_stats_from_games(relevant_games, player2),
            head_to_head_record=h2h_record,
            avg_game_duration=avg_duration,
            avg_moves_per_game=avg_moves,
            total_unique_positions=len(set().union(*[set(game.opening_moves) for game in relevant_games])),
            position_diversity=self._calculate_position_diversity(relevant_games),
            game_length_distribution=length_dist,
            outcome_distribution=outcome_dist,
            time_to_win=time_to_win,
            critical_move_frequency=statistics.mean([game.critical_positions / game.total_moves for game in relevant_games if game.total_moves > 0]),
            overall_match_quality=self._calculate_match_quality(relevant_games),
            statistical_significance=self._calculate_statistical_significance(total_games)
        )

    def export_statistics(self, format: str = 'json',
                         filename: Optional[str] = None) -> str:
        """Export statistics to file."""
        if filename is None:
            timestamp = int(time.time())
            filename = f"statistics_export_{timestamp}.{format}"

        filepath = self.output_dir / filename

        export_data = {
            'game_statistics': [asdict(game) for game in self.game_stats],
            'ai_statistics': {name: asdict(stats) for name, stats in self.ai_stats.items()},
            'match_statistics': [asdict(match) for match in self.match_stats],
            'position_database_size': len(self.position_database),
            'opening_book_size': len(self.opening_book),
            'export_timestamp': time.time()
        }

        if format == 'json':
            with open(filepath, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)
        elif format == 'pickle':
            with open(filepath, 'wb') as f:
                pickle.dump(export_data, f)
        else:
            raise ValueError(f"Unsupported format: {format}")

        return str(filepath)

    def generate_report(self, ai_names: Optional[List[str]] = None) -> str:
        """Generate a comprehensive statistics report."""
        report = []
        report.append("=" * 80)
        report.append("AI PERFORMANCE STATISTICS REPORT")
        report.append("=" * 80)
        report.append(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total Games Analyzed: {len(self.game_stats)}")
        report.append("")

        # Overall statistics
        if self.game_stats:
            total_games = len(self.game_stats)
            p1_wins = sum(1 for g in self.game_stats if g.winner == Player.PLAYER1)
            p2_wins = sum(1 for g in self.game_stats if g.winner == Player.PLAYER2)
            draws = total_games - p1_wins - p2_wins

            report.append("OVERALL STATISTICS:")
            report.append(f"  Total Games: {total_games}")
            report.append(f"  Player 1 Wins: {p1_wins} ({p1_wins/total_games*100:.1f}%)")
            report.append(f"  Player 2 Wins: {p2_wins} ({p2_wins/total_games*100:.1f}%)")
            report.append(f"  Draws: {draws} ({draws/total_games*100:.1f}%)")
            report.append(f"  Average Game Duration: {statistics.mean([g.game_duration for g in self.game_stats]):.2f}s")
            report.append(f"  Average Moves per Game: {statistics.mean([g.total_moves for g in self.game_stats]):.1f}")
            report.append("")

        # AI-specific statistics
        if ai_names is None:
            ai_names = list(self.ai_stats.keys())

        for ai_name in ai_names:
            if ai_name in self.ai_stats:
                stats = self.ai_stats[ai_name]
                report.append(f"AI: {ai_name} ({stats.ai_type})")
                report.append(f"  Games Played: {stats.total_games}")
                report.append(f"  Win Rate: {stats.win_rate:.1f}%")
                report.append(f"  Average Moves per Game: {stats.avg_moves_per_game:.1f}")
                report.append(f"  Average Game Duration: {stats.avg_game_duration:.2f}s")
                report.append(f"  Blunder Rate: {stats.blunder_rate:.1f}%")
                report.append(f"  Good Move Rate: {stats.good_move_rate:.1f}%")
                report.append(f"  ELO Rating: {stats.elo_rating:.1f}")
                report.append(f"  Consistency Score: {stats.consistency_score:.2f}")
                report.append("")

        # Performance trends
        if len(self.game_stats) >= 10:
            recent_games = self.game_stats[-10:]  # Last 10 games
            older_games = self.game_stats[-20:-10] if len(self.game_stats) >= 20 else self.game_stats[:-10]

            report.append("RECENT PERFORMANCE TRENDS:")
            report.append(f"  Recent Games (last 10): {len(recent_games)}")
            report.append(f"  Older Games: {len(older_games)}")

            if recent_games and older_games:
                recent_avg_moves = statistics.mean([g.total_moves for g in recent_games])
                older_avg_moves = statistics.mean([g.total_moves for g in older_games])
                report.append(f"  Average Moves (Recent vs Older): {recent_avg_moves:.1f} vs {older_avg_moves:.1f}")

                recent_avg_duration = statistics.mean([g.game_duration for g in recent_games])
                older_avg_duration = statistics.mean([g.game_duration for g in older_games])
                report.append(f"  Average Duration (Recent vs Older): {recent_avg_duration:.2f}s vs {older_avg_duration:.2f}s")
            report.append("")

        return "\n".join(report)

    def _calculate_position_complexity(self, position_data: Any) -> float:
        """Calculate the complexity of a position."""
        # This is a simplified version - real implementation would be game-specific
        try:
            if hasattr(position_data, 'count'):
                # For board representations
                total_pieces = sum(1 for x in position_data if x != 0)
                empty_squares = position_data.count(0) if hasattr(position_data, 'count') else 0
                return (total_pieces / (total_pieces + empty_squares)) * 10 if (total_pieces + empty_squares) > 0 else 0
            else:
                # For other position formats
                return 5.0  # Default complexity
        except:
            return 5.0

    def _is_critical_position(self, position_data: Any) -> bool:
        """Determine if a position is critical (game-changing)."""
        # Simplified - real implementation would analyze tactical patterns
        complexity = self._calculate_position_complexity(position_data)
        return complexity > 7.0

    def _get_position_key(self, position_data: Any) -> str:
        """Generate a unique key for a position."""
        try:
            return str(hash(str(position_data)))
        except:
            return str(id(position_data))

    def _analyze_move_quality(self):
        """Analyze the quality of moves in the current game."""
        if len(self.move_history) < 3:
            return

        # Simple heuristic-based analysis
        for i, move in enumerate(self.move_history):
            # Flag blunders (sudden drops in position quality)
            if i > 0:
                prev_complexity = self.move_history[i-1]['complexity']
                curr_complexity = move['complexity']
                if curr_complexity < prev_complexity * 0.5:
                    move['is_blunder'] = True

            # Flag good moves (improvements in position quality)
            if i < len(self.move_history) - 1:
                next_complexity = self.move_history[i+1]['complexity']
                curr_complexity = move['complexity']
                if next_complexity > curr_complexity * 1.2:
                    move['is_good_move'] = True

    def _get_opening_moves(self) -> List[str]:
        """Extract the opening moves from the current game."""
        opening_moves = []
        opening_length = min(10, len(self.move_history) // 4)  # First 25% of moves or 10, whichever is less

        for i in range(opening_length):
            if i < len(self.move_history):
                opening_moves.append(str(self.move_history[i]['move']))

        return opening_moves

    def _get_endgame_phase(self) -> int:
        """Determine when the endgame phase started."""
        if len(self.move_history) < 10:
            return len(self.move_history)

        # Simple heuristic: endgame starts when complexity drops
        for i in range(len(self.move_history) - 1, -1, -1):
            if self.move_history[i]['complexity'] > 6.0:
                return i

        return len(self.move_history) - 5  # Default to last 5 moves

    def _update_ai_statistics(self, game_stats: GameStatistics):
        """Update AI statistics based on a new game."""
        for player_num, player_type in [(1, game_stats.player1_type), (2, game_stats.player2_type)]:
            ai_key = f"{player_type}_P{player_num}"

            if ai_key not in self.ai_stats:
                self.ai_stats[ai_key] = AIPerformanceStats(
                    ai_name=ai_key,
                    ai_type=player_type,
                    total_games=0,
                    wins=0, losses=0, draws=0,
                    win_rate=0.0,
                    avg_moves_per_game=0.0,
                    avg_game_duration=0.0,
                    avg_moves_per_minute=0.0,
                    opening_success_rate=0.0,
                    endgame_success_rate=0.0,
                    blunder_rate=0.0,
                    good_move_rate=0.0,
                    avg_position_complexity=0.0,
                    elo_rating=1500.0,  # Default ELO
                    consistency_score=0.0,
                    adaptability_score=0.0
                )

            ai_stats = self.ai_stats[ai_key]
            ai_stats.total_games += 1

            # Update win/loss/draw counts
            is_winner = ((player_num == 1 and game_stats.winner == Player.PLAYER1) or
                        (player_num == 2 and game_stats.winner == Player.PLAYER2))
            is_loser = ((player_num == 1 and game_stats.winner == Player.PLAYER2) or
                       (player_num == 2 and game_stats.winner == Player.PLAYER1))

            if is_winner:
                ai_stats.wins += 1
            elif is_loser:
                ai_stats.losses += 1
            else:
                ai_stats.draws += 1

            # Update running averages
            total_games = ai_stats.total_games
            ai_stats.avg_moves_per_game = ((ai_stats.avg_moves_per_game * (total_games - 1)) + game_stats.total_moves) / total_games
            ai_stats.avg_game_duration = ((ai_stats.avg_game_duration * (total_games - 1)) + game_stats.game_duration) / total_games
            ai_stats.avg_moves_per_minute = ((ai_stats.avg_moves_per_minute * (total_games - 1)) + game_stats.moves_per_minute) / total_games
            ai_stats.avg_position_complexity = ((ai_stats.avg_position_complexity * (total_games - 1)) + game_stats.position_complexity) / total_games

            # Calculate rates
            ai_stats.win_rate = (ai_stats.wins / total_games) * 100
            ai_stats.blunder_rate = (game_stats.blunders / game_stats.total_moves * 100) if game_stats.total_moves > 0 else 0
            ai_stats.good_move_rate = (game_stats.good_moves / game_stats.total_moves * 100) if game_stats.total_moves > 0 else 0

            # Update ELO rating (simplified)
            ai_stats.elo_rating = self._update_elo_rating(ai_stats, is_winner, is_loser)

            # Calculate consistency and adaptability
            ai_stats.consistency_score = self._calculate_consistency_score(ai_key)
            ai_stats.adaptability_score = self._calculate_adaptability_score(ai_key)

    def _update_elo_rating(self, ai_stats: AIPerformanceStats, is_winner: bool, is_loser: bool) -> float:
        """Update ELO rating based on game result."""
        K = 32  # K-factor for ELO calculations

        if is_winner:
            return ai_stats.elo_rating + K
        elif is_loser:
            return max(1000, ai_stats.elo_rating - K)  # Don't go below 1000
        else:  # Draw
            return ai_stats.elo_rating

    def _calculate_consistency_score(self, ai_key: str) -> float:
        """Calculate AI consistency based on performance variance."""
        recent_games = [g for g in self.game_stats[-20:] if ai_key in [g.player1_type, g.player2_type]]
        if len(recent_games) < 5:
            return 0.5  # Default for insufficient data

        # Calculate variance in game performance
        move_counts = [g.total_moves for g in recent_games]
        if len(move_counts) < 2:
            return 0.5

        variance = statistics.variance(move_counts)
        max_variance = max(move_counts) ** 2
        consistency = 1.0 - (variance / max_variance) if max_variance > 0 else 1.0
        return max(0.0, min(1.0, consistency))

    def _calculate_adaptability_score(self, ai_key: str) -> float:
        """Calculate AI adaptability based on performance improvement over time."""
        all_games = [g for g in self.game_stats if ai_key in [g.player1_type, g.player2_type]]
        if len(all_games) < 10:
            return 0.5  # Default for insufficient data

        # Compare recent performance to earlier performance
        mid_point = len(all_games) // 2
        early_games = all_games[:mid_point]
        recent_games = all_games[mid_point:]

        early_win_rate = sum(1 for g in early_games
                            if ((ai_key == g.player1_type and g.winner == Player.PLAYER1) or
                                (ai_key == g.player2_type and g.winner == Player.PLAYER2))) / len(early_games) * 100

        recent_win_rate = sum(1 for g in recent_games
                             if ((ai_key == g.player1_type and g.winner == Player.PLAYER1) or
                                 (ai_key == g.player2_type and g.winner == Player.PLAYER2))) / len(recent_games) * 100

        improvement = recent_win_rate - early_win_rate
        return max(0.0, min(1.0, (improvement + 50) / 100))  # Normalize to 0-1

    def _update_opening_book(self, game_stats: GameStatistics):
        """Update opening book with successful opening sequences."""
        winner_type = None
        if game_stats.winner == Player.PLAYER1:
            winner_type = game_stats.player1_type
        elif game_stats.winner == Player.PLAYER2:
            winner_type = game_stats.player2_type

        if winner_type and game_stats.opening_moves:
            opening_key = f"{game_stats.game_type}_{winner_type}"
            self.opening_book[opening_key].append(game_stats.opening_moves)

    def _calculate_ai_stats_from_games(self, games: List[GameStatistics], ai_type: str) -> AIPerformanceStats:
        """Calculate AI statistics from a subset of games."""
        ai_games = [g for g in games if ai_type in [g.player1_type, g.player2_type]]
        if not ai_games:
            return AIPerformanceStats(
                ai_name=ai_type, ai_type=ai_type, total_games=0, wins=0, losses=0, draws=0,
                win_rate=0.0, avg_moves_per_game=0.0, avg_game_duration=0.0,
                avg_moves_per_minute=0.0, opening_success_rate=0.0, endgame_success_rate=0.0,
                blunder_rate=0.0, good_move_rate=0.0, avg_position_complexity=0.0,
                elo_rating=1500.0, consistency_score=0.0, adaptability_score=0.0
            )

        total_games = len(ai_games)
        wins = sum(1 for g in ai_games
                  if ((ai_type == g.player1_type and g.winner == Player.PLAYER1) or
                      (ai_type == g.player2_type and g.winner == Player.PLAYER2)))
        losses = sum(1 for g in ai_games
                    if ((ai_type == g.player1_type and g.winner == Player.PLAYER2) or
                        (ai_type == g.player2_type and g.winner == Player.PLAYER1)))
        draws = total_games - wins - losses

        return AIPerformanceStats(
            ai_name=ai_type,
            ai_type=ai_type,
            total_games=total_games,
            wins=wins,
            losses=losses,
            draws=draws,
            win_rate=(wins / total_games) * 100,
            avg_moves_per_game=statistics.mean([g.total_moves for g in ai_games]),
            avg_game_duration=statistics.mean([g.game_duration for g in ai_games]),
            avg_moves_per_minute=statistics.mean([g.moves_per_minute for g in ai_games]),
            opening_success_rate=0.0,  # Would need more detailed analysis
            endgame_success_rate=0.0,  # Would need more detailed analysis
            blunder_rate=statistics.mean([g.blunders / g.total_moves * 100 for g in ai_games if g.total_moves > 0]),
            good_move_rate=statistics.mean([g.good_moves / g.total_moves * 100 for g in ai_games if g.total_moves > 0]),
            avg_position_complexity=statistics.mean([g.position_complexity for g in ai_games]),
            elo_rating=1500.0 + (wins - losses) * 10,  # Simplified ELO calculation
            consistency_score=0.5,  # Would need more detailed analysis
            adaptability_score=0.5   # Would need more detailed analysis
        )

    def _calculate_position_diversity(self, games: List[GameStatistics]) -> float:
        """Calculate how diverse the positions were in the games."""
        all_positions = set()
        for game in games:
            all_positions.update(game.opening_moves)
        return len(all_positions) / max(len(games), 1)

    def _calculate_distribution(self, values: List[float], bins: List[str]) -> Dict[str, int]:
        """Calculate distribution of values into bins."""
        if not values:
            return {bin_name: 0 for bin_name in bins}

        sorted_values = sorted(values)
        n = len(sorted_values)

        if len(bins) == 3:
            cutoff1 = sorted_values[n // 3]
            cutoff2 = sorted_values[2 * n // 3]

            distribution = {
                bins[0]: sum(1 for v in values if v <= cutoff1),
                bins[1]: sum(1 for v in values if cutoff1 < v <= cutoff2),
                bins[2]: sum(1 for v in values if v > cutoff2)
            }
        else:
            # Default equal distribution
            bin_size = n // len(bins)
            distribution = {}
            for i, bin_name in enumerate(bins):
                start_idx = i * bin_size
                end_idx = (i + 1) * bin_size if i < len(bins) - 1 else n
                distribution[bin_name] = end_idx - start_idx

        return distribution

    def _calculate_match_quality(self, games: List[GameStatistics]) -> float:
        """Calculate overall quality of the match."""
        if not games:
            return 0.0

        # Quality factors
        avg_moves = statistics.mean([g.total_moves for g in games])
        avg_complexity = statistics.mean([g.position_complexity for g in games])
        decisive_games = sum(1 for g in games if g.winner is not None)

        # Normalize factors
        move_quality = min(1.0, avg_moves / 50)  # Assume 50 moves is good
        complexity_quality = min(1.0, avg_complexity / 10)  # Assume complexity 10 is excellent
        decisiveness = decisive_games / len(games)

        return (move_quality + complexity_quality + decisiveness) / 3

    def _calculate_statistical_significance(self, sample_size: int) -> float:
        """Calculate statistical significance of the results."""
        # Simplified significance calculation
        if sample_size < 10:
            return 0.0
        elif sample_size < 30:
            return 0.3
        elif sample_size < 100:
            return 0.7
        else:
            return 0.95