"""
Windows keyboard simulation (Ctrl+C) and native clipboard access.

Copy is sent through SendInput with hardware scan codes (falls back to keybd_event when
SendInput is blocked by UIPI), after releasing any Alt/Shift still held from the hotkey.
WM_COPY to the focused control is the second-chance copy. The clipboard is read/written
as CF_UNICODETEXT and changes are detected with GetClipboardSequenceNumber, so the user's
clipboard is never wiped.
"""

import time
from functools import cache
from types import SimpleNamespace

from fast_translate.platforms.base import InputBackend

VK_MENU = 0x12  # ALT key
VK_LMENU = 0xA4  # Left ALT
VK_RMENU = 0xA5  # Right ALT
VK_CONTROL = 0x11  # CTRL key
VK_LCONTROL = 0xA2  # Left CTRL
VK_SHIFT = 0x10  # SHIFT key
VK_LSHIFT = 0xA0  # Left SHIFT
VK_RSHIFT = 0xA1  # Right SHIFT
VK_C = 0x43  # 'C' key

KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002

WM_COPY = 0x0301
SMTO_ABORTIFHUNG = 0x0002
CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002
INPUT_KEYBOARD = 1


@cache
def win32():
    """ctypes bindings, created lazily so this module imports on any OS"""
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = wintypes.LPVOID
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalUnlock.restype = wintypes.BOOL
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.OpenClipboard.restype = wintypes.BOOL
    user32.CloseClipboard.argtypes = []
    user32.CloseClipboard.restype = wintypes.BOOL
    user32.EmptyClipboard.argtypes = []
    user32.EmptyClipboard.restype = wintypes.BOOL
    user32.GetClipboardData.argtypes = [wintypes.UINT]
    user32.GetClipboardData.restype = wintypes.HANDLE
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE
    user32.GetClipboardSequenceNumber.argtypes = []
    user32.GetClipboardSequenceNumber.restype = wintypes.DWORD

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [
            ("wVk", wintypes.WORD),
            ("wScan", wintypes.WORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    class HARDWAREINPUT(ctypes.Structure):
        _fields_ = [("uMsg", wintypes.DWORD), ("wParamL", wintypes.WORD), ("wParamH", wintypes.WORD)]

    class MOUSEINPUT(ctypes.Structure):
        _fields_ = [
            ("dx", wintypes.LONG),
            ("dy", wintypes.LONG),
            ("mouseData", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    class _INPUT_UNION(ctypes.Union):
        _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]

    class INPUT(ctypes.Structure):
        _fields_ = [("type", wintypes.DWORD), ("union", _INPUT_UNION)]

    class GUITHREADINFO(ctypes.Structure):
        _fields_ = [
            ("cbSize", wintypes.DWORD),
            ("flags", wintypes.DWORD),
            ("hwndActive", wintypes.HWND),
            ("hwndFocus", wintypes.HWND),
            ("hwndCapture", wintypes.HWND),
            ("hwndMenuOwner", wintypes.HWND),
            ("hwndMoveSize", wintypes.HWND),
            ("hwndCaret", wintypes.HWND),
            ("rcCaret", wintypes.RECT),
        ]

    user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
    user32.SendInput.restype = wintypes.UINT

    return SimpleNamespace(ctypes=ctypes, user32=user32, kernel32=kernel32, INPUT=INPUT, GUITHREADINFO=GUITHREADINFO)


def make_key(vk: int, scan: int = 0, flags: int = 0):
    w = win32()
    inp = w.INPUT()
    inp.type = INPUT_KEYBOARD
    inp.union.ki.wVk = vk
    inp.union.ki.wScan = scan or w.user32.MapVirtualKeyW(vk, 0)
    inp.union.ki.dwFlags = flags
    inp.union.ki.time = 0
    inp.union.ki.dwExtraInfo = 0
    return inp


def _send_inputs(inputs) -> bool:
    w = win32()
    arr = (w.INPUT * len(inputs))(*inputs)
    return w.user32.SendInput(len(inputs), arr, w.ctypes.sizeof(w.INPUT)) == len(inputs)


class WindowsInputBackend(InputBackend):
    def wait_for_modifiers_released(self, timeout_sec: float = 0.5):
        """Wait until physical Alt and Shift keys are released by the user"""
        user32 = win32().user32
        end_time = time.time() + timeout_sec
        while time.time() < end_time:
            alt_pressed = bool(user32.GetAsyncKeyState(VK_MENU) & 0x8000)
            shift_pressed = bool(user32.GetAsyncKeyState(VK_SHIFT) & 0x8000)
            if not (alt_pressed or shift_pressed):
                break
            time.sleep(0.015)

    def release_modifiers(self):
        """Virtually release any stuck modifier keys with exact hardware scan codes"""
        user32 = win32().user32
        user32.keybd_event(VK_LMENU, 0x38, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_RMENU, 0x38, KEYEVENTF_KEYUP | KEYEVENTF_EXTENDEDKEY, 0)
        user32.keybd_event(VK_MENU, 0x38, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_LSHIFT, 0x2A, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_RSHIFT, 0x36, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_SHIFT, 0x2A, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_LCONTROL, 0x1D, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_CONTROL, 0x1D, KEYEVENTF_KEYUP, 0)
        try:
            _send_inputs(
                [
                    make_key(VK_LMENU, 0x38, KEYEVENTF_KEYUP),
                    make_key(VK_RMENU, 0x38, KEYEVENTF_KEYUP | KEYEVENTF_EXTENDEDKEY),
                    make_key(VK_MENU, 0x38, KEYEVENTF_KEYUP),
                    make_key(VK_LSHIFT, 0x2A, KEYEVENTF_KEYUP),
                    make_key(VK_SHIFT, 0x2A, KEYEVENTF_KEYUP),
                ]
            )
        except Exception:
            pass

    def send_copy_shortcut(self) -> None:
        """Ctrl+C via SendInput with scan codes, keybd_event if SendInput is blocked"""
        user32 = win32().user32
        self.wait_for_modifiers_released(timeout_sec=0.5)
        self.release_modifiers()
        time.sleep(0.015)
        try:
            sent = _send_inputs(
                [
                    make_key(VK_CONTROL, 0x1D, 0),
                    make_key(VK_C, 0x2E, 0),
                    make_key(VK_C, 0x2E, KEYEVENTF_KEYUP),
                    make_key(VK_CONTROL, 0x1D, KEYEVENTF_KEYUP),
                ]
            )
        except Exception:
            sent = False
        if not sent:
            user32.keybd_event(VK_CONTROL, 0x1D, 0, 0)
            user32.keybd_event(VK_C, 0x2E, 0, 0)
            time.sleep(0.02)
            user32.keybd_event(VK_C, 0x2E, KEYEVENTF_KEYUP, 0)
            user32.keybd_event(VK_CONTROL, 0x1D, KEYEVENTF_KEYUP, 0)

    def send_fallback_copy(self) -> bool:
        """Send WM_COPY directly to the focused control of the foreground window"""
        w = win32()
        try:
            fg = w.user32.GetForegroundWindow()
            if not fg:
                return False
            gui = w.GUITHREADINFO(cbSize=w.ctypes.sizeof(w.GUITHREADINFO))
            tid = w.user32.GetWindowThreadProcessId(fg, None)
            target = fg
            if w.user32.GetGUIThreadInfo(tid, w.ctypes.byref(gui)) and gui.hwndFocus:
                target = gui.hwndFocus
            w.user32.SendMessageTimeoutW(target, WM_COPY, 0, 0, SMTO_ABORTIFHUNG, 150, None)
            return True
        except Exception:
            return False

    def clipboard_change_count(self) -> int | None:
        return int(win32().user32.GetClipboardSequenceNumber())

    def get_clipboard_text(self) -> str:
        """Read CF_UNICODETEXT with retry (another app may hold the clipboard open)"""
        w = win32()
        for _ in range(25):
            if w.user32.OpenClipboard(0):
                break
            time.sleep(0.02)
        else:
            return ""
        try:
            h_data = w.user32.GetClipboardData(CF_UNICODETEXT)
            if not h_data:
                return ""
            ptr = w.kernel32.GlobalLock(h_data)
            if not ptr:
                return ""
            try:
                return str(w.ctypes.wstring_at(ptr))
            finally:
                w.kernel32.GlobalUnlock(h_data)
        finally:
            w.user32.CloseClipboard()

    def set_clipboard_text(self, text: str) -> bool:
        """Write CF_UNICODETEXT with retry"""
        if text is None:
            return False
        w = win32()
        data_bytes = (text + "\0").encode("utf-16le")
        h_mem = w.kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data_bytes))
        if not h_mem:
            return False
        ptr = w.kernel32.GlobalLock(h_mem)
        if not ptr:
            w.kernel32.GlobalFree(h_mem)
            return False
        w.ctypes.memmove(ptr, data_bytes, len(data_bytes))
        w.kernel32.GlobalUnlock(h_mem)
        for _ in range(25):
            if w.user32.OpenClipboard(0):
                break
            time.sleep(0.02)
        else:
            w.kernel32.GlobalFree(h_mem)
            return False
        try:
            w.user32.EmptyClipboard()
            w.user32.SetClipboardData(CF_UNICODETEXT, h_mem)
            return True
        finally:
            w.user32.CloseClipboard()
