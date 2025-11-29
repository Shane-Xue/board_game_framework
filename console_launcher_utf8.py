#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UTF-8 enabled console launcher for Amazon's Game with colored output.
This script ensures UTF-8 encoding is used regardless of system settings.
"""

import sys
import os
import locale

# Force UTF-8 output on Windows
if sys.platform == "win32":
    try:
        # For Windows 10/11
        os.system('chcp 65001 >nul 2>&1')
    except:
        pass

# Set encoding for stdout/stderr
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

def main():
    """Start the Amazon's Game in console mode with UTF-8 support."""
    print("Amazon's Game - UTF-8 Colored Console Version")
    print("=" * 50)

    try:
        # Import the colored Amazon's Game
        sys.path.append(os.path.join(os.path.dirname(__file__), 'games'))
        from games.amazon_game import AmazonGame
        from core.game_base import Player

        # Create game
        print("Creating Amazon's Game...")
        game = AmazonGame(board_size=(8, 8))  # Smaller board for better console visibility

        print("\n" + "="*50)
        print("Initial Board Position")
        print("="*50)
        print(game.get_colored_board_string())

        # Test some basic moves
        print("\n" + "="*50)
        print("Testing Game Logic...")
        print("="*50)

        # Make a few moves manually to test
        moves = game.get_valid_moves()
        print(f"Player {game.current_player.name} has {len(moves)} available moves")

        if moves:
            # Try the first move
            move1 = moves[0]
            print(f"\nMove 1: {game.current_player.name}")
            print(f"  Amazon: {move1.amazon_from} → {move1.amazon_to}")
            if move1.arrow_shot:
                print(f"  Arrow: → {move1.arrow_shot}")

            success1 = game.make_move(move1)
            print(f"  Result: {'✓ Success' if success1 else '✗ Failed'}")

            if success1:
                # Show board after first move
                print("\n" + "="*30)
                print("After First Move")
                print("="*30)
                print(game.get_colored_board_string())

                # Try second move
                moves2 = game.get_valid_moves()
                print(f"\nPlayer {game.current_player.name} has {len(moves2)} available moves")

                if moves2:
                    move2 = moves2[0]
                    print(f"\nMove 2: {game.current_player.name}")
                    print(f"  Amazon: {move2.amazon_from} → {move2.amazon_to}")
                    if move2.arrow_shot:
                        print(f"  Arrow: → {move2.arrow_shot}")

                    success2 = game.make_move(move2)
                    print(f"  Result: {'✓ Success' if success2 else '✗ Failed'}")

                    if success2:
                        print("\n" + "="*30)
                        print("After Second Move")
                        print("="*30)
                        print(game.get_colored_board_string())
                    else:
                        print("  Second move validation failed!")
                        print(f"  is_valid_move: {game.is_valid_move(move2)}")
                else:
                    print("  No moves available for second player!")
            else:
                print("  First move failed!")
                print(f"  is_valid_move: {game.is_valid_move(move1)}")
        else:
            print("No moves available at start!")

        # Final game state
        print("\n" + "="*50)
        print("Final Game State")
        print("="*50)
        print(f"Game Status: {game.game_state.name}")
        print(f"Total Moves: {len(game.move_history)}")
        print(f"Current Player: {game.current_player.name}")

        # Show final board
        print("\nFinal Board:")
        print(game.get_colored_board_string())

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