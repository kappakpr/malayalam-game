# Malayalam Games — Celebration Audio Generator & Resolver
# Game Concept by "Kududu & Kukudu"
# Copyright (C) 2026 Kududu & Kukudu
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import math
import os
from pathlib import Path
import struct
import sys
import wave


def _is_non_empty_file(path: Path) -> bool:
    try:
        return path.exists() and path.is_file() and path.stat().st_size > 0
    except OSError:
        return False


def _bundled_celebration_file(
    filenames: tuple[str, ...] = (
        "level_up.mp3",
        "celebrate.mp3",
        "celebrate.wav",
        "clap.mp3",
        "clap.wav",
    ),
) -> Path | None:
    """Return a bundled celebration audio file from assets/audio if present."""
    base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    audio_dir = base_dir / "assets" / "audio"
    for name in filenames:
        candidate = audio_dir / name
        if _is_non_empty_file(candidate):
            return candidate
    return None


def _macos_system_sound() -> Path | None:
    """Return a built-in macOS system sound path on darwin if available."""
    if sys.platform != "darwin":
        return None
    for sound_path in (
        "/System/Library/Sounds/Glass.aiff",
        "/System/Library/Sounds/Ping.aiff",
        "/System/Library/Sounds/Hero.aiff",
    ):
        candidate = Path(sound_path)
        if _is_non_empty_file(candidate):
            return candidate
    return None


def ensure_chime_wav(
    cache_dir: Path,
    filename: str = "level_up_chime.wav",
    force_regen: bool = False,
) -> Path | None:
    """Synthesize a ~2.65s two-phrase celebratory fanfare WAV in cache_dir."""
    out_dir = Path(cache_dir)
    out_path = out_dir / filename
    if not force_regen and _is_non_empty_file(out_path):
        return out_path

    tmp_path = out_path.with_suffix(".wav.tmp")
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        sample_rate = 22050
        duration_sec = 2.65
        total_samples = int(sample_rate * duration_sec)
        samples = [0.0] * total_samples

        # Two-phrase fanfare: (start_sec, duration_sec, freq_hz, amp)
        notes = [
            # Phrase 1: lively climb to C6
            (0.00, 0.24, 523.25, 0.23),  # C5
            (0.14, 0.24, 587.33, 0.23),  # D5
            (0.28, 0.25, 659.25, 0.25),  # E5
            (0.43, 0.26, 783.99, 0.27),  # G5
            (0.59, 0.28, 880.00, 0.28),  # A5
            (0.76, 0.34, 1046.50, 0.31), # C6
            # Phrase 2: playful skip and bright triad finale
            (1.06, 0.24, 987.77, 0.24),  # B5
            (1.22, 0.26, 1174.66, 0.27), # D6
            (1.40, 0.30, 1318.51, 0.30), # E6
            (1.60, 0.34, 1567.98, 0.32), # G6
            (1.82, 0.78, 2093.00, 0.35), # C7 sustained ring
            (1.84, 0.76, 1567.98, 0.22), # G6 harmony
            (1.86, 0.74, 1318.51, 0.18), # E6 harmony
        ]

        for start_s, dur_s, freq, amp in notes:
            start_idx = int(start_s * sample_rate)
            note_len = int(dur_s * sample_rate)
            for i in range(note_len):
                idx = start_idx + i
                if idx >= total_samples:
                    break
                t = i / sample_rate
                local_progress = i / max(1, note_len)
                attack = min(1.0, local_progress / 0.05)
                release = math.exp(-t / max(0.06, dur_s * 0.52))
                env = attack * release

                tone = (
                    0.72 * math.sin(2.0 * math.pi * freq * t)
                    + 0.20 * math.sin(2.0 * math.pi * (freq * 2.0) * t)
                    + 0.08 * math.sin(2.0 * math.pi * (freq * 1.5) * t)
                )
                samples[idx] += tone * env * amp

        with wave.open(str(tmp_path), "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            frames = bytearray()
            for sample in samples:
                clamped = math.tanh(sample * 0.92)
                frames.extend(struct.pack("<h", int(clamped * 32767)))
            wf.writeframes(bytes(frames))

        os.replace(tmp_path, out_path)
        return out_path if _is_non_empty_file(out_path) else None
    except OSError:
        tmp_path.unlink(missing_ok=True)
        return None


def resolve_celebration_sound(
    cache_dir: Path,
    force_regen_fallback: bool = False,
    allow_system_sound: bool = False,
) -> Path | None:
    """Resolve sound: bundled asset -> generated chime WAV -> optional OS fallback."""
    bundled = _bundled_celebration_file()
    if bundled is not None:
        return bundled

    generated = ensure_chime_wav(cache_dir, force_regen=force_regen_fallback)
    if generated is not None:
        return generated

    if allow_system_sound:
        return _macos_system_sound()

    return None