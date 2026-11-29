"""macOS 12+ backends (PyObjC: Quartz, Vision, AppKit)."""
from src.platforms.macos.hotkey import MacHotkeyBackend as HotkeyBackendImpl
from src.platforms.macos.input import MacInputBackend as InputBackendImpl
from src.platforms.macos.ocr import MacOCRBackend as OCRBackendImpl
from src.platforms.macos.autostart import MacAutostartBackend as AutostartBackendImpl
from src.platforms.macos.desktop import MacDesktopBackend as DesktopBackendImpl
from src.platforms.macos.audio import MacAudioBackend as AudioBackendImpl
