import unittest

from PIL import Image, ImageDraw, ImageFont

from fast_translate.core.ocr_engine import OCREngine
from fast_translate.platforms import IS_MACOS, IS_WINDOWS


@unittest.skipUnless(IS_WINDOWS or IS_MACOS, "OCR backend only on Windows / macOS")
class TestOCREngine(unittest.TestCase):
    def setUp(self):
        self.ocr = OCREngine()

    def test_ocr_recognition(self):
        # Create a high-contrast test image with clear text
        img = Image.new("RGB", (640, 120), color="white")
        draw = ImageDraw.Draw(img)
        # Scalable default font (Pillow >= 10.1): large glyphs OCR engines read reliably
        draw.text((20, 30), "Artificial Intelligence", fill="black", font=ImageFont.load_default(size=48))

        result = self.ocr.recognize(img)
        print(f"[Test OCR Result]: '{result}'")
        self.assertTrue(len(result) > 0)
        # At least one word should match
        self.assertTrue(
            "artificial" in result.lower() or "intelligence" in result.lower(),
            f"Expected 'Artificial' or 'Intelligence' in '{result}'",
        )

    def test_dark_mode_ocr_recognition(self):
        """Kiểm tra tiền xử lý ảnh nhận diện thành công chữ trên nền tối Dark mode"""
        img = Image.new("RGB", (320, 80), color=(30, 30, 30))
        draw = ImageDraw.Draw(img)
        draw.text((15, 25), "Dark Mode OCR Test", fill=(220, 220, 220))

        result = self.ocr.recognize(img)
        print(f"[Test Dark Mode OCR Result]: '{result}'")
        self.assertTrue(len(result) > 0, "Dark mode text should be recognized successfully")


if __name__ == "__main__":
    unittest.main()
