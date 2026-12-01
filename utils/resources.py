# Malayalam Games — Resource & Font Helpers
# Game Concept by "Kududu & Kukudu"
# Copyright (C) 2026 Kududu & Kukudu
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

from pathlib import Path
import sys

from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import QApplication


def resource_path(relative_path: str) -> Path:
    """Resolve a bundled or project-relative asset path."""
    base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base_dir / relative_path


def load_malayalam_font(font_rel_path: str = "assets/fonts/NotoSansMalayalam-Bold.ttf") -> str:
    """Register bundled Malayalam font if available, with platform fallback families."""
    font_path = resource_path(font_rel_path)
    if font_path.exists() and font_path.stat().st_size > 0:
        font_id = QFontDatabase.addApplicationFont(str(font_path))
        families = QFontDatabase.applicationFontFamilies(font_id)
        if families:
            return families[0]

    for candidate in ("Kohinoor Malayalam", "Malayalam Sangam MN", "Arial Unicode MS"):
        if candidate in QFontDatabase.families():
            return candidate

    app = QApplication.instance()
    if app is not None:
        return app.font().family()
    return "Sans Serif"