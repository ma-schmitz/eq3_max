"""eQ-3 MAX! integration."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.helpers import config_validation as cv

from .const import DOMAIN, PLATFORMS

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.device_registry import DeviceEntry

ACTIVE_PLATFORMS = PLATFORMS
# Set up from config entries only; async_setup just registers services and websocket commands.
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    from .services import async_setup_services  # noqa: PLC0415
    from .websocket_api import async_register_commands  # noqa: PLC0415

    async_setup_services(hass)
    async_register_commands(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    from homeassistant.exceptions import ConfigEntryError, ConfigEntryNotReady  # noqa: PLC0415
    from homeassistant.helpers import issue_registry as ir  # noqa: PLC0415

    from .const import DOMAIN  # noqa: PLC0415
    from .coordinator import MaxCulCoordinator  # noqa: PLC0415
    from .migration import (  # noqa: PLC0415
        BLOCKING_INTEGRATIONS,
        TAKEOVER_ISSUE,
        MigrationBlocked,
        async_prepare_entities,
        takeover_issue_id,
    )
    from .panel import async_register_panel  # noqa: PLC0415

    coordinator = MaxCulCoordinator(hass, entry)
    try:
        takeovers = async_prepare_entities(hass, entry, coordinator.identity_devices())
    except MigrationBlocked as err:
        issue_id = f"{err.integration}_active"
        ir.async_create_issue(
            hass,
            DOMAIN,
            issue_id,
            is_fixable=False,
            severity=ir.IssueSeverity.ERROR,
            translation_key=issue_id,
        )
        raise ConfigEntryError(str(err)) from err
    for integration in BLOCKING_INTEGRATIONS:
        ir.async_delete_issue(hass, DOMAIN, f"{integration}_active")
    if takeovers:
        # Entities of the predecessors (homematic, max_cul, maxcube) are never touched on our own: the
        # repair lists them, and only an admin confirming it hands them over (repairs.py).
        ir.async_create_issue(
            hass,
            DOMAIN,
            takeover_issue_id(entry.entry_id),
            is_fixable=True,
            severity=ir.IssueSeverity.WARNING,
            translation_key=TAKEOVER_ISSUE,
            translation_placeholders={
                "count": str(len(takeovers)),
                "entities": "\n".join(f"- `{t.old_id}` ({t.platform})" for t in takeovers),
            },
            data={"entry_id": entry.entry_id},
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, takeover_issue_id(entry.entry_id))
    try:
        await coordinator.async_start()
    except Exception as err:
        # Whatever already runs (a module's tasks, the port) stops with the failed start.
        await coordinator.async_stop()
        if isinstance(err, (OSError, ConnectionError)):
            raise ConfigEntryNotReady(f"CUL stick not ready: {err}") from err
        raise
    try:
        entry.runtime_data = coordinator
        entry.async_on_unload(entry.add_update_listener(_async_reload))
        await hass.config_entries.async_forward_entry_setups(entry, ACTIVE_PLATFORMS)
        coordinator.async_link_devices()
        await async_register_panel(hass, entry)
    except Exception:
        await coordinator.async_stop()
        raise
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    from .panel import async_unregister_panel  # noqa: PLC0415

    ok = await hass.config_entries.async_unload_platforms(entry, ACTIVE_PLATFORMS)
    if ok:
        async_unregister_panel(hass, entry)
        await entry.runtime_data.async_stop()
    return ok


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    from homeassistant.helpers import issue_registry as ir  # noqa: PLC0415

    from .migration import takeover_issue_id  # noqa: PLC0415

    ir.async_delete_issue(hass, DOMAIN, takeover_issue_id(entry.entry_id))
    from .coordinator import config_unknown_issue_id  # noqa: PLC0415

    ir.async_delete_issue(hass, DOMAIN, config_unknown_issue_id(entry.entry_id))
    if not [other for other in hass.config_entries.async_entries(DOMAIN) if other.entry_id != entry.entry_id]:
        # The last entry is gone: the dashboard resource of the card goes with it.
        from .card import async_unregister_card  # noqa: PLC0415

        await async_unregister_card(hass)


async def async_remove_config_entry_device(hass: HomeAssistant, entry: ConfigEntry, device_entry: DeviceEntry) -> bool:
    """Device page "delete": forget the device (no radio); never a radio module. A virtual
    device first has its partners let go of it: False while that runs, it then
    disappears by itself (coordinator._on_device_removed). Without a loaded entry there
    is no radio: it is forgotten like a real one."""
    from homeassistant.config_entries import ConfigEntryState  # noqa: PLC0415

    from .const import CONF_ADDRESS, CONF_DEVICES, DOMAIN  # noqa: PLC0415
    from .coordinator import async_forget_device  # noqa: PLC0415
    from .errors import translated  # noqa: PLC0415
    from .protocol.messages import FrameError  # noqa: PLC0415

    serials = {value for domain, value in device_entry.identifiers if domain == DOMAIN}
    # Radio modules (main: the address, extra: "address:id") go via the options.
    if any(serial == entry.data[CONF_ADDRESS] or serial.startswith(f"{entry.data[CONF_ADDRESS]}:") for serial in serials):
        return False
    virtual = [item for item in entry.data[CONF_DEVICES] if item.get("serial") in serials and item.get("virtual")]
    if virtual and entry.state is ConfigEntryState.LOADED:
        hub = entry.runtime_data.hub
        try:
            # A list, not a generator: every removal starts, even after a False.
            return all([hub.virtual.remove(item["address"]) for item in virtual])
        except FrameError as err:
            raise translated(err) from err
    for serial in serials:
        async_forget_device(hass, entry, serial)
    return True


async def _async_reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    # Data changes (new device) schedule their own reload from the coordinator once
    # the PairPong is off the air; here only changed options the hub is built with
    # trigger a reload (away values are read at call time).
    from .const import RELOAD_OPTIONS  # noqa: PLC0415

    old = entry.runtime_data.options
    if all(entry.options.get(key, default) == old.get(key, default) for key, default in RELOAD_OPTIONS.items()):
        # Options read at call time (away values, user permissions): the thermostats show
        # the permissions as attributes, so they write their state again.
        from homeassistant.helpers.dispatcher import async_dispatcher_send  # noqa: PLC0415

        from .const import SIGNAL_PANEL_UPDATE, signal_update  # noqa: PLC0415

        for address in list(entry.runtime_data.hub.devices):
            async_dispatcher_send(hass, signal_update(entry.entry_id), address)
        # The page shows options too (targets as "On"/"Off").
        async_dispatcher_send(hass, SIGNAL_PANEL_UPDATE)
        return
    await hass.config_entries.async_reload(entry.entry_id)
