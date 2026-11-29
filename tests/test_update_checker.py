import sys
import time
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PySide6.QtCore import QCoreApplication

from src import __version__
from src.config import config
from src.core.update_checker import (
    ReleaseInfo, UpdateChecker, is_newer, parse_release, parse_version, pick_asset_url,
)

ASSETS = [
    {"name": "FastTranslate-9.9.9-arm64.dmg", "browser_download_url": "https://x/mac.dmg"},
    {"name": "FastTranslate-9.9.9-windows-x64.exe", "browser_download_url": "https://x/win.exe"},
    {"name": "SHA256SUMS.txt", "browser_download_url": "https://x/sums"},
]


class TestVersionLogic(unittest.TestCase):
    def test_parse_version(self):
        self.assertEqual(parse_version("v1.7.0"), (1, 7, 0))
        self.assertEqual(parse_version("1.7"), (1, 7, 0))
        self.assertEqual(parse_version("1.10.2-beta"), (1, 10, 2))
        self.assertEqual(parse_version("garbage"), ())

    def test_is_newer(self):
        self.assertTrue(is_newer("1.10.0", "1.9.9"))
        self.assertFalse(is_newer("1.7.0", "1.7.0"))
        self.assertFalse(is_newer("1.6.3", "1.7.0"))
        self.assertFalse(is_newer("nonsense", "1.7.0"))

    def test_pick_asset_per_os(self):
        self.assertEqual(pick_asset_url(ASSETS, "darwin"), "https://x/mac.dmg")
        self.assertEqual(pick_asset_url(ASSETS, "win32"), "https://x/win.exe")
        self.assertIsNone(pick_asset_url(ASSETS, "linux"))

    def test_parse_release(self):
        data = {"tag_name": "v9.9.9", "html_url": "https://x/page", "assets": ASSETS}
        info = parse_release(data, "win32")
        self.assertEqual(info, ReleaseInfo("9.9.9", "https://x/page", "https://x/win.exe"))
        self.assertEqual(parse_release(data, "linux").download_url, "https://x/page")
        self.assertIsNone(parse_release({**data, "draft": True}))
        self.assertIsNone(parse_release({**data, "prerelease": True}))


class TestUpdateCheckerSignals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QCoreApplication.instance() or QCoreApplication(sys.argv)

    def setUp(self):
        self._orig = config.get("check_updates", True)
        config.data["check_updates"] = True

    def tearDown(self):
        config.data["check_updates"] = self._orig

    def _run(self, checker, manual=False, timeout=3.0):
        got = {}
        checker.update_available.connect(lambda info: got.setdefault("update", info))
        checker.up_to_date.connect(lambda: got.setdefault("latest", True))
        checker.check_failed.connect(lambda err: got.setdefault("failed", err))
        checker.check(manual=manual)
        end = time.time() + timeout
        while not got and time.time() < end:
            QCoreApplication.processEvents()
            time.sleep(0.01)
        QCoreApplication.processEvents()
        return got

    def test_newer_release_emits_update_available(self):
        info = ReleaseInfo("99.0.0", "https://x/page", "https://x/file")
        got = self._run(UpdateChecker(fetch=lambda: info))
        self.assertEqual(got.get("update"), info)

    def test_same_version_is_silent_unless_manual(self):
        info = ReleaseInfo(__version__, "https://x/page", "https://x/file")
        self.assertEqual(self._run(UpdateChecker(fetch=lambda: info), timeout=0.5), {})
        self.assertTrue(self._run(UpdateChecker(fetch=lambda: info), manual=True).get("latest"))

    def test_network_error_reported_only_for_manual_check(self):
        def boom():
            raise OSError("offline")
        self.assertEqual(self._run(UpdateChecker(fetch=boom), timeout=0.5), {})
        self.assertIn("offline", self._run(UpdateChecker(fetch=boom), manual=True).get("failed", ""))

    def test_disabled_setting_skips_automatic_check(self):
        config.data["check_updates"] = False
        calls = []
        checker = UpdateChecker(fetch=lambda: calls.append(1))
        checker.check()
        time.sleep(0.2)
        QCoreApplication.processEvents()
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main()
