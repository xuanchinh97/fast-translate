"""Importing the application must have no side effects (no files, no Qt objects)."""

import os
import subprocess
import sys
import tempfile
import unittest

MODULES = [
    "fast_translate.app",
    "fast_translate.ui.popup_window",
    "fast_translate.ui.settings_dialog",
    "fast_translate.ui.tray_icon",
    "fast_translate.core.tts_engine",
    "fast_translate.core.ocr_engine",
    "fast_translate.core.update_checker",
]


class TestImportSideEffects(unittest.TestCase):
    def test_import_creates_nothing_in_home(self):
        with tempfile.TemporaryDirectory() as home:
            env = {**os.environ, "HOME": home, "USERPROFILE": home, "QT_QPA_PLATFORM": "offscreen"}
            env.pop("FASTTRANSLATE_LOG_FILE", None)
            code = "import " + ", ".join(MODULES)
            result = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(os.listdir(home), [], "importing must not create config/log/cache files")


if __name__ == "__main__":
    unittest.main()
