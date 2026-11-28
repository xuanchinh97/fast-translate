"""
Check GitHub Releases for a newer FastTranslate and tell the user (no auto-install).

The check runs in a background thread; results come back as Qt signals on the main thread.
Only the public "latest release" endpoint is queried: no personal data is sent.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import List, Optional, Tuple

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Qt

from src import __version__
from src.config import config
from src.logger import log
from src.core import net

REPO = "xuanchinh97/fast-translate"
LATEST_RELEASE_API = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_PAGE = f"https://github.com/{REPO}/releases/latest"
TIMEOUT_SEC = 6


@dataclass
class ReleaseInfo:
    version: str
    page_url: str
    download_url: str


def parse_version(text: str) -> Tuple[int, ...]:
    """'v1.7.0' / '1.7' / '1.7.0-beta' -> (1, 7, 0); unparsable -> ()"""
    match = re.match(r"^\s*v?(\d+(?:\.\d+)*)", text or "")
    if not match:
        return ()
    parts = [int(p) for p in match.group(1).split(".")]
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts)


def is_newer(candidate: str, current: str = __version__) -> bool:
    cand, cur = parse_version(candidate), parse_version(current)
    return bool(cand) and bool(cur) and cand > cur


def pick_asset_url(assets: List[dict], platform: str = sys.platform) -> Optional[str]:
    """Installer for this OS: .dmg on macOS, .exe on Windows"""
    suffix = {"darwin": ".dmg", "win32": ".exe"}.get(platform)
    if not suffix:
        return None
    for asset in assets or []:
        name = asset.get("name", "").lower()
        if name.endswith(suffix):
            return asset.get("browser_download_url")
    return None


def parse_release(data: dict, platform: str = sys.platform) -> Optional[ReleaseInfo]:
    if not isinstance(data, dict) or data.get("draft") or data.get("prerelease"):
        return None
    version = (data.get("tag_name") or "").lstrip("v")
    if not parse_version(version):
        return None
    page = data.get("html_url") or RELEASES_PAGE
    return ReleaseInfo(version=version, page_url=page,
                       download_url=pick_asset_url(data.get("assets", []), platform) or page)


def fetch_latest_release() -> Optional[ReleaseInfo]:
    req = urllib.request.Request(LATEST_RELEASE_API, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": f"FastTranslate/{__version__}",
    })
    try:
        with net.urlopen(req, timeout=TIMEOUT_SEC) as resp:
            return parse_release(json.loads(resp.read().decode("utf-8")))
    except urllib.error.HTTPError as e:
        if e.code == 404:  # no release published yet
            return None
        raise


class _CheckSignals(QObject):
    done = Signal(object, str)  # ReleaseInfo | None, error message


class _CheckTask(QRunnable):
    def __init__(self, fetch):
        super().__init__()
        self.fetch = fetch
        self.signals = _CheckSignals()

    def run(self):
        try:
            info, error = self.fetch(), ""
        except Exception as e:
            info, error = None, str(e)
        try:
            self.signals.done.emit(info, error)
        except RuntimeError:
            pass


class UpdateChecker(QObject):
    """
    update_available(ReleaseInfo): a newer version exists (automatic and manual checks)
    up_to_date(): manual check only, already on the latest version
    check_failed(str): manual check only, network/API error
    """
    update_available = Signal(object)
    up_to_date = Signal()
    check_failed = Signal(str)

    def __init__(self, fetch=fetch_latest_release, parent=None):
        super().__init__(parent)
        self._fetch = fetch
        self._task = None
        self.latest: Optional[ReleaseInfo] = None

    def check(self, manual: bool = False):
        """Start a background check (automatic checks respect the 'check_updates' setting)"""
        if not manual and not config.get("check_updates", True):
            return
        self._task = _CheckTask(self._fetch)
        self._task.signals.done.connect(lambda info, err: self._on_done(info, err, manual),
                                        Qt.ConnectionType.QueuedConnection)
        QThreadPool.globalInstance().start(self._task)

    def _on_done(self, info: Optional[ReleaseInfo], error: str, manual: bool):
        if error:
            log(f"[Update] Check failed: {error}")
            if manual:
                self.check_failed.emit(error)
            return
        if info and is_newer(info.version):
            log(f"[Update] New version available: {info.version} (current {__version__})")
            self.latest = info
            self.update_available.emit(info)
        else:
            log(f"[Update] Up to date ({__version__})")
            if manual:
                self.up_to_date.emit()
