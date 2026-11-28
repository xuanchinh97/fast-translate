"""
Grab the currently highlighted text in any application (OS-independent):
simulate the platform copy shortcut through the InputBackend, then read the clipboard.
"""
import time
import threading

import pyperclip

from src.config import config
from src.logger import log
from src.platforms import get_input_backend

CLIPBOARD_POLL_INTERVAL = 0.02
CLIPBOARD_POLL_ATTEMPTS = 25  # ~500ms: some macOS apps are slower to fill the pasteboard


def restore_clipboard_delayed(previous_text: str, delay_sec: float = 0.8):
    """Restore previous clipboard content after a delay so caller app finishes copy"""
    def _worker():
        time.sleep(delay_sec)
        try:
            pyperclip.copy(previous_text)
        except Exception:
            pass

    threading.Thread(target=_worker, daemon=True).start()


def get_selected_text(input_backend=None) -> str:
    """
    Simulates the copy shortcut to grab the currently highlighted text anywhere.
    Preserves previous clipboard if configured.
    """
    input_backend = input_backend or get_input_backend()
    restore = config.get("restore_clipboard", True)
    try:
        old_clipboard = pyperclip.paste()
    except Exception:
        old_clipboard = ""

    # Clear clipboard so we can detect new text arrival
    try:
        pyperclip.copy("")
    except Exception:
        pass

    time.sleep(0.03)
    try:
        input_backend.send_copy_shortcut()
    except Exception as e:
        log(f"[TextExtractor] Failed to simulate copy shortcut: {e}")

    copied_text = ""
    for _ in range(CLIPBOARD_POLL_ATTEMPTS):
        time.sleep(CLIPBOARD_POLL_INTERVAL)
        try:
            text = pyperclip.paste()
            if text and text.strip():
                copied_text = text.strip()
                break
        except Exception:
            pass

    if restore and old_clipboard:
        restore_clipboard_delayed(old_clipboard)

    return copied_text
