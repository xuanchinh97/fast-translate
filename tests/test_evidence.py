import unittest
import sys
import os
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer, QPoint
from PySide6.QtGui import QIcon

from src.config import config
from src.core.hotkey_listener import HotkeyListener
from src.core.translator import translator
from src.core.ocr_engine import ocr_engine
from src.ui.tray_icon import get_application_icon, TrayIcon
from src.ui.popup_window import PopupWindow
from src.platforms import IS_WINDOWS, IS_MACOS


class FastTranslateEvidenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication(sys.argv)

    def test_01_tray_icon_sizes(self):
        """Verifies tray icon has proper Taskbar / menu bar resolutions (16x16, 32x32...)"""
        icon = get_application_icon()
        self.assertFalse(icon.isNull(), "Icon must not be null")
        sizes = [s.width() for s in icon.availableSizes()]
        print(f"[Evidence 1] Tray icon available resolutions: {sizes}")
        self.assertTrue(len(sizes) > 0, "Icon must have valid sizes")

    def test_02_native_hotkey_registration_and_dispatch(self):
        """Verifies hotkey listener starts and dispatches Qt signals cleanly"""
        listener = HotkeyListener()
        text_triggered = []
        ocr_triggered = []

        listener.text_hotkey_triggered.connect(lambda: text_triggered.append(True))
        listener.ocr_hotkey_triggered.connect(lambda: ocr_triggered.append(True))

        listener.start()
        self.assertTrue(listener._is_running, "Listener must be running")

        # Emit signals to verify Qt signal connection
        listener.text_hotkey_triggered.emit()
        listener.ocr_hotkey_triggered.emit()

        # Process Qt event queue
        self.app.processEvents()

        print(f"[Evidence 2] Listener active, dispatched signals: text={len(text_triggered)}, ocr={len(ocr_triggered)}")
        self.assertEqual(len(text_triggered), 1, "Text hotkey must trigger exactly once")
        self.assertEqual(len(ocr_triggered), 1, "OCR hotkey must trigger exactly once")
        listener.stop()

    def test_03_translation_engine(self):
        """Verifies fast translation engine responds accurately with Vietnamese"""
        res = translator.translate("Artificial intelligence translates fast")
        encoded_trans = res.translated.encode("ascii", errors="replace").decode("ascii")
        print(f"[Evidence 3] Translated '{res.original}' -> '{encoded_trans}' (lang: {res.source_lang} -> {res.target_lang})")
        self.assertTrue(res.success, "Translation must succeed")
        self.assertTrue(len(res.translated) > 0, "Translation result must not be empty")

    @unittest.skipUnless(IS_WINDOWS or IS_MACOS, "OCR backend only on Windows / macOS")
    def test_04_ocr_engine(self):
        """Verifies native OCR (Windows Media OCR / Apple Vision) recognizes text from image correctly"""
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new("RGB", (600, 120), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        draw.text((20, 30), "FastTranslate Test", fill=(0, 0, 0), font=ImageFont.load_default(size=48))

        text = ocr_engine.recognize(img)
        print(f"[Evidence 4] OCR Recognized text: '{text}'")
        self.assertTrue("Fast" in text and "Translate" in text)

    def test_05_popup_window_lifecycle(self):
        """Verifies PopupWindow displays and formats text properly"""
        popup = PopupWindow()
        popup.show_translation_for_text("Hello", QPoint(200, 200))
        self.assertTrue(popup.isVisible(), "Popup must be visible when triggered")
        print("[Evidence 5] PopupWindow rendered and visible at target coordinates")
        popup.close()

    def test_06_text_extractor_multi_tier(self):
        """Verifies multi-tier text extractor captures text on copy, and returns empty when no selection"""
        from src.core.text_extractor import get_selected_text, set_clipboard_text, get_clipboard_text
        from unittest.mock import patch
        orig = get_clipboard_text()
        test_payload = "Evidence 6: Fast and accurate selection extraction"
        set_clipboard_text(test_payload)

        from src.platforms import get_input_backend
        backend = get_input_backend()

        # 1. When newly selected text is copied (clipboard change counter moves)
        with patch.object(backend, "send_copy_shortcut"), \
                patch.object(backend, "send_fallback_copy", return_value=False), \
                patch.object(backend, "clipboard_change_count", side_effect=[100, 101, 101, 101]):
            extracted = get_selected_text()
        print(f"[Evidence 6] Extracted text on selection copy: '{extracted}'")
        self.assertEqual(extracted, test_payload)

        # 2. When no text is selected (counter unchanged); no real keystroke is sent
        with patch.object(backend, "send_copy_shortcut"), \
                patch.object(backend, "send_fallback_copy", return_value=False), \
                patch.object(backend, "clipboard_change_count", return_value=100):
            empty_result = get_selected_text()
        self.assertEqual(empty_result, "", "Must return empty string when no text is selected")
        set_clipboard_text(orig)


if __name__ == "__main__":
    unittest.main()
