import hashlib
import re
import subprocess
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal
from PySide6.QtTextToSpeech import QTextToSpeech

from fast_translate.core import net
from fast_translate.platforms import get_audio_backend


def split_text_into_chunks(text: str, max_chars: int = 180) -> list[str]:
    """
    Chia đoạn văn bản dài thành các phân đoạn ngắn tự nhiên theo dấu câu hoặc từ,
    đảm bảo URL request đến Google TTS không bị tràn giới hạn và đọc trọn vẹn văn bản.
    """
    text = text.strip()
    if not text:
        return []
    if len(text) <= max_chars:
        return [text]

    # Tách theo ranh giới câu (. ! ? ; \n)
    raw_sentences = re.split(r"(?<=[.!?;\n])\s+", text)
    chunks: list[str] = []
    current_chunk = ""

    for s in raw_sentences:
        s = s.strip()
        if not s:
            continue
        if len(s) > max_chars:
            # Nếu trước đó đang có current_chunk gom dở, flush ra trước để bảo toàn thứ tự
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            # Câu đơn lẻ quá dài -> tách theo từ
            words = s.split(" ")
            sub_chunk = ""
            for w in words:
                if not w:
                    continue
                if len(sub_chunk) + len(w) + 1 <= max_chars:
                    sub_chunk = (sub_chunk + " " + w).strip()
                else:
                    if sub_chunk:
                        chunks.append(sub_chunk)
                    sub_chunk = w
            if sub_chunk:
                chunks.append(sub_chunk)
        else:
            if len(current_chunk) + len(s) + 1 <= max_chars:
                current_chunk = (current_chunk + " " + s).strip()
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = s

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


class TTSTask(QRunnable):
    def __init__(
        self,
        text: str,
        lang: str,
        cache_dir: Path,
        generation: int,
        is_generation_active_callback: Callable[[int], bool],
        on_finish_callback: Callable[[int], None] | None = None,
        offline_fallback_callback: Callable[[str, str, int], None] | None = None,
    ):
        super().__init__()
        self.text = text
        self.lang = lang.lower()
        self.cache_dir = cache_dir
        self.generation = generation
        self.is_active = is_generation_active_callback
        self.on_finish = on_finish_callback
        self.offline_fallback = offline_fallback_callback

    def _download_chunk(self, chunk_text: str) -> Path | None:
        cache_key = hashlib.md5(f"{self.lang}:{chunk_text}".encode()).hexdigest()
        mp3_path = self.cache_dir / f"{cache_key}.mp3"
        if mp3_path.exists() and mp3_path.stat().st_size > 0:
            return mp3_path

        try:
            encoded_q = urllib.parse.quote(chunk_text)
            url = f"https://translate.google.com/translate_tts?ie=UTF-8&tl={self.lang}&client=tw-ob&q={encoded_q}"
            req = urllib.request.Request(
                url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            )
            with net.urlopen(req, timeout=5.0) as resp:
                audio_data = resp.read()
                if audio_data:
                    with open(mp3_path, "wb") as f:
                        f.write(audio_data)
                    return mp3_path
        except Exception as e:
            print(f"[TTS] Download chunk failed: {e}")
        return None

    def run(self):
        if not self.is_active(self.generation):
            return

        chunks = split_text_into_chunks(self.text, max_chars=180)
        if not chunks:
            if self.on_finish:
                self.on_finish(self.generation)
            return

        played_any = False

        for chunk in chunks:
            if not self.is_active(self.generation):
                break

            mp3_path = self._download_chunk(chunk)
            if not mp3_path or not mp3_path.exists():
                break

            if not self.is_active(self.generation):
                break

            # Play through the platform audio backend (MCI on Windows, afplay on macOS);
            # it polls is_active so "Dừng" interrupts within ~40 ms
            started = get_audio_backend().play_file(mp3_path, lambda: self.is_active(self.generation))
            if not started:
                break
            played_any = True
            if not self.is_active(self.generation):
                break

        # Nếu online / audio backend không phát được mẩu nào (e.g. offline không có cache), kích hoạt offline fallback
        if not played_any and self.is_active(self.generation) and self.offline_fallback:
            try:
                self.offline_fallback(self.text, self.lang, self.generation)
            except Exception as ex:
                print(f"[TTS] Offline fallback failed: {ex}")

        if self.on_finish:
            try:
                self.on_finish(self.generation)
            except RuntimeError:
                pass


