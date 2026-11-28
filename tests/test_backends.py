"""
Backend contract tests.

1. Every backend package (windows / macos / fallback) exports the required classes,
   each implementing its interface completely (no abstract method left) - checked on
   EVERY OS, so a missing method is caught even on the "other" platform.
2. Core facades work with any backend (fake backends injected).
3. Smoke tests against the real backend of the OS the tests run on (CI matrix).
"""
import inspect
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import QApplication

from src.platforms import (
    ALL_PLATFORMS, BACKEND_EXPORTS, CURRENT_PLATFORM, IS_MACOS, IS_WINDOWS,
    create_hotkey_backend, get_autostart_backend, get_desktop, get_input_backend,
    get_ocr_backend, load_platform_module,
)
from src.platforms import base
from src.core.hotkey_listener import HotkeyListener, ACTION_OCR, ACTION_TEXT
from src.core.ocr_engine import OCREngine
from src.core import text_extractor


class TestBackendContract(unittest.TestCase):
    def test_every_platform_implements_every_interface(self):
        for platform_name in ALL_PLATFORMS:
            module = load_platform_module(platform_name)
            for export, interface_name in BACKEND_EXPORTS.items():
                with self.subTest(platform=platform_name, backend=export):
                    cls = getattr(module, export, None)
                    self.assertIsNotNone(cls, f"{platform_name} must export {export}")
                    interface = getattr(base, interface_name)
                    self.assertTrue(issubclass(cls, interface),
                                    f"{cls.__name__} must subclass {interface_name}")
                    self.assertFalse(inspect.isabstract(cls),
                                     f"{cls.__name__} leaves abstract methods unimplemented: "
                                     f"{getattr(cls, '__abstractmethods__', set())}")

    def test_constructors_do_not_touch_os_apis(self):
        """Instantiating any backend on any OS must not raise (OS calls are lazy)"""
        for platform_name in ALL_PLATFORMS:
            module = load_platform_module(platform_name)
            for export in BACKEND_EXPORTS:
                with self.subTest(platform=platform_name, backend=export):
                    getattr(module, export)()

    def test_factories_match_current_platform(self):
        module = load_platform_module(CURRENT_PLATFORM)
        self.assertIsInstance(get_desktop(), module.DesktopBackendImpl)
        self.assertIsInstance(get_input_backend(), module.InputBackendImpl)
        self.assertIsInstance(get_ocr_backend(), module.OCRBackendImpl)
        self.assertIsInstance(get_autostart_backend(), module.AutostartBackendImpl)
        self.assertIsInstance(create_hotkey_backend(), module.HotkeyBackendImpl)


class FakeHotkeyBackend(base.HotkeyBackend):
    def __init__(self):
        self.bindings = None
        self.callback = None
        self.stopped = False

    def start(self, bindings, callback):
        self.bindings, self.callback = bindings, callback
        return True

    def stop(self):
        self.stopped = True


