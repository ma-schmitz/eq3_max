#!/usr/bin/env python3
"""Export the MAX! devices of an original eQ-3 MAX! Cube (eQ-3 firmware) as JSON for eq3_max.

!!! NOT YET TESTED ON A REAL CUBE. Built from the documented Cube LAN protocol and the
!!! sample data of python-maxcube-api. Check the result before you flash the Cube, see
!!! https://ma-schmitz.github.io/eq3_max/umstieg/cube/

Stand-alone, standard library only. The Cube must still run its original firmware: this
reads what it tells every client on connect (port 62910) and sends nothing to it.

  python3 cube_export.py --host 192.0.2.50
  python3 cube_export.py --host 192.0.2.50 --dump cube_dump.txt   # also keep the raw lines
  python3 cube_export.py --from-dump cube_dump.txt                   # read a saved dump

Close everything else that talks to the Cube first (Home Assistant's MAX! Cube
integration, the eQ-3 MAX! software): the Cube serves one client at a time.

What is taken over per device: address, serial, type, name, room (as group and as links
between the devices of a room), the configuration (comfort ... valve offset) and the week
program of thermostats. The Cube's own radio address is printed: enter it as hub address
when setting up eq3_max on the flashed Cube, then no device has to be paired again.
"""

from __future__ import annotations

import argparse
import base64
import json
import socket
import sys
import time
from pathlib import Path
from typing import Any

DEFAULT_PORT = 62910
# Cube device type -> eq3_max device_type (same numbers). 0 is the Cube itself.
DEVICE_TYPES = {1: "HeatingThermostat", 2: "HeatingThermostatPlus", 3: "WallMountedThermostat",
                4: "ShutterContact", 5: "PushButton"}
THERMOSTATS = (1, 2, 3)
# Weekday names of the export (eq3_max), in MAX! order: the Cube's week program starts on Saturday.
WEEKDAYS = ("Samstag", "Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag")
DAY_BYTES = 26  # 13 points of 2 bytes per day
DAY_END = 24 * 60
METADATA_MAGIC = 0x56
WARNING = ("ACHTUNG: noch nicht an einem echten Cube erprobt. Ergebnis prüfen, bevor der Cube "
           "geflasht wird (Geräteanzahl, Räume, Zentralen-Adresse).")


class CubeData:
    def __init__(self) -> None:
        self.address = ""  # the Cube's radio address, hex
        self.serial = ""
        self.firmware = ""
        self.rooms: dict[int, str] = {}
        # address -> {"type", "serial", "name", "room"}
        self.devices: dict[int, dict[str, Any]] = {}
        self.config: dict[int, bytes] = {}  # address -> decoded C: payload
        self.problems: list[str] = []


def read_lines(host: str, port: int, timeout: float = 15.0) -> list[str]:
    """Connect and collect the lines the Cube sends on its own (H:, M:, C: per device, L:).
    Sends nothing."""
    lines: list[str] = []
    buffer = b""
    deadline = time.monotonic() + timeout
    with socket.create_connection((host, port), timeout=5) as sock:
        sock.settimeout(2)
        while time.monotonic() < deadline:
            try:
                chunk = sock.recv(4096)
            except socket.timeout:
                if lines and lines[-1].startswith("L:"):
                    break
                continue
            if not chunk:
                break
            buffer += chunk
            while b"\r\n" in buffer:
                raw, buffer = buffer.split(b"\r\n", 1)
                lines.append(raw.decode("ascii", errors="replace"))
            if lines and lines[-1].startswith("L:"):
                break
    return lines


def _text(raw: bytes) -> str:
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("latin-1")


def parse_metadata(data: bytes, cube: CubeData) -> None:
    """M: payload: magic 0x56, version, rooms (id, name, group master address), devices
    (type, address, serial, name, room)."""
    if len(data) < 3 or data[0] != METADATA_MAGIC:
        cube.problems.append("Metadaten (M:) in unbekanntem Format")
        return
    pos = 3
    for _ in range(data[2]):
        room_id, length = data[pos], data[pos + 1]
        cube.rooms[room_id] = _text(data[pos + 2 : pos + 2 + length])
        pos += 2 + length + 3
    count = data[pos]
    pos += 1
    for _ in range(count):
        device_type = data[pos]
        address = int.from_bytes(data[pos + 1 : pos + 4], "big")
        serial = _text(data[pos + 4 : pos + 14])
        length = data[pos + 14]
        name = _text(data[pos + 15 : pos + 15 + length])
        room = data[pos + 15 + length]
        cube.devices[address] = {"type": device_type, "serial": serial, "name": name, "room": room}
        pos += 16 + length


