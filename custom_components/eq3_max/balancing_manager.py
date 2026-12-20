"""Hydraulic balancing light (#30) inside Home Assistant: rooms from the hub, feeding the
calculation (balancing.py) on every device update, storage, manual changes, device swaps.

Applying suggestions (by hand or at night) lives here as well; the page reads `table()`.
"""

from __future__ import annotations

import logging
from statistics import mean
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .balancing import (
    HEATING_VALVE,
    MAX_LIMIT,
    MIN_LIMIT,
    Observation,
    RoomControl,
    RoomLog,
    RoomStats,
    Suggestion,
    house_medians,
    room_stats,
    suggest,
)
from .const import CONF_BALANCING, CONF_OUTDOOR_SENSOR, DOMAIN
from .registry_compat import find_device
from .protocol.devices import KIND_VALVE, SOURCE_REPORTED, SOURCE_SET, MaxDevice
from .protocol.hub import link_status, room_of
from .protocol.messages import OFF_TEMPERATURE, DeviceType, FrameError, Mode

if TYPE_CHECKING:
    from .coordinator import MaxCulCoordinator

_LOGGER = logging.getLogger(__name__)

STORAGE_VERSION = 1
MODE_OFF = "off"
MODE_SUGGEST = "suggest"
MODE_AUTO = "auto"
MODES = (MODE_OFF, MODE_SUGGEST, MODE_AUTO)
VALVE_KEY = "ventil_max"
# The automatic writes only in these local hours, one room a night, and only while the
# device's radio module used less than this airtime in the last hour (s, half of 36 s).
NIGHT_HOURS = range(2, 5)
AIRTIME_LIMIT_S = 18.0
# Which suggestion the automatic takes first: rooms that are short of heat before rooms that
# give some away.
REASON_ORDER = ("not_reached", "slow", "steady_high", "fast", "relieve", "steady_low")


