"""
Offline OCR (OS-independent facade): image loading, preprocessing, multi-pass selection and
line unwrapping here; recognition itself is delegated to the platform OCRBackend
(Windows Media OCR / Apple Vision).
"""

import io

from PIL import Image, ImageEnhance, ImageOps

from fast_translate.platforms import get_ocr_backend
from fast_translate.platforms.base import OCRBackend


def preprocess_image(img: Image.Image) -> Image.Image:
    """
    Tiền xử lý ảnh giúp tăng độ chính xác của OCR:
    1. Tự động phóng to nếu vùng chọn quá nhỏ (Upscale bằng LANCZOS).
    2. Chuyển sang ảnh đa cấp xám (Grayscale).
    3. Cân bằng độ tương phản tự động (Auto-contrast).
    4. Tăng cường độ tương phản nhẹ tách chữ rõ ràng khỏi nền mờ / gradient.
    """
    w, h = img.size
    if w < 400 or h < 120:
        scale = max(1.5, min(2.5, 600.0 / max(w, 1)))
        img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)

    gray = img.convert("L")
    try:
        enhanced = ImageOps.autocontrast(gray)
    except Exception:
        enhanced = gray
    try:
        enhanced = ImageEnhance.Contrast(enhanced).enhance(1.2)
    except Exception:
        pass
    return enhanced.convert("RGBA")


def unwrap_lines(lines: list[str]) -> str:
    """
    Unwraps broken lines from OCR into fluent natural paragraphs.
    Avoids sending fragmented lines to translation engine.
    """
    if not lines:
        return ""

    cleaned_blocks = []
    punctuation_ends = (".", "!", "?", ":", ";", '"', "”", "…")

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


def load_image(image_input) -> Image.Image:
    if isinstance(image_input, str):
        return Image.open(image_input)
    if isinstance(image_input, bytes):
        return Image.open(io.BytesIO(image_input))
    if isinstance(image_input, Image.Image):
        return image_input
    raise ValueError(f"Unsupported image type: {type(image_input)}")


class OCREngine:
    def __init__(self, backend: OCRBackend = None):
        self._backend = backend

    @property
    def backend(self) -> OCRBackend:
        """The platform OCR backend, created on first use (not at import)"""
        if self._backend is None:
            self._backend = get_ocr_backend()
        return self._backend

    @property
    def supported_langs(self) -> list[str]:
        try:
            return self.backend.supported_langs
        except Exception:
            return []

    def _recognize_single(self, img: Image.Image, lang: str | None) -> str:
        try:
            return unwrap_lines(self.backend.recognize_lines(img, lang)).strip()
        except Exception as e:
            print(f"[OCR] Recognition pass failed: {e}")
            return ""

    def recognize(self, image_input, lang: str | None = None) -> str:
        """
        Nhận diện văn bản đa tầng với tiền xử lý ảnh tự động:
        1. Lượt 1: Ảnh gốc nguyên bản.
        2. Lượt 2: Ảnh tiền xử lý (tăng tương phản, upscale, grayscale).
        3. Lượt 3: Ảnh đảo màu (nền tối chữ sáng).
        Chọn kết quả đầy đủ nhất.
        """
        img = load_image(image_input)
        passes = [
            lambda: img if img.mode == "RGBA" else img.convert("RGBA"),
            lambda: preprocess_image(img),
            lambda: ImageOps.invert(img.convert("L")).convert("RGBA"),
        ]
        candidates: list[str] = []
        for make_image in passes:
            try:
                text = self._recognize_single(make_image(), lang)
            except Exception as e:
                print(f"[OCR] Pass error: {e}")
                text = ""
            if text:
                candidates.append(text)
        if not candidates:
            return ""
        return max(candidates, key=lambda s: len(s.strip()))


# Singleton instance
ocr_engine = OCREngine()
