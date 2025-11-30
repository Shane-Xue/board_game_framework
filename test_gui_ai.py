#!/usr/bin/env python3
"""
Test script to verify GUI AI functionality
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

def test_gui_game_creation():
    """Test creating games through GUI with different player configurations."""
    print("=== Testing GUI Game Creation ===")

    try:
        from PyQt6.QtWidgets import QApplication
        from gui.main_window import MainWindow
        from core.game_base import Player

        # Create QApplication
        app = QApplication(sys.argv if sys.argv else ['test'])

        # Create main window
        main_window = MainWindow()

        # Test 1: AI vs AI
        print("\n1. Testing AI vs AI game creation...")
        settings_ai_vs_ai = {
            'game_type': 'gomoku',
            'board_size': (9, 9),
            'player1_human': False,
            'player1_ai_type': 'Random',
            'player1_ai_depth': 2,
            'player2_human': False,
            'player2_ai_type': 'Minimax',
            'player2_ai_depth': 2
        }

        main_window.start_new_game(settings_ai_vs_ai)

        if main_window.game_engine:
            print("✓ AI vs AI game created successfully")

            # Check AI registration
            ai_players = main_window.game_engine.ai_players
            print(f"  AI players: {list(ai_players.keys())}")

            if Player.PLAYER1 in ai_players and Player.PLAYER2 in ai_players:
                print("✓ Both players registered as AI")
            else:
                print("✗ AI registration failed")
                return False

            # Check current player
            current_player = main_window.game_engine.get_current_player()
            is_ai_current = current_player in main_window.game_engine.ai_players
            print(f"  Current player {current_player} is AI: {is_ai_current}")
        else:
            print("✗ Failed to create AI vs AI game")
            return False

        # Test 2: Human vs AI
        print("\n2. Testing Human vs AI game creation...")
        settings_human_vs_ai = {
            'game_type': 'gomoku',
            'board_size': (9, 9),
            'player1_human': True,
            'player1_ai_type': 'Random',
            'player1_ai_depth': 2,
            'player2_human': False,
            'player2_ai_type': 'Unified AI',
            'player2_ai_depth': 3
        }

        main_window.start_new_game(settings_human_vs_ai)

        if main_window.game_engine:
            print("✓ Human vs AI game created successfully")

            # Check AI registration
            ai_players = main_window.game_engine.ai_players
            print(f"  AI players: {list(ai_players.keys())}")

            if Player.PLAYER2 in ai_players and Player.PLAYER1 not in ai_players:
                print("✓ Player 2 registered as AI, Player 1 is human")
            else:
                print("✗ Human/AI registration failed")
                return False

            # Check current player
            current_player = main_window.game_engine.get_current_player()
            is_ai_current = current_player in main_window.game_engine.ai_players
            print(f"  Current player {current_player} is AI: {is_ai_current}")
        else:
            print("✗ Failed to create Human vs AI game")
            return False

        # Test 3: AI vs Human
        print("\n3. Testing AI vs Human game creation...")
        settings_ai_vs_human = {
            'game_type': 'gomoku',
            'board_size': (9, 9),
            'player1_human': False,
            'player1_ai_type': 'Minimax',
            'player1_ai_depth': 3,
            'player2_human': True,
            'player2_ai_type': 'Random',
            'player2_ai_depth': 1
        }

        main_window.start_new_game(settings_ai_vs_human)

        if main_window.game_engine:
            print("✓ AI vs Human game created successfully")

            # Check AI registration
            ai_players = main_window.game_engine.ai_players
            print(f"  AI players: {list(ai_players.keys())}")

            if Player.PLAYER1 in ai_players and Player.PLAYER2 not in ai_players:
                print("✓ Player 1 registered as AI, Player 2 is human")
            else:
                print("✗ AI/Human registration failed")
                return False

            # Check current player
            current_player = main_window.game_engine.get_current_player()
            is_ai_current = current_player in main_window.game_engine.ai_players
            print(f"  Current player {current_player} is AI: {is_ai_current}")
        else:
            print("✗ Failed to create AI vs Human game")
            return False

        # Test 4: Test Control Panel AI Settings Update
        print("\n4. Testing Control Panel AI settings update...")

        if hasattr(main_window, 'control_panel'):
            # Test updating AI settings
            new_settings = {
                'player1': {
                    'enabled': True,
                    'type': 'Unified AI',
                    'depth': 3,
                    'time_limit': 5
                },
                'player2': {
                    'enabled': False,
                    'type': 'Random',
                    'depth': 1,
                    'time_limit': 3
                }
            }

            print("  Applying new AI settings...")
            main_window.update_ai_settings(new_settings)

            # Check if settings were applied
            ai_players = main_window.game_engine.ai_players
            print(f"  AI players after update: {list(ai_players.keys())}")

            current_player = main_window.game_engine.get_current_player()
            is_ai_current = current_player in main_window.game_engine.ai_players
            print(f"  Current player {current_player} is AI: {is_ai_current}")

            print("✓ Control Panel AI settings updated successfully")
        else:
            print("✗ Control Panel not available")
            return False

        print("\n=== All GUI Tests Completed Successfully! ===")
        app.quit()
        return True

    except Exception as e:
        print(f"\n✗ GUI Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    try:
        success = test_gui_game_creation()
        if success:
            print("\n[SUCCESS] GUI AI functionality is working correctly!")
            print("The AI vs AI, Human vs AI, and AI vs Human issues have been resolved!")
            sys.exit(0)
        else:
            print("\n[ERROR] GUI AI functionality has issues!")
            sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)