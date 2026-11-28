"""Windows desktop integration: Segoe UI font, .ico tray icon, multi-monitor snipping."""
from src.platforms.base import DesktopBackend


class WindowsDesktopBackend(DesktopBackend):
    name = "windows"
    display_name = "Windows"
    font_family = "Segoe UI"
    font_stack = '"Segoe UI", "Roboto", sans-serif'
    tray_icon_files = ("icon.ico", "icon.png")
    # Snipping: the default implementation (one overlay across all monitors) fits Windows.
