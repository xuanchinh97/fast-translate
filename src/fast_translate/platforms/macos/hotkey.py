"""
macOS global hotkeys via a Quartz CGEventTap running on a dedicated CFRunLoop thread.

Matching uses virtual keycodes (keyboard position), so Option+D works even though
it produces "∂"; matched events are swallowed so that character never reaches the
front application. Requires Accessibility / Input Monitoring permission.
"""

import threading

from fast_translate.logger import log
from fast_translate.platforms.base import HotkeyBackend, HotkeyCallback

# CGEventFlags masks
FLAG_SHIFT = 0x00020000
FLAG_CONTROL = 0x00040000
FLAG_ALTERNATE = 0x00080000
FLAG_COMMAND = 0x00100000
MODIFIER_MASK = FLAG_SHIFT | FLAG_CONTROL | FLAG_ALTERNATE | FLAG_COMMAND

# Carbon kVK_* virtual keycodes (ANSI layout position; independent of Option-modified chars)
KEYCODES = {
    "a": 0x00,
    "s": 0x01,
    "d": 0x02,
    "f": 0x03,
    "h": 0x04,
    "g": 0x05,
    "z": 0x06,
    "x": 0x07,
    "c": 0x08,
    "v": 0x09,
    "b": 0x0B,
    "q": 0x0C,
    "w": 0x0D,
    "e": 0x0E,
    "r": 0x0F,
    "y": 0x10,
    "t": 0x11,
    "1": 0x12,
    "2": 0x13,
    "3": 0x14,
    "4": 0x15,
    "6": 0x16,
    "5": 0x17,
    "=": 0x18,
    "9": 0x19,
    "7": 0x1A,
    "-": 0x1B,
    "8": 0x1C,
    "0": 0x1D,
    "]": 0x1E,
    "o": 0x1F,
    "u": 0x20,
    "[": 0x21,
    "i": 0x22,
    "p": 0x23,
    "l": 0x25,
    "j": 0x26,
    "'": 0x27,
    "k": 0x28,
    ";": 0x29,
    "\\": 0x2A,
    ",": 0x2B,
    "/": 0x2C,
    "n": 0x2D,
    "m": 0x2E,
    ".": 0x2F,
    "space": 0x31,
    "`": 0x32,
    "f1": 0x7A,
    "f2": 0x78,
    "f3": 0x63,
    "f4": 0x76,
    "f5": 0x60,
    "f6": 0x61,
    "f7": 0x62,
    "f8": 0x64,
    "f9": 0x65,
    "f10": 0x6D,
    "f11": 0x67,
    "f12": 0x6F,
}

START_TIMEOUT_SEC = 2.0

Hotkey = tuple[int, int]  # (modifier mask, keycode)


def parse_hotkey(s: str) -> Hotkey:
    """Parse 'alt+shift+d' into (CGEventFlags modifier mask, macOS keycode). Keycode -1 if unknown."""
    parts = [p.strip().lower() for p in s.split("+") if p.strip()]
    mods = 0
    keycode = -1
    for p in parts:
        if p in ("alt", "option", "opt"):
            mods |= FLAG_ALTERNATE
        elif p in ("ctrl", "control"):
            mods |= FLAG_CONTROL
        elif p == "shift":
            mods |= FLAG_SHIFT
        elif p in ("cmd", "command", "win", "meta"):
            mods |= FLAG_COMMAND
        elif p in KEYCODES:
            keycode = KEYCODES[p]
    return mods, keycode


def event_matches(flags: int, keycode: int, hotkey: Hotkey) -> bool:
    """Exact modifier match (ignores caps lock / fn / numpad bits) + keycode match"""
    mods, hk_keycode = hotkey
    return hk_keycode >= 0 and keycode == hk_keycode and (flags & MODIFIER_MASK) == mods


class MacHotkeyBackend(HotkeyBackend):
    def __init__(self):
        self._bindings: list[tuple[str, Hotkey]] = []
        self._callback = None
        self._tap = None
        self._run_loop = None
        self._thread = None
        self._tap_callback = None
        # Set by the tap thread once CGEventTapCreate has succeeded or failed
        self._ready = threading.Event()

    def _intercept(self, event_type, event):
        """Runs inside the event tap: must be fast. Return None to swallow the event."""
        try:
            import Quartz

            if event_type != Quartz.kCGEventKeyDown:
                return event
            keycode = Quartz.CGEventGetIntegerValueField(event, Quartz.kCGKeyboardEventKeycode)
            flags = Quartz.CGEventGetFlags(event)
            is_repeat = Quartz.CGEventGetIntegerValueField(event, Quartz.kCGKeyboardEventAutorepeat)
            for action, hotkey in self._bindings:
                if event_matches(flags, keycode, hotkey):
                    if not is_repeat and self._callback:
                        self._callback(action)
                    return None
        except Exception:
            pass
        return event

    def _run_event_tap(self):
        try:
            self._create_tap_and_run()
        except Exception as e:
            log(f"[Hotkey] macOS event tap crashed: {e}")
            self._tap = None
        finally:
            self._ready.set()  # never leave start() waiting

    def _create_tap_and_run(self):
        import Quartz

        def _tap_callback(proxy, event_type, event, refcon):
            # macOS disables slow/idle taps; re-enable transparently
            if event_type in (Quartz.kCGEventTapDisabledByTimeout, Quartz.kCGEventTapDisabledByUserInput):
                if self._tap is not None:
                    Quartz.CGEventTapEnable(self._tap, True)
                return event
            return self._intercept(event_type, event)

        self._tap_callback = _tap_callback  # keep a strong reference for PyObjC
        self._tap = Quartz.CGEventTapCreate(
            Quartz.kCGSessionEventTap,
            Quartz.kCGHeadInsertEventTap,
            Quartz.kCGEventTapOptionDefault,
            Quartz.CGEventMaskBit(Quartz.kCGEventKeyDown),
            _tap_callback,
            None,
        )
        if not self._tap:
            self._tap = None
            log(
                "[Hotkey] CGEventTapCreate failed: grant Accessibility / Input Monitoring "
                "permission (System Settings > Privacy & Security) then restart the app"
            )
            self._ready.set()
            return

        source = Quartz.CFMachPortCreateRunLoopSource(None, self._tap, 0)
        self._run_loop = Quartz.CFRunLoopGetCurrent()
        Quartz.CFRunLoopAddSource(self._run_loop, source, Quartz.kCFRunLoopCommonModes)
        Quartz.CGEventTapEnable(self._tap, True)
        log("[Hotkey] macOS event tap running")
        self._ready.set()
        Quartz.CFRunLoopRun()
        log("[Hotkey] macOS event tap stopped")

    def start(self, bindings: dict[str, str], callback: HotkeyCallback) -> bool:
        self._callback = callback
        self._bindings = [(action, parse_hotkey(hk)) for action, hk in bindings.items()]
        log(f"[Hotkey] macOS hotkeys: {self._bindings}")
        self._ready.clear()
        self._thread = threading.Thread(target=self._run_event_tap, name="FastTranslateHotkeys", daemon=True)
        self._thread.start()
        # Report the real outcome: the tap is created on the thread, usually within milliseconds
        if not self._ready.wait(timeout=START_TIMEOUT_SEC):
            log("[Hotkey] macOS event tap did not start in time")
            return False
        return self._tap is not None

    def stop(self) -> None:
        try:
            import Quartz

            if self._tap is not None:
                Quartz.CGEventTapEnable(self._tap, False)
            if self._run_loop is not None:
                Quartz.CFRunLoopStop(self._run_loop)
        except Exception:
            pass
        self._tap = None
        self._run_loop = None
