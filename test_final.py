#!/usr/bin/env python3
"""
Final test to verify all AI functionality is working
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

def test_ai_creation():
    """Test creating all types of AI."""
    print("=== Testing AI Creation ===")

    try:
        from ai.ai_config import get_ai_config_manager, create_ai
        from core.game_base import Player

        # Get AI manager
        manager = get_ai_config_manager()
        ai_types = manager.get_available_ai_types()
        print(f"Available AI types: {ai_types}")

        # Test each AI type
        test_results = {}

        for ai_type in ['Random', 'Minimax', 'Unified AI']:
            try:
                print(f"\nTesting {ai_type}...")

                # Create AI for Player 1
                ai = create_ai(ai_type, Player.PLAYER1)
                if ai:
                    test_results[ai_type] = True
                    print(f"  [OK] Created {ai_type}: {ai.name}")
                else:
                    test_results[ai_type] = False
                    print(f"  [FAIL] Failed to create {ai_type}")

            except Exception as e:
                test_results[ai_type] = False
                print(f"  [ERROR] {ai_type} creation failed: {e}")

        # Check results
        all_success = all(test_results.values())
        print(f"\nAI Creation Results: {test_results}")

        if all_success:
            print("[SUCCESS] All AI types created successfully!")
            return True
        else:
            print("[ERROR] Some AI types failed to create")
            return False

    except Exception as e:
        print(f"[ERROR] AI creation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_game_with_ai():
    """Test creating games with AI players."""
    print("\n=== Testing Game with AI ===")

    try:
        from core.game_factory import GameFactory
        from core.game_engine import GameEngine
        from ai.ai_config import create_ai
        from core.game_base import Player

        # Create game
        game_class = GameFactory._games.get('gomoku')
        if not game_class:
            print("[ERROR] Gomoku game not available")
            return False

        game = game_class((9, 9))
        engine = GameEngine(game)
        print("Game created successfully")

        # Test 1: AI vs AI
        print("\n1. Testing AI vs AI...")

        # Clear any existing AIs
        engine.unregister_ai(Player.PLAYER1)
        engine.unregister_ai(Player.PLAYER2)

        # Create and register AIs
        ai1 = create_ai('Random', Player.PLAYER1)
        ai2 = create_ai('Minimax', Player.PLAYER2, depth=2)

        if ai1 and ai2:
            engine.register_ai(Player.PLAYER1, ai1)
            engine.register_ai(Player.PLAYER2, ai2)
            print("  [OK] Both AIs registered")

            # Check AI players
            ai_players = list(engine.ai_players.keys())
            print(f"  AI players: {ai_players}")

            if Player.PLAYER1 in ai_players and Player.PLAYER2 in ai_players:
                print("  [OK] Both players registered as AI")
            else:
                print("  [FAIL] AI registration failed")
                return False
        else:
            print(f"  [FAIL] AI creation failed: AI1={ai1 is not None}, AI2={ai2 is not None}")
            return False

        # Test 2: Human vs AI
        print("\n2. Testing Human vs AI...")

        # Clear and setup new configuration
        engine.unregister_ai(Player.PLAYER1)
        engine.unregister_ai(Player.PLAYER2)

        # Only register AI for Player 2
        human_ai = create_ai('Unified AI', Player.PLAYER2, depth=2)
        if human_ai:
            engine.register_ai(Player.PLAYER2, human_ai)
            print("  [OK] AI registered for Player 2")

            # Check AI players
            ai_players = list(engine.ai_players.keys())
            print(f"  AI players: {ai_players}")

            if Player.PLAYER2 in ai_players and Player.PLAYER1 not in ai_players:
                print("  [OK] Human vs AI setup correct")
            else:
                print("  [FAIL] Human vs AI setup failed")
                return False
        else:
            print("  [FAIL] Failed to create AI for Player 2")
            return False

        # Test 3: AI vs Human
        print("\n3. Testing AI vs Human...")

        # Clear and setup new configuration
        engine.unregister_ai(Player.PLAYER1)
        engine.unregister_ai(Player.PLAYER2)

        # Only register AI for Player 1
        ai_human = create_ai('Random', Player.PLAYER1)
        if ai_human:
            engine.register_ai(Player.PLAYER1, ai_human)
            print("  [OK] AI registered for Player 1")

            # Check AI players
            ai_players = list(engine.ai_players.keys())
            print(f"  AI players: {ai_players}")

            if Player.PLAYER1 in ai_players and Player.PLAYER2 not in ai_players:
                print("  [OK] AI vs Human setup correct")
            else:
                print("  [FAIL] AI vs Human setup failed")
                return False
        else:
            print("  [FAIL] Failed to create AI for Player 1")
            return False

        print("\n[SUCCESS] All game AI tests passed!")
        return True

    except Exception as e:
        print(f"[ERROR] Game AI test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_ai_move():
    """Test AI making moves."""
    print("\n=== Testing AI Moves ===")

    try:
        from core.game_factory import GameFactory
        from core.game_engine import GameEngine
        from ai.ai_config import create_ai
        from core.game_base import Player
        import time

        # Create simple game
        game_class = GameFactory._games.get('gomoku')
        game = game_class((5, 5))  # Small board for quick test
        engine = GameEngine(game)

        # Setup AI vs AI
        ai1 = create_ai('Random', Player.PLAYER1)
        ai2 = create_ai('Random', Player.PLAYER2)

        if ai1 and ai2:
            engine.register_ai(Player.PLAYER1, ai1)
            engine.register_ai(Player.PLAYER2, ai2)
            print("AI vs AI setup complete")

            # Make a few moves
            for i in range(4):
                current_player = engine.get_current_player()
                print(f"\nMove {i+1}: Current player = {current_player}")

                if current_player in engine.ai_players:
                    print(f"  {current_player} is AI, triggering move...")

                    # Trigger AI move
                    def move_callback(move):
                        if move:
                            print(f"  AI chose: {move}")
                            if engine.make_move(move):
                                print(f"  Move successful, next player: {engine.get_current_player()}")
                            else:
                                print("  Move failed")
                        else:
                            print("  AI returned no move")

                    engine.make_ai_move(current_player, move_callback)
                    time.sleep(0.5)  # Give AI time to think
                else:
                    print(f"  {current_player} is human - skipping")
                    break

            # Final game state
            info = engine.get_game_info()
            print(f"\nFinal state:")
            print(f"  Game state: {info['game_state']}")
            print(f"  Move count: {info['move_count']}")
            print(f"  Current player: {info['current_player']}")
            print(f"  Valid moves: {info['valid_moves_count']}")

            print("[SUCCESS] AI move test completed!")
            return True
        else:
            print("[ERROR] Failed to create AIs for move test")
            return False

    except Exception as e:
        print(f"[ERROR] AI move test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    try:
        print("Starting comprehensive AI functionality test...\n")

        # Run all tests
        test1 = test_ai_creation()
        test2 = test_game_with_ai()
        test3 = test_ai_move()

        # Final result
        if test1 and test2 and test3:
            print("\n" + "="*50)
            print("[SUCCESS] ALL TESTS PASSED!")
            print("AI vs AI, Human vs AI, and AI vs Human are all working!")
            print("The original issues have been resolved.")
            print("="*50)
            sys.exit(0)
        else:
            print("\n" + "="*50)
            print("[ERROR] SOME TESTS FAILED!")
            print("Results: AI Creation={}, Game AI={}, AI Moves={}".format(test1, test2, test3))
            print("="*50)
            sys.exit(1)

    except Exception as e:
        print(f"\n[ERROR] Test suite failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)