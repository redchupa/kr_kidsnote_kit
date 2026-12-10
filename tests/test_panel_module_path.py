"""The panel module the HA frontend imports stays off /api."""
from pathlib import Path

CC = Path(__file__).resolve().parent.parent / "custom_components" / "kr_kidsnote_kit"


def test_panel_module_served_from_plain_static_path() -> None:
    panel_py = (CC / "panel.py").read_text(encoding="utf-8")
    assert 'js_url=f"{STATIC_MODULE_URL}/js/panel.js' in panel_py
    const = (CC / "const.py").read_text(encoding="utf-8")
    assert 'STATIC_MODULE_URL = "/kr_kidsnote_kit_panel"' in const
