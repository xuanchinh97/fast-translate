"""
Start FastTranslate automatically at login.

- Windows: HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run registry value
- macOS:   ~/Library/LaunchAgents/com.fasttranslate.app.plist (RunAtLoad)
"""
import sys
import plistlib
from pathlib import Path
from src.core.platform_utils import IS_WINDOWS, IS_MACOS

APP_NAME = "FastTranslate"
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# --- Windows ---
REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"

# --- macOS ---
LAUNCH_AGENT_LABEL = "com.fasttranslate.app"
LAUNCH_AGENTS_DIR = Path.home() / "Library" / "LaunchAgents"
LAUNCH_AGENT_PLIST = LAUNCH_AGENTS_DIR / f"{LAUNCH_AGENT_LABEL}.plist"


def _mac_python_executable() -> str:
    venv_python = PROJECT_ROOT / ".venv" / "bin" / "python"
    return str(venv_python if venv_python.exists() else Path(sys.executable))


def get_startup_command() -> str:
    """Returns the command line used to launch FastTranslate silently at login"""
    main_py = PROJECT_ROOT / "src" / "main.py"
    if IS_MACOS:
        return f'"{_mac_python_executable()}" "{main_py}"'
    pythonw_exe = PROJECT_ROOT / ".venv" / "Scripts" / "pythonw.exe"
    return f'"{pythonw_exe}" "{main_py}"'


def build_launch_agent_plist() -> dict:
    """LaunchAgent definition for macOS (pure function, unit-testable on any OS)"""
    return {
        "Label": LAUNCH_AGENT_LABEL,
        "ProgramArguments": [_mac_python_executable(), str(PROJECT_ROOT / "src" / "main.py")],
        "WorkingDirectory": str(PROJECT_ROOT),
        "RunAtLoad": True,
        "KeepAlive": False,
        "ProcessType": "Interactive",
        "StandardOutPath": "/dev/null",
        "StandardErrorPath": "/dev/null",
    }


# ---------------------------------------------------------------------------
# Windows implementation
# ---------------------------------------------------------------------------
def _win_is_enabled() -> bool:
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


def _win_enable() -> bool:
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


def _win_disable() -> bool:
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


# ---------------------------------------------------------------------------
# macOS implementation
# ---------------------------------------------------------------------------
def _mac_is_enabled() -> bool:
    try:
        if not LAUNCH_AGENT_PLIST.exists():
            return False
        with open(LAUNCH_AGENT_PLIST, "rb") as f:
            data = plistlib.load(f)
        return data.get("ProgramArguments") == build_launch_agent_plist()["ProgramArguments"]
    except Exception:
        return False


def _mac_enable() -> bool:
    try:
        LAUNCH_AGENTS_DIR.mkdir(parents=True, exist_ok=True)
        with open(LAUNCH_AGENT_PLIST, "wb") as f:
            plistlib.dump(build_launch_agent_plist(), f)
        return True
    except Exception:
        return False


def _mac_disable() -> bool:
    try:
        LAUNCH_AGENT_PLIST.unlink(missing_ok=True)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def is_autostart_enabled() -> bool:
    """Checks whether FastTranslate is registered to start at login"""
    if IS_WINDOWS:
        return _win_is_enabled()
    if IS_MACOS:
        return _mac_is_enabled()
    return False


def enable_autostart() -> bool:
    """Enables FastTranslate to start automatically when user logs in"""
    if IS_WINDOWS:
        return _win_enable()
    if IS_MACOS:
        return _mac_enable()
    return False


def disable_autostart() -> bool:
    """Removes FastTranslate from login items"""
    if IS_WINDOWS:
        return _win_disable()
    if IS_MACOS:
        return _mac_disable()
    return True


def set_autostart(enable: bool) -> bool:
    return enable_autostart() if enable else disable_autostart()