def parse_lines(lines: list[str]) -> CubeData:
    cube = CubeData()
    metadata: dict[int, str] = {}
    for line in lines:
        cmd, _, arg = line.strip().partition(":")
        fields = arg.split(",")
        if cmd == "H" and len(fields) >= 3:
            cube.serial, cube.address, cube.firmware = fields[0], fields[1].upper(), fields[2]
        elif cmd == "M" and len(fields) >= 3 and fields[0].isdigit():
            # The metadata can come in parts: M:<index>,<count>,<base64>.
            metadata[int(fields[0])] = fields[2]
        elif cmd == "C" and len(fields) >= 2:
            try:
                cube.config[int(fields[0], 16)] = base64.b64decode(fields[1])
            except ValueError:
                cube.problems.append(f"Konfiguration für {fields[0]} nicht lesbar")
    if metadata:
        try:
            parse_metadata(base64.b64decode("".join(metadata[i] for i in sorted(metadata))), cube)
        except (ValueError, IndexError):
            cube.problems.append("Metadaten (M:) nicht lesbar")
    else:
        cube.problems.append("keine Metadaten (M:) empfangen")
    return cube


def week_profile(data: bytes) -> dict[str, list[dict[str, Any]]]:
    """7 days x 13 words from Saturday on; word = temperature*2 << 9 | minutes/5. A day ends
    with the first point at 24:00; a day without one is left out (eq3_max checks the rest)."""
    profile: dict[str, list[dict[str, Any]]] = {}
    for index, day in enumerate(WEEKDAYS):
        chunk = data[index * DAY_BYTES : (index + 1) * DAY_BYTES]
        points = []
        for i in range(0, len(chunk) - 1, 2):
            word = int.from_bytes(chunk[i : i + 2], "big")
            minutes = (word & 0x1FF) * 5
            points.append({"temperature": ((word >> 9) & 0x3F) / 2, "until": f"{minutes // 60:02d}:{minutes % 60:02d}"})
            if minutes >= DAY_END:
                break
        if points and points[-1]["until"] == "24:00":
            profile[day] = points
    return profile


def device_values(device_type: int, data: bytes) -> dict[str, Any]:
    """C: payload after the 18-byte header -> the "values" of the export (Homegear keys)."""
    values: dict[str, Any] = {}
    body = data[18:]
    if device_type not in THERMOSTATS or len(body) < 4:
        return values
    values["COMFORT_TEMPERATURE"] = body[0] / 2
    values["ECO_TEMPERATURE"] = body[1] / 2
    values["MAX_TEMPERATURE"] = body[2] / 2
    values["MIN_TEMPERATURE"] = body[3] / 2
    if device_type == 3:
        # Wall thermostat: week program first, then offset, window open temperature, boost.
        tail = body[4 + 7 * DAY_BYTES :]
        if len(tail) >= 3:
            values["TEMPERATURE_OFFSET"] = tail[0]  # index: offset_K = index / 2 - 3.5
            values["WINDOW_OPEN_TEMPERATURE"] = tail[1] / 2
            values["BOOST_TIME_PERIOD"] = tail[2] >> 5
            values["BOOST_POSITION"] = (tail[2] & 0x1F) * 5
        return values
    if len(body) < 11:
        return values
    values["TEMPERATURE_OFFSET"] = body[4]
    values["WINDOW_OPEN_TEMPERATURE"] = body[5] / 2
    values["WINDOW_OPEN_DURATION"] = body[6] * 5
    values["BOOST_TIME_PERIOD"] = body[7] >> 5
    values["BOOST_POSITION"] = (body[7] & 0x1F) * 5
    values["DECALCIFICATION_WEEKDAY"] = body[8] >> 5  # 0 = Saturday
    values["DECALCIFICATION_TIME"] = (body[8] & 0x1F) * 60
    values["VALVE_MAXIMUM"] = round(body[9] * 100 / 255)
    values["VALVE_OFFSET"] = round(body[10] * 100 / 255)
    return values


