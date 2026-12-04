"""const.APP_VERSION must match manifest.json so the panel cache-buster and
diagnostics report the version that is actually installed."""
from __future__ import annotations

import json
from pathlib import Path
import re

CC = Path(__file__).resolve().parent.parent / "custom_components" / "kr_kidsnote_kit"


def test_app_version_matches_manifest() -> None:
    manifest = json.loads((CC / "manifest.json").read_text(encoding="utf-8"))
    const = (CC / "const.py").read_text(encoding="utf-8")
    match = re.search(r'^APP_VERSION = "([^"]+)"', const, re.M)
    assert match, "APP_VERSION missing from const.py"
    assert match.group(1) == manifest["version"]
