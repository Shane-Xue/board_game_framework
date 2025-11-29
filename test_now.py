#!/usr/bin/env python3
"""
Simple working test
"""

import sys
import os
from pathlib import Path

# Fix import paths
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

def main():
    print("GPU AI Test")
    print("=" * 30)

    # Test basic imports
    try:
        import torch
        print(f"PyTorch: {torch.__version__}")
        print(f"CUDA Available: {torch.cuda.is_available()}")

        if torch.cuda.is_available():
            print(f"CUDA Devices: {torch.cuda.device_count()}")
            for i in range(torch.cuda.device_count()):
                props = torch.cuda.get_device_properties(i)
                print(f"  GPU {i}: {props.name}")
                print(f"  Memory: {props.total_memory / 1e9:.1f} GB")
    except ImportError:
        print("PyTorch not available")
        print("Install with: pip install torch")
        return

    # Test game modules
    try:
        from games.gomoku_game import GomokuGame
        from core.game_engine import GameEngine
        from core.game_base import Player
        from ai.minimax_ai import MinimaxAI
        print("Game modules: OK")
    except ImportError as e:
        print(f"Game modules error: {e}")
        return

    # Test neural network AI
    try:
        from ai.neural_network_ai import NeuralNetworkAI
        print("Neural Network AI: OK")

        if torch.cuda.is_available():
            print("Testing with GPU...")
            neural_ai = NeuralNetworkAI(
                player=Player.PLAYER2,
                device='cuda',
                name="GPU_Neural_AI"
            )
        else:
            print("Testing with CPU...")
            neural_ai = NeuralNetworkAI(
                player=Player.PLAYER2,
                device='cpu',
                name="CPU_Neural_AI"
            )

        # Test making moves
        game = GomokuGame()
        engine = GameEngine(game)

        minimax_ai = MinimaxAI(Player.PLAYER1, depth=2, name="Minimax_AI")

        engine.register_ai(Player.PLAYER1, minimax_ai)
        engine.register_ai(Player.PLAYER2, neural_ai)

        print("\nPlaying test game...")
        move_count = 0

        while not engine.is_game_over() and move_count < 20:
            current_player = engine.get_current_player()
            ai = minimax_ai if current_player == Player.PLAYER1 else neural_ai

            print(f"\nMove {move_count + 1}: {current_player.name} ({ai.name})")

            move = ai.get_move(game)
            if move and engine.make_move(move):
                if hasattr(move, 'position'):
                    print(f"  Selected: ({move.position.row}, {move.position.col})")
                else:
                    print(f"  Selected: {move}")
                move_count += 1
            else:
                print("  Invalid move!")
                break

        final_state = engine.get_game_state()
        print(f"\nGame completed in {move_count} moves")
        print(f"Result: {final_state.name}")

        if final_state.name == 'PLAYER1_WIN':
            print("Winner: Minimax AI")
        elif final_state.name == 'PLAYER2_WIN':
            print("Winner: Neural Network AI!")
        else:
            print("Result: Draw")

        # Show AI statistics
        minimax_stats = minimax_ai.get_stats()
        neural_stats = neural_ai.get_stats()

        print(f"\nMinimax Stats: {minimax_stats}")
        print(f"Neural Stats: {neural_stats}")

    except ImportError as e:
        print(f"Neural Network AI error: {e}")
    except Exception as e:
        print(f"Test error: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 30)
    print("TEST SUMMARY")
    print("=" * 30)

    if torch.cuda.is_available():
        print("GPU acceleration: AVAILABLE")
        print("To start training:")
        print("  python ai/gpu_selfplay_trainer.py")
    else:
        print("GPU acceleration: NOT AVAILABLE")
        print("Using CPU fallback")
        print("Install CUDA for GPU acceleration")

    print("\nTo play games:")
    print("  python main_working.py")
    print("  In AI Settings, choose 'Neural Network'")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nTest interrupted")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)