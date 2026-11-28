# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for FastTranslate (Windows & macOS).

  Windows: scripts/windows/build.bat -> dist/FastTranslate.exe       (single file)
  macOS:   scripts/macos/build.sh     -> dist/FastTranslate.app       (onedir bundle, menu-bar app)

Environment variables (macOS, optional):
  CODESIGN_IDENTITY  "Developer ID Application: Name (TEAMID)"; empty = ad-hoc signature
  TARGET_ARCH        arm64 | x86_64 | universal2; empty = architecture of the Python used
"""
import os
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

IS_MAC = sys.platform == "darwin"
IS_WIN = sys.platform == "win32"

ROOT = Path(SPECPATH).resolve().parent          # repository root (this file lives in packaging/)
SRC = ROOT / "src"
PKG = SRC / "fast_translate"
sys.path.insert(0, str(SRC))                    # read the version without installing
from fast_translate import __version__ as APP_VERSION  # noqa: E402

APP_NAME = "FastTranslate"
BUNDLE_ID = "com.fasttranslate.app"

datas = [
    # keep the package layout so fast_translate.resources finds its files
    (str(PKG / 'assets'), 'fast_translate/assets'),
]
# certifi's cacert.pem: HTTPS verification in the frozen app (see fast_translate/core/net.py)
datas += collect_data_files('certifi')

hiddenimports = [
    'PySide6.QtCore',
    'PySide6.QtGui',
    'PySide6.QtWidgets',
    'PySide6.QtNetwork',
    'PySide6.QtTextToSpeech',
    'pynput',
    'pynput.keyboard',
    'pynput.mouse',
    'PIL',
    'PIL.Image',
    'PIL.ImageOps',
    'PIL.ImageEnhance',
    'pyperclip',
    'certifi',
    'deep_translator',
    'bs4',
    'urllib.request',
    'urllib.parse',
    'ctypes',
]

if IS_WIN:
    hiddenimports += [
        'winocr',
        'winrt',
        'winrt.system',
        'winrt.windows.foundation',
        'winrt.windows.foundation.collections',
        'winrt.windows.globalization',
        'winrt.windows.graphics.imaging',
        'winrt.windows.media.ocr',
        'winrt.windows.storage.streams',
        'pynput.keyboard._win32',
        'pynput.mouse._win32',
        'winreg',
    ]
    try:
        hiddenimports += collect_submodules('winocr')
        hiddenimports += collect_submodules('winrt')
    except Exception:
        pass

if IS_MAC:
    # PyObjC frameworks are imported lazily inside backend methods
    hiddenimports += [
        'objc',
        'AppKit',
        'Foundation',
        'Quartz',
        'Vision',
        'pynput.keyboard._darwin',
        'pynput.mouse._darwin',
        'plistlib',
    ]

# Platform backends are loaded with importlib at runtime: list them explicitly
hiddenimports += collect_submodules('fast_translate.platforms')

a = Analysis(
    [str(PKG / '__main__.py')],
    pathex=[str(SRC)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'numpy', 'scipy', 'unittest'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data)

if not IS_MAC:
    # ---------------- Windows: single-file .exe (unchanged) ----------------
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name=APP_NAME,
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=str(PKG / 'assets' / 'icon.ico'),
    )
else:
    # ---------------- macOS: onedir + .app bundle ----------------
    def _make_icns() -> str:
        """Generate build/icon.icns from fast_translate/assets/icon.png (Pillow writes ICNS on any OS)"""
        from PIL import Image
        out = ROOT / "build" / "icon.icns"
        out.parent.mkdir(parents=True, exist_ok=True)
        img = Image.open(PKG / "assets" / "icon.png").convert("RGBA")
        img.save(out, format="ICNS")  # Pillow writes the standard 16..1024 px set
        return str(out)

    codesign_identity = os.environ.get("CODESIGN_IDENTITY") or None
    entitlements = str(ROOT / "packaging" / "macos" / "entitlements.plist")

    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name=APP_NAME,
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,                       # UPX breaks code signatures on macOS
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=os.environ.get("TARGET_ARCH") or None,
        codesign_identity=codesign_identity,
        entitlements_file=entitlements if codesign_identity else None,
    )

    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=False,
        upx_exclude=[],
        name=APP_NAME,
    )

    app = BUNDLE(
        coll,
        name=f"{APP_NAME}.app",
        icon=_make_icns(),
        bundle_identifier=BUNDLE_ID,
        version=APP_VERSION,
        info_plist={
            "CFBundleName": APP_NAME,
            "CFBundleDisplayName": APP_NAME,
            "CFBundleShortVersionString": APP_VERSION,
            "CFBundleVersion": APP_VERSION,
            "LSMinimumSystemVersion": "12.0",
            # Menu-bar (agent) app: no Dock icon, no app-switcher entry
            "LSUIElement": True,
            "NSHighResolutionCapable": True,
            "NSRequiresAquaSystemAppearance": False,
            "NSHumanReadableCopyright": "FastTranslate",
        },
    )
