"""
Graphics utilities for drawing common shapes and effects.
"""

from typing import Tuple
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QLinearGradient, QPen, QBrush, QPainterPath


class GraphicsUtils:
    """Utility class for common drawing operations."""

    @staticmethod
    def draw_circular_piece(painter: QPainter, center: QPointF, radius: int,
                           filled: bool = True, gradient: bool = False):
        """Draw a circular game piece."""
        if gradient:
            # Create radial gradient
            gradient = QLinearGradient(
                center.x() - radius, center.y() - radius,
                center.x() + radius, center.y() + radius
            )
            brush = QBrush(gradient)
        else:
            brush = painter.brush()

        if filled:
            painter.setBrush(brush)
            painter.setPen(painter.pen())
        else:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(painter.pen())

        painter.drawEllipse(center, radius, radius)

    @staticmethod
    def draw_crown(painter: QPainter, center: QPointF, size: int):
        """Draw a simple crown symbol."""
        path = QPainterPath()
        x, y = center.x(), center.y()

        # Crown shape
        path.moveTo(x - size, y + size // 2)
        path.lineTo(x - size, y)
        path.lineTo(x - size // 2, y - size // 2)
        path.lineTo(x, y)
        path.lineTo(x + size // 2, y - size // 2)
        path.lineTo(x + size, y)
        path.lineTo(x + size, y + size // 2)
        path.closeSubpath()

        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)

    @staticmethod
    def draw_gradient_background(painter: QPainter, rect: QRectF,
                               top_color: QColor, bottom_color: QColor):
        """Draw a gradient background."""
        gradient = QLinearGradient(rect.topLeft().x(), rect.topLeft().y(),
                                  rect.bottomLeft().x(), rect.bottomLeft().y())
        gradient.setColorAt(0, top_color)
        gradient.setColorAt(1, bottom_color)

        painter.fillRect(rect, gradient)

    @staticmethod
    def draw_shadow(painter: QPainter, rect: QRectF, offset: int = 3,
                   blur_radius: int = 5, color: QColor = None):
        """Draw a shadow effect."""
        if color is None:
            color = QColor(0, 0, 0, 100)  # Semi-transparent black

        shadow_rect = rect.translated(offset, offset)
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(shadow_rect, blur_radius, blur_radius)

    @staticmethod
    def draw_glow_effect(painter: QPainter, center: QPointF, radius: int,
                        color: QColor = None, intensity: float = 0.5):
        """Draw a glow effect around a point."""
        if color is None:
            color = QColor(255, 255, 100)  # Yellow glow

        # Draw multiple circles with decreasing opacity
        for i in range(5):
            glow_radius = radius + i * 3
            glow_color = QColor(color)
            glow_color.setAlphaF(intensity * (1 - i / 5))
            painter.setBrush(QBrush(glow_color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(center, glow_radius, glow_radius)

    @staticmethod
    def draw_star(painter: QPainter, center: QPointF, outer_radius: int,
                 inner_radius: int = None, points: int = 5):
        """Draw a star shape."""
        if inner_radius is None:
            inner_radius = outer_radius // 2

        path = QPainterPath()
        x, y = center.x(), center.y()

        for i in range(points * 2):
            angle = 3.14159 * i / points
            if i % 2 == 0:
                r = outer_radius
            else:
                r = inner_radius

            px = x + r * angle.cos() if hasattr(angle, 'cos') else x + r * 1  # Fallback
            py = y + r * angle.sin() if hasattr(angle, 'sin') else y + r * 0

            if i == 0:
                path.moveTo(px, py)
            else:
                path.lineTo(px, py)

        path.closeSubpath()
        painter.drawPath(path)

    @staticmethod
    def draw_arrow(painter: QPainter, start: QPointF, end: QPointF,
                   head_size: int = 10, color: QColor = None):
        """Draw an arrow from start to end."""
        if color is None:
            color = QColor(255, 0, 0)  # Red arrow

        painter.setPen(QPen(color, 2))
        painter.drawLine(start, end)

        # Calculate arrow head
        dx = end.x() - start.x()
        dy = end.y() - start.y()
        length = (dx * dx + dy * dy) ** 0.5

        if length > 0:
            # Normalize direction
            dx /= length
            dy /= length

            # Arrow head points
            head1 = QPointF(
                end.x() - head_size * (dx + dy),
                end.y() - head_size * (dy - dx)
            )
            head2 = QPointF(
                end.x() - head_size * (dx - dy),
                end.y() - head_size * (dy + dx)
            )

            # Draw arrow head
            painter.drawLine(end, head1)
            painter.drawLine(end, head2)