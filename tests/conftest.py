"""Shared pytest setup: Qt runs headless unless a platform is forced."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
