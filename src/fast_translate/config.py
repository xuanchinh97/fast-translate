import json
from pathlib import Path

DEFAULT_CONFIG = {
    "hotkey_text": "alt+d",
    "hotkey_ocr": "alt+shift+d",
    "source_lang": "auto",
    "target_lang": "vi",
    "restore_clipboard": True,
    "auto_close_on_focus_loss": True,
    "theme": "dark",
    "font_size": 13,
    "window_width": 380,
    "window_height": 260,
    "autostart": True,
    "check_updates": True,
    # Translation services (fast_translate.core.translation): tried in this order
    "translation_provider": "google_web",
    "translation_fallbacks": ["mymemory"],
    "deepl_api_key": "",
    "libretranslate_url": "",
    "libretranslate_api_key": "",
}

CONFIG_DIR = Path.home() / ".fast_translate"
CONFIG_FILE = CONFIG_DIR / "config.json"


class Config:
    """User settings in ~/.fast_translate/config.json, read on first access (not at import)."""

    def __init__(self):
        self._data = None

    @property
    def data(self) -> dict:
        if self._data is None:
            self._data = dict(DEFAULT_CONFIG)
            self.load()
        return self._data

    @data.setter
    def data(self, value: dict):
        self._data = value

    def load(self):
        if self._data is None:
            self._data = dict(DEFAULT_CONFIG)
        try:
            if CONFIG_FILE.exists():
                with open(CONFIG_FILE, encoding="utf-8") as f:
                    saved = json.load(f)
                # Migrate legacy Windows-only key (<= 1.2.0)
                if "autostart_with_windows" in saved:
                    legacy = saved.pop("autostart_with_windows")
                    saved.setdefault("autostart", legacy)
                self._data.update(saved)
        except Exception as e:
            print(f"[Config] Error loading config: {e}")

    def save(self):
        try:
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[Config] Error saving config: {e}")

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        self.data[key] = value
        self.save()


# Shared instance (cheap: the file is read on first use)
config = Config()
