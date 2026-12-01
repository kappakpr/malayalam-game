# Malayalam Games — Letter Tracing Drawing Canvas
# Game Concept by "Kududu & Kukudu"
# Copyright (C) 2026 Kududu & Kukudu
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QWidget


class TracingCanvas(QWidget):
    """Interactive drawing pad with a ghosted Malayalam guide character."""

    def __init__(self, ml_font_family: str, parent=None):
        super().__init__(parent)
        self.setMinimumSize(280, 220)
        self.ml_font_family = ml_font_family
        self.guide_char = "അ"
        self.pen_color = QColor("#E65100")
        self.pen_width = 18
        self.last_point = QPoint()
        self.drawing = False
        self._dpr = max(1.0, float(self.devicePixelRatioF()))
        self.canvas_pixmap = self._make_pixmap(640, 380, self._dpr)
        self.canvas_pixmap.fill(Qt.transparent)

    @staticmethod
    def _make_pixmap(width: int, height: int, dpr: float) -> QPixmap:
        px_w = max(1, int(round(width * dpr)))
        px_h = max(1, int(round(height * dpr)))
        pix = QPixmap(px_w, px_h)
        pix.setDevicePixelRatio(dpr)
        return pix

    def set_character(self, char: str):
        self.guide_char = char
        self.clear_drawing()

    def set_pen_color(self, hex_color: str):
        self.pen_color = QColor(hex_color)

    def clear_drawing(self):
        self.canvas_pixmap.fill(Qt.transparent)
        self.update()

    def _draw_segment(self, start: QPoint, end: QPoint):
        painter = QPainter(self.canvas_pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(
            self.pen_color,
            self.pen_width,
            Qt.SolidLine,
            Qt.RoundCap,
            Qt.RoundJoin,
        )
        painter.setPen(pen)
        painter.drawLine(start, end)
        painter.end()

    def resizeEvent(self, event):
        w = event.size().width()
        h = event.size().height()
        if w > 0 and h > 0:
            dpr = max(1.0, float(self.devicePixelRatioF()))
            new_pix = self._make_pixmap(w, h, dpr)
            new_pix.fill(Qt.transparent)
            painter = QPainter(new_pix)
            painter.setRenderHint(QPainter.SmoothPixmapTransform)
            painter.drawPixmap(0, 0, self.canvas_pixmap)
            painter.end()
            self.canvas_pixmap = new_pix
            self._dpr = dpr
        super().resizeEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            pos = event.position().toPoint()
            self.last_point = pos
            self.drawing = True
            self._draw_segment(pos, pos)
            self.update()

    def mouseMoveEvent(self, event):
        if (event.buttons() & Qt.LeftButton) and self.drawing:
            current = event.position().toPoint()
            self._draw_segment(self.last_point, current)
            self.last_point = current
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drawing = False

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)

        w = self.width()
        h = self.height()

        rect = self.rect().adjusted(6, 6, -6, -6)
        painter.setBrush(QColor("#FFFDF7"))
        painter.setPen(QPen(QColor("#FFB74D"), 3, Qt.DashLine))
        painter.drawRoundedRect(rect, 20, 20)

        mid_y = int(h * 0.5 + min(55, h * 0.14))
        margin_x = min(40, max(16, w // 12))
        painter.setPen(QPen(QColor("#E0E0E0"), 2, Qt.DotLine))
        painter.drawLine(margin_x, mid_y, max(margin_x + 1, w - margin_x), mid_y)

        guide_size = max(56, min(165, int(min(w, h) * 0.44)))
        guide_font = QFont(self.ml_font_family, guide_size, QFont.Bold)
        painter.setFont(guide_font)
        painter.setPen(QColor("#DCE6F2"))
        painter.drawText(QRect(0, 0, w, h), Qt.AlignCenter, self.guide_char)

        painter.drawPixmap(0, 0, self.canvas_pixmap)
        painter.end()