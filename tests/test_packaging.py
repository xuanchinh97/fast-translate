"""Packaging checks: the --smoke-test self check and the PyInstaller spec."""
import ast
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


class TestSmokeTest(unittest.TestCase):
    def test_smoke_test_passes_and_writes_report(self):
        from src.selftest import run_smoke_test
        with tempfile.TemporaryDirectory() as tmp:
            report_path = Path(tmp) / "report.json"
            os.environ["FASTTRANSLATE_SMOKE_REPORT"] = str(report_path)
            try:
                code = run_smoke_test()
            finally:
                del os.environ["FASTTRANSLATE_SMOKE_REPORT"]
            report = json.loads(report_path.read_text(encoding="utf-8"))
        failed = {k: v.get("error") for k, v in report["checks"].items() if not v["ok"]}
        self.assertEqual(code, 0, f"failed checks: {failed}")
        self.assertTrue(report["ok"])
        self.assertIn("backends", report["checks"])
        self.assertIn("ui", report["checks"])


class TestPyInstallerSpec(unittest.TestCase):
    def setUp(self):
        self.spec = (PROJECT_ROOT / "FastTranslate.spec").read_text(encoding="utf-8")

    def test_spec_is_valid_python(self):
        ast.parse(self.spec)

    def test_macos_bundle_is_menu_bar_app(self):
        self.assertIn('"LSUIElement": True', self.spec)
        self.assertIn("com.fasttranslate.app", self.spec)

    def test_bundle_id_matches_launch_agent_label(self):
        from src.platforms.macos.autostart import LAUNCH_AGENT_LABEL
        self.assertIn(f'BUNDLE_ID = "{LAUNCH_AGENT_LABEL}"', self.spec)

    def test_platform_backends_are_bundled(self):
        self.assertIn("collect_submodules('src.platforms')", self.spec)

    def test_entitlements_file_exists(self):
        import plistlib
        with open(PROJECT_ROOT / "packaging" / "macos" / "entitlements.plist", "rb") as f:
            ent = plistlib.load(f)
        self.assertTrue(ent["com.apple.security.cs.disable-library-validation"])


if __name__ == "__main__":
    unittest.main()
