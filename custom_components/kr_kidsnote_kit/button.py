"""Button entity to manually trigger a paced Kidsnote sync."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, INTEGRATION_NAME
from .coordinator import KidsnoteCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: KidsnoteCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    async_add_entities([KidsnoteSyncNowButton(coordinator, entry)])


class KidsnoteSyncNowButton(ButtonEntity):
    """Triggers an immediate paced sync (subject to 15-min gap & server cooldown)."""

    _attr_has_entity_name = True
    _attr_translation_key = "sync_now"
    _attr_icon = "mdi:sync"

    def __init__(self, coordinator: KidsnoteCoordinator, entry: ConfigEntry) -> None:
        self._coordinator = coordinator
        self._attr_unique_id = f"{entry.entry_id}_sync_now"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=INTEGRATION_NAME,
            manufacturer="redchupa",
            model="KR Kidsnote Kit",
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_press(self) -> None:
        if not self._coordinator.has_credentials():
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="no_credentials",
            )
        code, payload = self._coordinator.controller.trigger()
        if code != 202:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="sync_deferred",
                translation_placeholders={"message": str(payload.get("message") or code)},
            )
        await self._coordinator.async_request_refresh()
