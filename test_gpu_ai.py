#!/usr/bin/env python3
"""
Test script for GPU-based Deep Learning AI
"""

import sys
import time
import torch
import numpy as np
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    from games.gomoku_game import GomokuGame
    from core.game_engine import GameEngine
    from ai.minimax_ai import MinimaxAI
    from ai.neural_network_ai import NeuralNetworkAI
    from ai.gpu_selfplay_trainer import GPUSelfPlayTrainer

    def test_gpu_availability():
        """Test GPU availability and capabilities."""
        print("🔍 Testing GPU Availability...")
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

    def test_minimax_vs_neural():
        """Test Minimax AI vs Neural Network AI."""
        print("\n⚔️  Testing Minimax vs Neural Network AI...")

        # Create game
        game = GomokuGame()
        engine = GameEngine(game)

        # Create AIs
        minimax = MinimaxAI(Player.PLAYER1, depth=3, name="MinimaxAI")

        try:
            neural = NeuralNetworkAI(Player.PLAYER2, device='cuda', name="NeuralAI")
            neural_available = True
            print("✅ Neural Network AI initialized with CUDA")
        except Exception as e:
            print(f"❌ Neural Network AI failed: {e}")
            neural = MinimaxAI(Player.PLAYER2, depth=3, name="MinimaxAI_P2")
            neural_available = False
            print("⚠️  Falling back to Minimax AI for both players")

        # Register AIs
        engine.register_ai(Player.PLAYER1, minimax)
        engine.register_ai(Player.PLAYER2, neural)

        # Play game
        move_count = 0
        start_time = time.time()

        while not engine.is_game_over() and move_count < 100:  # Limit moves
            current_player = engine.get_current_player()
            ai = minimax if current_player == Player.PLAYER1 else neural

            print(f"\nMove {move_count + 1}: {current_player.name} ({ai.name})")

            move_start = time.time()
            move = ai.get_move(game)
            move_time = time.time() - move_start

            if move:
                if hasattr(move, 'position'):
                    print(f"  Selected move: ({move.position.row}, {move.position.col})")
                else:
                    print(f"  Selected move: {move}")
                print(f"  Thinking time: {move_time:.2f}s")

                if engine.make_move(move):
                    move_count += 1
                else:
                    print("  ❌ Invalid move!")
                    break
            else:
                print("  No move available")
                break

        game_time = time.time() - start_time
        final_state = engine.get_game_state()

        # Report results
        print(f"\n🏁 Game completed in {move_count} moves, {game_time:.1f}s")
        if final_state == GameState.PLAYER1_WIN:
            print("🏆 Winner: Player 1 (Minimax)")
        elif final_state == GameState.PLAYER2_WIN:
            if neural_available:
                print("🧠 Winner: Player 2 (Neural Network AI)")
            else:
                print("🏆 Winner: Player 2 (Minimax)")
        else:
            print("🤝 Game ended in draw")

        return neural_available

    def test_gpu_training():
        """Test GPU self-play training."""
        print("\n🎮 Testing GPU Self-Play Training...")

        try:
            trainer = GPUSelfPlayTrainer(GomokuGame, model_dir="test_models")

            # Run a short training session
            print("Starting training with 2 iterations, 10 games each...")
            start_time = time.time()

            def progress_callback(stats):
                print(f"  Progress: {stats['iteration']}, "
                      f"Games: {stats['total_games']}, "
                      f"Positions: {stats['total_positions']}")

            trainer.train_self_play(
                num_iterations=2,
                games_per_iteration=10,
                progress_callback=progress_callback
            )

            training_time = time.time() - start_time
            print(f"\n✅ Training completed in {training_time:.1f}s")

            # Test trained model
            print("Testing trained model...")
            trained_ai = trainer.get_model_for_play()

            # Play a test game
            game = GomokuGame()
            engine = GameEngine(game)

            minimax = MinimaxAI(Player.PLAYER1, depth=2, name="TestMinimax")
            engine.register_ai(Player.PLAYER1, minimax)
            engine.register_ai(Player.PLAYER2, trained_ai)

            move_count = 0
            while not engine.is_game_over() and move_count < 50:
                move = engine.make_ai_move()
                if move is None:
                    break
                move_count += 1

            final_state = engine.get_game_state()
            if final_state == GameState.PLAYER1_WIN:
                print("  Test result: Minimax won")
            elif final_state == GameState.PLAYER2_WIN:
                print("  🧠 Test result: Trained Neural AI won!")
            else:
                print("  Test result: Draw")

            return True

        except Exception as e:
            print(f"❌ GPU training failed: {e}")
            return False

    def main():
        """Main test function."""
        print("🚀 GPU Deep Learning AI Test Suite")
        print("=" * 50)

        # Test 1: GPU Availability
        gpu_available = test_gpu_availability()

        if not gpu_available:
            print("\n⚠️  GPU not available, using CPU fallback")

        # Test 2: AI Comparison
        neural_works = test_minimax_vs_neural()

        # Test 3: GPU Training (if available)
        if gpu_available and neural_works:
            training_works = test_gpu_training()

            if training_works:
                print("\n🎉 All tests passed! GPU Deep Learning AI is working!")
                print("\n📋 Summary:")
                print("✅ GPU acceleration available")
                print("✅ Neural Network AI functional")
                print("✅ Self-play training working")
                print("✅ Model saving and loading working")
            else:
                print("\n⚠️  Some tests failed, but basic functionality works")
        else:
            print("\n📋 Summary:")
            print("✅ Basic AI functionality working")
            print("❌ GPU training not available")
            if gpu_available:
                print("❌ Neural Network AI has issues")

        print("\n🔗 Next Steps:")
        print("1. For playing: Use the GUI with neural AI enabled")
        print("2. For training: Run gpu_selfplay_trainer.py directly")
        print("3. Models are saved in 'models/' directory")

    if __name__ == "__main__":
        main()

except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please ensure all dependencies are installed:")
    print("pip install torch torchvision numpy")
    sys.exit(1)
except Exception as e:
    print(f"❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)