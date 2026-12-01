# utils/levels.py

LEVEL_STEP = 5

LEVEL_TITLES: list[str] = [
    "Sprout",
    "Explorer",
    "Word Builder",
    "Storyteller",
    "Malayalam Star",
]


def level_info_for_score(score: int) -> tuple[int, str]:
    """Return (level_number, formatted_label) for a non-negative star score."""
    safe_score = max(0, int(score))
    level = (safe_score // LEVEL_STEP) + 1
    title = LEVEL_TITLES[(level - 1) % len(LEVEL_TITLES)]
    return level, f"Level {level} · {title}"