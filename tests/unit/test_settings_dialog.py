import sys
import unittest
from unittest.mock import patch

from PySide6.QtCore import Qt, QThreadPool
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QApplication

from fast_translate.config import config
from fast_translate.core.translation import ProviderError
from fast_translate.core.translation.deepl import DeepLProvider
from fast_translate.platforms import IS_MACOS, get_desktop
from fast_translate.ui.settings_dialog import HotkeyEdit, SettingsDialog, fallbacks_for, modifiers_from_qt


class TestSettingsDialog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication(sys.argv)

    def setUp(self):
        self._orig_config = config.data.copy()
        self.dialog = SettingsDialog()

    def tearDown(self):
        self.dialog.close()
        config.data = self._orig_config.copy()
        config.save()

    def test_hotkey_edit_initial_value(self):
        """Kiểm tra HotkeyEdit khởi tạo đúng định dạng viết hoa"""
        hk = HotkeyEdit("alt+d")
        self.assertEqual(hk.get_hotkey(), "alt+d")
        self.assertEqual(hk.text(), get_desktop().format_hotkey("alt+d"))

    def test_hotkey_edit_recording_key(self):
        """Kiểm tra quá trình ghi nhận phím tắt khi người dùng bấm phím"""
        hk = HotkeyEdit("alt+d")
        hk._start_recording()
        self.assertTrue(hk._is_recording)

        # Mô phỏng bấm Ctrl + Alt + T (trên macOS Qt báo phím ⌃ Control là MetaModifier)
        ctrl_flag = Qt.KeyboardModifier.MetaModifier if IS_MACOS else Qt.KeyboardModifier.ControlModifier
        event = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_T, ctrl_flag | Qt.KeyboardModifier.AltModifier, "t")
        hk.keyPressEvent(event)
        self.assertFalse(hk._is_recording)
        self.assertIn("ctrl", hk.get_hotkey())
        self.assertIn("alt", hk.get_hotkey())
        self.assertIn("t", hk.get_hotkey())

    def test_modifiers_from_qt_maps_command_and_control_per_os(self):
        """Qt trên macOS: ControlModifier = ⌘, MetaModifier = ⌃"""
        M = Qt.KeyboardModifier
        self.assertEqual(modifiers_from_qt(M.ControlModifier | M.AltModifier, is_macos=False), ["ctrl", "alt"])
        self.assertEqual(modifiers_from_qt(M.MetaModifier, is_macos=False), ["win"])
        self.assertEqual(modifiers_from_qt(M.ControlModifier | M.ShiftModifier, is_macos=True), ["shift", "cmd"])
        self.assertEqual(modifiers_from_qt(M.MetaModifier | M.AltModifier, is_macos=True), ["ctrl", "alt"])

    def test_hotkey_edit_escape_cancels(self):
        """Bấm Esc hủy quá trình ghi, giữ nguyên hotkey cũ"""
        hk = HotkeyEdit("alt+d")
        hk._start_recording()
        esc_event = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Escape, Qt.KeyboardModifier.NoModifier)
        hk.keyPressEvent(esc_event)
        self.assertFalse(hk._is_recording)
        self.assertEqual(hk.get_hotkey(), "alt+d")

    def test_hotkey_edit_backspace_clears(self):
        """Bấm Backspace/Delete xóa hotkey"""
        hk = HotkeyEdit("alt+d")
        hk._start_recording()
        bs_event = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Backspace, Qt.KeyboardModifier.NoModifier)
        hk.keyPressEvent(bs_event)
        self.assertFalse(hk._is_recording)
        self.assertEqual(hk.get_hotkey(), "")
        self.assertEqual(hk.text(), "CHƯA ĐẶT")

    def test_reset_defaults(self):
        """Kiểm tra nút đặt lại mặc định khôi phục các giá trị chuẩn"""
        self.dialog.edit_hk_text.set_hotkey("ctrl+shift+x")
        self.dialog.chk_autostart.setChecked(False)

        self.dialog._reset_defaults()
        self.assertEqual(self.dialog.edit_hk_text.get_hotkey(), "alt+d")
        self.assertEqual(self.dialog.edit_hk_ocr.get_hotkey(), "alt+shift+d")
        self.assertTrue(self.dialog.chk_autostart.isChecked())
        self.assertTrue(self.dialog.chk_autoclose.isChecked())
        self.assertTrue(self.dialog.chk_clipboard.isChecked())

    @patch("fast_translate.ui.settings_dialog.set_autostart")
    def test_save_settings_emits_and_persists(self, mock_set_autostart):
        """Kiểm tra lưu cài đặt phát tín hiệu settings_saved và cập nhật config"""
        signal_received = []
        self.dialog.settings_saved.connect(lambda: signal_received.append(True))

        self.dialog.edit_hk_text.set_hotkey("alt+t")
        self.dialog.edit_hk_ocr.set_hotkey("alt+shift+o")
        self.dialog._select_combo_data(self.dialog.combo_src, "en")
        self.dialog._select_combo_data(self.dialog.combo_tgt, "ja")
        self.dialog.chk_autostart.setChecked(False)

        self.dialog._save_settings()

        self.assertTrue(len(signal_received) > 0, "settings_saved signal should be emitted")
        self.assertEqual(config.get("hotkey_text"), "alt+t")
        self.assertEqual(config.get("hotkey_ocr"), "alt+shift+o")
        self.assertEqual(config.get("source_lang"), "en")
        self.assertEqual(config.get("target_lang"), "ja")
        self.assertFalse(config.get("autostart"))
        mock_set_autostart.assert_called_with(False)


