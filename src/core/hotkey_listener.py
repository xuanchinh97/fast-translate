"""
Global hotkey listener (cross-platform).

- Windows: Kernel RegisterHotKey on a top-level QWidget HWND (+ `keyboard` hook fallback)
- macOS:   Quartz CGEventTap (dedicated CFRunLoop thread) matching virtual keycodes,
           matched shortcuts are swallowed so e.g. Option+D doesn't type "∂" in the front app.

Both backends expose the same Qt signals: `text_hotkey_triggered`, `ocr_hotkey_triggered`.
"""
import time
from PySide6.QtCore import Qt, QObject, Signal
from src.config import config
from src.core.platform_utils import IS_WINDOWS, IS_MACOS


def _log(msg: str):
    try:
        from src.main import log
        log(msg)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Windows hotkey parsing
# ---------------------------------------------------------------------------
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_WIN = 0x0008
MOD_NOREPEAT = 0x4000

WM_HOTKEY = 0x0312
HOTKEY_ID_TEXT = 1001
HOTKEY_ID_OCR = 1002


def parse_hotkey(s: str) -> tuple[int, int]:
    """Parse 'alt+shift+d' into (Windows MOD_* flags, Windows virtual key code)"""
    parts = [p.strip().lower() for p in s.split("+")]
    mods = MOD_NOREPEAT
    vk = 0
    for p in parts:
        if p in ("alt", "option"):
            mods |= MOD_ALT
        elif p in ("ctrl", "control"):
            mods |= MOD_CONTROL
        elif p == "shift":
            mods |= MOD_SHIFT
        elif p in ("win", "cmd", "command"):
            mods |= MOD_WIN
        elif p.startswith("f") and p[1:].isdigit():
            vk = 0x70 + (int(p[1:]) - 1)
        elif len(p) == 1:
            vk = ord(p.upper())
    return mods, vk


# ---------------------------------------------------------------------------
# macOS hotkey parsing (pure Python so it can be unit-tested on any OS)
# ---------------------------------------------------------------------------
# CGEventFlags masks
MAC_FLAG_SHIFT = 0x00020000
MAC_FLAG_CONTROL = 0x00040000
MAC_FLAG_ALTERNATE = 0x00080000
MAC_FLAG_COMMAND = 0x00100000
MAC_MODIFIER_MASK = MAC_FLAG_SHIFT | MAC_FLAG_CONTROL | MAC_FLAG_ALTERNATE | MAC_FLAG_COMMAND

# Carbon kVK_* virtual keycodes (ANSI layout position; independent of Option-modified chars)
MAC_KEYCODES = {
    "a": 0x00, "s": 0x01, "d": 0x02, "f": 0x03, "h": 0x04, "g": 0x05, "z": 0x06,
    "x": 0x07, "c": 0x08, "v": 0x09, "b": 0x0B, "q": 0x0C, "w": 0x0D, "e": 0x0E,
    "r": 0x0F, "y": 0x10, "t": 0x11, "1": 0x12, "2": 0x13, "3": 0x14, "4": 0x15,
    "6": 0x16, "5": 0x17, "=": 0x18, "9": 0x19, "7": 0x1A, "-": 0x1B, "8": 0x1C,
    "0": 0x1D, "]": 0x1E, "o": 0x1F, "u": 0x20, "[": 0x21, "i": 0x22, "p": 0x23,
    "l": 0x25, "j": 0x26, "'": 0x27, "k": 0x28, ";": 0x29, "\\": 0x2A, ",": 0x2B,
    "/": 0x2C, "n": 0x2D, "m": 0x2E, ".": 0x2F, "space": 0x31, "`": 0x32,
    "f1": 0x7A, "f2": 0x78, "f3": 0x63, "f4": 0x76, "f5": 0x60, "f6": 0x61,
    "f7": 0x62, "f8": 0x64, "f9": 0x65, "f10": 0x6D, "f11": 0x67, "f12": 0x6F,
}


def parse_hotkey_mac(s: str) -> tuple[int, int]:
    """Parse 'alt+shift+d' into (CGEventFlags modifier mask, macOS virtual keycode). Keycode -1 if unknown."""
    parts = [p.strip().lower() for p in s.split("+") if p.strip()]
    mods = 0
    keycode = -1
    for p in parts:
        if p in ("alt", "option", "opt"):
            mods |= MAC_FLAG_ALTERNATE
        elif p in ("ctrl", "control"):
            mods |= MAC_FLAG_CONTROL
        elif p == "shift":
            mods |= MAC_FLAG_SHIFT
        elif p in ("cmd", "command", "win", "meta"):
            mods |= MAC_FLAG_COMMAND
        elif p in MAC_KEYCODES:
            keycode = MAC_KEYCODES[p]
    return mods, keycode


