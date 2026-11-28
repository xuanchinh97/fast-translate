"""
Global hotkey listener (OS-independent).

Delegates registration to the platform HotkeyBackend, then:
  * hops back to the Qt main thread (backends may call from a hook/tap thread),
  * debounces duplicate triggers (e.g. Windows' two engines firing together),
  * exposes `text_hotkey_triggered` / `ocr_hotkey_triggered` Qt signals.
"""

import time

from PySide6.QtCore import QObject, Qt, Signal

from fast_translate.config import config
from fast_translate.logger import log
from fast_translate.platforms import create_hotkey_backend
from fast_translate.platforms.base import HotkeyBackend

ACTION_TEXT = "text"
ACTION_OCR = "ocr"
DEBOUNCE_SEC = 0.35


class HotkeyListener(QObject):
    text_hotkey_triggered = Signal()
    ocr_hotkey_triggered = Signal()
    _action_from_backend = Signal(str)

    def __init__(self, backend: HotkeyBackend = None, parent=None):
        super().__init__(parent)
        self._backend = backend or create_hotkey_backend()
        self._is_running = False
        self._last_trigger = {}
        # Queued: always delivered on the thread that owns this QObject (Qt main thread)
        self._action_from_backend.connect(self._dispatch, Qt.ConnectionType.QueuedConnection)

    def _on_backend_action(self, action: str):
        """Called by the backend, possibly from a non-Qt thread: only emit a signal here"""
        self._action_from_backend.emit(action)

    def _dispatch(self, action: str):
        now = time.time()
        if now - self._last_trigger.get(action, 0.0) < DEBOUNCE_SEC:
            return
        self._last_trigger[action] = now
        log(f"[Hotkey] Triggered: {action}")
        if action == ACTION_TEXT:
            self.text_hotkey_triggered.emit()
        elif action == ACTION_OCR:
            self.ocr_hotkey_triggered.emit()

    def start(self):
        if self._is_running:
            return
        bindings = {
            ACTION_TEXT: config.get("hotkey_text", "alt+d").strip().lower(),
            ACTION_OCR: config.get("hotkey_ocr", "alt+shift+d").strip().lower(),
        }
        try:
            ok = self._backend.start(bindings, self._on_backend_action)
            log(f"[Hotkey] Backend {type(self._backend).__name__} started: {ok}")
        except Exception as e:
            log(f"[Hotkey] Backend failed to start: {e}")
        self._is_running = True

    def stop(self):
        if self._is_running:
            try:
                self._backend.stop()
            except Exception:
                pass
            self._is_running = False

    def reload(self):
        """Restart the listener so new hotkeys from config take effect"""
        self.stop()
        self.start()
