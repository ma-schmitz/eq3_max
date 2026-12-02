#!/usr/bin/env python3
"""Export the MAX! devices of an FHEM installation (CUL_MAX) as JSON for eq3_max.

Stand-alone, standard library only: the file can be copied to the FHEM host on its own.

Two sources, pick one:

  1. fhem.cfg plus the state file (default log/fhem.save, readings are stored there;
     FHEM writes it on "save" and on shutdown, so run "save" first):
       python3 fhem_export.py --cfg /opt/fhem/fhem.cfg --save /opt/fhem/log/fhem.save

  2. Output of the FHEM command (also works with configDB):
       jsonlist2 TYPE=MAX,TYPE=CUL_MAX
     saved to a file, then:
       python3 fhem_export.py --jsonlist jsonlist.json

What is taken over per device: address, serial (reading SerialNr), type, name (attribute
alias, else the FHEM name), group (reading groupid), links (readings peers and peerIDs), the
configuration (comfortTemperature ... decalcification), the week program of thermostats
(readings weekprofile-<n>-<day>-time/-temp) and the last known state.
Devices without SerialNr (created by autocreate instead of pairing in FHEM) are listed;
the serial is on the device label, pass it with --serial NAME=KEQ0123456.

The address of the CUL_MAX device is printed: enter it as hub address when setting up
eq3_max, then no device has to be paired again.
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import sys
from pathlib import Path
from typing import Any

# FHEM type -> eq3_max device_type. Virtual devices (6, 7) and the plug adapter are not taken.
DEVICE_TYPES = {
    "HeatingThermostat": 1,
    "HeatingThermostatPlus": 2,
    "WallMountedThermostat": 3,
    "ShutterContact": 4,
    "PushButton": 5,
}
BOOST_DURATIONS = (0, 5, 10, 15, 20, 25, 30, 60)
DECALC_DAYS = ("Sat", "Sun", "Mon", "Tue", "Wed", "Thu", "Fri")
MODES = ("auto", "manual", "temporary", "boost")
# Weekday names of the export (eq3_max), in MAX! order like FHEM's weekprofile-<n>-<day>: 0 = Saturday.
WEEKDAYS = ("Samstag", "Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag")
THERMOSTATS = (1, 2, 3)


class Device:
    def __init__(self, name: str, fhem_type: str, address: str) -> None:
        self.name = name
        self.fhem_type = fhem_type
        self.address = address.lower()
        self.attrs: dict[str, str] = {}
        self.readings: dict[str, str] = {}


def _temperature(raw: str) -> float:
    """FHEM writes 4.5 and 30.5 as "off" and "on"."""
    raw = raw.strip()
    if raw == "on":
        return 30.5
    if raw == "off":
        return 4.5
    return float(raw.split()[0])


def _put(values: dict[str, Any], key: str, readings: dict[str, str], name: str, convert: Any) -> None:
    raw = readings.get(name)
    if raw is None or raw == "":
        return
    try:
        values[key] = convert(raw)
    except (ValueError, IndexError):
        pass


def device_values(readings: dict[str, str]) -> dict[str, Any]:
    """FHEM readings -> the "values" of the export (keys as in the Homegear export)."""
    values: dict[str, Any] = {}
    _put(values, "COMFORT_TEMPERATURE", readings, "comfortTemperature", _temperature)
    _put(values, "ECO_TEMPERATURE", readings, "ecoTemperature", _temperature)
    _put(values, "MAX_TEMPERATURE", readings, "maximumTemperature", _temperature)
    _put(values, "MIN_TEMPERATURE", readings, "minimumTemperature", _temperature)
    _put(values, "WINDOW_OPEN_TEMPERATURE", readings, "windowOpenTemperature", _temperature)
    # Homegear index: offset_K = index / 2 - 3.5.
    _put(values, "TEMPERATURE_OFFSET", readings, "measurementOffset", lambda r: round((_temperature(r) + 3.5) * 2))
    _put(values, "BOOST_POSITION", readings, "boostValveposition", lambda r: int(float(r)))
    _put(values, "BOOST_TIME_PERIOD", readings, "boostDuration", lambda r: BOOST_DURATIONS.index(int(float(r))))
    _put(values, "WINDOW_OPEN_DURATION", readings, "windowOpenDuration", lambda r: int(float(r)))
    _put(values, "VALVE_MAXIMUM", readings, "maxValveSetting", lambda r: int(float(r)))
    _put(values, "VALVE_OFFSET", readings, "valveOffset", lambda r: int(float(r)))
    decalc = re.match(r"^(\w{3}) (\d{1,2}):00$", readings.get("decalcification", "").strip())
    if decalc and decalc.group(1) in DECALC_DAYS:
        values["DECALCIFICATION_WEEKDAY"] = DECALC_DAYS.index(decalc.group(1))
        values["DECALCIFICATION_TIME"] = int(decalc.group(2)) * 60
    _put(values, "SET_TEMPERATURE", readings, "desiredTemperature", _temperature)
    _put(values, "ACTUAL_TEMPERATURE", readings, "temperature", _temperature)
    _put(values, "VALVE_STATE", readings, "valveposition", lambda r: int(float(r)))
    _put(values, "CONTROL_MODE", readings, "mode", lambda r: MODES.index(r.strip()))
    _put(values, "LOWBAT", readings, "battery", lambda r: r.strip() == "low")
    return values


def week_profile(readings: dict[str, str]) -> dict[str, list[dict[str, Any]]]:
    """FHEM readings weekprofile-<n>-<day>-time ("00:00-06:00  /  06:00-24:00") and -temp
    ("17.0 °C  /  21.0 °C") -> {weekday: [{"temperature", "until"}]}. Days that do not
    parse are left out; eq3_max checks the rest when importing."""
    profile: dict[str, list[dict[str, Any]]] = {}
    for index, day in enumerate(WEEKDAYS):
        times = temps = None
        for name, value in readings.items():
            found = re.match(rf"^weekprofile-{index}-\w+-(time|temp)$", name)
            if found and found.group(1) == "time":
                times = value
            elif found:
                temps = value
        if times is None or temps is None:
            continue
        spans = [part.strip() for part in times.split("/")]
        degrees = [part.strip() for part in temps.split("/")]
        if len(spans) != len(degrees):
            continue
        try:
            points = [
                {"temperature": float(degree.split()[0]), "until": span.split("-")[1].strip()}
                for span, degree in zip(spans, degrees)
            ]
        except (IndexError, ValueError):
            continue
        profile[day] = points
    return profile


def read_cfg(cfg: Path, save: Path | None) -> tuple[list[Device], list[str]]:
    devices: dict[str, Device] = {}
    hubs: list[str] = []
    attrs: dict[str, dict[str, str]] = {}
    for line in cfg.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) >= 5 and parts[0] == "define" and parts[2] == "MAX":
            devices[parts[1]] = Device(parts[1], parts[3], parts[4])
        elif len(parts) >= 4 and parts[0] == "define" and parts[2] == "CUL_MAX":
            hubs.append(parts[3].lower())
        elif len(parts) >= 3 and parts[0] == "attr":
            value = line.split(None, 3)[3] if len(parts) > 3 else ""
            attrs.setdefault(parts[1], {})[parts[2]] = value.strip()
    for name, dev in devices.items():
        dev.attrs = attrs.get(name, {})
    if save is not None:
        # setstate <name> <YYYY-MM-DD> <HH:MM:SS> <reading> <value...>
        for line in save.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = line.split(None, 5)
            if len(parts) >= 5 and parts[0] == "setstate" and parts[1] in devices:
                if not re.match(r"^\d{4}-\d\d-\d\d$", parts[2]):
                    continue
                devices[parts[1]].readings[parts[4]] = parts[5] if len(parts) > 5 else ""
    return list(devices.values()), hubs


def read_jsonlist(path: Path) -> tuple[list[Device], list[str]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    data = json.loads(text[text.index("{"):])  # tolerate the command echoed above the JSON
    devices: list[Device] = []
    hubs: list[str] = []
    for entry in data.get("Results", []):
        internals = entry.get("Internals", {})
        definition = shlex.split(internals.get("DEF", ""))
        if internals.get("TYPE") == "CUL_MAX" and definition:
            hubs.append(definition[0].lower())
            continue
        if internals.get("TYPE") != "MAX" or len(definition) < 2:
            continue
        dev = Device(entry.get("Name", ""), definition[0], definition[1])
        dev.attrs = {k: str(v) for k, v in entry.get("Attributes", {}).items()}
        dev.readings = {k: str(v.get("Value", "")) for k, v in entry.get("Readings", {}).items()}
        devices.append(dev)
    return devices, hubs


def build_export(devices: list[Device], serials: dict[str, str]) -> tuple[dict[str, Any], list[str]]:
    by_name = {d.name: d for d in devices}
    by_address = {d.address: d for d in devices}

    def serial_of(dev: Device) -> str:
        return (serials.get(dev.name) or dev.readings.get("SerialNr", "")).strip()

    missing: list[str] = []
    result = []
    for dev in devices:
        device_type = DEVICE_TYPES.get(dev.fhem_type)
        if device_type is None or not re.match(r"^[0-9a-f]{6}$", dev.address):
            continue
        serial = serial_of(dev)
        if not serial:
            missing.append(dev.name)
            continue
        links = []
        # Reading peers: partners FHEM linked itself (acknowledged associate); reading peerIDs:
        # addresses the device was seen sending to directly; attribute peers: names.
        refs = ",".join((dev.readings.get("peers", ""), dev.readings.get("peerIDs", ""), dev.attrs.get("peers", "")))
        for ref in re.split(r"[,\s]+", refs):
            partner = by_address.get(ref.lower()) or by_name.get(ref)
            if partner is not None and partner is not dev and serial_of(partner):
                links.append(serial_of(partner))
        group = dev.readings.get("groupid", "0").strip()
        result.append(
            {
                "serial": serial,
                "address": int(dev.address, 16),
                "model": dev.fhem_type,
                "device_type": device_type,
                "firmware": dev.readings.get("firmware", ""),
                "name": dev.attrs.get("alias") or dev.name,
                "group": int(group) if group.isdigit() and int(group) <= 255 else 0,
                "values": device_values(dev.readings),
                "links": list(dict.fromkeys(links)),
            }
        )
        if device_type in THERMOSTATS:
            profile = week_profile(dev.readings)
            if profile:
                result[-1]["week_profile"] = profile
    return {"version": 1, "source": "fhem", "devices": result}, missing


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cfg", type=Path, help="fhem.cfg")
    parser.add_argument("--save", type=Path, help="state file with the readings (default: log/fhem.save next to fhem.cfg)")
    parser.add_argument("--jsonlist", type=Path, help="output of 'jsonlist2 TYPE=MAX,TYPE=CUL_MAX'")
    parser.add_argument("--serial", action="append", default=[], metavar="NAME=SERIAL",
                        help="serial for a device without reading SerialNr (repeatable)")
    parser.add_argument("--out", type=Path, default=Path("eq3_max_export.json"))
    args = parser.parse_args(argv)

    if bool(args.cfg) == bool(args.jsonlist):
        parser.error("entweder --cfg oder --jsonlist angeben")
    serials = {}
    for item in args.serial:
        name, _, serial = item.partition("=")
        if not serial:
            parser.error(f"--serial erwartet NAME=SERIENNUMMER, nicht {item!r}")
        serials[name] = serial

    if args.jsonlist:
        devices, hubs = read_jsonlist(args.jsonlist)
    else:
        save = args.save or args.cfg.parent / "log" / "fhem.save"
        if not save.exists():
            print(f"Hinweis: {save} nicht gefunden, ohne Readings (keine Seriennummern) – --save angeben", file=sys.stderr)
            save = None
        devices, hubs = read_cfg(args.cfg, save)

    export, missing = build_export(devices, serials)
    args.out.write_text(json.dumps(export, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(export['devices'])} Geräte nach {args.out} exportiert")
    for hub in dict.fromkeys(hubs):
        print(f"Zentralen-Adresse (CUL_MAX): {hub.upper()}  -> bei der Einrichtung von eq3_max eintragen")
    skipped = [d.name for d in devices if d.fhem_type not in DEVICE_TYPES]
    if skipped:
        print(f"Nicht übernommen (virtuell/Zwischenstecker/Cube): {', '.join(skipped)}")
    if missing:
        print("Ohne Seriennummer übersprungen (Reading SerialNr fehlt): " + ", ".join(missing))
        print("  Seriennummer vom Geräteaufkleber nehmen und mit --serial NAME=KEQ0123456 angeben.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
