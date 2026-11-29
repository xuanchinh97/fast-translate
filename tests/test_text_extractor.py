import sys
import time
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import config
from src.core import text_extractor
from src.core.text_extractor import get_clipboard_text, get_selected_text, set_clipboard_text
from src.platforms import IS_MACOS, IS_WINDOWS, get_input_backend
from src.platforms.base import InputBackend


class FakeInputBackend(InputBackend):
    """In-memory clipboard; the copy shortcut 'copies' `selection` if there is one."""

    def __init__(self, clipboard="", selection=None, fallback_selection=None, with_counter=True):
        self.clipboard = clipboard
        self.selection = selection
        self.fallback_selection = fallback_selection
        self.with_counter = with_counter
        self.count = 100
        self.shortcut_calls = 0
        self.fallback_calls = 0

    def _copy(self, text):
        if text is not None:
            self.clipboard = text
            self.count += 1

    def send_copy_shortcut(self):
        self.shortcut_calls += 1
        self._copy(self.selection)

    def send_fallback_copy(self):
        self.fallback_calls += 1
        self._copy(self.fallback_selection)
        return True

    def clipboard_change_count(self):
        return self.count if self.with_counter else None

    def get_clipboard_text(self):
        return self.clipboard

    def set_clipboard_text(self, text):
        self.clipboard = text
        self.count += 1
        return True


class TestSelectedTextFacade(unittest.TestCase):
    """OS-independent behaviour of get_selected_text (runs on every OS)"""

    def setUp(self):
        self._restore = config.get("restore_clipboard", True)

    def tearDown(self):
        config.set("restore_clipboard", self._restore)

    def test_returns_empty_when_no_selection(self):
        """Không bôi đen chữ mới: trả về rỗng thay vì nội dung clipboard cũ"""
        backend = FakeInputBackend(clipboard="Old clipboard content from previous action")
        self.assertEqual(get_selected_text(backend), "")
        self.assertEqual(backend.shortcut_calls, 1)
        self.assertEqual(backend.fallback_calls, 1, "second-chance copy must be tried")
        self.assertEqual(backend.clipboard, "Old clipboard content from previous action",
                         "clipboard must not be wiped")

    def test_captures_selection_from_shortcut(self):
        backend = FakeInputBackend(clipboard="old", selection="  Newly selected text  ")
        self.assertEqual(get_selected_text(backend), "Newly selected text")
        self.assertEqual(backend.fallback_calls, 0)

    def test_captures_selection_from_fallback_copy(self):
        backend = FakeInputBackend(clipboard="old", fallback_selection="Copied by WM_COPY")
        self.assertEqual(get_selected_text(backend), "Copied by WM_COPY")

    def test_same_text_selected_again_is_detected_by_counter(self):
        """Bôi đen đúng đoạn đã copy trước đó vẫn được nhận nhờ bộ đếm clipboard"""
        backend = FakeInputBackend(clipboard="repeated", selection="repeated")
        self.assertEqual(get_selected_text(backend), "repeated")

    def test_without_counter_uses_text_change(self):
        backend = FakeInputBackend(clipboard="old", selection="new text", with_counter=False)
        self.assertEqual(get_selected_text(backend), "new text")
        backend = FakeInputBackend(clipboard="old", with_counter=False)
        self.assertEqual(get_selected_text(backend), "")

    def test_restores_previous_clipboard(self):
        config.set("restore_clipboard", True)
        backend = FakeInputBackend(clipboard="previous", selection="selected")
        orig_delay = text_extractor.restore_clipboard_delayed.__defaults__
        text_extractor.restore_clipboard_delayed.__defaults__ = (0.05, None)
        try:
            self.assertEqual(get_selected_text(backend), "selected")
            time.sleep(0.3)
        finally:
            text_extractor.restore_clipboard_delayed.__defaults__ = orig_delay
        self.assertEqual(backend.clipboard, "previous")

    def test_no_restore_when_disabled(self):
        config.set("restore_clipboard", False)
        backend = FakeInputBackend(clipboard="previous", selection="selected")
        self.assertEqual(get_selected_text(backend), "selected")
        time.sleep(0.2)
        self.assertEqual(backend.clipboard, "selected")


@unittest.skipUnless(IS_WINDOWS or IS_MACOS, "native clipboard backend only on Windows/macOS")
class TestNativeClipboard(unittest.TestCase):
    def setUp(self):
        self._orig_clip = get_clipboard_text()

    def tearDown(self):
        set_clipboard_text(self._orig_clip)

    def test_clipboard_unicode_read_write(self):
        """Đọc và ghi clipboard hỗ trợ đầy đủ tiếng Việt có dấu và Unicode"""
        test_str = "Kiểm tra trích xuất văn bản tiếng Việt: Xin chào thế giới 123! @#$"
        self.assertTrue(set_clipboard_text(test_str))
        self.assertEqual(get_clipboard_text(), test_str)

    def test_change_count_increases_on_write(self):
        backend = get_input_backend()
        before = backend.clipboard_change_count()
        self.assertIsNotNone(before)
        set_clipboard_text("change counter probe")
        self.assertNotEqual(backend.clipboard_change_count(), before)

    def test_wait_for_modifiers_timeout(self):
        """Hàm chờ nhả phím modifier không bị treo vô hạn"""
        t0 = time.time()
        get_input_backend().wait_for_modifiers_released(timeout_sec=0.1)
        self.assertLess(time.time() - t0, 0.3)


@unittest.skipUnless(IS_WINDOWS, "Win32 INPUT structures")
class TestWindowsInputStructures(unittest.TestCase):
    def test_make_key_input_structure(self):
        from src.platforms.windows.input import VK_C, make_key
        inp = make_key(VK_C, scan=0x2E, flags=0)
        self.assertEqual(inp.type, 1)
        self.assertEqual(inp.union.ki.wVk, VK_C)
        self.assertEqual(inp.union.ki.wScan, 0x2E)


if __name__ == "__main__":
    unittest.main()
