"""
No-op backends for operating systems without a native implementation (e.g. Linux).
The app still starts (tray menu, popup, manual clipboard translation) and the test
suite / CI can run everywhere.
"""

from PIL import Image

from fast_translate.logger import log
from fast_translate.platforms.base import (
    AudioBackend,
    AutostartBackend,
    DesktopBackend,
    HotkeyBackend,
    HotkeyCallback,
    InputBackend,
    OCRBackend,
)


class FallbackHotkeyBackend(HotkeyBackend):
    def start(self, bindings: dict[str, str], callback: HotkeyCallback) -> bool:
        log("[Hotkey] Unsupported platform: global hotkeys disabled (use the tray menu)")
        return False

    def stop(self) -> None:
        pass


class FallbackInputBackend(InputBackend):
    def send_copy_shortcut(self) -> None:
        """Nothing to simulate: rely on whatever is already in the clipboard"""


class FallbackOCRBackend(OCRBackend):
    @property
    def supported_langs(self) -> list[str]:
        return []

    def recognize_lines(self, image: Image.Image, lang: str | None = None) -> list[str]:
        return []


class FallbackAutostartBackend(AutostartBackend):
    def is_enabled(self) -> bool:
        return False

    def enable(self) -> bool:
        return False

    def disable(self) -> bool:
        return True


class FallbackAudioBackend(AudioBackend):
    def play_file(self, path, should_continue) -> bool:
        return False

    def speak_offline(self, text: str, lang: str, should_continue) -> bool:
        return False


class FallbackDesktopBackend(DesktopBackend):
    name = "fallback"
    display_name = "hệ thống"
    font_family = "Sans Serif"
    font_stack = '"Noto Sans", "DejaVu Sans", sans-serif'


HotkeyBackendImpl = FallbackHotkeyBackend
InputBackendImpl = FallbackInputBackend
OCRBackendImpl = FallbackOCRBackend
AutostartBackendImpl = FallbackAutostartBackend
AudioBackendImpl = FallbackAudioBackend
DesktopBackendImpl = FallbackDesktopBackend