if __name__ == "__main__":
    unittest.main()


class TestTranslationServiceSettings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication(sys.argv)

    def setUp(self):
        self._orig_config = config.data.copy()
        self.dialog = SettingsDialog()

    def tearDown(self):
        QThreadPool.globalInstance().waitForDone(5000)
        self.dialog.close()
        config.data = self._orig_config.copy()
        config.save()

    def select(self, provider_id):
        self.dialog._select_combo_data(self.dialog.combo_provider, provider_id)
        self.app.processEvents()

    def test_fallbacks_for(self):
        self.assertEqual(fallbacks_for("google_web", True), ["mymemory"])
        self.assertEqual(fallbacks_for("deepl", True), ["google_web", "mymemory"])
        self.assertEqual(fallbacks_for("deepl", False), [])

    def test_fields_follow_the_selected_service(self):
        self.dialog.show()
        self.select("deepl")
        self.assertTrue(self.dialog.edit_deepl_key.isVisible())
        self.assertFalse(self.dialog.edit_libre_url.isVisible())
        self.select("libretranslate")
        self.assertTrue(self.dialog.edit_libre_url.isVisible())
        self.assertFalse(self.dialog.edit_deepl_key.isVisible())
        self.select("google_web")
        self.assertFalse(self.dialog.edit_deepl_key.isVisible() or self.dialog.edit_libre_url.isVisible())

    @patch("fast_translate.ui.settings_dialog.set_autostart")
    def test_cannot_save_deepl_without_key(self, _autostart):
        saved = []
        self.dialog.settings_saved.connect(lambda: saved.append(True))
        self.select("deepl")
        self.dialog.edit_deepl_key.setText("   ")
        self.dialog._save_settings()
        self.assertEqual(saved, [])
        self.assertEqual(config.get("translation_provider"), self._orig_config.get("translation_provider"))
        self.assertIn("DeepL API key", self.dialog.lbl_provider_status.text())

    @patch("fast_translate.ui.settings_dialog.set_autostart")
    def test_save_deepl_persists_and_clears_cache(self, _autostart):
        self.select("deepl")
        self.dialog.edit_deepl_key.setText(" my-key:fx ")
        self.dialog.chk_fallback.setChecked(True)
        with patch("fast_translate.ui.settings_dialog.translator") as fake_translator:
            self.dialog._save_settings()
        self.assertEqual(config.get("translation_provider"), "deepl")
        self.assertEqual(config.get("translation_fallbacks"), ["google_web", "mymemory"])
        self.assertEqual(config.get("deepl_api_key"), "my-key:fx")
        fake_translator.clear_cache.assert_called_once()

    def test_test_button_uses_unsaved_values(self):
        seen = {}

        def fake_translate(provider, text, src, tgt):
            seen.update(key=provider._key(), tgt=tgt)
            return "Xin chào", "en"

        self.select("deepl")
        self.dialog.edit_deepl_key.setText("typed-key")
        with patch.object(DeepLProvider, "translate", fake_translate):
            self.dialog._test_provider()
            QThreadPool.globalInstance().waitForDone(5000)
            self.app.processEvents()
        self.assertEqual(seen, {"key": "typed-key", "tgt": self.dialog.combo_tgt.currentData()})
        self.assertIn("✓", self.dialog.lbl_provider_status.text())
        self.assertTrue(self.dialog.btn_test_provider.isEnabled())

    def test_test_button_reports_provider_error(self):
        def failing(provider, text, src, tgt):
            raise ProviderError("invalid API key")

        self.select("deepl")
        self.dialog.edit_deepl_key.setText("bad")
        with patch.object(DeepLProvider, "translate", failing):
            self.dialog._test_provider()
            QThreadPool.globalInstance().waitForDone(5000)
            self.app.processEvents()
        self.assertIn("invalid API key", self.dialog.lbl_provider_status.text())
