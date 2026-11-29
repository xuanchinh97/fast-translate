from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from fast_translate.config import config
from fast_translate.core.autostart import is_autostart_enabled, set_autostart
from fast_translate.core.translation import ProviderError
from fast_translate.core.translation.deepl import DeepLProvider
from fast_translate.core.translation.google_web import GoogleWebProvider
from fast_translate.core.translation.libretranslate import LibreTranslateProvider
from fast_translate.core.translation.mymemory import MyMemoryProvider
from fast_translate.core.translator import translator
from fast_translate.platforms import IS_MACOS, get_desktop
from fast_translate.ui.styles import DARK_THEME


def modifiers_from_qt(mods, is_macos: bool = IS_MACOS) -> list:
    """
    Qt modifier flags -> config names, in canonical order.
    On macOS Qt maps ⌘ Command to ControlModifier and ⌃ Control to MetaModifier.
    """
    ctrl_flag, meta_flag = Qt.KeyboardModifier.ControlModifier, Qt.KeyboardModifier.MetaModifier
    if is_macos:
        ctrl_flag, meta_flag = meta_flag, ctrl_flag
    meta_name = "cmd" if is_macos else "win"
    result = []
    if mods & ctrl_flag:
        result.append("ctrl")
    if mods & Qt.KeyboardModifier.AltModifier:
        result.append("alt")
    if mods & Qt.KeyboardModifier.ShiftModifier:
        result.append("shift")
    if mods & meta_flag:
        result.append(meta_name)
    return result


# --------------------------------------------------------------------------- translation services
PROVIDER_CHOICES = [
    ("google_web", "Google Translate (web) · miễn phí"),
    ("mymemory", "MyMemory · miễn phí, giới hạn/ngày"),
    ("deepl", "DeepL · cần API key"),
    ("libretranslate", "LibreTranslate · server riêng"),
]
# Services that work without any setup: used as automatic fallbacks
KEYLESS_FALLBACKS = ("google_web", "mymemory")
DEEPL_SIGNUP_URL = "https://www.deepl.com/pro-api"


def fallbacks_for(primary: str, enabled: bool) -> list:
    """Fallback chain written to config: the key-less services other than the primary one"""
    return [p for p in KEYLESS_FALLBACKS if p != primary] if enabled else []


def build_provider(provider_id: str, deepl_key: str = "", libre_url: str = "", libre_key: str = ""):
    """A provider configured with the values typed in the dialog (not yet saved)"""
    if provider_id == "deepl":
        return DeepLProvider(api_key=deepl_key)
    if provider_id == "libretranslate":
        return LibreTranslateProvider(url=libre_url, api_key=libre_key)
    if provider_id == "mymemory":
        return MyMemoryProvider()
    return GoogleWebProvider()


def setup_problem(provider) -> str:
    """Why this provider cannot be used yet, or "" when it is ready"""
    if provider.is_configured():
        return ""
    if provider.id == "deepl":
        return "Nhập DeepL API key để dùng DeepL."
    if provider.id == "libretranslate":
        return "Nhập địa chỉ server LibreTranslate (ví dụ http://localhost:5000)."
    return "Dịch vụ chưa được cấu hình."


class _ProviderTestSignals(QObject):
    done = Signal(bool, str)


class _ProviderTestTask(QRunnable):
    """Translate a sample sentence with one provider, off the GUI thread"""

    SAMPLE = "Hello, how are you?"

    def __init__(self, provider, target_lang: str):
        super().__init__()
        self.provider = provider
        self.target_lang = target_lang
        self.signals = _ProviderTestSignals()

    def run(self):
        try:
            translated, _ = self.provider.translate(self.SAMPLE, "en", self.target_lang)
            ok, message = True, f"✓ {self.provider.name}: “{translated}”"
        except ProviderError as e:
            ok, message = False, f"✗ {self.provider.name}: {e}"
        except Exception as e:
            ok, message = False, f"✗ {self.provider.name}: {e!r}"
        try:
            self.signals.done.emit(ok, message)
        except RuntimeError:  # dialog closed meanwhile
            pass


