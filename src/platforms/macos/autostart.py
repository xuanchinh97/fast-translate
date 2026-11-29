"""macOS autostart via a LaunchAgent: ~/Library/LaunchAgents/com.fasttranslate.app.plist (RunAtLoad)."""
import plistlib
import sys
from pathlib import Path

from src.logger import PROJECT_ROOT, log
from src.platforms.base import AutostartBackend

LAUNCH_AGENT_LABEL = "com.fasttranslate.app"
LAUNCH_AGENTS_DIR = Path.home() / "Library" / "LaunchAgents"
LAUNCH_AGENT_PLIST = LAUNCH_AGENTS_DIR / f"{LAUNCH_AGENT_LABEL}.plist"


def python_executable() -> str:
    venv_python = PROJECT_ROOT / ".venv" / "bin" / "python"
    return str(venv_python if venv_python.exists() else Path(sys.executable))


def program_arguments() -> list:
    """Frozen app bundle -> its executable; source checkout -> venv python + main.py"""
    if getattr(sys, "frozen", False):
        return [sys.executable]
    return [python_executable(), str(PROJECT_ROOT / "src" / "main.py")]


def is_transient_location(executable: str) -> bool:
    """
    Running straight from a mounted .dmg (/Volumes/...) or from Gatekeeper's
    App Translocation copy: the path disappears later, so it must not be used
    for the LaunchAgent. The user should first move the app to /Applications.
    """
    return executable.startswith("/Volumes/") or "/AppTranslocation/" in executable


def build_launch_agent_plist() -> dict:
    """LaunchAgent definition (pure function, unit-testable on any OS)"""
    return {
        "Label": LAUNCH_AGENT_LABEL,
        "ProgramArguments": program_arguments(),
        "WorkingDirectory": str(PROJECT_ROOT),
        "RunAtLoad": True,
        "KeepAlive": False,
        "ProcessType": "Interactive",
        "StandardOutPath": "/dev/null",
        "StandardErrorPath": "/dev/null",
    }


class MacAutostartBackend(AutostartBackend):
    def __init__(self, plist_path: Path = LAUNCH_AGENT_PLIST):
        self.plist_path = plist_path

    def is_enabled(self) -> bool:
        try:
            if not self.plist_path.exists():
                return False
            with open(self.plist_path, "rb") as f:
                data = plistlib.load(f)
            return data.get("ProgramArguments") == build_launch_agent_plist()["ProgramArguments"]
        except Exception:
            return False

    def enable(self) -> bool:
        if getattr(sys, "frozen", False) and is_transient_location(sys.executable):
            log(f"[Autostart] Skipped: app runs from a temporary location ({sys.executable}); "
                "move FastTranslate.app to /Applications first")
            return False
        try:
            self.plist_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.plist_path, "wb") as f:
                plistlib.dump(build_launch_agent_plist(), f)
            return True
        except Exception:
            return False

    def disable(self) -> bool:
        try:
            self.plist_path.unlink(missing_ok=True)
            return True
        except Exception:
            return False
