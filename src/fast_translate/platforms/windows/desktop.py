"""Windows desktop integration: Segoe UI font, .ico tray icon, multi-monitor snipping."""

from fast_translate.platforms.base import DesktopBackend


class WindowsDesktopBackend(DesktopBackend):
    name = "windows"
    display_name = "Windows"
    font_family = "Segoe UI"
    font_stack = '"Segoe UI", "Roboto", sans-serif'
    tray_icon_files = ("icon.ico", "icon.png")
    # Snipping: the default implementation (one overlay across all monitors) fits Windows.

    def force_foreground(self, widget) -> None:
        """
        Windows refuses SetForegroundWindow from a background process: attach to the
        foreground thread's input queue for the duration of the call.
        """
        import ctypes

        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        hwnd = int(widget.winId())
        fg_hwnd = user32.GetForegroundWindow()
        if fg_hwnd and fg_hwnd != hwnd:
            fg_thread = user32.GetWindowThreadProcessId(fg_hwnd, None)
            cur_thread = kernel32.GetCurrentThreadId()
            if fg_thread != cur_thread:
                user32.AttachThreadInput(cur_thread, fg_thread, True)
                user32.SetForegroundWindow(hwnd)
                user32.BringWindowToTop(hwnd)
                user32.AttachThreadInput(cur_thread, fg_thread, False)
                return
        user32.SetForegroundWindow(hwnd)
        user32.BringWindowToTop(hwnd)
