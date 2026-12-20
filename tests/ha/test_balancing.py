"""Hydraulic balancing light (#30): the manager inside Home Assistant."""

from datetime import timedelta

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.eq3_max.balancing_manager import BalancingManager
from custom_components.eq3_max.const import CONF_ADDRESS, CONF_DEVICES, CONF_PORT, DOMAIN
from custom_components.eq3_max.protocol.devices import MaxDevice
from custom_components.eq3_max.protocol.messages import DeviceType, Mode

WT, HT1, HT2, HT3 = 0x1590B4, 0xA1B005, 0xA1B006, 0xA1B012
S_WT, S_HT1, S_HT2, S_HT3 = "NEQ9000011", "MEQ9000007", "MEQ9000025", "MEQ9000026"


def make_entry(options=None):
    devices = [
        MaxDevice(WT, S_WT, DeviceType.WALL_THERMOSTAT, name="Wohnzimmer").identity_dict(),
        MaxDevice(HT1, S_HT1, DeviceType.HEATING_THERMOSTAT, name="Wohnzimmer HK").identity_dict(),
        MaxDevice(HT2, S_HT2, DeviceType.HEATING_THERMOSTAT, name="Bad").identity_dict(),
        MaxDevice(HT3, S_HT3, DeviceType.HEATING_THERMOSTAT, name="Küche").identity_dict(),
    ]
    return MockConfigEntry(
        domain=DOMAIN, unique_id="C0FFEE", title="eQ-3 MAX! C0FFEE", options=options or {},
        data={CONF_PORT: "/dev/serial/by-path/usb-0:13", CONF_ADDRESS: "C0FFEE", CONF_DEVICES: devices},
    )


async def start(hass, fake_hub, options=None):
    entry = make_entry(options)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    hub = fake_hub.last
    hub.devices[WT].links = [S_HT1]
    hub.devices[HT1].links = [S_WT]
    return entry, hub, entry.runtime_data.balancing


async def push(hass, hub, address, **values):
    dev = hub.devices[address]
    for k, v in values.items():
        setattr(dev, k, v)
    hub.on_update(dev)
    await hass.async_block_till_done()


async def heat_up(hass, hub, freezer):
    """The living room jumps from 17 to 21 °C and warms 1 K/h; the bath heats meanwhile."""
    await push(hass, hub, HT2, valve=50, target=21.0, mode=Mode.AUTO)
    await push(hass, hub, WT, target=17.0, measured=18.0, mode=Mode.AUTO)
    await push(hass, hub, WT, target=21.0)
    for i in range(1, 52):
        freezer.tick(timedelta(minutes=5))
        await push(hass, hub, HT1, valve=40)
        await push(hass, hub, WT, measured=min(21.0, 18.0 + i * 5 / 60))


async def test_rooms_wall_and_lone_radiators(hass, fake_hub):
    _entry, _hub, mgr = await start(hass, fake_hub, {"balancing": "suggest"})
    rooms = mgr.rooms()
    assert {k: [d.serial for d in v] for k, v in rooms.items()} == {
        S_WT: [S_WT, S_HT1], S_HT2: [S_HT2], S_HT3: [S_HT3],
    }


async def test_update_feeds_room_log(hass, fake_hub, freezer):
    _entry, hub, mgr = await start(hass, fake_hub, {"balancing": "suggest"})
    await heat_up(hass, hub, freezer)
    events = mgr.logs[S_WT].events
    assert len(events) == 1
    assert events[0]["reached"] is True and events[0]["minutes"] == 170
    assert mgr.logs[S_WT].kind == "wall" and mgr.logs[S_HT2].kind == "valve"


async def test_off_collects_nothing(hass, fake_hub, freezer):
    _entry, hub, mgr = await start(hass, fake_hub)
    await heat_up(hass, hub, freezer)
    assert mgr.logs == {}


async def test_store_roundtrip_keeps_logs_and_controls(hass, fake_hub, freezer):
    entry, hub, mgr = await start(hass, fake_hub, {"balancing": "suggest"})
    await heat_up(hass, hub, freezer)
    mgr.set_excluded(S_HT3, True)
    await mgr.async_save()
    again = BalancingManager(hass, entry.runtime_data)
    await again.async_load()
    assert again.logs[S_WT].events == mgr.logs[S_WT].events
    assert again.controls[S_HT3].excluded is True


