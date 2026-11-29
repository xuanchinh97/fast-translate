r"""Windows autostart via HKCU\Software\Microsoft\Windows\CurrentVersion\Run."""

import sys
from pathlib import Path

from fast_translate.platforms.base import AutostartBackend

REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "FastTranslate"


def get_startup_command() -> str:
    """Command line used to launch FastTranslate silently at login"""
    if getattr(sys, "frozen", False):  # PyInstaller build: the .exe itself
        return f'"{sys.executable}"'
    # Running from Python: the windowless interpreter of the same environment (venv)
    pythonw_exe = Path(sys.executable).with_name("pythonw.exe")
    if not pythonw_exe.exists():
        pythonw_exe = Path(sys.executable)
    return f'"{pythonw_exe}" -m fast_translate'


class WindowsAutostartBackend(AutostartBackend):
    def is_enabled(self) -> bool:
        import winreg

        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY, 0, winreg.KEY_READ)
            try:
                val, _ = winreg.QueryValueEx(key, APP_NAME)
                return bool(val)
            except FileNotFoundError:
                return False
            finally:
                winreg.CloseKey(key)
        except Exception:
            return False

    def enable(self) -> bool:
        import winreg

        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY, 0, winreg.KEY_SET_VALUE)
            try:
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, get_startup_command())
                return True
            finally:
                winreg.CloseKey(key)
        except Exception:
            return False

    def disable(self) -> bool:
        import winreg

        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY, 0, winreg.KEY_SET_VALUE)
            try:
                winreg.DeleteValue(key, APP_NAME)
                return True
            except FileNotFoundError:
                return True
            finally:
                winreg.CloseKey(key)
        except Exception:
            return False
