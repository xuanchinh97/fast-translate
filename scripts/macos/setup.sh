#!/usr/bin/env bash
# FastTranslate - macOS setup: create .venv and install dependencies
set -euo pipefail
cd "$(dirname "$0")/../.."  # repo root

PYTHON_BIN="${PYTHON_BIN:-python3}"
if [ ! -d ".venv" ]; then
  echo "==> Creating virtual environment (.venv) with $PYTHON_BIN"
  "$PYTHON_BIN" -m venv .venv
fi

echo "==> Installing dependencies"
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements.txt

cat <<MSG

✅ Cài đặt xong!

Bước tiếp theo – cấp quyền cho ứng dụng (System Settings › Privacy & Security):
  • Accessibility      : bắt phím tắt ⌥D / ⌥⇧D và giả lập ⌘C
  • Input Monitoring   : bắt phím tắt toàn cục
  • Screen Recording   : chụp màn hình cho OCR
Thêm Terminal (khi chạy scripts/macos/run.sh) hoặc file:
  $(cd .venv/bin && pwd -P)/python
rồi chạy lại:  scripts/macos/run.sh
MSG
