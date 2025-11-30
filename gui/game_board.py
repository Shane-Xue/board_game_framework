"""
Game board widget for displaying the game state.
"""

from typing import Optional, List, Tuple, Dict, Any
import math
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PyQt6.QtCore import Qt, pyqtSignal, QPoint, QRectF, QTimer, QPointF
from PyQt6.QtGui import QPolygonF
from PyQt6.QtGui import QPainter, QBrush, QPen, QColor, QFont, QMouseEvent, QWheelEvent

from core.game_base import GameBase, Player, Move, Position
try:
    from .graphics_utils import GraphicsUtils
except ImportError:
    # Fallback for missing dependencies
    GraphicsUtils = None
    def draw_circular_piece(painter, center, radius, filled=True):
        if filled:
            painter.setBrush(painter.brush())
            painter.drawEllipse(center, radius, radius)
        else:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(center, radius, radius)

    def draw_gradient_background(painter, rect, top_color, bottom_color):
        gradient = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        gradient.setColorAt(0, top_color)
        gradient.setColorAt(1, bottom_color)
        painter.fillRect(rect, gradient)

    def draw_crown(painter, center, size):
        # Simple crown drawing
        path = QPainterPath()
        path.moveTo(center.x(), center.y() - size)
        path.lineTo(center.x() - size//2, center.y() - size)
        path.lineTo(center.x() + size//2, center.y() - size)
        path.lineTo(center.x() + size, center.y())
        path.lineTo(center.x() + size//3, center.y())
        path.closeSubpath()
        painter.drawPath(path)


class GameBoard(QWidget):
    """Widget for displaying and interacting with the game board."""

    move_requested = pyqtSignal(object)  # Signal emitted when a move is requested
    position_clicked = pyqtSignal(object)  # Signal when a position is clicked
    hover_position_changed = pyqtSignal(object)  # Signal for hover effects

    def __init__(self, game: GameBase, parent=None):
        super().__init__(parent)
        self.game = game

        # Board appearance settings
        self.cell_size = 60
        self.board_margin = 40
        self.highlight_valid_moves = True
        self.show_coordinates = True
        self.animation_enabled = True

        # State tracking
        self.selected_position: Optional[Position] = None
        self.valid_moves: List[Move] = []
        self.hovered_position: Optional[Position] = None
        self.last_move: Optional[Move] = None
        self.move_animations: Dict = {}

        # Enhanced colors for better visual experience
        self.colors = {
            'background': QColor(245, 222, 179),  # Wheat
            'grid': QColor(139, 69, 19),  # Saddle brown
            'player1': QColor(255, 255, 255),  # White
            'player2': QColor(0, 0, 0),  # Black
            'player1_border': QColor(200, 200, 200),
            'player2_border': QColor(50, 50, 50),
            'valid_move': QColor(0, 255, 0, 100),  # Semi-transparent green
            'selected': QColor(255, 255, 0, 100),  # Semi-transparent yellow
            'hover': QColor(100, 100, 255, 100),  # Semi-transparent blue
            'last_move': QColor(255, 165, 0, 150),  # Semi-transparent orange
            'blocked': QColor(64, 64, 64),  # Dark gray
            'coordinate': QColor(128, 128, 128),
            'background_gradient_top': QColor(255, 248, 220),
            'background_gradient_bottom': QColor(222, 184, 135),
            # Enhanced arrow colors
            'arrow_p1': QColor(255, 255, 255),  # White background
            'arrow_p1_border': QColor(220, 20, 20),  # Red border
            'arrow_p1_x': QColor(150, 0, 0),  # Dark red X
            'arrow_p2': QColor(0, 0, 0),  # Black background
            'arrow_p2_border': QColor(20, 20, 220),  # Blue border
            'arrow_p2_x': QColor(0, 0, 150),  # Dark blue X
            'arrow_default': QColor(64, 64, 64),  # Gray background
            'arrow_default_x': QColor(100, 100, 100),  # Gray X
        }

        # Setup
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        # Animation timer
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.update_animations)
        self.animation_timer.start(50)  # 20 FPS

    def set_cell_size(self, size: int):
        """Set the size of board cells."""
        self.cell_size = max(20, size)  # Minimum size of 20
        self.update_geometry()
        self.update()

    def update_geometry(self):
        """Update widget geometry based on board size."""
        board_width = self.game.board_size[1] * self.cell_size + 2 * self.board_margin
        board_height = self.game.board_size[0] * self.cell_size + 2 * self.board_margin

        # Add extra space for coordinates if enabled
        if self.show_coordinates:
            board_width += self.cell_size
            board_height += self.cell_size

        self.setMinimumSize(board_width, board_height)
        self.update()

    def position_to_point(self, position: Position) -> QPoint:
        """Convert board position to widget coordinates."""
        x = self.board_margin
        y = self.board_margin

        if self.show_coordinates:
            x += self.cell_size
            y += self.cell_size

        x += position.col * self.cell_size + self.cell_size // 2
        y += position.row * self.cell_size + self.cell_size // 2

        return QPoint(x, y)

    def point_to_position(self, point: QPoint) -> Optional[Position]:
        """Convert widget coordinates to board position."""
        x = point.x() - self.board_margin
        y = point.y() - self.board_margin

        if self.show_coordinates:
            x -= self.cell_size
            y -= self.cell_size

        if x < 0 or y < 0:
            return None

        col = x // self.cell_size
        row = y // self.cell_size

        if 0 <= row < self.game.board_size[0] and 0 <= col < self.game.board_size[1]:
            return Position(row, col)

        return None

    def get_board_rect(self) -> QRectF:
        """Get the rectangle containing the actual board."""
        x = self.board_margin
        y = self.board_margin

        if self.show_coordinates:
            x += self.cell_size
            y += self.cell_size

        width = self.game.board_size[1] * self.cell_size
        height = self.game.board_size[0] * self.cell_size

        return QRectF(x, y, width, height)

    def paintEvent(self, event):
        """Paint the game board."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw background with gradient
        self.draw_background(painter)

        if self.show_coordinates:
            self.draw_coordinates(painter)

        # Draw board
        self.draw_board_grid(painter)

        # Draw game pieces
        self.draw_game_pieces(painter)

        # Draw highlights and effects
        if self.selected_position:
            self.draw_selection_highlight(painter)

        if self.highlight_valid_moves and self.valid_moves:
            self.draw_valid_moves(painter)

        if self.hovered_position:
            self.draw_hover_effect(painter)

        if self.last_move:
            self.draw_last_move_highlight(painter)

        # Draw animations
        if self.animation_enabled:
            self.draw_animations(painter)

    def draw_background(self, painter: QPainter):
        """Draw the background with gradient."""
        GraphicsUtils.draw_gradient_background(painter, self.rect(),
                                              self.colors['background_gradient_top'],
                                              self.colors['background_gradient_bottom'])

    def draw_coordinates(self, painter: QPainter):
        """Draw board coordinates."""
        painter.setPen(QPen(self.colors['coordinate']))
        font = QFont()
        font.setPointSize(10)
        painter.setFont(font)

        # Column letters
        for col in range(self.game.board_size[1]):
            x = self.board_margin + (col + 0.5) * self.cell_size
            if self.show_coordinates:
                x += self.cell_size

            y = self.board_margin + self.cell_size // 2
            painter.drawText(int(x - 10), y, 20, 20, Qt.AlignmentFlag.AlignCenter,
                           chr(65 + col))  # A, B, C, ...

        # Row numbers
        for row in range(self.game.board_size[0]):
            x = self.board_margin + self.cell_size // 2
            y = self.board_margin + (row + 0.5) * self.cell_size
            if self.show_coordinates:
                y += self.cell_size

            painter.drawText(x - 10, int(y - 10), 20, 20, Qt.AlignmentFlag.AlignCenter,
                           str(row + 1))

    def draw_board_grid(self, painter: QPainter):
        """Draw the board grid lines."""
        board_rect = self.get_board_rect()

        painter.setPen(QPen(self.colors['grid'], 2))

        # Draw grid lines
        for i in range(self.game.board_size[0] + 1):
            y = board_rect.top() + i * self.cell_size
            painter.drawLine(int(board_rect.left()), int(y), int(board_rect.right()), int(y))

        for i in range(self.game.board_size[1] + 1):
            x = board_rect.left() + i * self.cell_size
            painter.drawLine(int(x), int(board_rect.top()), int(x), int(board_rect.bottom()))

        # Draw board border
        painter.setPen(QPen(self.colors['grid'], 3))
        painter.drawRect(board_rect)

    def draw_game_pieces(self, painter: QPainter):
        """Draw the game pieces based on the game representation."""
        board_rep = self.game.get_board_representation()

        # Handle different game types
        game_name = type(self.game).__name__

        if "Amazon" in game_name:
            self.draw_amazon_pieces(painter, board_rep)
        elif "Gomoku" in game_name:
            self.draw_gomoku_pieces(painter, board_rep)
        elif "Chinese" in game_name:
            self.draw_chinese_chess_pieces(painter, board_rep)
        elif "Chushogi" in game_name:
            self.draw_chushogi_pieces(painter, board_rep)
        elif "Chinese" in game_name:
            self.draw_chinese_chess_pieces(painter, board_rep)
        elif "Chushogi" in game_name:
            self.draw_chushogi_pieces(painter, board_rep)
        else:
            # Generic drawing for other games
            self.draw_generic_pieces(painter, board_rep)

    def get_arrow_owner(self, row: int, col: int) -> Optional[Player]:
        """Determine which player shot an arrow at this position."""
        if not hasattr(self.game, 'get_move_history') or not self.game.get_move_history():
            return None

        from games.amazon_game import AmazonMove
        move_history = self.game.get_move_history()

        # Check moves in reverse order (most recent first)
        for move in reversed(move_history):
            if isinstance(move, AmazonMove) and move.arrow_shot:
                if move.arrow_shot.row == row and move.arrow_shot.col == col:
                    return move.player

        return None

    def draw_amazon_pieces(self, painter: QPainter, board_rep):
        """Draw Amazon's Game pieces."""
        from games.amazon_game import AmazonGame

        piece_radius = self.cell_size // 3

        for row in range(self.game.board_size[0]):
            for col in range(self.game.board_size[1]):
                piece_type = board_rep[row, col]
                if piece_type == AmazonGame.EMPTY:
                    continue

                center = self.position_to_point(Position(row, col))

                if piece_type == AmazonGame.ARROW:
                    # Draw arrow with player-specific color
                    # Find which player shot this arrow by checking move history
                    arrow_player = self.get_arrow_owner(row, col)

                    if arrow_player == Player.PLAYER1:
                        # Player 1 arrow - white with red X
                        arrow_color = self.colors['player1']
                        border_color = QColor(200, 0, 0)  # Red border
                        x_color = QColor(150, 0, 0)  # Dark red X
                    elif arrow_player == Player.PLAYER2:
                        # Player 2 arrow - black with blue X
                        arrow_color = self.colors['player2']
                        border_color = QColor(0, 0, 200)  # Blue border
                        x_color = QColor(0, 0, 150)  # Dark blue X
                    else:
                        # Default arrow (fallback)
                        arrow_color = self.colors['blocked']
                        border_color = self.colors['grid']
                        x_color = QColor(100, 100, 100)  # Gray X

                    # Draw arrow square
                    rect_size = int(self.cell_size * 0.7)
                    rect_x = center.x() - rect_size // 2
                    rect_y = center.y() - rect_size // 2

                    painter.setBrush(QBrush(arrow_color))
                    painter.setPen(QPen(border_color, 2))
                    painter.drawRect(rect_x, rect_y, rect_size, rect_size)

                    # Draw X pattern to indicate arrow
                    painter.setPen(QPen(x_color, 3))
                    x_margin = rect_size // 4
                    painter.drawLine(rect_x + x_margin, rect_y + x_margin,
                                   rect_x + rect_size - x_margin, rect_y + rect_size - x_margin)
                    painter.drawLine(rect_x + rect_size - x_margin, rect_y + x_margin,
                                   rect_x + x_margin, rect_y + rect_size - x_margin)

                    # Add small arrow symbol in center
                    arrow_symbol_size = rect_size // 6
                    painter.setPen(QPen(x_color, 2))
                    painter.drawLine(center.x() - arrow_symbol_size, center.y() - arrow_symbol_size,
                                   center.x() + arrow_symbol_size, center.y() + arrow_symbol_size)
                    painter.drawLine(center.x() - arrow_symbol_size, center.y() + arrow_symbol_size,
                                   center.x() + arrow_symbol_size, center.y() - arrow_symbol_size)

                elif piece_type == AmazonGame.AMAZON1:
                    # Draw player 1 amazon (white queen-like piece)
                    painter.setBrush(QBrush(self.colors['player1']))
                    painter.setPen(QPen(self.colors['player1_border'], 2))
                    GraphicsUtils.draw_circular_piece(painter, center, piece_radius, filled=True)

                    # Draw crown symbol
                    painter.setPen(QPen(self.colors['player1_border'], 2))
                    GraphicsUtils.draw_crown(painter, center, piece_radius // 2)

                elif piece_type == AmazonGame.AMAZON2:
                    # Draw player 2 amazon (black queen-like piece)
                    painter.setBrush(QBrush(self.colors['player2']))
                    painter.setPen(QPen(self.colors['player2_border'], 2))
                    GraphicsUtils.draw_circular_piece(painter, center, piece_radius, filled=True)

                    # Draw crown symbol
                    painter.setPen(QPen(self.colors['player2_border'], 2))
                    GraphicsUtils.draw_crown(painter, center, piece_radius // 2)

    def draw_gomoku_pieces(self, painter: QPainter, board_rep):
        """Draw Gomoku stones."""
        from games.gomoku_game import GomokuGame

        piece_radius = self.cell_size // 3

        for row in range(self.game.board_size[0]):
            for col in range(self.game.board_size[1]):
                piece_type = board_rep[row, col]
                if piece_type == GomokuGame.EMPTY:
                    continue

                center = self.position_to_point(Position(row, col))

                if piece_type == GomokuGame.STONE1:
                    # Draw black stone
                    painter.setBrush(QBrush(self.colors['player2']))
                    painter.setPen(QPen(self.colors['player2_border'], 1))
                    GraphicsUtils.draw_circular_piece(painter, center, piece_radius, filled=True)

                elif piece_type == GomokuGame.STONE2:
                    # Draw white stone
                    painter.setBrush(QBrush(self.colors['player1']))
                    painter.setPen(QPen(self.colors['player1_border'], 1))
                    GraphicsUtils.draw_circular_piece(painter, center, piece_radius, filled=True)

    def draw_chinese_chess_pieces(self, painter: QPainter, board_rep):
        """Draw Chinese Chess pieces with Chinese characters."""
        from games.chinese_chess_game import ChineseChessGame

        piece_radius = self.cell_size // 3

        # Chinese characters for pieces
        piece_chars = {
            ChineseChessGame.GENERAL: '将',
            ChineseChessGame.ADVISOR: '士',
            ChineseChessGame.ELEPHANT: '象',
            ChineseChessGame.HORSE: '马',
            ChineseChessGame.CHARIOT: '车',
            ChineseChessGame.CANNON: '炮',
            ChineseChessGame.SOLDIER: '兵',
            -ChineseChessGame.GENERAL: '帅',
            -ChineseChessGame.ADVISOR: '仕',
            -ChineseChessGame.ELEPHANT: '相',
            -ChineseChessGame.HORSE: '馬',
            -ChineseChessGame.CHARIOT: '車',
            -ChineseChessGame.CANNON: '砲',
            -ChineseChessGame.SOLDIER: '卒'
        }

        for row in range(self.game.board_size[0]):
            for col in range(self.game.board_size[1]):
                piece_value = board_rep[row, col]
                if piece_value == ChineseChessGame.EMPTY:
                    continue

                center = self.position_to_point(Position(row, col))

                # Set colors based on player
                if piece_value > 0:  # Player 1 (red)
                    painter.setBrush(QBrush(self.colors['player1']))
                    painter.setPen(QPen(self.colors['player1_border'], 2))
                else:  # Player 2 (black)
                    painter.setBrush(QBrush(self.colors['player2']))
                    painter.setPen(QPen(self.colors['player2_border'], 2))

                # Draw circular piece
                GraphicsUtils.draw_circular_piece(painter, center, piece_radius, filled=True)

                # Draw Chinese character
                char = piece_chars.get(piece_value, '?')
                painter.setPen(QPen(Qt.GlobalColor.white if piece_value > 0 else Qt.GlobalColor.white, 1))
                font = painter.font()
                font.setBold(True)
                font.setPixelSize(piece_radius)
                painter.setFont(font)

                # Draw character in center
                text_rect = painter.boundingRect(center.x() - piece_radius, center.y() - piece_radius,
                                               piece_radius * 2, piece_radius * 2,
                                               Qt.AlignmentFlag.AlignCenter, char)
                painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, char)

    def draw_chushogi_pieces(self, painter: QPainter, board_rep):
        """Draw Chu Shogi pieces with Japanese characters."""
        from games.chushogi_game import ChuShogiGame

        piece_radius = self.cell_size // 3

        # Japanese characters for pieces (simplified)
        piece_chars = {
            ChuShogiGame.KING: '王',
            ChuShogiGame.GENERAL: '将',
            ChuShogiGame.CHARIOT: '車',
            ChuShogiGame.HORSE: '馬',
            ChuShogiGame.ELEPHANT: '象',
            ChuShogiGame.ADVVISOR: '士',
            ChuShogiGame.SOLDIER: '兵',
            # Add more piece types as needed for Chu Shogi
            -ChuShogiGame.KING: '玉',
            -ChuShogiGame.GENERAL: '帥',
            -ChuShogiGame.CHARIOT: '飛',
            -ChuShogiGame.HORSE: '马',
            -ChuShogiGame.ELEPHANT: '相',
            -ChuShogiGame.ADVVISOR: '仕',
            -ChuShogiGame.SOLDIER: '卒'
        }

        for row in range(self.game.board_size[0]):
            for col in range(self.game.board_size[1]):
                piece_value = board_rep[row, col]
                if piece_value == ChuShogiGame.EMPTY:
                    continue

                center = self.position_to_point(Position(row, col))

                # Set colors based on player
                if piece_value > 0:  # Player 1
                    painter.setBrush(QBrush(self.colors['player1']))
                    painter.setPen(QPen(self.colors['player1_border'], 2))
                else:  # Player 2
                    painter.setBrush(QBrush(self.colors['player2']))
                    painter.setPen(QPen(self.colors['player2_border'], 2))

                # Draw piece (pentagonal shape for Chu Shogi)
                points = []
                for i in range(5):
                    angle = i * 72 - 90  # Start from top
                    x = center.x() + piece_radius * 0.8 * math.cos(math.radians(angle))
                    y = center.y() + piece_radius * 0.8 * math.sin(math.radians(angle))
                    points.append(QPointF(x, y))
                painter.drawPolygon(QPolygonF(points))

                # Draw Japanese character
                char = piece_chars.get(piece_value, '?')
                painter.setPen(QPen(Qt.GlobalColor.white, 1))
                font = painter.font()
                font.setBold(True)
                font.setPixelSize(int(piece_radius * 0.7))
                painter.setFont(font)

                # Draw character in center
                text_rect = painter.boundingRect(center.x() - piece_radius, center.y() - piece_radius,
                                               piece_radius * 2, piece_radius * 2,
                                               Qt.AlignmentFlag.AlignCenter, char)
                painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, char)

    def draw_generic_pieces(self, painter: QPainter, board_rep):
        """Draw generic pieces for unknown game types."""
        piece_radius = self.cell_size // 3

        for row in range(self.game.board_size[0]):
            for col in range(self.game.board_size[1]):
                piece_value = board_rep[row, col]
                if piece_value == 0:  # Assuming 0 is empty
                    continue

                center = self.position_to_point(Position(row, col))

                # Different colors for different values
                if piece_value == 1:
                    painter.setBrush(QBrush(self.colors['player1']))
                    painter.setPen(QPen(self.colors['player1_border'], 2))
                elif piece_value == 2:
                    painter.setBrush(QBrush(self.colors['player2']))
                    painter.setPen(QPen(self.colors['player2_border'], 2))
                else:
                    painter.setBrush(QBrush(QColor(128, 128, 128)))
                    painter.setPen(QPen(QColor(64, 64, 64), 2))

                GraphicsUtils.draw_circular_piece(painter, center, piece_radius, filled=True)

    def draw_selection_highlight(self, painter: QPainter):
        """Draw highlight for selected position."""
        center = self.position_to_point(self.selected_position)
        painter.setBrush(QBrush(self.colors['selected']))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, self.cell_size // 3, self.cell_size // 3)

    def draw_valid_moves(self, painter: QPainter):
        """Draw highlights for valid moves."""
        painter.setBrush(QBrush(self.colors['valid_move']))
        painter.setPen(Qt.PenStyle.NoPen)

        for move in self.valid_moves:
            position = self._get_move_position(move)
            if position:
                center = self.position_to_point(position)
                painter.drawEllipse(center, self.cell_size // 6, self.cell_size // 6)

    def draw_hover_effect(self, painter: QPainter):
        """Draw hover effect."""
        center = self.position_to_point(self.hovered_position)
        painter.setBrush(QBrush(self.colors['hover']))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, self.cell_size // 4, self.cell_size // 4)

    def draw_last_move_highlight(self, painter: QPainter):
        """Draw highlight for last move."""
        game_name = type(self.game).__name__

        if "Amazon" in game_name and self.last_move:
            # Highlight both amazon move positions
            amazon_move = self.last_move
            painter.setBrush(QBrush(self.colors['last_move']))
            painter.setPen(Qt.PenStyle.NoPen)

            # From position
            center1 = self.position_to_point(amazon_move.amazon_from)
            painter.drawEllipse(center1, self.cell_size // 5, self.cell_size // 5)

            # To position
            center2 = self.position_to_point(amazon_move.amazon_to)
            painter.drawEllipse(center2, self.cell_size // 5, self.cell_size // 5)

            # Arrow target
            center3 = self.position_to_point(amazon_move.arrow_shot)
            painter.drawEllipse(center3, self.cell_size // 6, self.cell_size // 6)

        elif "Gomoku" in game_name and self.last_move:
            # Highlight last stone placed
            center = self.position_to_point(self.last_move.position)
            painter.setBrush(QBrush(self.colors['last_move']))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(center, self.cell_size // 4, self.cell_size // 4)

    def draw_animations(self, painter: QPainter):
        """Draw ongoing animations."""
        # This would be implemented for smooth piece movement animations
        pass

    def _get_move_position(self, move: Move) -> Optional[Position]:
        """Extract the position from a move based on game type."""
        game_name = type(self.game).__name__

        if "Amazon" in game_name:
            return move.amazon_to
        elif "Gomoku" in game_name:
            return move.position
        else:
            # Generic extraction - this would need to be adapted
            return None

    def mousePressEvent(self, event: QMouseEvent):
        """Handle mouse press events."""
        if event.button() == Qt.MouseButton.LeftButton:
            position = self.point_to_position(event.pos())
            if position:
                self.handle_position_click(position)

    def mouseMoveEvent(self, event: QMouseEvent):
        """Handle mouse move events."""
        position = self.point_to_position(event.pos())
        if position != self.hovered_position:
            self.hovered_position = position
            self.hover_position_changed.emit(position)
            self.update()

    def wheelEvent(self, event: QWheelEvent):
        """Handle wheel events for zooming."""
        delta = event.angleDelta().y()
        if delta > 0:
            self.set_cell_size(self.cell_size + 5)
        elif delta < 0:
            self.set_cell_size(self.cell_size - 5)

    def handle_position_click(self, position: Position):
        """Handle clicking on a board position."""
        # Emit position_clicked signal for GameWidget to handle
        self.position_clicked.emit(position)

    def set_selected_position(self, position: Optional[Position]):
        """Set the currently selected position."""
        self.selected_position = position
        self.update()

    def set_valid_moves(self, moves: List[Move]):
        """Set the list of valid moves to highlight."""
        self.valid_moves = moves
        self.update()

    def set_last_move(self, move: Optional[Move]):
        """Set the last move to highlight."""
        self.last_move = move
        self.update()

    def update_animations(self):
        """Update ongoing animations."""
        # Update any active animations
        if self.move_animations:
            self.update()

    def set_colors(self, color_scheme: Dict[str, QColor]):
        """Set custom colors."""
        self.colors.update(color_scheme)
        self.update()

    def reset_highlights(self):
        """Clear all highlights."""
        self.selected_position = None
        self.valid_moves = []
        self.hovered_position = None
        self.update()

    # DEBUG INTERFACES - 后门接口
    def get_debug_info(self) -> Dict[str, Any]:
        """获取调试信息 - Get debug information for backdoor access"""
        game = self.game
        return {
            'game_name': game.__class__.__name__,
            'board_size': game.board_size,
            'current_player': game.current_player.value if game.current_player else None,
            'game_state': game.game_state.value if game.game_state else None,
            'move_count': len(game.move_history),
            'selected_position': (int(self.selected_position.row), int(self.selected_position.col)) if self.selected_position else None,
            'valid_moves_count': len(self.valid_moves),
            'hovered_position': (int(self.hovered_position.row), int(self.hovered_position.col)) if self.hovered_position else None,
            'cell_size': self.cell_size,
            'board_margin': self.board_margin
        }

    def get_board_raw(self) -> Any:
        """获取原始棋盘数据 - Get raw board data for analysis"""
        return self.game.get_board_representation()

    def get_move_history(self) -> List[Dict[str, Any]]:
        """获取移动历史 - Get move history for analysis"""
        history = []
        for i, move in enumerate(self.game.move_history):
            if hasattr(move, 'amazon_from'):  # AmazonMove
                history.append({
                    'move_number': i,
                    'player': move.player.value if move.player else None,
                    'type': 'AmazonMove',
                    'from': (int(move.amazon_from.row), int(move.amazon_from.col)) if move.amazon_from else None,
                    'to': (int(move.amazon_to.row), int(move.amazon_to.col)) if move.amazon_to else None,
                    'arrow_shot': (int(move.arrow_shot.row), int(move.arrow_shot.col)) if move.arrow_shot else None
                })
            elif hasattr(move, 'position'):  # Single position move
                history.append({
                    'move_number': i,
                    'player': move.player.value if move.player else None,
                    'type': 'PositionMove',
                    'position': (int(move.position.row), int(move.position.col)) if move.position else None
                })
            else:  # Generic move
                history.append({
                    'move_number': i,
                    'player': move.player.value if move.player else None,
                    'type': 'GenericMove',
                    'data': str(move)
                })
        return history

    def get_valid_moves_debug(self) -> List[Dict[str, Any]]:
        """获取当前玩家的所有有效移动 - Get all valid moves for current player"""
        moves = self.game.get_valid_moves()
        debug_moves = []
        for move in moves:
            if hasattr(move, 'amazon_from'):  # AmazonMove
                debug_moves.append({
                    'player': move.player.value if move.player else None,
                    'from': (int(move.amazon_from.row), int(move.amazon_from.col)) if move.amazon_from else None,
                    'to': (int(move.amazon_to.row), int(move.amazon_to.col)) if move.amazon_to else None,
                    'arrow_shot': (int(move.arrow_shot.row), int(move.arrow_shot.col)) if move.arrow_shot else None
                })
            elif hasattr(move, 'position'):  # Single position move
                debug_moves.append({
                    'player': move.player.value if move.player else None,
                    'position': (int(move.position.row), int(move.position.col)) if move.position else None
                })
        return debug_moves

    def make_debug_move(self, move_data: Dict[str, Any]) -> bool:
        """执行调试移动 - Make a debug move from backdoor"""
        try:
            from core.game_base import Player
            player = Player(move_data.get('player', self.game.current_player.value))

            if move_data.get('type') == 'AmazonMove':
                from core.game_base import Position
                from games.amazon_game import AmazonMove
                amazon_move = AmazonMove(
                    player,
                    Position(*move_data['from']),
                    Position(*move_data['to']),
                    Position(*move_data['arrow_shot']) if move_data.get('arrow_shot') else None
                )
                return self.game.make_move(amazon_move)
            elif move_data.get('type') == 'PositionMove':
                from core.game_base import Position, Move
                pos_move = Move(player, Position(*move_data['position']))
                return self.game.make_move(pos_move)
        except Exception as e:
            print(f"Debug move failed: {e}")
        return False

    def export_game_state(self) -> str:
        """导出游戏状态 - Export game state for external analysis"""
        import json
        debug_info = self.get_debug_info()
        debug_info['board_raw'] = self.get_board_raw().tolist() if hasattr(self.get_board_raw(), 'tolist') else str(self.get_board_raw())
        debug_info['move_history'] = self.get_move_history()
        debug_info['valid_moves'] = self.get_valid_moves_debug()
        return json.dumps(debug_info, indent=2, ensure_ascii=False)

    def set_debug_mode(self, enabled: bool):
        """设置调试模式 - Enable/disable debug mode with visual indicators"""
        self.debug_mode = enabled
        if enabled:
            # Add visual debug indicators
            self.set_colors({
                **self.colors,
                'debug_border': QColor(255, 0, 255, 128),  # Magenta border
                'debug_text': QColor(255, 0, 255)  # Magenta text
            })
        else:
            # Reset to normal colors
            self.set_colors({
                'background': QColor(240, 217, 181),
                'grid': QColor(0, 0, 0),
                'text': QColor(0, 0, 0),
                'highlight': QColor(255, 255, 0, 128),
                'valid_move': QColor(0, 255, 0, 64),
                'hover': QColor(0, 0, 255, 128),
                'last_move': QColor(255, 165, 0, 128),
                'player1': QColor(255, 255, 255),
                'player2': QColor(0, 0, 0)
            })
        self.update()