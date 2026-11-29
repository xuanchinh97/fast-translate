"""Pure platform logic (parsers, plist, formatting): runnable on Windows, macOS and Linux."""

import sys
import unittest
from pathlib import Path

from fast_translate.core.ocr_engine import unwrap_lines
from fast_translate.platforms.macos import hotkey as mac_hotkey
from fast_translate.platforms.macos.autostart import (
    LAUNCH_AGENT_LABEL,
    MacAutostartBackend,
    build_launch_agent_plist,
    is_transient_location,
)
from fast_translate.platforms.macos.desktop import MacDesktopBackend
from fast_translate.platforms.macos.ocr import MacOCRBackend
from fast_translate.platforms.windows import hotkey as win_hotkey
from fast_translate.platforms.windows.desktop import WindowsDesktopBackend

CAPS_LOCK_FLAG = 0x00010000


class TestWindowsHotkeyParsing(unittest.TestCase):
    def test_alt_shift_d(self):
        mods, vk = win_hotkey.parse_hotkey("alt+shift+d")
        self.assertEqual(mods, win_hotkey.MOD_NOREPEAT | win_hotkey.MOD_ALT | win_hotkey.MOD_SHIFT)
        self.assertEqual(vk, ord("D"))

    def test_function_key(self):
        _, vk = win_hotkey.parse_hotkey("ctrl+f2")
        self.assertEqual(vk, 0x71)


class TestMacHotkeyParsing(unittest.TestCase):
    def test_option_d(self):
        self.assertEqual(mac_hotkey.parse_hotkey("alt+d"), (mac_hotkey.FLAG_ALTERNATE, 0x02))

    def test_option_shift_d(self):
        self.assertEqual(
            mac_hotkey.parse_hotkey("alt+shift+d"), (mac_hotkey.FLAG_ALTERNATE | mac_hotkey.FLAG_SHIFT, 0x02)
        )

    def test_cmd_aliases(self):
        expected = (mac_hotkey.FLAG_COMMAND | mac_hotkey.FLAG_CONTROL, 0x11)
        for s in ("cmd+ctrl+t", "command+control+t", "win+ctrl+t"):
            self.assertEqual(mac_hotkey.parse_hotkey(s), expected)

    def test_unknown_key(self):
        self.assertEqual(mac_hotkey.parse_hotkey("alt+é")[1], -1)

    def test_event_matching_is_exact(self):
        match = mac_hotkey.event_matches
        alt, shift = mac_hotkey.FLAG_ALTERNATE, mac_hotkey.FLAG_SHIFT
        text_hk = mac_hotkey.parse_hotkey("alt+d")
        ocr_hk = mac_hotkey.parse_hotkey("alt+shift+d")
        self.assertTrue(match(alt, 0x02, text_hk))
        self.assertTrue(match(alt | CAPS_LOCK_FLAG, 0x02, text_hk))  # caps lock ignored
        self.assertFalse(match(alt | shift, 0x02, text_hk))  # extra Shift = OCR hotkey
        self.assertTrue(match(alt | shift, 0x02, ocr_hk))
        self.assertFalse(match(alt, 0x03, text_hk))  # different key
        self.assertFalse(match(0, -1, (0, -1)))  # unknown never matches


class TestMacHotkeyBackendIntercept(unittest.TestCase):
    """The event-tap filter swallows matched shortcuts and passes everything else."""

    def test_intercept_without_quartz_passes_event(self):
        backend = mac_hotkey.MacHotkeyBackend()
        if sys.platform == "darwin":
            self.skipTest("Quartz available: covered on real macOS")
        sentinel = object()
        self.assertIs(backend._intercept(10, sentinel), sentinel)


class _FakeQuartz:
    """Minimal stand-in for PyObjC's Quartz module to drive MacHotkeyBackend on any OS."""

    kCGSessionEventTap = kCGHeadInsertEventTap = kCGEventTapOptionDefault = 0
    kCGEventKeyDown = 10
    kCGEventTapDisabledByTimeout = 0xFFFFFFFE
    kCGEventTapDisabledByUserInput = 0xFFFFFFFF
    kCFRunLoopCommonModes = "common"

    def __init__(self, tap_result):
        import threading

        self.tap_result = tap_result
        self._stopped = threading.Event()

    def CGEventMaskBit(self, x):
        return 1 << x

    def CGEventTapCreate(self, *args):
        return self.tap_result

    def CFMachPortCreateRunLoopSource(self, *args):
        return object()

    def CFRunLoopGetCurrent(self):
        return "loop"

    def CFRunLoopAddSource(self, *args):
        pass

    def CGEventTapEnable(self, *args):
        pass

    def CFRunLoopRun(self):
        self._stopped.wait(5)

    def CFRunLoopStop(self, loop):
        self._stopped.set()


