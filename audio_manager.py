# Malayalam Games — Audio Synthesis, Caching & Playback Manager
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

import asyncio
import ctypes
from pathlib import Path
import sys
import time

try:
    import edge_tts
except ImportError:
    edge_tts = None

from PySide6.QtCore import QObject, QThread, QTimer, QUrl, Signal

_MULTIMEDIA_IMPORT_ERROR: str | None = None
try:
    from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
except ImportError as exc:
    _MULTIMEDIA_IMPORT_ERROR = str(exc)
    QAudioOutput = None
    QMediaPlayer = None

from custom_vocab import CUSTOM_AUDIO_DIR, USER_DATA_DIR, slugify_id


def _resource_path(relative_path: str) -> Path:
    base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base_dir / relative_path


AUDIO_DIR = _resource_path("assets/audio")
CACHE_AUDIO_DIR = USER_DATA_DIR / "cache"

_IOS_AV_PLAYER = None
_IOS_SPEECH_SYNTH = None
_IOS_SESSION_ACTIVE = False


def _ios_player_is_playing() -> bool:
    """Return whether the active iOS AVAudioPlayer instance is currently playing."""
    if sys.platform != "ios" or _IOS_AV_PLAYER is None:
        return False
    try:
        lib = ctypes.CDLL(None)
        sel_registerName = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_char_p)(
            ("sel_registerName", lib)
        )
        msg_bool_noargs = ctypes.CFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(
            ("objc_msgSend", lib)
        )
        return bool(msg_bool_noargs(_IOS_AV_PLAYER, sel_registerName(b"isPlaying")))
    except Exception:
        return False


def _speak_ios_utterance(text: str, voice: str = "en-US-AriaNeural") -> bool:
    """Speak a short phrase on iOS via AVSpeechSynthesizer when no MP3/TTS file exists."""
    global _IOS_SPEECH_SYNTH
    if sys.platform != "ios" or not text.strip():
        return False
    try:
        ctypes.CDLL("/System/Library/Frameworks/AVFoundation.framework/AVFoundation")
        lib = ctypes.CDLL(None)

        objc_getClass = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_char_p)(
            ("objc_getClass", lib)
        )
        sel_registerName = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_char_p)(
            ("sel_registerName", lib)
        )
        msg_void_noargs = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(
            ("objc_msgSend", lib)
        )
        msg_cstr = ctypes.CFUNCTYPE(
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_char_p
        )(("objc_msgSend", lib))
        msg_id = ctypes.CFUNCTYPE(
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p
        )(("objc_msgSend", lib))
        msg_set_id = ctypes.CFUNCTYPE(
            None, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p
        )(("objc_msgSend", lib))
        msg_speak = ctypes.CFUNCTYPE(
            None, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p
        )(("objc_msgSend", lib))

        ns_string_cls = objc_getClass(b"NSString")
        synth_cls = objc_getClass(b"AVSpeechSynthesizer")
        utterance_cls = objc_getClass(b"AVSpeechUtterance")
        voice_cls = objc_getClass(b"AVSpeechSynthesisVoice")
        if not all([ns_string_cls, synth_cls, utterance_cls, voice_cls]):
            return False

        if _IOS_SPEECH_SYNTH is None:
            alloc_synth = msg_void_noargs(synth_cls, sel_registerName(b"alloc"))
            _IOS_SPEECH_SYNTH = msg_void_noargs(alloc_synth, sel_registerName(b"init"))
        if not _IOS_SPEECH_SYNTH:
            return False

        text_ns = msg_cstr(
            ns_string_cls,
            sel_registerName(b"stringWithUTF8String:"),
            text.encode("utf-8"),
        )
        utterance = msg_id(
            utterance_cls, sel_registerName(b"speechUtteranceWithString:"), text_ns
        )
        if not utterance:
            return False

        lang_tag = b"ml-IN" if voice.startswith("ml") else b"en-US"
        lang_ns = msg_cstr(ns_string_cls, sel_registerName(b"stringWithUTF8String:"), lang_tag)
        speech_voice = msg_id(
            voice_cls, sel_registerName(b"voiceWithLanguage:"), lang_ns
        )
        if speech_voice:
            msg_set_id(utterance, sel_registerName(b"setVoice:"), speech_voice)

        msg_speak(_IOS_SPEECH_SYNTH, sel_registerName(b"speakUtterance:"), utterance)
        print(f"[Audio] iOS AVSpeechSynthesizer spoke={text!r} lang={lang_tag.decode()}")
        return True
    except Exception as exc:
        print(f"[Audio] iOS AVSpeechSynthesizer error: {exc}")
        return False


