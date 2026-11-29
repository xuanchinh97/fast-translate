"""Apple Vision text recognition (VNRecognizeTextRequest): offline, uses the Neural Engine on Apple Silicon."""

import io

from PIL import Image

from fast_translate.platforms.base import OCRBackend


class MacOCRBackend(OCRBackend):
    PREFERRED_LANGS = [
        "en-US",
        "vi-VN",
        "fr-FR",
        "de-DE",
        "es-ES",
        "it-IT",
        "pt-BR",
        "zh-Hans",
        "zh-Hant",
        "ja-JP",
        "ko-KR",
        "ru-RU",
    ]
    # Vision only accepts a few script families together in one request
    CJK_PREFIXES = ("zh", "ja", "ko")

    def __init__(self, default_lang: str = "en"):
        self.default_lang = default_lang
        self._supported: list[str] | None = None

    @property
    def supported_langs(self) -> list[str]:
        if self._supported is None:
            self._supported = self._discover_languages()
        return self._supported

    def _discover_languages(self) -> list[str]:
        try:
            import Vision

            request = Vision.VNRecognizeTextRequest.alloc().init()
            request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
            result = request.supportedRecognitionLanguagesAndReturnError_(None)
            available = result[0] if isinstance(result, tuple) else result
            available = [str(x) for x in (available or [])]
            return [tag for tag in self.PREFERRED_LANGS if tag in available] or available or ["en-US"]
        except Exception as e:
            print(f"[OCR] Vision language discovery failed: {e}")
            return ["en-US"]

    def languages_for_request(self, lang: str | None) -> list[str]:
        langs = list(self.supported_langs)
        if lang:
            match = [tag for tag in langs if tag.lower().startswith(lang.lower())]
            if match:
                langs = match + [tag for tag in langs if tag not in match]
        # Keep Latin languages together (default); CJK only if explicitly first
        if langs and not langs[0].startswith(self.CJK_PREFIXES):
            langs = [tag for tag in langs if not tag.startswith(self.CJK_PREFIXES)]
        return langs or ["en-US"]

    def recognize_lines(self, image: Image.Image, lang: str | None = None) -> list[str]:
        import Vision
        from Foundation import NSData

        img = image.convert("RGB")
        # Vision struggles with very small glyphs: upscale tiny crops
        if img.height < 64 or img.width < 64:
            scale = max(2, int(64 / max(1, min(img.width, img.height))) + 1)
            img = img.resize((img.width * scale, img.height * scale), Image.LANCZOS)

        buf = io.BytesIO()
        img.save(buf, format="PNG")
        png = buf.getvalue()
        ns_data = NSData.dataWithBytes_length_(png, len(png))

        request = Vision.VNRecognizeTextRequest.alloc().init()
        request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
        request.setUsesLanguageCorrection_(True)
        request.setRecognitionLanguages_(self.languages_for_request(lang or self.default_lang))

        handler = Vision.VNImageRequestHandler.alloc().initWithData_options_(ns_data, None)
        ok = handler.performRequests_error_([request], None)
        if isinstance(ok, tuple) and not ok[0]:
            raise RuntimeError(f"Vision request failed: {ok[1]}")

        items = []
        for obs in request.results() or []:
            candidates = obs.topCandidates_(1)
            if not candidates:
                continue
            box = obs.boundingBox()  # normalized, origin bottom-left
            items.append((-(box.origin.y + box.size.height), box.origin.x, str(candidates[0].string())))
        # Reading order: top -> bottom, then left -> right
        items.sort(key=lambda t: (round(t[0], 2), t[1]))
        return [t[2] for t in items]
