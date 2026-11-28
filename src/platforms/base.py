"""
Interfaces that every OS backend must implement.

The rest of the application (src/core, src/ui, src/main.py) only talks to these
interfaces through the factories in `src.platforms`, and never needs to know
which operating system it runs on.

Rules for backend modules:
  * OS-only libraries (ctypes.windll, winreg, winocr, keyboard, Quartz, Vision,
    AppKit, objc...) are imported lazily *inside* methods, so every backend
    module can be imported (and contract-tested) on any OS.
  * Constructors must not touch OS APIs.
"""
from abc import ABC, abstractmethod
from typing import Callable, Dict, List, Optional, Tuple

from PIL import Image

# Callback invoked by a hotkey backend with the action name ("text", "ocr").
# It may be called from a non-Qt thread; the caller is responsible for
# marshalling back to the Qt main thread.
HotkeyCallback = Callable[[str], None]


class HotkeyBackend(ABC):
    """Registers system-wide keyboard shortcuts."""

    @abstractmethod
    def start(self, bindings: Dict[str, str], callback: HotkeyCallback) -> bool:
        """
        Register `bindings` ({action: "alt+shift+d"}) and call `callback(action)`
        whenever one is pressed. Returns True if at least one hotkey is active.
        """

    @abstractmethod
    def stop(self) -> None:
        """Unregister every hotkey. Must be safe to call more than once."""


class InputBackend(ABC):
    """Simulates keyboard input in the foreground application."""

    @abstractmethod
    def send_copy_shortcut(self) -> None:
        """Simulate the OS copy shortcut (Ctrl+C / Cmd+C) in the focused app."""


class OCRBackend(ABC):
    """Offline text recognition."""

    @property
    @abstractmethod
    def supported_langs(self) -> List[str]:
        """BCP-47 tags the recognizer can use on this machine."""

    @abstractmethod
    def recognize_lines(self, image: Image.Image, lang: Optional[str] = None) -> List[str]:
        """Return recognized text lines in reading order (may raise on failure)."""


class AutostartBackend(ABC):
    """Start the application automatically at user login."""

    @abstractmethod
    def is_enabled(self) -> bool: ...

    @abstractmethod
    def enable(self) -> bool: ...

    @abstractmethod
    def disable(self) -> bool: ...


class DesktopBackend(ABC):
    """
    Desktop integration used by the UI layer: fonts, icons, window behaviour,
    screen capture and permissions. Defaults are OS-neutral; backends override
    what differs on their platform.
    """
    name: str = "generic"
    display_name: str = "hệ thống"
    font_family: str = "Sans Serif"
    font_stack: str = "sans-serif"
    tray_icon_files: Tuple[str, ...] = ("icon.png", "icon.ico")

    def prepare_app(self, app) -> None:
        """Called once right after the QApplication is created."""

    def activate_app(self) -> None:
        """Bring the application to the foreground before showing a window."""

    def configure_popup(self, widget) -> None:
        """Called after the translation popup is first shown."""

    def configure_overlay(self, widget) -> None:
        """Called after the full-screen snipping overlay is shown."""

    def grab_screen_for_snipping(self):
        """
        Return (QRect geometry, QPixmap screenshot) for the snipping overlay.
        Default: one overlay spanning the bounding box of all screens.
        """
        from PySide6.QtCore import QRect
        from PySide6.QtGui import QGuiApplication

        screens = QGuiApplication.screens()
        if not screens:
            return None, None
        geo = QRect()
        for s in screens:
            geo = geo.united(s.geometry())
        pixmap = QGuiApplication.primaryScreen().grabWindow(0, geo.x(), geo.y(), geo.width(), geo.height())
        return geo, pixmap

    def missing_permissions(self) -> List[str]:
        """Human-readable names of OS permissions the app still needs."""
        return []

    def format_hotkey(self, hotkey: str) -> str:
        """How a hotkey string from config is displayed to the user."""
        return hotkey.upper()