def _play_ios_avfoundation(file_path: str) -> bool:
    """Play a local audio file on iOS via AVAudioPlayer using explicit arm64 C signatures."""
    global _IOS_AV_PLAYER, _IOS_SESSION_ACTIVE
    if sys.platform != "ios":
        return False
    try:
        ctypes.CDLL("/System/Library/Frameworks/AVFoundation.framework/AVFoundation")
        lib = ctypes.CDLL(None)

        objc_getClass = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_char_p)(
            ("objc_getClass", lib)
        )
        sel_registerName = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_char_p)(
            ("sel_registerName", lib)
        )

        msg_void_noargs = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(
            ("objc_msgSend", lib)
        )
        msg_cstr = ctypes.CFUNCTYPE(
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_char_p
        )(("objc_msgSend", lib))
        msg_id = ctypes.CFUNCTYPE(
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p
        )(("objc_msgSend", lib))
        msg_set_cat = ctypes.CFUNCTYPE(
            ctypes.c_bool,
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_void_p,
        )(("objc_msgSend", lib))
        msg_set_active = ctypes.CFUNCTYPE(
            ctypes.c_bool,
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_bool,
            ctypes.c_void_p,
        )(("objc_msgSend", lib))
        msg_init_url = ctypes.CFUNCTYPE(
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_void_p,
        )(("objc_msgSend", lib))
        msg_set_vol = ctypes.CFUNCTYPE(
            None, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_float
        )(("objc_msgSend", lib))
        msg_bool_noargs = ctypes.CFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(
            ("objc_msgSend", lib)
        )

        ns_string_cls = objc_getClass(b"NSString")
        ns_url_cls = objc_getClass(b"NSURL")
        av_player_cls = objc_getClass(b"AVAudioPlayer")
        av_session_cls = objc_getClass(b"AVAudioSession")
        if not all([ns_string_cls, ns_url_cls, av_player_cls, av_session_cls]):
            return False

        if not _IOS_SESSION_ACTIVE:
            session = msg_void_noargs(av_session_cls, sel_registerName(b"sharedInstance"))
            if session:
                cat_ns = msg_cstr(
                    ns_string_cls,
                    sel_registerName(b"stringWithUTF8String:"),
                    b"AVAudioSessionCategoryPlayback",
                )
                msg_set_cat(session, sel_registerName(b"setCategory:error:"), cat_ns, None)
                msg_set_active(session, sel_registerName(b"setActive:error:"), True, None)
                _IOS_SESSION_ACTIVE = True

        if _IOS_AV_PLAYER is not None:
            msg_void_noargs(_IOS_AV_PLAYER, sel_registerName(b"stop"))
            _IOS_AV_PLAYER = None

        path_ns = msg_cstr(
            ns_string_cls,
            sel_registerName(b"stringWithUTF8String:"),
            file_path.encode("utf-8"),
        )
        file_url = msg_id(ns_url_cls, sel_registerName(b"fileURLWithPath:"), path_ns)
        alloc_obj = msg_void_noargs(av_player_cls, sel_registerName(b"alloc"))
        player = msg_init_url(
            alloc_obj, sel_registerName(b"initWithContentsOfURL:error:"), file_url, None
        )
        if not player:
            print(f"[Audio] AVAudioPlayer failed to load {file_path}")
            return False

        msg_set_vol(player, sel_registerName(b"setVolume:"), ctypes.c_float(1.0))
        prepared = msg_bool_noargs(player, sel_registerName(b"prepareToPlay"))
        playing = msg_bool_noargs(player, sel_registerName(b"play"))
        _IOS_AV_PLAYER = player
        print(f"[Audio] iOS AVAudioPlayer playing={playing} prepared={prepared}")
        return playing
    except Exception as exc:
        print(f"[Audio] iOS AVAudioPlayer error: {exc}")
        return False


class PhraseSpeakWorker(QThread):
    ready_to_play = Signal(str)

    def __init__(
        self,
        text: str,
        voice: str = "en-US-AriaNeural",
        rate: str = "+0%",
        cache_stem: str | None = None,
        parent=None,
    ):
        super().__init__(parent)
        self.text = text
        self.voice = voice
        self.rate = rate
        self.cache_stem = cache_stem

    def run(self):
        try:
            CACHE_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
            safe_name = slugify_id(self.cache_stem or f"{self.voice}_{self.text}")
            out_path = CACHE_AUDIO_DIR / f"{safe_name}.mp3"

            if edge_tts is None:
                print(f"[TTS] edge_tts unavailable for phrase={self.text!r}")
                return

            async def _gen():
                comm = edge_tts.Communicate(self.text, self.voice, rate=self.rate)
                await comm.save(str(out_path))

            asyncio.run(_gen())
            if out_path.exists() and out_path.stat().st_size > 0:
                self.ready_to_play.emit(str(out_path.resolve()))
        except Exception as exc:
            print(f"[TTS Error] {exc}")