class HotkeyEdit(QLineEdit):
    """Ô nhập liệu hỗ trợ bấm tổ hợp phím trực quan"""

    hotkey_changed = Signal(str)

    def __init__(self, current_hotkey: str = "", parent=None):
        super().__init__(parent)
        self._current_hotkey = current_hotkey.strip().lower()
        self.setText(self._format_display(self._current_hotkey))
        self.setReadOnly(True)
        self._is_recording = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._apply_normal_style()

    def _format_display(self, hk: str) -> str:
        return get_desktop().format_hotkey(hk) if hk else "CHƯA ĐẶT"

    def get_hotkey(self) -> str:
        return self._current_hotkey

    def set_hotkey(self, hk: str):
        self._current_hotkey = hk.strip().lower()
        self.setText(self._format_display(self._current_hotkey))

    def _apply_normal_style(self):
        self.setStyleSheet(
            """
            QLineEdit {
                background-color: #24242e;
                border: 1px solid #3d3d4e;
                border-radius: 6px;
                color: #60a5fa;
                font-family: {FONT};
                font-weight: 600;
                font-size: 12px;
                padding: 6px 10px;
                text-align: center;
            }
            QLineEdit:hover {
                border-color: #4f4f65;
                background-color: #292934;
            }
        """.replace("{FONT}", get_desktop().font_stack)
        )

    def _apply_recording_style(self):
        self.setStyleSheet(
            """
            QLineEdit {
                background-color: #2c2238;
                border: 2px solid #a855f7;
                border-radius: 6px;
                color: #e9d5ff;
                font-family: {FONT};
                font-weight: bold;
                font-size: 12px;
                padding: 5px 10px;
            }
        """.replace("{FONT}", get_desktop().font_stack)
        )

    def mousePressEvent(self, event):
        self._start_recording()

    def focusOutEvent(self, event):
        if self._is_recording:
            self._stop_recording(self._current_hotkey)
        super().focusOutEvent(event)

    def _start_recording(self):
        self._is_recording = True
        self.setText("Nhấn tổ hợp phím...")
        self._apply_recording_style()

    def _stop_recording(self, new_hotkey: str):
        self._is_recording = False
        self._current_hotkey = new_hotkey.strip().lower()
        self.setText(self._format_display(self._current_hotkey))
        self._apply_normal_style()
        self.hotkey_changed.emit(self._current_hotkey)

    def keyPressEvent(self, event: QKeyEvent):
        if not self._is_recording:
            super().keyPressEvent(event)
            return

        key = event.key()

        # Bấm Esc để hủy ghi phím
        if key == Qt.Key.Key_Escape:
            self._stop_recording(self._current_hotkey)
            return

        # Bấm Backspace hoặc Delete để xóa phím tắt
        if key in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete):
            self._stop_recording("")
            return

        # Bỏ qua nếu chỉ bấm riêng các phím bổ trợ
        if key in (Qt.Key.Key_Control, Qt.Key.Key_Shift, Qt.Key.Key_Alt, Qt.Key.Key_Meta):
            return

        modifiers = modifiers_from_qt(event.modifiers())

        # Map tên phím chính
        key_name = ""
        if Qt.Key.Key_A <= key <= Qt.Key.Key_Z:
            key_name = chr(key).lower()
        elif Qt.Key.Key_0 <= key <= Qt.Key.Key_9:
            key_name = chr(key).lower()
        elif Qt.Key.Key_F1 <= key <= Qt.Key.Key_F12:
            key_name = f"f{key - Qt.Key.Key_F1 + 1}"
        elif key == Qt.Key.Key_Space:
            key_name = "space"

        if key_name and modifiers:
            result_hotkey = "+".join(modifiers + [key_name])
            self._stop_recording(result_hotkey)


