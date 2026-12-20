"""Climate entities for MAX! thermostats."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    PRESET_AWAY,
    PRESET_BOOST,
    PRESET_COMFORT,
    PRESET_ECO,
    PRESET_NONE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .errors import invalid, translated
from .const import DOMAIN, CONF_AWAY_HOURS, CONF_AWAY_TEMPERATURE, DEFAULT_AWAY_HOURS, DEFAULT_AWAY_TEMPERATURE
from .entity import MaxCulEntity
from .migration import unique_id
from .permissions import user_allowed_flags
from .protocol.hub import link_status, room_of
from .protocol.messages import (
    MAX_TEMPERATURE,
    OFF_TEMPERATURE,
    FrameError,
    DeviceType,
    Mode,
    normalize_temperature,
    round_until,
)

DEFAULT_ON_TEMPERATURE = 21.0


def _local_now() -> datetime:
    """HA local wall-clock time, naive (MAX! end times carry no zone)."""
    return dt_util.now().replace(tzinfo=None)


def _away_end(end: datetime) -> datetime:
    """Round the end time up to MAX! resolution; the rounded value must lie ahead."""
    rounded = round_until(end)
    if rounded <= _local_now():
        raise invalid("end_time_not_future")
    return rounded


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        MaxClimate(coordinator, d) for d in coordinator.hub.devices.values() if d.is_climate
    )


class MaxClimate(MaxCulEntity, ClimateEntity):
    _shows_source = True
    # HA 2026.11 reads temperatures from the native_* members and logs a deprecation for
    # classes that only provide the old names (removal in 2027.11). The old names stay as
    # aliases for HA < 2026.11 (hacs.json); with both present, HA 2026.11 keeps quiet.
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_target_temperature_step = 0.5
    _attr_min_temp = OFF_TEMPERATURE
    _attr_max_temp = MAX_TEMPERATURE
    _attr_hvac_modes = [HVACMode.HEAT, HVACMode.AUTO, HVACMode.OFF]
    _attr_preset_modes = [PRESET_NONE, PRESET_COMFORT, PRESET_ECO, PRESET_BOOST, PRESET_AWAY]
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.PRESET_MODE
        | ClimateEntityFeature.TURN_OFF
        | ClimateEntityFeature.TURN_ON
    )

    # For the thermostat card; large (week program) or rarely changing, not for the recorder.
    _unrecorded_attributes = frozenset(
        {
            "fenster", "raum", "wochenprogramm", "wochenprogramm_schreibt", "wochenprogramm_fehler",
            "einstellungen_frei", "wochenprogramm_frei",
        }
    )

    def __init__(self, coordinator, device) -> None:
        super().__init__(coordinator, device, "climate", None)

    def _entity_id(self, domain: str, serial: str, key: str) -> str | None:
        return er.async_get(self.hass).async_get_entity_id(domain, DOMAIN, unique_id(serial, key))

    def _card_attributes(self) -> dict[str, Any]:
        """What the thermostat card shows: window contacts of the device and of its room,
        the room's thermostats, the stored week program and the user permissions."""
        dev = self.device
        devices = self.coordinator.hub.devices
        by_serial = {d.serial: d for d in devices.values()}
        room = room_of(devices, dev)
        contacts: list[str] = []
        for member in (dev, *room):
            for serial in link_status(devices, member).partners:
                other = by_serial.get(serial)
                if other is not None and other.device_type is DeviceType.SHUTTER_CONTACT:
                    entity_id = self._entity_id("binary_sensor", serial, "state")
                    if entity_id and entity_id not in contacts:
                        contacts.append(entity_id)
        config, week = user_allowed_flags(self.coordinator.entry)
        return {
            "fenster": sorted(contacts),
            "raum": [e for e in (self._entity_id("climate", d.serial, "climate") for d in room) if e],
            # Copies: the hub changes these in place, a shared object would make the new
            # state equal the old one and the frontend would never get the change.
            "wochenprogramm": {day: [dict(p) for p in points] for day, points in dev.week_profile.items()},
            "wochenprogramm_schreibt": list(dev.week_profile_writing),
            "wochenprogramm_fehler": None if dev.week_profile_error is None else dict(dev.week_profile_error),
            "einstellungen_frei": config,
            "wochenprogramm_frei": week,
        }

    @property
    def native_current_temperature(self) -> float | None:
        return self.device.measured

    @property
    def native_target_temperature(self) -> float | None:
        return self.device.target

    current_temperature = native_current_temperature  # HA < 2026.11
    target_temperature = native_target_temperature  # HA < 2026.11

    @property
    def hvac_modes(self) -> list[HVACMode]:
        """A virtual wall thermostat offers automatic mode only with a complete week
        program (each room temperature telegram sets the thermostats' target)."""
        dev = self.device
        if (
            dev.virtual
            and dev.device_type is DeviceType.WALL_THERMOSTAT
            and not self.coordinator.hub.virtual.program_known(dev.address)
        ):
            return [HVACMode.HEAT, HVACMode.OFF]
        return self._attr_hvac_modes

    @property
    def hvac_mode(self) -> HVACMode | None:
        mode = self.device.mode
        if mode is None:
            return None
        if mode is Mode.AUTO:
            return HVACMode.AUTO
        if mode is Mode.MANUAL and self.device.target == OFF_TEMPERATURE:
            return HVACMode.OFF
        return HVACMode.HEAT

    @property
    def hvac_action(self) -> HVACAction | None:
        if not self.device.is_heating_thermostat:
            return None
        if self.hvac_mode is HVACMode.OFF:
            return HVACAction.OFF
        return HVACAction.HEATING if (self.device.valve or 0) > 0 else HVACAction.IDLE

    @property
    def preset_mode(self) -> str:
        if self.device.mode is Mode.BOOST:
            return PRESET_BOOST
        if self.device.mode is Mode.TEMPORARY:
            return PRESET_AWAY
        dev = self.device
        if (
            dev.mode in (Mode.MANUAL, Mode.AUTO)
            and dev.target is not None
            and dev.target != dev.window_open_temperature
        ):
            # Manual or auto on the stored comfort/eco value: what the device's own buttons
            # and FHEM do (SetTemperature with that value); a choice made in Auto sticks.
            # An open window wins.
            if dev.target == dev.config.get("komfort"):
                return PRESET_COMFORT
            if dev.target == dev.config.get("eco"):
                return PRESET_ECO
        return PRESET_NONE

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        dev = self.device
        attrs: dict[str, Any] = {
            "id": dev.serial,
            "ausstehend": dev.pending_target,
            "ausstehend_modus": None if dev.pending_mode is None else dev.pending_mode.name.lower(),
            "bis": None if dev.until is None else dev.until.replace(tzinfo=dt_util.get_default_time_zone()).isoformat(),
            # The integration's away temperature (options): the house card's default, readable
            # without admin rights.
            "abwesend_temperatur": self._away_temperature(),
        }
        if self.device.is_heating_thermostat:
            attrs["valve"] = self.device.valve
        attrs.update(self._card_attributes())
        return attrs

    def _base_target(self) -> float | None:
        """Target a mode/preset change builds on: a queued command beats the report."""
        dev = self.device
        if dev.has_pending and dev.pending_target is not None:
            return dev.pending_target
        return dev.target

    def _base_mode(self) -> Mode | None:
        """Mode a mode/preset change starts from: a queued command beats the report."""
        dev = self.device
        return dev.pending_mode if dev.has_pending else dev.mode

    def _setpoint_mode(self) -> Mode:
        """Mode a new setpoint goes out with: in automatic mode it holds until the week
        program's next switch point and the device stays in Auto (as at its handwheel);
        otherwise it is manual (permanent). Away and boost end in manual, as before. In the
        room of a virtual wall thermostat without a known week program there is no
        automatic mode (a member may report AUTO for a moment): manual."""
        if self._base_mode() is not Mode.AUTO:
            return Mode.MANUAL
        virtual = self.coordinator.hub.virtual
        if virtual.in_room(self._address) and not virtual.program_known(self._address):
            return Mode.MANUAL
        return Mode.AUTO

    def _comfort(self) -> float:
        """Comfort temperature to return to: the last manual one (HA or device), else the
        configured comfort temperature, else the default."""
        if self.device.last_comfort is not None:
            return self.device.last_comfort
        configured = self.device.config.get("komfort")
        if configured is not None:
            return float(configured)
        return DEFAULT_ON_TEMPERATURE

    def _configured(self, key: str) -> float:
        value = self.device.config.get(key)
        if value is None:
            raise invalid("invalid_value")
        return float(value)

    def _send(
        self, temperature: float | None, mode: Mode, until: datetime | None = None, *, comfort: bool = True
    ) -> None:
        assert self.coordinator.hub is not None
        try:
            self.coordinator.hub.set_temperature(self._address, temperature, mode, until=until)
        except FrameError as err:
            raise translated(err, ServiceValidationError) from err
        if comfort and mode is Mode.MANUAL and temperature is not None:
            # Only manual targets are comfort values (not boost, away or auto).
            sent = normalize_temperature(temperature)
            if sent > OFF_TEMPERATURE:
                self.device.last_comfort = sent

    def _away_temperature(self) -> float:
        return float(self.coordinator.entry.options.get(CONF_AWAY_TEMPERATURE, DEFAULT_AWAY_TEMPERATURE))

    async def async_set_away(self, until: datetime, temperature: float | None = None) -> None:
        """Service eq3_max.set_away: mode TEMPORARY until the given local time."""
        end = dt_util.as_local(until).replace(tzinfo=None) if until.tzinfo is not None else until
        self._send(self._away_temperature() if temperature is None else float(temperature), Mode.TEMPORARY, _away_end(end))

    async def async_set_temperature(self, **kwargs: Any) -> None:
        temperature = kwargs.get(ATTR_TEMPERATURE)
        hvac_mode = kwargs.get(ATTR_HVAC_MODE)
        if hvac_mode == HVACMode.AUTO and temperature is not None:
            # Back to the program; the temperature holds until its next switch point.
            self._send(float(temperature), Mode.AUTO)
            return
        if hvac_mode in (HVACMode.OFF, HVACMode.AUTO) or (hvac_mode is not None and temperature is None):
            await self.async_set_hvac_mode(hvac_mode)
            return
        if temperature is None:
            return
        # hvac_mode heat asks for a permanent value; without one the device's mode decides.
        self._send(float(temperature), Mode.MANUAL if hvac_mode == HVACMode.HEAT else self._setpoint_mode())

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        if hvac_mode == HVACMode.OFF:
            self._send(OFF_TEMPERATURE, Mode.MANUAL)
        elif hvac_mode == HVACMode.AUTO:
            self._send(None, Mode.AUTO)
        elif self._base_mode() in (Mode.TEMPORARY, Mode.BOOST):
            # Away/boost targets are no comfort values: heat returns to the last manual one.
            self._send(self._comfort(), Mode.MANUAL)
        else:
            current = self._base_target()
            target = current if current is not None and current > OFF_TEMPERATURE else self._comfort()
            self._send(target, Mode.MANUAL)

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        if preset_mode == PRESET_AWAY:
            hours = int(self.coordinator.entry.options.get(CONF_AWAY_HOURS, DEFAULT_AWAY_HOURS))
            self._send(self._away_temperature(), Mode.TEMPORARY, _away_end(_local_now() + timedelta(hours=hours)))
            return
        if preset_mode == PRESET_COMFORT:
            self._send(self._configured("komfort"), self._setpoint_mode())
            return
        if preset_mode == PRESET_ECO:
            # Eco is a setback, no comfort value to return to after away/boost.
            self._send(self._configured("eco"), self._setpoint_mode(), comfort=False)
            return
        if preset_mode != PRESET_BOOST and self._base_mode() in (Mode.TEMPORARY, Mode.BOOST):
            self._send(self._comfort(), Mode.MANUAL)
            return
        if preset_mode == PRESET_NONE and self._setpoint_mode() is Mode.AUTO:
            # "None" in Auto drops a setpoint changed meanwhile: back to the week program.
            self._send(None, Mode.AUTO)
            return
        current = self._base_target()
        target = current if current is not None else self._comfort()
        mode = Mode.BOOST if preset_mode == PRESET_BOOST else Mode.MANUAL
        self._send(target, mode)

    async def async_turn_off(self) -> None:
        await self.async_set_hvac_mode(HVACMode.OFF)

    async def async_turn_on(self) -> None:
        await self.async_set_hvac_mode(HVACMode.HEAT)