async def test_manual_change_locks_room(hass, fake_hub):
    _entry, hub, mgr = await start(hass, fake_hub, {"balancing": "suggest"})
    ht = hub.devices[HT2]
    ht.config["ventil_max"] = 100
    ht.config_source["ventil_max"] = "gemeldet"
    await push(hass, hub, HT2, valve=10)
    assert mgr.control(S_HT2).may_step(mgr.now()) is None
    hub.set_config_set(HT2, "valve", {"ventil_max": 80})
    hub.ack_config(HT2, "valve")
    await hass.async_block_till_done()
    assert mgr.control(S_HT2).may_step(mgr.now()) == "manual"


async def test_reading_back_a_factory_value_is_no_manual_change(hass, fake_hub):
    _entry, hub, mgr = await start(hass, fake_hub, {"balancing": "suggest"})
    ht = hub.devices[HT3]
    ht.config["ventil_max"] = 100
    ht.config_source["ventil_max"] = "werksvorgabe"
    await push(hass, hub, HT3, valve=10)
    ht.config["ventil_max"] = 70
    ht.config_source["ventil_max"] = "gemeldet"
    await push(hass, hub, HT3, valve=10)
    assert mgr.control(S_HT3).may_step(mgr.now()) is None


async def test_replace_moves_room_without_lock(hass, fake_hub, freezer):
    _entry, hub, mgr = await start(hass, fake_hub, {"balancing": "suggest"})
    await heat_up(hass, hub, freezer)
    before = mgr.logs[S_HT2].to_dict()
    mgr.control(S_HT2).record(mgr.now(), 100, 90, "manual_apply", "fast")
    mgr.on_replace(S_HT2, "MEQ9999999")
    assert S_HT2 not in mgr.logs and mgr.logs["MEQ9999999"].to_dict() == before
    assert mgr.control("MEQ9999999").steps[-1]["new"] == 90
    assert mgr.control("MEQ9999999").may_step(mgr.now() + 8 * 86400) is None


# --- applying (Task 5) ------------------------------------------------------------------------

from datetime import datetime  # noqa: E402

from homeassistant.util import dt as dt_util  # noqa: E402

from custom_components.eq3_max.balancing import RoomLog  # noqa: E402
from custom_components.eq3_max.protocol.messages import FrameError  # noqa: E402

VALVE_KEYS = ("boost_dauer", "boost_ventil", "entkalkung_tag", "entkalkung_stunde", "ventil_max", "ventil_offset")


def known_valve_set(dev, limit):
    """The valve set as read from the device: nothing assumed."""
    dev.config.update({"boost_dauer": 5, "boost_ventil": 80, "entkalkung_tag": "Samstag", "entkalkung_stunde": 12,
                       "ventil_max": limit, "ventil_offset": 0})
    for key in VALVE_KEYS:
        dev.config_source[key] = "gemeldet"


def steady(mgr, room, kind, value):
    log = RoomLog(kind)
    log.day_valves = [["d", value, mgr.now()]]
    mgr.logs[room] = log


async def ready(hass, fake_hub, options, *, wt_steady=80, ht3_steady=30):
    entry, hub, mgr = await start(hass, fake_hub, options)
    for addr, limit in ((HT1, 70), (HT2, 100), (HT3, 100)):
        known_valve_set(hub.devices[addr], limit)
        await push(hass, hub, addr, valve=20)
    steady(mgr, S_WT, "wall", wt_steady)
    steady(mgr, S_HT2, "valve", 30)
    steady(mgr, S_HT3, "valve", ht3_steady)
    hub.commands.clear()
    return entry, hub, mgr


def written(hub):
    return [(a, v["ventil_max"]) for (kind, a, k, v) in hub.commands if kind == "config_set" and k == "valve"]


