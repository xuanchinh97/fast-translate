"""
Shared helpers for widget tests.

Unit tests must not hit the network, and Qt objects must be destroyed on the GUI
thread: if Python's cyclic GC happens to run inside a QThreadPool worker (e.g. while
a real translation is in flight) and collects a PopupWindow left over by an earlier
test, Qt deletes a widget off the GUI thread and the process segfaults (seen on macOS CI).
"""
import gc
from unittest import mock

from PySide6.QtCore import QCoreApplication, QEvent, QThreadPool

from fast_translate.core.translator import TranslationResult, translator


def fake_translate(text, src=None, tgt=None):
    return TranslationResult(original=text, translated=f"[dịch] {text}",
                             source_lang=(src or "auto").upper(), target_lang=(tgt or "vi").upper(),
                             success=True)


def patch_translator(test_case):
    """Replace the network translator for the duration of one test."""
    patcher = mock.patch.object(translator, "translate", side_effect=fake_translate)
    patcher.start()
    test_case.addCleanup(patcher.stop)


def dispose_widget(widget):
    """Finish background tasks, then destroy `widget` and collect garbage on the GUI thread."""
    QThreadPool.globalInstance().waitForDone(5000)
    widget.close()
    widget.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    QCoreApplication.processEvents()
    gc.collect()
