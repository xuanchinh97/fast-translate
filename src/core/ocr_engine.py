"""
Offline OCR (OS-independent facade): image loading + line unwrapping here,
recognition delegated to the platform OCRBackend (Windows Media OCR / Apple Vision).
"""
import io
from typing import List, Optional

from PIL import Image

from src.platforms import get_ocr_backend
from src.platforms.base import OCRBackend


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
        self.backend = backend or get_ocr_backend()

    @property
    def supported_langs(self) -> List[str]:
        try:
            return self.backend.supported_langs
        except Exception:
            return []

    def recognize(self, image_input, lang: Optional[str] = None) -> str:
        img = load_image(image_input)
        try:
            return unwrap_lines(self.backend.recognize_lines(img, lang)).strip()
        except Exception as e:
            print(f"[OCR] Recognition failed: {e}")
            return ""


# Singleton instance
ocr_engine = OCREngine()
