"""Bundled resource files (icons...) that ship inside the package: works from a source
checkout, a pip install and a PyInstaller build (which keeps the package layout)."""

from pathlib import Path

ASSETS_DIR = Path(__file__).resolve().parent / "assets"


def asset_path(name: str) -> Path:
    return ASSETS_DIR / name
