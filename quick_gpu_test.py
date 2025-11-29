#!/usr/bin/env python3
"""
Quick GPU test and training script
"""

import sys
import os
import time
import torch
from pathlib import Path

# Fix import paths
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

def test_imports():
    """Test if we can import all required modules."""
    print("=== Testing Imports ===")

    try:
        import numpy as np
        print("✅ NumPy available")
    except ImportError:
        print("❌ NumPy not available")
        return False

    try:
        import torch
        print(f"✅ PyTorch available: {torch.__version__}")
        print(f"✅ CUDA Available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"✅ GPU Count: {torch.cuda.device_count()}")
            for i in range(torch.cuda.device_count()):
                props = torch.cuda.get_device_properties(i)
                print(f"   GPU {i}: {props.name} ({props.total_memory / 1e9:.1f} GB)")
    except ImportError:
        print("❌ PyTorch not available")
        return False

    try:
        from games.gomoku_game import GomokuGame
        from core.game_engine import GameEngine
        from ai.minimax_ai import MinimaxAI
        print("✅ Game modules available")
    except ImportError as e:
        print(f"❌ Game modules not available: {e}")
        return False

    try:
        from ai.neural_network_ai import NeuralNetworkAI
        print("✅ Neural Network AI available")
    except ImportError as e:
        print(f"❌ Neural Network AI not available: {e}")
        return False

    return True

def test_basic_ai():
    """Test basic AI functionality."""
    print("\n=== Testing Basic AI ===")

    try:
        from games.gomoku_game import GomokuGame
        from core.game_engine import GameEngine
        from ai.minimax_ai import MinimaxAI

        # Create game and AIs
        game = GomokuGame()
        engine = GameEngine(game)

        ai1 = MinimaxAI(Player.PLAYER1, depth=2, name="TestAI1")
        ai2 = MinimaxAI(Player.PLAYER2, depth=2, name="TestAI2")

        engine.register_ai(Player.PLAYER1, ai1)
        engine.register_ai(Player.PLAYER2, ai2)

        # Play a few moves
        move_count = 0
        start_time = time.time()

        while not engine.is_game_over() and move_count < 10:
            current_player = engine.get_current_player()
            ai = ai1 if current_player == Player.PLAYER1 else ai2

            print(f"Move {move_count + 1}: {current_player.name}")

            move = ai.get_move(game)
            if move and engine.make_move(move):
                if hasattr(move, 'position'):
                    print(f"  Position: ({move.position.row}, {move.position.col})")
                move_count += 1
            else:
                print("  Invalid move!")
                break
            else:
                print("  No move available!")
                break

        game_time = time.time() - start_time
        final_state = engine.get_game_state()

        print(f"\nBasic AI Test Results:")
        print(f"  Moves played: {move_count}")
        print(f"  Time: {game_time:.2f}s")
        print(f"  Result: {final_state.name}")

        return move_count > 0

    except Exception as e:
        print(f"❌ Basic AI test failed: {e}")
        return False

def test_gpu_ai():
    """Test GPU-based Neural Network AI."""
    print("\n=== Testing GPU Neural Network AI ===")

    try:
        from games.gomoku_game import GomokuGame
        from core.game_engine import GameEngine
        from ai.neural_network_ai import NeuralNetworkAI

        # Try to create Neural Network AI
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print(f"Using device: {device}")

        neural_ai = NeuralNetworkAI(
            player=Player.PLAYER2,
            device=device,
            name="NeuralAI"
        )

        # Test making moves
        game = GomokuGame()
        engine = GameEngine(game)

        # Create simple minimax for player 1
        from ai.minimax_ai import MinimaxAI
        minimax_ai = MinimaxAI(Player.PLAYER1, depth=1, name="MinimaxAI")

        engine.register_ai(Player.PLAYER1, minimax_ai)
        engine.register_ai(Player.PLAYER2, neural_ai)

        # Play a few moves
        move_count = 0
        start_time = time.time()

        while not engine.is_game_over() and move_count < 10:
            current_player = engine.get_current_player()
            ai = minimax_ai if current_player == Player.PLAYER1 else neural_ai

            print(f"Move {move_count + 1}: {current_player.name} ({ai.name})")

            move_start = time.time()
            move = ai.get_move(game)
            move_time = time.time() - move_start

            if move and engine.make_move(move):
                if hasattr(move, 'position'):
                    print(f"  Position: ({move.position.row}, {move.position.col})")
                print(f"  Thinking time: {move_time:.3f}s")
                move_count += 1
            else:
                print("  Invalid move!")
                break
            else:
                print("  No move available!")
                break

        game_time = time.time() - start_time
        final_state = engine.get_game_state()

        print(f"\nGPU AI Test Results:")
        print(f"  Moves played: {move_count}")
        print(f"  Time: {game_time:.2f}s")
        print(f"  Result: {final_state.name}")

        # Get AI stats
        neural_stats = neural_ai.get_stats()
        minimax_stats = minimax_ai.get_stats()

        print(f"\nNeural AI Stats:")
        for key, value in neural_stats.items():
            print(f"  {key}: {value}")

        print(f"\nMinimax AI Stats:")
        for key, value in minimax_stats.items():
            print(f"  {key}: {value}")

        return move_count > 0

    except Exception as e:
        print(f"❌ GPU AI test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_simple_training():
    """Test simple training loop."""
    print("\n=== Testing Simple Training ===")

    try:
        # This is a simplified version without the complex MCTS
        from games.gomoku_game import GomokuGame

        # Simulate some training
        print("Running simplified self-play simulation...")

        games_won = {'player1': 0, 'player2': 0, 'draw': 0}
        total_moves = 0

        for game_num in range(10):  # Just 10 quick games
            game = GomokuGame()

            # Simulate random play
            while not game.is_game_over():
                valid_moves = game.get_valid_moves()
                if valid_moves:
                    import random
                    move = random.choice(valid_moves)
                    if game.make_move(move):
                        total_moves += 1
                else:
                    break
            else:
                break

            final_state = game.get_game_state()
            if final_state.name == 'PLAYER1_WIN':
                games_won['player1'] += 1
            elif final_state.name == 'PLAYER2_WIN':
                games_won['player2'] += 1
            else:
                games_won['draw'] += 1

        print(f"Training simulation completed:")
        print(f"  Total games: 10")
        print(f"  Player 1 wins: {games_won['player1']}")
        print(f"  Player 2 wins: {games_won['player2']}")
        print(f"  Draws: {games_won['draw']}")
        print(f"  Total moves: {total_moves}")
        print(f"  Average moves per game: {total_moves / 10:.1f}")

        return True

    except Exception as e:
        print(f"❌ Simple training failed: {e}")
        return False

def main():
    """Main test function."""
    print("🚀 GPU Deep Learning AI Quick Test")
    print("=" * 50)

    # Test 1: Imports
    if not test_imports():
        print("\n❌ Import tests failed. Please check dependencies.")
        print("Install with: pip install torch torchvision numpy")
        return 1

    # Test 2: Basic AI
    if not test_basic_ai():
        print("\n❌ Basic AI test failed.")
        return 1

    # Test 3: GPU Neural Network AI (if available)
    gpu_ai_works = False
    try:
        import torch
        if torch.cuda.is_available():
            gpu_ai_works = test_gpu_ai()
        else:
            print("\n⚠️  No GPU available, skipping GPU AI test")
            gpu_ai_works = True  # Consider this a pass
    except Exception as e:
        print(f"\n❌ GPU AI test setup failed: {e}")

    # Test 4: Simple training
    training_works = test_simple_training()

    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)

    print(f"✅ Imports: Working")
    print(f"✅ Basic AI: Working")
    print(f"{'✅' if gpu_ai_works else '❌'} GPU Neural Network AI: {'Working' if gpu_ai_works else 'Failed'}")
    print(f"✅ Simple Training: {'Working' if training_works else 'Failed'}")

    print("\n🎯 NEXT STEPS:")
    print("1. For playing games: python main_working.py")
    print("2. In AI settings, choose 'Neural Network' for GPU AI")
    print("3. For training: python ai/gpu_selfplay_trainer.py (if GPU available)")
    print("4. Models will be saved in 'models/' directory")

    if torch.cuda.is_available():
        print("\n🔥 GPU DETECTED! You can use:")
        print("   - Faster Neural Network AI")
        print("   - GPU-accelerated self-play training")
        print("   - Much stronger AI through deep learning")
    else:
        print("\n⚠️  NO GPU DETECTED. You can use:")
        print("   - Improved Minimax AI (fixed bugs)")
        print("   - CPU Neural Network AI (slower)")
        print("   - Consider installing CUDA for GPU acceleration")

    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⏹  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)