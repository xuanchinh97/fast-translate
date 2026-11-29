#!/usr/bin/env bash
# FastTranslate - run in background on macOS (no terminal output)
cd "$(dirname "$0")/../.."  # repo root
nohup ./.venv/bin/python src/main.py >/dev/null 2>&1 &
echo "FastTranslate đang chạy ngầm trên thanh menu (PID $!)."