async def test_apply_writes_valve_max_on_all_radiators(hass, fake_hub):
    _entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    assert mgr.suggestions()[S_WT].delta == 10
    mgr.apply(S_WT)
    assert written(hub) == [(HT1, 80)]
    step = mgr.control(S_WT).steps[-1]
    assert (step["old"], step["new"], step["source"], step["reason"]) == (70, 80, "manual_apply", "steady_high")
    hub.ack_config(HT1, "valve")
    await hass.async_block_till_done()
    assert mgr.control(S_WT).may_step(mgr.now()) == "week"        # eigenes Schreiben: keine Handsperre


async def test_apply_refuses_unread_set(hass, fake_hub):
    _entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    hub.devices[HT1].config_source["entkalkung_tag"] = "werksvorgabe"
    with pytest.raises(FrameError) as err:
        mgr.apply(S_WT)
    assert err.value.key == "balancing_unread"
    assert written(hub) == []


async def test_apply_refuses_when_locked(hass, fake_hub):
    _entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    mgr.control(S_WT).record(mgr.now(), 60, 70, "auto", "slow")
    with pytest.raises(FrameError) as err:
        mgr.apply(S_WT)
    assert err.value.key == "balancing_blocked"
    with pytest.raises(FrameError) as err:
        mgr.apply(S_HT2)                                           # kein Vorschlag
    assert err.value.key == "balancing_no_step"


def local(hour, day=21):
    return datetime(2026, 12, day, hour, 17, tzinfo=dt_util.get_default_time_zone())


async def test_nightly_auto_one_room_per_night(hass, fake_hub):
    _entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "auto"}, ht3_steady=12)
    await mgr.async_nightly(local(2))
    await mgr.async_nightly(local(3))
    assert len(written(hub)) == 1
    steady(mgr, S_WT, "wall", 30)                 # neue Daten nach dem Schritt des Wohnzimmers
    await mgr.async_nightly(local(2, day=22))
    assert len(written(hub)) == 2
    assert {a for a, _ in written(hub)} == {HT1, HT3}
    assert mgr.control(S_HT3).steps[-1]["source"] == "auto"


async def test_nightly_respects_hours_mode_and_airtime(hass, fake_hub):
    _entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "auto"})
    await mgr.async_nightly(local(12))
    await mgr.async_nightly(local(5))
    assert written(hub) == []
    hub.airtime_last_hour = 20.0
    await mgr.async_nightly(local(2))
    assert written(hub) == []
    hub.airtime_last_hour = 0.0
    hass.config_entries.async_update_entry(_entry, options={"balancing": "suggest"})
    await hass.async_block_till_done()
    await mgr.async_nightly(local(2, day=23))
    assert written(hub) == []


# --- sensor and page (Task 6) -------------------------------------------------------------------


async def test_heat_demand_sensor(hass, fake_hub):
    _entry, hub, _mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    await push(hass, hub, HT1, valve=70)          # Wohnzimmer HK steht am Limit 70
    await push(hass, hub, HT2, valve=40)
    await push(hass, hub, HT3, valve=10)
    st = hass.states.get("sensor.eq3_max_waermebedarf")
    assert st.state == "70"
    assert st.attributes["am_limit"] == ["Wohnzimmer HK"]
    assert st.attributes["median"] == 40


async def call(client, **msg):
    await client.send_json_auto_id(msg)
    return await client.receive_json()


async def test_ws_balancing_table(hass, fake_hub, hass_ws_client):
    entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    hub.devices[HT2].config_source["boost_dauer"] = "werksvorgabe"
    client = await hass_ws_client(hass)
    reply = await call(client, type="eq3_max/balancing", entry_id=entry.entry_id)
    assert reply["success"], reply
    result = reply["result"]
    assert result["mode"] == "suggest"
    rows = {r["room"]: r for r in result["rooms"]}
    assert set(rows) == {S_WT, S_HT2, S_HT3}
    wt = rows[S_WT]
    assert (wt["name"], wt["kind"], wt["members"]) == ("Wohnzimmer", "wall", ["Wohnzimmer", "Wohnzimmer HK"])
    assert (wt["limit"], wt["suggested"], wt["reason"], wt["blocked"], wt["history"]) == (70, 80, "steady_high", None, [])
    assert wt["steady"] == 80 and wt["days"] == 1
    assert rows[S_HT2]["hint"] == "unread"
    assert rows[S_HT3]["suggested"] is None