def mac_event_matches(flags: int, keycode: int, hotkey: tuple[int, int]) -> bool:
    """Exact modifier match (ignores caps lock / fn / numpad bits) + keycode match"""
    mods, hk_keycode = hotkey
    return hk_keycode >= 0 and keycode == hk_keycode and (flags & MAC_MODIFIER_MASK) == mods


# ---------------------------------------------------------------------------
# Shared debounce / signal logic
# ---------------------------------------------------------------------------
class _HotkeyMixin:
    def _init_state(self):
        self._is_running = False
        self._last_trigger_text = 0.0
        self._last_trigger_ocr = 0.0

    def _on_text_pressed(self):
        now = time.time()
        if now - self._last_trigger_text < 0.35:
            return
        self._last_trigger_text = now
        _log("[Hotkey] Triggered: Text")
        self.text_hotkey_triggered.emit()

    def _on_ocr_pressed(self):
        now = time.time()
        if now - self._last_trigger_ocr < 0.35:
            return
        self._last_trigger_ocr = now
        _log("[Hotkey] Triggered: OCR")
        self.ocr_hotkey_triggered.emit()

    @staticmethod
    def _configured_hotkeys() -> tuple[str, str]:
        text_hk = config.get("hotkey_text", "alt+d").strip().lower()
        ocr_hk = config.get("hotkey_ocr", "alt+shift+d").strip().lower()
        return text_hk, ocr_hk


if IS_WINDOWS:
    import ctypes
    from ctypes import wintypes
    from PySide6.QtWidgets import QWidget

    user32 = ctypes.windll.user32

    class HotkeyListener(_HotkeyMixin, QWidget):
        """
        Dual-engine Hotkey Listener (Windows):
        1. Primary: Windows Kernel RegisterHotKey via Top-Level QWidget nativeEvent (immune to antivirus/hook blocking)
        2. Secondary: Python keyboard low-level hook (fast fallback)
        Debounced with 350ms window to prevent duplicate triggering.
        """
        text_hotkey_triggered = Signal()
        ocr_hotkey_triggered = Signal()

        def __init__(self, parent=None):
            super().__init__(None, Qt.WindowType.Window)
            self.hwnd = int(self.winId())
            self._init_state()

        def start(self):
            if self._is_running:
                return
            text_hk, ocr_hk = self._configured_hotkeys()
            m1, k1 = parse_hotkey(text_hk)
            m2, k2 = parse_hotkey(ocr_hk)

            # 1. Register with Windows Kernel on this top-level HWND
            r1 = user32.RegisterHotKey(self.hwnd, HOTKEY_ID_TEXT, m1, k1)
            r2 = user32.RegisterHotKey(self.hwnd, HOTKEY_ID_OCR, m2, k2)
            _log(f"[Hotkey] Windows Kernel Register: Text({text_hk} -> {r1}), OCR({ocr_hk} -> {r2}) [HWND={self.hwnd}]")

            # 2. Also register keyboard module hook as complementary engine
            try:
                import keyboard
                keyboard.add_hotkey(text_hk, self._on_text_pressed, suppress=False)
                keyboard.add_hotkey(ocr_hk, self._on_ocr_pressed, suppress=False)
                _log(f"[Hotkey] Low-level keyboard hook active: Text({text_hk}), OCR({ocr_hk})")
            except Exception as e:
                _log(f"[Hotkey] Low-level hook registration skipped: {e}")

            self._is_running = True

        def nativeEvent(self, eventType, message):
            """Processes Windows Kernel WM_HOTKEY messages dispatched directly to this HWND"""
            if eventType == b"windows_generic_MSG":
                msg = wintypes.MSG.from_address(int(message))
                if msg.message == WM_HOTKEY:
                    if msg.wParam == HOTKEY_ID_TEXT:
                        self._on_text_pressed()
                        return True, 0
                    elif msg.wParam == HOTKEY_ID_OCR:
                        self._on_ocr_pressed()
                        return True, 0
            return super().nativeEvent(eventType, message)

        def stop(self):
            if self._is_running:
                user32.UnregisterHotKey(self.hwnd, HOTKEY_ID_TEXT)
                user32.UnregisterHotKey(self.hwnd, HOTKEY_ID_OCR)
                try:
                    import keyboard
                    keyboard.unhook_all_hotkeys()
                except Exception:
                    pass
                self._is_running = False

