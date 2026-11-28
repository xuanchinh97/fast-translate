"""Windows 10/11 backends."""

from fast_translate.platforms.windows.audio import WindowsAudioBackend as AudioBackendImpl
from fast_translate.platforms.windows.autostart import WindowsAutostartBackend as AutostartBackendImpl
from fast_translate.platforms.windows.desktop import WindowsDesktopBackend as DesktopBackendImpl
from fast_translate.platforms.windows.hotkey import WindowsHotkeyBackend as HotkeyBackendImpl
from fast_translate.platforms.windows.input import WindowsInputBackend as InputBackendImpl
from fast_translate.platforms.windows.ocr import WindowsOCRBackend as OCRBackendImpl

__all__ = [
    "AudioBackendImpl",
    "AutostartBackendImpl",
    "DesktopBackendImpl",
    "HotkeyBackendImpl",
    "InputBackendImpl",
    "OCRBackendImpl",
]
