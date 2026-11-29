<div align="center">

<img src="src/fast_translate/assets/icon.png" alt="FastTranslate" width="96" height="96" />

# FastTranslate

**Instant translation for any app: select text or snip a part of the screen, press a hotkey, read the translation.**
Free and open source, for Windows and macOS.

[![CI](https://github.com/xuanchinh97/fast-translate/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/xuanchinh97/fast-translate/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/xuanchinh97/fast-translate?display_name=tag&sort=semver)](https://github.com/xuanchinh97/fast-translate/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Platforms](https://img.shields.io/badge/platform-Windows%2010%2F11%20%7C%20macOS%2012%2B-lightgrey)

**English** · [Tiếng Việt](README.vi.md)

<img src="docs/images/screen_demo.png" alt="Select text anywhere, press Alt+D, read the translation next to the cursor" width="720" />

</div>

## Why FastTranslate?

- **Free, no account, no ads.** MIT-licensed; download and use it.
- **Works in every app**: browsers, PDF readers, Word, Slack, IDEs, games. If you can select it or see it, you can translate it.
- **Offline OCR** with the engine built into your OS (Windows Media OCR, Apple Vision): screenshots never leave your computer.
- **Stays out of the way**: lives in the tray / menu bar, opens a small popup next to the cursor and closes when you click elsewhere.
- **Same app on Windows and macOS**, with native hotkeys on each.

## Features

| | |
| :--- | :--- |
| **Translate selection** · `Alt+D` / `⌥D` | Select text in any app and press the hotkey: the translation appears next to the cursor. Your clipboard is restored afterwards. |
| **Screen OCR** · `Alt+Shift+D` / `⌥⇧D` | Drag over any part of the screen (images, videos, scanned PDFs, apps that block copying). Multi-pass preprocessing handles dark mode and low-contrast text. |
| **Editable popup** | Fix the recognised text or type new text; it re-translates as you type (`Ctrl+Enter` to translate now). Swap direction (⇄), pick another language pair, pin the window, copy the result. |
| **Read aloud** | Listen to the original or the translation, with the OS voices offline or online speech. |
| **Settings** | Record new hotkeys by pressing them, change the default languages, start at login, update notifications. Changes apply immediately. |

Default direction is *auto-detect → Vietnamese*; quick pairs for English, Vietnamese, Japanese, Korean, Chinese and French.

<table>
  <tr>
    <td align="center"><img src="docs/images/popup_preview.png" alt="Translation popup" width="380" /><br/><sub>Translation popup</sub></td>
    <td align="center"><img src="docs/images/settings_preview.png" alt="Settings" width="300" /><br/><sub>Settings</sub></td>
    <td align="center"><img src="docs/images/tray_menu.png" alt="Tray menu" width="200" /><br/><sub>Tray menu</sub></td>
  </tr>
</table>

## Download

Get the latest version from **[Releases](https://github.com/xuanchinh97/fast-translate/releases/latest)**:

| Your computer | File |
| :--- | :--- |
| Windows 10 / 11 (64-bit) | `FastTranslate-<version>-windows-x64.exe` |
| macOS 12+ on Apple Silicon (M1–M4) | `FastTranslate-<version>-arm64.dmg` |

The installers are not code-signed yet, so Windows SmartScreen and macOS Gatekeeper ask for confirmation the first time.
On macOS, FastTranslate also needs the **Accessibility**, **Input Monitoring** and **Screen Recording** permissions.
Step-by-step guide: **[docs/INSTALL.md](docs/INSTALL.md)** · Problems: **[docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)**

FastTranslate tells you when a new version is available (you can turn this off in Settings).

## Translation services

FastTranslate tries one service and falls back to the free ones if it fails. Choose it in **Settings › Translation service**; the **Test** button checks your key or server before you save.

| `translation_provider` / `translation_fallbacks` | Needs | Notes |
| :--- | :--- | :--- |
| `google_web` *(default)* | nothing | Fast and free, but an unofficial endpoint |
| `mymemory` *(default fallback)* | nothing | Free public API, about 5,000 characters/day |
| `deepl` | `deepl_api_key` | Official API; the free plan includes 500,000 characters/month |
| `libretranslate` | `libretranslate_url` (+ `libretranslate_api_key`) | Open source, can be self-hosted for full privacy |

Advanced: the same settings live in `~/.fast_translate/config.json` (`translation_provider`, `translation_fallbacks`,
`deepl_api_key`, `libretranslate_url`, `libretranslate_api_key`), e.g. to pick a custom fallback order; restart the app
after editing the file. A service that is not set up (no key / URL) is skipped. API keys are stored in plain text there.

## Privacy

There is no account and no telemetry. Text you translate is sent to the translation services above
(by default Google Translate's public web endpoint, with MyMemory as a fallback); online speech uses Google Translate. OCR and offline speech run on your computer.
The update check only asks GitHub for the latest release. Full list: [SECURITY.md](SECURITY.md#what-fasttranslate-sends-over-the-network).

## Known limitations

- The default translation service is an **unofficial** Google Translate web endpoint: free, but it may change or be
  rate-limited. MyMemory is the fallback; DeepL or a self-hosted LibreTranslate can be used instead (see above).
- macOS builds are for **Apple Silicon** only for now.
- Installers are **unsigned** (see Download).

## Run from source

Requires Python 3.10+ (3.12 recommended).

```bash
git clone https://github.com/xuanchinh97/fast-translate.git
cd fast-translate
python -m venv .venv
```

Activate the venv (`source .venv/bin/activate`, or `.venv\Scripts\activate` on Windows), then:

```bash
pip install -e ".[dev]"
```

```bash
python -m fast_translate
```

Or use the helpers: `scripts/macos/setup.sh` + `scripts/macos/run_debug.sh`, `scripts\windows\setup.bat` + `scripts\windows\run_debug.bat`.
Build the installers with `scripts/macos/build.sh` (`.app` + `.dmg`) or `scripts\windows\build.bat` (`.exe`).

Settings live in `~/.fast_translate/config.json`, logs in `~/.fast_translate/app.log`.

## Contributing

Issues and pull requests are welcome, in English or Vietnamese. Start with **[CONTRIBUTING.md](CONTRIBUTING.md)**;
the design is described in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and releases in [docs/RELEASING.md](docs/RELEASING.md).
See the [changelog](CHANGELOG.md) for what's new.

## License

FastTranslate is released under the [MIT License](LICENSE). The installers bundle third-party components
(Qt / PySide6 under LGPL-3.0, and others) listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
FastTranslate is not affiliated with Google, Microsoft or Apple.
