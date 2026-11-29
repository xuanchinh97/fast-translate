"""Windows audio: mp3 playback through MCI (winmm), offline voice through SAPI (PowerShell)."""

import itertools
import subprocess
import time
from pathlib import Path

from fast_translate.platforms.base import AudioBackend

_alias_counter = itertools.count()


def _winmm():
    import ctypes

    return ctypes.windll.winmm


def get_short_path(path: Path) -> str:
    """Windows 8.3 short path avoids MCI issues with spaces/dots/unicode"""
    import ctypes

    path_str = str(Path(path).resolve())
    buf = ctypes.create_unicode_buffer(500)
    if ctypes.windll.kernel32.GetShortPathNameW(path_str, buf, 500) > 0:
        return buf.value
    return path_str


class WindowsAudioBackend(AudioBackend):
    def play_file(self, path, should_continue) -> bool:
        import ctypes

        winmm = _winmm()
        alias = f"ft_tts_{next(_alias_counter)}"
        winmm.mciSendStringW(f"close {alias}", None, 0, None)
        ret = winmm.mciSendStringW(f'open "{get_short_path(path)}" type mpegvideo alias {alias}', None, 0, None)
        if ret != 0:
            ret = winmm.mciSendStringW(f'open "{Path(path).resolve()}" type mpegvideo alias {alias}', None, 0, None)
        if ret != 0:
            return False

        # Non-blocking play + polling so "Dừng" interrupts within ~40 ms
        winmm.mciSendStringW(f"play {alias}", None, 0, None)
        status_buf = ctypes.create_unicode_buffer(128)
        while True:
            if not should_continue():
                winmm.mciSendStringW(f"stop {alias}", None, 0, None)
                break
            winmm.mciSendStringW(f"status {alias} mode", status_buf, 128, None)
            if status_buf.value.lower() in ("stopped", ""):
                break
            time.sleep(0.04)
        winmm.mciSendStringW(f"close {alias}", None, 0, None)
        return True

    def speak_offline(self, text: str, lang: str, should_continue) -> bool:
        escaped = text.replace("'", "''")[:300]
        cmd = f"(New-Object -ComObject SAPI.SpVoice).Speak('{escaped}')"
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        proc = subprocess.Popen(["powershell", "-NoProfile", "-NonInteractive", "-Command", cmd], creationflags=flags)
        _wait_interruptible(proc, should_continue)
        return True

    def stop_all(self) -> None:
        try:
            winmm = _winmm()
            winmm.mciSendStringW("stop all", None, 0, None)
            winmm.mciSendStringW("close all", None, 0, None)
        except Exception:
            pass


def _wait_interruptible(proc: subprocess.Popen, should_continue, interval: float = 0.04):
    while proc.poll() is None:
        if not should_continue():
            try:
                proc.terminate()
                proc.kill()
            except Exception:
                pass
            break
        time.sleep(interval)
