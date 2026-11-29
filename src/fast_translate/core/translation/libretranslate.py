"""LibreTranslate (https://libretranslate.com): open-source translation server you can self-host.

Settings: "libretranslate_url" (e.g. http://localhost:5000) and optional "libretranslate_api_key".
"""

import json
import urllib.request

from fast_translate.config import config
from fast_translate.core import net
from fast_translate.core.translation.base import ProviderError, TranslationProvider


class LibreTranslateProvider(TranslationProvider):
    id = "libretranslate"
    name = "LibreTranslate"
    needs_setup = True

    def _url(self) -> str:
        return (config.get("libretranslate_url") or "").strip().rstrip("/")

    def is_configured(self) -> bool:
        return bool(self._url())

    def translate(self, text: str, src: str, tgt: str) -> tuple[str, str]:
        base = self._url()
        if not base:
            raise ProviderError("no LibreTranslate server URL")
        payload = {"q": text, "source": src or "auto", "target": tgt, "format": "text"}
        api_key = (config.get("libretranslate_api_key") or "").strip()
        if api_key:
            payload["api_key"] = api_key
        req = urllib.request.Request(
            f"{base}/translate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": "FastTranslate"},
            method="POST",
        )
        try:
            with net.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode("utf-8"))
        except Exception as e:
            raise ProviderError(str(e)) from e
        return parse_response(data, src)


def parse_response(data: dict, src: str) -> tuple[str, str]:
    if not isinstance(data, dict) or "translatedText" not in data:
        raise ProviderError(f"LibreTranslate error: {data.get('error') if isinstance(data, dict) else data}")
    detected = (data.get("detectedLanguage") or {}).get("language") or src
    return data["translatedText"], detected
