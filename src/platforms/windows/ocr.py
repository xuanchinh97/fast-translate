"""Windows Media OCR (WinRT) through `winocr`: offline, built into Windows 10/11."""
from typing import List, Optional

from PIL import Image

from src.platforms.base import OCRBackend


class WindowsOCRBackend(OCRBackend):
    CANDIDATE_LANGS = ["en-US", "en", "vi-VN", "vi", "zh-CN", "ja-JP", "ko-KR", "fr-FR", "de-DE"]

    def __init__(self, default_lang: str = "en"):
        self.default_lang = default_lang
        self._supported: Optional[List[str]] = None

    @property
    def supported_langs(self) -> List[str]:
        if self._supported is None:
            self._supported = self._discover_languages()
        return self._supported

    def _discover_languages(self) -> List[str]:
        """Discover available language recognizers on this Windows machine"""
        import winocr
        langs = []
        for tag in self.CANDIDATE_LANGS:
            try:
                if winocr.OcrEngine.is_language_supported(winocr.Language(tag)):
                    langs.append(tag)
            except Exception:
                pass
        if not langs:
            try:
                engine = winocr.OcrEngine.try_create_from_user_profile_languages()
                if engine and engine.recognizer_language:
                    langs.append(engine.recognizer_language.language_tag)
            except Exception:
                pass
        return langs

    def recognize_lines(self, image: Image.Image, lang: Optional[str] = None) -> List[str]:
        import winocr
        img = image if image.mode == "RGBA" else image.convert("RGBA")

        target_lang = lang or self.default_lang
        if target_lang not in self.supported_langs and self.supported_langs:
            target_lang = self.supported_langs[0]

        try:
            # Direct WinRT call without asyncio loop / reflection overhead
            ocr_result = winocr.recognize_bytes(img.tobytes(), img.width, img.height, target_lang).get()
            if hasattr(ocr_result, "lines") and ocr_result.lines:
                return [l.text for l in ocr_result.lines if l.text]
            return getattr(ocr_result, "text", "").splitlines()
        except Exception as e:
            print(f"[OCR] Fast recognize failed: {e}, attempting fallback...")
            fallback_res = winocr.recognize_pil_sync(img, target_lang)
            return fallback_res.get("text", "").splitlines()
