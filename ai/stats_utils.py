"""
Simple statistics utilities for quick access to game statistics.
"""

import json
import time
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from dataclasses import asdict

from .statistics import StatisticsCollector, GameStatistics, AIPerformanceStats, MatchStatistics
from core.game_base import Player, GameState
from core.game_engine import GameEngine


class StatsManager:
    """Simple statistics manager for easy access to game statistics."""

    def __init__(self, data_dir: str = "stats_data"):
        """Initialize statistics manager."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.collector = StatisticsCollector(str(self.data_dir))

        # Load existing data if available
        self._load_existing_data()

    def _load_existing_data(self):
        """Load existing statistics data."""
        latest_stats_file = self.data_dir / "latest_stats.json"
        if latest_stats_file.exists():
            try:
                with open(latest_stats_file, 'r') as f:
                    data = json.load(f)

                    # Load game statistics
                    if 'game_statistics' in data:
                        for game_data in data['game_statistics']:
                            game_stats = GameStatistics(**game_data)
                            self.collector.game_stats.append(game_stats)

                    # Load AI statistics
                    if 'ai_statistics' in data:
                        for ai_name, ai_data in data['ai_statistics'].items():
                            self.collector.ai_stats[ai_name] = AIPerformanceStats(**ai_data)

            except Exception as e:
                print(f"Error loading existing stats: {e}")

    def record_game_start(self, game_id: str, game_type: str, board_size: Tuple[int, int],
                          player1_type: str, player2_type: str):
        """Record the start of a new game."""
        self.collector.start_game_collection(
            game_id, game_type, board_size, player1_type, player2_type
        )

    def record_move(self, move, player: Player, position_data: Any, move_time: float = 0.0):
        """Record a move during the game."""
        self.collector.record_move(move, player, position_data, move_time)

    def record_game_end(self, final_state: GameState, winner: Optional[Player] = None) -> Optional[GameStatistics]:
        """Record the end of a game and return statistics."""
        game_stats = self.collector.end_game_collection(final_state, winner)

        # Save latest data
        self._save_latest_data()

        return game_stats

    def get_ai_performance(self, ai_name: str) -> Optional[AIPerformanceStats]:
        """Get performance statistics for an AI."""
        return self.collector.get_ai_statistics(ai_name)

    def get_head_to_head(self, ai1: str, ai2: str, game_type: str) -> Optional[MatchStatistics]:
        """Get head-to-head statistics between two AIs."""
        return self.collector.get_match_statistics(ai1, ai2, game_type)

    def get_recent_games(self, count: int = 10) -> List[GameStatistics]:
        """Get the most recent games."""
        return self.collector.game_stats[-count:] if self.collector.game_stats else []

    def get_overall_stats(self) -> Dict[str, Any]:
        """Get overall statistics summary."""
        games = self.collector.game_stats
        if not games:
            return {
                'total_games': 0,
                'player1_wins': 0,
                'player2_wins': 0,
                'draws': 0,
                'avg_game_duration': 0,
                'avg_moves_per_game': 0
            }

        total_games = len(games)
        player1_wins = sum(1 for g in games if g.winner == Player.PLAYER1)
        player2_wins = sum(1 for g in games if g.winner == Player.PLAYER2)
        draws = total_games - player1_wins - player2_wins

        return {
            'total_games': total_games,
            'player1_wins': player1_wins,
            'player2_wins': player2_wins,
            'draws': draws,
            'player1_win_rate': (player1_wins / total_games) * 100 if total_games > 0 else 0,
            'player2_win_rate': (player2_wins / total_games) * 100 if total_games > 0 else 0,
            'draw_rate': (draws / total_games) * 100 if total_games > 0 else 0,
            'avg_game_duration': sum(g.game_duration for g in games) / total_games,
            'avg_moves_per_game': sum(g.total_moves for g in games) / total_games,
            'unique_ai_types': len(set(g.player1_type for g in games) | set(g.player2_type for g in games)),
            'game_types': list(set(g.game_type for g in games))
        }

    def get_ai_rankings(self, game_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get AI rankings by performance."""
        relevant_ai_stats = {}

        if game_type:
            # Filter AI stats by game type
            games_of_type = [g for g in self.collector.game_stats if g.game_type == game_type]
            ai_names = set()
            for game in games_of_type:
                ai_names.add(game.player1_type)
                ai_names.add(game.player2_type)

            for ai_name in ai_names:
                stats = self.collector.get_ai_statistics(ai_name)
                if stats:
                    relevant_ai_stats[ai_name] = stats
        else:
            relevant_ai_stats = self.collector.ai_stats

        # Sort by win rate (descending)
        rankings = sorted(
            [(name, stats) for name, stats in relevant_ai_stats.items()],
            key=lambda x: x[1].win_rate,
            reverse=True
        )

        return [
            {
                'rank': i + 1,
                'name': name,
                'type': stats.ai_type,
                'games': stats.total_games,
                'wins': stats.wins,
                'losses': stats.losses,
                'draws': stats.draws,
                'win_rate': stats.win_rate,
                'elo_rating': stats.elo_rating,
                'avg_moves': stats.avg_moves_per_game,
                'avg_duration': stats.avg_game_duration,
                'consistency': stats.consistency_score,
                'adaptability': stats.adaptability_score
            }
            for i, (name, stats) in enumerate(rankings)
        ]

    def get_game_trends(self, ai_name: str, window_size: int = 10) -> Dict[str, Any]:
        """Get performance trends for an AI."""
        games = [g for g in self.collector.game_stats
                if ai_name in [g.player1_type, g.player2_type]]

        if len(games) < window_size:
            return {'error': f'Not enough games for {ai_name} (need at least {window_size})'}

        # Recent performance
        recent_games = games[-window_size:]
        older_games = games[-(window_size * 2):-window_size] if len(games) >= window_size * 2 else []

        recent_wins = sum(1 for g in recent_games
                          if ((ai_name == g.player1_type and g.winner == Player.PLAYER1) or
                              (ai_name == g.player2_type and g.winner == Player.PLAYER2)))
        recent_win_rate = (recent_wins / len(recent_games)) * 100

        recent_avg_duration = sum(g.game_duration for g in recent_games) / len(recent_games)
        recent_avg_moves = sum(g.total_moves for g in recent_games) / len(recent_games)

        # Compare with older performance if available
        trend = 'stable'
        if older_games:
            older_wins = sum(1 for g in older_games
                           if ((ai_name == g.player1_type and g.winner == Player.PLAYER1) or
                               (ai_name == g.player2_type and g.winner == Player.PLAYER2)))
            older_win_rate = (older_wins / len(older_games)) * 100

            if recent_win_rate > older_win_rate + 5:
                trend = 'improving'
            elif recent_win_rate < older_win_rate - 5:
                trend = 'declining'

            older_avg_duration = sum(g.game_duration for g in older_games) / len(older_games)
            older_avg_moves = sum(g.total_moves for g in older_games) / len(older_games)

            return {
                'ai_name': ai_name,
                'recent_games': len(recent_games),
                'recent_win_rate': recent_win_rate,
                'recent_avg_duration': recent_avg_duration,
                'recent_avg_moves': recent_avg_moves,
                'older_games': len(older_games),
                'older_win_rate': older_win_rate,
                'older_avg_duration': older_avg_duration,
                'older_avg_moves': older_avg_moves,
                'trend': trend,
                'win_rate_change': recent_win_rate - older_win_rate,
                'duration_change': recent_avg_duration - older_avg_duration,
                'moves_change': recent_avg_moves - older_avg_moves
            }
        else:
            return {
                'ai_name': ai_name,
                'recent_games': len(recent_games),
                'recent_win_rate': recent_win_rate,
                'recent_avg_duration': recent_avg_duration,
                'recent_avg_moves': recent_avg_moves,
                'trend': 'insufficient_data'
            }

    def export_report(self, filename: Optional[str] = None, format: str = 'txt') -> str:
        """Export a comprehensive statistics report."""
        if filename is None:
            timestamp = int(time.time())
            filename = f"stats_report_{timestamp}.{format}"

        filepath = self.data_dir / filename

        if format == 'txt':
            report = self.collector.generate_report()
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(report)
        elif format == 'json':
            data = {
                'overall_stats': self.get_overall_stats(),
                'ai_rankings': self.get_ai_rankings(),
                'recent_games': [asdict(g) for g in self.get_recent_games()],
                'generated_at': time.time()
            }
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        else:
            raise ValueError(f"Unsupported format: {format}")

        return str(filepath)

    def _save_latest_data(self):
        """Save latest statistics data."""
        data = {
            'game_statistics': [asdict(game) for game in self.collector.game_stats[-100:]],  # Last 100 games
            'ai_statistics': {name: asdict(stats) for name, stats in self.collector.ai_stats.items()},
            'export_timestamp': time.time()
        }

        latest_file = self.data_dir / "latest_stats.json"
        with open(latest_file, 'w') as f:
            json.dump(data, f, indent=2, default=str)

    def reset_statistics(self):
        """Reset all statistics."""
        self.collector.game_stats.clear()
        self.collector.ai_stats.clear()
        self.collector.match_stats.clear()
        self.collector.position_database.clear()
        self.collector.opening_book.clear()

        # Remove old data files
        for file in self.data_dir.glob("*.json"):
            if file.name != "latest_stats.json":
                file.unlink()

        self._save_latest_data()


