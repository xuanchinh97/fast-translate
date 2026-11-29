"""Translation providers and the fallback chain, with the network replaced by fakes."""

import io
import json
import unittest
import urllib.error
from unittest import mock

from fast_translate.config import DEFAULT_CONFIG, Config
from fast_translate.core import translation
from fast_translate.core.translation import ProviderError, TranslationProvider, deepl, google_web, libretranslate
from fast_translate.core.translation import mymemory as mymemory_mod
from fast_translate.core.translator import Translator


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def fake_urlopen(payload, captured=None):
    def _open(req, timeout):
        if captured is not None:
            captured.append(req)
        body = payload if isinstance(payload, str) else json.dumps(payload)
        return FakeResponse(body.encode("utf-8"))

    return _open


def make_config(**values):
    """Settings independent of the developer's own ~/.fast_translate/config.json"""
    cfg = Config()
    cfg.data = {**DEFAULT_CONFIG, **values}
    return cfg


class TestGoogleWeb(unittest.TestCase):
    def test_parse_formats(self):
        self.assertEqual(google_web.parse_response('[["Xin chào", "en"]]', "auto"), ("Xin chào", "en"))
        self.assertEqual(google_web.parse_response('["Xin chào"]', "en"), ("Xin chào", "en"))
        self.assertEqual(google_web.parse_response('"Xin chào"', "en"), ("Xin chào", "en"))
        with self.assertRaises(ProviderError):
            google_web.parse_response("{}", "en")
        with self.assertRaises(ProviderError):
            google_web.parse_response("<html>", "en")

    def test_request_encodes_text(self):
        captured = []
        with mock.patch.object(google_web.net, "urlopen", fake_urlopen('[["ok", "en"]]', captured)):
            google_web.GoogleWebProvider().translate("a & b?", "auto", "vi")
        self.assertIn("q=a+%26+b%3F", captured[0].full_url)
        self.assertIn("tl=vi", captured[0].full_url)


class TestMyMemory(unittest.TestCase):
    def test_parse(self):
        data = {"responseStatus": 200, "responseData": {"translatedText": "Xin chào"}}
        self.assertEqual(mymemory_mod.parse_response(data, "en"), ("Xin chào", "en"))

    def test_quota_error_is_provider_error(self):
        with self.assertRaises(ProviderError):
            mymemory_mod.parse_response({"responseStatus": 429, "responseDetails": "quota"}, "en")


class TestDeepL(unittest.TestCase):
    def test_endpoint_by_key_type(self):
        self.assertEqual(deepl.endpoint_for_key("abc:fx"), deepl.FREE_ENDPOINT)
        self.assertEqual(deepl.endpoint_for_key("abc"), deepl.PRO_ENDPOINT)

    def test_target_variants(self):
        self.assertEqual(deepl.deepl_target("en"), "EN-US")
        self.assertEqual(deepl.deepl_target("vi"), "VI")
        self.assertEqual(deepl.deepl_target("zh-CN"), "ZH-HANS")

    def test_not_configured_without_key(self):
        with mock.patch.object(deepl, "config", make_config(deepl_api_key="")):
            self.assertFalse(deepl.DeepLProvider().is_configured())

    def test_request_and_parse(self):
        captured = []
        payload = {"translations": [{"text": "Xin chào", "detected_source_language": "EN"}]}
        with (
            mock.patch.object(deepl, "config", make_config(deepl_api_key="k:fx")),
            mock.patch.object(deepl.net, "urlopen", fake_urlopen(payload, captured)),
        ):
            self.assertEqual(deepl.DeepLProvider().translate("Hello", "auto", "vi"), ("Xin chào", "en"))
        req = captured[0]
        self.assertEqual(req.full_url, deepl.FREE_ENDPOINT)
        self.assertEqual(req.get_header("Authorization"), "DeepL-Auth-Key k:fx")
        self.assertIn(b"target_lang=VI", req.data)
        self.assertNotIn(b"source_lang", req.data)  # auto-detect

    def test_http_errors_are_explained(self):
        def boom(req, timeout):
            raise urllib.error.HTTPError(req.full_url, 456, "Quota", {}, None)

        with (
            mock.patch.object(deepl, "config", make_config(deepl_api_key="k")),
            mock.patch.object(deepl.net, "urlopen", boom),
        ):
            with self.assertRaisesRegex(ProviderError, "quota"):
                deepl.DeepLProvider().translate("Hello", "en", "vi")


