#!/usr/bin/env python3
"""
Simple console launcher to demonstrate the colored Amazon's Game board.
"""

import sys
import os

def main():
    """Start the Amazon's Game in console mode with colored output."""
    print("Amazon's Game - Colored Console Version")
    print("=" * 50)

    try:
        # Import the colored Amazon's Game
        sys.path.append(os.path.join(os.path.dirname(__file__), 'games'))
        from games.amazon_game import AmazonGame
        from core.game_base import Player, GameState

        # Create game
        print("Creating Amazon's Game...")
        game = AmazonGame(board_size=(10, 10))

        print("\n" + "="*50)
        print("Initial Board Position")
        print("="*50)
        print(game.get_encoding_safe_board_string(colored=True))

        # Make a sample move to demonstrate the game
        print("\n" + "="*50)
        print("Making a sample move...")
        print("="*50)

        # Get available moves
        moves = game.get_valid_moves()
        if moves:
            # Make the first available move
            sample_move = moves[0]
            print(f"Move: {game.current_player.name} moves amazon from {sample_move.amazon_from} to {sample_move.amazon_to}")
            if sample_move.arrow_shot:
                print(f"Arrow shot to: {sample_move.arrow_shot}")

            if game.make_move(sample_move):
                print("Move successful!")
                print("\n" + "="*50)
                print("Board After Move")
                print("="*50)
                print(game.get_encoding_safe_board_string(colored=True))
            else:
                print("Move failed!")
        else:
            print("No moves available!")

        # Show a few more moves to demonstrate gameplay
        print("\n" + "="*50)
        print("Playing a few more moves automatically...")
        print("="*50)

        for i in range(5):  # Try more moves
            if game.game_state != GameState.ONGOING:  # Game is over
                print(f"\nGame is over! Final state: {game.game_state.name}")
                break

            moves = game.get_valid_moves()
            print(f"\nMove {i+2}: {game.current_player.name} - Available moves: {len(moves)}")

            if len(moves) == 0:
                print(f"DEBUG: No moves available for {game.current_player.name}")
                print(f"DEBUG: Game state: {game.game_state}")
                print(f"DEBUG: Board size: {game.board_size}")
                break

            if moves:
                import random
                random_move = random.choice(moves)
                print(f"DEBUG: Selected move: {random_move}")
                print(f"DEBUG: Amazon from {random_move.amazon_from} to {random_move.amazon_to}")
                if random_move.arrow_shot:
                    print(f"DEBUG: Arrow shot to {random_move.arrow_shot}")

                if game.make_move(random_move):
                    print(f"+ Move successful!")
                    print(game.get_encoding_safe_board_string(colored=True))
                else:
                    print(f"- Move failed!")
                    print(f"DEBUG: is_valid_move result: {game.is_valid_move(random_move)}")
                    break
            else:
                print(f"DEBUG: moves list is empty but len(moves) > 0???")
                break

        # Final game state
        print("\n" + "="*50)
        print("Final Game State")
        print("="*50)
        print(f"Game Status: {game.game_state.name}")
        print(f"Total Moves: {len(game.move_history)}")
        print(f"Current Player: {game.current_player.name}")

        # Show the final board
        print("\nFinal Board:")
        print(game.get_encoding_safe_board_string(colored=True))

    except ImportError as e:
        print(f"Failed to import game modules: {e}")
        print("Make sure you're running this from the board_game_framework directory")
        sys.exit(1)
    except Exception as e:
        print(f"Error running game: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()