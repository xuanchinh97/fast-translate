"""
Grab the currently highlighted text in any application by simulating the
platform "copy" shortcut and reading the clipboard.

- Windows: Ctrl+C via user32.keybd_event
- macOS:   Cmd+C via Quartz CGEventPost (requires Accessibility permission)
"""
import time
import threading
import pyperclip
from src.config import config
from src.core.platform_utils import IS_WINDOWS, IS_MACOS


if IS_WINDOWS:
    import ctypes

    user32 = ctypes.windll.user32

    # Virtual Key Codes
    VK_MENU = 0x12       # ALT key
    VK_CONTROL = 0x11    # CTRL key
    VK_SHIFT = 0x10      # SHIFT key
    VK_C = 0x43          # C key

    KEYEVENTF_KEYUP = 0x0002

    def wait_for_modifiers_released(timeout_sec: float = 0.25):
        """Wait until physical Alt and Shift keys are released by the user"""
        end_time = time.time() + timeout_sec
        while time.time() < end_time:
            alt_pressed = bool(user32.GetAsyncKeyState(VK_MENU) & 0x8000)
            shift_pressed = bool(user32.GetAsyncKeyState(VK_SHIFT) & 0x8000)
            if not (alt_pressed or shift_pressed):
                break
            time.sleep(0.015)

    def release_modifiers():
        """Ensure modifier keys are not stuck down before simulating Ctrl+C"""
        user32.keybd_event(VK_MENU, 0, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_SHIFT, 0, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)

    def send_copy_shortcut():
        """Simulate Ctrl + C keystroke using Windows API keybd_event"""
        wait_for_modifiers_released()
        release_modifiers()
        time.sleep(0.03)
        user32.keybd_event(VK_CONTROL, 0, 0, 0)
        user32.keybd_event(VK_C, 0, 0, 0)
        time.sleep(0.02)
        user32.keybd_event(VK_C, 0, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)

elif IS_MACOS:
    KVK_ANSI_C = 0x08
    _FLAG_SHIFT = 0x00020000
    _FLAG_ALTERNATE = 0x00080000
    _FLAG_COMMAND = 0x00100000

    def wait_for_modifiers_released(timeout_sec: float = 0.25):
        """Wait until physical Option and Shift keys are released by the user"""
        try:
            import Quartz
        except Exception:
            return
        end_time = time.time() + timeout_sec
        while time.time() < end_time:
            flags = Quartz.CGEventSourceFlagsState(Quartz.kCGEventSourceStateHIDSystemState)
            if not (flags & (_FLAG_ALTERNATE | _FLAG_SHIFT)):
                break
            time.sleep(0.015)

    def send_copy_shortcut():
        """Simulate Cmd + C with explicit flags so a still-held Option/Shift doesn't leak in"""
        import Quartz
        wait_for_modifiers_released()
        time.sleep(0.02)
        source = Quartz.CGEventSourceCreate(Quartz.kCGEventSourceStateHIDSystemState)
        key_down = Quartz.CGEventCreateKeyboardEvent(source, KVK_ANSI_C, True)
        key_up = Quartz.CGEventCreateKeyboardEvent(source, KVK_ANSI_C, False)
        Quartz.CGEventSetFlags(key_down, _FLAG_COMMAND)
        Quartz.CGEventSetFlags(key_up, _FLAG_COMMAND)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, key_down)
        time.sleep(0.02)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, key_up)

else:
    def send_copy_shortcut():
        """Unsupported platform: rely on whatever is already in the clipboard"""
        return


# Backwards-compatible alias (older code/tests referenced send_ctrl_c)
send_ctrl_c = send_copy_shortcut


def restore_clipboard_delayed(previous_text: str, delay_sec: float = 0.8):
    """Restore previous clipboard content after a delay so caller app finishes copy"""
    def _worker():
        time.sleep(delay_sec)
        try:
            pyperclip.copy(previous_text)
        except Exception:
            pass

    t = threading.Thread(target=_worker, daemon=True)
    t.start()


def get_selected_text() -> str:
    """
    Simulates the copy shortcut to grab the currently highlighted text anywhere.
    Preserves previous clipboard if configured.
    """
    restore = config.get("restore_clipboard", True)
    old_clipboard = ""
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
        send_copy_shortcut()
    except Exception as e:
        print(f"[TextExtractor] Failed to simulate copy shortcut: {e}")

    # Poll for new clipboard content (up to ~350ms; macOS apps can be a bit slower)
    copied_text = ""
    attempts = 25 if IS_MACOS else 18
    for _ in range(attempts):
        time.sleep(0.02)
        try:
            text = pyperclip.paste()
            if text and text.strip():
                copied_text = text.strip()
                break
        except Exception:
            pass

    # Restore previous clipboard if requested and we had previous text
    if restore and old_clipboard:
        restore_clipboard_delayed(old_clipboard)

    return copied_text
