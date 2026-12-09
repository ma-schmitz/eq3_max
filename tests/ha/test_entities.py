from homeassistant.const import ATTR_ENTITY_ID

from .conftest import FK, HT, PB


async def push(hass, hub, address, **values):
    dev = hub.devices[address]
    for k, v in values.items():
        setattr(dev, k, v)
    hub.on_update(dev)
    await hass.async_block_till_done()


async def test_valve_rssi_lowbat_funkfehler(hass, setup_entry, fake_hub):
    hub = fake_hub.last
    await push(hass, hub, HT, valve=35, rssi=-61.5, battery_low=True, rf_error=False, command_failed=True, locked=False, last_seen=1_760_000_000.0)
    assert hass.states.get("sensor.ht_bad_unten_ventil").state == "35"
    assert hass.states.get("sensor.ht_bad_unten_rssi").state == "-61.5"
    assert hass.states.get("binary_sensor.ht_bad_unten_lowbat").state == "on"
    assert hass.states.get("binary_sensor.ht_bad_unten_funkfehler").state == "on"
    assert hass.states.get("binary_sensor.ht_bad_unten_gesperrt").state == "off"
    assert hass.states.get("sensor.ht_bad_unten_zuletzt_gemeldet").state.startswith("2025-10-09")


async def test_window_contact(hass, setup_entry, fake_hub):
    await push(hass, fake_hub.last, FK, window_open=True)
    st = hass.states.get("binary_sensor.fk_schlafzimmer_state")
    assert st.state == "on" and st.attributes["device_class"] == "window"


async def test_button_event(hass, setup_entry, fake_hub):
    hub = fake_hub.last
    hub.on_button(hub.devices[PB], "eco")
    await hass.async_block_till_done()
    st = hass.states.get("event.taster")
    assert st.attributes["event_type"] == "eco"
    assert st.attributes["event_types"] == ["auto", "eco"]


async def test_hub_entities_and_pairing_button(hass, setup_entry, fake_hub):
    hub = fake_hub.last
    hub.airtime_last_hour = 12.345
    hub.queue_length = 2
    hub.on_update(None)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.eq3_max_sendezeit_1h").state == "12.3"
    assert hass.states.get("sensor.eq3_max_warteschlange").state == "2"
    assert hass.states.get("binary_sensor.eq3_max_verbunden").state == "on"
    await hass.services.async_call("button", "press", {ATTR_ENTITY_ID: "button.eq3_max_anlernen"}, blocking=True)
    assert hub.pairing == 60


async def test_hub_device_name(hass, setup_entry, fake_hub):
    from homeassistant.helpers import device_registry as dr

    from custom_components.eq3_max.const import DOMAIN

    hub_device = dr.async_get(hass).async_get_device(identifiers={(DOMAIN, "C0FFEE")})
    assert hub_device.name == "eQ-3 MAX! radio module"  # translated, test system runs in English
    assert hub_device.manufacturer == "busware / culfw"


async def test_diagnostics(hass, setup_entry, fake_hub):
    from custom_components.eq3_max.diagnostics import async_get_config_entry_diagnostics

    data = await async_get_config_entry_diagnostics(hass, setup_entry)
    assert data["version"] == "V 1.66 nanoCUL868"
    assert data["devices"][str(HT)]["serial"] == "MEQ9000007"


# --- Block 3: Verknuepfungen ---

async def test_links_sensor_counts_complete_pairs_and_lists_pending(hass, setup_entry, fake_hub):
    from homeassistant.helpers import entity_registry as er

    from .conftest import WT

    hub = fake_hub.last
    st = hass.states.get("sensor.ht_bad_unten_verknuepfungen")
    assert st.state == "0" and st.attributes["partner"] == [] and st.attributes["ausstehend"] == []
    assert er.async_get(hass).async_get("sensor.ht_bad_unten_verknuepfungen").entity_category == "diagnostic"
    for entity_id in ("sensor.fk_schlafzimmer_verknuepfungen", "sensor.taster_verknuepfungen",
                      "sensor.wt_wohnzimmer_verknuepfungen"):
        assert hass.states.get(entity_id) is not None
    hub.devices[HT].links = ["NEQ9000011", "NEQ9000010"]
    hub.devices[WT].links = ["MEQ9000007"]
    hub.devices[FK].set_link_op("MEQ9000007", HT, 1, "add", "wartet auf Ger\u00e4t")
    hub.on_update(hub.devices[HT])
    await hass.async_block_till_done()
    st = hass.states.get("sensor.ht_bad_unten_verknuepfungen")
    assert st.state == "1"
    assert st.attributes["partner"] == ["wt-wohnzimmer"]
    assert st.attributes["ausstehend"] == [
        "fk-schlafzimmer: wartet auf Fensterkontakt \u2013 bitte Anlerntaste kurz dr\u00fccken (oder Fenster \u00f6ffnen und schlie\u00dfen)"
    ]


