"""
Translate text with the configured provider chain (see fast_translate.core.translation).

Results are cached per (provider chain, text, languages) so re-opening the popup on the
same selection is instant.
"""

import threading
from collections import OrderedDict
from dataclasses import dataclass

from fast_translate.config import config
from fast_translate.core.translation import ProviderError, provider_chain
from fast_translate.logger import log

CACHE_SIZE = 1024


@dataclass
class TranslationResult:
    original: str
    translated: str
    source_lang: str
    target_lang: str
    success: bool
    error_message: str | None = None
    provider: str = ""


class Translator:
    def __init__(self, cache_size: int = CACHE_SIZE):
        self._cache: OrderedDict[tuple, TranslationResult] = OrderedDict()
        self._cache_size = cache_size
        self._lock = threading.Lock()  # translations run on QThreadPool workers

    def clear_cache(self):
        with self._lock:
            self._cache.clear()

    def translate(self, text: str, src: str | None = None, tgt: str | None = None) -> TranslationResult:
        src = src or config.get("source_lang", "auto")
        tgt = tgt or config.get("target_lang", "vi")
        text_stripped = (text or "").strip()
        if not text_stripped:
            return TranslationResult(text, "", src.upper(), tgt.upper(), True)

        chain = provider_chain()
        key = (tuple(p.id for p in chain), text_stripped, src, tgt)
        with self._lock:
            cached = self._cache.get(key)
            if cached is not None:
                self._cache.move_to_end(key)
                return cached

        errors = []
        for provider in chain:
            try:
                translated, detected = provider.translate(text_stripped, src, tgt)
            except ProviderError as e:
                errors.append(f"{provider.name}: {e}")
                log(f"[Translator] {provider.name} failed: {e}")
                continue
            except Exception as e:  # a provider bug must not break the fallback chain
                errors.append(f"{provider.name}: {e}")
                log(f"[Translator] {provider.name} crashed: {e!r}")
                continue
            result = TranslationResult(
                original=text,
                translated=translated,
                source_lang=(detected or src).upper(),
                target_lang=tgt.upper(),
                success=True,
                provider=provider.id,
            )
            with self._lock:
                self._cache[key] = result
                self._cache.move_to_end(key)
                while len(self._cache) > self._cache_size:
                    self._cache.popitem(last=False)
            return result

        detail = errors[0] if errors else "no provider"
        return TranslationResult(
            original=text,
            translated="",
            source_lang=src.upper(),
            target_lang=tgt.upper(),
            success=False,
            error_message=f"Lỗi dịch thuật: Không thể kết nối máy chủ dịch ({detail})",
        )


# Shared instance (cheap: nothing happens until the first translation)
translator = Translator()