async def test_ws_apply_and_errors(hass, fake_hub, hass_ws_client):
    entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    client = await hass_ws_client(hass)
    reply = await call(client, type="eq3_max/balancing/apply", entry_id=entry.entry_id, room=S_WT)
    assert reply["success"], reply
    assert written(hub) == [(HT1, 80)]
    reply = await call(client, type="eq3_max/balancing/apply", entry_id=entry.entry_id, room=S_WT)
    assert not reply["success"] and reply["error"]["translation_key"] == "balancing_blocked"
    reply = await call(client, type="eq3_max/balancing/apply", entry_id="nope", room=S_WT)
    assert not reply["success"] and reply["error"]["translation_key"] == "hub_not_loaded"


async def test_ws_exclude_unfreeze(hass, fake_hub, hass_ws_client):
    entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    client = await hass_ws_client(hass)
    reply = await call(client, type="eq3_max/balancing/exclude", entry_id=entry.entry_id, room=S_HT3, excluded=True)
    assert reply["success"] and mgr.control(S_HT3).excluded is True
    mgr.control(S_HT2).frozen = True
    reply = await call(client, type="eq3_max/balancing/unfreeze", entry_id=entry.entry_id, room=S_HT2)
    assert reply["success"] and mgr.control(S_HT2).frozen is False
    reply = await call(client, type="eq3_max/balancing", entry_id=entry.entry_id)
    rows = {r["room"]: r for r in reply["result"]["rooms"]}
    assert rows[S_HT3]["blocked"] == "excluded"


async def test_diagnostics_carry_balancing(hass, fake_hub):
    from custom_components.eq3_max.diagnostics import async_get_config_entry_diagnostics

    entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    mgr.apply(S_WT)
    diag = await async_get_config_entry_diagnostics(hass, entry)
    bal = diag["balancing"]
    assert bal["mode"] == "suggest"
    rows = {r["room"]: r for r in bal["rooms"]}
    assert rows[S_WT]["history"][-1]["new"] == 80


# --- Fixes nach dem Gesamtreview ---------------------------------------------------------------


async def test_swap_write_back_is_no_manual_change(hass, fake_hub):
    """Like the hub's replace: the new device still holds its factory value, then gets the old one."""
    _entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    old = hub.devices[HT2]
    old.config["ventil_max"] = 80
    await push(hass, hub, HT2, valve=20)
    mgr.controls.pop(S_HT2)                                    # Aufbau: 80 gilt als bekannter Wert
    new = hub.devices[HT3]
    new.config["ventil_max"] = 100
    new.config_source["ventil_max"] = "werksvorgabe"
    mgr.on_replace(S_HT2, S_HT3)
    await push(hass, hub, HT3, valve=20)                       # Werkswert vor dem Zurückschreiben
    hub.set_config_set(HT3, "valve", {"ventil_max": 80})
    hub.ack_config(HT3, "valve")
    await hass.async_block_till_done()
    assert mgr.control(S_HT3).may_step(mgr.now()) is None


async def test_manual_lock_still_allows_apply_by_hand(hass, fake_hub):
    _entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    mgr.control(S_WT).manual(mgr.now())
    mgr.apply(S_WT)
    assert written(hub) == [(HT1, 80)]


async def test_manual_lock_blocks_the_automatic(hass, fake_hub):
    _entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "auto"})
    mgr.control(S_WT).manual(mgr.now())
    await mgr.async_nightly(local(2))
    assert all(a != HT1 for a, _ in written(hub))


async def test_apply_is_stored_at_once(hass, fake_hub):
    entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    mgr.apply(S_WT)
    await hass.async_block_till_done()
    again = BalancingManager(hass, entry.runtime_data)
    await again.async_load()
    assert again.control(S_WT).steps[-1]["new"] == 80


async def test_homegear_import_value_read_back_is_no_manual_change(hass, fake_hub):
    _entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    ht = hub.devices[HT3]
    ht.config["ventil_max"] = 100
    ht.config_source["ventil_max"] = "homegear"
    await push(hass, hub, HT3, valve=10)
    ht.config["ventil_max"] = 70
    ht.config_source["ventil_max"] = "gemeldet"
    await push(hass, hub, HT3, valve=10)
    assert mgr.control(S_HT3).may_step(mgr.now()) is None


