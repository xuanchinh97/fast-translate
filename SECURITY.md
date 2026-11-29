# Security policy

## Supported versions

Only the [latest release](https://github.com/xuanchinh97/fast-translate/releases/latest) receives fixes.

## Reporting a vulnerability

Please **do not open a public issue**. Use GitHub's private reporting instead:
**Security → Report a vulnerability** on this repository
(<https://github.com/xuanchinh97/fast-translate/security/advisories/new>).

Include the version, your OS, what an attacker could do and how to reproduce it. You will get an answer
within 7 days; fixes are released as a new version and credited in the changelog unless you prefer otherwise.

## What FastTranslate sends over the network

FastTranslate has no account and no telemetry. It only contacts:

| When | Host | Data sent |
| :--- | :--- | :--- |
| You translate text (hotkey, OCR, or typing in the popup) | the configured services, by default `clients5.google.com` then `api.mymemory.translated.net`; optionally `api-free.deepl.com` / `api.deepl.com` (DeepL) or your LibreTranslate server | the text being translated, source and target language, and the API key of that service if you set one |
| You press "Read aloud" without an offline voice | `translate.google.com` | the text being read |
| Update check (at start-up and from the tray menu; can be turned off in Settings) | `api.github.com` | nothing but a standard HTTP request |

OCR and offline speech run locally (Windows Media OCR / SAPI, Apple Vision / `say`).
Do not translate confidential text you are not allowed to send to these services.
