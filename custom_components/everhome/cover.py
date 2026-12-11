"""everHome shutters, blinds and awnings as Home Assistant covers."""

from __future__ import annotations

from typing import Any

from homeassistant.components.cover import CoverDeviceClass, CoverEntity, CoverEntityFeature
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import EverHomeConfigEntry
from .const import DOMAIN
from .coordinator import EverHomeCoordinator
from .logic import action_keys, cover_actions, is_closed, is_cover, position

DEVICE_CLASSES = {
    "shutter": CoverDeviceClass.SHUTTER,
    "awning": CoverDeviceClass.AWNING,
    "blind": CoverDeviceClass.BLIND,
    "curtain": CoverDeviceClass.CURTAIN,
    "garagedoor": CoverDeviceClass.GARAGE,
}


async def async_setup_entry(
    hass: HomeAssistant, entry: EverHomeConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add one cover per everHome shutter, blind, curtain, awning or garage door."""
    coordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def add_new() -> None:
        new = [
            EverHomeCover(coordinator, device_id)
            for device_id, device in coordinator.data.items()
            if device_id not in known and is_cover(device)
        ]
        known.update(cover.device_id for cover in new)
        if new:
            async_add_entities(new)

    add_new()
    entry.async_on_unload(coordinator.async_add_listener(add_new))


class EverHomeCover(CoordinatorEntity[EverHomeCoordinator], CoverEntity):
    """One radio shutter or awning. Radio motors rarely report back, so the last command is remembered."""

    _attr_has_entity_name = True
    _attr_name = None

    def __init__(self, coordinator: EverHomeCoordinator, device_id: str) -> None:
        super().__init__(coordinator)
        self.device_id = device_id
        self._attr_unique_id = f"{DOMAIN}_{device_id}"
        self._assumed_closed: bool | None = None
        device = self._device
        self._attr_device_class = DEVICE_CLASSES.get(str(device.get("subtype")).lower())
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=device.get("name") or f"everHome {device_id}",
            manufacturer="everHome",
            model=str(device.get("subtype") or "cover"),
        )

    @property
    def _device(self) -> dict[str, Any]:
        return self.coordinator.data.get(self.device_id, {})

    @property
    def available(self) -> bool:
        return super().available and self.device_id in self.coordinator.data

    @property
    def supported_features(self) -> CoverEntityFeature:
        actions = cover_actions(self._device)
        features = CoverEntityFeature(0)
        if actions["open"]:
            features |= CoverEntityFeature.OPEN
        if actions["close"]:
            features |= CoverEntityFeature.CLOSE
        if actions["stop"]:
            features |= CoverEntityFeature.STOP
        return features

    @property
    def assumed_state(self) -> bool:
        """Shown with both arrows active when the motor reports nothing."""
        return is_closed(self._device) is None and position(self._device) is None

    @property
    def current_cover_position(self) -> int | None:
        return position(self._device)

    @property
    def is_closed(self) -> bool | None:
        reported = is_closed(self._device)
        if reported is not None:
            return reported
        pos = position(self._device)
        if pos is not None:
            return pos == 0
        return self._assumed_closed

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """What everHome offers for this device, to see which actions it really has."""
        device = self._device
        return {
            "everhome_id": self.device_id,
            "everhome_subtype": device.get("subtype"),
            "everhome_actions": action_keys(device),
            "everhome_states": device.get("states"),
        }

    async def _run(self, which: str) -> None:
        key = cover_actions(self._device)[which]
        if not key:
            raise HomeAssistantError(f"{self.name}: everHome offers no '{which}' action")
        try:
            await self.coordinator.api.execute(self.device_id, key)
        except Exception as err:  # noqa: BLE001 - shown to the user as a plain error
            raise HomeAssistantError(f"everHome did not accept '{key}': {err}") from err
        if which != "stop":
            self._assumed_closed = which == "close"
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()

    async def async_open_cover(self, **kwargs: Any) -> None:
        await self._run("open")

    async def async_close_cover(self, **kwargs: Any) -> None:
        await self._run("close")

    async def async_stop_cover(self, **kwargs: Any) -> None:
        await self._run("stop")
