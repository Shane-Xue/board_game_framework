"""
Amazon's Game implementation.
Amazon's Game is a two-player strategy game where players move "queens" and shoot arrows to block squares.
"""

from typing import List, Tuple, Optional, Set, Any
from copy import deepcopy
import numpy as np
import sys
import locale

from core.game_base import GameBase, Player, Move, Position, GameState

# ANSI color codes for colored console output
class Colors:
    RESET = '\033[0m'
    BOLD = '\033[1m'

    # Basic colors
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'

    # Background colors
    BG_BLACK = '\033[40m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'
    BG_WHITE = '\033[47m'

    # Bright colors
    BRIGHT_BLACK = '\033[90m'
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'
    BRIGHT_MAGENTA = '\033[95m'
    BRIGHT_CYAN = '\033[96m'
    BRIGHT_WHITE = '\033[97m'


class AmazonMove(Move):
    """Represents a move in Amazon's Game (move + arrow shoot)."""

    def __init__(self, player: Player, amazon_from: Position, amazon_to: Position, arrow_shot: Optional[Position] = None):
        if arrow_shot:
            super().__init__(player, (amazon_from, amazon_to, arrow_shot))
        else:
            super().__init__(player, (amazon_from, amazon_to))

        self.amazon_from = amazon_from
        self.amazon_to = amazon_to
        self.arrow_shot = arrow_shot

    def __repr__(self) -> str:
        if self.arrow_shot:
            return f"AmazonMove({self.player}, {self.amazon_from}→{self.amazon_to}, arrow→{self.arrow_shot})"
        else:
            return f"AmazonMove({self.player}, {self.amazon_from}→{self.amazon_to})"


