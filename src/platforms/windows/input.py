"""Windows keyboard simulation (Ctrl+C) via user32.keybd_event."""
import time

from src.platforms.base import InputBackend

VK_MENU = 0x12       # ALT key
VK_CONTROL = 0x11    # CTRL key
VK_SHIFT = 0x10      # SHIFT key
VK_C = 0x43          # C key
KEYEVENTF_KEYUP = 0x0002


class WindowsInputBackend(InputBackend):
    @staticmethod
    def _user32():
        import ctypes
        return ctypes.windll.user32

    def _wait_for_modifiers_released(self, timeout_sec: float = 0.25):
        """Wait until physical Alt and Shift keys are released by the user"""
        user32 = self._user32()
        end_time = time.time() + timeout_sec
        while time.time() < end_time:
            alt_pressed = bool(user32.GetAsyncKeyState(VK_MENU) & 0x8000)
            shift_pressed = bool(user32.GetAsyncKeyState(VK_SHIFT) & 0x8000)
            if not (alt_pressed or shift_pressed):
                break
            time.sleep(0.015)

    def _release_modifiers(self):
        """Ensure modifier keys are not stuck down before simulating Ctrl+C"""
        user32 = self._user32()
        user32.keybd_event(VK_MENU, 0, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_SHIFT, 0, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)

    def send_copy_shortcut(self) -> None:
        user32 = self._user32()
        self._wait_for_modifiers_released()
        self._release_modifiers()
        time.sleep(0.03)
        user32.keybd_event(VK_CONTROL, 0, 0, 0)
        user32.keybd_event(VK_C, 0, 0, 0)
        time.sleep(0.02)
        user32.keybd_event(VK_C, 0, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)
