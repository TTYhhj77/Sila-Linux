# SPDX-License-Identifier: GPL-3.0-or-later
"""
Sila Linux — Minimalist Monochrome Stroke Icons (QPainter)
Clean 1.5px stroke desktop icons inspired by Breeze / Adwaita.
No emojis, no external icon-theme dependency, crisp at any HiDPI scale.
"""

from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap, QPolygonF


def render_icon(name: str, color: str = "#3B4252", size: int = 18) -> QIcon:
    """Render a crisp 2x-supersampled QIcon for HiDPI displays."""
    px = QPixmap(size * 2, size * 2)
    px.setDevicePixelRatio(2.0)
    px.fill(Qt.GlobalColor.transparent)

    p = QPainter(px)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    pen = QPen(QColor(color), 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)

    s = float(size)
    # Normalize coordinate space to 24x24
    p.scale(s / 24.0, s / 24.0)

    if name == "home":
        p.drawPolyline(QPolygonF([QPointF(3, 10.5), QPointF(12, 3), QPointF(21, 10.5)]))
        p.drawPolyline(QPolygonF([QPointF(5.5, 9), QPointF(5.5, 20), QPointF(18.5, 20), QPointF(18.5, 9)]))
        p.drawRect(QRectF(10, 14, 4, 6))

    elif name == "globe":
        p.drawEllipse(QRectF(3, 3, 18, 18))
        p.drawEllipse(QRectF(8, 3, 8, 18))
        p.drawLine(QPointF(3.5, 12), QPointF(20.5, 12))

    elif name == "terminal":
        p.drawRoundedRect(QRectF(3, 4, 18, 16), 2.5, 2.5)
        p.drawPolyline(QPolygonF([QPointF(7, 9.5), QPointF(10.5, 12.5), QPointF(7, 15.5)]))
        p.drawLine(QPointF(12.5, 15.5), QPointF(17, 15.5))

    elif name == "box":
        p.drawPolygon(QPolygonF([QPointF(12, 3), QPointF(20, 7.5), QPointF(12, 12), QPointF(4, 7.5)]))
        p.drawPolyline(QPolygonF([QPointF(4, 7.5), QPointF(4, 16.5), QPointF(12, 21), QPointF(20, 16.5), QPointF(20, 7.5)]))
        p.drawLine(QPointF(12, 12), QPointF(12, 21))

    elif name == "sliders":
        p.drawLine(QPointF(4, 7), QPointF(20, 7))
        p.drawLine(QPointF(4, 12), QPointF(20, 12))
        p.drawLine(QPointF(4, 17), QPointF(20, 17))
        p.setBrush(QColor(color))
        p.drawEllipse(QRectF(7, 5, 4, 4))
        p.drawEllipse(QRectF(14, 10, 4, 4))
        p.drawEllipse(QRectF(9, 15, 4, 4))

    elif name == "chip":
        p.drawRoundedRect(QRectF(6, 6, 12, 12), 2, 2)
        p.drawRect(QRectF(9.5, 9.5, 5, 5))
        for pos in (9, 15):
            p.drawLine(QPointF(pos, 3), QPointF(pos, 6))
            p.drawLine(QPointF(pos, 18), QPointF(pos, 21))
            p.drawLine(QPointF(3, pos), QPointF(6, pos))
            p.drawLine(QPointF(18, pos), QPointF(21, pos))

    elif name == "wifi":
        p.drawArc(QRectF(3, 6, 18, 18), 45 * 16, 90 * 16)
        p.drawArc(QRectF(6.5, 9.5, 11, 11), 45 * 16, 90 * 16)
        p.drawArc(QRectF(10, 13, 4, 4), 45 * 16, 90 * 16)
        p.setBrush(QColor(color))
        p.drawEllipse(QRectF(11.1, 17.5, 1.8, 1.8))

    elif name == "check":
        p.drawPolyline(QPolygonF([QPointF(5, 12.5), QPointF(10, 17.5), QPointF(19, 7)]))

    elif name == "info":
        p.drawEllipse(QRectF(3.5, 3.5, 17, 17))
        p.drawLine(QPointF(12, 11), QPointF(12, 16.5))
        p.setBrush(QColor(color))
        p.drawEllipse(QRectF(11.3, 7.5, 1.4, 1.4))

    elif name == "refresh":
        p.drawArc(QRectF(4, 4, 16, 16), 35 * 16, 290 * 16)
        p.drawPolyline(QPolygonF([QPointF(16.5, 4.5), QPointF(20, 6), QPointF(18.5, 9.5)]))

    elif name == "sun":
        p.drawEllipse(QRectF(8, 8, 8, 8))
        for pt1, pt2 in [
            ((12, 3), (12, 5.5)), ((12, 18.5), (12, 21)),
            ((3, 12), (5.5, 12)), ((18.5, 12), (21, 12)),
            ((5.6, 5.6), (7.3, 7.3)), ((16.7, 16.7), (18.4, 18.4)),
            ((18.4, 5.6), (16.7, 7.3)), ((7.3, 16.7), (5.6, 18.4)),
        ]:
            p.drawLine(QPointF(*pt1), QPointF(*pt2))

    elif name == "moon":
        from PyQt6.QtGui import QPainterPath
        path = QPainterPath()
        path.moveTo(19.5, 14.5)
        path.arcTo(QRectF(4, 4, 16, 16), -20, -250)
        path.arcTo(QRectF(9, 3, 12, 12), 165, 110)
        path.closeSubpath()
        p.drawPath(path)

    elif name == "chevron_right":
        p.drawPolyline(QPolygonF([QPointF(9, 6), QPointF(15, 12), QPointF(9, 18)]))

    p.end()
    return QIcon(px)