class TTSEngine(QObject):
    speaking_started = Signal()
    speaking_finished = Signal()

    def __init__(self):
        super().__init__()
        # Heavy parts are created on first use, not at import time:
        # QTextToSpeech needs a running QApplication.
        self._qt_tts_obj: QTextToSpeech | None = None
        self._qt_tts_ready = False
        self._is_speaking = False
        self._current_generation = 0
        self._offline_process: subprocess.Popen | None = None
        self._cache_dir = Path.home() / ".fast_translate" / "tts_cache"
        self.thread_pool = QThreadPool.globalInstance()

    @property
    def cache_dir(self) -> Path:
        self._cache_dir.mkdir(parents=True, exist_ok=True)
        return self._cache_dir

    @cache_dir.setter
    def cache_dir(self, value: Path):
        self._cache_dir = Path(value)

    @property
    def _qt_tts(self) -> QTextToSpeech | None:
        if not self._qt_tts_ready:
            self._qt_tts_ready = True
            try:
                self._qt_tts_obj = QTextToSpeech()
            except Exception as e:
                print(f"[TTS] QTextToSpeech init failed: {e}")
                self._qt_tts_obj = None
        return self._qt_tts_obj

    @_qt_tts.setter
    def _qt_tts(self, value):
        self._qt_tts_ready = True
        self._qt_tts_obj = value

    def has_offline_voice_for(self, lang_code: str) -> bool:
        """Check if a local OS voice exists for given language code (e.g. 'en')"""
        if not self._qt_tts:
            return False
        lang_prefix = lang_code.split("-")[0].lower()
        for v in self._qt_tts.availableVoices():
            v_lang = v.locale().name().split("_")[0].lower()
            if v_lang == lang_prefix:
                return True
        return False

    def is_speaking(self) -> bool:
        return self._is_speaking

    def _is_generation_active(self, gen: int) -> bool:
        return self._is_speaking and self._current_generation == gen

    def stop(self):
        self._current_generation += 1
        try:
            get_audio_backend().stop_all()
        except Exception:
            pass
        if self._qt_tts and self._qt_tts.state() == QTextToSpeech.State.Speaking:
            try:
                self._qt_tts.stop()
            except Exception:
                pass
        if self._offline_process and self._offline_process.poll() is None:
            try:
                self._offline_process.terminate()
                self._offline_process.kill()
            except Exception:
                pass
            self._offline_process = None
        if self._is_speaking:
            self._is_speaking = False
            self.speaking_finished.emit()

    def speak(self, text: str, lang: str = "en"):
        text = text.strip()
        if not text:
            return

        self.stop()
        lang_code = lang.lower().split("-")[0].strip()

        self._is_speaking = True
        gen = self._current_generation
        self.speaking_started.emit()

        # Primary engine: Natural voice with chunking, caching and platform audio playback
        task = TTSTask(
            text=text,
            lang=lang_code,
            cache_dir=self.cache_dir,
            generation=gen,
            is_generation_active_callback=self._is_generation_active,
            on_finish_callback=self._on_tts_finished,
            offline_fallback_callback=self._speak_offline_fallback,
        )
        self.thread_pool.start(task)

    def _speak_offline_fallback(self, text: str, lang_code: str, gen: int):
        """Offline fallback: OS built-in voice (Windows SAPI / macOS say), interruptible"""
        if not self._is_generation_active(gen):
            return
        print(f"[TTS] Invoking offline voice fallback for lang={lang_code}...")
        try:
            get_audio_backend().speak_offline(text, lang_code, lambda: self._is_generation_active(gen))
        except Exception as e:
            print(f"[TTS] Offline fallback failed: {e}")

    def _on_tts_finished(self, gen: int):
        if self._current_generation == gen and self._is_speaking:
            self._is_speaking = False
            try:
                self.speaking_finished.emit()
            except RuntimeError:
                pass


# Singleton instance
tts_engine = TTSEngine()
