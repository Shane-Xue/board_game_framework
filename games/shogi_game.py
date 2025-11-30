"""
Shogi Game Implementation - Japanese Chess
Traditional 9x9 board with various piece types.
"""

from typing import List, Optional, Tuple, Dict, Set
from core.game_base import GameBase, Player, Move, Position, GameState
import copy


class ShogiPiece:
    """Represents a Shogi piece with type and owner."""

    # Piece types
    KING = 'K'
    ROOK = 'R'
    BISHOP = 'B'
    GOLD = 'G'
    SILVER = 'S'
    KNIGHT = 'N'
    LANCE = 'L'
    PAWN = 'P'

    # Promoted pieces
    DRAGON = '+R'  # Promoted Rook
    HORSE = '+B'    # Promoted Bishop
    PROMOTED_SILVER = '+S'
    PROMOTED_KNIGHT = '+N'
    PROMOTED_LANCE = '+L'
    TOKIN = '+P'    # Promoted Pawn

    def __init__(self, piece_type: str, player: Player, promoted: bool = False):
        self.piece_type = piece_type
        self.player = player
        self.promoted = promoted

    def __str__(self):
        return f"{self.piece_type}{self.player.value}"

    def can_promote(self) -> bool:
        """Check if piece can be promoted."""
        return self.piece_type in [
            self.ROOK, self.BISHOP, self.SILVER, self.KNIGHT,
            self.LANCE, self.PAWN
        ] and not self.promoted

    def promote(self):
        """Promote this piece."""
        if not self.can_promote():
            return False

        promotion_map = {
            self.ROOK: self.DRAGON,
            self.BISHOP: self.HORSE,
            self.SILVER: self.PROMOTED_SILVER,
            self.KNIGHT: self.PROMOTED_KNIGHT,
            self.LANCE: self.PROMOTED_LANCE,
            self.PAWN: self.TOKIN
        }

        if self.piece_type in promotion_map:
            self.piece_type = promotion_map[self.piece_type]
            self.promoted = True
            return True
        return False


class ShogiMove(Move):
    """Represents a move in Shogi."""

    def __init__(self, from_pos: Position, to_pos: Position,
                 player: Player, piece: Optional[ShogiPiece] = None,
                 captured_piece: Optional[ShogiPiece] = None,
                 promote: bool = False, drop_piece: Optional[ShogiPiece] = None):
        if drop_piece:
            super().__init__(player, ('drop', drop_piece.piece_type, to_pos))
        else:
            super().__init__(player, (from_pos, to_pos, promote))

        self.from_pos = from_pos
        self.to_pos = to_pos
        self.player = player
        self.piece = piece
        self.captured_piece = captured_piece
        self.promote = promote
        self.drop_piece = drop_piece

    def __str__(self):
        if self.drop_piece:
            return f"Drop {self.drop_piece.piece_type} at {self.to_pos}"
        elif self.piece:
            action = "x" if self.captured_piece else "-"
            promote_mark = "+" if self.promote else ""
            return f"{self.piece.piece_type}{self.from_pos}{action}{self.to_pos}{promote_mark}"
        return f"{self.from_pos}->{self.to_pos}"