async def test_entity_names_follow_the_language_ids_do_not(hass, setup_entry, fake_hub):
    """Names come from the translations; entity_ids are built from device name and key,
    so automations and the documentation use the same ids in every language."""
    import json
    from pathlib import Path

    from custom_components.eq3_max.const import DOMAIN

    assert hass.states.get("sensor.ht_bad_unten_ventil").attributes["friendly_name"] == "ht-bad-unten Valve"
    assert hass.states.get("binary_sensor.ht_bad_unten_funkfehler").attributes["friendly_name"] == "ht-bad-unten Radio error"
    assert hass.states.get("climate.ht_bad_unten").attributes["friendly_name"] == "ht-bad-unten"
    assert hass.states.get("sensor.eq3_max_sendezeit_1h").attributes["friendly_name"].endswith("Airtime 1h")
    base = Path(__file__).parents[2] / "custom_components" / DOMAIN
    en = json.loads((base / "translations/en.json").read_text())["entity"]
    de = json.loads((base / "translations/de.json").read_text())["entity"]
    assert json.loads((base / "strings.json").read_text())["entity"] == en
    assert {p: set(v) for p, v in en.items()} == {p: set(v) for p, v in de.items()}
    assert de["sensor"]["ventil"]["name"] == "Ventil" and de["binary_sensor"]["funkfehler"]["name"] == "Funkfehler"
    # Every entity with a name of its own has a translation.
    from homeassistant.helpers import entity_registry as er

    for entry in er.async_entries_for_config_entry(er.async_get(hass), setup_entry.entry_id):
        if entry.translation_key is not None:
            assert entry.translation_key in en[entry.domain], entry.entity_id


async def test_window_keeps_its_change_time_across_reload(hass, entry, fake_hub, hass_storage):
    """A reload (or restart) must not make every window look "just closed": heating
    schedules that wait for a window to stay closed would skip their setback."""
    from datetime import datetime, timezone

    from custom_components.eq3_max.const import DOMAIN

    from .conftest import FK

    changed = datetime(2026, 11, 14, 8, 0, tzinfo=timezone.utc).timestamp()
    key = f"{DOMAIN}.devices.{entry.entry_id}"
    hass_storage[key] = {
        "version": 1, "minor_version": 1, "key": key,
        "data": {"devices": {str(FK): {"address": FK, "serial": "NEQ9000010", "device_type": 4,
                                       "window_open": False, "window_changed_at": changed}}},
    }
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    eid = "binary_sensor.fk_schlafzimmer_state"
    assert hass.states.get(eid).state == "off"
    assert hass.states.get(eid).last_changed.timestamp() == changed
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(eid).state == "off"
    assert hass.states.get(eid).last_changed.timestamp() == changed


async def test_measured_temperature_sensor(hass, setup_entry, fake_hub):
    """#23: the measured temperature as a sensor of its own, so it can be a room's
    temperature. On for wall thermostats, off by default for radiator thermostats."""
    from homeassistant.helpers import entity_registry as er

    from .conftest import WT

    await push(hass, fake_hub.last, WT, measured=21.4)
    st = hass.states.get("sensor.wt_wohnzimmer_temperatur")
    assert st.state == "21.4"
    assert st.attributes["device_class"] == "temperature" and st.attributes["unit_of_measurement"] == "°C"
    assert st.attributes["state_class"] == "measurement"
    ht = er.async_get(hass).async_get("sensor.ht_bad_unten_temperatur")
    assert ht is not None and ht.disabled_by is er.RegistryEntryDisabler.INTEGRATION
    assert hass.states.get("sensor.ht_bad_unten_temperatur") is None
    assert er.async_get(hass).async_get("sensor.fk_schlafzimmer_temperatur") is None


async def test_heat_demand(hass, setup_entry, fake_hub):
    from homeassistant.helpers import area_registry as ar
    from homeassistant.helpers import device_registry as dr

    from custom_components.eq3_max.const import DOMAIN

    hub = fake_hub.last
    state = hass.states.get("sensor.eq3_max_waermebedarf")
    assert state.state == "unknown"  # no valve reported yet
    area = ar.async_get(hass).async_create("Bad")
    devices = dr.async_get(hass)
    serial = hub.devices[HT].serial
    device = devices.async_get_device(identifiers={(DOMAIN, serial)})
    devices.async_update_device(device.id, area_id=area.id)
    await push(hass, hub, HT, valve=35)
    state = hass.states.get("sensor.eq3_max_waermebedarf")
    assert state.state == "35" and state.attributes["unit_of_measurement"] == "%"
    assert state.attributes["mittel"] == 35 and state.attributes["offen"] == 1
    assert state.attributes["bereiche"] == {"Bad": 35}
    await push(hass, hub, HT, valve=0)
    state = hass.states.get("sensor.eq3_max_waermebedarf")
    assert (state.state, state.attributes["offen"]) == ("0", 0)
