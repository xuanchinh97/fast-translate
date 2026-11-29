"""Google Translate through the public web endpoint used by Google's Chrome dictionary extension.

Free and fast, but NOT an official API: it may change or be rate-limited at any time.
"""

import json
import urllib.parse
import urllib.request

from fast_translate.core import net
from fast_translate.core.translation.base import ProviderError, TranslationProvider

ENDPOINT = "https://clients5.google.com/translate_a/t"


class GoogleWebProvider(TranslationProvider):
    id = "google_web"
    name = "Google Translate (web)"

    def translate(self, text: str, src: str, tgt: str) -> tuple[str, str]:
        query = urllib.parse.urlencode({"client": "dict-chrome-ex", "sl": src, "tl": tgt, "q": text})
        req = urllib.request.Request(
            f"{ENDPOINT}?{query}",
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", "Accept": "*/*"},
        )
        try:
            with net.urlopen(req, timeout=3.5) as response:
                content = response.read().decode("utf-8")
        except Exception as e:
            raise ProviderError(str(e)) from e
        return parse_response(content, src)


def parse_response(content: str, src: str) -> tuple[str, str]:
    """Formats seen: [["translated", "detected_lang"]], ["translated"], "translated"."""
    try:
        data = json.loads(content)
    except ValueError as e:
        raise ProviderError(f"invalid JSON: {content[:100]}") from e
    if isinstance(data, list) and data:
        first = data[0]
        if isinstance(first, str):
            return first, src
        if isinstance(first, list) and first:
            return first[0], (first[1] if len(first) > 1 else src)
    elif isinstance(data, str):
        return data, src
    raise ProviderError(f"unexpected response: {content[:100]}")
