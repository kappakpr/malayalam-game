# Malayalam Games — Per-Game CSV Data Loader
# Game Concept by "Kududu & Kukudu"
# Copyright (C) 2026 Kududu & Kukudu
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

import csv
import os
from pathlib import Path
import shutil
import sys
from typing import Any

from PySide6.QtCore import QStandardPaths


def _default_user_data_dir() -> Path:
    app_data = QStandardPaths.writableLocation(QStandardPaths.AppDataLocation)
    if app_data:
        return Path(app_data)
    return Path.home() / ".local" / "share" / "MalayalamGames"


USER_DATA_DIR: Path = _default_user_data_dir()
CSV_DIR: Path = USER_DATA_DIR / "csv_data"

WORD_MATCH_CSV: Path = CSV_DIR / "word_match.csv"
LETTER_TRACING_CSV: Path = CSV_DIR / "letter_tracing.csv"
WORD_BUILDER_CSV: Path = CSV_DIR / "word_builder.csv"
SCRABBLE_RACKS_CSV: Path = CSV_DIR / "scrabble_racks.csv"

CSV_HEADERS: dict[str, list[str]] = {
    "word_match.csv": ["id", "ml", "en", "emoji", "cat"],
    "letter_tracing.csv": ["id", "char", "translit"],
    "word_builder.csv": ["id", "word", "en", "emoji", "tiles"],
    "scrabble_racks.csv": ["tiles", "bonus_index"],
}


def _resource_path(relative_path: str) -> Path:
    base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base_dir / relative_path


ASSETS_CSV_DIR: Path = _resource_path("assets/csv")


def _safe_id(raw_id: str, fallback: str) -> str:
    cleaned = Path(raw_id.strip()).name
    return cleaned or fallback


def _write_header_only(target: Path, filename: str) -> None:
    tmp_path = target.with_suffix(target.suffix + ".tmp")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with tmp_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_HEADERS.get(filename, []))
            writer.writeheader()
        os.replace(tmp_path, target)
    except OSError:
        tmp_path.unlink(missing_ok=True)


def _seed_one_csv(target: Path, filename: str, force: bool = False) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    source = ASSETS_CSV_DIR / filename

    if force or not target.exists() or target.stat().st_size == 0:
        if source.exists() and source.stat().st_size > 0:
            tmp_path = target.with_suffix(target.suffix + ".tmp")
            try:
                shutil.copyfile(source, tmp_path)
                os.replace(tmp_path, target)
                return
            except OSError:
                tmp_path.unlink(missing_ok=True)
        if not target.exists():
            _write_header_only(target, filename)


def ensure_game_csvs(force_reset: bool = False) -> None:
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    _seed_one_csv(WORD_MATCH_CSV, "word_match.csv", force=force_reset)
    _seed_one_csv(LETTER_TRACING_CSV, "letter_tracing.csv", force=force_reset)
    _seed_one_csv(WORD_BUILDER_CSV, "word_builder.csv", force=force_reset)
    _seed_one_csv(SCRABBLE_RACKS_CSV, "scrabble_racks.csv", force=force_reset)


def _parse_tiles(raw_tiles: str) -> list[str]:
    if not raw_tiles:
        return []
    delimiter = "|" if "|" in raw_tiles else ","
    return [t.strip() for t in raw_tiles.split(delimiter) if t.strip()]


def _read_csv_file(csv_path: Path) -> list[dict[str, str]]:
    with csv_path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows: list[dict[str, str]] = []
        for raw in reader:
            cleaned = {
                (k or "").strip(): (v or "").strip()
                for k, v in raw.items()
                if k is not None
            }
            if any(cleaned.values()):
                rows.append(cleaned)
        return rows


def _read_csv_rows(csv_path: Path, filename: str) -> list[dict[str, str]]:
    ensure_game_csvs()
    try:
        return _read_csv_file(csv_path)
    except (OSError, csv.Error, UnicodeDecodeError):
        _seed_one_csv(csv_path, filename, force=True)
        try:
            return _read_csv_file(csv_path)
        except (OSError, csv.Error, UnicodeDecodeError):
            return []


def load_word_match_csv() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for row in _read_csv_rows(WORD_MATCH_CSV, "word_match.csv"):
        ml = row.get("ml", "")
        en = row.get("en", "")
        if ml and en:
            items.append({
                "id": _safe_id(row.get("id", ""), en),
                "ml": ml,
                "en": en,
                "emoji": row.get("emoji") or "🌟",
                "cat": row.get("cat") or "General",
            })
    return items


def load_letter_tracing_csv() -> list[dict[str, Any]]:
    letters: list[dict[str, Any]] = []
    for row in _read_csv_rows(LETTER_TRACING_CSV, "letter_tracing.csv"):
        char = row.get("char", "")
        if char:
            letters.append({
                "id": _safe_id(row.get("id", ""), ""),
                "char": char,
                "translit": row.get("translit", ""),
            })
    return letters


def load_word_builder_csv() -> list[dict[str, Any]]:
    puzzles: list[dict[str, Any]] = []
    for row in _read_csv_rows(WORD_BUILDER_CSV, "word_builder.csv"):
        word = row.get("word", "")
        tiles = _parse_tiles(row.get("tiles", ""))
        if word and tiles:
            puzzles.append({
                "id": _safe_id(row.get("id", ""), word),
                "word": word,
                "en": row.get("en", ""),
                "emoji": row.get("emoji") or "🧩",
                "tiles": tiles,
            })
    return puzzles


def load_scrabble_racks_csv() -> list[dict[str, Any]]:
    racks: list[dict[str, Any]] = []
    for row in _read_csv_rows(SCRABBLE_RACKS_CSV, "scrabble_racks.csv"):
        tiles = _parse_tiles(row.get("tiles", ""))
        if not tiles:
            continue
        raw_bonus = row.get("bonus_index", "")
        bonus_idx: int | None = None
        if raw_bonus.isdigit():
            parsed_idx = int(raw_bonus)
            if 0 <= parsed_idx < len(tiles):
                bonus_idx = parsed_idx
        racks.append({"tiles": tiles, "bonus_index": bonus_idx})
    return racks