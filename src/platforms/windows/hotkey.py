"""
Windows global hotkeys, dual engine:
1. Primary: kernel RegisterHotKey on a hidden top-level QWidget (WM_HOTKEY via nativeEvent),
   immune to antivirus / hook blocking.
2. Secondary: `keyboard` low-level hook (fast fallback).
Duplicate triggers from both engines are debounced by core.HotkeyListener.
"""
from typing import Dict

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget

from src.logger import log
from src.platforms.base import HotkeyBackend, HotkeyCallback

MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_WIN = 0x0008
MOD_NOREPEAT = 0x4000

WM_HOTKEY = 0x0312
HOTKEY_ID_BASE = 1001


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


class _HotkeyWindow(QWidget):
    """Hidden top-level window that receives WM_HOTKEY messages"""

    def __init__(self, on_hotkey_id):
        super().__init__(None, Qt.WindowType.Window)
        self._on_hotkey_id = on_hotkey_id

    def nativeEvent(self, eventType, message):
        if eventType == b"windows_generic_MSG":
            from ctypes import wintypes
            msg = wintypes.MSG.from_address(int(message))
            if msg.message == WM_HOTKEY and self._on_hotkey_id(int(msg.wParam)):
                return True, 0
        return super().nativeEvent(eventType, message)


class WindowsHotkeyBackend(HotkeyBackend):
    def __init__(self):
        self._window = None
        self._actions_by_id: Dict[int, str] = {}
        self._callback = None
        self._keyboard_hooked = False

    def _on_hotkey_id(self, hotkey_id: int) -> bool:
        action = self._actions_by_id.get(hotkey_id)
        if action and self._callback:
            self._callback(action)
            return True
        return False

    def start(self, bindings: Dict[str, str], callback: HotkeyCallback) -> bool:
        import ctypes
        user32 = ctypes.windll.user32

        self._callback = callback
        self._window = _HotkeyWindow(self._on_hotkey_id)
        hwnd = int(self._window.winId())
        any_ok = False

        # 1. Register with Windows Kernel on this top-level HWND
        for i, (action, hotkey) in enumerate(bindings.items()):
            hotkey_id = HOTKEY_ID_BASE + i
            mods, vk = parse_hotkey(hotkey)
            ok = bool(user32.RegisterHotKey(hwnd, hotkey_id, mods, vk))
            if ok:
                self._actions_by_id[hotkey_id] = action
                any_ok = True
            log(f"[Hotkey] Windows Kernel Register: {action}({hotkey}) -> {ok} [HWND={hwnd}]")

        # 2. Also register keyboard module hook as complementary engine
        try:
            import keyboard
            for action, hotkey in bindings.items():
                keyboard.add_hotkey(hotkey, lambda a=action: callback(a), suppress=False)
            self._keyboard_hooked = True
            any_ok = True
            log(f"[Hotkey] Low-level keyboard hook active: {bindings}")
        except Exception as e:
            log(f"[Hotkey] Low-level hook registration skipped: {e}")

        return any_ok

    def stop(self) -> None:
        import ctypes
        if self._window is not None:
            hwnd = int(self._window.winId())
            for hotkey_id in list(self._actions_by_id):
                ctypes.windll.user32.UnregisterHotKey(hwnd, hotkey_id)
            self._actions_by_id.clear()
            self._window.deleteLater()
            self._window = None
        if self._keyboard_hooked:
            try:
                import keyboard
                keyboard.unhook_all_hotkeys()
            except Exception:
                pass
            self._keyboard_hooked = False