class AmazonGame(GameBase):
    """
    Amazon's Game implementation.

    Rules:
    - Each player has 4 amazons (queens) that move like chess queens
    - On each turn: move one amazon, then shoot an arrow to block a square
    - Amazons cannot move through or land on blocked squares or arrows
    - The last player to make a valid move wins
    """

    DEFAULT_BOARD_SIZE = (10, 10)  # Standard Amazon's Game is played on 10x10

    # Square types
    EMPTY = 0
    AMAZON1 = 1
    AMAZON2 = 2
    ARROW = 3

    def __init__(self, board_size: Tuple[int, int] = (10, 10)):
        super().__init__(board_size)
        self._initialize_amazons()
        self._moves_cache: dict = {}

    def _initialize_board(self) -> np.ndarray:
        """Initialize the Amazon's Game board."""
        return np.zeros(self.board_size, dtype=int)

    def _initialize_amazons(self):
        """Place amazons in their starting positions."""
        # Clear board first
        self._board.fill(self.EMPTY)

        # Standard starting positions for 10x10 board
        if self.board_size == (10, 10):
            # Player 1 amazons (top)
            player1_positions = [(0, 3), (0, 6), (2, 0), (2, 9)]
            # Player 2 amazons (bottom)
            player2_positions = [(7, 0), (7, 9), (9, 3), (9, 6)]
        else:
            # Generic starting positions for other board sizes
            rows, cols = self.board_size
            player1_positions = [
                (0, cols // 3),
                (0, 2 * cols // 3),
                (1, 0),
                (1, cols - 1)
            ]
            player2_positions = [
                (rows - 2, 0),
                (rows - 2, cols - 1),
                (rows - 1, cols // 3),
                (rows - 1, 2 * cols // 3)
            ]

        # Place Player 1 amazons
        for row, col in player1_positions:
            if 0 <= row < self.board_size[0] and 0 <= col < self.board_size[1]:
                self._board[row, col] = self.AMAZON1

        # Place Player 2 amazons
        for row, col in player2_positions:
            if 0 <= row < self.board_size[0] and 0 <= col < self.board_size[1]:
                self._board[row, col] = self.AMAZON2

    def get_valid_moves(self, player: Player = None) -> List[AmazonMove]:
        """Get all valid moves for the given player."""
        if player is None:
            player = self.current_player

        # Check cache first
        cache_key = (player, tuple(self._board.tobytes()), self.current_player)
        if cache_key in self._moves_cache:
            return self._moves_cache[cache_key]

        moves = []

        # Get all amazons for the current player
        amazon_type = self.AMAZON1 if player == Player.PLAYER1 else self.AMAZON2
        amazon_positions = self._find_amazons(amazon_type)

        # For each amazon, find all possible moves
        for amazon_pos in amazon_positions:
            # Get all squares the amazon can move to
            reachable_squares = self._get_queen_moves(amazon_pos)

            for target_pos in reachable_squares:
                # For each target position, find all squares the amazon can shoot to
                arrow_targets = self._get_queen_moves(target_pos, exclude_position=amazon_pos)

                for arrow_pos in arrow_targets:
                    move = AmazonMove(player, amazon_pos, target_pos, arrow_pos)
                    moves.append(move)

        # Cache the results
        self._moves_cache[cache_key] = moves
        return moves

    def make_move(self, move: Move) -> bool:
        """Make a move on the board."""
        if not isinstance(move, AmazonMove):
            return False

        if not self.is_valid_move(move):
            return False

        # Clear cache since board will change
        self._moves_cache.clear()

        # Move amazon
        amazon_type = self.AMAZON1 if move.player == Player.PLAYER1 else self.AMAZON2
        self._board[move.amazon_from.row, move.amazon_from.col] = self.EMPTY
        self._board[move.amazon_to.row, move.amazon_to.col] = amazon_type

        # Place arrow
        if move.arrow_shot:
            self._board[move.arrow_shot.row, move.arrow_shot.col] = self.ARROW

        # Add to move history
        self.move_history.append(move)

        # Check for game over
        self._update_game_state()

        # Switch player
        self.switch_player()

        return True

    def undo_move(self, move: Move) -> bool:
        """Undo a move."""
        if not isinstance(move, AmazonMove):
            return False

        # Clear cache
        self._moves_cache.clear()

        # Remove arrow
        if move.arrow_shot:
            self._board[move.arrow_shot.row, move.arrow_shot.col] = self.EMPTY

        # Move amazon back
        amazon_type = self.AMAZON1 if move.player == Player.PLAYER1 else self.AMAZON2
        self._board[move.amazon_to.row, move.amazon_to.col] = self.EMPTY
        self._board[move.amazon_from.row, move.amazon_from.col] = amazon_type

        # Remove from move history
        if self.move_history:
            self.move_history.pop()

        # Reset game state to ongoing
        self.game_state = GameState.ONGOING

        # Switch player back
        self.switch_player()

        return True

    def is_valid_move(self, move: Move) -> bool:
        """Check if a move is valid."""
        if not isinstance(move, AmazonMove):
            return False

        if move.player != self.current_player:
            return False

        # Check if amazon position is correct
        amazon_type = self.AMAZON1 if move.player == Player.PLAYER1 else self.AMAZON2
        if self._board[move.amazon_from.row, move.amazon_from.col] != amazon_type:
            return False

        # Check if amazon move is valid
        if move.amazon_to not in self._get_queen_moves(move.amazon_from):
            return False

        # Check if arrow shot is valid
        if move.arrow_shot and move.arrow_shot not in self._get_queen_moves(move.amazon_to, exclude_position=move.amazon_from):
            return False

        return True

    def evaluate_position(self, player: Player) -> float:
        """Evaluate the current position for the given player."""
        if self.is_game_over():
            if self.game_state == GameState.PLAYER1_WIN:
                return 1000.0 if player == Player.PLAYER1 else -1000.0
            elif self.game_state == GameState.PLAYER2_WIN:
                return 1000.0 if player == Player.PLAYER2 else -1000.0
            else:  # Draw
                return 0.0

        # Mobility evaluation: count valid moves
        current_moves = len(self.get_valid_moves(player))
        opponent_moves = len(self.get_valid_moves(player.opposite()))

        mobility_score = (current_moves - opponent_moves) / max(current_moves + opponent_moves, 1)

        # Territory control: count accessible squares
        player_territory = self._count_accessible_territory(player)
        opponent_territory = self._count_accessible_territory(player.opposite())
        territory_score = (player_territory - opponent_territory) / (self.board_size[0] * self.board_size[1])

        # Amazon positioning: prefer central positions
        amazon_positions = self._find_amazons(
            self.AMAZON1 if player == Player.PLAYER1 else self.AMAZON2
        )
        center_row, center_col = self.board_size[0] / 2, self.board_size[1] / 2
        positioning_score = 0

        for pos in amazon_positions:
            # Distance from center (normalized)
            dist_from_center = abs(pos.row - center_row) + abs(pos.col - center_col)
            max_dist = center_row + center_col
            positioning_score += 1.0 - (dist_from_center / max_dist)

        positioning_score /= max(len(amazon_positions), 1)

        # Combine scores with weights
        total_score = (
            mobility_score * 0.4 +
            territory_score * 0.4 +
            positioning_score * 0.2
        )

        return total_score * 100  # Scale to be more significant

    def get_game_state(self) -> GameState:
        """Get the current game state."""
        if self.game_state != GameState.ONGOING:
            return self.game_state

        # Check if current player has any valid moves
        current_moves = self.get_valid_moves()
        if not current_moves:
            # Current player cannot move, so opponent wins
            if self.current_player == Player.PLAYER1:
                return GameState.PLAYER2_WIN
            else:
                return GameState.PLAYER1_WIN

        return GameState.ONGOING

    def copy(self) -> 'AmazonGame':
        """Create a deep copy of the game."""
        new_game = AmazonGame(self.board_size)
        new_game._board = self._board.copy()
        new_game.current_player = self.current_player
        new_game.game_state = self.game_state
        new_game.move_history = self.move_history.copy()
        return new_game

    def get_board_representation(self) -> np.ndarray:
        """Get a representation of the board for display purposes."""
        return self._board.copy()

    def _find_amazons(self, amazon_type: int) -> List[Position]:
        """Find all positions of the specified amazon type."""
        positions = np.where(self._board == amazon_type)
        return [Position(row, col) for row, col in zip(positions[0], positions[1])]

    def _get_queen_moves(self, position: Position, exclude_position: Optional[Position] = None) -> List[Position]:
        """Get all squares a queen can move to from the given position."""
        moves = []

        # Directions: horizontal, vertical, diagonal
        directions = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),          (0, 1),
            (1, -1),  (1, 0), (1, 1)
        ]

        for dr, dc in directions:
            row, col = position.row + dr, position.col + dc

            # Keep moving in this direction until blocked
            while (0 <= row < self.board_size[0] and
                   0 <= col < self.board_size[1] and
                   self._board[row, col] == self.EMPTY):
                new_pos = Position(row, col)
                if exclude_position is None or new_pos != exclude_position:
                    moves.append(new_pos)
                row += dr
                col += dc

        return moves

    def _count_accessible_territory(self, player: Player) -> int:
        """Count squares accessible to the given player's amazons."""
        amazon_type = self.AMAZON1 if player == Player.PLAYER1 else self.AMAZON2
        amazon_positions = self._find_amazons(amazon_type)

        accessible_squares = set()

        for amazon_pos in amazon_positions:
            reachable = self._get_queen_moves(amazon_pos)
            accessible_squares.update((pos.row, pos.col) for pos in reachable)

        return len(accessible_squares)

    def _update_game_state(self):
        """Update the game state based on current position."""
        self.game_state = self.get_game_state()

    def get_amazon_positions(self, player: Player) -> List[Position]:
        """Get positions of all amazons for the given player."""
        amazon_type = self.AMAZON1 if player == Player.PLAYER1 else self.AMAZON2
        return self._find_amazons(amazon_type)

    def get_last_move(self) -> Optional[AmazonMove]:
        """Get the last move made."""
        if self.move_history:
            return self.move_history[-1]
        return None

    def reset(self):
        """Reset the game to initial state."""
        super().reset()
        self._initialize_amazons()
        self._moves_cache.clear()

    def __str__(self) -> str:
        """String representation of the board."""
        return self.get_board_string(colored=False)

    def get_colored_board_string(self) -> str:
        """Get a colored string representation of the board."""
        return self.get_beautiful_board_string()

    def get_beautiful_board_string(self) -> str:
        """Get a beautifully formatted colored string representation of the board."""
        # Unicode chess pieces for elegant display
        symbols = {
            self.EMPTY: f"{Colors.CYAN}·{Colors.RESET}",
            self.AMAZON1: f"{Colors.BRIGHT_WHITE}{Colors.BOLD}♕{Colors.RESET}",  # White queen
            self.AMAZON2: f"{Colors.BRIGHT_BLACK}{Colors.BOLD}♛{Colors.RESET}",  # Black queen
            self.ARROW: f"{Colors.RED}{Colors.BOLD}✕{Colors.RESET}"  # Arrow
        }

        # Chess-style coordinates
        coord_labels = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

        # Build beautiful bordered board
        board_str = f"{Colors.BOLD}   ╔" + "═══" * (self.board_size[1] - 1) + "╗{Colors.RESET}\n"

        for row in range(self.board_size[0]):
            # Add row separator (except before first row)
            if row > 0:
                board_str += f"{Colors.BOLD}   ╠" + "═══" * (self.board_size[1] - 1) + "╣{Colors.RESET}\n"

            # Add row with content
            board_str += f"{Colors.BOLD} ║{Colors.RESET}"

            for col in range(self.board_size[1]):
                cell = self._board[row, col]
                symbol = symbols[cell]

                # Checkerboard background
                if (row + col) % 2 == 0:
                    board_str += f"{Colors.BG_WHITE}{symbol}{Colors.RESET}"
                else:
                    board_str += f"{Colors.BG_BLACK}{symbol}{Colors.RESET}"

                # Add column separator (except after last column)
                if col < self.board_size[1] - 1:
                    board_str += f"{Colors.BRIGHT_BLACK}│{Colors.RESET}"

            board_str += f"{Colors.BOLD} ║{Colors.RESET}\n"

        # Add bottom border
        board_str += f"{Colors.BOLD}   ╚" + "═══" * (self.board_size[1] - 1) + "╝{Colors.RESET}\n"

        # Add game state info
        board_str += f"\n{Colors.BOLD}Game Status:{Colors.RESET} "
        if self.game_state == GameState.ONGOING:
            current_player_name = "White" if self.current_player == Player.PLAYER1 else "Black"
            current_color = Colors.BRIGHT_WHITE if self.current_player == Player.PLAYER1 else Colors.BRIGHT_BLACK
            board_str += f"{Colors.GREEN}In Progress{Colors.RESET} - {current_color}{current_player_name}{Colors.RESET}'s turn"
        elif self.game_state == GameState.PLAYER1_WIN:
            board_str += f"{Colors.BRIGHT_WHITE}White Wins!{Colors.RESET}"
        elif self.game_state == GameState.PLAYER2_WIN:
            board_str += f"{Colors.BRIGHT_BLACK}Black Wins!{Colors.RESET}"
        else:
            board_str += f"{Colors.YELLOW}Draw{Colors.RESET}"

        # Add move count
        board_str += f"\n{Colors.BOLD}Moves:{Colors.RESET} {len(self.move_history)}"

        return board_str

    def get_encoding_safe_board_string(self, colored: bool = False) -> str:
        """Get a board string that's safe for the current console encoding."""
        try:
            # Test if we can use UTF-8 symbols
            if colored:
                test_symbols = "♕♛✕"
                test_symbols.encode(sys.stdout.encoding)
            else:
                test_symbols = "WBX"
                test_symbols.encode(sys.stdout.encoding)

            # If encoding test passes, use normal method
            return self.get_board_string(colored=colored)
        except (UnicodeEncodeError, AttributeError):
            # Fallback to ASCII-only version
            return self.get_ascii_board_string(colored=colored)

    def get_ascii_board_string(self, colored: bool = False) -> str:
        """Get an ASCII-only string representation of the board."""
        if colored:
            symbols = {
                self.EMPTY: f"{Colors.CYAN}.{Colors.RESET}",
                self.AMAZON1: f"{Colors.BRIGHT_WHITE}{Colors.BOLD}W{Colors.RESET}",  # White queen
                self.AMAZON2: f"{Colors.BRIGHT_BLACK}{Colors.BOLD}B{Colors.RESET}",  # Black queen
                self.ARROW: f"{Colors.RED}{Colors.BOLD}X{Colors.RESET}"  # Arrow
            }
            # Header with coordinates
            header = f"    {Colors.BOLD}"
            for col in range(self.board_size[1]):
                header += f"{col:2}"
            header += f"{Colors.RESET}\n"

            # Chess-style coordinates (A, B, C...)
            coord_labels = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            row_labels = [coord_labels[i] for i in range(self.board_size[0])]
        else:
            symbols = {
                self.EMPTY: '.',
                self.AMAZON1: 'W',  # White
                self.AMAZON2: 'B',  # Black
                self.ARROW: 'X'
            }
            # Header with coordinates
            header = "   "
            for col in range(self.board_size[1]):
                header += f"{col:2}"
            header += "\n"

            # Numeric row labels
            row_labels = [str(i) for i in range(self.board_size[0])]

        board_str = header

        for row in range(self.board_size[0]):
            if colored:
                # Row label with alternating background for readability
                if row % 2 == 0:
                    row_header = f"{Colors.BOLD}{row_labels[row]} {Colors.RESET} "
                else:
                    row_header = f"{Colors.BOLD}{Colors.BG_BLACK}{row_labels[row]} {Colors.RESET} "
            else:
                row_header = f"{row_labels[row]}: "

            board_str += row_header

            for col in range(self.board_size[1]):
                cell = self._board[row, col]
                symbol = symbols[cell]

                if colored:
                    # Add checkerboard pattern with colors
                    if (row + col) % 2 == 0:
                        board_str += f"{Colors.BG_WHITE}{symbol}{Colors.RESET} "
                    else:
                        board_str += f"{Colors.BG_BLACK}{symbol}{Colors.RESET} "
                else:
                    board_str += symbol + " "

            board_str += "\n"

        # Add game state info if colored
        if colored:
            board_str += f"\n{Colors.BOLD}Game Status:{Colors.RESET} "
            if self.game_state == GameState.ONGOING:
                current_player_name = "White" if self.current_player == Player.PLAYER1 else "Black"
                current_color = Colors.BRIGHT_WHITE if self.current_player == Player.PLAYER1 else Colors.BRIGHT_BLACK
                board_str += f"{Colors.GREEN}In Progress{Colors.RESET} - {current_color}{current_player_name}{Colors.RESET}'s turn"
            elif self.game_state == GameState.PLAYER1_WIN:
                board_str += f"{Colors.BRIGHT_WHITE}White Wins!{Colors.RESET}"
            elif self.game_state == GameState.PLAYER2_WIN:
                board_str += f"{Colors.BRIGHT_BLACK}Black Wins!{Colors.RESET}"
            else:
                board_str += f"{Colors.YELLOW}Draw{Colors.RESET}"

            # Add move count
            board_str += f"\n{Colors.BOLD}Moves:{Colors.RESET} {len(self.move_history)}"

        return board_str

    def get_board_string(self, colored: bool = False) -> str:
        """Get a string representation of the board with optional colors."""
        # Symbols for each piece type
        if colored:
            symbols = {
                self.EMPTY: f"{Colors.CYAN}·{Colors.RESET}",
                self.AMAZON1: f"{Colors.BRIGHT_WHITE}{Colors.BOLD}♕{Colors.RESET}",  # White queen
                self.AMAZON2: f"{Colors.BRIGHT_BLACK}{Colors.BOLD}♛{Colors.RESET}",  # Black queen
                self.ARROW: f"{Colors.RED}{Colors.BOLD}✕{Colors.RESET}"  # Arrow
            }
            # Beautiful header with box drawing
            header = f"{Colors.BOLD}   ╔" + "═══" * (self.board_size[1] - 1) + "╗{Colors.RESET}\n"
            header += f"{Colors.BOLD}   ║"
            for col in range(self.board_size[1]):
                header += f"{col:2}"
            header += f" ║{Colors.RESET}\n"
            header += f"{Colors.BOLD}   ╠" + "═══" * (self.board_size[1] - 1) + "╣{Colors.RESET}\n"

            # Chess-style coordinates (A, B, C...)
            coord_labels = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            row_labels = [coord_labels[i] for i in range(self.board_size[0])]
        else:
            symbols = {
                self.EMPTY: '.',
                self.AMAZON1: 'W',  # White
                self.AMAZON2: 'B',  # Black
                self.ARROW: 'X'
            }
            # Header with coordinates
            header = "   "
            for col in range(self.board_size[1]):
                header += f"{col:2}"
            header += "\n"

            # Numeric row labels
            row_labels = [str(i) for i in range(self.board_size[0])]

        board_str = header

        for row in range(self.board_size[0]):
            if colored:
                # Row label with alternating background for readability
                if row % 2 == 0:
                    row_header = f"{Colors.BOLD}{row_labels[row]} {Colors.RESET} "
                else:
                    row_header = f"{Colors.BOLD}{Colors.BG_BLACK}{row_labels[row]} {Colors.RESET} "
            else:
                row_header = f"{row_labels[row]}: "

            board_str += row_header

            for col in range(self.board_size[1]):
                cell = self._board[row, col]
                symbol = symbols[cell]

                if colored:
                    # Add checkerboard pattern with colors
                    if (row + col) % 2 == 0:
                        board_str += f"{Colors.BG_WHITE}{symbol}{Colors.RESET} "
                    else:
                        board_str += f"{Colors.BG_BLACK}{symbol}{Colors.RESET} "
                else:
                    board_str += symbol + " "

            board_str += "\n"

        # Add game state info if colored
        if colored:
            board_str += f"\n{Colors.BOLD}Game Status:{Colors.RESET} "
            if self.game_state == GameState.ONGOING:
                current_player_name = "White" if self.current_player == Player.PLAYER1 else "Black"
                current_color = Colors.BRIGHT_WHITE if self.current_player == Player.PLAYER1 else Colors.BRIGHT_BLACK
                board_str += f"{Colors.GREEN}In Progress{Colors.RESET} - {current_color}{current_player_name}{Colors.RESET}'s turn"
            elif self.game_state == GameState.PLAYER1_WIN:
                board_str += f"{Colors.BRIGHT_WHITE}White Wins!{Colors.RESET}"
            elif self.game_state == GameState.PLAYER2_WIN:
                board_str += f"{Colors.BRIGHT_BLACK}Black Wins!{Colors.RESET}"
            else:
                board_str += f"{Colors.YELLOW}Draw{Colors.RESET}"

            # Add move count
            board_str += f"\n{Colors.BOLD}Moves:{Colors.RESET} {len(self.move_history)}"

        return board_str