class TestLibreTranslate(unittest.TestCase):
    def test_request_and_parse(self):
        captured = []
        cfg = make_config(libretranslate_url="http://localhost:5000/", libretranslate_api_key="secret")
        payload = {"translatedText": "Xin chào", "detectedLanguage": {"language": "en", "confidence": 90}}
        with (
            mock.patch.object(libretranslate, "config", cfg),
            mock.patch.object(libretranslate.net, "urlopen", fake_urlopen(payload, captured)),
        ):
            self.assertEqual(
                libretranslate.LibreTranslateProvider().translate("Hello", "auto", "vi"), ("Xin chào", "en")
            )
        self.assertEqual(captured[0].full_url, "http://localhost:5000/translate")
        body = json.loads(captured[0].data)
        self.assertEqual(
            (body["q"], body["source"], body["target"], body["api_key"]), ("Hello", "auto", "vi", "secret")
        )

    def test_error_payload(self):
        with self.assertRaises(ProviderError):
            libretranslate.parse_response({"error": "Invalid API key"}, "auto")


class TestProviderChain(unittest.TestCase):
    def ids(self, **cfg):
        return [p.id for p in translation.provider_chain(make_config(**cfg))]

    def test_default_chain(self):
        self.assertEqual(self.ids(), ["google_web", "mymemory"])

    def test_preferred_first_then_fallbacks_without_duplicates(self):
        self.assertEqual(
            self.ids(translation_provider="mymemory", translation_fallbacks=["google_web", "mymemory", "nope"]),
            ["mymemory", "google_web"],
        )

    def test_unconfigured_providers_are_skipped(self):
        with mock.patch.object(deepl, "config", make_config(deepl_api_key="")):
            self.assertEqual(self.ids(translation_provider="deepl", translation_fallbacks=["mymemory"]), ["mymemory"])

    def test_never_empty(self):
        self.assertEqual(self.ids(translation_provider="nope", translation_fallbacks=[]), ["google_web"])


class _Fake(TranslationProvider):
    def __init__(self, pid, result=None, error=None):
        self.id = self.name = pid
        self.result, self.error, self.calls = result, error, 0

    def translate(self, text, src, tgt):
        self.calls += 1
        if self.error:
            raise self.error
        return self.result, "en"


class TestTranslatorFallbackAndCache(unittest.TestCase):
    def run_with(self, chain, text="Hello"):
        with mock.patch("fast_translate.core.translator.provider_chain", return_value=chain):
            return Translator().translate(text, "auto", "vi"), chain

    def test_falls_back_to_next_provider(self):
        result, chain = self.run_with([_Fake("a", error=ProviderError("down")), _Fake("b", result="Xin chào")])
        self.assertTrue(result.success)
        self.assertEqual((result.translated, result.provider, result.source_lang), ("Xin chào", "b", "EN"))

    def test_provider_bug_does_not_break_the_chain(self):
        result, _ = self.run_with([_Fake("a", error=KeyError("bug")), _Fake("b", result="ok")])
        self.assertEqual(result.provider, "b")

    def test_all_fail_reports_first_error(self):
        result, _ = self.run_with([_Fake("a", error=ProviderError("down")), _Fake("b", error=ProviderError("x"))])
        self.assertFalse(result.success)
        self.assertIn("a: down", result.error_message)

    def test_cache_hits_skip_the_network(self):
        provider = _Fake("a", result="Xin chào")
        translator = Translator()
        with mock.patch("fast_translate.core.translator.provider_chain", return_value=[provider]):
            translator.translate("Hello", "auto", "vi")
            translator.translate("  Hello ", "auto", "vi")
        self.assertEqual(provider.calls, 1)

    def test_empty_text_needs_no_provider(self):
        result, chain = self.run_with([_Fake("a", result="x")], text="   ")
        self.assertTrue(result.success)
        self.assertEqual(chain[0].calls, 0)


if __name__ == "__main__":
    unittest.main()
