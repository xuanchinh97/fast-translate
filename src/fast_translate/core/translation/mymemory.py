"""MyMemory (translated.net): free public API, no key needed for light use (about 5,000 chars/day)."""

import json
import urllib.parse
import urllib.request

from fast_translate.core import net
from fast_translate.core.translation.base import ProviderError, TranslationProvider

ENDPOINT = "https://api.mymemory.translated.net/get"


class MyMemoryProvider(TranslationProvider):
    id = "mymemory"
    name = "MyMemory"

    def translate(self, text: str, src: str, tgt: str) -> tuple[str, str]:
        from_lang = "en" if src == "auto" else src  # MyMemory cannot auto-detect
        query = urllib.parse.urlencode({"q": text, "langpair": f"{from_lang}|{tgt}"})
        req = urllib.request.Request(f"{ENDPOINT}?{query}", headers={"User-Agent": "FastTranslate"})
        try:
            with net.urlopen(req, timeout=6) as response:
                data = json.loads(response.read().decode("utf-8"))
        except Exception as e:
            raise ProviderError(str(e)) from e
        return parse_response(data, from_lang)


def parse_response(data: dict, from_lang: str) -> tuple[str, str]:
    if not isinstance(data, dict):
        raise ProviderError("invalid response")
    status = data.get("responseStatus")
    if status not in (None, 200, "200"):
        raise ProviderError(f"MyMemory error {status}: {data.get('responseDetails', '')}")
    translated = (data.get("responseData") or {}).get("translatedText")
    if not translated:
        raise ProviderError("MyMemory returned no translation")
    return translated, from_lang
