"""Interface every translation service implements."""

from abc import ABC, abstractmethod


class ProviderError(Exception):
    """The provider could not translate (network, quota, bad key, unsupported language...)."""


class TranslationProvider(ABC):
    #: stable identifier used in config.json ("translation_provider")
    id: str = ""
    #: human-readable name shown in errors / settings
    name: str = ""
    #: True for services that need a key or a server URL before they can be used
    needs_setup: bool = False

    def is_configured(self) -> bool:
        """False when required settings (API key, server URL) are missing: the provider is skipped."""
        return True

    @abstractmethod
    def translate(self, text: str, src: str, tgt: str) -> tuple[str, str]:
        """
        Translate `text` from `src` ("auto" = detect) to `tgt` (ISO-639-1 such as "vi", "en").
        Returns (translated_text, detected_source_language). Raises ProviderError on failure.
        """
