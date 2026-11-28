#!/usr/bin/env bash
# FastTranslate - run in background on macOS (no terminal output)
cd "$(dirname "$0")/../.."  # repo root
nohup ./.venv/bin/python -m fast_translate >/dev/null 2>&1 &
echo "FastTranslate đang chạy ngầm trên thanh menu (PID $!)."
