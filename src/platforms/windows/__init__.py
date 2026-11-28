"""Windows 10/11 backends."""
from src.platforms.windows.hotkey import WindowsHotkeyBackend as HotkeyBackendImpl
from src.platforms.windows.input import WindowsInputBackend as InputBackendImpl
from src.platforms.windows.ocr import WindowsOCRBackend as OCRBackendImpl
from src.platforms.windows.autostart import WindowsAutostartBackend as AutostartBackendImpl
from src.platforms.windows.desktop import WindowsDesktopBackend as DesktopBackendImpl
from src.platforms.windows.audio import WindowsAudioBackend as AudioBackendImpl
