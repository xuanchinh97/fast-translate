"""
Platform detection & small OS-specific helpers shared by core and UI modules.

FastTranslate supports:
  - Windows 10/11 (RegisterHotKey, keybd_event, Windows Media OCR, Registry autostart)
  - macOS 12+     (Quartz event tap, CGEvent Cmd+C, Apple Vision OCR, LaunchAgent autostart)
"""
import sys

IS_WINDOWS = sys.platform == "win32"
IS_MACOS = sys.platform == "darwin"

OS_DISPLAY_NAME = "macOS" if IS_MACOS else ("Windows" if IS_WINDOWS else "hệ thống")

# Font stack used by QSS stylesheets and QFont instances
if IS_MACOS:
    UI_FONT_FAMILY = ".AppleSystemUIFont"
    UI_FONT_STACK = '".AppleSystemUIFont", "SF Pro Text", "Helvetica Neue", sans-serif'
else:
    UI_FONT_FAMILY = "Segoe UI"
    UI_FONT_STACK = '"Segoe UI", "Roboto", sans-serif'


def format_hotkey_for_display(hotkey: str) -> str:
    """'alt+shift+d' -> 'ALT+SHIFT+D' on Windows, '⌥⇧D' on macOS"""
    if not IS_MACOS:
        return hotkey.upper()
    symbols = {"ctrl": "⌃", "control": "⌃", "alt": "⌥", "option": "⌥",
               "shift": "⇧", "cmd": "⌘", "command": "⌘", "win": "⌘"}
    parts = [p.strip().lower() for p in hotkey.split("+") if p.strip()]
    order = ["⌃", "⌥", "⇧", "⌘"]
    mods = sorted({symbols[p] for p in parts if p in symbols}, key=order.index)
    keys = [p.upper() for p in parts if p not in symbols]
    return "".join(mods) + "".join(keys)


def _ns_window_for(widget):
    """Return the NSWindow backing a Qt widget (macOS only), or None"""
    try:
        import objc
        ns_view = objc.objc_object(c_void_p=int(widget.winId()))
        return ns_view.window()
    except Exception:
        return None


def mac_set_accessory_app():
    """Hide the Dock icon: run as a menu-bar (agent) app like LSUIElement apps"""
    if not IS_MACOS:
        return
    try:
        from AppKit import NSApplication, NSApplicationActivationPolicyAccessory
        NSApplication.sharedApplication().setActivationPolicy_(NSApplicationActivationPolicyAccessory)
    except Exception:
        pass


def mac_activate_app():
    """Bring our (accessory) app to front so popups can receive keyboard focus"""
    if not IS_MACOS:
        return
    try:
        from AppKit import NSApplication
        NSApplication.sharedApplication().activateIgnoringOtherApps_(True)
    except Exception:
        pass


def mac_configure_floating_window(widget, above_menu_bar: bool = False):
    """
    Make a Qt top-level window visible on every Space and above full-screen apps.
    `above_menu_bar=True` is used by the snipping overlay so it covers the menu bar & Dock.
    """
    if not IS_MACOS:
        return
    ns_window = _ns_window_for(widget)
    if ns_window is None:
        return
    try:
        import AppKit
        behavior = (AppKit.NSWindowCollectionBehaviorCanJoinAllSpaces |
                    AppKit.NSWindowCollectionBehaviorFullScreenAuxiliary)
        ns_window.setCollectionBehavior_(behavior)
        if above_menu_bar:
            ns_window.setLevel_(AppKit.NSScreenSaverWindowLevel)
        else:
            ns_window.setLevel_(AppKit.NSPopUpMenuWindowLevel)
        ns_window.setHidesOnDeactivate_(False)
    except Exception:
        pass


def mac_is_accessibility_trusted() -> bool:
    """True if this process has Accessibility permission (needed for hotkeys & Cmd+C)"""
    if not IS_MACOS:
        return True
    try:
        import ctypes
        lib = ctypes.cdll.LoadLibrary(
            "/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices")
        lib.AXIsProcessTrusted.restype = ctypes.c_bool
        return bool(lib.AXIsProcessTrusted())
    except Exception:
        return True
