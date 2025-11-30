#!/usr/bin/env python3
"""
Test script to verify AI vs AI functionality
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from core.game_factory import GameFactory
from core.game_engine import GameEngine
from ai.ai_config import create_ai
from core.game_base import Player

def test_ai_vs_ai():
    """Test AI vs AI game functionality."""
    print("=== Testing AI vs AI Functionality ===")

    # Test 1: Check available AI types
    print("\n1. Checking available AI types...")
    from ai.ai_config import get_available_ai_types
    ai_types = get_available_ai_types()
    print(f"Available AI types: {ai_types}")

    if 'Random' not in ai_types:
        print("ERROR: Random AI not available")
        return False

    if 'Minimax' not in ai_types:
        print("ERROR: Minimax AI not available")
        return False

    if 'Unified AI' not in ai_types:
        print("ERROR: Unified AI not available")
        return False

    # Test 2: Create a game
    print("\n2. Creating game...")
    game_class = GameFactory._games.get('gomoku') or GameFactory._games.get('amazon')
    if not game_class:
        print("ERROR: No game classes available")
        return False
    game = game_class((9, 9))
    engine = GameEngine(game)
    print(f"Game created: {game_class.__name__}")

    # Test 3: Register AI players
    print("\n3. Registering AI players...")

    # Player 1 - Random AI
    p1_ai = create_ai('Random', Player.PLAYER1)
    if p1_ai:
        engine.register_ai(Player.PLAYER1, p1_ai)
        print(f"Player 1 AI registered: {p1_ai.name}")
    else:
        print("ERROR: Failed to create Player 1 AI")
        return False

    # Player 2 - Minimax AI
    p2_ai = create_ai('Minimax', Player.PLAYER2, depth=2)
    if p2_ai:
        engine.register_ai(Player.PLAYER2, p2_ai)
        print(f"Player 2 AI registered: {p2_ai.name}")
    else:
        print("ERROR: Failed to create Player 2 AI")
        return False

    # Test 4: Check AI registration
    print("\n4. Checking AI registration...")
    current_player = engine.get_current_player()
    print(f"Current player: {current_player}")
    print(f"Registered AI players: {list(engine.ai_players.keys())}")

    if current_player not in engine.ai_players:
        print("ERROR: Current player is not registered as AI")
        return False

    # Test 5: Make a few AI moves
    print("\n5. Testing AI moves...")
    for i in range(3):
        current_player = engine.get_current_player()
        if current_player in engine.ai_players:
            print(f"Move {i+1}: Current player {current_player} is AI, making move...")

            # Make AI move
            def ai_callback(move):
                if move:
                    print(f"  AI chose move: {move}")
                    if engine.make_move(move):
                        print(f"  Move successful, new state: {engine.get_game_state()}")
                        current_player = engine.get_current_player()
                        print(f"  Next player: {current_player}")
                    else:
                        print("  Move failed!")
                else:
                    print("  AI returned no move")

            engine.make_ai_move(current_player, ai_callback)

            # Wait a moment for AI to think
            import time
            time.sleep(0.5)
        else:
            print(f"Move {i+1}: Current player {current_player} is not AI")
            break

    # Test 6: Game info
    print("\n6. Final game info...")
    info = engine.get_game_info()
    print(f"Game state: {info['game_state']}")
    print(f"Move count: {info['move_count']}")
    print(f"Current player: {info['current_player']}")
    print(f"AI players: {info['ai_players']}")

    print("\n=== Test completed successfully! ===")
    return True

if __name__ == "__main__":
    try:
        success = test_ai_vs_ai()
        if success:
            print("\n[SUCCESS] AI vs AI functionality is working correctly!")
            sys.exit(0)
        else:
            print("\n[ERROR] AI vs AI functionality has issues!")
            sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)