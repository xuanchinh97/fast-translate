"""
Platform abstraction layer.

    src/platforms/
    ├── base.py       # interfaces (ABC): HotkeyBackend, InputBackend, OCRBackend, AutostartBackend, AudioBackend, DesktopBackend
    ├── windows/      # Windows implementations
    ├── macos/        # macOS implementations
    └── fallback.py   # no-op implementations for unsupported OS (Linux CI...)

Each backend package exports the same names (see BACKEND_EXPORTS); the factories
below pick the package for the running OS.
"""
import importlib
import sys
from functools import lru_cache

IS_WINDOWS = sys.platform == "win32"
IS_MACOS = sys.platform == "darwin"

if IS_WINDOWS:
    CURRENT_PLATFORM = "windows"
elif IS_MACOS:
    CURRENT_PLATFORM = "macos"
else:
    CURRENT_PLATFORM = "fallback"

ALL_PLATFORMS = ("windows", "macos", "fallback")

# Name exported by every backend package -> interface it must implement
BACKEND_EXPORTS = {
    "HotkeyBackendImpl": "HotkeyBackend",
    "InputBackendImpl": "InputBackend",
    "OCRBackendImpl": "OCRBackend",
    "AutostartBackendImpl": "AutostartBackend",
    "AudioBackendImpl": "AudioBackend",
    "DesktopBackendImpl": "DesktopBackend",
}


def load_platform_module(name: str = CURRENT_PLATFORM):
    return importlib.import_module(f"src.platforms.{name}")


def create_hotkey_backend():
    """A new hotkey backend (each HotkeyListener owns its own)."""
    return load_platform_module().HotkeyBackendImpl()


@lru_cache(maxsize=None)
def get_input_backend():
    return load_platform_module().InputBackendImpl()


@lru_cache(maxsize=None)
def get_ocr_backend():
    return load_platform_module().OCRBackendImpl()


@lru_cache(maxsize=None)
def get_autostart_backend():
    return load_platform_module().AutostartBackendImpl()


@lru_cache(maxsize=None)
def get_audio_backend():
    return load_platform_module().AudioBackendImpl()


@lru_cache(maxsize=None)
def get_desktop():
    return load_platform_module().DesktopBackendImpl()