class TestMacHotkeyBackendStartResult(unittest.TestCase):
    """start() must report whether the event tap really exists (not just that a thread started)."""

    def _start_with(self, tap_result):
        fake = _FakeQuartz(tap_result)
        saved = sys.modules.get("Quartz")
        sys.modules["Quartz"] = fake
        try:
            backend = mac_hotkey.MacHotkeyBackend()
            ok = backend.start({"text": "alt+d"}, lambda action: None)
            backend.stop()
            return ok
        finally:
            if saved is None:
                sys.modules.pop("Quartz", None)
            else:
                sys.modules["Quartz"] = saved

    def test_returns_false_when_tap_creation_fails(self):
        """Missing Accessibility permission: CGEventTapCreate returns None"""
        self.assertFalse(self._start_with(None))

    def test_returns_true_when_tap_is_created(self):
        self.assertTrue(self._start_with(object()))


class TestHotkeyDisplay(unittest.TestCase):
    def test_windows_display(self):
        self.assertEqual(WindowsDesktopBackend().format_hotkey("alt+shift+d"), "ALT+SHIFT+D")

    def test_mac_display_uses_apple_order(self):
        self.assertEqual(MacDesktopBackend().format_hotkey("shift+alt+d"), "⌥⇧D")
        self.assertEqual(MacDesktopBackend().format_hotkey("cmd+ctrl+t"), "⌃⌘T")


class TestLaunchAgent(unittest.TestCase):
    def test_plist_structure(self):
        plist = build_launch_agent_plist()
        self.assertEqual(plist["Label"], LAUNCH_AGENT_LABEL)
        self.assertTrue(plist["RunAtLoad"])
        # Source / pip install: the running interpreter (venv) launches the package
        self.assertEqual(plist["ProgramArguments"], [sys.executable, "-m", "fast_translate"])
        self.assertEqual(Path(plist["WorkingDirectory"]), Path.home())

    def test_windows_startup_command_runs_the_package(self):
        from fast_translate.platforms.windows.autostart import get_startup_command

        cmd = get_startup_command()
        self.assertTrue(cmd.endswith(" -m fast_translate"), cmd)

    def test_transient_locations_are_rejected(self):
        self.assertTrue(is_transient_location("/Volumes/FastTranslate/FastTranslate.app/Contents/MacOS/FastTranslate"))
        self.assertTrue(
            is_transient_location(
                "/private/var/folders/ab/AppTranslocation/1234/d/FastTranslate.app/Contents/MacOS/FastTranslate"
            )
        )
        self.assertFalse(is_transient_location("/Applications/FastTranslate.app/Contents/MacOS/FastTranslate"))

    def test_enable_disable_roundtrip(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            backend = MacAutostartBackend(Path(tmp) / "LaunchAgents" / "test.plist")
            self.assertFalse(backend.is_enabled())
            self.assertTrue(backend.enable())
            self.assertTrue(backend.is_enabled())
            self.assertTrue(backend.disable())
            self.assertFalse(backend.is_enabled())


class TestMacOCRLanguages(unittest.TestCase):
    def test_cjk_not_mixed_with_latin(self):
        backend = MacOCRBackend()
        backend._supported = ["en-US", "vi-VN", "zh-Hans", "ja-JP"]
        self.assertEqual(backend.languages_for_request("en"), ["en-US", "vi-VN"])
        self.assertEqual(backend.languages_for_request("vi")[0], "vi-VN")
        self.assertEqual(backend.languages_for_request("ja")[0], "ja-JP")


class TestUnwrapLines(unittest.TestCase):
    def test_join_broken_lines(self):
        self.assertEqual(unwrap_lines(["Hello", "world.", "Next line"]), "Hello world.\nNext line")


if __name__ == "__main__":
    unittest.main()
