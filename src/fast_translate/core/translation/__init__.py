"""
Pluggable translation services.

    translation_provider   = "google_web"        # tried first
    translation_fallbacks  = ["mymemory"]        # then these, in order

Providers that are not configured yet (DeepL without a key, LibreTranslate without a URL)
are skipped. Add a service by subclassing TranslationProvider and registering it in PROVIDERS.
"""

from fast_translate.config import config
from fast_translate.core.translation.base import ProviderError, TranslationProvider
from fast_translate.core.translation.deepl import DeepLProvider
from fast_translate.core.translation.google_web import GoogleWebProvider
from fast_translate.core.translation.libretranslate import LibreTranslateProvider
from fast_translate.core.translation.mymemory import MyMemoryProvider

PROVIDERS: dict[str, type[TranslationProvider]] = {
    cls.id: cls for cls in (GoogleWebProvider, MyMemoryProvider, DeepLProvider, LibreTranslateProvider)
}

DEFAULT_PROVIDER = "google_web"
DEFAULT_FALLBACKS = ("mymemory",)


def provider_chain(cfg=config) -> list[TranslationProvider]:
    """Configured providers in the order they should be tried (no duplicates, unknown ids ignored)."""
    order = [cfg.get("translation_provider") or DEFAULT_PROVIDER]
    fallbacks = cfg.get("translation_fallbacks")
    order += list(DEFAULT_FALLBACKS if fallbacks is None else fallbacks)
    chain, seen = [], set()
    for provider_id in order:
        cls = PROVIDERS.get(provider_id)
        if cls is None or provider_id in seen:
            continue
        seen.add(provider_id)
        provider = cls()
        if provider.is_configured():
            chain.append(provider)
    if not chain:  # misconfiguration must not leave the app without any translator
        chain.append(GoogleWebProvider())
    return chain


__all__ = [
    "DEFAULT_FALLBACKS",
    "DEFAULT_PROVIDER",
    "PROVIDERS",
    "ProviderError",
    "TranslationProvider",
    "provider_chain",
]
