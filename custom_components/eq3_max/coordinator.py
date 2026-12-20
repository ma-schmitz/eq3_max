"""Bridge between MaxHub and Home Assistant."""

from __future__ import annotations

import logging
import time
from datetime import timedelta
from collections.abc import Callable
from typing import Any

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_change, async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .connection import connection_target, connection_type, hub_connection
from .registry_compat import find_device
from .balancing_manager import BalancingManager
from .const import (
    CONF_MAIN_NAME,
    CONF_ADDRESS,
    CONF_BRAKE,
    CONF_DEVICES,
    CONFIGURATION_URL,
    CONNECTION_NETWORK,
    DOMAIN,
    SIGNAL_PANEL_UPDATE,
    STORAGE_VERSION,
    signal_button,
    signal_update,
)
from .protocol.devices import CONFIG_ENTRY_KEYS, IDENTITY_KEYS, KIND_TEMP, KIND_VALVE, VIRTUAL_KEYS, MaxDevice
from .protocol.hub import MAIN_RADIO, MaxHub, RadioSpec, ResetResult
from .protocol.messages import DeviceType, FrameError
from .radios import extra_radios, radio_identifier, radio_items, radio_names
from .virtual_source import read_temperature, read_window

_LOGGER = logging.getLogger(__name__)
_SEVERITY = {"port_lost": ir.IssueSeverity.ERROR, "stick_deaf": ir.IssueSeverity.ERROR}
HUB_REFRESH = timedelta(seconds=60)
# Seconds after the start before settings are read back (the start traffic goes first).
READ_BACK_DELAY_S = 60.0


def config_unknown_issue_id(entry_id: str) -> str:
    """One repair per entry for all devices whose settings were never learned (0.13.1)."""
    return f"config_unknown_{entry_id}"


def issue_id(kind: str, radio: str) -> str:
    """Repair issue per module; the main module keeps the plain id."""
    return kind if radio == MAIN_RADIO else f"{kind}_{radio}"


@callback
def async_forget_device(hass: HomeAssistant, entry: ConfigEntry, serial: str, *, reload: bool = True) -> bool:
    """Drop a device from the entry (no radio); a loaded entry reloads without it unless
    `reload` is False (the hub no longer has it and its device is detached otherwise)."""
    items = entry.data[CONF_DEVICES]
    remaining = [item for item in items if item.get("serial") != serial]
    if len(remaining) == len(items):
        return False
    hass.config_entries.async_update_entry(entry, data={**entry.data, CONF_DEVICES: remaining})
    if reload and entry.state is ConfigEntryState.LOADED:
        hass.config_entries.async_schedule_reload(entry.entry_id)
    return True


