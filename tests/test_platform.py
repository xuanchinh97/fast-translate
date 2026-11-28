"""Platform abstraction tests: pure logic, runnable on Windows, macOS and Linux CI."""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.core.platform_utils import format_hotkey_for_display, IS_MACOS
from src.core.hotkey_listener import (
    parse_hotkey, parse_hotkey_mac, mac_event_matches,
    MAC_FLAG_ALTERNATE, MAC_FLAG_SHIFT, MAC_FLAG_COMMAND, MAC_FLAG_CONTROL,
    MOD_ALT, MOD_SHIFT, MOD_NOREPEAT,
)
from src.core.autostart import build_launch_agent_plist, LAUNCH_AGENT_LABEL
from src.core.ocr_engine import unwrap_lines

CAPS_LOCK_FLAG = 0x00010000


class TestWindowsHotkeyParsing(unittest.TestCase):
    def test_alt_shift_d(self):
        mods, vk = parse_hotkey("alt+shift+d")
        self.assertEqual(mods, MOD_NOREPEAT | MOD_ALT | MOD_SHIFT)
        self.assertEqual(vk, ord("D"))

    def test_function_key(self):
        _, vk = parse_hotkey("ctrl+f2")
        self.assertEqual(vk, 0x71)


class TestMacHotkeyParsing(unittest.TestCase):
    def test_option_d(self):
        self.assertEqual(parse_hotkey_mac("alt+d"), (MAC_FLAG_ALTERNATE, 0x02))

    def test_option_shift_d(self):
        self.assertEqual(parse_hotkey_mac("alt+shift+d"), (MAC_FLAG_ALTERNATE | MAC_FLAG_SHIFT, 0x02))

    def test_cmd_aliases(self):
        for s in ("cmd+ctrl+t", "command+control+t", "win+ctrl+t"):
            self.assertEqual(parse_hotkey_mac(s), (MAC_FLAG_COMMAND | MAC_FLAG_CONTROL, 0x11))

    def test_unknown_key(self):
        self.assertEqual(parse_hotkey_mac("alt+é")[1], -1)

    def test_event_matching_is_exact(self):
        text_hk = parse_hotkey_mac("alt+d")
        ocr_hk = parse_hotkey_mac("alt+shift+d")
        self.assertTrue(mac_event_matches(MAC_FLAG_ALTERNATE, 0x02, text_hk))
        # Caps lock must not break the match
        self.assertTrue(mac_event_matches(MAC_FLAG_ALTERNATE | CAPS_LOCK_FLAG, 0x02, text_hk))
        # Extra Shift means it's the OCR hotkey, not the text one
        self.assertFalse(mac_event_matches(MAC_FLAG_ALTERNATE | MAC_FLAG_SHIFT, 0x02, text_hk))
        self.assertTrue(mac_event_matches(MAC_FLAG_ALTERNATE | MAC_FLAG_SHIFT, 0x02, ocr_hk))
        # Different key
        self.assertFalse(mac_event_matches(MAC_FLAG_ALTERNATE, 0x03, text_hk))
        # Unknown hotkey never matches
        self.assertFalse(mac_event_matches(0, -1, (0, -1)))


class TestHotkeyDisplay(unittest.TestCase):
    def test_display(self):
        shown = format_hotkey_for_display("alt+shift+d")
        if IS_MACOS:
            self.assertEqual(shown, "⌥⇧D")
        else:
            self.assertEqual(shown, "ALT+SHIFT+D")


class TestLaunchAgent(unittest.TestCase):
    def test_plist_structure(self):
        plist = build_launch_agent_plist()
        self.assertEqual(plist["Label"], LAUNCH_AGENT_LABEL)
        self.assertTrue(plist["RunAtLoad"])
        self.assertTrue(plist["ProgramArguments"][-1].endswith("main.py"))
        self.assertEqual(Path(plist["WorkingDirectory"]), PROJECT_ROOT)


class TestUnwrapLines(unittest.TestCase):
    def test_join_broken_lines(self):
        self.assertEqual(unwrap_lines(["Hello", "world.", "Next line"]), "Hello world.\nNext line")


if __name__ == "__main__":
    unittest.main()
