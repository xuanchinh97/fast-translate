"""
macOS desktop integration: menu-bar (agent) app, system font, focus stealing for popups,
window levels above full-screen apps, per-display snipping, permission checks.
"""

from fast_translate.platforms.base import DesktopBackend

MODIFIER_SYMBOLS = {
    "ctrl": "⌃",
    "control": "⌃",
    "alt": "⌥",
    "option": "⌥",
    "opt": "⌥",
    "shift": "⇧",
    "cmd": "⌘",
    "command": "⌘",
    "win": "⌘",
    "meta": "⌘",
}
MODIFIER_ORDER = ["⌃", "⌥", "⇧", "⌘"]  # Apple HIG order


def _ns_window_for(widget):
    """
    NSWindow backing a Qt top-level widget, or None.
    winId() is an NSView* only with Qt's native "cocoa" platform plugin; with
    others (e.g. "offscreen" in CI) it is a fake id and dereferencing it segfaults.
    """
    try:
        from PySide6.QtGui import QGuiApplication

        if QGuiApplication.platformName() != "cocoa":
            return None
        import objc

        ns_view = objc.objc_object(c_void_p=int(widget.winId()))
        return ns_view.window()
    except Exception:
        return None


class MacDesktopBackend(DesktopBackend):
    name = "macos"
    display_name = "macOS"
    font_family = ".AppleSystemUIFont"
    font_stack = '".AppleSystemUIFont", "Helvetica Neue", sans-serif'
    tray_icon_files = ("icon.png", "icon.ico")

    def prepare_app(self, app) -> None:
        """Hide the Dock icon: run as a menu-bar app (like LSUIElement apps)"""
        try:
            from AppKit import NSApplication, NSApplicationActivationPolicyAccessory

            NSApplication.sharedApplication().setActivationPolicy_(NSApplicationActivationPolicyAccessory)
        except Exception:
            pass

    def activate_app(self) -> None:
        """Accessory apps don't get focus automatically: steal it so popups receive keys (Esc...)"""
        try:
            from AppKit import NSApplication

            NSApplication.sharedApplication().activateIgnoringOtherApps_(True)
        except Exception:
            pass

    def _configure_window(self, widget, level_name: str) -> None:
        ns_window = _ns_window_for(widget)
        if ns_window is None:
            return
        try:
            import AppKit

            ns_window.setCollectionBehavior_(
                AppKit.NSWindowCollectionBehaviorCanJoinAllSpaces | AppKit.NSWindowCollectionBehaviorFullScreenAuxiliary
            )
            ns_window.setLevel_(getattr(AppKit, level_name))
            ns_window.setHidesOnDeactivate_(False)
        except Exception:
            pass

    def configure_popup(self, widget) -> None:
        """Visible on every Space and above full-screen apps"""
        self._configure_window(widget, "NSPopUpMenuWindowLevel")

    def configure_overlay(self, widget) -> None:
        """Cover menu bar, Dock and full-screen apps"""
        self._configure_window(widget, "NSScreenSaverWindowLevel")

    def grab_screen_for_snipping(self):
        """
        macOS windows cannot span several displays ("Displays have separate Spaces"),
        so snip the display under the mouse cursor. Requires Screen Recording permission.
        """
        from PySide6.QtGui import QCursor, QGuiApplication

        screen = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()
        if screen is None:
            return None, None
        return screen.geometry(), screen.grabWindow(0)

    def missing_permissions(self) -> list[str]:
        missing = []
        try:
            import ctypes

            lib = ctypes.cdll.LoadLibrary(
                "/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices"
            )
            lib.AXIsProcessTrusted.restype = ctypes.c_bool
            if not lib.AXIsProcessTrusted():
                missing.append("Accessibility")
        except Exception:
            pass
        try:
            import Quartz

            if hasattr(Quartz, "CGPreflightScreenCaptureAccess") and not Quartz.CGPreflightScreenCaptureAccess():
                missing.append("Screen Recording")
        except Exception:
            pass
        return missing

    def format_hotkey(self, hotkey: str) -> str:
        """'alt+shift+d' -> '⌥⇧D'"""
        parts = [p.strip().lower() for p in hotkey.split("+") if p.strip()]
        mods = sorted({MODIFIER_SYMBOLS[p] for p in parts if p in MODIFIER_SYMBOLS}, key=MODIFIER_ORDER.index)
        keys = [p.upper() for p in parts if p not in MODIFIER_SYMBOLS]
        return "".join(mods) + "".join(keys)
