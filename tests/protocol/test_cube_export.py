"""tools/cube_export.py: lines of an original MAX! Cube -> eq3_max export JSON.

Sample data: the Cube greetings from python-maxcube-api's tests (tests/fixtures/cube/README.md);
the expected values are the ones that project asserts for them."""

import base64
import json
from pathlib import Path

from custom_components.eq3_max.homegear_import import devices_from_export
from custom_components.eq3_max.protocol.messages import DeviceType, ProfilePoint, encode_week_profile_day, parse_until
from tools.cube_export import build_export, main, parse_lines, profile_bytes

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "cube"


def _lines(name: str) -> list[str]:
    return (FIXTURES / name).read_text(encoding="ascii").splitlines()


def _export(name: str = "maxcube_api_2.txt") -> dict:
    return build_export(parse_lines(_lines(name)))


def _by_serial(export: dict) -> dict:
    return {d["serial"]: d for d in export["devices"]}


def test_hub_address_rooms_and_devices():
    cube = parse_lines(_lines("maxcube_api_2.txt"))
    assert (cube.address, cube.serial) == ("015D2A", "JEQ0341267")
    assert cube.rooms == {1: "Badezimmer", 2: "Wohnzimmer"}
    export = build_export(cube)
    assert export["hub_address"] == "015D2A"
    devs = _by_serial(export)
    assert (devs["KEQ1086437"]["address"], devs["KEQ1086437"]["device_type"], devs["KEQ1086437"]["name"]) == (
        0x0E2EBA, 1, "Thermostat")
    assert (devs["KEQ0655743"]["address"], devs["KEQ0655743"]["device_type"], devs["KEQ0655743"]["group"]) == (
        0x0A0881, 3, 2)
    assert (devs["KEQ0839778"]["device_type"], devs["KEQ0839778"]["group"], devs["KEQ0839778"]["room"]) == (
        4, 1, "Badezimmer")
    # Garbage lines in the sample (M:INVALID_M_MESSAGE, ZZ:...) are skipped.
    assert cube.problems == []


def test_configuration_as_maxcube_api_reads_it():
    devs = _by_serial(_export())
    for serial in ("KEQ1086437", "KEQ0655743"):
        values = devs[serial]["values"]
        assert (values["COMFORT_TEMPERATURE"], values["ECO_TEMPERATURE"]) == (21.5, 16.5)
        assert (values["MIN_TEMPERATURE"], values["MAX_TEMPERATURE"]) == (4.5, 30.5)
    kitchen = _by_serial(_export("maxcube_api_1.txt"))["KEQ0336108"]["values"]
    assert (kitchen["MIN_TEMPERATURE"], kitchen["MAX_TEMPERATURE"]) == (4.5, 25.0)


