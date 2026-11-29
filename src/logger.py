"""Application-wide logging to app.log (+ console when one is attached)."""
import sys
import time
import traceback
from pathlib import Path

if getattr(sys, "frozen", False):  # PyInstaller build
    PROJECT_ROOT = Path(sys.executable).resolve().parent
    LOG_FILE = Path.home() / ".fast_translate" / "app.log"
else:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
    LOG_FILE = PROJECT_ROOT / "app.log"

try:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
except Exception:
    pass


def log(msg: str):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except Exception:
        pass
    try:
        if sys.stdout and not sys.stdout.closed:
            print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)
    except Exception:
        pass


def log_exception(exc_type, exc_value, exc_traceback):
    log("UNCAUGHT EXCEPTION:")
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            traceback.print_exception(exc_type, exc_value, exc_traceback, file=f)
    except Exception:
        pass
