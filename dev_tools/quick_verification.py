"""
Quick Verification Script - Fast Testing of Core Features
This script performs quick checks to ensure all systems are working.
"""

import sys
import time
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

def test_basic_imports():
    """Test that all core modules can be imported."""
    print("Testing basic imports...")

    try:
        from PyQt6.QtWidgets import QApplication
        print("  [PASS] PyQt6 imported")
    except ImportError as e:
        print(f"  [FAIL] PyQt6 import failed: {e}")
        return False

    try:
        from core.game_factory import GameFactory
        print("  [PASS] GameFactory imported")
    except ImportError as e:
        print(f"  [FAIL] GameFactory import failed: {e}")
        return False

    try:
        from ai.minimax_ai import MinimaxAI
        from ai.random_ai import RandomAI
        print("  [PASS] Basic AIs imported")
    except ImportError as e:
        print(f"  [FAIL] AI imports failed: {e}")
        return False

    try:
        from audio.enhanced_music_manager import EnhancedMusicManager
        print("  [PASS] Music manager imported")
    except ImportError as e:
        print(f"  [FAIL] Music manager import failed: {e}")
        return False

    return True

def test_games_available():
    """Test that games are available."""
    print("\n[GAME] Testing available games...")

    try:
        from core.game_factory import GameFactory
        games = GameFactory.get_available_games()
        print(f"  [LIST] Available games: {games}")

        if not games:
            print("  [FAIL] No games found!")
            return False

        for game_name in games:
            game_class = GameFactory._games[game_name]
            print(f"    [PASS] {game_name}: {game_class}")

        return len(games) >= 2  # At least Amazon and Gomoku

    except Exception as e:
        print(f"  [FAIL] Game test failed: {e}")
        return False

def test_ai_creation():
    """Test that AI can be created."""
    print("\n[AI] Testing AI creation...")

    try:
        from core.game_base import Player
        from ai.minimax_ai import MinimaxAI
        from ai.random_ai import RandomAI

        # Test basic AIs
        minimax_ai = MinimaxAI(Player.PLAYER1, depth=2, name="TestMinimax")
        random_ai = RandomAI(Player.PLAYER2, name="TestRandom")

        print(f"  [PASS] Created Minimax AI: {minimax_ai.name}")
        print(f"  [PASS] Created Random AI: {random_ai.name}")

        # Test advanced AIs if available
        try:
            from ai.advanced_minimax_ai import AdvancedMinimaxAI
            adv_ai = AdvancedMinimaxAI(Player.PLAYER1, max_depth=3, name="TestAdv")
            print(f"  [PASS] Created Advanced Minimax AI: {adv_ai.name}")
        except ImportError:
            print("  [WARN]  Advanced Minimax AI not available")

        try:
            from ai.mcts_ai import MCTSAI
            mcts_ai = MCTSAI(Player.PLAYER2, name="TestMCTS", simulations=100)
            print(f"  [PASS] Created MCTS AI: {mcts_ai.name}")
        except ImportError:
            print("  [WARN]  MCTS AI not available")

        return True

    except Exception as e:
        print(f"  [FAIL] AI creation failed: {e}")
        return False

