# Third-party notices

FastTranslate's own source code is released under the [MIT License](LICENSE).
The packaged applications (`FastTranslate-*.exe`, `FastTranslate-*.dmg`) also contain
the third-party components below, each under its own license.

| Component | Used for | License |
| :--- | :--- | :--- |
| [Qt for Python (PySide6)](https://doc.qt.io/qtforpython-6/) and Qt 6 | UI, tray icon, screenshots, text-to-speech | LGPL-3.0 |
| [Pillow](https://python-pillow.org/) | Image processing for OCR | MIT-CMU (HPND) |
| [pyperclip](https://github.com/asweigart/pyperclip) | Clipboard fallback | BSD-3-Clause |
| [certifi](https://github.com/certifi/python-certifi) | CA certificates for HTTPS | MPL-2.0 |
| [winocr](https://github.com/GitHub30/winocr) *(Windows)* | Windows Media OCR bindings | MIT |
| [keyboard](https://github.com/boppreh/keyboard) *(Windows)* | Low-level hotkey hook | MIT |
| [PyObjC](https://github.com/ronaldoussoren/pyobjc) *(macOS)* | Quartz, Vision, AppKit bindings | MIT |
| [PyInstaller](https://pyinstaller.org/) bootloader | Standalone executables | GPL-2.0 with bootloader exception |

## Qt / PySide6 (LGPL-3.0)

PySide6 and Qt are used unmodified and are shipped as separate shared libraries
(Windows: inside the self-extracting `.exe`; macOS: `FastTranslate.app/Contents/Frameworks`).
As permitted by the LGPL, you may replace them with your own compatible build: the complete
source of FastTranslate and the build recipe (`packaging/`, `scripts/`) are in this repository,
and the Qt / PySide6 sources are available from <https://download.qt.io/> and
<https://code.qt.io/cgit/pyside/pyside-setup.git/>.

## Online services

FastTranslate is not affiliated with Google, MyMemory, Apple or Microsoft. Translation and
online speech use public web endpoints of Google Translate (with MyMemory as a fallback);
these endpoints are not an official API, may change or stop working at any time, and are
subject to their providers' terms. OCR and offline speech use the operating system's own
engines (Windows Media OCR / SAPI, Apple Vision / `say`).
