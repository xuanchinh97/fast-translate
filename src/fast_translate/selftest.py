"""
`--smoke-test`: start-up self check used by CI on the packaged app (.app / .exe).

PyInstaller builds most often break at runtime because a module that is imported
lazily (platform backends, PyObjC frameworks, Qt plugins) was not bundled. This
check imports and instantiates everything the app needs, builds the main widgets
without showing the tray / registering hotkeys / touching autostart, and exits
0 (ok) or 1 (failure).

The JSON report is written to $FASTTRANSLATE_SMOKE_REPORT when set (needed for the
windowed Windows .exe, which has no stdout), otherwise printed to stdout.
"""

import json
import os
import sys
import traceback


def run_smoke_test() -> int:
    report = {"frozen": bool(getattr(sys, "frozen", False)), "platform": sys.platform, "checks": {}}
    ok = True

    def check(name, fn):
        nonlocal ok
        try:
            result = fn()
            report["checks"][name] = {"ok": True, "result": result}
        except Exception as e:
            ok = False
            report["checks"][name] = {
                "ok": False,
                "error": f"{type(e).__name__}: {e}",
                "traceback": traceback.format_exc(),
            }

    from fast_translate import __version__

    report["version"] = __version__

    from PySide6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication(sys.argv[:1])
    report["qt_platform"] = QApplication.platformName()

    from fast_translate import platforms

    check(
        "backends",
        lambda: {
            export: type(getattr(platforms.load_platform_module(), export)()).__name__
            for export in platforms.BACKEND_EXPORTS
        },
    )
    check(
        "desktop",
        lambda: {
            "name": platforms.get_desktop().name,
            "font": platforms.get_desktop().font_family,
            "missing_permissions": platforms.get_desktop().missing_permissions(),
        },
    )
    check("ocr_languages", lambda: platforms.get_ocr_backend().supported_langs)
    check("autostart_query", lambda: platforms.get_autostart_backend().is_enabled())

    def _tls():
        # Offline check: HTTPS (translation, online TTS, update check) needs trusted CAs
        from fast_translate.core import net

        count = net.ca_certificate_count()
        if count == 0:
            raise RuntimeError("no CA certificates loaded: HTTPS requests would fail")
        return {"ca_certificates": count}

    check("tls_ca_bundle", _tls)

    if platforms.IS_MACOS:

        def _pyobjc():
            import objc  # noqa: F401

            return objc.__version__

        check("pyobjc", _pyobjc)
    if platforms.IS_WINDOWS:

        def _win():
            import winreg  # noqa: F401

            return True

        check("windows_modules", _win)

    def _ui():
        from fast_translate.core.hotkey_listener import HotkeyListener
        from fast_translate.ui.popup_window import PopupWindow
        from fast_translate.ui.snipping_widget import SnippingWidget
        from fast_translate.ui.tray_icon import TrayIcon, get_application_icon

        for widget_class in (PopupWindow, SnippingWidget, TrayIcon, HotkeyListener):
            widget_class()
        icon = get_application_icon()
        return {"icon_sizes": [s.width() for s in icon.availableSizes()]}

    check("ui", _ui)

    report["ok"] = ok
    text = json.dumps(report, ensure_ascii=False, indent=2, default=str)
    out_path = os.environ.get("FASTTRANSLATE_SMOKE_REPORT")
    if out_path:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        print(text, flush=True)
    app.quit()
    return 0 if ok else 1
