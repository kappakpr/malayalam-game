# Malayalam Games — Letter Tracing Mode Page
# Game Concept by "Kududu & Kukudu"
# Copyright (C) 2026 Kududu & Kukudu
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QButtonGroup,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from .tracing_canvas import TracingCanvas


class TracingPage(QWidget):
    """Interactive Malayalam character tracing screen."""

    PEN_COLORS = [
        ("Orange", "#E65100"),
        ("Blue", "#1565C0"),
        ("Green", "#2E7D32"),
        ("Purple", "#6A1B9A"),
        ("Pink", "#C2185B"),
    ]

    def __init__(self, window, parent=None):
        super().__init__(parent)
        self.window = window
        self.letter_index = 0
        self._next_audio_timer = QTimer(self)
        self._next_audio_timer.setSingleShot(True)
        self._next_audio_timer.timeout.connect(self.play_current_letter)
        self._build_ui()

    def _apply_larger_letter_style(self, ml_font: str, side: int):
        guide_px = max(165, int(side * 0.88))
        font = QFont(ml_font)
        font.setPixelSize(guide_px)
        font.setBold(True)
        if hasattr(font, "setStretch"):
            font.setStretch(112)

        if hasattr(self.canvas, "set_guide_scale"):
            self.canvas.set_guide_scale(0.88)
        if hasattr(self.canvas, "set_guide_font"):
            self.canvas.set_guide_font(font)
        if hasattr(self.canvas, "set_guide_font_size"):
            self.canvas.set_guide_font_size(guide_px)
        for attr in ("guide_font", "font", "_font"):
            if hasattr(self.canvas, attr) and isinstance(getattr(self.canvas, attr), QFont):
                setattr(self.canvas, attr, font)

        self.canvas.setFont(font)
        self.canvas.update()

    def _apply_responsive_header_and_controls(self):
        narrow = self.width() > 0 and self.width() < 600
        info_size = 22 if narrow else 34
        info_font = QFont(self.window.ml_font_family, info_size, QFont.Bold)
        self.info_lbl.setFont(info_font)
        self.info_lbl.setMaximumWidth(
            max(135, self.width() - 155) if self.width() > 0 else 400
        )

        if hasattr(self, "say_letter_btn"):
            self.say_letter_btn.setMinimumSize(112 if narrow else 130, 36 if narrow else 44)
            self.say_letter_btn.setStyleSheet(
                "QPushButton {"
                "  background-color: #FF8C42; color: #FFFFFF; border: none;"
                "  border-radius: 12px;"
                f"  padding: {'6px 10px' if narrow else '8px 16px'};"
                f"  font-size: {'12px' if narrow else '14px'}; font-weight: bold;"
                "}"
                "QPushButton:hover { background-color: #F27424; color: #FFFFFF; }"
            )

        if not hasattr(self, "_controls_outer"):
            return

        while self._controls_outer.count():
            item = self._controls_outer.takeAt(0)
            if item.widget():
                self._controls_outer.removeWidget(item.widget())
            elif item.layout():
                self._controls_outer.removeItem(item.layout())

        while self._colors_row.count():
            item = self._colors_row.takeAt(0)
            if item.widget():
                self._colors_row.removeWidget(item.widget())

        while self._actions_row.count():
            item = self._actions_row.takeAt(0)
            if item.widget():
                self._actions_row.removeWidget(item.widget())

        for btn in self._color_buttons:
            btn.setMinimumHeight(32 if narrow else 38)
            btn.setMinimumWidth(0)
            btn.setStyleSheet(
                btn.property("base_style")
                + (
                    "\nQPushButton { padding: 4px 8px; font-size: 11px; }"
                    if narrow
                    else "\nQPushButton { padding: 6px 12px; font-size: 12px; }"
                )
            )
            self._colors_row.addWidget(btn)

        for btn in (self.clear_btn, self.done_btn):
            btn.setMinimumHeight(34 if narrow else 38)
            self._actions_row.addWidget(btn)

        if narrow:
            self._controls_outer.setSpacing(6)
            self._colors_row.insertStretch(0, 1)
            self._colors_row.addStretch(1)
            self._actions_row.insertStretch(0, 1)
            self._actions_row.addStretch(1)
            self._controls_outer.addLayout(self._colors_row)
            self._controls_outer.addLayout(self._actions_row)
        else:
            self._controls_outer.setSpacing(8)
            single_row = QHBoxLayout()
            single_row.setSpacing(6)
            while self._colors_row.count():
                item = self._colors_row.takeAt(0)
                if item.widget():
                    single_row.addWidget(item.widget())
            single_row.addStretch(1)
            while self._actions_row.count():
                item = self._actions_row.takeAt(0)
                if item.widget():
                    single_row.addWidget(item.widget())
            self._controls_outer.addLayout(single_row)

    def _build_ui(self):
        ml_font = self.window.ml_font_family
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 8)
        layout.setSpacing(8)

        top_row = QHBoxLayout()
        top_row.setSpacing(8)
        self.info_lbl = QLabel("Trace: അ")
        self.info_lbl.setFont(QFont(ml_font, 28, QFont.Bold))
        self.info_lbl.setStyleSheet("color: #1B4332; background: transparent;")
        self.info_lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        self.say_letter_btn = QPushButton("🔊 Hear Letter")
        self.say_letter_btn.setMinimumSize(116, 38)
        self.say_letter_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.say_letter_btn.setObjectName("ActionBtn")
        self.say_letter_btn.clicked.connect(self.play_current_letter)

        top_row.addWidget(self.info_lbl, stretch=1)
        top_row.addWidget(self.say_letter_btn)
        layout.addLayout(top_row)

        self._canvas_wrap = QWidget(self)
        self._canvas_wrap.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        wrap_layout = QHBoxLayout(self._canvas_wrap)
        wrap_layout.setContentsMargins(0, 2, 0, 2)
        wrap_layout.addStretch(1)

        self.canvas = TracingCanvas(ml_font, parent=self._canvas_wrap)
        self.canvas.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        wrap_layout.addWidget(self.canvas)
        wrap_layout.addStretch(1)

        layout.addWidget(self._canvas_wrap, stretch=1)

        self._controls_outer = QVBoxLayout()
        self._controls_outer.setContentsMargins(0, 2, 0, 2)
        self._controls_outer.setSpacing(6)

        self._colors_row = QHBoxLayout()
        self._colors_row.setContentsMargins(0, 0, 0, 0)
        self._colors_row.setSpacing(4)

        self._actions_row = QHBoxLayout()
        self._actions_row.setContentsMargins(0, 0, 0, 0)
        self._actions_row.setSpacing(8)

        self.color_group = QButtonGroup(self)
        self.color_group.setExclusive(True)
        self._color_buttons = []

        first_color_btn = None
        for idx, (label, hex_code) in enumerate(self.PEN_COLORS):
            c_btn = QPushButton(label)
            c_btn.setMinimumHeight(32)
            c_btn.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
            c_btn.setCheckable(True)
            c_btn.setFocusPolicy(Qt.NoFocus)
            base_style = (
                f"QPushButton {{"
                f"  background: white; border: 2px solid {hex_code}; color: {hex_code};"
                f"  border-radius: 10px; padding: 4px 8px; font-size: 11px; font-weight: bold;"
                f"}}"
                f"QPushButton:checked {{"
                f"  background: {hex_code}; color: white; border: 2px solid #1B4332;"
                f"}}"
            )
            c_btn.setProperty("base_style", base_style)
            c_btn.setStyleSheet(base_style)
            self.color_group.addButton(c_btn)
            c_btn.clicked.connect(lambda checked, col=hex_code: self.canvas.set_pen_color(col))
            self._color_buttons.append(c_btn)
            if idx == 0:
                first_color_btn = c_btn

        if first_color_btn is not None:
            first_color_btn.setChecked(True)

        self.clear_btn = QPushButton("🧹 Clear")
        self.clear_btn.setMinimumHeight(34)
        self.clear_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.clear_btn.setObjectName("ActionBtn")
        self.clear_btn.setStyleSheet(
            "QPushButton {"
            "  background-color: #FF8C42; color: white; border-radius: 10px;"
            "  padding: 6px 14px; font-size: 12px; font-weight: bold;"
            "}"
            "QPushButton:hover { background-color: #F27424; }"
        )
        self.clear_btn.clicked.connect(self.canvas.clear_drawing)

        self.done_btn = QPushButton("⭐ Done / Next Letter →")
        self.done_btn.setMinimumHeight(34)
        self.done_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.done_btn.setStyleSheet(
            "QPushButton {"
            "  background-color: #2D6A4F; color: white; border-radius: 10px;"
            "  padding: 6px 16px; font-size: 12px; font-weight: bold;"
            "}"
            "QPushButton:hover { background-color: #1B4332; }"
        )
        self.done_btn.clicked.connect(self.complete_letter)

        self._apply_responsive_header_and_controls()
        layout.addLayout(self._controls_outer)

        self._sync_canvas_size()

    def _sync_canvas_size(self):
        avail_w = max(210, (self._canvas_wrap.width() or self.width()) - 20)
        avail_h = self._canvas_wrap.height()
        if avail_h <= 0:
            avail_h = max(210, self.height() - 190)
        side = max(190, min(320, avail_w, avail_h))
        self.canvas.setFixedSize(side, side)
        self._apply_larger_letter_style(self.window.ml_font_family, side)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._apply_responsive_header_and_controls()
        self._sync_canvas_size()

    def showEvent(self, event):
        super().showEvent(event)
        self._apply_responsive_header_and_controls()
        self._sync_canvas_size()

    def _letters(self) -> list[dict]:
        return getattr(self.window, "trace_letters", [])

    def on_letters_reloaded(self):
        letters = self._letters()
        if letters:
            self.letter_index %= len(letters)
        else:
            self.letter_index = 0
        if self.window.stack.currentWidget() is self:
            self.load_letter(play_audio=False)

    def load_letter(self, play_audio: bool = True):
        self._sync_canvas_size()
        letters = self._letters()
        if not letters:
            self.info_lbl.setText("No tracing letters available.")
            self.canvas.set_character("")
            return
        letter_item = letters[self.letter_index % len(letters)]
        ml_char = letter_item.get("char") or letter_item.get("ml") or "?"
        label_text = letter_item.get("translit") or letter_item.get("name") or ""
        self.info_lbl.setText(
            f"Trace: {ml_char}  ({label_text})" if label_text else f"Trace: {ml_char}"
        )
        self.canvas.set_character(ml_char)
        if play_audio and letter_item.get("id"):
            self.window.play_audio(letter_item["id"])

    def complete_letter(self):
        self._next_audio_timer.stop()
        self.window.add_stars(1)
        if hasattr(self.window, "say_phrase"):
            self.window.say_phrase("Great tracing!", voice="en-US-AriaNeural", play_immediately=True)
        letters = self._letters()
        if letters:
            self.letter_index = (self.letter_index + 1) % len(letters)
        self.load_letter(play_audio=False)
        self._next_audio_timer.start(1550)

    def play_current_letter(self):
        letters = self._letters()
        if not letters:
            return
        letter_item = letters[self.letter_index % len(letters)]
        if letter_item.get("id"):
            self.window.play_audio(letter_item["id"])