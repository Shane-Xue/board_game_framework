#!/usr/bin/env python3
"""
Quick test to verify the GUI AI functionality is working
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

def test_gui_launch():
    """Test that the GUI can launch and create games successfully."""
    print("=== Quick GUI Test ===")

    try:
        from PyQt6.QtWidgets import QApplication
        from gui.main_window import MainWindow

        # Create QApplication
        app = QApplication(sys.argv if sys.argv else ['test'])

        print("1. Creating main window...")
        main_window = MainWindow()
        print("   [OK] Main window created")

        # Test AI vs AI game creation
        print("2. Testing AI vs AI game creation...")
        settings = {
            'game_type': 'gomoku',
            'board_size': (9, 9),
            'player1_human': False,
            'player1_ai_type': 'Random',
            'player1_ai_depth': 2,
            'player2_human': False,
            'player2_ai_type': 'Minimax',
            'player2_ai_depth': 2
        }

        main_window.start_new_game(settings)

        if main_window.game_engine:
            print("   [OK] AI vs AI game created")

            # Check AI registration
            from core.game_base import Player
            ai_players = main_window.game_engine.ai_players
            print(f"   AI players: {len(ai_players)} registered")

            if Player.PLAYER1 in ai_players and Player.PLAYER2 in ai_players:
                print("   [OK] Both players registered as AI")
            else:
                print("   [ERROR] AI registration incomplete")
                return False

            # Test control panel AI update
            print("3. Testing control panel AI update...")
            new_settings = {
                'player1': {
                    'enabled': True,
                    'type': 'Unified AI',
                    'depth': 3
                },
                'player2': {
                    'enabled': True,
                    'type': 'Random',
                    'depth': 1
                }
            }

            main_window.update_ai_settings(new_settings)
            print("   [OK] AI settings updated")

            # Check final state
            current_ai_players = main_window.game_engine.ai_players
            print(f"   Final AI players: {len(current_ai_players)}")

        else:
            print("   [ERROR] Failed to create game")
            return False

        print("4. Testing game reset...")
        main_window.reset_game()
        print("   [OK] Game reset successfully")

        print("\n=== GUI Test Complete ===")
        print("[SUCCESS] GUI AI functionality is working!")

        # Close after short delay
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(2000, app.quit)
        sys.exit(app.exec())

    except Exception as e:
        print(f"[ERROR] GUI test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_gui_launch()
    if success:
        sys.exit(0)
    else:
        sys.exit(1)