"""
Grab the currently highlighted text in any application (OS-independent).

Multi-tier extraction through the platform InputBackend:
1. Record the clipboard change counter and content (the clipboard is NOT wiped).
2. Simulate the copy shortcut (Ctrl+C / Cmd+C) after the hotkey modifiers are released.
3. Watch the change counter for newly copied text.
4. If nothing changed within ~200 ms, try the backend's second-chance copy (WM_COPY on Windows).
5. No change at all -> no selection -> return "" (popup opens with an empty, focused input).
6. Restore the previous clipboard afterwards if configured.
On platforms that cannot report a change counter, a change of clipboard text is used instead.
"""

import threading
import time

from fast_translate.config import config
from fast_translate.platforms import get_input_backend

POLL_INTERVAL = 0.015
SHORTCUT_WAIT_SEC = 0.20
FALLBACK_WAIT_SEC = 0.15


def get_clipboard_text() -> str:
    return get_input_backend().get_clipboard_text()


def set_clipboard_text(text: str) -> bool:
    return get_input_backend().set_clipboard_text(text)


def restore_clipboard_delayed(previous_text: str, delay_sec: float = 1.0, input_backend=None):
    """Restore previous clipboard content after a delay so caller app finishes copy"""
    backend = input_backend or get_input_backend()

    def _worker():
        time.sleep(delay_sec)
        try:
            backend.set_clipboard_text(previous_text)
        except Exception:
            pass

    threading.Thread(target=_worker, daemon=True).start()


def _wait_for_change(backend, old_count: int | None, old_text: str, timeout_sec: float) -> bool:
    t_end = time.time() + timeout_sec
    while time.time() < t_end:
        if old_count is not None:
            if backend.clipboard_change_count() != old_count:
                return True
        elif backend.get_clipboard_text() != old_text:
            return True
        time.sleep(POLL_INTERVAL)
    return False


def get_selected_text(input_backend=None) -> str:
    backend = input_backend or get_input_backend()
    restore = config.get("restore_clipboard", True)
    old_count = backend.clipboard_change_count()
    old_text = backend.get_clipboard_text()

    # Tier 1: copy shortcut
    try:
        backend.send_copy_shortcut()
    except Exception as e:
        try:
            from fast_translate.logger import log

            log(f"[TextExtractor] Failed to simulate copy shortcut: {e}")
        except Exception:
            pass
    changed = _wait_for_change(backend, old_count, old_text, SHORTCUT_WAIT_SEC)

    # Tier 2: platform second-chance copy
    if not changed and backend.send_fallback_copy():
        changed = _wait_for_change(backend, old_count, old_text, FALLBACK_WAIT_SEC)

    if not changed:
        return ""

    time.sleep(0.01)
    copied_text = backend.get_clipboard_text().strip()
    if restore and old_text and old_text != copied_text:
        restore_clipboard_delayed(old_text, input_backend=backend)
    return copied_text
