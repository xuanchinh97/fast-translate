"""Application-wide logging to ~/.fast_translate/app.log (+ console when one is attached)."""

import os
import sys
import time
import traceback
from pathlib import Path

# One location for source checkouts, pip installs and packaged builds alike.
# FASTTRANSLATE_LOG_FILE overrides it (CI, debugging).
LOG_FILE = Path(os.environ.get("FASTTRANSLATE_LOG_FILE") or (Path.home() / ".fast_translate" / "app.log"))


def _ensure_log_dir():
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass


def log(msg: str):
    _ensure_log_dir()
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