class MaxCulCoordinator:
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.address_hex: str = entry.data[CONF_ADDRESS]
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, f"{DOMAIN}.devices.{entry.entry_id}")
        self.hub: MaxHub | None = None
        # Wall-clock time of the last "stick_deaf" per module ("" = main).
        self._deaf_since: dict[str, float] = {}
        # Devices listed in the repair "settings unknown" (async_refresh_config_issue).
        self._gap_serials: set[str] = set()
        # Options the running hub was built with; the update listener reloads only on change.
        self.options: dict[str, Any] = dict(entry.options)
        self._unsub_refresh: Callable[[], None] | None = None
        self._hub_device_id: str | None = None
        # Device registry ids of the radio modules ("" = main).
        self._radio_device_ids: dict[str, str] = {}
        # Listener on the source entities of the virtual devices.
        self._unsub_sources: Callable[[], None] | None = None
        self._unsub_renames: Callable[[], None] | None = None
        # Hydraulic balancing light (#30).
        self.balancing = BalancingManager(hass, self)
        self._unsub_balancing: Callable[[], None] | None = None

    def identity_devices(self) -> list[MaxDevice]:
        return [MaxDevice.from_dict(d) for d in self.entry.data[CONF_DEVICES]]

    async def async_start(self) -> None:
        await self.balancing.async_load()
        self._unsub_balancing = async_track_time_change(self.hass, self._balancing_tick, minute=17, second=0)
        loaded = (await self._store.async_load()) or {}
        stored = loaded.get("devices", {})
        devices = []
        for item in self.entry.data[CONF_DEVICES]:
            # Entry item = identity + configuration + imported snapshot; stored state is
            # newer than the snapshot, identity and configuration from the entry win
            # (configuration per value: old entries have none or only a legacy field).
            identity = {key: item[key] for key in IDENTITY_KEYS if key in item and key not in CONFIG_ENTRY_KEYS}
            state = stored.get(str(item["address"]), {})
            try:
                dev = MaxDevice.from_dict({**item, **state, **identity})
                entry_dev = MaxDevice.from_dict(item)
                dev.config.update(entry_dev.config)
                dev.config_source.update(entry_dev.config_source)
            except (KeyError, ValueError, TypeError, AttributeError):
                _LOGGER.warning("Ignoring unreadable stored state for device %s", item.get("serial"))
                dev = MaxDevice.from_dict(item)
            # Old entries carry no configuration: assume factory settings.
            dev.ensure_config_defaults()
            # RSSI of modules removed meanwhile.
            known = {item["id"] for item in radio_items(self.entry.data)}
            dev.rssi_by_radio = {k: v for k, v in dev.rssi_by_radio.items() if k in known}
            devices.append(dev)
        target, opener = hub_connection(self.entry.data)
        # USB passes no opener: the transport keeps its serial default.
        connection_kwargs = {} if opener is None else {"open_connection": opener}
        radios = []
        for item in extra_radios(self.entry.data):
            radio_target, radio_opener = hub_connection(item)
            radios.append(RadioSpec(item["id"], radio_target, radio_opener))
        self.hub = MaxHub(
            target,
            int(self.address_hex, 16),
            devices,
            on_update=self._on_update,
            on_button=self._on_button,
            on_device_added=self._on_device_added,
            on_device_removed=self._on_device_removed,
            on_problem=self._on_problem,
            on_config_unknown=self._on_config_unknown,
            radios=radios,
            brake=self.entry.options.get(CONF_BRAKE, False),
            # MAX! end times and the time reply follow HA's local time, not the OS zone.
            local_now=lambda: dt_util.now().replace(tzinfo=None),
            # Settings not known for sure are read back from the devices, a while after the start.
            read_back_delay=READ_BACK_DELAY_S,
            **connection_kwargs,
        )
        airtime = loaded.get("airtime")
        if isinstance(airtime, dict):
            # The hour's airtime budget belongs to the transmitter: a restart keeps it.
            self.hub.restore_airtime(airtime)
        ack_table = loaded.get("ack_table")
        if isinstance(ack_table, dict):
            # An eq3_max_radio main module answers from its table until it is connected again.
            self.hub.restore_ack_table(ack_table)
        hub_device = dr.async_get(self.hass).async_get_or_create(
            config_entry_id=self.entry.entry_id,
            identifiers={(DOMAIN, self.address_hex)},
            manufacturer="busware / culfw",
            model="culfw (network)" if connection_type(self.entry.data) == CONNECTION_NETWORK else "nanoCUL868",
            # With a name of its own the main module is named like the extra ones.
            **(
                {"translation_key": "extra_radio_module", "translation_placeholders": {"name": main_name}}
                if (main_name := self.entry.data.get(CONF_MAIN_NAME))
                else {"translation_key": "radio_module", "translation_placeholders": {}}
            ),
            configuration_url=CONFIGURATION_URL,
        )
        self._hub_device_id = hub_device.id
        self._radio_device_ids = {MAIN_RADIO: hub_device.id}
        dev_reg = dr.async_get(self.hass)
        for item in extra_radios(self.entry.data):
            radio_device = dev_reg.async_get_or_create(
                config_entry_id=self.entry.entry_id,
                identifiers={(DOMAIN, radio_identifier(self.address_hex, item["id"]))},
                manufacturer="busware / culfw",
                model="culfw (network)" if connection_type(item) == CONNECTION_NETWORK else "nanoCUL868",
                translation_key="extra_radio_module",
                translation_placeholders={"name": item["name"]},
                via_device_id=hub_device.id,
                configuration_url=CONFIGURATION_URL,
            )
            self._radio_device_ids[item["id"]] = radio_device.id
        await self.hub.start()
        await self.async_refresh_config_issue()
        # Virtual devices: the current value of each source, then every change of it.
        self._watch_sources()
        for dev in list(self.hub.devices.values()):
            if dev.virtual:
                self._push_source(dev)
        # A source entity renamed in Home Assistant: follow it instead of losing the source.
        self._unsub_renames = self.hass.bus.async_listen(
            er.EVENT_ENTITY_REGISTRY_UPDATED, self._entity_renamed, event_filter=_is_rename
        )
        # Airtime and queue age without radio traffic; refresh the hub entities.
        self._unsub_refresh = async_track_time_interval(self.hass, self._refresh, HUB_REFRESH)

    @callback
    def async_link_devices(self) -> None:
        """Point every device of the entry at its radio module (via_device_id)."""
        if self._hub_device_id is None:
            return
        dev_reg = dr.async_get(self.hass)
        # A virtual device has no module of its own: it hangs under the hub (a stored module
        # is ignored).
        radio_of = {
            item["serial"]: MAIN_RADIO if item.get("virtual") else item.get("radio", MAIN_RADIO)
            for item in self.entry.data[CONF_DEVICES] if item.get("serial")
        }
        # DeviceInfo does not rename existing devices: names from the entry data win
        # unless the user renamed the device.
        names = {
            item["serial"]: item.get("name") for item in self.entry.data[CONF_DEVICES] if item.get("serial")
        }
        radio_device_ids = set(self._radio_device_ids.values())
        for device in dr.async_entries_for_config_entry(dev_reg, self.entry.entry_id):
            if device.id in radio_device_ids:
                continue
            changes: dict[str, Any] = {}
            serial = next((ident for domain, ident in device.identifiers if domain == DOMAIN), None)
            via = self._radio_device_ids.get(radio_of.get(serial, MAIN_RADIO), self._hub_device_id)
            if device.via_device_id != via:
                changes["via_device_id"] = via
            name = names.get(serial)
            if name and device.name_by_user is None and device.name != name:
                changes["name"] = name
            if changes:
                dev_reg.async_update_device(device.id, **changes)

    @callback
    def _refresh(self, _now: Any) -> None:
        # A temperature source that stopped reporting changes no state: its age is
        # looked at here (virtual_source.SOURCE_MAX_AGE_S).
        if self.hub is not None:
            for dev in list(self.hub.devices.values()):
                if dev.virtual and dev.device_type is DeviceType.WALL_THERMOSTAT:
                    self._push_source(dev)
        async_dispatcher_send(self.hass, signal_update(self.entry.entry_id), None)
        async_dispatcher_send(self.hass, SIGNAL_PANEL_UPDATE)

    async def _balancing_tick(self, now: Any) -> None:
        await self.balancing.async_hourly(now)

    async def async_stop(self) -> None:
        if self._unsub_balancing is not None:
            self._unsub_balancing()
            self._unsub_balancing = None
        if self._unsub_refresh is not None:
            self._unsub_refresh()
            self._unsub_refresh = None
        if self._unsub_sources is not None:
            self._unsub_sources()
            self._unsub_sources = None
        if self._unsub_renames is not None:
            self._unsub_renames()
            self._unsub_renames = None
        if self.hub is not None:
            try:
                await self.hub.stop()
            finally:
                await self._store.async_save(self._data_to_save())
                await self.balancing.async_save()

    def _data_to_save(self) -> dict[str, Any]:
        assert self.hub is not None
        return {
            "devices": {str(a): d.to_dict() for a, d in self.hub.devices.items()},
            "airtime": self.hub.airtime_state(),
            "ack_table": self.hub.ack_table_state(),
        }

    @callback
    def _on_update(self, device: MaxDevice | None) -> None:
        if self.hub is None:
            return
        if device is None:
            for status in self.hub.radio_status():
                if status["connected"]:
                    ir.async_delete_issue(self.hass, DOMAIN, issue_id("port_lost", status["id"]))
            # The airtime changed: stored soon, so an unclean stop forgets little of it.
            self._store.async_delay_save(self._data_to_save, 30)
        if device is not None:
            self._check_config_gaps(device)
            # Only a telegram on the deaf module itself clears its issue: the others
            # usually hear the same devices.
            for radio, since in list(self._deaf_since.items()):
                if self.hub.heard_since(radio, since):
                    del self._deaf_since[radio]
                    ir.async_delete_issue(self.hass, DOMAIN, issue_id("stick_deaf", radio))
            self._store.async_delay_save(self._data_to_save, 10)
            self._sync_entry_config(device)
            self.balancing.on_update(device)
        async_dispatcher_send(self.hass, signal_update(self.entry.entry_id), None if device is None else device.address)
        async_dispatcher_send(self.hass, SIGNAL_PANEL_UPDATE)

    @callback
    def _sync_entry_config(self, device: MaxDevice) -> None:
        """Keep the device's configuration (not the pending one) and its acknowledged
        links (not the pending operations) in the entry item."""
        items = self.entry.data[CONF_DEVICES]
        for index, item in enumerate(items):
            if item.get("address") != device.address:
                continue
            updated = dict(item)
            # Contacts and buttons have no configuration.
            if device.config_keys and not all(item.get(key) == getattr(device, key) for key in CONFIG_ENTRY_KEYS):
                updated.update({key: dict(getattr(device, key)) for key in CONFIG_ENTRY_KEYS})
                updated.pop("window_open_temperature", None)
            if device.links or "links" in item:
                updated["links"] = list(device.links)
            if device.group or item.get("group"):
                updated["group"] = device.group
            # A module removed in the options is gone from the entry before the reload:
            # never write its id back.
            if (device.radio or "radio" in item) and device.radio in radio_names(self.entry.data):
                updated["radio"] = device.radio
            # Virtual devices: a changed source, a removal begun (it goes on after a restart).
            if device.virtual:
                for key in VIRTUAL_KEYS:
                    if getattr(device, key):
                        updated[key] = getattr(device, key)
                    else:
                        updated.pop(key, None)
            if updated == item:
                return
            new_items = [*items[:index], updated, *items[index + 1 :]]
            self.hass.config_entries.async_update_entry(self.entry, data={**self.entry.data, CONF_DEVICES: new_items})
            return

    @callback
    def _on_button(self, device: MaxDevice, event_type: str) -> None:
        async_dispatcher_send(self.hass, signal_button(self.entry.entry_id), device.address, event_type)

    @callback
    def _on_device_added(self, device: MaxDevice) -> None:
        # Called by the hub after the PairPong completed, so the reload cannot cut it short.
        devices = [*self.entry.data[CONF_DEVICES], device.identity_dict()]
        self.hass.config_entries.async_update_entry(self.entry, data={**self.entry.data, CONF_DEVICES: devices})
        self.hass.config_entries.async_schedule_reload(self.entry.entry_id)

    async def async_replace(self, old_serial: str, new_serial: str) -> ResetResult | None:
        """Let the freshly paired device `new_serial` take the place of `old_serial` (#29).

        The hub moves the radio side over; here the old device entry carries on under the
        new serial (device id, area, name, labels, entity ids and their history stay),
        the new device's own entry and entities go, the entry lists the new one in the
        old one's place. Saved at once, then reloaded."""
        assert self.hub is not None
        by_serial = {dev.serial: dev for dev in self.hub.devices.values()}
        old, new = by_serial.get(old_serial), by_serial.get(new_serial)
        if old is None or new is None:
            raise FrameError("device not known to the radio module", key="device_unknown")
        # Checked first, the hub changes nothing on a refusal. The registry moves before
        # the hub drops the old device: renaming an entity rewrites its state, which
        # needs its device still in the hub.
        self.hub.check_replace(old.address, new.address)
        dev_reg = dr.async_get(self.hass)
        ent_reg = er.async_get(self.hass)
        entry_id = self.entry.entry_id
        own = find_device(dev_reg, entry_id, (DOMAIN, new_serial))
        if own is not None:
            # Its entities first: the old ones take their unique ids next.
            for entity in er.async_entries_for_device(ent_reg, own.id, include_disabled_entities=True):
                ent_reg.async_remove(entity.entity_id)
            dev_reg.async_remove_device(own.id)
        kept = find_device(dev_reg, entry_id, (DOMAIN, old_serial))
        if kept is not None:
            dev_reg.async_update_device(kept.id, new_identifiers={(DOMAIN, new_serial)})
        prefix = f"{old_serial}_"
        for entity in er.async_entries_for_config_entry(ent_reg, entry_id):
            if entity.unique_id.startswith(prefix):
                ent_reg.async_update_entity(
                    entity.entity_id, new_unique_id=f"{new_serial}_{entity.unique_id[len(prefix):]}"
                )
        # Before the hub writes the old settings into the new device: they are no change by hand.
        self.balancing.on_replace(old_serial, new_serial)
        result = await self.hub.replace(old.address, new.address)
        items = [
            new.identity_dict() if item.get("serial") == new_serial else item
            for item in self.entry.data[CONF_DEVICES]
            if item.get("serial") != old_serial
        ]
        self.hass.config_entries.async_update_entry(self.entry, data={**self.entry.data, CONF_DEVICES: items})
        await self._store.async_save(self._data_to_save())
        self.hass.config_entries.async_schedule_reload(entry_id)
        return result

    @callback
    def _on_device_removed(self, device: MaxDevice) -> None:
        """A virtual device is gone for good (its partners let go of it): out of the entry
        and the device registry, which takes its entities along; no reload."""
        async_forget_device(self.hass, self.entry, device.serial, reload=False)
        dev_reg = dr.async_get(self.hass)
        device_entry = find_device(dev_reg, self.entry.entry_id, (DOMAIN, device.serial))
        if device_entry is not None:
            dev_reg.async_remove_device(device_entry.id)
        self._watch_sources()
        if self.hub is not None:
            self._store.async_delay_save(self._data_to_save, 10)
        async_dispatcher_send(self.hass, SIGNAL_PANEL_UPDATE)

    @callback
    def async_set_virtual_source(self, address: int, source: str) -> None:
        """Feed a virtual device from another entity (no radio); kept in the entry."""
        assert self.hub is not None
        dev = self.hub.devices.get(address)
        if dev is None or not dev.virtual:
            raise FrameError(f"no virtual device at {address:06X}", key="not_virtual")
        dev.source = source
        self._watch_sources()
        self._on_update(dev)
        self._push_source(dev)

    @callback
    def _entity_renamed(self, event: Event[er.EventEntityRegistryUpdatedData]) -> None:
        """An entity got a new entity_id: virtual devices fed by it follow (02.12.2026: a
        renamed Zigbee contact left a virtual window contact unavailable)."""
        if self.hub is None:
            return
        old, new = event.data["old_entity_id"], event.data["entity_id"]
        for dev in list(self.hub.devices.values()):
            if dev.virtual and dev.source == old:
                _LOGGER.info("MAX! %s (%s): source renamed from %s to %s, following", dev.name or dev.serial, dev.serial, old, new)
                self.async_set_virtual_source(dev.address, new)
                async_dispatcher_send(self.hass, SIGNAL_PANEL_UPDATE)

    @callback
    def _watch_sources(self) -> None:
        """Listen to the source entities of the virtual devices (again, after a change)."""
        if self._unsub_sources is not None:
            self._unsub_sources()
            self._unsub_sources = None
        assert self.hub is not None
        sources = {dev.source for dev in self.hub.devices.values() if dev.virtual and dev.source}
        if sources:
            self._unsub_sources = async_track_state_change_event(self.hass, sources, self._source_changed)

    @callback
    def _source_changed(self, event: Event[EventStateChangedData]) -> None:
        if self.hub is None:
            return
        entity_id = event.data["entity_id"]
        for dev in list(self.hub.devices.values()):
            if dev.virtual and dev.source == entity_id:
                self._push_source(dev)

    @callback
    def _push_source(self, dev: MaxDevice) -> None:
        """The source's current value into the hub; a device being removed gets none."""
        assert self.hub is not None
        if dev.removing:
            return
        try:
            if dev.device_type is DeviceType.SHUTTER_CONTACT:
                self.hub.virtual.set_window(dev.address, read_window(self.hass, dev.source))
            elif dev.device_type is DeviceType.WALL_THERMOSTAT:
                self.hub.virtual.set_measured(dev.address, read_temperature(self.hass, dev.source))
        except FrameError as err:
            _LOGGER.debug("Source %s of %s not passed on: %s", dev.source, dev.serial, err)

    @callback
    def async_set_radio(self, address: int, radio: str) -> None:
        """Commands to this device go through another module (no radio traffic)."""
        assert self.hub is not None
        self.hub.set_radio(address, radio)
        dev = self.hub.devices[address]
        self._sync_entry_config(dev)
        via = self._radio_device_ids.get(radio)
        dev_reg = dr.async_get(self.hass)
        for device in dr.async_entries_for_config_entry(dev_reg, self.entry.entry_id):
            if (DOMAIN, dev.serial) in device.identifiers and via is not None and device.via_device_id != via:
                dev_reg.async_update_device(device.id, via_device_id=via)

    @callback
    def config_gaps(self) -> list[tuple[MaxDevice, dict[str, list[str]]]]:
        """Per real device (by name), per set, the values never learned (sent as guesses otherwise)."""
        gaps: list[tuple[MaxDevice, dict[str, list[str]]]] = []
        if self.hub is None:
            return gaps
        for dev in sorted(self.hub.devices.values(), key=lambda d: (d.name or d.serial).lower()):
            if dev.virtual:
                continue
            kinds = self._gaps_of(dev)
            if kinds:
                gaps.append((dev, kinds))
        return gaps

    def _gaps_of(self, dev: MaxDevice) -> dict[str, list[str]]:
        """Per set the values never learned; none while the hub still asks the device."""
        if self.hub is None:
            return {}
        return {
            kind: keys
            for kind in (KIND_TEMP, KIND_VALVE)
            if (keys := dev.assumed_factory(kind)) and self.hub.read_settled(dev.address, kind)
        }

    async def async_refresh_config_issue(self) -> None:
        """One repair listing every device with settings never learned; gone when none is left.
        Its fix flow (repairs.py) writes them as the factory settings shown."""
        from .config_defs import async_config_labels  # noqa: PLC0415

        gaps = self.config_gaps()
        # Devices with values not known: listed, or still being read. Each update of one of
        # them that leaves nothing unknown refreshes the repair (_check_config_gaps).
        unknown = [
            dev for dev in (self.hub.devices.values() if self.hub is not None else ())
            if not dev.virtual and any(dev.assumed_factory(kind) for kind in (KIND_TEMP, KIND_VALVE))
        ]
        self._gap_serials = {dev.serial for dev in unknown}
        issue = config_unknown_issue_id(self.entry.entry_id)
        if not gaps:
            if not unknown:
                ir.async_delete_issue(self.hass, DOMAIN, issue)
            # Otherwise the hub still asks: the repair stays as it is (deleting it would
            # also forget that the user ignored it).
            return
        lines = []
        for dev, kinds in gaps:
            labels = await async_config_labels(self.hass, [key for keys in kinds.values() for key in keys])
            lines.append(f"- {dev.name or dev.serial}: {labels}")
        ir.async_create_issue(
            self.hass, DOMAIN, issue, is_fixable=True, severity=ir.IssueSeverity.WARNING,
            translation_key="config_unknown",
            translation_placeholders={"count": str(len(gaps)), "devices": "\n".join(lines)},
            data={"entry_id": self.entry.entry_id},
        )

    @callback
    def _on_config_unknown(self, device: MaxDevice, kind: str, keys: list[str]) -> None:
        """The hub left a room mate out: its set holds values never learned."""
        self.hass.async_create_task(self.async_refresh_config_issue())

    @callback
    def _check_config_gaps(self, device: MaxDevice) -> None:
        """A listed device acknowledged a set: the repair shrinks (or goes)."""
        if device.serial not in self._gap_serials:
            return
        if not any(device.assumed_factory(kind) for kind in (KIND_TEMP, KIND_VALVE)):
            self._gap_serials.discard(device.serial)
            self.hass.async_create_task(self.async_refresh_config_issue())

    def _on_problem(self, kind: str, radio: str = MAIN_RADIO) -> None:
        if kind == "stick_deaf":
            self._deaf_since[radio] = time.time()
        item = next((i for i in radio_items(self.entry.data) if i["id"] == radio), radio_items(self.entry.data)[0])
        placeholders = {"target": connection_target(item)} if kind == "port_lost" else None
        ir.async_create_issue(
            self.hass, DOMAIN, issue_id(kind, radio), is_fixable=False,
            severity=_SEVERITY.get(kind, ir.IssueSeverity.WARNING), translation_key=kind,
            translation_placeholders=placeholders,
        )


@callback
def _is_rename(event_data: er.EventEntityRegistryUpdatedData) -> bool:
    """Entity registry update that changed the entity_id."""
    return event_data["action"] == "update" and "old_entity_id" in event_data
