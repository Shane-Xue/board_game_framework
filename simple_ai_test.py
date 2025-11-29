#!/usr/bin/env python3
"""
Simple test for GPU-based Deep Learning AI
"""

import sys
import time
import torch
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    from games.gomoku_game import GomokuGame
    from core.game_engine import GameEngine
    from ai.minimax_ai import MinimaxAI

    def test_gpu_availability():
        """Test GPU availability and capabilities."""
        print("=== GPU Availability Test ===")
        print(f"CUDA Available: {torch.cuda.is_available()}")

        if torch.cuda.is_available():
            print(f"CUDA Device Count: {torch.cuda.device_count()}")
            for i in range(torch.cuda.device_count()):
                props = torch.cuda.get_device_properties(i)
                print(f"GPU {i}: {props.name}")
                print(f"  Memory: {props.total_memory / 1e9:.1f} GB")
                print(f"  Compute Capability: {props.major}.{props.minor}")
                print(f"  Multiprocessors: {props.multi_processor_count}")
        return torch.cuda.is_available()

    def test_fixed_minimax():
        """Test the fixed Minimax AI."""
        print("\n=== Testing Fixed Minimax AI ===")

        # Create game
        game = GomokuGame()
        engine = GameEngine(game)

        # Create AI with higher depth for better play
        ai1 = MinimaxAI(Player.PLAYER1, depth=4, name="SmartMinimax1")
        ai2 = MinimaxAI(Player.PLAYER2, depth=4, name="SmartMinimax2")

        engine.register_ai(Player.PLAYER1, ai1)
        engine.register_ai(Player.PLAYER2, ai2)

        # Play game
        move_count = 0
        start_time = time.time()

        while not engine.is_game_over() and move_count < 50:
            current_player = engine.get_current_player()
            ai = ai1 if current_player == Player.PLAYER1 else ai2

            print(f"\nMove {move_count + 1}: {current_player.name}")

            move_start = time.time()
            move = ai.get_move(game)
            move_time = time.time() - move_start

            if move:
                if hasattr(move, 'position'):
                    print(f"  Selected: ({move.position.row}, {move.position.col})")
                else:
                    print(f"  Selected: {move}")
                print(f"  Thinking time: {move_time:.2f}s")

                if engine.make_move(move):
                    move_count += 1
                    # Show current board state
                    print(game)
                else:
                    print("  Invalid move!")
                    break
            else:
                print("  No move available")
                break

        game_time = time.time() - start_time
        final_state = engine.get_game_state()

        print(f"\nGame completed in {move_count} moves, {game_time:.1f}s")
        if final_state == GameState.PLAYER1_WIN:
            print("Winner: Player 1 (SmartMinimax1)")
        elif final_state == GameState.PLAYER2_WIN:
            print("Winner: Player 2 (SmartMinimax2)")
        else:
            print("Game ended in draw")

        return move_count, game_time

    def test_neural_ai():
        """Test Neural Network AI (if PyTorch available)."""
        print("\n=== Testing Neural Network AI ===")

        try:
            from ai.neural_network_ai import NeuralNetworkAI

            # Create game
            game = GomokuGame()
            engine = GameEngine(game)

            # Create AIs
            minimax = MinimaxAI(Player.PLAYER1, depth=3, name="Minimax")

            # Try to create neural AI
            try:
                neural = NeuralNetworkAI(Player.PLAYER2, device='cuda', name="NeuralGPU")
                print("Neural Network AI initialized with CUDA!")
                neural_available = True
            except Exception as e:
                print(f"Neural AI with CUDA failed: {e}")
                neural = NeuralNetworkAI(Player.PLAYER2, device='cpu', name="NeuralCPU")
                neural_available = False
                print("Falling back to CPU Neural Network AI")

            engine.register_ai(Player.PLAYER1, minimax)
            engine.register_ai(Player.PLAYER2, neural)

            # Play game
            move_count = 0
            start_time = time.time()

            while not engine.is_game_over() and move_count < 50:
                current_player = engine.get_current_player()
                ai = minimax if current_player == Player.PLAYER1 else neural

                print(f"\nMove {move_count + 1}: {current_player.name} ({ai.name})")

                move_start = time.time()
                move = ai.get_move(game)
                move_time = time.time() - move_start

                if move:
                    if hasattr(move, 'position'):
                        print(f"  Selected: ({move.position.row}, {move.position.col})")
                    else:
                        print(f"  Selected: {move}")
                    print(f"  Thinking time: {move_time:.2f}s")

                    if engine.make_move(move):
                        move_count += 1
                    else:
                        print("  Invalid move!")
                        break
                else:
                    print("  No move available")
                    break

            game_time = time.time() - start_time
            final_state = engine.get_game_state()

            print(f"\nGame completed in {move_count} moves, {game_time:.1f}s")
            if final_state == GameState.PLAYER1_WIN:
                print("Winner: Player 1 (Minimax)")
            elif final_state == GameState.PLAYER2_WIN:
                if neural_available:
                    print("Winner: Player 2 (Neural Network GPU)!")
                else:
                    print("Winner: Player 2 (Neural Network CPU)!")
            else:
                print("Game ended in draw")

            # Show AI statistics
            minimax_stats = minimax.get_stats()
            neural_stats = neural.get_stats()

            print(f"\nMinimax AI Stats:")
            print(f"  Nodes searched: {minimax_stats.get('nodes_searched', 0)}")
            print(f"  Search time: {minimax_stats.get('search_time', 0):.2f}s")

            print(f"\nNeural Network AI Stats:")
            print(f"  Total predictions: {neural_stats.get('total_predictions', 0)}")
            print(f"  Avg prediction time: {neural_stats.get('avg_prediction_time', 0):.3f}s")
            print(f"  Device: {neural_stats.get('device', 'unknown')}")
            print(f"  Model parameters: {neural_stats.get('model_parameters', 0)}")

            return True

        except ImportError as e:
            print(f"Neural Network AI not available: {e}")
            print("Install PyTorch: pip install torch torchvision")
            return False
        except Exception as e:
            print(f"Error testing Neural AI: {e}")
            return False

    def main():
        """Main test function."""
        print("GPU Deep Learning AI Test Suite")
        print("=" * 50)

        # Test 1: GPU Availability
        gpu_available = test_gpu_availability()

        # Test 2: Fixed Minimax AI
        minimax_moves, minimax_time = test_fixed_minimax()

        # Test 3: Neural Network AI
        neural_works = test_neural_ai()

        # Summary
        print("\n" + "=" * 50)
        print("TEST SUMMARY")
        print("=" * 50)

        print(f"GPU Available: {'YES' if gpu_available else 'NO'}")
        print(f"Minimax AI: {'WORKING' if minimax_moves > 0 else 'FAILED'}")
        print(f"Neural Network AI: {'WORKING' if neural_works else 'FAILED'}")

        if minimax_moves > 0:
            print(f"Minimax game length: {minimax_moves} moves")
            print(f"Minimax avg time per move: {minimax_time/minimax_moves:.2f}s")

        print("\nRECOMMENDATIONS:")
        if gpu_available:
            print("1. GPU acceleration is available - use Neural Network AI")
            print("2. Run: python ai/gpu_selfplay_trainer.py for training")
            print("3. Models will be saved in 'models/' directory")
        else:
            print("1. No GPU available - using CPU fallback")
            print("2. Minimax AI works with improved evaluation")
            print("3. Consider installing CUDA-compatible PyTorch")

        if neural_works:
            print("4. Neural Network AI is ready for self-play training")
            print("5. Enable 'AI Mode -> Neural Network' in GUI")
        else:
            print("4. Stick with Minimax AI for now")
            print("5. Check PyTorch installation")

except ImportError as e:
    print(f"Import error: {e}")
    print("Please ensure all dependencies are installed:")
    print("pip install torch torchvision numpy")
    sys.exit(1)
except Exception as e:
    print(f"Unexpected error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)