class AudioGenWorker(QThread):
    finished_with_status = Signal(bool, str)

    def __init__(self, file_id: str, ml_text: str, parent=None):
        super().__init__(parent)
        self.file_id = file_id
        self.ml_text = ml_text

    def run(self):
        try:
            CUSTOM_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
            out_path = CUSTOM_AUDIO_DIR / f"{self.file_id}.mp3"

            if edge_tts is None:
                self.finished_with_status.emit(False, "TTS unavailable on this platform")
                return

            async def _gen():
                comm = edge_tts.Communicate(self.ml_text, "ml-IN-SobhanaNeural", rate="-15%")
                await comm.save(str(out_path))

            asyncio.run(_gen())
            self.finished_with_status.emit(True, f"Saved word and generated {self.file_id}.mp3")
        except Exception as exc:
            self.finished_with_status.emit(False, f"Saved word (audio skipped: {exc})")


class AudioManager(QObject):
    """Owns Qt media playback, TTS fallback workers, and active thread lifecycle."""

    def __init__(self, window, parent=None):
        super().__init__(parent or window)
        self.window = window
        self._active_workers: list[QThread] = []
        self._pending_followup_phrase: tuple[str, str] | None = None
        self._followup_triggered = False
        self._ios_followup_deadline = 0.0
        self._ios_followup_saw_playing = False

        self._ios_followup_timer = QTimer(self)
        self._ios_followup_timer.setInterval(120)
        self._ios_followup_timer.timeout.connect(self._poll_ios_followup)

        if QAudioOutput is not None and QMediaPlayer is not None:
            self.audio_output = QAudioOutput(self)
            self.audio_output.setMuted(False)
            self.audio_output.setVolume(0.9)
            self.player = QMediaPlayer(self)
            self.player.setAudioOutput(self.audio_output)
        else:
            if _MULTIMEDIA_IMPORT_ERROR:
                print(f"[Audio] QtMultimedia unavailable: {_MULTIMEDIA_IMPORT_ERROR}")
            self.audio_output = None
            self.player = None
        if self.player is not None:
            self.player.errorOccurred.connect(self._on_audio_error)
            self.player.positionChanged.connect(self._on_audio_position_changed)
            self.player.mediaStatusChanged.connect(self._on_media_status_changed)

    def register_worker(self, worker: QThread, on_ready=None):
        self._active_workers.append(worker)
        if on_ready is not None and hasattr(worker, "ready_to_play"):
            worker.ready_to_play.connect(on_ready)
        worker.finished.connect(lambda w=worker: self._release_worker(w))
        worker.start()

    def _release_worker(self, worker: QThread):
        if worker in self._active_workers:
            self._active_workers.remove(worker)
        worker.deleteLater()

    def shutdown(self):
        global _IOS_AV_PLAYER
        self._ios_followup_timer.stop()
        if _IOS_AV_PLAYER is not None:
            try:
                lib = ctypes.CDLL(None)
                sel_registerName = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_char_p)(
                    ("sel_registerName", lib)
                )
                msg_void_noargs = ctypes.CFUNCTYPE(
                    ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p
                )(("objc_msgSend", lib))
                msg_void_noargs(_IOS_AV_PLAYER, sel_registerName(b"stop"))
            except Exception:
                pass
            _IOS_AV_PLAYER = None
        for worker in list(self._active_workers):
            if worker.isRunning():
                worker.quit()
                worker.wait(1500)

    def _on_audio_error(self, error, error_string: str):
        print(f"[Audio Error] {error}: {error_string}")

    def _resolve_malayalam_text_for_audio_id(self, file_id: str) -> str:
        if not file_id:
            return ""
        for item in getattr(self.window, "vocab_items", []):
            if item.get("id") == file_id and item.get("ml"):
                return str(item["ml"]).strip()
        for puzzle in getattr(self.window, "word_puzzles", []):
            if puzzle.get("id") == file_id:
                word = puzzle.get("word") or puzzle.get("ml") or ""
                if word:
                    return str(word).strip()
        return ""

    def play_audio(self, file_id: str, followup_phrase: tuple[str, str] | None = None):
        self._pending_followup_phrase = followup_phrase
        self._followup_triggered = False
        self._ios_followup_timer.stop()
        candidates = [
            CUSTOM_AUDIO_DIR / f"{file_id}.mp3",
            Path(AUDIO_DIR) / f"{file_id}.mp3",
        ]
        mp3_path = next(
            (str(p.resolve()) for p in candidates if p.exists() and p.stat().st_size > 0),
            None,
        )
        print(f"[Audio] id={file_id!r} path={mp3_path!r} found={bool(mp3_path)}")
        if mp3_path:
            self._play_local_mp3(mp3_path)
            return

        ml_text = self._resolve_malayalam_text_for_audio_id(file_id)
        if ml_text:
            cache_stem = f"ml_{slugify_id(file_id)}"
            cached_ml = CACHE_AUDIO_DIR / f"{slugify_id(cache_stem)}.mp3"
            print(f"[TTS Fallback] id={file_id!r} text={ml_text!r} cached={cached_ml.exists()}")
            if cached_ml.exists() and cached_ml.stat().st_size > 0:
                self._play_local_mp3(str(cached_ml.resolve()))
                return
            worker = PhraseSpeakWorker(
                ml_text,
                voice="ml-IN-SobhanaNeural",
                rate="-15%",
                cache_stem=cache_stem,
                parent=self,
            )
            self.register_worker(worker, on_ready=self._play_local_mp3)
            return

        print(f"[TTS Fallback] id={file_id!r} text='' (no matching Malayalam text)")
        if self._pending_followup_phrase:
            phrase, voice = self._pending_followup_phrase
            self._pending_followup_phrase = None
            self.say_phrase(phrase, voice=voice)

    def _fire_pending_followup(self):
        self._ios_followup_timer.stop()
        if self._followup_triggered or not self._pending_followup_phrase:
            return
        self._followup_triggered = True
        phrase, voice = self._pending_followup_phrase
        self._pending_followup_phrase = None
        print(f"[Followup] Firing phrase={phrase!r} voice={voice!r}")
        self.say_phrase(phrase, voice=voice)

    def _poll_ios_followup(self):
        if not self._pending_followup_phrase or self._followup_triggered:
            self._ios_followup_timer.stop()
            return
        playing = _ios_player_is_playing()
        if playing:
            self._ios_followup_saw_playing = True
            return
        if self._ios_followup_saw_playing or time.monotonic() >= self._ios_followup_deadline:
            self._fire_pending_followup()

    def _arm_ios_followup_if_needed(self):
        if sys.platform != "ios" or not self._pending_followup_phrase or self._followup_triggered:
            return
        self._ios_followup_saw_playing = False
        self._ios_followup_deadline = time.monotonic() + 2.5
        self._ios_followup_timer.start()

    def _on_audio_position_changed(self, position_ms: int):
        if not self._pending_followup_phrase or self._followup_triggered:
            return
        duration_ms = self.player.duration() if self.player is not None else 0
        if duration_ms > 0 and position_ms >= duration_ms - 120:
            self._fire_pending_followup()

    def _on_media_status_changed(self, status):
        if status == QMediaPlayer.EndOfMedia:
            self._fire_pending_followup()

    def say_phrase(self, text: str, voice: str = "en-US-AriaNeural", play_immediately: bool = True):
        safe_name = slugify_id(f"{voice}_{text}")
        bundled_candidates = [
            CACHE_AUDIO_DIR / f"{safe_name}.mp3",
            CUSTOM_AUDIO_DIR / f"{slugify_id(text)}.mp3",
            Path(AUDIO_DIR) / f"{slugify_id(text)}.mp3",
        ]
        existing_path = next(
            (str(p.resolve()) for p in bundled_candidates if p.exists() and p.stat().st_size > 0),
            None,
        )
        if existing_path:
            if play_immediately:
                self._play_local_mp3(existing_path)
            return

        if sys.platform == "ios" and play_immediately and edge_tts is None:
            _speak_ios_utterance(text, voice=voice)
            return

        worker = PhraseSpeakWorker(text, voice=voice, parent=self)
        self.register_worker(worker, on_ready=self._play_local_mp3 if play_immediately else None)

    def _play_local_mp3(self, mp3_path: str):
        if self.player is None:
            if sys.platform == "ios":
                if _play_ios_avfoundation(mp3_path):
                    self._arm_ios_followup_if_needed()
                else:
                    self._fire_pending_followup()
            return
        if self.audio_output is not None:
            self.audio_output.setMuted(False)
            self.audio_output.setVolume(0.9)
        self.player.stop()
        self.player.setSource(QUrl.fromLocalFile(mp3_path))
        self.player.play()