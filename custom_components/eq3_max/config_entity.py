"""Shared base of the configuration entities (number and select)."""

from __future__ import annotations

from typing import Any

from homeassistant.const import EntityCategory
from homeassistant.exceptions import ServiceValidationError

from .config_defs import CONFIG_LABELS, async_config_labels, validate_config_value
from .errors import invalid
from .permissions import async_check_allowed
from .entity import MaxCulEntity
from .protocol.devices import config_kind
from .protocol.messages import FrameError

__all__ = ["CONFIG_LABELS", "MaxConfigEntity"]


class MaxConfigEntity(MaxCulEntity):
    """Shows the last acknowledged value; a sent but unacknowledged one is `ausstehend`."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, device, key: str) -> None:
        super().__init__(coordinator, device, key, CONFIG_LABELS[key])
        self._key = key

    @property
    def config_value(self) -> Any:
        return self.device.config.get(self._key)

    def _display(self, value: Any) -> Any:
        return value

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        pending = self.device.pending_value(self._key)
        return {
            "ausstehend": None if pending is None else self._display(pending),
            "quelle": self.device.config_source.get(self._key),
        }

    def _invalid(self, value: Any) -> ServiceValidationError:
        """The translated error for a value the device does not take."""
        return invalid("invalid_value")

    async def _async_set(self, value: Any) -> None:
        assert self.coordinator.hub is not None
        await async_check_allowed(self.hass, self.coordinator.entry, self._context, "config")
        device = self.device
        validate_config_value(self._key, value)  # a wrong value is reported as such first
        if not device.virtual:
            # The device takes whole sets only: values never learned are not sent as
            # guesses. The repair (or the panel) sends the set once an admin confirms it.
            kind = config_kind(self._key)
            unknown = device.assumed_factory(kind, (self._key,))
            if unknown:
                labels = await async_config_labels(self.hass, unknown)
                await self.coordinator.async_refresh_config_issue()
                raise invalid("config_set_unknown", name=device.name or device.serial, values=labels)
        try:
            self.coordinator.hub.set_config(self._address, self._key, value)
        except FrameError as err:
            raise self._invalid(value) from err