def test_game_basic_play():
    """Test basic game play."""
    print("\n[BOARD] Testing basic game play...")

    try:
        from core.game_factory import GameFactory
        from core.game_engine import GameEngine
        from core.game_base import Player
        from ai.random_ai import RandomAI

        # Create Amazon game
        game_class = GameFactory._games["amazon"]
        game = game_class((6, 6))  # Small board for quick testing
        engine = GameEngine(game)

        print(f"  [PASS] Created Amazon game: {game.get_board_size()}")

        # Test initial state
        valid_moves = engine.get_valid_moves()
        current_player = engine.get_current_player()
        game_state = engine.get_game_state()

        print(f"  [INFO] Initial state - Player: {current_player}, Moves: {len(valid_moves)}")

        if len(valid_moves) == 0:
            print("  [FAIL] No valid moves available!")
            return False

        # Make a move
        move = valid_moves[0]
        success = engine.make_move(move)

        print(f"  [MOVE] Made move: {move} -> Success: {success}")

        if not success:
            print("  [FAIL] Failed to make move!")
            return False

        # Check state changed
        new_player = engine.get_current_player()
        print(f"  [INFO] New current player: {new_player}")

        return True

    except Exception as e:
        print(f"  [FAIL] Game play test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_ai_vs_ai_quick():
    """Test quick AI vs AI play."""
    print("\n⚔️  Testing AI vs AI (quick)...")

    try:
        from core.game_factory import GameFactory
        from core.game_engine import GameEngine
        from core.game_base import Player
        from ai.random_ai import RandomAI

        # Create small game for quick testing
        game_class = GameFactory._games["amazon"]
        game = game_class((4, 4))  # Very small board
        engine = GameEngine(game)

        # Create AIs
        ai1 = RandomAI(Player.PLAYER1, name="QuickAI1")
        ai2 = RandomAI(Player.PLAYER2, name="QuickAI2")

        engine.register_ai(Player.PLAYER1, ai1)
        engine.register_ai(Player.PLAYER2, ai2)

        print(f"  [AI] Created 2 Random AIs")

        # Play a few moves
        moves_played = 0
        max_moves = 10  # Quick test

        while not engine.is_game_over() and moves_played < max_moves:
            current_player = engine.get_current_player()

            if current_player in engine.ai_players:
                # Make AI move
                engine.make_ai_move(current_player)
                moves_played += 1
                print(f"  [MOVE] Move {moves_played}: AI {current_player} played")
                time.sleep(0.1)  # Small delay for readability
            else:
                break

        print(f"  [PASS] Played {moves_played} moves")
        print(f"  [INFO] Final state: {engine.get_game_state()}")

        return moves_played >= 3  # At least some moves were played

    except Exception as e:
        print(f"  [FAIL] AI vs AI test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_music_system():
    """Test music system."""
    print("\n[MUSIC] Testing music system...")

    try:
        from audio.enhanced_music_manager import EnhancedMusicManager

        # Create music manager
        music_manager = EnhancedMusicManager()
        print("  [PASS] Music manager created")

        # Initialize
        initialized = music_manager.initialize()
        print(f"  [MUSIC] Music system initialized: {initialized}")

        if initialized:
            # Check available tracks
            all_tracks = music_manager.get_all_tracks()
            total_tracks = sum(len(tracks) for tracks in all_tracks.values())

            print(f"  [TRACKS] Total music tracks found: {total_tracks}")

            if total_tracks > 0:
                # Test genre switching
                available_genres = music_manager.get_available_genres()
                print(f"  [GENRE] Available genres: {available_genres}")

                # Test volume control
                test_volumes = [0.0, 0.5, 1.0]
                for volume in test_volumes:
                    music_manager.set_volume(volume)
                    time.sleep(0.1)

                print("  [VOLUME] Volume control tested")
                print("  [PASS] Music system working correctly")

            else:
                print("  [WARN]  No music tracks found, but system initialized")

        return True

    except Exception as e:
        print(f"  [FAIL] Music system test failed: {e}")
        return False

def test_gui_startup():
    """Test GUI can start up."""
    print("\n[GUI]  Testing GUI startup...")

    try:
        from PyQt6.QtWidgets import QApplication
        from gui.main_window import MainWindow

        # Create application if not exists
        app = QApplication.instance()
        if not app:
            app = QApplication(sys.argv)

        # Create main window
        main_window = MainWindow()
        print("  [PASS] Main window created")

        # Test AI type detection
        ai_types = main_window.get_available_ai_types()
        print(f"  [AI] Available AI types: {ai_types}")

        # Process some events
        app.processEvents()
        print("  [PASS] GUI processed events")

        # Don't show the window in quick test to avoid blocking
        # main_window.show()

        return True

    except Exception as e:
        print(f"  [FAIL] GUI startup test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_quick_verification():
    """Run all quick verification tests."""
    print("QUICK VERIFICATION - Fast System Check")
    print("="*60)

    tests = [
        ("Basic Imports", test_basic_imports),
        ("Games Available", test_games_available),
        ("AI Creation", test_ai_creation),
        ("Basic Game Play", test_game_basic_play),
        ("AI vs AI Quick", test_ai_vs_ai_quick),
        ("Music System", test_music_system),
        ("GUI Startup", test_gui_startup),
    ]

    passed = 0
    failed = 0

    for test_name, test_func in tests:
        try:
            result = test_func()
            if result:
                passed += 1
                print(f"  [PASS] {test_name}: PASSED")
            else:
                failed += 1
                print(f"  [FAIL] {test_name}: FAILED")
        except Exception as e:
            failed += 1
            print(f"  [ERROR] {test_name}: ERROR - {e}")

    print("\n" + "="*60)
    print(f"[INFO] QUICK VERIFICATION RESULTS:")
    print(f"[PASS] Passed: {passed}")
    print(f"[FAIL] Failed: {failed}")
    print(f"[RATE] Success Rate: {passed/(passed+failed)*100:.1f}%")

    if failed == 0:
        print("\n[SUCCESS] ALL QUICK TESTS PASSED! System is ready!")
        return True
    else:
        print(f"\n[WARN]  {failed} test(s) failed. Check the issues above.")
        return False

if __name__ == "__main__":
    success = run_quick_verification()
    sys.exit(0 if success else 1)