class ShogiGame(GameBase):
    """Shogi game implementation."""

    def __init__(self, board_size: Tuple[int, int] = (9, 9)):
        super().__init__(board_size)
        self.board_size = board_size
        self.reset()

        # Piece movement patterns
        self.move_patterns = self._initialize_move_patterns()

    def reset(self):
        """Initialize Shogi starting position."""
        self.board = [[None for _ in range(9)] for _ in range(9)]
        self.current_player = Player.PLAYER1
        self.move_history = []
        self.captured_pieces = {Player.PLAYER1: [], Player.PLAYER2: []}

        # Setup initial Shogi position
        self._setup_initial_position()

    def _setup_initial_position(self):
        """Setup traditional Shogi starting position."""
        # Player 2 (top) pieces
        self.board[0][0] = ShogiPiece(ShogiPiece.LANCE, Player.PLAYER2)
        self.board[0][1] = ShogiPiece(ShogiPiece.KNIGHT, Player.PLAYER2)
        self.board[0][2] = ShogiPiece(ShogiPiece.SILVER, Player.PLAYER2)
        self.board[0][3] = ShogiPiece(ShogiPiece.GOLD, Player.PLAYER2)
        self.board[0][4] = ShogiPiece(ShogiPiece.KING, Player.PLAYER2)
        self.board[0][5] = ShogiPiece(ShogiPiece.GOLD, Player.PLAYER2)
        self.board[0][6] = ShogiPiece(ShogiPiece.SILVER, Player.PLAYER2)
        self.board[0][7] = ShogiPiece(ShogiPiece.KNIGHT, Player.PLAYER2)
        self.board[0][8] = ShogiPiece(ShogiPiece.LANCE, Player.PLAYER2)

        self.board[1][1] = ShogiPiece(ShogiPiece.BISHOP, Player.PLAYER2)
        self.board[1][7] = ShogiPiece(ShogiPiece.ROOK, Player.PLAYER2)

        for col in range(9):
            self.board[2][col] = ShogiPiece(ShogiPiece.PAWN, Player.PLAYER2)

        # Player 1 (bottom) pieces
        self.board[8][0] = ShogiPiece(ShogiPiece.LANCE, Player.PLAYER1)
        self.board[8][1] = ShogiPiece(ShogiPiece.KNIGHT, Player.PLAYER1)
        self.board[8][2] = ShogiPiece(ShogiPiece.SILVER, Player.PLAYER1)
        self.board[8][3] = ShogiPiece(ShogiPiece.GOLD, Player.PLAYER1)
        self.board[8][4] = ShogiPiece(ShogiPiece.KING, Player.PLAYER1)
        self.board[8][5] = ShogiPiece(ShogiPiece.GOLD, Player.PLAYER1)
        self.board[8][6] = ShogiPiece(ShogiPiece.SILVER, Player.PLAYER1)
        self.board[8][7] = ShogiPiece(ShogiPiece.KNIGHT, Player.PLAYER1)
        self.board[8][8] = ShogiPiece(ShogiPiece.LANCE, Player.PLAYER1)

        self.board[7][7] = ShogiPiece(ShogiPiece.BISHOP, Player.PLAYER1)
        self.board[7][1] = ShogiPiece(ShogiPiece.ROOK, Player.PLAYER1)

        for col in range(9):
            self.board[6][col] = ShogiPiece(ShogiPiece.PAWN, Player.PLAYER1)

    def _initialize_move_patterns(self) -> Dict[str, List[Tuple[int, int]]]:
        """Initialize movement patterns for each piece type."""
        return {
            ShogiPiece.KING: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)],

            ShogiPiece.PAWN: [(1, 0)],  # Forward only

            ShogiPiece.LANCE: [(1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (7, 0), (8, 0)],

            ShogiPiece.KNIGHT: [(2, -1), (2, 1)],  # L-shaped jumps

            ShogiPiece.SILVER: [(-1,-1), (-1,0), (-1,1), (1,-1), (1,1)],

            ShogiPiece.GOLD: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],

            ShogiPiece.BISHOP: [(-1,-1), (-2,-2), (-3,-3), (-4,-4), (-5,-5), (-6,-6), (-7,-7), (-8,-8),
                             (-1,1), (-2,2), (-3,3), (-4,4), (-5,5), (-6,6), (-7,7), (-8,8),
                             (1,-1), (2,-2), (3,-3), (4,-4), (5,-5), (6,-6), (7,-7), (8,-8),
                             (1,1), (2,2), (3,3), (4,4), (5,5), (6,6), (7,7), (8,8)],

            ShogiPiece.ROOK: [(-1,0), (-2,0), (-3,0), (-4,0), (-5,0), (-6,0), (-7,0), (-8,0),
                            (1,0), (2,0), (3,0), (4,0), (5,0), (6,0), (7,0), (8,0),
                            (0,-1), (0,-2), (0,-3), (0,-4), (0,-5), (0,-6), (0,-7), (0,-8),
                            (0,1), (0,2), (0,3), (0,4), (0,5), (0,6), (0,7), (0,8)],

            # Promoted pieces (gold-like movement)
            ShogiPiece.PROMOTED_SILVER: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],
            ShogiPiece.PROMOTED_KNIGHT: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],
            ShogiPiece.PROMOTED_LANCE: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],
            ShogiPiece.TOKIN: [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,0)],

            # Dragon (promoted rook) - rook + king moves diagonally one square
            ShogiPiece.DRAGON: [(-1,0), (-2,0), (-3,0), (-4,0), (-5,0), (-6,0), (-7,0), (-8,0),
                              (1,0), (2,0), (3,0), (4,0), (5,0), (6,0), (7,0), (8,0),
                              (0,-1), (0,-2), (0,-3), (0,-4), (0,-5), (0,-6), (0,-7), (0,-8),
                              (0,1), (0,2), (0,3), (0,4), (0,5), (0,6), (0,7), (0,8),
                              (-1,-1), (-1,1), (1,-1), (1,1)],

            # Horse (promoted bishop) - bishop + king moves orthogonally one square
            ShogiPiece.HORSE: [(-1,-1), (-2,-2), (-3,-3), (-4,-4), (-5,-5), (-6,-6), (-7,-7), (-8,-8),
                             (-1,1), (-2,2), (-3,3), (-4,4), (-5,5), (-6,6), (-7,7), (-8,8),
                             (1,-1), (2,-2), (3,-3), (4,-4), (5,-5), (6,-6), (7,-7), (8,-8),
                             (1,1), (2,2), (3,3), (4,4), (5,5), (6,6), (7,7), (8,8),
                             (-1,0), (1,0), (0,-1), (0,1)]
        }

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
        for row in range(9):
            for col in range(9):
                piece = self.board[row][col]
                if piece and piece.player == player:
                    piece_moves = self._get_piece_moves(row, col, piece)
                    moves.extend(piece_moves)

        # Add drop moves
        drop_moves = self._get_drop_moves(player)
        moves.extend(drop_moves)

        return moves

    def _get_piece_moves(self, row: int, col: int, piece: ShogiPiece) -> List[ShogiMove]:
        """Get valid moves for a specific piece."""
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
            # Adjust direction
            actual_dr = dr * direction
            actual_dc = dc

            new_row = row + actual_dr
            new_col = col + actual_dc

            # Check board bounds
            if 0 <= new_row < 9 and 0 <= new_col < 9:
                target_piece = self.board[new_row][new_col]

                # Check if move is legal
                if not target_piece or target_piece.player != piece.player:
                    to_pos = Position(new_row, new_col)

                    # Check for promotion
                    can_promote = self._can_promote_at(piece, new_row)
                    promote = can_promote and piece.can_promote()

                    move = ShogiMove(from_pos, to_pos, self.current_player, piece, target_piece, promote)
                    moves.append(move)

                # Sliding pieces (rook, bishop, etc.) stop when hitting a piece
                if target_piece and abs(dr) > 1 or abs(dc) > 1:
                    break

        return moves

    def _can_promote_at(self, piece: ShogiPiece, row: int) -> bool:
        """Check if piece can promote at given row."""
        if not piece.can_promote():
            return False

        # Promotion zone (last 3 ranks)
        if piece.player == Player.PLAYER1:
            return row < 3  # Top 3 rows
        else:
            return row >= 6  # Bottom 3 rows

    def _get_drop_moves(self, player: Player) -> List[ShogiMove]:
        """Get valid drop moves for captured pieces."""
        moves = []
        captured = self.captured_pieces.get(player, [])

        if not captured:
            return moves

        # Find empty squares for dropping
        for row in range(9):
            for col in range(9):
                if self.board[row][col] is None:
                    to_pos = Position(row, col)

                    # Can drop any captured piece here
                    for piece in captured:
                        drop_move = ShogiMove(
                            Position(-1, -1),  # No from position for drops
                            to_pos,
                            self.current_player,
                            drop_piece=piece
                        )
                        moves.append(drop_move)

        return moves

    def make_move(self, move: ShogiMove) -> bool:
        """Make a move on the board."""
        # Handle drop moves
        if move.drop_piece:
            return self._make_drop_move(move)

        # Handle regular moves
        if not self._is_valid_move(move):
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

    def _make_drop_move(self, move: ShogiMove) -> bool:
        """Make a drop move."""
        if move.to_pos.row < 0 or move.to_pos.row >= 9 or \
           move.to_pos.col < 0 or move.to_pos.col >= 9:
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

    def _is_valid_move(self, move: ShogiMove) -> bool:
        """Check if a move is valid."""
        # Check bounds
        if not (0 <= move.from_pos.row < 9 and 0 <= move.from_pos.col < 9):
            return False
        if not (0 <= move.to_pos.row < 9 and 0 <= move.to_pos.col < 9):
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
        valid_moves = self._get_piece_moves(
            move.from_pos.row, move.from_pos.col, piece
        )

        return any(m.from_pos == move.from_pos and m.to_pos == move.to_pos
                  for m in valid_moves)

    def is_game_over(self) -> bool:
        """Check if the game is over."""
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
        for row in range(9):
            for col in range(9):
                piece = self.board[row][col]
                if piece and piece.piece_type == ShogiPiece.KING and piece.player == player:
                    king_pos = Position(row, col)
                    break
            if king_pos:
                break

        if not king_pos:
            return False  # King not found

        # Check if any enemy piece can attack the king
        enemy_player = Player.PLAYER2 if player == Player.PLAYER1 else Player.PLAYER1

        for row in range(9):
            for col in range(9):
                piece = self.board[row][col]
                if piece and piece.player == enemy_player:
                    moves = self._get_piece_moves(row, col, piece)
                    if any(move.to_pos == king_pos for move in moves):
                        return True

        return False

    def get_board_representation(self) -> List[List[Optional[str]]]:
        """Get a text representation of the board."""
        board_repr = []
        for row in range(9):
            row_repr = []
            for col in range(9):
                piece = self.board[row][col]
                if piece:
                    row_repr.append(f"{piece.piece_type}{piece.player.value}")
                else:
                    row_repr.append("..")
            board_repr.append(row_repr)
        return board_repr

    def get_move_history(self) -> List[ShogiMove]:
        """Get the history of moves."""
        return self.move_history.copy()

    def undo_move(self, move: ShogiMove) -> bool:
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
                # Unpromote the piece
                demotion_map = {
                    ShogiPiece.DRAGON: ShogiPiece.ROOK,
                    ShogiPiece.HORSE: ShogiPiece.BISHOP,
                    ShogiPiece.PROMOTED_SILVER: ShogiPiece.SILVER,
                    ShogiPiece.PROMOTED_KNIGHT: ShogiPiece.KNIGHT,
                    ShogiPiece.PROMOTED_LANCE: ShogiPiece.LANCE,
                    ShogiPiece.TOKIN: ShogiPiece.PAWN
                }

                if piece.piece_type in demotion_map:
                    piece.piece_type = demotion_map[piece.piece_type]
                    piece.promoted = False

        # Switch back player
        self.current_player = Player.PLAYER2 if self.current_player == Player.PLAYER1 else Player.PLAYER1

        return True

    def is_valid_move(self, move: Move) -> bool:
        """Check if a move is valid."""
        if not isinstance(move, ShogiMove):
            return False

        valid_moves = self.get_valid_moves(self.current_player)
        return any(m.from_pos == move.from_pos and m.to_pos == move.to_pos
                  and m.drop_piece == move.drop_piece and m.promote == move.promote
                  for m in valid_moves)

    def evaluate_position(self, player: Player) -> float:
        """Evaluate the current position for the given player. Used by AI."""
        score = 0.0

        # Piece values
        piece_values = {
            ShogiPiece.PAWN: 1.0,
            ShogiPiece.LANCE: 3.0,
            ShogiPiece.KNIGHT: 3.0,
            ShogiPiece.SILVER: 5.0,
            ShogiPiece.GOLD: 6.0,
            ShogiPiece.BISHOP: 8.0,
            ShogiPiece.ROOK: 10.0,
            ShogiPiece.DRAGON: 12.0,
            ShogiPiece.HORSE: 10.0,
            ShogiPiece.PROMOTED_SILVER: 6.0,
            ShogiPiece.PROMOTED_KNIGHT: 6.0,
            ShogiPiece.PROMOTED_LANCE: 6.0,
            ShogiPiece.TOKIN: 7.0,
            ShogiPiece.KING: 1000.0
        }

        for row in range(9):
            for col in range(9):
                piece = self.board[row][col]
                if piece:
                    value = piece_values.get(piece.piece_type, 0)
                    if piece.promoted:
                        value += 1.0  # Bonus for promotion

                    if piece.player == player:
                        score += value
                    else:
                        score -= value

        # Consider captured pieces
        for captured_player in [Player.PLAYER1, Player.PLAYER2]:
            for piece in self.captured_pieces[captured_player]:
                value = piece_values.get(piece.piece_type, 0)
                if captured_player == player:
                    score += value * 0.5  # Captured pieces worth less
                else:
                    score -= value * 0.5

        return score

    def copy(self) -> 'ShogiGame':
        """Create a deep copy of the game."""
        new_game = ShogiGame()
        new_game.current_player = self.current_player
        new_game.game_state = self.game_state

        # Deep copy board
        new_game.board = []
        for row in range(9):
            new_row = []
            for col in range(9):
                piece = self.board[row][col]
                if piece:
                    new_piece = ShogiPiece(piece.piece_type, piece.player)
                    new_piece.promoted = piece.promoted
                    new_row.append(new_piece)
                else:
                    new_row.append(None)
            new_game.board.append(new_row)

        # Deep copy captured pieces
        new_game.captured_pieces = {
            Player.PLAYER1: [ShogiPiece(p.piece_type, p.player) for p in self.captured_pieces[Player.PLAYER1]],
            Player.PLAYER2: [ShogiPiece(p.piece_type, p.player) for p in self.captured_pieces[Player.PLAYER2]]
        }

        # Deep copy move history
        new_game.move_history = []
        for move in self.move_history:
            new_move = ShogiMove(
                move.from_pos, move.to_pos, move.player,
                move.piece, move.captured_piece, move.promote, move.drop_piece
            )
            new_game.move_history.append(new_move)

        return new_game

    def _initialize_board(self) -> List[List[Optional[ShogiPiece]]]:
        """Initialize the game board. Returns game-specific board representation."""
        board = [[None for _ in range(9)] for _ in range(9)]

        # Player 2 pieces (top)
        board[0][4] = ShogiPiece(ShogiPiece.KING, Player.PLAYER2)
        board[0][3] = ShogiPiece(ShogiPiece.GOLD, Player.PLAYER2)
        board[0][5] = ShogiPiece(ShogiPiece.GOLD, Player.PLAYER2)
        board[0][2] = ShogiPiece(ShogiPiece.SILVER, Player.PLAYER2)
        board[0][6] = ShogiPiece(ShogiPiece.SILVER, Player.PLAYER2)
        board[0][1] = ShogiPiece(ShogiPiece.KNIGHT, Player.PLAYER2)
        board[0][7] = ShogiPiece(ShogiPiece.KNIGHT, Player.PLAYER2)
        board[0][0] = ShogiPiece(ShogiPiece.LANCE, Player.PLAYER2)
        board[0][8] = ShogiPiece(ShogiPiece.LANCE, Player.PLAYER2)
        board[1][1] = ShogiPiece(ShogiPiece.BISHOP, Player.PLAYER2)
        board[1][7] = ShogiPiece(ShogiPiece.ROOK, Player.PLAYER2)

        # Player 2 pawns
        for col in range(9):
            board[2][col] = ShogiPiece(ShogiPiece.PAWN, Player.PLAYER2)

        # Player 1 pieces (bottom)
        board[8][4] = ShogiPiece(ShogiPiece.KING, Player.PLAYER1)
        board[8][3] = ShogiPiece(ShogiPiece.GOLD, Player.PLAYER1)
        board[8][5] = ShogiPiece(ShogiPiece.GOLD, Player.PLAYER1)
        board[8][2] = ShogiPiece(ShogiPiece.SILVER, Player.PLAYER1)
        board[8][6] = ShogiPiece(ShogiPiece.SILVER, Player.PLAYER1)
        board[8][1] = ShogiPiece(ShogiPiece.KNIGHT, Player.PLAYER1)
        board[8][7] = ShogiPiece(ShogiPiece.KNIGHT, Player.PLAYER1)
        board[8][0] = ShogiPiece(ShogiPiece.LANCE, Player.PLAYER1)
        board[8][8] = ShogiPiece(ShogiPiece.LANCE, Player.PLAYER1)
        board[7][7] = ShogiPiece(ShogiPiece.BISHOP, Player.PLAYER1)
        board[7][1] = ShogiPiece(ShogiPiece.ROOK, Player.PLAYER1)

        # Player 1 pawns
        for col in range(9):
            board[6][col] = ShogiPiece(ShogiPiece.PAWN, Player.PLAYER1)

        return board