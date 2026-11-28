"""
Print the release notes for one version: its CHANGELOG.md section plus install instructions.

    python scripts/release_notes.py 1.7.0
Exits with an error if CHANGELOG.md has no "## [1.7.0]" section.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/xuanchinh97/fast-translate"

INSTALL = """
---

## Tải về

| Hệ điều hành | File |
| :--- | :--- |
| Windows 10/11 (64-bit) | `FastTranslate-{v}-windows-x64.exe` |
| macOS 12+ (Apple Silicon M1/M2/M3/M4) | `FastTranslate-{v}-arm64.dmg` |

Hướng dẫn cài đặt chi tiết: {repo}/blob/main/docs/INSTALL.md

- **Windows:** chạy file `.exe`. Nếu Windows SmartScreen hiện cảnh báo, bấm *More info › Run anyway*.
- **macOS:** mở `.dmg`, kéo FastTranslate vào Applications. Lần đầu mở, macOS sẽ chặn vì app chưa được ký: vào *System Settings › Privacy & Security* bấm *Open Anyway*, rồi cấp quyền Accessibility, Input Monitoring, Screen Recording cho FastTranslate.
"""


def changelog_section(version: str, text: str) -> str:
    match = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", text, re.S | re.M)
    if not match:
        raise SystemExit(f"CHANGELOG.md has no section for version {version}")
    return match.group(1).strip().rstrip("-").strip()


def main() -> None:
    version = sys.argv[1].lstrip("v")
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    print(changelog_section(version, text))
    print(INSTALL.format(v=version, repo=REPO_URL))


if __name__ == "__main__":
    main()
