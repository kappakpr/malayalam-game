# Malayalam Games — Responsive UI & Header Helpers
# Game Concept by "Kududu & Kukudu"
# Copyright (C) 2026 Kududu & Kukudu
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

import re

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPen
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

try:
    from PySide6.QtWidgets import QScroller
except ImportError:
    QScroller = None


def _enable_horizontal_touch_scroll(scroll_area: QScrollArea) -> None:
    if QScroller is not None and not QScroller.hasScroller(scroll_area.viewport()):
        QScroller.grabGesture(scroll_area.viewport(), QScroller.LeftMouseButtonGesture)


def _compact_level_label(text: str) -> str:
    """Turn '🌱 Level 6 · Level 6 · ...' into a compact '🌱 Lv 6' badge for narrow screens."""
    match = re.search(r"\bLevel\s+(\d+)\b", text, flags=re.IGNORECASE)
    if match:
        prefix = "🌱 " if "🌱" in text else ("🎉 " if "🎉" in text else "")
        return f"{prefix}Lv {match.group(1)}"
    if "·" in text:
        return text.split("·", 1)[0].strip()
    return text.strip()


class ResponsiveHeaderMixin:
    """Helper pattern for a scrollable tab strip + compact action controls."""

    def _sync_level_badge_text(self, narrow: bool) -> None:
        level_lbl = getattr(self, "level_lbl", None)
        if not isinstance(level_lbl, QLabel):
            return
        current = level_lbl.text()
        if not hasattr(level_lbl, "_full_level_text"):
            level_lbl.setProperty("_full_level_text", current)
        else:
            stored_full = level_lbl.property("_full_level_text") or ""
            stored_compact = level_lbl.property("_compact_level_text") or ""
            if current not in (stored_full, stored_compact):
                level_lbl.setProperty("_full_level_text", current)

        full_text = level_lbl.property("_full_level_text") or current
        compact_text = _compact_level_label(full_text)
        level_lbl.setProperty("_compact_level_text", compact_text)
        level_lbl.setText(compact_text if narrow else full_text)

    def _apply_action_pill_density(self, narrow: bool) -> None:
        if hasattr(self, "_actions_row"):
            self._actions_row.setSpacing(4 if narrow else 6)
        for widget in getattr(self, "_header_actions", []):
            if widget.property("_base_stylesheet") is None:
                widget.setProperty("_base_stylesheet", widget.styleSheet())
            base_css = widget.property("_base_stylesheet") or ""
            if narrow:
                widget.setStyleSheet(
                    base_css
                    + "\nQPushButton, QLabel { padding: 4px 6px; font-size: 11px; }"
                )
            else:
                widget.setStyleSheet(base_css)
            widget.setMinimumHeight(30 if narrow else 34)
            widget.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)

        self._sync_level_badge_text(narrow)

    def _relayout_top_bar(self):
        if not hasattr(self, "_top_bar"):
            return
        while self._top_bar.count():
            item = self._top_bar.takeAt(0)
            if item.widget():
                self._top_bar.removeWidget(item.widget())
        while self._actions_row.count():
            item = self._actions_row.takeAt(0)
            if item.widget():
                self._actions_row.removeWidget(item.widget())

        narrow = self.width() > 0 and self.width() < 680
        self._apply_action_pill_density(narrow)
        self._top_bar.addWidget(self._header_title)
        self._top_bar.addStretch(1)

        if narrow:
            for w in self._header_actions:
                self._actions_row.addWidget(w)
            self._actions_row.addStretch(1)
            if hasattr(self, "_actions_scroll"):
                self._actions_scroll.setVisible(True)
        else:
            for w in self._header_actions:
                self._top_bar.addWidget(w)
            if hasattr(self, "_actions_scroll"):
                self._actions_scroll.setVisible(False)

    def _build_responsive_header(
        self,
        title_widget: QWidget,
        tab_buttons: list[QWidget],
        action_widgets: list[QWidget],
    ) -> QVBoxLayout:
        header_layout = QVBoxLayout()
        header_layout.setSpacing(6)

        self._header_title = title_widget
        self._header_actions = action_widgets

        self._top_bar = QHBoxLayout()
        self._top_bar.setSpacing(6)
        title_widget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

        self._actions_scroll = QScrollArea()
        self._actions_scroll.setWidgetResizable(True)
        self._actions_scroll.setFixedHeight(40)
        self._actions_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._actions_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._actions_scroll.setFrameShape(QFrame.NoFrame)
        self._actions_scroll.setStyleSheet("background: transparent;")
        _enable_horizontal_touch_scroll(self._actions_scroll)

        actions_container = QWidget()
        actions_container.setStyleSheet("background: transparent;")
        self._actions_row = QHBoxLayout(actions_container)
        self._actions_row.setContentsMargins(0, 0, 0, 0)
        self._actions_row.setSpacing(6)
        self._actions_scroll.setWidget(actions_container)

        self._relayout_top_bar()
        header_layout.addLayout(self._top_bar)
        header_layout.addWidget(self._actions_scroll)

        tab_scroll = QScrollArea()
        tab_scroll.setWidgetResizable(True)
        tab_scroll.setFixedHeight(42)
        tab_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        tab_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        tab_scroll.setFrameShape(QFrame.NoFrame)
        tab_scroll.setStyleSheet("background: transparent;")
        _enable_horizontal_touch_scroll(tab_scroll)

        tab_container = QWidget()
        tab_container.setStyleSheet("background: transparent;")
        tab_row = QHBoxLayout(tab_container)
        tab_row.setContentsMargins(0, 0, 0, 0)
        tab_row.setSpacing(6)
        for btn in tab_buttons:
            btn.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
            tab_row.addWidget(btn)
        tab_row.addStretch(1)

        tab_scroll.setWidget(tab_container)
        header_layout.addWidget(tab_scroll)
        return header_layout


def apply_responsive_window_geometry(
    window: QMainWindow,
    default_w: int = 980,
    default_h: int = 620,
) -> None:
    window.setMinimumSize(360, 520)
    screen = window.screen() or QGuiApplication.primaryScreen()
    if screen is not None:
        avail = screen.availableGeometry()
        target_w = min(default_w, avail.width())
        target_h = min(default_h, avail.height())
        window.resize(max(360, target_w), max(520, target_h))


class ModeTabButton(QPushButton):
    """Mode tab button that reliably renders dark green with white text when checked."""

    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setObjectName("ModeTab")
        self.setCheckable(True)
        self.setFocusPolicy(Qt.NoFocus)

    def paintEvent(self, event):
        if not self.isChecked():
            super().paintEvent(event)
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        rect = self.rect().adjusted(1, 1, -1, -1)
        painter.setPen(QPen(QColor("#1B4332"), 2))
        painter.setBrush(QColor("#1B4332"))
        painter.drawRoundedRect(rect, 10, 10)

        painter.setPen(QColor("#FFFFFF"))
        painter.setFont(self.font())
        painter.drawText(self.rect(), Qt.AlignCenter, self.text())