class TestHotkeyListenerFacade(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QCoreApplication.instance() or QApplication(sys.argv)

    def test_dispatch_and_debounce(self):
        fake = FakeHotkeyBackend()
        listener = HotkeyListener(backend=fake)
        fired = {"text": 0, "ocr": 0}
        listener.text_hotkey_triggered.connect(lambda: fired.__setitem__("text", fired["text"] + 1))
        listener.ocr_hotkey_triggered.connect(lambda: fired.__setitem__("ocr", fired["ocr"] + 1))

        listener.start()
        self.assertEqual(set(fake.bindings), {ACTION_TEXT, ACTION_OCR})

        # Two engines firing together -> only one trigger
        fake.callback(ACTION_TEXT)
        fake.callback(ACTION_TEXT)
        fake.callback(ACTION_OCR)
        self.app.processEvents()
        self.assertEqual(fired, {"text": 1, "ocr": 1})

        listener.stop()
        self.assertTrue(fake.stopped)

    def test_callback_from_background_thread_is_delivered_on_main_thread(self):
        import threading
        fake = FakeHotkeyBackend()
        listener = HotkeyListener(backend=fake)
        threads = []
        listener.text_hotkey_triggered.connect(lambda: threads.append(threading.current_thread()))
        listener.start()
        t = threading.Thread(target=fake.callback, args=(ACTION_TEXT,))
        t.start()
        t.join()
        self.app.processEvents()
        self.assertEqual(threads, [threading.main_thread()])


class FakeOCRBackend(base.OCRBackend):
    @property
    def supported_langs(self):
        return ["en-US"]

    def recognize_lines(self, image, lang=None):
        return ["Hello", "world.", "Bye"]


class BrokenOCRBackend(FakeOCRBackend):
    def recognize_lines(self, image, lang=None):
        raise RuntimeError("boom")


class TestOCRFacade(unittest.TestCase):
    def test_unwraps_backend_lines(self):
        from PIL import Image
        self.assertEqual(OCREngine(FakeOCRBackend()).recognize(Image.new("RGB", (10, 10))), "Hello world.\nBye")

    def test_backend_errors_return_empty_text(self):
        from PIL import Image
        self.assertEqual(OCREngine(BrokenOCRBackend()).recognize(Image.new("RGB", (10, 10))), "")


class TestTextExtractorFacade(unittest.TestCase):
    def test_uses_input_backend_and_reads_clipboard(self):
        clipboard = {"value": "old"}

        class FakeInput(base.InputBackend):
            def send_copy_shortcut(self):
                clipboard["value"] = "  selected text  "

        orig_copy, orig_paste = text_extractor.pyperclip.copy, text_extractor.pyperclip.paste
        orig_restore = text_extractor.restore_clipboard_delayed
        restored = []
        try:
            text_extractor.pyperclip.copy = lambda v: clipboard.__setitem__("value", v)
            text_extractor.pyperclip.paste = lambda: clipboard["value"]
            text_extractor.restore_clipboard_delayed = lambda v: restored.append(v)
            self.assertEqual(text_extractor.get_selected_text(FakeInput()), "selected text")
            self.assertEqual(restored, ["old"])
        finally:
            text_extractor.pyperclip.copy, text_extractor.pyperclip.paste = orig_copy, orig_paste
            text_extractor.restore_clipboard_delayed = orig_restore


class TestRealPlatformSmoke(unittest.TestCase):
    """Runs against the real OS backend (meaningful in the CI matrix)."""

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication(sys.argv)

    def test_desktop_basics(self):
        desktop = get_desktop()
        self.assertTrue(desktop.font_family)
        self.assertIsInstance(desktop.missing_permissions(), list)
        self.assertTrue(desktop.format_hotkey("alt+d"))

    def test_window_hooks_are_safe_on_any_qt_platform(self):
        """Regression: macOS hooks used to dereference offscreen fake winIds (segfault)"""
        from PySide6.QtWidgets import QWidget
        desktop = get_desktop()
        widget = QWidget()
        widget.show()
        desktop.activate_app()
        desktop.configure_popup(widget)
        desktop.configure_overlay(widget)
        widget.close()

    def test_autostart_query_does_not_crash(self):
        self.assertIsInstance(get_autostart_backend().is_enabled(), bool)

    @unittest.skipUnless(IS_MACOS, "macOS only")
    def test_macos_native_frameworks_import(self):
        import AppKit, Foundation, Quartz, Vision, objc  # noqa: F401
        self.assertTrue(hasattr(Quartz, "CGEventTapCreate"))
        self.assertTrue(hasattr(Vision, "VNRecognizeTextRequest"))

    @unittest.skipUnless(IS_MACOS, "macOS only")
    def test_macos_vision_language_discovery(self):
        self.assertIn("en-US", get_ocr_backend().supported_langs)

    @unittest.skipUnless(IS_WINDOWS, "Windows only")
    def test_windows_native_modules_import(self):
        import ctypes, winreg, winocr, keyboard  # noqa: F401
        self.assertTrue(hasattr(ctypes, "windll"))


if __name__ == "__main__":
    unittest.main()
