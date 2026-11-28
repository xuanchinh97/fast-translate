import subprocess
import sys
import unittest
from pathlib import Path

from fast_translate import __version__

ROOT = Path(__file__).resolve().parents[2]


class TestReleaseNotes(unittest.TestCase):
    def test_current_version_has_changelog_section(self):
        """release.yml refuses to publish a version without a CHANGELOG section"""
        out = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "release_notes.py"), __version__],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn(f"FastTranslate-{__version__}-windows-x64.exe", out.stdout)
        self.assertIn(f"FastTranslate-{__version__}-arm64.dmg", out.stdout)

    def test_unknown_version_fails(self):
        out = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "release_notes.py"), "0.0.0"], capture_output=True, text=True
        )
        self.assertNotEqual(out.returncode, 0)


if __name__ == "__main__":
    unittest.main()