else:
    class HotkeyListener(_HotkeyMixin, QObject):
        """
        macOS Hotkey Listener based on a Quartz CGEventTap.
        Requires Accessibility (and Input Monitoring) permission for the Python / app binary.
        The tap callback runs on a dedicated CFRunLoop thread, so we hop back to the Qt main
        thread through queued internal signals.
        """
        text_hotkey_triggered = Signal()
        ocr_hotkey_triggered = Signal()
        _text_from_tap = Signal()
        _ocr_from_tap = Signal()

        def __init__(self, parent=None):
            super().__init__(parent)
            self._init_state()
            self._tap = None
            self._run_loop = None
            self._thread = None
            self._tap_callback = None
            self._hk_text = (0, -1)
            self._hk_ocr = (0, -1)
            self._text_from_tap.connect(self._on_text_pressed, Qt.ConnectionType.QueuedConnection)
            self._ocr_from_tap.connect(self._on_ocr_pressed, Qt.ConnectionType.QueuedConnection)

        def _intercept(self, event_type, event):
            """Runs inside the event tap: must be fast. Return None to swallow the event."""
            try:
                import Quartz
                if event_type != Quartz.kCGEventKeyDown:
                    return event
                keycode = Quartz.CGEventGetIntegerValueField(event, Quartz.kCGKeyboardEventKeycode)
                flags = Quartz.CGEventGetFlags(event)
                is_repeat = Quartz.CGEventGetIntegerValueField(event, Quartz.kCGKeyboardEventAutorepeat)
                if mac_event_matches(flags, keycode, self._hk_ocr):
                    if not is_repeat:
                        self._ocr_from_tap.emit()
                    return None
                if mac_event_matches(flags, keycode, self._hk_text):
                    if not is_repeat:
                        self._text_from_tap.emit()
                    return None
            except Exception:
                pass
            return event

        def _run_event_tap(self):
            """Background thread: create a CGEventTap and spin its own CFRunLoop"""
            import Quartz

            def _callback(proxy, event_type, event, refcon):
                # macOS disables slow/idle taps; re-enable transparently
                if event_type in (Quartz.kCGEventTapDisabledByTimeout,
                                  Quartz.kCGEventTapDisabledByUserInput):
                    if self._tap is not None:
                        Quartz.CGEventTapEnable(self._tap, True)
                    return event
                return self._intercept(event_type, event)

            self._tap_callback = _callback  # keep a strong reference for PyObjC
            self._tap = Quartz.CGEventTapCreate(
                Quartz.kCGSessionEventTap,
                Quartz.kCGHeadInsertEventTap,
                Quartz.kCGEventTapOptionDefault,
                Quartz.CGEventMaskBit(Quartz.kCGEventKeyDown),
                _callback,
                None,
            )
            if not self._tap:
                _log("[Hotkey] CGEventTapCreate failed: grant Accessibility / Input Monitoring "
                     "permission (System Settings > Privacy & Security) then restart the app")
                return

            source = Quartz.CFMachPortCreateRunLoopSource(None, self._tap, 0)
            self._run_loop = Quartz.CFRunLoopGetCurrent()
            Quartz.CFRunLoopAddSource(self._run_loop, source, Quartz.kCFRunLoopCommonModes)
            Quartz.CGEventTapEnable(self._tap, True)
            _log("[Hotkey] macOS event tap running")
            Quartz.CFRunLoopRun()
            _log("[Hotkey] macOS event tap stopped")

        def start(self):
            if self._is_running:
                return
            text_hk, ocr_hk = self._configured_hotkeys()
            self._hk_text = parse_hotkey_mac(text_hk)
            self._hk_ocr = parse_hotkey_mac(ocr_hk)
            _log(f"[Hotkey] Parsed hotkeys: Text({text_hk} -> {self._hk_text}), OCR({ocr_hk} -> {self._hk_ocr})")

            if IS_MACOS:
                import threading
                self._thread = threading.Thread(target=self._run_event_tap, name="FastTranslateHotkeys", daemon=True)
                self._thread.start()
            else:
                _log("[Hotkey] Unsupported platform: global hotkeys disabled (use the tray menu)")

            self._is_running = True

        def stop(self):
            if self._is_running:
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
                self._is_running = False
