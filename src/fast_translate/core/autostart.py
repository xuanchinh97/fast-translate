"""Start FastTranslate at login (OS-independent facade over the AutostartBackend)."""

from fast_translate.platforms import get_autostart_backend


def is_autostart_enabled() -> bool:
    return get_autostart_backend().is_enabled()


def enable_autostart() -> bool:
    return get_autostart_backend().enable()


def disable_autostart() -> bool:
    return get_autostart_backend().disable()


def set_autostart(enable: bool) -> bool:
    return enable_autostart() if enable else disable_autostart()
