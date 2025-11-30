"""
Chinese Chess (中国象棋) implementation.
中国象棋是中国的传统棋类，类似于国际象棋但有独特的规则。

Rules:
- 10x9的棋盘
- 每方16个棋子
- 包括：将/帅、士、象、马、车、炮、兵/卒
- 楚河将棋盘分成两部分
- 目标是将死对方的将/帅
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


class ChineseChessPiece:
    """Represents a Chinese Chess piece with its type and owner."""

    # Piece types
    EMPTY = 0

    # Player 1 pieces (红方 - Red)
    GENERAL1 = 1    # 帅/将
    ADVISOR1 = 2   # 士
    ELEPHANT1 = 3  # 象
    HORSE1 = 4     # 马
    CHARIOT1 = 5   # 车
    CANNON1 = 6    # 炮
    SOLDIER1 = 7   # 兵/卒

    # Player 2 pieces (黑方 - Black)
    GENERAL2 = 8    # 将
    ADVISOR2 = 9   # 士
    ELEPHANT2 = 10 # 象
    HORSE2 = 11    # 马
    CHARIOT2 = 12  # 车
    CANNON2 = 13   # 炮
    SOLDIER2 = 14   # 卒/兵

    # Colors for pieces
    RED_PIECES = [GENERAL1, ADVISOR1, ELEPHANT1, HORSE1, CHARIOT1, CANNON1, SOLDIER1]
    BLACK_PIECES = [GENERAL2, ADVISOR2, ELEPHANT2, HORSE2, CHARIOT2, CANNON2, SOLDIER2]

    @staticmethod
    def get_piece_char(piece_type: int) -> str:
        """Get the Chinese character representation of a piece."""
        piece_chars = {
            ChineseChessPiece.EMPTY: '　',  # Full-width space for empty

            # Red pieces (红方)
            ChineseChessPiece.GENERAL1: '帥',  # Red General/King
            ChineseChessPiece.ADVISOR1: '仕',  # Red Advisor
            ChineseChessPiece.ELEPHANT1: '相',  # Red Elephant
            ChineseChessPiece.HORSE1: '馬',  # Red Horse
            ChineseChessPiece.CHARIOT1: '車',  # Red Chariot/Rook
            ChineseChessPiece.CANNON1: '炮',  # Red Cannon
            ChineseChessPiece.SOLDIER1: '兵',  # Red Soldier

            # Black pieces (黑方)
            ChineseChessPiece.GENERAL2: '將',  # Black General/King
            ChineseChessPiece.ADVISOR2: '士',  # Black Advisor
            ChineseChessPiece.ELEPHANT2: '象',  # Black Elephant
            ChineseChessPiece.HORSE2: '馬',  # Black Horse
            ChineseChessPiece.CHARIOT2: '車',  # Black Chariot/Rook
            ChineseChessPiece.CANNON2: '砲',  # Black Cannon
            ChineseChessPiece.SOLDIER2: '卒',  # Black Soldier
        }
        return piece_chars.get(piece_type, '?')

    @staticmethod
    def get_piece_owner(piece_type: int) -> Optional[int]:
        """Get the owner of a piece (1 or 2), or None for empty."""
        if piece_type == ChineseChessPiece.EMPTY:
            return None
        elif piece_type in ChineseChessPiece.RED_PIECES:
            return 1
        elif piece_type in ChineseChessPiece.BLACK_PIECES:
            return 2
        return None

    @staticmethod
    def is_general(piece_type: int) -> bool:
        """Check if a piece is a general."""
        return piece_type in [ChineseChessPiece.GENERAL1, ChineseChessPiece.GENERAL2]

    @staticmethod
    def is_advisor(piece_type: int) -> bool:
        """Check if a piece is an advisor."""
        return piece_type in [ChineseChessPiece.ADVISOR1, ChineseChessPiece.ADVISOR2]

    @staticmethod
    def is_elephant(piece_type: int) -> bool:
        """Check if a piece is an elephant."""
        return piece_type in [ChineseChessPiece.ELEPHANT1, ChineseChessPiece.ELEPHANT2]

    @staticmethod
    def is_horse(piece_type: int) -> bool:
        """Check if a piece is a horse."""
        return piece_type in [ChineseChessPiece.HORSE1, ChineseChessPiece.HORSE2]

    @staticmethod
    def is_chariot(piece_type: int) -> bool:
        """Check if a piece is a chariot."""
        return piece_type in [ChineseChessPiece.CHARIOT1, ChineseChessPiece.CHARIOT2]

    @staticmethod
    def is_cannon(piece_type: int) -> bool:
        """Check if a piece is a cannon."""
        return piece_type in [ChineseChessPiece.CANNON1, ChineseChessPiece.CANNON2]

    @staticmethod
    def is_soldier(piece_type: int) -> bool:
        """Check if a piece is a soldier."""
        return piece_type in [ChineseChessPiece.SOLDIER1, ChineseChessPiece.SOLDIER2]

    @staticmethod
    def is_red_piece(piece_type: int) -> bool:
        """Check if a piece belongs to red player."""
        return piece_type in ChineseChessPiece.RED_PIECES

    @staticmethod
    def is_black_piece(piece_type: int) -> bool:
        """Check if a piece belongs to black player."""
        return piece_type in ChineseChessPiece.BLACK_PIECES


class ChineseChessMove(Move):
    """Represents a move in Chinese Chess."""

    def __init__(self, player: Player, from_pos: Position, to_pos: Position):
        super().__init__(player, (from_pos, to_pos))

    def __repr__(self) -> str:
        return f"ChineseChessMove({self.player}, {self.from_pos}→{self.to_pos})"

    @property
    def from_pos(self) -> Position:
        return self.data[0]

    @property
    def to_pos(self) -> Position:
        return self.data[1]


class ChineseChessGame(GameBase):
    """
    Chinese Chess (中国象棋) implementation.

    Rules:
    - 10x9 board
    - Each player has 16 pieces
    - River (河) divides the board
    - Palace (九宫) for generals and advisors
    - Pieces have specific movement rules
    - Goal is to checkmate the opponent's general
    """

    DEFAULT_BOARD_SIZE = (10, 9)

    def __init__(self, board_size: Tuple[int, int] = (10, 9)):
        super().__init__(board_size)
        self._initialize_chinese_chess_board()
        self.game_state = GameState.ONGOING

    def _initialize_board(self) -> np.ndarray:
        """Initialize the Chinese Chess board."""
        return np.full(self.board_size, ChineseChessPiece.EMPTY, dtype=int)

    def _initialize_chinese_chess_board(self):
        """Set up the initial Chinese Chess position."""
        self._board.fill(ChineseChessPiece.EMPTY)

        # Player 1 (Red - bottom)
        # Bottom rank (rank 9)
        self._board[9][0] = ChineseChessPiece.CHARIOT1   # 車
        self._board[9][1] = ChineseChessPiece.HORSE1     # 馬
        self._board[9][2] = ChineseChessPiece.ELEPHANT1 # 相
        self._board[9][3] = ChineseChessPiece.ADVISOR1   # 仕
        self._board[9][4] = ChineseChessPiece.GENERAL1   # 帥
        self._board[9][5] = ChineseChessPiece.ADVISOR1   # 仕
        self._board[9][6] = ChineseChessPiece.ELEPHANT1 # 象
        self._board[9][7] = ChineseChessPiece.HORSE1     # 馬
        self._board[9][8] = ChineseChessPiece.CHARIOT1   # 車

        # Pawn rank (rank 6)
        for col in range(9):
            self._board[6][col] = ChineseChessPiece.SOLDIER1   # 兵

        # Player 2 (Black - top)
        # Top rank (rank 0)
        self._board[0][0] = ChineseChessPiece.CHARIOT2   # 車
        self._board[0][1] = ChineseChessPiece.HORSE2     # 馬
        self._board[0][2] = ChineseChessPiece.ELEPHANT2 # 象
        self._board[0][3] = ChineseChessPiece.ADVISOR2   # 士
        self._board[0][4] = ChineseChessPiece.GENERAL2   # 將
        self._board[0][5] = ChineseChessPiece.ADVISOR2   # 士
        self._board[0][6] = ChineseChessPiece.ELEPHANT2 # 象
        self._board[0][7] = ChineseChessPiece.HORSE2     # 馬
        self._board[0][8] = ChineseChessPiece.CHARIOT2   # 車

        # Cannon positions (rank 2)
        self._board[2][1] = ChineseChessPiece.CANNON1   # 炮
        self._board[2][7] = ChineseChessPiece.CANNON1   # 炮

        # Soldier rank (rank 3)
        for col in range(9):
            self._board[3][col] = ChineseChessPiece.SOLDIER2   # 卒

    def get_valid_moves(self, player: Player = None) -> List[ChineseChessMove]:
        """Get all valid moves for the given player."""
        if player is None:
            player = self.current_player

        moves = []

        # Get all possible moves for each piece on the board
        for row in range(self.board_size[0]):
            for col in range(self.board_size[1]):
                piece = self._board[row, col]
                owner = ChineseChessPiece.get_piece_owner(piece)
                if piece != ChineseChessPiece.EMPTY and ((owner == 1 and player == Player.PLAYER1) or (owner == 2 and player == Player.PLAYER2)):
                    pos = Position(row, col)
                    piece_moves = self._get_piece_moves(pos, piece)
                    moves.extend(piece_moves)

        return moves

    def _get_piece_moves(self, pos: Position, piece: int) -> List[ChineseChessMove]:
        """Get all valid moves for a specific piece."""
        moves = []
        owner = ChineseChessPiece.get_piece_owner(piece)
        if (owner == 1 and self.current_player != Player.PLAYER1) or (owner == 2 and self.current_player != Player.PLAYER2):
            return moves

        # Convert owner integer to Player enum
        player_enum = Player.PLAYER1 if owner == 1 else Player.PLAYER2
        row, col = pos.row, pos.col

        # Define movement patterns for each piece type
        if ChineseChessPiece.is_general(piece):  # General/King
            # General moves one point in any direction within palace
            palace_moves = self._get_palace_moves(pos, owner)
            moves.extend([ChineseChessMove(player_enum, pos, move_pos) for move_pos in palace_moves])

        elif ChineseChessPiece.is_advisor(piece):  # Advisor
            # Advisor moves one point diagonally within palace
            palace_moves = self._get_palace_moves(pos, owner)
            moves.extend([ChineseChessMove(player_enum, pos, move_pos) for move_pos in palace_moves])

        elif ChineseChessPiece.is_elephant(piece):  # Elephant
            # Elephant moves exactly 2 points diagonally, cannot cross river
            directions = [(-2, -2), (-2, 2), (2, -2), (2, 2)]
            for dr, dc in directions:
                new_row, new_col = row + dr, col + dc
                if self._is_valid_position(new_row, new_col) and self._can_elephant_cross_river(pos, new_row):
                    target = self._board[new_row, new_col]
                    if target == ChineseChessPiece.EMPTY or ChineseChessPiece.get_piece_owner(target) != owner:
                        moves.append(ChineseChessMove(player_enum, pos, Position(new_row, new_col)))

        elif ChineseChessPiece.is_horse(piece):  # Horse
            # Horse moves in an L-shape: 2 straight then 1 diagonal
            horse_moves = [
                (-2, -1), (-2, 1), (-1, -2), (-1, 2),
                (1, -2), (1, 2), (2, -1), (2, 1)
            ]
            for dr, dc in horse_moves:
                # Check if path is blocked
                if dr == -2 or dr == 2:  # Vertical movement first
                    block_row = row + (1 if dr == -2 else -1)
                    if not self._is_valid_position(block_row, col) or self._board[block_row, col] != ChineseChessPiece.EMPTY:
                        continue
                else:  # Horizontal movement first
                    block_col = col + (1 if dc == -1 else -1)
                    if not self._is_valid_position(row, block_col) or self._board[row, block_col] != ChineseChessPiece.EMPTY:
                        continue

                new_row, new_col = row + dr, col + dc
                if self._is_valid_position(new_row, new_col):
                    target = self._board[new_row, new_col]
                    if target == ChineseChessPiece.EMPTY or ChineseChessPiece.get_piece_owner(target) != owner:
                        moves.append(ChineseChessMove(player_enum, pos, Position(new_row, new_col)))

        elif ChineseChessPiece.is_chariot(piece):  # Chariot/Rook
            # Chariot moves horizontally or vertically until blocked
            moves.extend(self._get_sliding_moves(pos, [(-1, 0), (1, 0), (0, -1), (0, 1)], owner, player_enum))

        elif ChineseChessPiece.is_cannon(piece):  # Cannon
            # Cannon moves like chariot but can jump over exactly one piece to capture
            for direction in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                dr, dc = direction
                found_piece = False

                # Check squares in direction
                for distance in range(1, max(self.board_size[0], self.board_size[1])):
                    new_row, new_col = row + dr * distance, col + dc * distance
                    if not self._is_valid_position(new_row, new_col):
                        break

                    target = self._board[new_row, new_col]
                    if target == ChineseChessPiece.EMPTY:
                        if not found_piece:
                            moves.append(ChineseChessMove(player_enum, pos, Position(new_row, new_col)))
                    elif not found_piece:
                        # First piece encountered - cannon can jump over it
                        found_piece = True
                    elif found_piece:
                        # Can capture by jumping over
                        if ChineseChessPiece.get_piece_owner(target) != owner:
                            moves.append(ChineseChessMove(player_enum, pos, Position(new_row, new_col)))
                        break

        elif ChineseChessPiece.is_soldier(piece):  # Soldier/Pawn
            # Soldiers move forward, and after crossing river can move sideways
            if owner == Player.PLAYER1:  # Red - moves upward (decreasing row)
                # Forward move
                new_row, new_col = row - 1, col
                if self._is_valid_position(new_row, new_col):
                    target = self._board[new_row, new_col]
                    if target == ChineseChessPiece.EMPTY or ChineseChessPiece.get_piece_owner(target) != owner:
                        moves.append(ChineseChessMove(player_enum, pos, Position(new_row, new_col)))

                # After crossing river (row <= 4), can move sideways
                if row <= 4:
                    for dc in [-1, 1]:
                        new_row, new_col = row, col + dc
                        if self._is_valid_position(new_row, new_col):
                            target = self._board[new_row, new_col]
                            if target == ChineseChessPiece.EMPTY or ChineseChessPiece.get_piece_owner(target) != owner:
                                moves.append(ChineseChessMove(player_enum, pos, Position(new_row, new_col)))
            else:  # Black - moves downward (increasing row)
                # Forward move
                new_row, new_col = row + 1, col
                if self._is_valid_position(new_row, new_col):
                    target = self._board[new_row, new_col]
                    if target == ChineseChessPiece.EMPTY or ChineseChessPiece.get_piece_owner(target) != owner:
                        moves.append(ChineseChessMove(player_enum, pos, Position(new_row, new_col)))

                # After crossing river (row >= 5), can move sideways
                if row >= 5:
                    for dc in [-1, 1]:
                        new_row, new_col = row, col + dc
                        if self._is_valid_position(new_row, new_col):
                            target = self._board[new_row, new_col]
                            if target == ChineseChessPiece.EMPTY or ChineseChessPiece.get_piece_owner(target) != owner:
                                moves.append(ChineseChessMove(player_enum, pos, Position(new_row, new_col)))

        return moves

    def _get_palace_moves(self, pos: Position, owner: int) -> List[Position]:
        """Get valid moves within the palace (九宫) for generals and advisors."""
        moves = []
        row, col = pos.row, pos.col

        # Define palace boundaries
        if owner == Player.PLAYER1:  # Red - bottom palace
            palace_rows = [7, 8, 9]
            palace_cols = [3, 4, 5]
        else:  # Black - top palace
            palace_rows = [0, 1, 2]
            palace_cols = [3, 4, 5]

        # Check all adjacent squares within palace
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
        for dr, dc in directions:
            new_row, new_col = row + dr, col + dc
            if new_row in palace_rows and new_col in palace_cols:
                target = self._board[new_row, new_col]
                if target == ChineseChessPiece.EMPTY or ChineseChessPiece.get_piece_owner(target) != owner:
                    moves.append(Position(new_row, new_col))

        return moves

    def _can_elephant_cross_river(self, from_pos: Position, to_row: int) -> bool:
        """Check if elephant can move from from_pos to to_row (cannot cross river)."""
        # Elephants cannot cross the river
        river_boundary = 4.5  # Between ranks 4 and 5

        if ChineseChessPiece.is_red_piece(self._board[from_pos.row, from_pos.col]):
            # Red elephants start below river, cannot cross upward
            return from_pos.row >= river_boundary and to_row < river_boundary
        else:
            # Black elephants start above river, cannot cross downward
            return from_pos.row <= river_boundary and to_row > river_boundary

    def _get_sliding_moves(self, pos: Position, directions: List[Tuple[int, int]], owner: int, player_enum: Player) -> List[ChineseChessMove]:
        """Get sliding moves for pieces like chariot."""
        moves = []
        row, col = pos.row, pos.col

        for dr, dc in directions:
            for distance in range(1, max(self.board_size[0], self.board_size[1])):
                new_row, new_col = row + dr * distance, col + dc * distance
                if not self._is_valid_position(new_row, new_col):
                    break

                target = self._board[new_row, new_col]
                if target == ChineseChessPiece.EMPTY:
                    moves.append(ChineseChessMove(player_enum, pos, Position(new_row, new_col)))
                elif ChineseChessPiece.get_piece_owner(target) != owner:
                    moves.append(ChineseChessMove(player_enum, pos, Position(new_row, new_col)))
                    break
                else:
                    break

        return moves

    def _is_valid_position(self, row: int, col: int) -> bool:
        """Check if a position is valid on the board."""
        return 0 <= row < self.board_size[0] and 0 <= col < self.board_size[1]

    def make_move(self, move: ChineseChessMove) -> bool:
        """Make a move on the board."""
        if not self.is_valid_move(move):
            return False

        # Make the move
        piece = self._board[move.from_pos.row, move.from_pos.col]
        captured = self._board[move.to_pos.row, move.to_pos.col]

        # Move the piece
        self._board[move.from_pos.row, move.from_pos.col] = ChineseChessPiece.EMPTY
        self._board[move.to_pos.row, move.to_pos.col] = piece

        # Add to move history
        self.move_history.append(move)

        # Check for game over
        self._update_game_state()

        # Switch player
        self.switch_player()

        return True

    def undo_move(self, move: ChineseChessMove) -> bool:
        """Undo a move."""
        if not isinstance(move, ChineseChessMove):
            return False

        # Reset game state to ongoing (will be updated by switch_player)
        self.game_state = GameState.ONGOING

        # Switch player back
        self.switch_player()

        # Restore the piece
        self._board[move.to_pos.row, move.to_pos.col] = self._board[move.from_pos.row, move.from_pos.col]
        self._board[move.from_pos.row, move.from_pos.col] = ChineseChessPiece.EMPTY

        # Remove from move history
        if self.move_history:
            self.move_history.pop()

        return True

    def is_valid_move(self, move: ChineseChessMove) -> bool:
        """Check if a move is valid."""
        if not isinstance(move, ChineseChessMove):
            return False

        if move.player != self.current_player:
            return False

        # Check if from position has a piece belonging to current player
        piece = self._board[move.from_pos.row, move.from_pos.col]
        if piece == ChineseChessPiece.EMPTY or ChineseChessPiece.get_piece_owner(piece) != move.player:
            return False

        # Check if to position is valid and move is in valid moves
        if not self._is_valid_position(move.to_pos.row, move.to_pos.col):
            return False

        # Get valid moves for this piece and see if the target is included
        valid_moves = self._get_piece_moves(move.from_pos, piece)
        return any(m.to_pos == valid_move.to_pos for valid_move in valid_moves)

    def evaluate_position(self, player: Player) -> float:
        """Evaluate the current position for the given player."""
        if self.is_game_over():
            if self.game_state == GameState.PLAYER1_WIN:
                return 1000.0 if player == Player.PLAYER1 else -1000.0
            elif self.game_state == GameState.PLAYER2_WIN:
                return 1000.0 if player == Player.PLAYER2 else -1000.0
            else:  # Draw
                return 0.0

        # Material evaluation
        material_score = 0
        for row in range(self.board_size[0]):
            for col in range(self.board_size[1]):
                piece = self._board[row, col]
                if piece != ChineseChessPiece.EMPTY:
                    owner = ChineseChessPiece.get_piece_owner(piece)
                    piece_value = self._get_piece_value(piece)
                    if owner == player:
                        material_score += piece_value
                    else:
                        material_score -= piece_value

        # Position evaluation
        position_score = 0

        # General safety (important)
        general_safety = self._evaluate_general_safety(player)
        position_score += general_safety * 0.4

        # Control of center and key squares
        center_control = self._evaluate_center_control(player)
        position_score += center_control * 0.3

        # Mobility
        mobility = len(self.get_valid_moves(player))
        position_score += mobility * 0.3

        return material_score * 0.5 + position_score

    def _get_piece_value(self, piece: int) -> float:
        """Get material value for a piece."""
        # Standard Chinese Chess piece values
        if ChineseChessPiece.is_general(piece):
            return 1000.0
        elif ChineseChessPiece.is_chariot(piece):
            return 9.0
        elif ChineseChessPiece.is_cannon(piece):
            return 4.5
        elif ChineseChessPiece.is_horse(piece):
            return 4.0
        elif ChineseChessPiece.is_elephant(piece):
            return 2.0
        elif ChineseChessPiece.is_advisor(piece):
            return 2.0
        elif ChineseChessPiece.is_soldier(piece):
            return 1.0
        return 1.0

    def _evaluate_general_safety(self, player: Player) -> float:
        """Evaluate general safety."""
        # Find the general
        general_type = ChineseChessPiece.GENERAL1 if player == Player.PLAYER1 else ChineseChessPiece.GENERAL2
        general_pos = None

        for row in range(self.board_size[0]):
            for col in range(self.board_size[1]):
                if self._board[row, col] == general_type:
                    general_pos = Position(row, col)
                    break
            if general_pos:
                break

        if general_pos is None:
            return -100.0  # General captured

        # Count attackers near the general
        safety_score = 0
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                check_row, check_col = general_pos.row + dr, general_pos.col + dc
                if self._is_valid_position(check_row, check_col):
                    attacker = self._board[check_row, check_col]
                    if attacker != ChineseChessPiece.EMPTY and ChineseChessPiece.get_piece_owner(attacker) != player:
                        # Check if attacker can reach the general
                        if self._can_attack_general(Position(check_row, check_col), general_pos):
                            safety_score -= 50  # General under attack

        return safety_score

    def _can_attack_general(self, attacker_pos: Position, general_pos: Position) -> bool:
        """Check if a piece at attacker_pos can attack the general at general_pos."""
        attacker = self._board[attacker_pos.row, attacker_pos.col]
        if attacker == ChineseChessPiece.EMPTY:
            return False

        # Get all possible moves for the attacker
        possible_moves = self._get_piece_moves(attacker_pos, attacker)
        return any(move.to_pos == general_pos for move in possible_moves)

    def _evaluate_center_control(self, player: Player) -> float:
        """Evaluate control of important board areas."""
        center_score = 0

        # Central squares are more valuable
        center_squares = [(4, 4), (5, 4)]
        for row, col in center_squares:
            if self._is_valid_position(row, col):
                piece = self._board[row, col]
                if piece != ChineseChessPiece.EMPTY and ChineseChessPiece.get_piece_owner(piece) == player:
                    center_score += 1

        # River crossing control
        river_control = 0
        if player == Player.PLAYER1:  # Red
            # Red pieces crossing river is good
            for col in range(self.board_size[1]):
                if self._board[4, col] != ChineseChessPiece.EMPTY:  # Has pieces on river edge
                    if ChineseChessPiece.get_piece_owner(self._board[4, col]) == Player.PLAYER1:
                        river_control += 1
        else:  # Black
            for col in range(self.board_size[1]):
                if self._board[5, col] != ChineseChessPiece.EMPTY:  # Has pieces on river edge
                    if ChineseChessPiece.get_piece_owner(self._board[5, col]) == Player.PLAYER2:
                        river_control += 1

        return center_score + river_control * 0.5

    def get_game_state(self) -> GameState:
        """Get the current game state."""
        if self.game_state != GameState.ONGOING:
            return self.game_state

        # Check for checkmate (simplified - proper checkmate detection is complex)
        current_moves = self.get_valid_moves()
        if not current_moves:
            # Current player has no moves - checkmate or stalemate
            if self._is_in_check(self.current_player):
                if self.current_player == Player.PLAYER1:
                    return GameState.PLAYER2_WIN
                else:
                    return GameState.PLAYER1_WIN
            else:
                return GameState.DRAW

        return GameState.ONGOING

    def _is_in_check(self, player: Player) -> bool:
        """Check if the given player's general is in check (simplified)."""
        # Find the general
        general_type = ChineseChessPiece.GENERAL1 if player == Player.PLAYER1 else ChineseChessPiece.GENERAL2
        general_pos = None

        for row in range(self.board_size[0]):
            for col in range(self.board_size[1]):
                if self._board[row, col] == general_type:
                    general_pos = Position(row, col)
                    break
            if general_pos:
                break

        if general_pos is None:
            return False  # General captured

        # Check if any opponent piece can attack the general
        opponent = Player.PLAYER2 if player == Player.PLAYER1 else Player.PLAYER1
        for row in range(self.board_size[0]):
            for col in range(self.board_size[1]):
                piece = self._board[row, col]
                if piece != ChineseChessPiece.EMPTY and ChineseChessPiece.get_piece_owner(piece) == opponent:
                    pos = Position(row, col)
                    piece_moves = self._get_piece_moves(pos, piece)
                    for move in piece_moves:
                        if move.to_pos == general_pos:
                            return True

        return False

    def copy(self) -> 'ChineseChessGame':
        """Create a deep copy of the game."""
        new_game = ChineseChessGame(self.board_size)
        new_game._board = self._board.copy()
        new_game.current_player = self.current_player
        new_game.game_state = self.game_state
        new_game.move_history = self.move_history.copy()
        return new_game

    def get_board_representation(self) -> np.ndarray:
        """Get a representation of the board for display purposes."""
        return self._board.copy()

    def reset(self):
        """Reset the game to initial state."""
        super().reset()
        self._initialize_chinese_chess_board()

    def __str__(self) -> str:
        """String representation of the board."""
        return self.get_board_string(colored=False)

    def get_colored_board_string(self) -> str:
        """Get a colored string representation of the board."""
        return self.get_beautiful_board_string()

    def get_beautiful_board_string(self) -> str:
        """Get a beautifully formatted colored string representation of the board."""
        # Chinese characters for each piece type
        symbols = {
            ChineseChessPiece.EMPTY: f"{Colors.CYAN}　{Colors.RESET}",
            # Red pieces (红方)
            ChineseChessPiece.GENERAL1: f"{Colors.BRIGHT_RED}{Colors.BOLD}帥{Colors.RESET}",
            ChineseChessPiece.ADVISOR1: f"{Colors.BRIGHT_RED}{Colors.BOLD}仕{Colors.RESET}",
            ChineseChessPiece.ELEPHANT1: f"{Colors.BRIGHT_RED}{Colors.BOLD}相{Colors.RESET}",
            ChineseChessPiece.HORSE1: f"{Colors.BRIGHT_RED}{Colors.BOLD}馬{Colors.RESET}",
            ChineseChessPiece.CHARIOT1: f"{Colors.BRIGHT_RED}{Colors.BOLD}車{Colors.RESET}",
            ChineseChessPiece.CANNON1: f"{Colors.BRIGHT_RED}{Colors.BOLD}炮{Colors.RESET}",
            ChineseChessPiece.SOLDIER1: f"{Colors.BRIGHT_RED}{Colors.BOLD}兵{Colors.RESET}",
            # Black pieces (黑方)
            ChineseChessPiece.GENERAL2: f"{Colors.BRIGHT_BLACK}{Colors.BOLD}將{Colors.RESET}",
            ChineseChessPiece.ADVISOR2: f"{Colors.BRIGHT_BLACK}{Colors.BOLD}士{Colors.RESET}",
            ChineseChessPiece.ELEPHANT2: f"{Colors.BRIGHT_BLACK}{Colors.BOLD}象{Colors.RESET}",
            ChineseChessPiece.HORSE2: f"{Colors.BRIGHT_BLACK}{Colors.BOLD}馬{Colors.RESET}",
            ChineseChessPiece.CHARIOT2: f"{Colors.BRIGHT_BLACK}{Colors.BOLD}車{Colors.RESET}",
            ChineseChessPiece.CANNON2: f"{Colors.BRIGHT_BLACK}{Colors.BOLD}砲{Colors.RESET}",
            ChineseChessPiece.SOLDIER2: f"{Colors.BRIGHT_BLACK}{Colors.BOLD}卒{Colors.RESET}",
        }

        # Build beautiful bordered board
        board_str = f"{Colors.BOLD}   0 1 2 3 4 5 6 7 8{Colors.RESET}\n"
        board_str += f"{Colors.BOLD}  ┌" + "─" * 9 + "┐{Colors.RESET}\n"

        for row in range(self.board_size[0]):
            # Add row separator (except before first row)
            if row > 0:
                board_str += f"{Colors.BOLD}  ├" + "─" * 9 + "┤{Colors.RESET}\n"

            # Add row with content
            board_str += f"{Colors.BOLD}{9-row} │{Colors.RESET}"

            for col in range(self.board_size[1]):
                cell = self._board[row, col]
                symbol = symbols.get(cell, f"{Colors.RED}?{Colors.RESET}")

                # Add river background between ranks 4 and 5
                if row == 4 or row == 5:
                    board_str += f"{Colors.BG_BLUE}{symbol}{Colors.RESET} "
                else:
                    board_str += f"{symbol} "

            board_str += f"{Colors.BOLD}│{Colors.RESET}\n"

        # Add bottom border
        board_str += f"{Colors.BOLD}  └" + "─" * 9 + "┘{Colors.RESET}\n"

        # Add game state info
        board_str += f"\n{Colors.BOLD}Game Status:{Colors.RESET} "
        if self.game_state == GameState.ONGOING:
            current_player_name = "Red (红方)" if self.current_player == Player.PLAYER1 else "Black (黑方)"
            current_color = Colors.BRIGHT_RED if self.current_player == Player.PLAYER1 else Colors.BRIGHT_BLACK
            board_str += f"{Colors.GREEN}In Progress{Colors.RESET} - {current_color}{current_player_name}{Colors.RESET}'s turn"
        elif self.game_state == GameState.PLAYER1_WIN:
            board_str += f"{Colors.BRIGHT_RED}Red Wins!{Colors.RESET}"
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
                ChineseChessPiece.EMPTY: '　',
                # Red pieces
                ChineseChessPiece.GENERAL1: '帥', ChineseChessPiece.ADVISOR1: '仕',
                ChineseChessPiece.ELEPHANT1: '相', ChineseChessPiece.HORSE1: '馬',
                ChineseChessPiece.CHARIOT1: '車', ChineseChessPiece.CANNON1: '炮',
                ChineseChessPiece.SOLDIER1: '兵',
                # Black pieces
                ChineseChessPiece.GENERAL2: '將', ChineseChessPiece.ADVISOR2: '士',
                ChineseChessPiece.ELEPHANT2: '象', ChineseChessPiece.HORSE2: '馬',
                ChineseChessPiece.CHARIOT2: '車', ChineseChessPiece.CANNON2: '砲',
                ChineseChessPiece.SOLDIER2: '卒',
            }
        else:
            symbols = {
                ChineseChessPiece.EMPTY: '.',
                # Red pieces
                ChineseChessPiece.GENERAL1: 'G', ChineseChessPiece.ADVISOR1: 'A',
                ChineseChessPiece.ELEPHANT1: 'E', ChineseChessPiece.HORSE1: 'H',
                ChineseChessPiece.CHARIOT1: 'R', ChineseChessPiece.CANNON1: 'C',
                ChineseChessPiece.SOLDIER1: 'P',
                # Black pieces
                ChineseChessPiece.GENERAL2: 'g', ChineseChessPiece.ADVISOR2: 'a',
                ChineseChessPiece.ELEPHANT2: 'e', ChineseChessPiece.HORSE2: 'h',
                ChineseChessPiece.CHARIOT2: 'r', ChineseChessPiece.CANNON2: 'c',
                ChineseChessPiece.SOLDIER2: 'p',
            }

        # Header with coordinates
        header = f"   " + " ".join(str(i) for i in range(self.board_size[1])) + "\n"
        header += "  ┌" + "─" * (self.board_size[1] - 1) + "┐\n"

        board_str = header

        for row in range(self.board_size[0]):
            # Row label
            row_label = str(self.board_size[0] - 1 - row)
            board_str += f" {row_label}│"

            for col in range(self.board_size[1]):
                cell = self._board[row, col]
                symbol = symbols.get(cell, '?')
                board_str += symbol

            board_str += "│\n"

        # Bottom border
        board_str += "  └" + "─" * (self.board_size[1] - 1) + "┘\n"

        # Add game state info
        board_str += f"\nGame Status: "
        if self.game_state == GameState.ONGOING:
            current_player_name = "Red" if self.current_player == Player.PLAYER1 else "Black"
            board_str += f"In Progress - {current_player_name}'s turn"
        elif self.game_state == GameState.PLAYER1_WIN:
            board_str += "Red Wins!"
        elif self.game_state == GameState.PLAYER2_WIN:
            board_str += "Black Wins!"
        else:
            board_str += "Draw"

        # Add move count
        board_str += f"\nMoves: {len(self.move_history)}"

        return board_str