class BalancingManager:
    def __init__(self, hass: HomeAssistant, coordinator: MaxCulCoordinator) -> None:
        self.hass = hass
        self.coordinator = coordinator
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.balancing.{coordinator.entry.entry_id}"
        )
        self.logs: dict[str, RoomLog] = {}
        self.controls: dict[str, RoomControl] = {}
        # Per radiator serial: last seen ventil_max with its source, and what we wrote ourselves.
        self._seen: dict[str, list[Any]] = {}
        self._written: dict[str, int] = {}
        self.last_auto_night: str | None = None

    # -- basics --
    @property
    def mode(self) -> str:
        mode = self.coordinator.entry.options.get(CONF_BALANCING, MODE_OFF)
        return mode if mode in MODES else MODE_OFF

    def now(self) -> float:
        return dt_util.utcnow().timestamp()

    def control(self, room: str) -> RoomControl:
        return self.controls.setdefault(room, RoomControl())

    def rooms(self) -> dict[str, list[MaxDevice]]:
        """MAX! rooms by the serial of the leading device: a (real or virtual) wall thermostat
        with its radiators, else each radiator alone. Rooms without a radiator thermostat
        have no valve to balance and are left out."""
        hub = self.coordinator.hub
        if hub is None:
            return {}
        devices = hub.devices
        rooms: dict[str, list[MaxDevice]] = {}
        used: set[str] = set()
        for wall in devices.values():
            if wall.device_type is not DeviceType.WALL_THERMOSTAT:
                continue
            radiators = [d for d in room_of(devices, wall) if d.is_heating_thermostat]
            if radiators:
                rooms[wall.serial] = [wall, *radiators]
                used.update(d.serial for d in radiators)
        for dev in devices.values():
            if dev.is_heating_thermostat and dev.serial not in used:
                rooms[dev.serial] = [dev]
        return rooms

    @staticmethod
    def kind_of(members: list[MaxDevice]) -> str:
        return "wall" if members[0].device_type is DeviceType.WALL_THERMOSTAT else "valve"

    @staticmethod
    def radiators(members: list[MaxDevice]) -> list[MaxDevice]:
        return [d for d in members if d.is_heating_thermostat]

    @staticmethod
    def room_valve(members: list[MaxDevice]) -> float | None:
        valves = [d.valve for d in members if d.is_heating_thermostat and d.valve is not None]
        return mean(valves) if valves else None

    @staticmethod
    def room_limit(members: list[MaxDevice]) -> int:
        limits = [int(d.config.get(VALVE_KEY, 100)) for d in members if d.is_heating_thermostat]
        return min(limits) if limits else 100

    @staticmethod
    def room_bounds(members: list[MaxDevice]) -> tuple[int, int]:
        """Lowest and highest ventil_max of the room's radiators: opening goes by the lowest,
        throttling by the highest."""
        limits = [int(d.config.get(VALVE_KEY, 100)) for d in members if d.is_heating_thermostat]
        return (min(limits), max(limits)) if limits else (MAX_LIMIT, MAX_LIMIT)

    # -- storage --
    async def async_load(self) -> None:
        data = (await self._store.async_load()) or {}
        self.logs = {k: RoomLog.from_dict(v) for k, v in data.get("logs", {}).items()}
        self.controls = {k: RoomControl.from_dict(v) for k, v in data.get("controls", {}).items()}
        self._seen = {k: list(v) for k, v in data.get("seen", {}).items()}
        self._written = dict(data.get("written", {}))
        self.last_auto_night = data.get("last_auto_night")

    def _data(self) -> dict[str, Any]:
        return {
            "logs": {k: v.to_dict() for k, v in self.logs.items()},
            "controls": {k: v.to_dict() for k, v in self.controls.items()},
            "seen": self._seen,
            "written": self._written,
            "last_auto_night": self.last_auto_night,
        }

    async def async_save(self) -> None:
        await self._store.async_save(self._data())

    def _save_now(self) -> None:
        """Decisions (steps, locks, exclusions, write markers) are stored at once; the
        learned data every hour (async_hourly) and on stop."""
        self.hass.async_create_task(self.async_save(), "eq3_max balancing save")

    async def async_hourly(self, now: Any) -> None:
        await self.async_nightly(now)
        if self.mode != MODE_OFF:
            await self.async_save()

    # -- feeding --
    def on_update(self, device: MaxDevice) -> None:
        if self.mode == MODE_OFF or not device.is_climate:
            return
        rooms = self.rooms()
        room = next((k for k, members in rooms.items() if device in members), None)
        if room is None:
            return
        if device.is_heating_thermostat:
            self._watch_limit(room, device)
        members = rooms[room]
        log = self.logs.get(room)
        kind = self.kind_of(members)
        if log is None or log.kind != kind:
            log = self.logs[room] = RoomLog(kind)
        log.observe(self._observation(room, members, rooms))

    def _observation(self, room: str, members: list[MaxDevice], rooms: dict[str, list[MaxDevice]]) -> Observation:
        lead = members[0]
        local = dt_util.now()
        others = any(
            (v := self.room_valve(m)) is not None and v > HEATING_VALVE for k, m in rooms.items() if k != room
        )
        return Observation(
            t=self.now(),
            day=local.date().isoformat(),
            target=lead.target,
            measured=lead.measured,
            valve=self.room_valve(members),
            limit=self.room_limit(members),
            mode=self._mode_of(lead),
            window=self._window_open(members),
            others_heating=others,
            outdoor=self._outdoor(),
            window_temperature=lead.config.get("fenster_temperatur"),
        )

    @staticmethod
    def _mode_of(dev: MaxDevice) -> str:
        if dev.target is not None and dev.target <= OFF_TEMPERATURE:
            return "off"
        if dev.mode is None:
            return "auto"
        return {Mode.AUTO: "auto", Mode.MANUAL: "manual", Mode.TEMPORARY: "temporary", Mode.BOOST: "boost"}.get(
            dev.mode, "auto"
        )

    def _window_open(self, members: list[MaxDevice]) -> bool:
        hub = self.coordinator.hub
        if hub is None:
            return False
        by_serial = {d.serial: d for d in hub.devices.values()}
        for member in members:
            if member.window_open:
                return True
            for serial in link_status(hub.devices, member).partners:
                other = by_serial.get(serial)
                if other is not None and other.device_type is DeviceType.SHUTTER_CONTACT and other.window_open:
                    return True
        return False

    def _outdoor(self) -> float | None:
        entity = self.coordinator.entry.options.get(CONF_OUTDOOR_SENSOR)
        if not entity:
            return None
        state = self.hass.states.get(entity)
        try:
            return float(state.state) if state is not None else None
        except ValueError:
            return None

    def _watch_limit(self, room: str, dev: MaxDevice) -> None:
        """A ventil_max that changed without us is a change by hand: hands off the room
        for 28 days. Reading back a value that was only assumed is no change."""
        value = dev.config.get(VALVE_KEY)
        source = dev.config_source.get(VALVE_KEY)
        if value is None:
            return
        prev = self._seen.get(dev.serial)
        self._seen[dev.serial] = [value, source]
        if prev is None or prev[0] == value:
            if prev != [value, source]:
                self._save_now()
            return
        self._save_now()
        if self._written.get(dev.serial) == value:
            del self._written[dev.serial]
            return
        # Only a value that was known (set or reported) can have been changed by hand; an
        # assumed factory value or a Homegear import read back from the device is no change.
        if prev[1] not in (SOURCE_SET, SOURCE_REPORTED):
            return
        _LOGGER.info("Balancing: %s changed ventil_max by hand (%s -> %s)", dev.name or dev.serial, prev[0], value)
        self.control(room).manual(self.now())

    # -- suggestions and applying --
    def _compared_stats(self, rooms: dict[str, list[MaxDevice]]) -> dict[str, RoomStats]:
        """Stats of the rooms in the comparison: excluded rooms (stove, south front) stay out."""
        now = self.now()
        return {
            room: room_stats(self.logs[room], now, self.control(room).since())
            for room in rooms
            if room in self.logs and not self.control(room).excluded
        }

    def suggestions(self) -> dict[str, Suggestion]:
        rooms = self.rooms()
        stats = self._compared_stats(rooms)
        out = suggest(stats, {room: self.room_bounds(members) for room, members in rooms.items()})
        for room in rooms:
            out.setdefault(room, Suggestion(0, None, None if self.control(room).excluded else "learning"))
        return out

    def unread(self, members: list[MaxDevice]) -> list[MaxDevice]:
        """Radiators whose valve set still holds assumed factory values: writing ventil_max
        would send them along and overwrite a real setting. The hub reads them back."""
        return [d for d in self.radiators(members) if d.assumed_factory(KIND_VALVE, [VALVE_KEY])]

    def apply(self, room: str, source: str = "manual_apply") -> None:
        """Write the room's suggestion into all its radiators (FrameError with a key when not)."""
        hub = self.coordinator.hub
        members = self.rooms().get(room)
        if hub is None or members is None:
            raise FrameError(f"unknown room {room}", key="balancing_no_step")
        now = self.now()
        blocked = self.control(room).may_step(now)
        if blocked == "manual" and source != MODE_AUTO:
            blocked = None  # a change by hand keeps only the automatic away
        if blocked:
            raise FrameError(f"room {room} may not change now ({blocked})", key="balancing_blocked", reason=blocked)
        proposal = self.suggestions().get(room)
        if proposal is None or not proposal.delta:
            raise FrameError(f"no step suggested for {room}", key="balancing_no_step")
        unread = self.unread(members)
        if unread:
            raise FrameError(
                f"valve settings of {', '.join(d.serial for d in unread)} not read yet",
                key="balancing_unread", devices=", ".join(d.name or d.serial for d in unread),
            )
        delta = proposal.delta
        targets = []
        for dev in self.radiators(members):
            current = int(dev.config.get(VALVE_KEY, MAX_LIMIT))
            value = max(MIN_LIMIT, min(MAX_LIMIT, current + delta))
            # Only radiators that move the wanted way: no telegram for an unchanged value,
            # and a step down never opens a radiator that is below the minimum.
            if (value - current) * delta > 0:
                targets.append((dev, value))
        if not targets:
            raise FrameError(f"no radiator of {room} can take the step", key="balancing_no_step")
        low, high = self.room_bounds(members)
        old = low if delta > 0 else high
        new = max(MIN_LIMIT, min(MAX_LIMIT, old + delta))
        for dev, value in targets:
            self._written[dev.serial] = value
            hub.set_config_set(dev.address, KIND_VALVE, {VALVE_KEY: value})
        self.control(room).record(now, old, new, source, proposal.reason)
        _LOGGER.info("Balancing: %s ventil_max %s -> %s (%s, %s)", room, old, new, proposal.reason, source)
        self._save_now()

    async def async_nightly(self, now: Any) -> None:
        """Hourly; in automatic mode one room a night between 2 and 5 o'clock."""
        if self.mode != MODE_AUTO or self.coordinator.hub is None:
            return
        local = dt_util.as_local(now)
        if local.hour not in NIGHT_HOURS:
            return
        night = local.date().isoformat()
        if self.last_auto_night == night:
            return
        hub = self.coordinator.hub
        rooms = self.rooms()
        stamp = self.now()
        candidates = []
        for room, proposal in self.suggestions().items():
            members = rooms.get(room)
            if not members or not proposal.delta or self.control(room).may_step(stamp):
                continue
            if self.unread(members):
                continue
            if any(hub.airtime_of(d.address) >= AIRTIME_LIMIT_S for d in self.radiators(members)):
                continue
            order = REASON_ORDER.index(proposal.reason) if proposal.reason in REASON_ORDER else len(REASON_ORDER)
            candidates.append((order, room))
        if not candidates:
            return
        _order, room = min(candidates)
        try:
            self.apply(room, source=MODE_AUTO)
        except FrameError as err:
            _LOGGER.warning("Balancing: automatic step for %s not written: %s", room, err)
            return
        self.last_auto_night = night
        self._save_now()

    # -- page --
    def table(self) -> list[dict[str, Any]]:
        """One row per room for the page section "Abgleich"."""
        devices = dr.async_get(self.hass)
        areas = ar.async_get(self.hass)
        entry_id = self.coordinator.entry.entry_id
        now = self.now()
        proposals = self.suggestions()
        rows = []
        for room, members in self.rooms().items():
            lead = members[0]
            entry = find_device(devices, entry_id, (DOMAIN, lead.serial))
            area = areas.async_get_area(entry.area_id) if entry is not None and entry.area_id else None
            control = self.control(room)
            log = self.logs.get(room)
            stats = room_stats(log, now, control.since()) if log is not None else None
            proposal = proposals.get(room, Suggestion(0, None, "learning"))
            low, high = self.room_bounds(members)
            limit = high if proposal.delta < 0 else low
            hint = "unread" if self.unread(members) else proposal.hint
            rows.append({
                "room": room,
                "name": area.name if area is not None else (lead.name or lead.serial),
                "area_id": area.id if area is not None else None,
                "rises": [[e["t"], e["rise"]] for e in (log.events if log is not None else []) if e.get("rise") is not None],
                "kind": self.kind_of(members),
                "members": [d.name or d.serial for d in members],
                "events": stats.events if stats else 0,
                "days": len(log.days()) if log is not None else 0,
                "rise": stats.rise if stats else None,
                "minutes": stats.minutes if stats else None,
                "not_reached": stats.not_reached if stats else None,
                "steady": stats.steady if stats else None,
                "limit": limit,
                "suggested": max(MIN_LIMIT, min(MAX_LIMIT, limit + proposal.delta)) if proposal.delta else None,
                "reason": proposal.reason,
                "hint": hint,
                "blocked": control.may_step(now),
                "history": [dict(s) for s in control.steps],
            })
        return sorted(rows, key=lambda r: str(r["name"]).casefold())

    def summary(self) -> dict[str, Any]:
        """Mode, the house's medians (as the suggestions compare) and the rooms: for the
        graphic on the page and the balancing card."""
        med_rise, med_steady = house_medians(self._compared_stats(self.rooms()))
        return {"mode": self.mode, "median_rise": med_rise, "median_steady": med_steady, "rooms": self.table()}


    def set_excluded(self, room: str, value: bool) -> None:
        self.control(room).excluded = bool(value)
        self._save_now()

    def unfreeze(self, room: str) -> None:
        self.control(room).unfreeze()
        self._save_now()

    def on_replace(self, old_serial: str, new_serial: str) -> None:
        """A swapped device (#29) keeps the room's data. The hub writes the old device's
        settings into the new one: that ventil_max is marked as ours, so the write-back is no
        change by hand; the new device keeps its own last seen value."""
        for table in (self.logs, self.controls):
            if old_serial in table:
                table[new_serial] = table.pop(old_serial)  # type: ignore[index]
        seen = self._seen.pop(old_serial, None)
        self._written.pop(old_serial, None)
        if seen is not None:
            self._written[new_serial] = seen[0]
        self._save_now()
