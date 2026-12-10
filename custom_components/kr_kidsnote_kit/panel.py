"""Custom sidebar panel registration for KR Kidsnote Kit (zero external CDN).

The panel files ship as static files in frontend/; nothing is written into
the integration folder at runtime.
"""
from __future__ import annotations

import logging
import os

from homeassistant.components.frontend import async_remove_panel as frontend_remove_panel
from homeassistant.components.http import StaticPathConfig
from homeassistant.components.panel_custom import async_register_panel
from homeassistant.core import HomeAssistant

from .const import (
    APP_VERSION,
    DOMAIN,
    PANEL_ICON,
    PANEL_TITLE,
    PANEL_URL,
    STATIC_MODULE_URL,
    STATIC_PANEL_URL,
)

_LOGGER = logging.getLogger(__name__)

# Kept outside hass.data[DOMAIN] (whose keys are config entry ids).
_PANEL_KEY = f"{DOMAIN}_panel"
# URL prefixes already routed in this run, keyed by URL so a prefix that
# changes between versions still gets registered.
_STATIC_KEY = f"{DOMAIN}_static_urls"


async def async_setup_panel(hass: HomeAssistant, *, require_admin: bool = False) -> None:
    if hass.data.get(_PANEL_KEY):
        return

    panel_dir = os.path.join(os.path.dirname(__file__), "frontend")
    # Static routes cannot be removed from aiohttp, so register them once per run.
    registered: set[str] = hass.data.setdefault(_STATIC_KEY, set())
    for url in (STATIC_PANEL_URL, STATIC_MODULE_URL):
        if url in registered:
            continue
        try:
            await hass.http.async_register_static_paths(
                [StaticPathConfig(url, panel_dir, False)]
            )
        except (RuntimeError, ValueError):
            # Already routed by an earlier version in this same run.
            _LOGGER.debug("Static path %s already registered", url)
        registered.add(url)

    await async_register_panel(
        hass,
        webcomponent_name="kr-kidsnote-kit-panel",
        sidebar_title=PANEL_TITLE,
        sidebar_icon=PANEL_ICON,
        frontend_url_path=PANEL_URL,
        js_url=f"{STATIC_MODULE_URL}/js/panel.js?v={APP_VERSION}",
        require_admin=require_admin,
    )
    hass.data[_PANEL_KEY] = True


async def async_remove_panel(hass: HomeAssistant) -> None:
    if not hass.data.pop(_PANEL_KEY, None):
        return
    frontend_remove_panel(hass, PANEL_URL)
