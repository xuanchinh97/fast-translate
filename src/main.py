import sys
import os
from pathlib import Path
import time
import traceback

# Ensure project root is in sys.path and is current working directory
if not getattr(sys, "frozen", False):
    _ROOT = Path(__file__).resolve().parent.parent
    if str(_ROOT) not in sys.path:
        sys.path.insert(0, str(_ROOT))
    os.chdir(_ROOT)

from src.logger import PROJECT_ROOT, LOG_FILE, log, log_exception  # noqa: E402

sys.excepthook = log_exception

# Fallback for stdout/stderr if executed without console
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

from PySide6.QtCore import Qt, QPoint, QRunnable, QThreadPool, QObject, Signal, QTimer
from PySide6.QtGui import QCursor, QGuiApplication
from PySide6.QtWidgets import QApplication, QSystemTrayIcon
from PySide6.QtNetwork import QLocalServer, QLocalSocket

from src.config import config
from src.core.hotkey_listener import HotkeyListener
from src.core.text_extractor import get_selected_text
from src.core.ocr_engine import ocr_engine
from src.core.autostart import is_autostart_enabled, enable_autostart
from src.platforms import get_desktop
from src.core.update_checker import UpdateChecker
from src import __version__
from src.ui.popup_window import PopupWindow
from src.ui.snipping_widget import SnippingWidget
from src.ui.tray_icon import TrayIcon
from src.ui.settings_dialog import SettingsDialog


class OCRTaskSignals(QObject):
    finished = Signal(str, QPoint)


class OCRTask(QRunnable):
    def __init__(self, pil_image, target_pos: QPoint):
        super().__init__()
        self.pil_image = pil_image
        self.target_pos = target_pos
        self.signals = OCRTaskSignals()

    def run(self):
        text = ocr_engine.recognize(self.pil_image)
        try:
            self.signals.finished.emit(text, self.target_pos)
        except RuntimeError:
            pass


