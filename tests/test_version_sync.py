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


def test_panel_iframe_is_outside_service_worker_fallback() -> None:
    """The HA service worker serves its app shell for navigations outside
    /api, /static, /auth, /local ...; the iframe must stay under /api/ or a
    slow/404 load shows HA's login page inside the panel."""
    const = (CC / "const.py").read_text(encoding="utf-8")
    assert 'STATIC_PANEL_URL = f"{API_PREFIX}/panel"' in const
    panel_js = (CC / "frontend" / "js" / "panel.js").read_text(encoding="utf-8")
    match = re.search(r"iframe\.src = '([^'?]+)", panel_js)
    assert match and match.group(1) == "/api/kr_kidsnote_kit/panel/index.html"


def test_panel_host_fills_viewport() -> None:
    """height:100% collapses inside ha-panel-custom (150px iframe)."""
    panel_js = (CC / "frontend" / "js" / "panel.js").read_text(encoding="utf-8")
    assert "height:100vh" in panel_js
