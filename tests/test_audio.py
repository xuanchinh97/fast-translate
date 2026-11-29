import sys
import time
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.platforms import IS_MACOS
from src.platforms.macos.audio import MacAudioBackend, parse_say_voices

SAY_LISTING = """Albert              en_US    # Hello! My name is Albert.
Samantha            en_US    # Hello! My name is Samantha.
Linh                vi_VN    # Xin chào, tên tôi là Linh.
Eddy (Tiếng Việt)   vi_VN    # Xin chào! Tôi tên là Eddy.
Kyoko               ja_JP    # こんにちは、私の名前はKyokoです。
"""


class TestMacAudioParsing(unittest.TestCase):
    def test_parse_say_voices_first_voice_per_language(self):
        voices = parse_say_voices(SAY_LISTING)
        self.assertEqual(voices["en"], "Albert")
        self.assertEqual(voices["vi"], "Linh")
        self.assertEqual(voices["ja"], "Kyoko")

    def test_voice_name_with_spaces(self):
        voices = parse_say_voices("Eddy (Tiếng Việt)   vi_VN    # Xin chào\n")
        self.assertEqual(voices["vi"], "Eddy (Tiếng Việt)")


@unittest.skipUnless(IS_MACOS, "afplay / say exist only on macOS")
class TestMacAudioInterrupt(unittest.TestCase):
    def test_speak_offline_stops_quickly_when_cancelled(self):
        backend = MacAudioBackend()
        # Warm the `say -v ?` voice listing first (cached after the first call): on a cold
        # CI runner it alone takes ~1s and is not part of the cancel latency we measure.
        backend.voice_for("en")
        deadline = time.time() + 0.3
        t0 = time.time()
        backend.speak_offline("This sentence is long enough to keep speaking for several seconds " * 3,
                              "en", lambda: time.time() < deadline)
        self.assertLess(time.time() - t0, 1.5, "cancel must interrupt `say` promptly")


if __name__ == "__main__":
    unittest.main()
