"""
Interfaces that every OS backend must implement.

The rest of the application (fast_translate.core, fast_translate.ui, fast_translate.app) only talks to these
interfaces through the factories in `fast_translate.platforms`, and never needs to know
which operating system it runs on.

Rules for backend modules:
  * OS-only libraries (ctypes.windll, winreg, winocr, keyboard, Quartz, Vision,
    AppKit, objc...) are imported lazily *inside* methods, so every backend
    module can be imported (and contract-tested) on any OS.
  * Constructors must not touch OS APIs.
"""

from abc import ABC, abstractmethod
from collections.abc import Callable

from PIL import Image

# Callback invoked by a hotkey backend with the action name ("text", "ocr").
# It may be called from a non-Qt thread; the caller is responsible for
# marshalling back to the Qt main thread.
HotkeyCallback = Callable[[str], None]


class HotkeyBackend(ABC):
    """Registers system-wide keyboard shortcuts."""

    @abstractmethod
    def start(self, bindings: dict[str, str], callback: HotkeyCallback) -> bool:
        """
        Register `bindings` ({action: "alt+shift+d"}) and call `callback(action)`
        whenever one is pressed. Returns True if at least one hotkey is active.
        """

    @abstractmethod
    def stop(self) -> None:
        """Unregister every hotkey. Must be safe to call more than once."""


class InputBackend(ABC):
    """Simulates keyboard input in the foreground application and talks to the clipboard."""

    @abstractmethod
    def send_copy_shortcut(self) -> None:
        """Simulate the OS copy shortcut (Ctrl+C / Cmd+C) in the focused app."""

    def send_fallback_copy(self) -> bool:
        """
        Second-chance copy when the shortcut produced nothing (e.g. WM_COPY on Windows).
        Returns True if something was attempted.
        """
        return False

    def clipboard_change_count(self) -> int | None:
        """
        A number that changes every time the clipboard is written
        (GetClipboardSequenceNumber / NSPasteboard.changeCount), or None if unknown.
        """
        return None

    def get_clipboard_text(self) -> str:
        try:
            import pyperclip

            return pyperclip.paste() or ""
        except Exception:
            clipboard = _qt_clipboard_on_gui_thread()
            return clipboard.text() if clipboard is not None else ""

    def set_clipboard_text(self, text: str) -> bool:
        if text is None:
            return False
        try:
            import pyperclip

            pyperclip.copy(text)
            return True
        except Exception:
            # e.g. Linux without xclip/wl-clipboard: Qt's clipboard always works
            clipboard = _qt_clipboard_on_gui_thread()
            if clipboard is None:
                return False
            clipboard.setText(text)
            return True


def _qt_clipboard_on_gui_thread():
    """QClipboard, but only on the Qt GUI thread (it is not thread-safe); else None"""
    try:
        from PySide6.QtCore import QThread
        from PySide6.QtGui import QGuiApplication

        app = QGuiApplication.instance()
        if app is None or QThread.currentThread() is not app.thread():
            return None
        return QGuiApplication.clipboard()
    except Exception:
        return None


class OCRBackend(ABC):
    """Offline text recognition."""

    @property
    @abstractmethod
    def supported_langs(self) -> list[str]:
        """BCP-47 tags the recognizer can use on this machine."""

    @abstractmethod
    def recognize_lines(self, image: Image.Image, lang: str | None = None) -> list[str]:
        """Return recognized text lines in reading order (may raise on failure)."""


class AudioBackend(ABC):
    """Audio playback for text-to-speech."""

    @abstractmethod
    def play_file(self, path, should_continue: Callable[[], bool]) -> bool:
        """
        Play an mp3 file and block until it ends. Poll `should_continue()` (every ~40 ms)
        and stop immediately when it returns False. Returns True if playback started.
        """

    @abstractmethod
    def speak_offline(self, text: str, lang: str, should_continue: Callable[[], bool]) -> bool:
        """Speak `text` with the OS built-in voice (blocking, interruptible). True if attempted."""

    def stop_all(self) -> None:
        """Stop every sound this backend started."""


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
    tray_icon_files: tuple[str, ...] = ("icon.png", "icon.ico")

    def prepare_app(self, app) -> None:
        """Called once right after the QApplication is created."""

    def activate_app(self) -> None:
        """Bring the application to the foreground before showing a window."""

    def configure_popup(self, widget) -> None:
        """Called after the translation popup is first shown."""

    def force_foreground(self, widget) -> None:
        """Extra OS work to really give `widget` keyboard focus (after show/raise/activate)."""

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

    def missing_permissions(self) -> list[str]:
        """Human-readable names of OS permissions the app still needs."""
        return []

    def format_hotkey(self, hotkey: str) -> str:
        """How a hotkey string from config is displayed to the user."""
        return hotkey.upper()
