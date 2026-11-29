"""
Shared pytest setup.

- Qt runs headless unless a platform is forced.
- Tests get a throw-away home folder, so they never read or overwrite the developer's own
  ~/.fast_translate/config.json, logs, TTS cache or LaunchAgent. This must happen before
  fast_translate is imported, because its paths are computed from the home folder.
"""

import os
import tempfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

_TEST_HOME = tempfile.mkdtemp(prefix="fast-translate-test-home-")
os.environ["HOME"] = _TEST_HOME
os.environ["USERPROFILE"] = _TEST_HOME  # Path.home() on Windows
os.environ.pop("FASTTRANSLATE_LOG_FILE", None)
