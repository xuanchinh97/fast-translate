"""macOS 12+ backends (PyObjC: Quartz, Vision, AppKit)."""

from fast_translate.platforms.macos.audio import MacAudioBackend as AudioBackendImpl
from fast_translate.platforms.macos.autostart import MacAutostartBackend as AutostartBackendImpl
from fast_translate.platforms.macos.desktop import MacDesktopBackend as DesktopBackendImpl
from fast_translate.platforms.macos.hotkey import MacHotkeyBackend as HotkeyBackendImpl
from fast_translate.platforms.macos.input import MacInputBackend as InputBackendImpl
from fast_translate.platforms.macos.ocr import MacOCRBackend as OCRBackendImpl

__all__ = [
    "AudioBackendImpl",
    "AutostartBackendImpl",
    "DesktopBackendImpl",
    "HotkeyBackendImpl",
    "InputBackendImpl",
    "OCRBackendImpl",
]
