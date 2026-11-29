"""
HTTPS helper shared by the translator, online TTS and the update checker.

A frozen macOS build (PyInstaller + python.org Python) looks for CA certificates at
a path that only exists on the build machine, so every HTTPS request would fail with
CERTIFICATE_VERIFY_FAILED on users' Macs. We therefore verify against certifi's
bundled CA file, unless the user points SSL_CERT_FILE / SSL_CERT_DIR somewhere
(e.g. a corporate proxy CA), in which case OpenSSL's defaults are honoured.
"""

import os
import ssl
import urllib.request
from functools import lru_cache


@lru_cache(maxsize=1)
def ssl_context() -> ssl.SSLContext:
    if os.environ.get("SSL_CERT_FILE") or os.environ.get("SSL_CERT_DIR"):
        return ssl.create_default_context()
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def urlopen(req, timeout: float):
    """urllib.request.urlopen with certificate verification that also works in frozen builds"""
    return urllib.request.urlopen(req, timeout=timeout, context=ssl_context())


def ca_certificate_count() -> int:
    """Number of CA certificates the HTTPS context trusts (0 = every request would fail)"""
    return ssl_context().cert_store_stats().get("x509_ca", 0)
