"""tools/fhem_export.py: FHEM (CUL_MAX) configuration -> eq3_max export JSON."""

import json
from pathlib import Path

from custom_components.eq3_max.homegear_import import devices_from_export
from custom_components.eq3_max.protocol.messages import DeviceType, Mode
from tools.fhem_export import build_export, main, read_cfg, read_jsonlist

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "fhem"


def _export(**serials):
    devices, hubs = read_cfg(FIXTURES / "fhem.cfg", FIXTURES / "fhem.save")
    export, missing = build_export(devices, serials)
    return export, missing, hubs


def test_cfg_devices_hub_and_missing_serial():
    export, missing, hubs = _export()
    assert hubs == ["123abc"]
    assert [d["serial"] for d in export["devices"]] == ["KEQ0000101", "KEQ0000102", "KEQ0000103"]
    assert missing == ["MAX_0a1b2f"]
    ht = export["devices"][0]
    assert (ht["address"], ht["device_type"], ht["name"], ht["group"]) == (0x0A1B2C, 1, "Wohnzimmer Fenster", 2)
    assert ht["links"] == ["KEQ0000102", "KEQ0000103"]
    assert export["devices"][1]["address"] == 0x0A1B2D  # upper case in DEF
    assert export["devices"][2]["name"] == "MAX_0a1b2e"  # no alias


def test_serial_from_command_line():
    export, missing, _ = _export(MAX_0a1b2f="KEQ0000104")
    assert missing == []
    assert export["devices"][-1]["serial"] == "KEQ0000104"


def test_values_reach_the_device():
    export, _, _ = _export()
    devs = {d.serial: d for d in devices_from_export(export)}
    ht = devs["KEQ0000101"]
    assert ht.device_type is DeviceType.HEATING_THERMOSTAT
    assert (ht.target, ht.measured, ht.valve, ht.mode, ht.battery_low) == (21.5, 20.9, 14, Mode.MANUAL, False)
    assert ht.group == 2
    assert ht.links == ["KEQ0000102", "KEQ0000103"]
    expected = {
        "komfort": 21.5, "eco": 16.5, "maximal": 30.5, "minimal": 4.5, "offset": -1.5,
        "fenster_temperatur": 12.0, "fenster_dauer": 10, "boost_dauer": 10, "boost_ventil": 90,
        "entkalkung_tag": "Montag", "entkalkung_stunde": 11, "ventil_max": 95, "ventil_offset": 5,
    }
    assert {k: ht.config[k] for k in expected} == expected
    assert all(ht.config_source[k] == "homegear" for k in expected)
    assert devs["KEQ0000102"].battery_low is True
    assert devs["KEQ0000102"].links == ["KEQ0000101"]


def test_jsonlist2(tmp_path):
    listing = {
        "Arg": "TYPE=MAX,TYPE=CUL_MAX",
        "Results": [
            {"Name": "cm", "Internals": {"TYPE": "CUL_MAX", "DEF": "123abc"}, "Readings": {}, "Attributes": {}},
            {
                "Name": "MAX_0a1b2c",
                "Internals": {"TYPE": "MAX", "DEF": "HeatingThermostat 0a1b2c"},
                "Readings": {"SerialNr": {"Value": "KEQ0000101", "Time": "2026-11-30 20:00:00"},
                             "peers": {"Value": "MAX_0a1b2d", "Time": "2026-11-30 20:00:00"}},
                "Attributes": {"alias": "Bad"},
            },
            {
                "Name": "MAX_0a1b2d",
                "Internals": {"TYPE": "MAX", "DEF": "ShutterContact 0a1b2d"},
                "Readings": {"SerialNr": {"Value": "KEQ0000102", "Time": "2026-11-30 20:00:00"}},
                "Attributes": {},
            },
        ],
        "totalResultsReturned": 3,
    }
    path = tmp_path / "list.json"
    path.write_text("jsonlist2 TYPE=MAX,TYPE=CUL_MAX\n" + json.dumps(listing))
    devices, hubs = read_jsonlist(path)
    export, missing = build_export(devices, {})
    assert hubs == ["123abc"] and missing == []
    assert export["devices"][0]["name"] == "Bad"
    assert export["devices"][0]["links"] == ["KEQ0000102"]


def test_main_writes_file(tmp_path, capsys):
    out = tmp_path / "export.json"
    assert main(["--cfg", str(FIXTURES / "fhem.cfg"), "--save", str(FIXTURES / "fhem.save"), "--out", str(out)]) == 0
    assert len(json.loads(out.read_text())["devices"]) == 3
    printed = capsys.readouterr().out
    assert "123ABC" in printed and "MAX_0a1b2f" in printed and "vWT" in printed


def test_links_from_observed_traffic():
    export, _, _ = _export()
    wt = export["devices"][2]
    assert wt["links"] == ["KEQ0000101"]  # peerIDs; the hub address 123abc is no device


def test_week_profile_of_thermostats():
    export, _, _ = _export()
    ht = export["devices"][0]
    assert ht["week_profile"]["Samstag"] == [
        {"temperature": 17.0, "until": "06:00"}, {"temperature": 21.0, "until": "22:00"},
        {"temperature": 17.0, "until": "24:00"},
    ]
    assert "week_profile" not in export["devices"][1]  # a shutter contact has none
    devs = {d.serial: d for d in devices_from_export(export)}
    profile = devs["KEQ0000101"].week_profile
    assert profile["Montag"] == [{"temperature": 18.5, "until": "05:30"}, {"temperature": 20.0, "until": "24:00"}]
    # Tuesday does not end at 24:00: the device would not take it, so it stays unknown.
    assert set(profile) == {"Samstag", "Montag"}
