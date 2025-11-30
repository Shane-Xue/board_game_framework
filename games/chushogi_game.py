"""
Chu Shogi Game Implementation - Middle Shogi
12x12 board variant with additional pieces.
Based on historical Chu Shogi with expanded piece set.
"""

from typing import List, Optional, Tuple, Dict, Set
from core.game_base import GameBase, Player, Move, Position, GameState
import copy
from games.shogi_game import ShogiPiece, ShogiMove


class ChuShogiPiece:
    """Represents a piece in Chu Shogi with expanded types."""

    # Standard Shogi pieces
    KING = 'K'
    ROOK = 'R'
    BISHOP = 'B'
    GOLD = 'G'
    SILVER = 'S'
    KNIGHT = 'N'
    LANCE = 'L'
    PAWN = 'P'

    # Additional Chu Shogi pieces
    QUEEN = 'Q'  # Moves like queen (rook + bishop)
    LION = 'LN' # Lion - powerful piece
    FALCON = 'FA' # Falcon - bishop-like with special moves
    ELEPHANT = 'EL' # Elephant - strong defensive piece
    CHARIOT = 'CH' # Chariot - rook-like with special moves
    HORSE = 'H'  # Horse - knight with enhanced movement
    CANNON = 'CN' # Cannon - jumps over pieces
    CAPTAIN = 'CP' # Captain - gold-like with enhanced moves
    GENERAL = 'GE' # General - gold-like piece

    # Promoted pieces (Chu Shogi has many promotions)
    DRAGON = '+R'     # Promoted rook
    HORSE_BISHOP = '+B' # Promoted bishop
    PROMOTED_SILVER = '+S'
    PROMOTED_KNIGHT = '+N'
    PROMOTED_LANCE = '+L'
    TOKIN = '+P'      # Promoted pawn
    QUEEN_PROMOTED = '+Q'   # Promoted queen (rare)
    LION_PROMOTED = '+LN'  # Promoted lion (extremely powerful)
    FALCON_PROMOTED = '+FA'
    ELEPHANT_PROMOTED = '+EL'
    CHARIOT_PROMOTED = '+CH'
    CANNON_PROMOTED = '+CN'
    CAPTAIN_PROMOTED = '+CP'

    def __init__(self, piece_type: str, player: Player, promoted: bool = False):
        self.piece_type = piece_type
        self.player = player
        self.promoted = promoted

    def __str__(self):
        return f"{self.piece_type}{self.player.value}"

    def can_promote(self) -> bool:
        """Check if piece can be promoted in Chu Shogi."""
        promotable_pieces = [
            self.ROOK, self.BISHOP, self.SILVER, self.KNIGHT,
            self.LANCE, self.PAWN, self.QUEEN, self.LION,
            self.FALCON, self.ELEPHANT, self.CHARIOT, self.HORSE,
            self.CANNON, self.CAPTAIN
        ]
        return self.piece_type in promotable_pieces and not self.promoted

    def promote(self):
        """Promote this piece if possible."""
        if not self.can_promote():
            return False

        # Extended promotion map for Chu Shogi
        promotion_map = {
            self.ROOK: self.DRAGON,
            self.BISHOP: self.HORSE_BISHOP,
            self.SILVER: self.PROMOTED_SILVER,
            self.KNIGHT: self.PROMOTED_KNIGHT,
            self.LANCE: self.PROMOTED_LANCE,
            self.PAWN: self.TOKIN,
            self.QUEEN: self.QUEEN_PROMOTED,
            self.LION: self.LION_PROMOTED,
            self.FALCON: self.FALCON_PROMOTED,
            self.ELEPHANT: self.ELEPHANT_PROMOTED,
            self.CHARIOT: self.CHARIOT_PROMOTED,
            self.HORSE: self.CANNON,  # Knight promotes to cannon in Chu Shogi
            self.CANNON: self.CANNON_PROMOTED,
            self.CAPTAIN: self.CAPTAIN_PROMOTED
        }

        if self.piece_type in promotion_map:
            self.piece_type = promotion_map[self.piece_type]
            self.promoted = True
            return True
        return False


class ChuShogiMove(ShogiMove):
    """Represents a move in Chu Shogi."""
    pass  # Inherits all functionality from ShogiMove