async def test_apply_with_mixed_limits_only_moves_the_right_way(hass, fake_hub):
    _entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"}, wt_steady=10)
    hub.devices[WT].links = [S_HT1, S_HT2]
    hub.devices[HT2].links = [S_WT]
    hub.devices[HT1].config["ventil_max"] = 30
    hub.devices[HT2].config["ventil_max"] = 80
    mgr.logs.pop(S_HT2)
    steady(mgr, S_HT3, "valve", 40)
    steady(mgr, "MEQ0000001", "valve", 40)                      # dritter Vergleichsraum fehlt sonst
    hub.devices[0x0F0001] = MaxDevice(0x0F0001, "MEQ0000001", DeviceType.HEATING_THERMOSTAT, name="Flur")
    known_valve_set(hub.devices[0x0F0001], 100)
    assert mgr.suggestions()[S_WT].delta == -10
    mgr.apply(S_WT)
    assert written(hub) == [(HT2, 70)]                          # 30 bleibt, nichts wird geöffnet


async def test_excluded_rooms_do_not_count_in_the_medians(hass, fake_hub):
    _entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    assert mgr.suggestions()[S_WT].delta == 10
    mgr.set_excluded(S_HT3, True)
    assert mgr.suggestions()[S_WT].delta == 0                   # nur noch zwei Räume im Vergleich


async def test_summary_has_medians_area_and_events(hass, fake_hub):
    from homeassistant.helpers import area_registry as ar, device_registry as dr

    entry, hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    area = ar.async_get(hass).async_create("Wohnzimmer")
    devices = dr.async_get(hass)
    wt = devices.async_get_device(identifiers={(DOMAIN, S_WT)})
    devices.async_update_device(wt.id, area_id=area.id)
    mgr.logs[S_WT].events = [{"t": 1.0, "rise": 1.5}, {"t": 2.0, "rise": None}, {"t": 3.0, "rise": 2.0}]
    result = mgr.summary()
    assert result["mode"] == "suggest"
    assert result["median_rise"] is None                          # nur ein Wandraum
    assert result["median_steady"] == 30
    rows = {r["room"]: r for r in result["rooms"]}
    assert rows[S_WT]["area_id"] == area.id
    assert rows[S_WT]["rises"] == [[1.0, 1.5], [3.0, 2.0]]
    assert rows[S_HT3]["area_id"] is None and rows[S_HT3]["rises"] == []


async def test_summary_leaves_excluded_rooms_out_of_the_median(hass, fake_hub):
    _entry, _hub, mgr = await ready(hass, fake_hub, {"balancing": "suggest"}, ht3_steady=60)
    assert mgr.summary()["median_steady"] == 60
    mgr.set_excluded(S_HT3, True)
    assert mgr.summary()["median_steady"] is None                  # zwei Räume: kein Vergleich


async def test_summary_command_open_to_users(hass, fake_hub, hass_ws_client, hass_read_only_access_token):
    entry, _hub, _mgr = await ready(hass, fake_hub, {"balancing": "suggest"})
    client = await hass_ws_client(hass, hass_read_only_access_token)
    reply = await call(client, type="eq3_max/balancing/summary")
    assert reply["success"], reply
    (item,) = reply["result"]["entries"]
    assert (item["entry_id"], item["title"], item["mode"]) == (entry.entry_id, "eQ-3 MAX! C0FFEE", "suggest")
    assert {r["room"] for r in item["rooms"]} == {S_WT, S_HT2, S_HT3}
    assert "median_steady" in item
    admin = await hass_ws_client(hass)
    reply = await call(admin, type="eq3_max/balancing", entry_id=entry.entry_id)
    assert reply["result"]["median_steady"] == item["median_steady"]


async def test_summary_command_without_balancing_is_empty(hass, fake_hub, hass_ws_client):
    await start(hass, fake_hub)
    client = await hass_ws_client(hass)
    reply = await call(client, type="eq3_max/balancing/summary")
    assert reply["success"] and reply["result"] == {"entries": []}