def test_week_program_as_maxcube_api_reads_it():
    profile = _by_serial(_export())["KEQ1086437"]["week_profile"]
    workday = [
        {"temperature": 8.0, "until": "05:30"},
        {"temperature": 21.0, "until": "06:30"},
        {"temperature": 8.0, "until": "23:55"},
        {"temperature": 8.0, "until": "24:00"},
    ]
    weekend = [
        {"temperature": 8.0, "until": "08:00"},
        {"temperature": 21.0, "until": "10:00"},
        {"temperature": 8.0, "until": "24:00"},
    ]
    assert list(profile) == ["Samstag", "Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag"]
    assert profile["Samstag"] == profile["Sonntag"] == weekend
    assert all(profile[day] == workday for day in ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag"))


def test_week_program_decoder_matches_eq3_max_encoder():
    """The stand-alone decoder and eq3_max's encoder agree word for word on the Cube data."""
    cube = parse_lines(_lines("maxcube_api_2.txt"))
    export = build_export(cube)
    for item in export["devices"]:
        if "week_profile" not in item:
            continue
        raw = profile_bytes(item["device_type"], cube.config[item["address"]])
        for index, points in enumerate(item["week_profile"].values()):
            encoded = b"".join(
                encode_week_profile_day([ProfilePoint(p["temperature"], parse_until(p["until"])) for p in points])
            )
            used = 2 * len(points)
            assert encoded[:used] == raw[index * 26 : index * 26 + used]


def test_factory_values_of_the_rest():
    values = _by_serial(_export())["KEQ1086437"]["values"]
    assert values["TEMPERATURE_OFFSET"] == 7  # index: 7 / 2 - 3.5 = 0.0 K
    assert (values["WINDOW_OPEN_TEMPERATURE"], values["WINDOW_OPEN_DURATION"]) == (12.0, 15)
    assert (values["BOOST_TIME_PERIOD"], values["BOOST_POSITION"]) == (1, 80)  # 5 min, 80 %
    assert (values["DECALCIFICATION_WEEKDAY"], values["DECALCIFICATION_TIME"]) == (0, 720)  # Saturday 12:00
    assert (values["VALVE_MAXIMUM"], values["VALVE_OFFSET"]) == (100, 0)


def test_links_follow_the_room():
    devs = _by_serial(_export())
    assert devs["KEQ1086437"]["links"] == ["KEQ0839778"]
    assert devs["KEQ0839778"]["links"] == ["KEQ1086437"]
    assert devs["KEQ0655743"]["links"] == []  # alone in its room
    # One thermostat per room in the other sample: no links at all.
    assert all(d["links"] == [] for d in _export("maxcube_api_1.txt")["devices"])


def test_values_reach_the_device():
    devs = {d.serial: d for d in devices_from_export(_export())}
    ht = devs["KEQ1086437"]
    assert ht.device_type is DeviceType.HEATING_THERMOSTAT
    assert (ht.group, ht.links) == (1, ["KEQ0839778"])
    assert (ht.config["komfort"], ht.config["eco"], ht.config["offset"]) == (21.5, 16.5, 0.0)
    assert (ht.config["boost_dauer"], ht.config["entkalkung_tag"], ht.config["entkalkung_stunde"]) == (
        5, "Samstag", 12)
    assert ht.config_source["komfort"] == "homegear"
    assert len(ht.week_profile) == 7
    wt = devs["KEQ0655743"]
    assert wt.device_type is DeviceType.WALL_THERMOSTAT
    assert wt.config["komfort"] == 21.5
    assert len(wt.week_profile) == 7
    assert devs["KEQ0839778"].device_type is DeviceType.SHUTTER_CONTACT


def test_metadata_in_parts():
    lines = _lines("maxcube_api_2.txt")
    whole = next(line for line in lines if line.startswith("M:00,01,"))
    data = whole.split(",", 2)[2]
    parts = [f"M:00,02,{data[:40]}", f"M:01,02,{data[40:]}"]
    split = [line for line in lines if not line.startswith("M:")]
    split[1:1] = parts
    assert build_export(parse_lines(split)) == _export()


def test_missing_metadata_is_reported():
    cube = parse_lines([line for line in _lines("maxcube_api_2.txt") if not line.startswith("M:")])
    assert cube.problems == ["keine Metadaten (M:) empfangen"]
    assert build_export(cube)["devices"] == []


def test_umlauts_in_names():
    lines = _lines("maxcube_api_2.txt")
    whole = next(line for line in lines if line.startswith("M:00,01,"))
    data = bytearray(base64.b64decode(whole.split(",", 2)[2]))
    renamed = data.replace(b"\x0aBadezimmer", b"\x0bK\xc3\xbcche ober")
    lines = [f"M:00,01,{base64.b64encode(bytes(renamed)).decode()}" if line == whole else line for line in lines]
    assert parse_lines(lines).rooms[1] == "Küche ober"


def test_main_writes_file(tmp_path, capsys):
    out = tmp_path / "export.json"
    assert main(["--from-dump", str(FIXTURES / "maxcube_api_2.txt"), "--out", str(out)]) == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["source"] == "cube" and len(data["devices"]) == 3
    printed = capsys.readouterr().out
    assert "Zentralen-Adresse (Cube): 015D2A" in printed
    assert "noch nicht an einem echten Cube erprobt" in printed