class SettingsDialog(QDialog):
    """Cửa sổ cài đặt FastTranslate"""

    settings_saved = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Cài đặt FastTranslate")
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.WindowCloseButtonHint)
        self.resize(460, 640)
        self.setStyleSheet(
            DARK_THEME
            + """
            QDialog {
                background-color: #1a1a20;
            }
            QGroupBox {
                border: 1px solid #333342;
                border-radius: 8px;
                margin-top: 14px;
                padding-top: 10px;
                color: #93c5fd;
                font-size: 11px;
                font-weight: 600;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 4px;
            }
            QComboBox {
                background-color: #24242e;
                border: 1px solid #3d3d4e;
                border-radius: 6px;
                color: #f1f5f9;
                padding: 5px 10px;
                font-size: 11px;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox QAbstractItemView {
                background-color: #1e1e24;
                border: 1px solid #3d3d4e;
                color: #f1f5f9;
                selection-background-color: #2563eb;
            }
            QCheckBox {
                color: #e2e8f0;
                font-size: 12px;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border-radius: 4px;
                border: 1px solid #4a4a5e;
                background-color: #24242e;
            }
            QCheckBox::indicator:checked {
                background-color: #2563eb;
                border-color: #3b82f6;
            }
        """
        )

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(14)

        # Header Title
        header = QHBoxLayout()
        title_label = QLabel("⚡ CÀI ĐẶT FASTTRANSLATE")
        title_label.setStyleSheet("color: #60a5fa; font-size: 14px; font-weight: bold; letter-spacing: 0.5px;")
        header.addWidget(title_label)
        header.addStretch()
        layout.addLayout(header)

        # --- Section 1: Phím tắt toàn cục ---
        hk_group = QGroupBox("PHÍM TẮT TOÀN CỤC (HOTKEYS)")
        hk_layout = QVBoxLayout(hk_group)
        hk_layout.setSpacing(10)

        # Hotkey Text
        row_text = QHBoxLayout()
        lbl_text = QLabel("Dịch văn bản bôi đen:")
        lbl_text.setStyleSheet("color: #d1d5db; font-size: 12px;")
        self.edit_hk_text = HotkeyEdit(config.get("hotkey_text", "alt+d"))
        row_text.addWidget(lbl_text)
        row_text.addStretch()
        row_text.addWidget(self.edit_hk_text)
        hk_layout.addLayout(row_text)

        # Hotkey OCR
        row_ocr = QHBoxLayout()
        lbl_ocr = QLabel("Chụp màn hình OCR:")
        lbl_ocr.setStyleSheet("color: #d1d5db; font-size: 12px;")
        self.edit_hk_ocr = HotkeyEdit(config.get("hotkey_ocr", "alt+shift+d"))
        row_ocr.addWidget(lbl_ocr)
        row_ocr.addStretch()
        row_ocr.addWidget(self.edit_hk_ocr)
        hk_layout.addLayout(row_ocr)

        tip_label = QLabel("👉 Nhấp vào ô trên rồi bấm tổ hợp phím mong muốn (Esc để hủy).")
        tip_label.setStyleSheet("color: #71717a; font-size: 10px; font-style: italic;")
        hk_layout.addWidget(tip_label)

        layout.addWidget(hk_group)

        # --- Section 2: Ngôn ngữ mặc định ---
        lang_group = QGroupBox("NGÔN NGỮ MẶC ĐỊNH")
        lang_layout = QVBoxLayout(lang_group)
        lang_layout.setSpacing(10)

        # Nguồn
        row_src = QHBoxLayout()
        lbl_src = QLabel("Ngôn ngữ nguồn:")
        lbl_src.setStyleSheet("color: #d1d5db; font-size: 12px;")
        self.combo_src = QComboBox()
        self.combo_src.addItem("Tự động phát hiện (Auto)", "auto")
        self.combo_src.addItem("Tiếng Anh (English)", "en")
        self.combo_src.addItem("Tiếng Việt (Vietnamese)", "vi")
        self._select_combo_data(self.combo_src, config.get("source_lang", "auto"))
        row_src.addWidget(lbl_src)
        row_src.addStretch()
        row_src.addWidget(self.combo_src)
        lang_layout.addLayout(row_src)

        # Đích
        row_tgt = QHBoxLayout()
        lbl_tgt = QLabel("Ngôn ngữ đích:")
        lbl_tgt.setStyleSheet("color: #d1d5db; font-size: 12px;")
        self.combo_tgt = QComboBox()
        self.combo_tgt.addItem("Tiếng Việt (vi)", "vi")
        self.combo_tgt.addItem("Tiếng Anh (en)", "en")
        self.combo_tgt.addItem("Tiếng Nhật (ja)", "ja")
        self.combo_tgt.addItem("Tiếng Hàn (ko)", "ko")
        self.combo_tgt.addItem("Tiếng Trung (zh-cn)", "zh-cn")
        self.combo_tgt.addItem("Tiếng Pháp (fr)", "fr")
        self._select_combo_data(self.combo_tgt, config.get("target_lang", "vi"))
        row_tgt.addWidget(lbl_tgt)
        row_tgt.addStretch()
        row_tgt.addWidget(self.combo_tgt)
        lang_layout.addLayout(row_tgt)

        layout.addWidget(lang_group)

        # --- Section 3: Dịch vụ dịch ---
        layout.addWidget(self._build_provider_group())

        # --- Section 4: Tùy chọn hệ thống ---
        sys_group = QGroupBox("TÙY CHỌN HỆ THỐNG")
        sys_layout = QVBoxLayout(sys_group)
        sys_layout.setSpacing(8)

        self.chk_autostart = QCheckBox(f"Khởi động cùng {get_desktop().display_name} sau khi mở máy")
        self.chk_autostart.setChecked(is_autostart_enabled())
        sys_layout.addWidget(self.chk_autostart)

        self.chk_updates = QCheckBox("Tự kiểm tra và thông báo khi có phiên bản mới")
        self.chk_updates.setChecked(config.get("check_updates", True))
        sys_layout.addWidget(self.chk_updates)

        self.chk_autoclose = QCheckBox("Tự đóng cửa sổ popup khi bấm chuột ra ngoài")
        self.chk_autoclose.setChecked(config.get("auto_close_on_focus_loss", True))
        sys_layout.addWidget(self.chk_autoclose)

        self.chk_clipboard = QCheckBox("Khôi phục nội dung Clipboard cũ sau khi lấy văn bản")
        self.chk_clipboard.setChecked(config.get("restore_clipboard", True))
        sys_layout.addWidget(self.chk_clipboard)

        layout.addWidget(sys_group)

        layout.addStretch()

        # --- Footer Buttons ---
        btn_bar = QHBoxLayout()
        btn_bar.setSpacing(8)

        self.btn_default = QPushButton("↺ Đặt lại mặc định")
        self.btn_default.setObjectName("SmallActionButton")
        self.btn_default.clicked.connect(self._reset_defaults)

        self.btn_cancel = QPushButton("Hủy")
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_save = QPushButton("💾 Lưu cài đặt")
        self.btn_save.setObjectName("CopyButton")
        self.btn_save.clicked.connect(self._save_settings)

        btn_bar.addWidget(self.btn_default)
        btn_bar.addStretch()
        btn_bar.addWidget(self.btn_cancel)
        btn_bar.addWidget(self.btn_save)
        layout.addLayout(btn_bar)

    # ------------------------------------------------------------- translation services
    def _build_provider_group(self) -> QGroupBox:
        group = QGroupBox("DỊCH VỤ DỊCH")
        box = QVBoxLayout(group)
        box.setSpacing(8)

        row = QHBoxLayout()
        lbl = QLabel("Dịch vụ chính:")
        lbl.setStyleSheet("color: #d1d5db; font-size: 12px;")
        self.combo_provider = QComboBox()
        for provider_id, label in PROVIDER_CHOICES:
            self.combo_provider.addItem(label, provider_id)
        row.addWidget(lbl)
        row.addStretch()
        row.addWidget(self.combo_provider)
        box.addLayout(row)

        self.edit_deepl_key = self._line_edit("DeepL API key (key gói Free kết thúc bằng :fx)", secret=True)
        self.edit_deepl_key.setText(config.get("deepl_api_key", ""))
        self.lbl_deepl_help = QLabel(f'<a href="{DEEPL_SIGNUP_URL}" style="color:#60a5fa;">Lấy API key miễn phí</a>')
        self.lbl_deepl_help.setOpenExternalLinks(True)
        self.lbl_deepl_help.setStyleSheet("font-size: 10px;")
        self.edit_libre_url = self._line_edit("Địa chỉ server, ví dụ http://localhost:5000")
        self.edit_libre_url.setText(config.get("libretranslate_url", ""))
        self.edit_libre_key = self._line_edit("API key (nếu server yêu cầu)", secret=True)
        self.edit_libre_key.setText(config.get("libretranslate_api_key", ""))
        for widget in (self.edit_deepl_key, self.lbl_deepl_help, self.edit_libre_url, self.edit_libre_key):
            box.addWidget(widget)

        self.chk_fallback = QCheckBox("Tự chuyển sang dịch vụ miễn phí khác khi dịch vụ chính lỗi")
        self.chk_fallback.setChecked(bool(config.get("translation_fallbacks", ["mymemory"])))
        box.addWidget(self.chk_fallback)

        test_row = QHBoxLayout()
        self.btn_test_provider = QPushButton("Kiểm tra")
        self.btn_test_provider.setObjectName("SmallActionButton")
        self.btn_test_provider.clicked.connect(self._test_provider)
        self.lbl_provider_status = QLabel("")
        self.lbl_provider_status.setWordWrap(True)
        self.lbl_provider_status.setStyleSheet("color: #a1a1aa; font-size: 11px;")
        test_row.addWidget(self.btn_test_provider)
        test_row.addWidget(self.lbl_provider_status, 1)
        box.addLayout(test_row)

        self.combo_provider.currentIndexChanged.connect(self._on_provider_changed)
        self._select_combo_data(self.combo_provider, config.get("translation_provider", "google_web"))
        self._on_provider_changed()
        return group

    def _line_edit(self, placeholder: str, secret: bool = False) -> QLineEdit:
        edit = QLineEdit()
        edit.setPlaceholderText(placeholder)
        if secret:
            edit.setEchoMode(QLineEdit.EchoMode.PasswordEchoOnEdit)
        edit.setStyleSheet(
            "QLineEdit { background-color: #24242e; border: 1px solid #3d3d4e; border-radius: 6px;"
            " color: #f1f5f9; padding: 5px 8px; font-size: 11px; }"
        )
        return edit

    def selected_provider_id(self) -> str:
        return self.combo_provider.currentData() or "google_web"

    def _current_provider(self):
        return build_provider(
            self.selected_provider_id(),
            deepl_key=self.edit_deepl_key.text(),
            libre_url=self.edit_libre_url.text(),
            libre_key=self.edit_libre_key.text(),
        )

    def _on_provider_changed(self, *_):
        provider_id = self.selected_provider_id()
        is_deepl, is_libre = provider_id == "deepl", provider_id == "libretranslate"
        self.edit_deepl_key.setVisible(is_deepl)
        self.lbl_deepl_help.setVisible(is_deepl)
        self.edit_libre_url.setVisible(is_libre)
        self.edit_libre_key.setVisible(is_libre)
        self._set_provider_status("", ok=None)

    def _set_provider_status(self, text: str, ok):
        color = {True: "#4ade80", False: "#f87171"}.get(ok, "#a1a1aa")
        self.lbl_provider_status.setStyleSheet(f"color: {color}; font-size: 11px;")
        self.lbl_provider_status.setText(text)

    def _test_provider(self):
        provider = self._current_provider()
        problem = setup_problem(provider)
        if problem:
            self._set_provider_status(problem, ok=False)
            return
        self.btn_test_provider.setEnabled(False)
        self._set_provider_status("Đang thử dịch...", ok=None)
        self._provider_test_task = _ProviderTestTask(provider, self.combo_tgt.currentData() or "vi")
        self._provider_test_task.signals.done.connect(self._on_provider_tested, Qt.ConnectionType.QueuedConnection)
        QThreadPool.globalInstance().start(self._provider_test_task)

    def _on_provider_tested(self, ok: bool, message: str):
        self.btn_test_provider.setEnabled(True)
        self._set_provider_status(message, ok=ok)

    def _select_combo_data(self, combo: QComboBox, data_val: str):
        for i in range(combo.count()):
            if combo.itemData(i) == data_val:
                combo.setCurrentIndex(i)
                return

    def _reset_defaults(self):
        """Khôi phục các thông số về mặc định ban đầu"""
        self.edit_hk_text.set_hotkey("alt+d")
        self.edit_hk_ocr.set_hotkey("alt+shift+d")
        self._select_combo_data(self.combo_src, "auto")
        self._select_combo_data(self.combo_tgt, "vi")
        self.chk_autostart.setChecked(True)
        self.chk_updates.setChecked(True)
        self.chk_autoclose.setChecked(True)
        self.chk_clipboard.setChecked(True)
        self._select_combo_data(self.combo_provider, "google_web")
        self.chk_fallback.setChecked(True)

    def _save_settings(self):
        """Lưu toàn bộ cài đặt vào config.json và áp dụng ngay"""
        problem = setup_problem(self._current_provider())
        if problem:  # e.g. DeepL chosen without a key: keep the dialog open
            self._set_provider_status(problem, ok=False)
            return
        hk_text = self.edit_hk_text.get_hotkey() or "alt+d"
        hk_ocr = self.edit_hk_ocr.get_hotkey() or "alt+shift+d"
        src_lang = self.combo_src.currentData()
        tgt_lang = self.combo_tgt.currentData()
        autostart_val = self.chk_autostart.isChecked()
        autoclose_val = self.chk_autoclose.isChecked()
        clipboard_val = self.chk_clipboard.isChecked()

        config.set("hotkey_text", hk_text)
        config.set("hotkey_ocr", hk_ocr)
        config.set("source_lang", src_lang)
        config.set("target_lang", tgt_lang)
        config.set("autostart", autostart_val)
        config.set("check_updates", self.chk_updates.isChecked())
        config.set("auto_close_on_focus_loss", autoclose_val)
        config.set("restore_clipboard", clipboard_val)
        provider_id = self.selected_provider_id()
        config.set("translation_provider", provider_id)
        config.set("translation_fallbacks", fallbacks_for(provider_id, self.chk_fallback.isChecked()))
        config.set("deepl_api_key", self.edit_deepl_key.text().strip())
        config.set("libretranslate_url", self.edit_libre_url.text().strip())
        config.set("libretranslate_api_key", self.edit_libre_key.text().strip())
        translator.clear_cache()  # the new service applies to the next translation

        # Cập nhật registry / startup shortcut
        set_autostart(autostart_val)

        self.settings_saved.emit()
        self.accept()
