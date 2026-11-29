## What and why

<!-- What does this change and why? Link the issue: "Fixes #123". -->

## How was it tested?

<!-- Unit tests, and manual testing on the OS you changed: hotkeys, OCR, permissions and the packaged
     app cannot be fully tested in CI. -->

- [ ] Windows
- [ ] macOS
- [ ] Unit tests added / updated

## Checklist

- [ ] Branch is based on `develop` and this PR targets `develop`
- [ ] `ruff check src tests` and `ruff format --check src tests` pass
- [ ] `pytest tests/unit` passes
- [ ] `CHANGELOG.md` (`[Unreleased]`) and docs updated if behaviour changed
- [ ] No OS-specific code outside `src/fast_translate/platforms/`
