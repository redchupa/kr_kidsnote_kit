"""Custom sidebar panel registration for KR Kidsnote Kit (zero external CDN).

The panel files ship as static files in frontend/; nothing is written into
the integration folder at runtime.
"""
from __future__ import annotations

import os

from homeassistant.components.frontend import async_remove_panel as frontend_remove_panel
from homeassistant.components.http import StaticPathConfig
from homeassistant.components.panel_custom import async_register_panel
from homeassistant.core import HomeAssistant

from .const import APP_VERSION, DOMAIN, PANEL_ICON, PANEL_TITLE, PANEL_URL, STATIC_PANEL_URL

# Kept outside hass.data[DOMAIN] (whose keys are config entry ids).
_PANEL_KEY = f"{DOMAIN}_panel"
_STATIC_KEY = f"{DOMAIN}_static_registered"


async def async_setup_panel(hass: HomeAssistant, *, require_admin: bool = False) -> None:
    if hass.data.get(_PANEL_KEY):
        return

    panel_dir = os.path.join(os.path.dirname(__file__), "frontend")
    # Static routes cannot be removed from aiohttp, so register them once per run.
    if not hass.data.get(_STATIC_KEY):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_PANEL_URL, panel_dir, False)]
        )
        hass.data[_STATIC_KEY] = True

    await async_register_panel(
        hass,
        webcomponent_name="kr-kidsnote-kit-panel",
        sidebar_title=PANEL_TITLE,
        sidebar_icon=PANEL_ICON,
        frontend_url_path=PANEL_URL,
        js_url=f"{STATIC_PANEL_URL}/js/panel.js?v={APP_VERSION}",
        require_admin=require_admin,
    )
    hass.data[_PANEL_KEY] = True


async def async_remove_panel(hass: HomeAssistant) -> None:
    if not hass.data.pop(_PANEL_KEY, None):
        return
    frontend_remove_panel(hass, PANEL_URL)
