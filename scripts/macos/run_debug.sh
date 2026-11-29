#!/usr/bin/env bash
# FastTranslate - debug mode on macOS (logs in terminal)
cd "$(dirname "$0")/../.."  # repo root
echo "==================================================="
echo "  FastTranslate - Che do Debug (macOS)"
echo "  Nhan ⌥D  (Option+D)       : Dich van ban boi den"
echo "  Nhan ⌥⇧D (Option+Shift+D) : Chup man hinh dich OCR"
echo "==================================================="
exec ./.venv/bin/python -m fast_translate
