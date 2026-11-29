"""HTTPS context used by translator / TTS / update checker (offline checks)."""

import os
import unittest
from pathlib import Path
from unittest import mock

from fast_translate.core import net

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class TestSSLContext(unittest.TestCase):
    def setUp(self):
        net.ssl_context.cache_clear()
        self.addCleanup(net.ssl_context.cache_clear)

    def test_uses_certifi_bundle_by_default(self):
        import certifi

        env = {k: v for k, v in os.environ.items() if k not in ("SSL_CERT_FILE", "SSL_CERT_DIR")}
        with (
            mock.patch.dict(os.environ, env, clear=True),
            mock.patch("ssl.create_default_context", wraps=net.ssl.create_default_context) as create,
        ):
            net.ssl_context()
        create.assert_called_once_with(cafile=certifi.where())

    def test_honours_user_ssl_cert_file(self):
        with (
            mock.patch.dict(os.environ, {"SSL_CERT_FILE": "/custom/ca.pem"}),
            mock.patch("ssl.create_default_context") as create,
        ):
            net.ssl_context()
        create.assert_called_once_with()

    def test_trusts_some_ca_certificates(self):
        env = {k: v for k, v in os.environ.items() if k not in ("SSL_CERT_FILE", "SSL_CERT_DIR")}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertGreater(net.ca_certificate_count(), 50)

    def test_all_https_callers_use_the_shared_context(self):
        for rel in (
            "src/fast_translate/core/translator.py",
            "src/fast_translate/core/tts_engine.py",
            "src/fast_translate/core/update_checker.py",
        ):
            source = (PROJECT_ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("urllib.request.urlopen(", source, f"{rel} must use net.urlopen")


if __name__ == "__main__":
    unittest.main()