# Global stats manager instance
_global_stats_manager = None

def get_stats_manager(data_dir: str = "stats_data") -> StatsManager:
    """Get the global stats manager instance."""
    global _global_stats_manager
    if _global_stats_manager is None:
        _global_stats_manager = StatsManager(data_dir)
    return _global_stats_manager


# Convenience functions for quick access
def record_game(game_id: str, game_type: str, board_size: Tuple[int, int],
                player1_type: str, player2_type: str, moves: List[Tuple],
                final_state: GameState, winner: Optional[Player] = None,
                move_times: Optional[List[float]] = None) -> Optional[GameStatistics]:
    """Record a complete game at once."""
    manager = get_stats_manager()
    manager.record_game_start(game_id, game_type, board_size, player1_type, player2_type)

    for i, (player, move, position_data) in enumerate(moves):
        move_time = move_times[i] if move_times and i < len(move_times) else 0.0
        manager.record_move(move, player, position_data, move_time)

    return manager.record_game_end(final_state, winner)


def get_quick_stats() -> Dict[str, Any]:
    """Get quick overall statistics."""
    manager = get_stats_manager()
    return manager.get_overall_stats()


def get_ai_comparison(ai1: str, ai2: str, game_type: str = "All") -> Dict[str, Any]:
    """Get comparison between two AIs."""
    manager = get_stats_manager()
    h2h = manager.get_head_to_head(ai1, ai2, game_type)

    if not h2h:
        return {'error': f'No games found between {ai1} and {ai2}'}

    return {
        'ai1': ai1,
        'ai2': ai2,
        'game_type': game_type,
        'total_games': h2h.total_games,
        'ai1_wins': h2h.head_to_head_record.get('player1_wins', 0),
        'ai2_wins': h2h.head_to_head_record.get('player2_wins', 0),
        'draws': h2h.head_to_head_record.get('draws', 0),
        'ai1_win_rate': h2h.player1_stats.win_rate,
        'ai2_win_rate': h2h.player2_stats.win_rate,
        'avg_game_duration': h2h.avg_game_duration,
        'avg_moves_per_game': h2h.avg_moves_per_game,
        'match_quality': h2h.overall_match_quality
    }