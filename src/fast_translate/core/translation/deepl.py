"""DeepL official API (https://www.deepl.com/pro-api). The free plan allows 500,000 characters/month.

Settings: "deepl_api_key". Keys ending in ":fx" belong to the free plan (api-free.deepl.com).
"""

import json
import urllib.error
import urllib.parse
import urllib.request

from fast_translate.config import config
from fast_translate.core import net
from fast_translate.core.translation.base import ProviderError, TranslationProvider

FREE_ENDPOINT = "https://api-free.deepl.com/v2/translate"
PRO_ENDPOINT = "https://api.deepl.com/v2/translate"

# DeepL needs a regional variant for some target languages
TARGET_VARIANTS = {"en": "EN-US", "pt": "PT-BR", "zh": "ZH-HANS"}


def endpoint_for_key(api_key: str) -> str:
    return FREE_ENDPOINT if api_key.strip().endswith(":fx") else PRO_ENDPOINT


def deepl_target(lang: str) -> str:
    code = lang.split("-")[0].lower()
    return TARGET_VARIANTS.get(code, code.upper())


class DeepLProvider(TranslationProvider):
    id = "deepl"
    name = "DeepL"
    needs_setup = True

    def __init__(self, api_key: str | None = None):
        """`api_key` overrides the saved setting (used by Settings › Test before saving)"""
        self._api_key = api_key

    def _key(self) -> str:
        key = self._api_key if self._api_key is not None else config.get("deepl_api_key")
        return (key or "").strip()

    def is_configured(self) -> bool:
        return bool(self._key())

    def translate(self, text: str, src: str, tgt: str) -> tuple[str, str]:
        key = self._key()
        if not key:
            raise ProviderError("no DeepL API key")
        params = {"text": text, "target_lang": deepl_target(tgt)}
        if src and src != "auto":
            params["source_lang"] = src.split("-")[0].upper()
        req = urllib.request.Request(
            endpoint_for_key(key),
            data=urllib.parse.urlencode(params).encode("utf-8"),
            headers={"Authorization": f"DeepL-Auth-Key {key}", "User-Agent": "FastTranslate"},
            method="POST",
        )
        try:
            with net.urlopen(req, timeout=8) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            reasons = {403: "invalid API key", 456: "monthly quota exceeded", 429: "too many requests"}
            raise ProviderError(f"DeepL {e.code}: {reasons.get(e.code, e.reason)}") from e
        except Exception as e:
            raise ProviderError(str(e)) from e
        return parse_response(data, src)


def parse_response(data: dict, src: str) -> tuple[str, str]:
    try:
        item = data["translations"][0]
        return item["text"], item.get("detected_source_language", src).lower()
    except (KeyError, IndexError, TypeError) as e:
        raise ProviderError("unexpected DeepL response") from e