class ChuShogiGame(GameBase):
    """Chu Shogi game implementation - 12x12 board with expanded pieces."""

    def __init__(self, board_size: Tuple[int, int] = (12, 12)):
        super().__init__(board_size)
        self.board_size = board_size
        self.reset()
        self.move_patterns = self._initialize_chu_move_patterns()

    def reset(self):
        """Initialize Chu Shogi starting position."""
        self.board = [[None for _ in range(12)] for _ in range(12)]
        self.current_player = Player.PLAYER1
        self.move_history = []
        self.captured_pieces = {Player.PLAYER1: [], Player.PLAYER2: []}

        # Setup initial Chu Shogi position
        self._setup_chu_initial_position()

    def _setup_chu_initial_position(self):
        """Setup traditional Chu Shogi starting position."""
        # Player 2 (top) pieces - expanded setup
        # Back rank (row 0)
        self.board[0][0] = ChuShogiPiece(ChuShogiPiece.LANCE, Player.PLAYER2)
        self.board[0][1] = ChuShogiPiece(ChuShogiPiece.HORSE, Player.PLAYER2)
        self.board[0][2] = ChuShogiPiece(ChuShogiPiece.ELEPHANT, Player.PLAYER2)
        self.board[0][3] = ChuShogiPiece(ChuShogiPiece.CAPTAIN, Player.PLAYER2)
        self.board[0][4] = ChuShogiPiece(ChuShogiPiece.QUEEN, Player.PLAYER2)
        self.board[0][5] = ChuShogiPiece(ChuShogiPiece.KING, Player.PLAYER2)
        self.board[0][6] = ChuShogiPiece(ChuShogiPiece.FALCON, Player.PLAYER2)
        self.board[0][7] = ChuShogiPiece(ChuShogiPiece.CANNON, Player.PLAYER2)
        self.board[0][8] = ChuShogiPiece(ChuShogiPiece.ELEPHANT, Player.PLAYER2)
        self.board[0][9] = ChuShogiPiece(ChuShogiPiece.HORSE, Player.PLAYER2)
        self.board[0][10] = ChuShogiPiece(ChuShogiPiece.LANCE, Player.PLAYER2)
        self.board[0][11] = ChuShogiPiece(ChuShogiPiece.LION, Player.PLAYER2)

        # Second rank (row 1)
        self.board[1][1] = ChuShogiPiece(ChuShogiPiece.BISHOP, Player.PLAYER2)
        self.board[1][10] = ChuShogiPiece(ChuShogiPiece.ROOK, Player.PLAYER2)
        self.board[1][5] = ChuShogiPiece(ChuShogiPiece.CHARIOT, Player.PLAYER2)
        self.board[1][6] = ChuShogiPiece(ChuShogiPiece.CHARIOT, Player.PLAYER2)

        # Pawns (row 2)
        for col in range(12):
            self.board[2][col] = ChuShogiPiece(ChuShogiPiece.PAWN, Player.PLAYER2)

        # Player 1 (bottom) pieces - mirror of Player 2
        # Back rank (row 11)
        self.board[11][0] = ChuShogiPiece(ChuShogiPiece.LANCE, Player.PLAYER1)
        self.board[11][1] = ChuShogiPiece(ChuShogiPiece.HORSE, Player.PLAYER1)
        self.board[11][2] = ChuShogiPiece(ChuShogiPiece.ELEPHANT, Player.PLAYER1)
        self.board[11][3] = ChuShogiPiece(ChuShogiPiece.CAPTAIN, Player.PLAYER1)
        self.board[11][4] = ChuShogiPiece(ChuShogiPiece.QUEEN, Player.PLAYER1)
        self.board[11][5] = ChuShogiPiece(ChuShogiPiece.KING, Player.PLAYER1)
        self.board[11][6] = ChuShogiPiece(ChuShogiPiece.FALCON, Player.PLAYER1)
        self.board[11][7] = ChuShogiPiece(ChuShogiPiece.CANNON, Player.PLAYER1)
        self.board[11][8] = ChuShogiPiece(ChuShogiPiece.ELEPHANT, Player.PLAYER1)
        self.board[11][9] = ChuShogiPiece(ChuShogiPiece.HORSE, Player.PLAYER1)
        self.board[11][10] = ChuShogiPiece(ChuShogiPiece.LANCE, Player.PLAYER1)
        self.board[11][11] = ChuShogiPiece(ChuShogiPiece.LION, Player.PLAYER1)

        # Second to last rank (row 10)
        self.board[10][1] = ChuShogiPiece(ChuShogiPiece.BISHOP, Player.PLAYER1)
        self.board[10][10] = ChuShogiPiece(ChuShogiPiece.ROOK, Player.PLAYER1)
        self.board[10][5] = ChuShogiPiece(ChuShogiPiece.CHARIOT, Player.PLAYER1)
        self.board[10][6] = ChuShogiPiece(ChuShogiPiece.CHARIOT, Player.PLAYER1)

        # Pawns (row 9)
        for col in range(12):
            self.board[9][col] = ChuShogiPiece(ChuShogiPiece.PAWN, Player.PLAYER1)

    def _initialize_chu_move_patterns(self) -> Dict[str, List[Tuple[int, int]]]:
        """Initialize movement patterns for Chu Shogi pieces."""
        base_patterns = {
            ChuShogiPiece.KING: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)],

            ChuShogiPiece.PAWN: [(1, 0)],  # Forward only

            ChuShogiPiece.LANCE: [(1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (7, 0), (8, 0), (9, 0), (10, 0), (11, 0)],

            # Enhanced knight (moves more than traditional knight)
            ChuShogiPiece.HORSE: [(2, -2), (2, -1), (2, 1), (2, 2), (1, -3), (1, 3)],

            ChuShogiPiece.SILVER: [(-1,-1), (-1,0), (-1,1), (1,-1), (1,1)],

            ChuShogiPiece.CAPTAIN: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],

            # Elephant - powerful defensive piece
            ChuShogiPiece.ELEPHANT: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1), (-2,0), (2,0)],

            # Falcon - bishop with enhanced abilities
            ChuShogiPiece.FALCON: [(-1,-1), (-2,-2), (-3,-3), (-4,-4), (-5,-5),
                                   (-6,-6), (-7,-7), (-8,-8), (-9,-9), (-10,-10), (-11,-11),
                                   (-1,1), (-2,2), (-3,3), (-4,4), (-5,5), (-6,6), (-7,7), (-8,8), (-9,9), (-10,10), (-11,11),
                                   (1,-1), (2,-2), (3,-3), (4,-4), (5,-5), (6,-6), (7,-7), (8,-8), (9,-9), (10,-10), (11,-11),
                                   (1,1), (2,2), (3,3), (4,4), (5,5), (6,6), (7,7), (8,8), (9,9), (10,10), (11,11),
                                   (0,-1), (0,1)],  # Can move one square orthogonally

            # Cannon - jumps over pieces
            ChuShogiPiece.CANNON: [(-1,0), (-2,0), (-3,0), (-4,0), (-5,0), (-6,0), (-7,0), (-8,0), (-9,0), (-10,0), (-11,0),
                                 (1,0), (2,0), (3,0), (4,0), (5,0), (6,0), (7,0), (8,0), (9,0), (10,0), (11,0),
                                 (0,-1), (0,1)],  # Orthogonal movement

            # Chariot - enhanced rook
            ChuShogiPiece.CHARIOT: [(-1,0), (-2,0), (-3,0), (-4,0), (-5,0), (-6,0), (-7,0), (-8,0), (-9,0), (-10,0), (-11,0),
                                   (1,0), (2,0), (3,0), (4,0), (5,0), (6,0), (7,0), (8,0), (9,0), (10,0), (11,0),
                                   (0,-1), (0,-2), (0,-3), (0,-4), (0,-5), (0,-6), (0,-7), (0,-8), (0,-9), (0,-10), (0,-11),
                                   (0,1), (0,2), (0,3), (0,4), (0,5), (0,6), (0,7), (0,8), (0,9), (0,10), (0,11)],

            # Standard pieces
            ChuShogiPiece.BISHOP: [(-1,-1), (-2,-2), (-3,-3), (-4,-4), (-5,-5),
                                (-1,1), (-2,2), (-3,3), (-4,4), (-5,5),
                                (1,-1), (2,-2), (3,-3), (4,-4), (5,-5),
                                (1,1), (2,2), (3,3), (4,4), (5,5)],

            ChuShogiPiece.ROOK: [(-1,0), (-2,0), (-3,0), (-4,0), (-5,0),
                               (1,0), (2,0), (3,0), (4,0), (5,0),
                               (0,-1), (0,-2), (0,-3), (0,-4), (0,-5),
                               (0,1), (0,2), (0,3), (0,4), (0,5)],

            # Queen - most powerful piece (rook + bishop + king)
            ChuShogiPiece.QUEEN: [(-1,-1), (-2,-2), (-3,-3), (-4,-4), (-5,-5),
                                 (-6,-6), (-7,-7), (-8,-8), (-9,-9), (-10,-10), (-11,-11),
                                 (-1,0), (-2,0), (-3,0), (-4,0), (-5,0),
                                 (-6,0), (-7,0), (-8,0), (-9,0), (-10,0), (-11,0),
                                 (-1,1), (-2,2), (-3,3), (-4,4), (-5,5),
                                 (-6,6), (-7,7), (-8,8), (-9,9), (-10,10), (-11,11),
                                 (0,-1), (0,-2), (0,-3), (0,-4), (0,-5),
                                 (0,-6), (0,-7), (0,-8), (0,-9), (0,-10), (0,-11),
                                 (1,-1), (2,-2), (3,-3), (4,-4), (5,-5),
                                 (6,-6), (7,-7), (8,-8), (9,-9), (10,-10), (11,-11),
                                 (1,0), (2,0), (3,0), (4,0), (5,0),
                                 (6,0), (7,0), (8,0), (9,0), (10,0), (11,0),
                                 (1,1), (2,2), (3,3), (4,4), (5,5),
                                 (6,6), (7,7), (8,8), (9,9), (10,10), (11,11)],

            # Lion - extremely powerful special piece
            ChuShogiPiece.LION: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1),
                               (-2,-2), (-2,0), (-2,2), (0,-2), (0,2), (2,-2), (2,0), (2,2)],  # Extended range

            # Promoted pieces (gold-like movement + special abilities)
            ChuShogiPiece.PROMOTED_SILVER: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],
            ChuShogiPiece.PROMOTED_KNIGHT: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],
            ChuShogiPiece.PROMOTED_LANCE: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],
            ChuShogiPiece.TOKIN: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],

            # Enhanced promoted pieces
            ChuShogiPiece.DRAGON: [(-1,0), (-2,0), (-3,0), (-4,0), (-5,0),
                                 (-6,0), (-7,0), (-8,0), (-9,0), (-10,0), (-11,0),
                                 (1,0), (2,0), (3,0), (4,0), (5,0),
                                 (6,0), (7,0), (8,0), (9,0), (10,0), (11,0),
                                 (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)],  # Rook + one square diagonals

            ChuShogiPiece.HORSE_BISHOP: [(-1,-1), (-2,-2), (-3,-3), (-4,-4), (-5,-5),
                                       (-6,-6), (-7,-7), (-8,-8), (-9,-9), (-10,-10), (-11,-11),
                                       (-1,1), (-2,2), (-3,3), (-4,4), (-5,5),
                                       (-6,6), (-7,7), (-8,8), (-9,9), (-10,10), (-11,11),
                                       (1,-1), (2,-2), (3,-3), (4,-4), (5,-5),
                                       (6,-6), (7,-7), (8,-8), (9,-9), (10,-10), (11,-11),
                                       (1,1), (2,2), (3,3), (4,4), (5,5),
                                       (6,6), (7,7), (8,8), (9,9), (10,10), (11,11),
                                       (0,-1), (0,1)],  # Bishop + orthogonal movement

            ChuShogiPiece.QUEEN_PROMOTED: [(-1,-1), (-2,-2), (-3,-3), (-4,-4), (-5,-5),
                                         (-6,-6), (-7,-7), (-8,-8), (-9,-9), (-10,-10), (-11,-11),
                                         (-1,0), (-2,0), (-3,0), (-4,0), (-5,0),
                                         (-6,0), (-7,0), (-8,0), (-9,0), (-10,0), (-11,0),
                                         (-1,1), (-2,2), (-3,3), (-4,4), (-5,5),
                                         (-6,6), (-7,7), (-8,8), (-9,9), (-10,10), (-11,11),
                                         (0,-1), (0,-2), (0,-3), (0,-4), (0,-5),
                                         (0,-6), (0,-7), (0,-8), (0,-9), (0,-10), (0,-11),
                                         (1,-1), (2,-2), (3,-3), (4,-4), (5,-5),
                                         (6,-6), (7,-7), (8,-8), (9,-9), (10,-10), (11,-11),
                                         (1,0), (2,0), (3,0), (4,0), (5,0),
                                         (6,0), (7,0), (8,0), (9,0), (10,0), (11,0),
                                         (1,1), (2,2), (3,3), (4,4), (5,5),
                                         (6,6), (7,7), (8,8), (9,9), (10,10), (11,11)],

            ChuShogiPiece.LION_PROMOTED: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1),
                                       (-2,-2), (-2,0), (-2,2), (0,-2), (0,2), (2,-2), (2,0), (2,2),
                                       (-3,-3), (-3,0), (-3,3), (0,-3), (0,3), (3,-3), (3,0), (3,3)],  # Even more powerful!

            ChuShogiPiece.FALCON_PROMOTED: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],
            ChuShogiPiece.ELEPHANT_PROMOTED: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],
            ChuShogiPiece.CHARIOT_PROMOTED: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],
            ChuShogiPiece.CANNON_PROMOTED: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],
            ChuShogiPiece.CAPTAIN_PROMOTED: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)]
        }

        return base_patterns

    def get_current_player(self) -> Player:
        """Get the current player."""
        return self.current_player

    def get_board_size(self) -> Tuple[int, int]:
        """Get the board size."""
        return self.board_size

    def get_valid_moves(self, player: Player = None) -> List[Move]:
        """Get all valid moves for the current player."""
        if player is None:
            player = self.current_player

        moves = []

        # Add piece movement moves
        for row in range(12):
            for col in range(12):
                piece = self.board[row][col]
                if piece and piece.player == player:
                    piece_moves = self._get_chu_piece_moves(row, col, piece)
                    moves.extend(piece_moves)

        # Add drop moves
        drop_moves = self._get_chu_drop_moves(player)
        moves.extend(drop_moves)

        return moves

    def _get_chu_piece_moves(self, row: int, col: int, piece: ChuShogiPiece) -> List[ChuShogiMove]:
        """Get valid moves for a specific piece in Chu Shogi."""
        moves = []
        from_pos = Position(row, col)

        # Get movement pattern for this piece
        pattern_key = piece.piece_type
        if pattern_key not in self.move_patterns:
            return moves

        pattern = self.move_patterns[pattern_key]

        # Adjust for player direction
        direction = 1 if piece.player == Player.PLAYER1 else -1

        for dr, dc in pattern:
            # Adjust direction for player
            actual_dr = dr * direction
            actual_dc = dc

            new_row = row + actual_dr
            new_col = col + actual_dc

            # Check board bounds
            if 0 <= new_row < 12 and 0 <= new_col < 12:
                target_piece = self.board[new_row][new_col]

                # Special handling for cannon (jumps over pieces)
                if piece.piece_type == ChuShogiPiece.CANNON:
                    # Cannon can jump over one piece
                    jump_row = row + actual_dr
                    jump_col = col + actual_dc

                    while 0 <= jump_row < 12 and 0 <= jump_col < 12:
                        jump_piece = self.board[jump_row][jump_col]

                        if jump_piece:
                            if jump_piece.player != piece.player:
                                # Can capture and land beyond the piece
                                next_row = jump_row + actual_dr
                                next_col = jump_col + actual_dc
                                if 0 <= next_row < 12 and 0 <= next_col < 12:
                                    if not self.board[next_row][next_col]:
                                        to_pos = Position(next_row, next_col)
                                        move = ChuShogiMove(from_pos, to_pos, piece, jump_piece)
                                        moves.append(move)
                            break
                        else:
                            # Can jump further
                            jump_row += actual_dr
                            jump_col += actual_dc

                    # Also orthogonal moves
                    for ortho_dr, ortho_dc in [(1,0), (-1,0), (0,1), (0,-1)]:
                        new_row = row + ortho_dr * direction
                        new_col = col + ortho_dc
                        if 0 <= new_row < 12 and 0 <= new_col < 12:
                            target_piece = self.board[new_row][new_col]
                            if not target_piece or target_piece.player != piece.player:
                                to_pos = Position(new_row, new_col)
                                move = ChuShogiMove(from_pos, to_pos, piece, target_piece)
                                moves.append(move)
                    continue

                # Check if move is legal
                if not target_piece or target_piece.player != piece.player:
                    to_pos = Position(new_row, new_col)

                    # Check for promotion
                    can_promote = self._can_promote_at(piece, new_row)
                    promote = can_promote and piece.can_promote()

                    move = ChuShogiMove(from_pos, to_pos, piece, target_piece, promote)
                    moves.append(move)

                # Sliding pieces stop when hitting a piece
                if target_piece and (abs(dr) > 1 or abs(dc) > 1):
                    break

        return moves

    def _can_promote_at(self, piece: ChuShogiPiece, row: int) -> bool:
        """Check if piece can promote at given row in Chu Shogi."""
        if not piece.can_promote():
            return False

        # Promotion zone (last 4 ranks for each player in Chu Shogi)
        if piece.player == Player.PLAYER1:
            return row < 4  # Top 4 rows
        else:
            return row >= 8  # Bottom 4 rows

    def _get_chu_drop_moves(self, player: Player) -> List[ChuShogiMove]:
        """Get valid drop moves for captured pieces in Chu Shogi."""
        moves = []
        captured = self.captured_pieces.get(player, [])

        if not captured:
            return moves

        # Find empty squares for dropping
        for row in range(12):
            for col in range(12):
                if self.board[row][col] is None:
                    to_pos = Position(row, col)

                    # Can drop any captured piece here
                    for piece in captured:
                        # Special restriction: cannot drop pawn on files with existing unpromoted pawn
                        if piece.piece_type == ChuShogiPiece.PAWN:
                            has_pawn_in_file = False
                            for check_row in range(12):
                                check_piece = self.board[check_row][col]
                                if (check_piece and check_piece.piece_type == ChuShogiPiece.PAWN and
                                    not check_piece.promoted and check_piece.player == player):
                                    has_pawn_in_file = True
                                    break
                            if has_pawn_in_file:
                                continue

                        # Special restriction: cannot drop pawn on last rank
                        if (piece.piece_type == ChuShogiPiece.PAWN and
                            ((player == Player.PLAYER1 and row == 0) or
                             (player == Player.PLAYER2 and row == 11))):
                            continue

                        drop_move = ChuShogiMove(
                            Position(-1, -1),  # No from position for drops
                            to_pos,
                            drop_piece=piece
                        )
                        moves.append(drop_move)

        return moves

    def make_move(self, move: ChuShogiMove) -> bool:
        """Make a move on the Chu Shogi board."""
        # Handle drop moves
        if move.drop_piece:
            return self._make_chu_drop_move(move)

        # Handle regular moves
        if not self._is_valid_chu_move(move):
            return False

        # Execute move
        from_pos = move.from_pos
        to_pos = move.to_pos
        piece = self.board[from_pos.row][from_pos.col]
        captured_piece = self.board[to_pos.row][to_pos.col]

        # Remove piece from original position
        self.board[from_pos.row][from_pos.col] = None

        # Handle capture
        if captured_piece:
            # Captured pieces unpromote and switch sides
            captured_piece.player = self.current_player
            captured_piece.promoted = False
            self.captured_pieces[self.current_player].append(captured_piece)

        # Handle promotion
        if move.promote and piece:
            piece.promote()

        # Place piece at new position
        self.board[to_pos.row][to_pos.col] = piece

        # Record move
        self.move_history.append(move)

        # Switch player
        self.current_player = Player.PLAYER2 if self.current_player == Player.PLAYER1 else Player.PLAYER1

        return True

    def _make_chu_drop_move(self, move: ChuShogiMove) -> bool:
        """Make a drop move in Chu Shogi."""
        if (move.to_pos.row < 0 or move.to_pos.row >= 12 or
            move.to_pos.col < 0 or move.to_pos.col >= 12):
            return False

        if self.board[move.to_pos.row][move.to_pos.col] is not None:
            return False  # Can't drop on occupied square

        # Remove piece from captured pieces
        captured = self.captured_pieces.get(self.current_player, [])
        if move.drop_piece not in captured:
            return False

        captured.remove(move.drop_piece)

        # Place piece on board
        self.board[move.to_pos.row][move.to_pos.col] = move.drop_piece

        # Record move
        self.move_history.append(move)

        # Switch player
        self.current_player = Player.PLAYER2 if self.current_player == Player.PLAYER1 else Player.PLAYER1

        return True

    def _is_valid_chu_move(self, move: ChuShogiMove) -> bool:
        """Check if a move is valid in Chu Shogi."""
        # Check bounds
        if not (0 <= move.from_pos.row < 12 and 0 <= move.from_pos.col < 12):
            return False
        if not (0 <= move.to_pos.row < 12 and 0 <= move.to_pos.col < 12):
            return False

        # Check piece exists
        piece = self.board[move.from_pos.row][move.from_pos.col]
        if not piece or piece.player != self.current_player:
            return False

        # Check destination
        target_piece = self.board[move.to_pos.row][move.to_pos.col]
        if target_piece and target_piece.player == self.current_player:
            return False  # Can't capture own piece

        # Check move is in valid patterns
        valid_moves = self._get_chu_piece_moves(
            move.from_pos.row, move.from_pos.col, piece
        )

        return any(m.from_pos == move.from_pos and m.to_pos == move.to_pos
                  for m in valid_moves)

    def is_game_over(self) -> bool:
        """Check if the Chu Shogi game is over."""
        # Check if current player has any valid moves
        valid_moves = self.get_valid_moves()
        return len(valid_moves) == 0

    def get_game_state(self) -> GameState:
        """Get the current game state."""
        if not self.is_game_over():
            return GameState.ONGOING

        # Check for checkmate or stalemate
        if self._is_king_in_check(self.current_player):
            if self.current_player == Player.PLAYER1:
                return GameState.PLAYER2_WIN
            else:
                return GameState.PLAYER1_WIN
        else:
            return GameState.DRAW

    def _is_king_in_check(self, player: Player) -> bool:
        """Check if the specified player's king is in check."""
        # Find king position
        king_pos = None
        for row in range(12):
            for col in range(12):
                piece = self.board[row][col]
                if piece and piece.piece_type == ChuShogiPiece.KING and piece.player == player:
                    king_pos = Position(row, col)
                    break
            if king_pos:
                break

        if not king_pos:
            return False  # King not found

        # Check if any enemy piece can attack the king
        enemy_player = Player.PLAYER2 if player == Player.PLAYER1 else Player.PLAYER1

        for row in range(12):
            for col in range(12):
                piece = self.board[row][col]
                if piece and piece.player == enemy_player:
                    moves = self._get_chu_piece_moves(row, col, piece)
                    if any(move.to_pos == king_pos for move in moves):
                        return True

        return False

    def get_board_representation(self) -> List[List[Optional[str]]]:
        """Get a text representation of the Chu Shogi board."""
        board_repr = []
        for row in range(12):
            row_repr = []
            for col in range(12):
                piece = self.board[row][col]
                if piece:
                    row_repr.append(f"{piece.piece_type}{piece.player.value}")
                else:
                    row_repr.append("..")
            board_repr.append(row_repr)
        return board_repr

    def get_move_history(self) -> List[ChuShogiMove]:
        """Get the history of moves."""
        return self.move_history.copy()

    def undo_move(self, move: ChuShogiMove) -> bool:
        """Undo the last move."""
        if not self.move_history:
            return False

        last_move = self.move_history.pop()

        # Handle drop moves
        if last_move.drop_piece:
            self.board[last_move.to_pos.row][last_move.to_pos.col] = None
            # Return piece to captured pieces
            self.captured_pieces[self.current_player].append(last_move.drop_piece)
        else:
            # Handle regular moves
            piece = self.board[last_move.to_pos.row][last_move.to_pos.col]
            captured_piece = last_move.captured_piece

            # Move piece back
            self.board[last_move.from_pos.row][last_move.from_pos.col] = piece
            self.board[last_move.to_pos.row][last_move.to_pos.col] = captured_piece

            # Handle capture undo
            if captured_piece:
                # Return captured piece to original owner and un-capture list
                original_owner = Player.PLAYER2 if self.current_player == Player.PLAYER1 else Player.PLAYER1
                captured_piece.player = original_owner
                self.captured_pieces[self.current_player].remove(captured_piece)

            # Handle promotion undo
            if last_move.promote and piece:
                # Unpromote piece
                demotion_map = {
                    ChuShogiPiece.DRAGON: ChuShogiPiece.ROOK,
                    ChuShogiPiece.HORSE_BISHOP: ChuShogiPiece.BISHOP,
                    ChuShogiPiece.PROMOTED_SILVER: ChuShogiPiece.SILVER,
                    ChuShogiPiece.PROMOTED_KNIGHT: ChuShogiPiece.KNIGHT,
                    ChuShogiPiece.PROMOTED_LANCE: ChuShogiPiece.LANCE,
                    ChuShogiPiece.TOKIN: ChuShogiPiece.PAWN
                }

                if piece.piece_type in demotion_map:
                    piece.piece_type = demotion_map[piece.piece_type]
                    piece.promoted = False

        # Switch back player
        self.current_player = Player.PLAYER2 if self.current_player == Player.PLAYER1 else Player.PLAYER1

        return True

    def is_valid_move(self, move: Move) -> bool:
        """Check if a move is valid."""
        if not isinstance(move, ChuShogiMove):
            return False

        valid_moves = self.get_valid_moves(self.current_player)
        return any(m.from_pos == move.from_pos and m.to_pos == move.to_pos
                  and m.drop_piece == move.drop_piece and m.promote == move.promote
                  for m in valid_moves)

    def evaluate_position(self, player: Player) -> float:
        """Evaluate the current position for the given player. Used by AI."""
        score = 0.0

        # Piece values for Chu Shogi (simplified)
        piece_values = {
            ChuShogiPiece.PAWN: 1.0,
            ChuShogiPiece.LANCE: 3.0,
            ChuShogiPiece.KNIGHT: 3.0,
            ChuShogiPiece.SILVER: 5.0,
            ChuShogiPiece.GOLD: 6.0,
            ChuShogiPiece.BISHOP: 8.0,
            ChuShogiPiece.ROOK: 10.0,
            ChuShogiPiece.KING: 1000.0,
            ChuShogiPiece.GENERAL: 7.0,
            ChuShogiPiece.ELEPHANT: 4.0,
            ChuShogiPiece.CHARIOT: 9.0,
            ChuShogiPiece.HORSE: 11.0,
            ChuShogiPiece.DRAGON: 13.0,
            ChuShogiPiece.HORSE_BISHOP: 11.0,
            ChuShogiPiece.PROMOTED_SILVER: 7.0,
            ChuShogiPiece.PROMOTED_KNIGHT: 7.0,
            ChuShogiPiece.PROMOTED_LANCE: 7.0,
            ChuShogiPiece.TOKIN: 8.0
        }

        for row in range(9):
            for col in range(9):
                piece = self.board[row][col]
                if piece:
                    value = piece_values.get(piece.piece_type, 0)
                    if piece.promoted:
                        value += 2.0  # Bonus for promotion in Chu Shogi

                    if piece.player == player:
                        score += value
                    else:
                        score -= value

        # Consider captured pieces (very important in Chu Shogi)
        for captured_player in [Player.PLAYER1, Player.PLAYER2]:
            for piece in self.captured_pieces[captured_player]:
                value = piece_values.get(piece.piece_type, 0)
                if captured_player == player:
                    score += value * 0.7  # Captured pieces worth significant value
                else:
                    score -= value * 0.7

        return score

    def copy(self) -> 'ChuShogiGame':
        """Create a deep copy of the game."""
        new_game = ChuShogiGame()
        new_game.current_player = self.current_player
        new_game.game_state = self.game_state

        # Deep copy board
        new_game.board = []
        for row in range(9):
            new_row = []
            for col in range(9):
                piece = self.board[row][col]
                if piece:
                    new_piece = ChuShogiPiece(piece.piece_type, piece.player)
                    new_piece.promoted = piece.promoted
                    new_row.append(new_piece)
                else:
                    new_row.append(None)
            new_game.board.append(new_row)

        # Deep copy captured pieces
        new_game.captured_pieces = {
            Player.PLAYER1: [ChuShogiPiece(p.piece_type, p.player) for p in self.captured_pieces[Player.PLAYER1]],
            Player.PLAYER2: [ChuShogiPiece(p.piece_type, p.player) for p in self.captured_pieces[Player.PLAYER2]]
        }

        # Deep copy move history
        new_game.move_history = []
        for move in self.move_history:
            new_move = ChuShogiMove(
                move.from_pos, move.to_pos, move.player,
                move.promote, move.captured_piece, move.drop_piece
            )
            new_game.move_history.append(new_move)

        return new_game

    def _initialize_board(self) -> List[List[Optional[ChuShogiPiece]]]:
        """Initialize the game board. Returns game-specific board representation."""
        board = [[None for _ in range(9)] for _ in range(9)]

        # Player 2 pieces (top) - Simplified Chu Shogi setup
        board[0][4] = ChuShogiPiece(ChuShogiPiece.KING, Player.PLAYER2)
        board[0][3] = ChuShogiPiece(ChuShogiPiece.GENERAL, Player.PLAYER2)
        board[0][5] = ChuShogiPiece(ChuShogiPiece.GENERAL, Player.PLAYER2)
        board[0][2] = ChuShogiPiece(ChuShogiPiece.SILVER, Player.PLAYER2)
        board[0][6] = ChuShogiPiece(ChuShogiPiece.SILVER, Player.PLAYER2)
        board[0][1] = ChuShogiPiece(ChuShogiPiece.KNIGHT, Player.PLAYER2)
        board[0][7] = ChuShogiPiece(ChuShogiPiece.KNIGHT, Player.PLAYER2)
        board[0][0] = ChuShogiPiece(ChuShogiPiece.LANCE, Player.PLAYER2)
        board[0][8] = ChuShogiPiece(ChuShogiPiece.LANCE, Player.PLAYER2)
        board[1][1] = ChuShogiPiece(ChuShogiPiece.BISHOP, Player.PLAYER2)
        board[1][7] = ChuShogiPiece(ChuShogiPiece.ROOK, Player.PLAYER2)
        board[1][3] = ChuShogiPiece(ChuShogiPiece.GOLD, Player.PLAYER2)
        board[1][5] = ChuShogiPiece(ChuShogiPiece.GOLD, Player.PLAYER2)

        # Player 2 chariots and elephants
        board[1][0] = ChuShogiPiece(ChuShogiPiece.CHARIOT, Player.PLAYER2)
        board[1][8] = ChuShogiPiece(ChuShogiPiece.CHARIOT, Player.PLAYER2)
        board[1][2] = ChuShogiPiece(ChuShogiPiece.ELEPHANT, Player.PLAYER2)
        board[1][6] = ChuShogiPiece(ChuShogiPiece.ELEPHANT, Player.PLAYER2)

        # Player 2 pawns
        for col in range(9):
            board[2][col] = ChuShogiPiece(ChuShogiPiece.PAWN, Player.PLAYER2)

        # Player 1 pieces (bottom) - Simplified Chu Shogi setup
        board[8][4] = ChuShogiPiece(ChuShogiPiece.KING, Player.PLAYER1)
        board[8][3] = ChuShogiPiece(ChuShogiPiece.GENERAL, Player.PLAYER1)
        board[8][5] = ChuShogiPiece(ChuShogiPiece.GENERAL, Player.PLAYER1)
        board[8][2] = ChuShogiPiece(ChuShogiPiece.SILVER, Player.PLAYER1)
        board[8][6] = ChuShogiPiece(ChuShogiPiece.SILVER, Player.PLAYER1)
        board[8][1] = ChuShogiPiece(ChuShogiPiece.KNIGHT, Player.PLAYER1)
        board[8][7] = ChuShogiPiece(ChuShogiPiece.KNIGHT, Player.PLAYER1)
        board[8][0] = ChuShogiPiece(ChuShogiPiece.LANCE, Player.PLAYER1)
        board[8][8] = ChuShogiPiece(ChuShogiPiece.LANCE, Player.PLAYER1)
        board[7][7] = ChuShogiPiece(ChuShogiPiece.BISHOP, Player.PLAYER1)
        board[7][1] = ChuShogiPiece(ChuShogiPiece.ROOK, Player.PLAYER1)
        board[7][3] = ChuShogiPiece(ChuShogiPiece.GOLD, Player.PLAYER1)
        board[7][5] = ChuShogiPiece(ChuShogiPiece.GOLD, Player.PLAYER1)

        # Player 1 chariots and elephants
        board[7][0] = ChuShogiPiece(ChuShogiPiece.CHARIOT, Player.PLAYER1)
        board[7][8] = ChuShogiPiece(ChuShogiPiece.CHARIOT, Player.PLAYER1)
        board[7][2] = ChuShogiPiece(ChuShogiPiece.ELEPHANT, Player.PLAYER1)
        board[7][6] = ChuShogiPiece(ChuShogiPiece.ELEPHANT, Player.PLAYER1)

        # Player 1 pawns
        for col in range(9):
            board[6][col] = ChuShogiPiece(ChuShogiPiece.PAWN, Player.PLAYER1)

        return board