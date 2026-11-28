"""macOS keyboard simulation (Cmd+C) via Quartz CGEventPost. Requires Accessibility permission."""
import time

from src.platforms.base import InputBackend

KVK_ANSI_C = 0x08
FLAG_SHIFT = 0x00020000
FLAG_ALTERNATE = 0x00080000
FLAG_COMMAND = 0x00100000


class MacInputBackend(InputBackend):
    def _wait_for_modifiers_released(self, timeout_sec: float = 0.25):
        """Wait until physical Option and Shift keys are released by the user"""
        import Quartz
        end_time = time.time() + timeout_sec
        while time.time() < end_time:
            flags = Quartz.CGEventSourceFlagsState(Quartz.kCGEventSourceStateHIDSystemState)
            if not (flags & (FLAG_ALTERNATE | FLAG_SHIFT)):
                break
            time.sleep(0.015)

    def send_copy_shortcut(self) -> None:
        """Explicit Cmd flag so a still-held Option/Shift doesn't leak into the shortcut"""
        import Quartz
        self._wait_for_modifiers_released()
        time.sleep(0.02)
        source = Quartz.CGEventSourceCreate(Quartz.kCGEventSourceStateHIDSystemState)
        key_down = Quartz.CGEventCreateKeyboardEvent(source, KVK_ANSI_C, True)
        key_up = Quartz.CGEventCreateKeyboardEvent(source, KVK_ANSI_C, False)
        Quartz.CGEventSetFlags(key_down, FLAG_COMMAND)
        Quartz.CGEventSetFlags(key_up, FLAG_COMMAND)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, key_down)
        time.sleep(0.02)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, key_up)
