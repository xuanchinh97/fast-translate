"""macOS audio: mp3 playback with the built-in `afplay`, offline voice with `say`."""
import subprocess
import threading
import time
from functools import lru_cache
from typing import Dict, Optional

from src.platforms.base import AudioBackend


def _wait_interruptible(proc: subprocess.Popen, should_continue, interval: float = 0.04) -> None:
    while proc.poll() is None:
        if not should_continue():
            try:
                proc.terminate()
                proc.wait(timeout=0.5)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass
            break
        time.sleep(interval)


def parse_say_voices(listing: str) -> Dict[str, str]:
    """
    `say -v ?` lines look like: "Linh                vi_VN    # Xin chào, tên tôi là Linh."
    Returns {language prefix: first voice name}, e.g. {"vi": "Linh", "en": "Samantha"}.
    """
    voices: Dict[str, str] = {}
    for line in listing.splitlines():
        head = line.split("#", 1)[0].rstrip()
        parts = head.split()
        if len(parts) < 2:
            continue
        locale = parts[-1]
        name = " ".join(parts[:-1])
        prefix = locale.replace("-", "_").split("_")[0].lower()
        voices.setdefault(prefix, name)
    return voices


@lru_cache(maxsize=1)
def available_voices() -> Dict[str, str]:
    try:
        out = subprocess.run(["say", "-v", "?"], capture_output=True, text=True, timeout=5).stdout
        return parse_say_voices(out)
    except Exception:
        return {}


class MacAudioBackend(AudioBackend):
    def __init__(self):
        self._procs = set()
        self._lock = threading.Lock()

    def _run(self, args, should_continue) -> bool:
        try:
            proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            return False
        with self._lock:
            self._procs.add(proc)
        try:
            _wait_interruptible(proc, should_continue)
        finally:
            with self._lock:
                self._procs.discard(proc)
        return True

    def play_file(self, path, should_continue) -> bool:
        return self._run(["afplay", str(path)], should_continue)

    def voice_for(self, lang: str) -> Optional[str]:
        return available_voices().get((lang or "").split("-")[0].lower())

    def speak_offline(self, text: str, lang: str, should_continue) -> bool:
        args = ["say"]
        voice = self.voice_for(lang)
        if voice:
            args += ["-v", voice]
        return self._run(args + ["--", text[:1000]], should_continue)

    def stop_all(self) -> None:
        with self._lock:
            procs = list(self._procs)
        for proc in procs:
            try:
                proc.terminate()
            except Exception:
                pass
