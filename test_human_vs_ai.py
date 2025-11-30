#!/usr/bin/env python3
"""
Test script to verify Human vs AI functionality
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from core.game_factory import GameFactory
from core.game_engine import GameEngine
from ai.ai_config import create_ai
from core.game_base import Player

def test_human_vs_ai():
    """Test Human vs AI game functionality."""
    print("=== Testing Human vs AI Functionality ===")

    # Test 1: Check available AI types
    print("\n1. Checking available AI types...")
    from ai.ai_config import get_available_ai_types
    ai_types = get_available_ai_types()
    print(f"Available AI types: {ai_types}")

    if 'Random' not in ai_types:
        print("ERROR: Random AI not available")
        return False

    # Test 2: Create a game
    print("\n2. Creating game...")
    game_class = GameFactory._games.get('gomoku')
    if not game_class:
        print("ERROR: Gomoku game not available")
        return False

    game = game_class((9, 9))
    engine = GameEngine(game)
    print(f"Game created: {game_class.__name__}")

    # Test 3: Register AI only for Player 2 (Human vs AI)
    print("\n3. Registering players (Player 1: Human, Player 2: AI)...")

    # Player 1 - No AI (Human)
    print("Player 1: Human (no AI registered)")

    # Player 2 - Random AI
    p2_ai = create_ai('Random', Player.PLAYER2)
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

    # Test 5: Make some moves
    print("\n5. Testing game flow...")

    # Player 1 (Human) makes a move
    valid_moves = engine.get_valid_moves()
    if valid_moves:
        human_move = valid_moves[0]  # First available move
        print(f"Human move: {human_move}")
        if engine.make_move(human_move):
            print("Human move successful")
            current_player = engine.get_current_player()
            print(f"Next player: {current_player}")
        else:
            print("Human move failed")
            return False

    # Player 2 (AI) should make a move
    current_player = engine.get_current_player()
    if current_player == Player.PLAYER2:
        print("Player 2 (AI) turn - triggering AI move...")

        def ai_callback(move):
            if move:
                print(f"AI chose move: {move}")
                if engine.make_move(move):
                    print("AI move successful")
                    current_player = engine.get_current_player()
                    print(f"Next player: {current_player}")
                else:
                    print("AI move failed")
            else:
                print("AI returned no move")

        engine.make_ai_move(Player.PLAYER2, ai_callback)

        # Wait for AI to think
        import time
        time.sleep(0.5)

    # Test 6: Check game state after one round
    print("\n6. Game state after one round...")
    info = engine.get_game_info()
    print(f"Game state: {info['game_state']}")
    print(f"Move count: {info['move_count']}")
    print(f"Current player: {info['current_player']}")
    print(f"AI players: {info['ai_players']}")

    # Test 7: Verify player type detection
    print("\n7. Testing player type detection...")
    current_player = engine.get_current_player()
    is_ai = current_player in engine.ai_players
    print(f"Current player {current_player} is AI: {is_ai}")

    if current_player == Player.PLAYER1 and is_ai:
        print("ERROR: Player 1 should be human!")
        return False

    if current_player == Player.PLAYER2 and not is_ai:
        print("ERROR: Player 2 should be AI!")
        return False

    print("\n=== Human vs AI Test completed successfully! ===")
    return True

def test_ai_vs_human():
    """Test AI vs Human game functionality."""
    print("\n=== Testing AI vs Human Functionality ===")

    # Create a game
    game_class = GameFactory._games.get('gomoku')
    game = game_class((9, 9))
    engine = GameEngine(game)

    # Register AI only for Player 1 (AI vs Human)
    print("Registering players (Player 1: AI, Player 2: Human)...")

    # Player 1 - Minimax AI
    p1_ai = create_ai('Minimax', Player.PLAYER1, depth=2)
    if p1_ai:
        engine.register_ai(Player.PLAYER1, p1_ai)
        print(f"Player 1 AI registered: {p1_ai.name}")

    # Player 2 - No AI (Human)
    print("Player 2: Human (no AI registered)")

    # Check initial state
    current_player = engine.get_current_player()
    print(f"Current player: {current_player}")

    # Player 1 (AI) should make first move
    if current_player == Player.PLAYER1:
        print("Player 1 (AI) turn - triggering AI move...")

        def ai_callback(move):
            if move:
                print(f"AI chose move: {move}")
                if engine.make_move(move):
                    print("AI move successful")
                else:
                    print("AI move failed")
            else:
                print("AI returned no move")

        engine.make_ai_move(Player.PLAYER1, ai_callback)

        # Wait for AI to think
        import time
        time.sleep(1.0)

    # Check game state
    info = engine.get_game_info()
    print(f"After AI move - Current player: {info['current_player']}")
    print(f"Game state: {info['game_state']}")

    return True

if __name__ == "__main__":
    try:
        # Test Human vs AI
        success1 = test_human_vs_ai()

        # Test AI vs Human
        success2 = test_ai_vs_human()

        if success1 and success2:
            print("\n[SUCCESS] Human vs AI functionality is working correctly!")
            sys.exit(0)
        else:
            print("\n[ERROR] Human vs AI functionality has issues!")
            sys.exit(1)

    except Exception as e:
        print(f"\n[ERROR] Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)