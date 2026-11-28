"""
Offline OCR engine (cross-platform).

- Windows: Windows Media OCR (WinRT) through `winocr`
- macOS:   Apple Vision framework (VNRecognizeTextRequest) through PyObjC
"""
import io
from typing import Optional, List
from PIL import Image
from src.core.platform_utils import IS_WINDOWS, IS_MACOS


def unwrap_lines(lines: List[str]) -> str:
    """
    Unwraps broken lines from OCR into fluent natural paragraphs.
    Avoids sending fragmented lines to translation engine.
    """
    if not lines:
        return ""

    cleaned_blocks = []
    punctuation_ends = ('.', '!', '?', ':', ';', '"', '”', '…')

    for raw in lines:
        line = raw.strip()
        if not line:
            continue

        if cleaned_blocks and not cleaned_blocks[-1].endswith(punctuation_ends):
            # Previous line didn't end with sentence-ending punctuation -> join with space
            cleaned_blocks[-1] += " " + line
        else:
            cleaned_blocks.append(line)

    return "\n".join(cleaned_blocks)


def _load_image(image_input) -> Image.Image:
    if isinstance(image_input, str):
        return Image.open(image_input)
    if isinstance(image_input, bytes):
        return Image.open(io.BytesIO(image_input))
    if isinstance(image_input, Image.Image):
        return image_input
    raise ValueError(f"Unsupported image type: {type(image_input)}")


class _BaseOCREngine:
    def __init__(self, default_lang: str = "en"):
        self.default_lang = default_lang
        self.supported_langs: List[str] = []
        self._init_languages()

    def _init_languages(self):
        pass

    def recognize(self, image_input, lang: Optional[str] = None) -> str:
        return ""


class WindowsOCREngine(_BaseOCREngine):
    def _init_languages(self):
        """Discover available language recognizers on this Windows machine"""
        import winocr
        candidates = ["en-US", "en", "vi-VN", "vi", "zh-CN", "ja-JP", "ko-KR", "fr-FR", "de-DE"]
        for tag in candidates:
            try:
                if winocr.OcrEngine.is_language_supported(winocr.Language(tag)):
                    self.supported_langs.append(tag)
            except Exception:
                pass

        if not self.supported_langs:
            try:
                engine = winocr.OcrEngine.try_create_from_user_profile_languages()
                if engine and engine.recognizer_language:
                    self.supported_langs.append(engine.recognizer_language.language_tag)
            except Exception:
                pass

    def recognize(self, image_input, lang: Optional[str] = None) -> str:
        """Fast direct OCR recognition using Windows Media OCR WinRT operation."""
        import winocr
        img = _load_image(image_input)
        if img.mode != "RGBA":
            img = img.convert("RGBA")

        target_lang = lang or self.default_lang
        if target_lang not in self.supported_langs and self.supported_langs:
            target_lang = self.supported_langs[0]

        try:
            # Direct WinRT call without asyncio loop / reflection overhead
            async_op = winocr.recognize_bytes(img.tobytes(), img.width, img.height, target_lang)
            ocr_result = async_op.get()

            if hasattr(ocr_result, "lines") and ocr_result.lines:
                raw_lines = [l.text for l in ocr_result.lines if l.text]
                result_text = unwrap_lines(raw_lines)
            else:
                result_text = getattr(ocr_result, "text", "")

            return result_text.strip()
        except Exception as e:
            print(f"[OCR] Fast recognize failed: {e}, attempting fallback...")
            try:
                fallback_res = winocr.recognize_pil_sync(img, target_lang)
                return fallback_res.get("text", "").strip()
            except Exception as e2:
                print(f"[OCR] Fallback failed: {e2}")
                return ""


class MacOCREngine(_BaseOCREngine):
    """Apple Vision text recognition: offline, uses the Neural Engine on Apple Silicon."""

    PREFERRED_LANGS = ["en-US", "vi-VN", "fr-FR", "de-DE", "es-ES", "it-IT", "pt-BR",
                       "zh-Hans", "zh-Hant", "ja-JP", "ko-KR", "ru-RU"]
    # Vision only accepts a few script families together in one request
    _CJK_PREFIXES = ("zh", "ja", "ko")

    def _init_languages(self):
        try:
            import Vision
            request = Vision.VNRecognizeTextRequest.alloc().init()
            request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
            result = request.supportedRecognitionLanguagesAndReturnError_(None)
            available = result[0] if isinstance(result, tuple) else result
            available = [str(x) for x in (available or [])]
            self.supported_langs = [l for l in self.PREFERRED_LANGS if l in available] or available
        except Exception as e:
            print(f"[OCR] Vision language discovery failed: {e}")
            self.supported_langs = ["en-US"]

    def _languages_for_request(self, lang: Optional[str]) -> List[str]:
        langs = list(self.supported_langs)
        if lang:
            match = [l for l in langs if l.lower().startswith(lang.lower())]
            if match:
                langs = match + [l for l in langs if l not in match]
        # Keep Latin languages together (default); CJK only if explicitly first
        if langs and not langs[0].startswith(self._CJK_PREFIXES):
            langs = [l for l in langs if not l.startswith(self._CJK_PREFIXES)]
        return langs or ["en-US"]

    def recognize(self, image_input, lang: Optional[str] = None) -> str:
        try:
            import Vision
            from Foundation import NSData
        except Exception as e:
            print(f"[OCR] Apple Vision unavailable: {e}")
            return ""

        img = _load_image(image_input).convert("RGB")
        # Vision struggles with very small glyphs: upscale tiny crops
        if img.height < 64 or img.width < 64:
            scale = max(2, int(64 / max(1, min(img.width, img.height))) + 1)
            img = img.resize((img.width * scale, img.height * scale), Image.LANCZOS)

        buf = io.BytesIO()
        img.save(buf, format="PNG")
        png = buf.getvalue()
        ns_data = NSData.dataWithBytes_length_(png, len(png))

        try:
            request = Vision.VNRecognizeTextRequest.alloc().init()
            request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
            request.setUsesLanguageCorrection_(True)
            request.setRecognitionLanguages_(self._languages_for_request(lang or self.default_lang))

            handler = Vision.VNImageRequestHandler.alloc().initWithData_options_(ns_data, None)
            ok = handler.performRequests_error_([request], None)
            if isinstance(ok, tuple):
                ok, err = ok[0], ok[1]
                if not ok:
                    print(f"[OCR] Vision request failed: {err}")
                    return ""

            observations = request.results() or []
            items = []
            for obs in observations:
                candidates = obs.topCandidates_(1)
                if not candidates:
                    continue
                box = obs.boundingBox()  # normalized, origin bottom-left
                items.append((-(box.origin.y + box.size.height), box.origin.x, str(candidates[0].string())))
            # Reading order: top -> bottom, then left -> right
            items.sort(key=lambda t: (round(t[0], 2), t[1]))
            return unwrap_lines([t[2] for t in items]).strip()
        except Exception as e:
            print(f"[OCR] Vision recognize failed: {e}")
            return ""


if IS_WINDOWS:
    OCREngine = WindowsOCREngine
elif IS_MACOS:
    OCREngine = MacOCREngine
else:
    OCREngine = _BaseOCREngine


# Singleton instance
ocr_engine = OCREngine()