class FastTranslateApp:
    def __init__(self):
        self.app = QApplication.instance() or QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        # Platform hook (e.g. macOS: menu-bar only app, no Dock icon)
        get_desktop().prepare_app(self.app)

        # Single instance check via local named socket
        self.server_name = "FastTranslate_SingleInstance_Server_v2"
        self.local_server = None
        if not self._check_single_instance():
            log("[App] Another instance is already running. Exiting.")
            sys.exit(0)

        self.thread_pool = QThreadPool.globalInstance()

        # UI Components
        self.popup = PopupWindow()
        self.snipper = SnippingWidget()
        self.tray = TrayIcon()
        self.settings_dialog = SettingsDialog()
        self.hotkeys = HotkeyListener()
        self.updater = UpdateChecker()

        self._bind_signals()

        # Check and ensure autostart if configured
        if config.get("autostart", True) and not is_autostart_enabled():
            enable_autostart()

    def _check_single_instance(self) -> bool:
        socket = QLocalSocket()
        socket.connectToServer(self.server_name)
        if socket.waitForConnected(500):
            # Another instance exists -> send wake-up signal to show popup
            try:
                socket.write(b"show\n")
                socket.waitForBytesWritten(500)
                socket.disconnectFromServer()
            except Exception:
                pass
            return False

        # Create local server for this instance
        self.local_server = QLocalServer()
        self.local_server.removeServer(self.server_name)
        if not self.local_server.listen(self.server_name):
            log(f"[App] Warning: Could not listen on single instance server: {self.local_server.errorString()}")
        else:
            self.local_server.newConnection.connect(self._on_secondary_instance_ping)
        return True

    def _on_secondary_instance_ping(self):
        try:
            client = self.local_server.nextPendingConnection()
            if client:
                client.waitForReadyRead(300)
                client.close()
            log("[App] Received ping from a second launch (run script / app icon) -> triggering popup")
            self.handle_text_translation()
        except Exception as e:
            log(f"[App] Error handling secondary ping: {e}")

    def _bind_signals(self):
        # Hotkey bindings
        self.hotkeys.text_hotkey_triggered.connect(self.handle_text_translation)
        self.hotkeys.ocr_hotkey_triggered.connect(self.handle_ocr_capture)

        # Tray bindings
        self.tray.text_action_triggered.connect(self.handle_text_translation)
        self.tray.ocr_action_triggered.connect(self.handle_ocr_capture)
        self.tray.settings_action_triggered.connect(self.show_settings)
        self.tray.check_update_triggered.connect(lambda: self.updater.check(manual=True))

        # Update checker bindings
        self.updater.update_available.connect(
            lambda info: self.tray.notify_update_available(info.version, info.download_url, info.page_url))
        self.updater.up_to_date.connect(lambda: self.tray.notify_up_to_date(__version__))
        self.updater.check_failed.connect(lambda _err: self.tray.notify_update_check_failed())

        # Settings dialog bindings
        self.settings_dialog.settings_saved.connect(self.handle_settings_saved)

        # Snipper bindings
        self.snipper.snippet_captured.connect(self.handle_snippet_captured)

    def show_settings(self):
        """Called when user clicks Settings in tray menu"""
        log("[App] show_settings triggered")
        get_desktop().activate_app()
        self.settings_dialog.show()
        self.settings_dialog.raise_()
        self.settings_dialog.activateWindow()

    def handle_settings_saved(self):
        """Called when user saves new settings from SettingsDialog"""
        log("[App] Settings saved, reloading hotkeys and tray labels...")
        self.hotkeys.reload()
        self.tray.update_labels()
        self.popup.source_lang = config.get("source_lang", "auto")
        self.popup.target_lang = config.get("target_lang", "vi")
        self.popup._update_lang_badge_display()
        try:
            self.tray.showMessage(
                "FastTranslate",
                "Đã lưu cài đặt và áp dụng phím tắt mới!",
                QSystemTrayIcon.MessageIcon.Information,
                2500
            )
        except Exception:
            pass

    def handle_text_translation(self):
        """Called when user presses the text hotkey (Alt+D / ⌥D) or clicks tray action"""
        log("[App] handle_text_translation triggered")
        cursor_pos = QCursor.pos()
        text = get_selected_text()
        log(f"[App] Selected text extracted: {repr(text[:50]) if text else 'EMPTY'}")
        if text:
            self.popup.show_translation_for_text(text, cursor_pos)
        else:
            log("[App] No text captured, showing prompt popup")
            self.popup.show_empty_prompt(cursor_pos)

    def handle_ocr_capture(self):
        """Called when user presses the OCR hotkey (Alt+Shift+D / ⌥⇧D) or clicks tray action"""
        log("[App] handle_ocr_capture triggered, opening snipper")
        self.snipper.start_snipping()

    def handle_snippet_captured(self, pil_image, target_pos: QPoint):
        """Called when user finishes snipping an area of the screen"""
        log("[App] Snippet captured, starting OCR task")
        # Immediately display popup in loading state
        self.popup.source_edit.setPlainText("🔍 Đang đọc chữ từ vùng chụp...")
        self.popup.target_edit.setPlainText("⏳ Vui lòng chờ...")
        self.popup.lang_badge.setText("OCR")
        self.popup.status_label.setText("Đang nhận diện...")
        self.popup.position_smartly(target_pos)
        self.popup.present()

        # Run OCR in background (retain reference to prevent GC)
        self._active_ocr_task = OCRTask(pil_image, target_pos)
        self._active_ocr_task.signals.finished.connect(self._on_ocr_finished)
        self.thread_pool.start(self._active_ocr_task)

    def _on_ocr_finished(self, text: str, target_pos: QPoint):
        log(f"[App] OCR finished, detected text length: {len(text) if text else 0}")
        if text and text.strip():
            self.popup.source_edit.setPlainText(text)
            self.popup.target_edit.setPlainText("⚡ Đang dịch sang tiếng Việt...")
            self.popup.status_label.setText(f"{len(text)} ký tự")
            self.popup.show_translation_for_text(text, target_pos)
        else:
            self.popup.source_edit.setPlainText("Không tìm thấy văn bản nào trong vùng chọn.")
            self.popup.target_edit.setPlainText("Mẹo: Hãy chụp vùng chứa chữ rõ nét, tránh nền quá phức tạp.")
            self.popup.lang_badge.setText("OCR: TRỐNG")
            self.popup.status_label.setText("")

    def run(self):
        log("[App] Starting application: showing tray icon")
        self.tray.show()
        log("[App] Starting hotkeys listener")
        self.hotkeys.start()
        # Show toast notification that app is active
        try:
            missing = get_desktop().missing_permissions()
            if missing:
                log(f"[App] Missing OS permissions: {missing}")
                self.tray.notify_permission_required(missing)
            else:
                self.tray.notify_started()
        except Exception:
            pass
        # Look for a newer release a few seconds after startup (silent unless one exists)
        QTimer.singleShot(8000, self.updater.check)
        log("[App] Entering main Qt event loop")
        ret = self.app.exec()
        log(f"[App] Qt event loop exited with code: {ret}")
        return ret


def main():
    if "--smoke-test" in sys.argv:
        from src.selftest import run_smoke_test
        sys.exit(run_smoke_test())
    log("[Main] FastTranslate starting...")
    app = FastTranslateApp()
    code = app.run()
    log(f"[Main] FastTranslate exiting with code: {code}")
    sys.exit(code)


if __name__ == "__main__":
    main()
