#!/usr/bin/env bash
# FastTranslate - đóng gói ứng dụng macOS: dist/FastTranslate.app (+ .dmg)
#
# Biến môi trường (tùy chọn):
#   CODESIGN_IDENTITY   "Developer ID Application: Tên (TEAMID)" -> ký thật + hardened runtime.
#                       Bỏ trống -> ký ad-hoc (chạy được trên máy này; máy khác sẽ bị Gatekeeper chặn).
#   NOTARY_PROFILE      Tên keychain profile của `xcrun notarytool store-credentials`
#                       -> notarize + staple .dmg (cần CODESIGN_IDENTITY).
#   TARGET_ARCH         arm64 | x86_64 | universal2 (mặc định: kiến trúc của Python đang dùng)
#   SKIP_DMG=1          Không tạo .dmg
set -euo pipefail
cd "$(dirname "$0")/../.."  # repo root

APP_NAME="FastTranslate"
APP_PATH="dist/${APP_NAME}.app"
PYTHON="${PYTHON:-./.venv/bin/python}"

if [ "$(uname -s)" != "Darwin" ]; then
  echo "❌ Script này chỉ chạy trên macOS." >&2
  exit 1
fi
if [ ! -x "$PYTHON" ]; then
  echo "❌ Không tìm thấy $PYTHON. Chạy scripts/macos/setup.sh trước (hoặc đặt PYTHON=...)." >&2
  exit 1
fi

echo "==> [1/5] Cài FastTranslate + PyInstaller vào môi trường build"
"$PYTHON" -m pip install -q -e ".[build]"
VERSION="$("$PYTHON" -c 'from fast_translate import __version__; print(__version__)')"
echo "==> FastTranslate ${VERSION} ($(uname -m)), Python: $("$PYTHON" -c 'import sys; print(sys.version.split()[0])')"


echo "==> [2/5] Build ${APP_PATH}"
rm -rf "build/${APP_NAME}" "$APP_PATH" "dist/${APP_NAME}"
"$PYTHON" -m PyInstaller packaging/fast_translate.spec --clean --noconfirm

echo "==> [3/5] Ký ứng dụng"
if [ -n "${CODESIGN_IDENTITY:-}" ]; then
  codesign --force --deep --options runtime --timestamp \
    --entitlements packaging/macos/entitlements.plist \
    --sign "$CODESIGN_IDENTITY" "$APP_PATH"
else
  # Ad-hoc: macOS gắn quyền (Accessibility...) theo chữ ký -> mỗi lần build lại phải cấp quyền lại
  codesign --force --deep --sign - "$APP_PATH"
fi
codesign --verify --deep --strict "$APP_PATH"
echo "    Chữ ký: $(codesign -dv "$APP_PATH" 2>&1 | grep -E '^(Authority|Signature)=' | head -1 || true)"

echo "==> [4/5] Kiểm tra bản build (--smoke-test)"
QT_QPA_PLATFORM=offscreen FASTTRANSLATE_SMOKE_REPORT="$PWD/build/smoke-test.json" \
  "${APP_PATH}/Contents/MacOS/${APP_NAME}" --smoke-test >/dev/null
"$PYTHON" -c 'import json,sys; d=json.load(open("build/smoke-test.json")); print("    ok =", d["ok"], {k: v["ok"] for k, v in d["checks"].items()}); sys.exit(0 if d["ok"] else 1)'

if [ "${SKIP_DMG:-0}" = "1" ]; then
  echo "==> [5/5] Bỏ qua tạo .dmg"
else
  DMG="dist/${APP_NAME}-${VERSION}-$(uname -m).dmg"
  echo "==> [5/5] Tạo ${DMG}"
  STAGE="build/dmg"
  rm -rf "$STAGE" "$DMG"
  mkdir -p "$STAGE"
  cp -R "$APP_PATH" "$STAGE/"
  ln -s /Applications "$STAGE/Applications"
  hdiutil create -quiet -volname "$APP_NAME" -srcfolder "$STAGE" -ov -format UDZO "$DMG"
  if [ -n "${CODESIGN_IDENTITY:-}" ]; then
    codesign --force --sign "$CODESIGN_IDENTITY" "$DMG"
    if [ -n "${NOTARY_PROFILE:-}" ]; then
      echo "    Notarize (có thể mất vài phút)..."
      xcrun notarytool submit "$DMG" --keychain-profile "$NOTARY_PROFILE" --wait
      xcrun stapler staple "$DMG"
    fi
  fi
  echo "    ${DMG}"
fi

cat <<MSG

✅ Build xong: ${APP_PATH}

Cài đặt: kéo FastTranslate.app vào thư mục Applications rồi mở.
Lần đầu chạy, cấp quyền cho "FastTranslate" (không cần cấp cho Terminal nữa):
  System Settings › Privacy & Security › Accessibility, Input Monitoring, Screen Recording
MSG
if [ -z "${CODESIGN_IDENTITY:-}" ]; then
  cat <<MSG
⚠️  Bản ký ad-hoc: mỗi lần build lại, macOS coi là app mới -> gỡ FastTranslate khỏi danh sách
   quyền rồi cấp lại. Gửi sang máy khác: chuột phải › Open (hoặc xattr -dr com.apple.quarantine).
MSG
fi