def profile_bytes(device_type: int, data: bytes) -> bytes:
    return data[18 + 4 : 18 + 4 + 7 * DAY_BYTES] if device_type == 3 else data[18 + 11 : 18 + 11 + 7 * DAY_BYTES]


# Links the Cube makes inside a room (an assumption, see the page "From the MAX! Cube"):
# thermostats with each other and with the wall thermostat, window contacts with the
# thermostats and the wall thermostat. Push buttons and contacts among themselves: none.
_LINKED = {(1, 1), (1, 3), (3, 1), (1, 4), (4, 1), (3, 4), (4, 3)}


def _kind(device_type: int) -> int:
    return 1 if device_type in (1, 2) else device_type


def build_export(cube: CubeData) -> dict[str, Any]:
    result = []
    for address, dev in sorted(cube.devices.items()):
        if dev["type"] not in DEVICE_TYPES:
            continue
        room = dev["room"]
        links = [
            other["serial"]
            for other_address, other in sorted(cube.devices.items())
            if other_address != address and room and other["room"] == room
            and (_kind(dev["type"]), _kind(other["type"])) in _LINKED
        ]
        item: dict[str, Any] = {
            "serial": dev["serial"],
            "address": address,
            "model": DEVICE_TYPES[dev["type"]],
            "device_type": dev["type"],
            "firmware": "",
            "name": dev["name"] or dev["serial"],
            "room": cube.rooms.get(room, ""),
            "group": room if 1 <= room <= 255 else 0,
            "values": {},
            "links": links,
        }
        config = cube.config.get(address)
        if config is not None and len(config) >= 18:
            item["firmware"] = f"{config[6] >> 4}.{config[6] & 0x0F}"
            item["values"] = device_values(dev["type"], config)
            if dev["type"] in THERMOSTATS:
                profile = week_profile(profile_bytes(dev["type"], config))
                if profile:
                    item["week_profile"] = profile
        result.append(item)
    return {"version": 1, "source": "cube", "hub_address": cube.address, "devices": result}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--host", help="IP address or host name of the Cube")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--from-dump", type=Path, help="read the lines from a saved dump instead")
    parser.add_argument("--dump", type=Path, help="also save the raw lines (for questions in the issue)")
    parser.add_argument("--out", type=Path, default=Path("eq3_max_export.json"))
    args = parser.parse_args(argv)
    if bool(args.host) == bool(args.from_dump):
        parser.error("entweder --host oder --from-dump angeben")

    print(WARNING)
    if args.from_dump:
        lines = args.from_dump.read_text(encoding="ascii", errors="replace").splitlines()
    else:
        try:
            lines = read_lines(args.host, args.port)
        except OSError as err:
            print(f"Keine Verbindung zum Cube {args.host}:{args.port}: {err}", file=sys.stderr)
            print("Läuft noch die MAX!-Software oder die HA-Integration „MAX! Cube“? Beide vorher beenden.",
                  file=sys.stderr)
            return 1
    if args.dump:
        args.dump.write_text("\r\n".join(lines) + "\r\n", encoding="ascii")
    cube = parse_lines(lines)
    export = build_export(cube)
    args.out.write_text(json.dumps(export, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"{len(export['devices'])} Geräte nach {args.out} exportiert")
    if cube.address:
        print(f"Zentralen-Adresse (Cube): {cube.address}  -> bei der Einrichtung von eq3_max eintragen")
    else:
        print("Zentralen-Adresse nicht empfangen (keine H:-Zeile)")
    for room_id, name in sorted(cube.rooms.items()):
        members = [d["name"] for d in export["devices"] if d["group"] == room_id]
        print(f"  Raum {room_id} „{name}“: {', '.join(members) or '-'}")
    without_config = [d["name"] for d in export["devices"] if d["device_type"] in THERMOSTATS and not d["values"]]
    if without_config:
        print("Ohne Konfiguration (keine C:-Zeile): " + ", ".join(without_config))
    for problem in cube.problems:
        print("Problem: " + problem)
    print(WARNING)
    return 0 if export["devices"] and cube.address else 2


if __name__ == "__main__":
    raise SystemExit(main())
