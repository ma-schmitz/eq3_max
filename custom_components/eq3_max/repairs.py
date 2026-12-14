"""Repairs: take over the entities of the predecessors, once an admin confirmed the list;
send a set whose values were never learned, once an admin confirmed the values shown."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.components.repairs import RepairsFlow
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult

from homeassistant.config_entries import ConfigEntryState

from .config_defs import RANGES, async_config_labels
from .const import CONF_DEVICES, DOMAIN
from .migration import MigrationBlocked, async_find_takeovers, async_take_over
from .protocol.devices import MaxDevice


class TakeoverRepairFlow(RepairsFlow):
    """Lists the predecessors' entities and takes them over on confirmation."""

    def __init__(self, entry_id: str) -> None:
        self._entry_id = entry_id

    async def async_step_init(self, user_input: dict | None = None) -> FlowResult:
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input: dict | None = None) -> FlowResult:
        entry = self.hass.config_entries.async_get_entry(self._entry_id)
        if entry is None:
            return self.async_abort(reason="entry_gone")
        devices = [MaxDevice.from_dict(d) for d in entry.data[CONF_DEVICES]]
        if user_input is not None:
            try:
                async_take_over(self.hass, entry, devices)
            except MigrationBlocked as err:
                return self.async_abort(
                    reason="predecessor_active", description_placeholders={"integration": err.integration}
                )
            # Entity IDs and maybe device names changed: start over with them.
            self.hass.config_entries.async_schedule_reload(entry.entry_id)
            return self.async_create_entry(data={})
        takeovers = async_find_takeovers(self.hass, devices)
        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema({}),
            description_placeholders={
                "count": str(len(takeovers)),
                "entities": "\n".join(f"- `{t.old_id}` ({t.platform})" for t in takeovers),
            },
        )


class ConfigUnknownRepairFlow(RepairsFlow):
    """Lists every device whose settings were never learned, with the factory settings that
    would be written, and writes them on confirmation: one whole set per device and set,
    known values unchanged. They count as set once each device acknowledges."""

    def __init__(self, entry_id: str) -> None:
        self._entry_id = entry_id

    async def async_step_init(self, user_input: dict | None = None) -> FlowResult:
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input: dict | None = None) -> FlowResult:
        entry = self.hass.config_entries.async_get_entry(self._entry_id)
        if entry is None or entry.domain != DOMAIN or entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="entry_gone")
        coordinator = entry.runtime_data
        gaps = coordinator.config_gaps()
        if not gaps:
            return self.async_abort(reason="config_known")
        if user_input is not None:
            for dev, kinds in gaps:
                for kind, keys in kinds.items():
                    values = dev.config_set(kind)
                    coordinator.hub.set_config_set(dev.address, kind, {key: values[key] for key in keys})
            return self.async_create_entry(data={})
        lines = []
        for dev, kinds in gaps:
            items = []
            for kind, keys in kinds.items():
                values = dev.config_set(kind)
                for key in keys:
                    label = await async_config_labels(self.hass, (key,))
                    rng = RANGES.get(key)
                    unit = f" {rng.unit}" if rng is not None and rng.unit else ""
                    items.append(f"{label} {values[key]}{unit}")
            lines.append(f"- {dev.name or dev.serial}: {', '.join(items)}")
        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema({}),
            description_placeholders={"count": str(len(gaps)), "devices": "\n".join(lines)},
        )


async def async_create_fix_flow(hass: HomeAssistant, issue_id: str, data: dict | None) -> RepairsFlow:
    data = data or {}
    if issue_id.startswith("config_unknown_"):
        return ConfigUnknownRepairFlow(data.get("entry_id", ""))
    return TakeoverRepairFlow(data.get("entry_id", ""))
