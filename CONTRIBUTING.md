# Contributing to FastTranslate

Thanks for helping! Bug reports, translations of the UI, documentation fixes and code are all welcome.
*Bạn có thể viết issue / pull request bằng tiếng Việt.*

- [Report a bug](https://github.com/xuanchinh97/fast-translate/issues/new?template=bug_report.yml) ·
  [Suggest a feature](https://github.com/xuanchinh97/fast-translate/issues/new?template=feature_request.yml)
- Security problems: please follow [SECURITY.md](SECURITY.md) instead of opening a public issue.
- By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).

## Development setup

Requirements: Python 3.10+ (3.12 recommended) on Windows 10/11 or macOS 12+.
Linux works for development and tests (no global hotkeys / OCR there).

```bash
git clone https://github.com/xuanchinh97/fast-translate.git
cd fast-translate
python -m venv .venv
```

Activate the venv (`source .venv/bin/activate` on macOS/Linux, `.venv\Scripts\activate` on Windows), then:

```bash
pip install -e ".[dev]"
```

```bash
python -m fast_translate
```

`scripts/macos/setup.sh` and `scripts\windows\setup.bat` do the same in one step; `run_debug` shows the log in
the terminal. Logs always go to `~/.fast_translate/app.log` (override with `FASTTRANSLATE_LOG_FILE`).

On macOS, grant **Accessibility**, **Input Monitoring** and **Screen Recording** to your terminal app,
then restart FastTranslate.

## Checks (same as CI)

```bash
ruff check src tests
```

```bash
ruff format src tests
```

```bash
pytest tests/unit
```

`tests/integration` needs the internet and the OS OCR engine; it runs in CI for information only.
`python -m fast_translate --smoke-test` imports and builds every backend and widget without showing UI.

## Project layout

```text
src/fast_translate/
├── app.py            # wires everything together (main)
├── core/             # OS-independent logic: translation, OCR pipeline, TTS, hotkey dispatch, updates
├── ui/               # Qt widgets: popup, settings, tray menu, snipping overlay
└── platforms/        # the ONLY place that knows which OS it runs on
    ├── base.py       # interfaces (ABC) every OS backend implements
    ├── windows/  macos/  fallback.py
tests/unit/  tests/integration/
packaging/            # PyInstaller spec, macOS entitlements
scripts/              # setup / run / build helpers per OS, release notes
```

Architecture details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

### Platform rules

- `core/`, `ui/` and `app.py` never check `sys.platform`; they call `fast_translate.platforms`
  (`get_desktop()`, `get_ocr_backend()`, ...).
- OS-only libraries (`ctypes.windll`, `winreg`, `winocr`, `keyboard`, `Quartz`, `Vision`, `AppKit`, `objc`)
  are imported **inside methods**, and constructors never call OS APIs, so every backend imports on every OS.
  `tests/unit/test_backends.py` checks on all OSes that each backend implements its whole interface.
- Importing a module must have no side effects (no files, no Qt objects); `tests/unit/test_imports.py` checks it.

**Adding an OS-dependent feature:** add the interface to `platforms/base.py` and its name to
`BACKEND_EXPORTS`, implement it in `windows/`, `macos/` and `fallback.py`, export it from each package's
`__init__.py`, add a `get_xxx_backend()` factory in `platforms/__init__.py`, and unit-test the pure logic.

**Lazily imported modules** (via `importlib`) must be listed in `hiddenimports` of
`packaging/fast_translate.spec`; otherwise the CI `--smoke-test` of the packaged app fails.

## Branches and commits

| Branch | Purpose |
| :--- | :--- |
| `main` | released versions only, each tagged `vX.Y.Z` |
| `develop` | integration branch, always green |
| `feature/<name>`, `fix/<name>`, `docs/<name>` | your work, branched from `develop` |

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/):
`feat(ui): add pin button`, `fix(hotkey): ...`, `docs: ...`, `refactor`, `test`, `chore`, `style`, `perf`.

## Pull requests

1. Branch from the latest `develop`; open the PR against `develop`.
2. Keep it focused: one feature or fix per PR.
3. Add or update tests; `ruff` and `pytest tests/unit` must pass (CI runs them on Windows, macOS and Ubuntu,
   and builds the `.exe` and `.dmg`).
4. Update `CHANGELOG.md` (section `[Unreleased]`) and the docs if behaviour changes.
5. Describe how you tested it, especially on the OS you changed (hotkeys, OCR and permissions cannot be tested in CI).

Releases are cut by maintainers, see [docs/RELEASING.md](docs/RELEASING.md).
