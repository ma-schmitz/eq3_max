#!/usr/bin/env python3
"""Cube-Assistent: a MAX! Cube from eQ-3's original firmware to a-culfw, in the browser.

    python3 cube_flash.py              # opens http://127.0.0.1:<port>/ in the browser
    python3 cube_flash.py --no-browser # only print the address

Tested on one real Cube so far (#25). Built after the a-culfw guide for the Cube
(https://github.com/heliflieger/a-culfw/blob/master/culfw/Devices/CUBe/README.md):

1. export devices, rooms and week programs first (tools/cube_export.py, built in here);
2. erase: bridge J1 on the board, plug USB in and out (erases and unlocks the flash);
3. bootloader: write bootloader_CUBE.bin through the chip's SAM-BA monitor and boot from
   flash (GPNVM2). The guide uses Atmel SAM-BA; here bossac (BOSSA) does it, or SAM-BA by hand;
4. a-culfw: hold the button on the bottom, plug USB in, let go: the bootloader shows a USB
   drive, CUBE_BL.bin is copied onto it, the Cube restarts;
5. check: the Cube in the network answers on port 2323 with its a-culfw version.

Only the Python standard library; pyserial is used for the port list if it is installed.
The server listens on 127.0.0.1 only, and every action needs the random token of the page.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
import traceback
import webbrowser
import zipfile
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cube_export  # noqa: E402

FIRMWARE_ZIP = "a-culfw_1.26.08_build_324.zip"
FIRMWARE_SHA256 = "dca1fa4162dfb0ec7126ce2c9d5985bd295981dfc7abeda4f4e17583a1114d44"
FIRMWARE_URL = "https://www.mediafire.com/folder/iuf7lue8r578c/a-culfw"
GUIDE_URL = "https://github.com/heliflieger/a-culfw/blob/master/culfw/Devices/CUBe/README.md"
BOSSA_URL = "https://github.com/shumatech/BOSSA/releases"
BOOTLOADER = "bootloader_CUBE.bin"
FIRMWARE = "CUBE_BL.bin"
SAMBA_ID = (0x03EB, 0x6124)  # AT91SAM7X SAM-BA monitor after erasing
CUL_PORT = 2323
CUBE_MAC_PREFIX = "00:80:41"  # a-culfw gives the Cube 00:80:41:xx:xx:xx
MAX_UPLOAD = 32 * 1024 * 1024


# --- firmware ZIP ---------------------------------------------------------------------------


def check_zip(path: Path, target: Path) -> dict[str, Any]:
    """Hash of the ZIP and the two Cube files, extracted to target. Takes the files of the
    CUBe folder (not CUBEx4, which is for Cubes extended to four radio modules)."""
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    result: dict[str, Any] = {"sha256": digest, "sha_ok": digest == FIRMWARE_SHA256, "files": {}, "error": None}
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            for wanted in (BOOTLOADER, FIRMWARE):
                found = [n for n in names if n.rsplit("/", 1)[-1] == wanted and "cubex4" not in n.lower()]
                found.sort(key=lambda n: ("/cube/" not in f"/{n.lower()}", len(n)))
                if not found:
                    continue
                target.mkdir(parents=True, exist_ok=True)
                out = target / wanted
                out.write_bytes(archive.read(found[0]))
                result["files"][wanted] = {"path": str(out), "member": found[0], "size": out.stat().st_size}
    except zipfile.BadZipFile:
        result["error"] = "bad_zip"
    if not result["error"] and len(result["files"]) < 2:
        result["error"] = "files_missing"
    return result


# --- serial ports ---------------------------------------------------------------------------


def list_serial_ports(sys_root: Path = Path("/sys/class/tty")) -> list[dict[str, Any]]:
    """Serial ports with USB IDs where known: pyserial if installed, else Linux sysfs, else
    the device names of macOS and the Windows registry."""
    try:
        from serial.tools import list_ports  # type: ignore[import-not-found]

        return [
            {"device": p.device, "vid": p.vid, "pid": p.pid, "description": p.description or ""}
            for p in list_ports.comports()
        ]
    except ImportError:
        pass
    ports: list[dict[str, Any]] = []
    if sys_root.is_dir():
        for entry in sorted(sys_root.glob("tty[AU]*")):
            usb = (entry / "device").resolve()
            ids: dict[str, int | None] = {"vid": None, "pid": None}
            for parent in (usb, *usb.parents):
                if (parent / "idVendor").exists():
                    ids = {
                        "vid": int((parent / "idVendor").read_text().strip(), 16),
                        "pid": int((parent / "idProduct").read_text().strip(), 16),
                    }
                    break
            if ids["vid"] is not None:
                ports.append({"device": f"/dev/{entry.name}", **ids, "description": ""})
        return ports
    if sys.platform == "darwin":
        return [{"device": str(p), "vid": None, "pid": None, "description": ""} for p in sorted(Path("/dev").glob("cu.usbmodem*"))]
    if sys.platform == "win32":
        try:
            import winreg

            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DEVICEMAP\SERIALCOMM")
            index = 0
            while True:
                try:
                    _, value, _ = winreg.EnumValue(key, index)
                except OSError:
                    break
                ports.append({"device": value, "vid": None, "pid": None, "description": ""})
                index += 1
        except OSError:
            pass
    return ports


def samba_ports(ports: list[dict[str, Any]]) -> list[str]:
    return [p["device"] for p in ports if (p.get("vid"), p.get("pid")) == SAMBA_ID]


def find_bossac(explicit: str | None = None) -> str | None:
    if explicit:
        return explicit if Path(explicit).exists() or shutil.which(explicit) else None
    for name in ("bossac", "bossac.exe"):
        found = shutil.which(name)
        if found:
            return found
    for candidate in (r"C:\Program Files\BOSSA\bossac.exe", r"C:\Program Files (x86)\BOSSA\bossac.exe",
                      "/Applications/BOSSA.app/Contents/MacOS/bossac"):
        if Path(candidate).exists():
            return candidate
    return None


def bossac_command(bossac: str, port: str, image: str) -> list[str]:
    """Erase, write, verify, boot from flash (GPNVM2), reset. bossac knows the chip itself."""
    return [bossac, f"--port={port}", "--erase", "--write", "--verify", "--boot=1", "--reset", image]


# --- drives of the bootloader ---------------------------------------------------------------


def list_drives() -> set[str]:
    """Mounted removable drives (where the bootloader's USB drive appears)."""
    drives: set[str] = set()
    if sys.platform == "win32":
        import ctypes

        mask = ctypes.windll.kernel32.GetLogicalDrives()  # type: ignore[attr-defined]
        for i in range(26):
            if mask & (1 << i):
                root = f"{chr(65 + i)}:\\"
                if ctypes.windll.kernel32.GetDriveTypeW(root) == 2:  # type: ignore[attr-defined]
                    drives.add(root)
        return drives
    bases = [Path("/Volumes")] if sys.platform == "darwin" else [Path("/media"), Path("/run/media"), Path("/mnt")]
    for base in bases:
        if not base.is_dir():
            continue
        for child in base.iterdir():
            if child.is_dir() and os.path.ismount(child):
                drives.add(str(child))
            elif child.is_dir():  # /media/<user>/<label>
                for sub in child.iterdir():
                    if sub.is_dir() and os.path.ismount(sub):
                        drives.add(str(sub))
    return drives


def copy_firmware(image: Path, drive: str) -> str:
    target = Path(drive) / FIRMWARE
    with image.open("rb") as src, target.open("wb") as dst:
        shutil.copyfileobj(src, dst)
        dst.flush()
        os.fsync(dst.fileno())
    if hasattr(os, "sync"):
        os.sync()
    return str(target)


# --- network check --------------------------------------------------------------------------


_MAC = re.compile(r"\b([0-9a-f]{1,2}[:-]){5}[0-9a-f]{1,2}\b", re.I)
_IP = re.compile(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b")


def parse_neighbours(text: str) -> list[tuple[str, str]]:
    """(ip, mac) of Cubes with a-culfw in `ip neigh` / `arp -a` output (Linux, macOS, Windows)."""
    found: list[tuple[str, str]] = []
    for line in text.splitlines():
        mac = _MAC.search(line)
        ip = _IP.search(line)
        if not mac or not ip:
            continue
        # macOS drops leading zeros (0:80:41:…): normalise before comparing.
        norm = ":".join(f"{int(part, 16):02x}" for part in re.split("[:-]", mac.group(0)))
        if norm.startswith(CUBE_MAC_PREFIX) and (ip.group(1), norm) not in found:
            found.append((ip.group(1), norm))
    return found


def neighbours() -> list[tuple[str, str]]:
    for command in (["ip", "neigh"], ["arp", "-a"], ["arp", "-an"]):
        try:
            out = subprocess.run(command, capture_output=True, text=True, timeout=10).stdout
        except (OSError, subprocess.SubprocessError):
            continue
        if out:
            return parse_neighbours(out)
    return []


def probe_culfw(host: str, port: int = CUL_PORT, timeout: float = 4.0) -> str | None:
    """Version line of the firmware (`V`), None if nothing answers like a culfw."""
    with socket.create_connection((host, port), timeout=timeout) as sock:
        sock.settimeout(timeout)
        sock.sendall(b"V\r\n")
        data = b""
        deadline = time.monotonic() + timeout
        while b"\n" not in data and time.monotonic() < deadline:
            chunk = sock.recv(256)
            if not chunk:
                break
            data += chunk
    line = data.decode("ascii", "replace").strip().splitlines()[0] if data.strip() else ""
    return line if "culfw" in line.lower() else None


# --- export ---------------------------------------------------------------------------------


def run_export(host: str, out_dir: Path, port: int = cube_export.DEFAULT_PORT) -> dict[str, Any]:
    lines = cube_export.read_lines(host, port)
    (out_dir / "cube_dump.txt").write_text("\r\n".join(lines) + "\r\n", encoding="ascii", errors="replace")
    cube = cube_export.parse_lines(lines)
    export = cube_export.build_export(cube)
    out = out_dir / "eq3_max_export.json"
    out.write_text(json.dumps(export, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    rooms = [
        {"name": name, "devices": [d["name"] for d in export["devices"] if d["group"] == room_id]}
        for room_id, name in sorted(cube.rooms.items())
    ]
    return {
        "file": str(out), "address": cube.address, "count": len(export["devices"]),
        "rooms": rooms, "problems": cube.problems,
    }


# --- web server -----------------------------------------------------------------------------


@dataclass
class Session:
    token: str
    work: Path
    bossac: str | None = None
    files: dict[str, Any] = field(default_factory=dict)
    drives_before: set[str] = field(default_factory=set)
    lock: threading.Lock = field(default_factory=threading.Lock)


class Handler(BaseHTTPRequestHandler):
    session: Session
    server_version = "cube-flash"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002 - quiet
        pass

    def _host_ok(self) -> bool:
        # Against DNS rebinding: only our own address in the Host header.
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return host in ("127.0.0.1", "localhost")

    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, data: Any, code: int = 200) -> None:
        self._send(code, json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def do_GET(self) -> None:
        if not self._host_ok():
            self._send(403, b"forbidden", "text/plain")
            return
        if self.path.split("?")[0] == "/":
            page = PAGE.replace("__TOKEN__", self.session.token).replace("__VERSION__", html.escape(FIRMWARE_ZIP))
            page = page.replace("__WORK__", html.escape(str(self.session.work)))
            self._send(200, page.encode(), "text/html; charset=utf-8")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self) -> None:
        if not self._host_ok() or not secrets.compare_digest(self.headers.get("X-Token", ""), self.session.token):
            self._json({"error": "forbidden"}, 403)
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_UPLOAD:
            self._json({"error": "too_large"}, 413)
            return
        raw = self.rfile.read(length) if length else b""
        action = self.path.removeprefix("/api/")
        try:
            if action == "firmware":
                result = self._firmware(raw)
            else:
                body = json.loads(raw or b"{}")
                handler = getattr(self, f"_api_{action}", None)
                if handler is None:
                    self._json({"error": "unknown"}, 404)
                    return
                with self.session.lock:
                    result = handler(body)
        except Exception as err:  # noqa: BLE001 - every failure goes back to the page, never silence
            # The console shows the whole story; the page shows the line to report (#25).
            traceback.print_exc()
            self._json({"error": f"{type(err).__name__}: {err}"}, 200)
            return
        self._json(result)

    def _firmware(self, raw: bytes) -> dict[str, Any]:
        zip_path = self.session.work / FIRMWARE_ZIP
        zip_path.write_bytes(raw)
        result = check_zip(zip_path, self.session.work / "firmware")
        self.session.files = result["files"]
        return result

    def _api_state(self, body: dict[str, Any]) -> dict[str, Any]:
        return {"bossac": self.session.bossac, "work": str(self.session.work), "files": self.session.files,
                "platform": sys.platform}

    def _api_export(self, body: dict[str, Any]) -> dict[str, Any]:
        host = str(body.get("host") or "").strip()
        if not host:
            return {"error": "host_missing"}
        try:
            return run_export(host, self.session.work, int(body.get("port") or cube_export.DEFAULT_PORT))
        except OSError as err:
            return {"error": "no_connection", "detail": str(err)}

    def _api_ports(self, body: dict[str, Any]) -> dict[str, Any]:
        if body.get("bossac"):
            self.session.bossac = find_bossac(str(body["bossac"]))
        ports = list_serial_ports()
        return {"ports": ports, "samba": samba_ports(ports), "bossac": self.session.bossac}

    def _api_bootloader(self, body: dict[str, Any]) -> dict[str, Any]:
        image = self.session.files.get(BOOTLOADER)
        if not image:
            return {"error": "no_firmware"}
        if not self.session.bossac:
            return {"error": "no_bossac"}
        port = str(body.get("port") or "").strip()
        if not port:
            return {"error": "no_port"}
        command = bossac_command(self.session.bossac, port, image["path"])
        run = subprocess.run(command, capture_output=True, text=True, timeout=180)
        return {"command": " ".join(command), "rc": run.returncode, "output": (run.stdout + run.stderr)[-6000:]}

    def _api_drives_before(self, body: dict[str, Any]) -> dict[str, Any]:
        self.session.drives_before = list_drives()
        return {"drives": sorted(self.session.drives_before)}

    def _api_drives_new(self, body: dict[str, Any]) -> dict[str, Any]:
        now = list_drives()
        return {"new": sorted(now - self.session.drives_before), "all": sorted(now)}

    def _api_copy(self, body: dict[str, Any]) -> dict[str, Any]:
        image = self.session.files.get(FIRMWARE)
        if not image:
            return {"error": "no_firmware"}
        drive = str(body.get("drive") or "")
        if drive not in list_drives():
            return {"error": "no_drive"}
        return {"copied": copy_firmware(Path(image["path"]), drive)}

    def _api_check(self, body: dict[str, Any]) -> dict[str, Any]:
        hosts = [h for h in [str(body.get("host") or "").strip()] if h]
        found = neighbours()
        hosts += [ip for ip, _ in found if ip not in hosts]
        results = []
        for host in hosts:
            try:
                version = probe_culfw(host)
            except OSError as err:
                version, error = None, str(err)
            else:
                error = None
            results.append({"host": host, "version": version, "error": error})
        return {"neighbours": [{"ip": ip, "mac": mac} for ip, mac in found], "results": results}

    def _api_quit(self, body: dict[str, Any]) -> dict[str, Any]:
        threading.Thread(target=self.server.shutdown, daemon=True).start()
        return {"ok": True}


FALLBACK_WORK = "eq3_max-cube"


def writable(folder: Path) -> bool:
    """Whether files can be written there: created if missing, tried with a real file."""
    try:
        folder.mkdir(parents=True, exist_ok=True)
        probe = folder / f".cube_flash_{secrets.token_hex(4)}"
        probe.write_bytes(b"")
        probe.unlink()
    except OSError:
        return False
    return True


def choose_work(explicit: Path | None, cwd: Path, home: Path) -> Path | None:
    """Work folder: the one asked for, else the current folder, else one in the user's home.
    #25: started below the Python installation on Windows (C:\\Program Files), nothing could
    be written and the upload failed. None: no writable folder."""
    if explicit is not None:
        return explicit.resolve() if writable(explicit) else None
    for folder in (cwd, home / FALLBACK_WORK):
        if writable(folder):
            return folder.resolve()
    return None


def make_server(work: Path, bossac: str | None = None, port: int = 0) -> tuple[ThreadingHTTPServer, Session]:
    session = Session(token=secrets.token_urlsafe(24), work=work, bossac=find_bossac(bossac))
    handler = type("BoundHandler", (Handler,), {"session": session})
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    return server, session


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--work", type=Path, help="folder for export, dump and firmware (default: the current "
                        f"folder, if it cannot be written ~/{FALLBACK_WORK})")
    parser.add_argument("--bossac", help="path to bossac, if it is not found on its own")
    parser.add_argument("--port", type=int, default=0, help="port of the page (default: any free one)")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args(argv)
    work = choose_work(args.work, Path.cwd(), Path.home())
    if work is None:
        print(f"Kann im Arbeitsordner nicht schreiben / cannot write to the work folder: {args.work or Path.cwd()}"
              " – anderen Ordner mit --work wählen / choose another one with --work", file=sys.stderr)
        return 1
    server, _ = make_server(work, args.bossac, args.port)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print("Cube-Assistent – bisher an einem echten Cube erprobt / tested on one real Cube so far")
    print(f"Arbeitsordner / work folder: {work}")
    print(f"Im Browser öffnen / open in the browser: {url}")
    print("Beenden mit Strg+C / quit with Ctrl+C")
    if not args.no_browser:
        threading.Timer(0.5, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    server.server_close()
    return 0


PAGE = r"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cube-Assistent – eq3_max</title>
<style>
  :root { --bg:#f4f5f7; --card:#fff; --text:#1d232b; --muted:#5f6b78; --line:#e2e5ea; --accent:#0a7bd6;
          --ok:#1f8a4c; --warn:#b26a00; --err:#c62828; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#111418; --card:#1b2027; --text:#e7eaee; --muted:#9aa5b1; --line:#2c333c; --accent:#4aa8ff;
            --ok:#4cc27d; --warn:#f0a43a; --err:#ff6b6b; } }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--text); font:15px/1.5 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
  header { padding:20px 24px 8px; max-width:860px; margin:auto; }
  header h1 { margin:0; font-size:22px; }
  header p { margin:4px 0 0; color:var(--muted); }
  main { max-width:860px; margin:auto; padding:8px 16px 40px; }
  .banner { border-left:4px solid var(--err); background:color-mix(in srgb, var(--err) 10%, var(--card));
            padding:12px 16px; border-radius:10px; margin:8px 0 16px; }
  section { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:16px 18px; margin:12px 0; }
  section h2 { margin:0 0 8px; font-size:17px; display:flex; gap:10px; align-items:center; }
  .num { width:26px; height:26px; border-radius:50%; background:var(--accent); color:#fff; display:inline-flex;
         align-items:center; justify-content:center; font-size:14px; flex:none; }
  section.done .num { background:var(--ok); }
  ol, ul { margin:6px 0; padding-left:22px; }
  .row { display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin:10px 0 4px; }
  input[type=text] { font:inherit; padding:7px 10px; border:1px solid var(--line); border-radius:8px; background:var(--bg); color:var(--text); min-width:220px; }
  select { font:inherit; padding:6px 8px; border-radius:8px; border:1px solid var(--line); background:var(--bg); color:var(--text); }
  button { font:inherit; padding:7px 14px; border-radius:8px; border:1px solid var(--accent); background:var(--accent); color:#fff; cursor:pointer; }
  button.ghost { background:transparent; color:var(--accent); }
  button:disabled { opacity:.5; cursor:default; }
  .out { margin-top:8px; padding:10px 12px; border-radius:8px; background:var(--bg); white-space:pre-wrap; font:13px/1.45 ui-monospace, Menlo, Consolas, monospace; display:none; max-height:300px; overflow:auto; }
  .out.show { display:block; }
  .msg { margin-top:8px; }
  .ok { color:var(--ok); } .warn { color:var(--warn); } .err { color:var(--err); }
  .hint { color:var(--muted); font-size:13.5px; }
  code { font:13px ui-monospace, Menlo, Consolas, monospace; background:var(--bg); padding:1px 5px; border-radius:5px; }
  a { color:var(--accent); }
  footer { max-width:860px; margin:auto; padding:0 24px 30px; color:var(--muted); font-size:13px; }
</style>
</head>
<body>
<header>
  <h1 data-t="title"></h1>
  <p data-t="subtitle"></p>
</header>
<main>
  <div class="banner" data-t="untested"></div>

  <section id="s1">
    <h2><span class="num">1</span><span data-t="s1"></span></h2>
    <ul>
      <li data-t="s1a"></li><li data-t="s1b"></li><li data-t="s1c"></li><li data-t="s1d"></li>
      <li><span data-t="workDir"></span> <code>__WORK__</code></li>
    </ul>
    <div class="row"><label><input type="checkbox" id="understood"> <span data-t="s1ok"></span></label></div>
  </section>

  <section id="s2">
    <h2><span class="num">2</span><span data-t="s2"></span></h2>
    <p data-t="s2a"></p>
    <div class="row"><input type="text" id="host" placeholder="192.0.2.50"><button id="export" data-t="s2btn"></button></div>
    <div class="msg" id="exportMsg"></div>
    <p class="hint" data-t="s2skip"></p>
  </section>

  <section id="s3">
    <h2><span class="num">3</span><span data-t="s3"></span></h2>
    <p data-t="s3a"></p>
    <div class="row"><input type="file" id="zip" accept=".zip"></div>
    <div class="msg" id="zipMsg"></div>
  </section>

  <section id="s4">
    <h2><span class="num">4</span><span data-t="s4"></span></h2>
    <ol><li data-t="s4a"></li><li data-t="s4b"></li><li data-t="s4c"></li><li data-t="s4d"></li></ol>
    <div class="row"><button id="ports" data-t="s4btn"></button></div>
    <div class="msg" id="portsMsg"></div>
  </section>

  <section id="s5">
    <h2><span class="num">5</span><span data-t="s5"></span></h2>
    <p data-t="s5a"></p>
    <div class="row"><span data-t="port"></span> <select id="port"></select>
      <input type="text" id="bossac" data-tp="bossacPath"><button class="ghost" id="bossacSet" data-t="bossacSet"></button></div>
    <div class="msg" id="bossacMsg"></div>
    <div class="row"><button id="writeBoot" data-t="s5btn"></button></div>
    <div class="msg" id="bootMsg"></div>
    <div class="out" id="bootOut"></div>
    <details class="hint"><summary data-t="sambaTitle"></summary><ol>
      <li data-t="samba1"></li><li data-t="samba2"></li><li data-t="samba3"></li><li data-t="samba4"></li></ol></details>
  </section>

  <section id="s6">
    <h2><span class="num">6</span><span data-t="s6"></span></h2>
    <ol><li data-t="s6a"></li><li data-t="s6b"></li><li data-t="s6c"></li></ol>
    <div class="row"><button class="ghost" id="before" data-t="s6before"></button><button id="drives" data-t="s6btn"></button>
      <select id="drive"></select><button id="copy" data-t="s6copy" disabled></button></div>
    <div class="msg" id="copyMsg"></div>
    <p class="hint" data-t="s6update"></p>
  </section>

  <section id="s7">
    <h2><span class="num">7</span><span data-t="s7"></span></h2>
    <p data-t="s7a"></p>
    <div class="row"><input type="text" id="cubeIp" data-tp="ipOptional"><button id="check" data-t="s7btn"></button></div>
    <div class="msg" id="checkMsg"></div>
    <p data-t="s7b"></p>
  </section>
</main>
<footer><span data-t="footer"></span> <button class="ghost" id="quit" data-t="quit"></button></footer>
<script>
const TOKEN = "__TOKEN__";
const ZIP = "__VERSION__";
const T = {
de: {
  title: "Cube-Assistent für eq3_max",
  subtitle: "Vom MAX! Cube mit eQ-3-Firmware zum Funkmodul mit a-culfw – ohne ein Gerät neu anzulernen.",
  untested: "<b>Bisher an einem echten Cube erprobt.</b> Gebaut nach der Anleitung von a-culfw. Das Flashen löscht die eQ-3-Firmware endgültig; sie lässt sich nicht wiederherstellen. Bitte erst die Schritte lesen und bei Unsicherheit in den <a href='https://github.com/ma-schmitz/eq3_max/discussions' target='_blank'>Diskussionen</a> fragen.",
  s1: "Vorab", s1a: "Danach laufen MAX!-Software, App und die HA-Integration „MAX! Cube“ nicht mehr mit diesem Cube.",
  s1b: "Für Schritt 4 wird der Cube geöffnet und auf der Platine die Kontakte <b>J1</b> kurz überbrückt.",
  s1c: "Firmware: das originale a-culfw von heliflieger, <b>nicht</b> fensoft/a-culfw (MQTT-Firmware, anderes Flash-Layout).",
  s1d: "Für Schritt 5 wird <a href='" + "https://github.com/shumatech/BOSSA/releases" + "' target='_blank'>bossac (BOSSA)</a> gebraucht – oder SAM-BA von Microchip unter Windows.",
  s1ok: "Verstanden – weiter",
  s2: "Geräte sichern (Export)",
  s2a: "Der Cube läuft noch mit eQ-3-Firmware und hängt im Netz. MAX!-Software, App und die HA-Integration „MAX! Cube“ vorher beenden (der Cube bedient nur eine Verbindung). IP-Adresse des Cubes:",
  s2btn: "Exportieren", s2skip: "Schon mit cube_export.py exportiert? Dann weiter mit Schritt 3. Ohne Export müssen nach dem Flashen alle Geräte neu angelernt werden.",
  s3: "Firmware wählen",
  s3a: "Die Datei <code>" + ZIP + "</code> aus dem <a href='https://www.mediafire.com/folder/iuf7lue8r578c/a-culfw' target='_blank'>a-culfw-Downloadordner</a> laden und hier auswählen. Der Assistent prüft die Prüfsumme und nimmt <code>bootloader_CUBE.bin</code> und <code>CUBE_BL.bin</code> aus dem Ordner CUBe.",
  s4: "eQ-3-Firmware löschen",
  s4a: "Cube von Strom, Netzwerk und USB trennen, Gehäuse öffnen.",
  s4b: "Die beiden Kontakte <b>J1</b> auf der Platine überbrücken (Jumper oder Draht).",
  s4c: "USB-Kabel mit dem Rechner verbinden, ein paar Sekunden warten, wieder abziehen. Das löscht den Flash.",
  s4d: "Brücke an J1 entfernen, USB wieder anstecken. Der Cube meldet sich jetzt als SAM-BA-Gerät (USB 03eb:6124).",
  s4btn: "Nach dem Gerät suchen",
  s5: "Bootloader schreiben",
  s5a: "bossac schreibt <code>bootloader_CUBE.bin</code>, prüft ihn und stellt auf „von Flash starten“ (GPNVM2). Danach USB abziehen.",
  port: "Anschluss:", bossacPath: "Pfad zu bossac (falls nicht gefunden)", bossacSet: "übernehmen",
  s5btn: "Bootloader schreiben",
  sambaTitle: "Ohne bossac: mit SAM-BA unter Windows (Anleitung a-culfw)",
  samba1: "SAM-BA 2.xx als Administrator starten, den neuen COM-Port wählen, Board at91sam7x256-ek oder at91sam7x512-ek (nach verbautem Chip), Connect.",
  samba2: "Reiter Flash: bei „Send File Name“ bootloader_CUBE.bin wählen (liegt im Arbeitsordner unter firmware/), Send File.",
  samba3: "Die Frage nach dem Sperren des Flash mit <b>Nein</b> beantworten.",
  samba4: "Bei Scripts „Boot from Flash (GPNVM2)“ wählen, Execute. SAM-BA schließen, USB abziehen.",
  s6: "a-culfw aufspielen",
  s6a: "Cube noch abgezogen: erst „Laufwerke merken“ drücken.",
  s6b: "Den Knopf an der Unterseite gedrückt halten, USB anstecken, Knopf loslassen. LED D1 blinkt viermal pro Sekunde, ein USB-Laufwerk erscheint.",
  s6c: "„Laufwerk suchen“, dann „CUBE_BL.bin kopieren“. Der Cube startet neu, D1 blinkt danach im Sekundentakt.",
  s6before: "Laufwerke merken", s6btn: "Laufwerk suchen", s6copy: "CUBE_BL.bin kopieren",
  s6update: "Update eines Cubes, der schon a-culfw hat: nur Schritt 6 und 7 (statt des Knopfs geht auch das Kommando B01).",
  s7: "Prüfen und in eq3_max einrichten",
  s7a: "Cube mit dem Netzwerk verbinden (Strom über USB). a-culfw holt sich per DHCP eine Adresse; die MAC beginnt mit 00:80:41. Der Assistent sucht ihn und fragt die Version ab (Port 2323).",
  ipOptional: "IP (optional)", s7btn: "Cube suchen",
  s7b: "Dann in Home Assistant eq3_max einrichten: Netzwerk-Funkmodul mit dieser Adresse, als Zentralen-Adresse die aus Schritt 2, bei „Geräte übernehmen“ JSON und die Exportdatei nach /config/eq3_max_export.json kopieren. Anleitung: <a href='https://ma-schmitz.github.io/eq3_max/de/umstieg/cube/' target='_blank'>Vom MAX! Cube</a>.",
  footer: "Bitte in den Diskussionen kurz berichten, ob es geklappt hat – danke!", quit: "Assistent beenden",
  busy: "läuft …", noConn: "Keine Verbindung zum Cube: ", devices: "{n} Geräte exportiert nach ", address: "Zentralen-Adresse (notieren!): ",
  room: "Raum", problems: "Probleme: ", noAddress: "Keine Zentralen-Adresse empfangen – nicht flashen!",
  shaOk: "Prüfsumme stimmt.", shaBad: "Prüfsumme weicht ab – das ist nicht die erwartete Datei. Nur fortfahren, wenn du weißt, warum.",
  filesOk: "Gefunden: ", filesMissing: "bootloader_CUBE.bin oder CUBE_BL.bin fehlt im ZIP.", badZip: "Das ist keine ZIP-Datei.",
  samba: "SAM-BA-Gerät gefunden: ", noSamba: "Kein SAM-BA-Gerät (03eb:6124) gefunden. Schritt 4 wiederholen; ohne USB-Kennungen (macOS/Windows ohne pyserial) den Anschluss unten selbst wählen.",
  bossacOk: "bossac: ", noBossac: "bossac nicht gefunden. Installieren (Linux: Paket bossa-cli; sonst <a href='https://github.com/shumatech/BOSSA/releases' target='_blank'>BOSSA</a>) oder Pfad angeben – oder SAM-BA unten.",
  bootOk: "Bootloader geschrieben. USB abziehen und weiter mit Schritt 6.", bootFail: "bossac meldet einen Fehler (Ausgabe unten). Nicht weitermachen; in den Diskussionen mit der Ausgabe fragen.",
  noFirmware: "Erst in Schritt 3 die Firmware wählen.", noPort: "Anschluss wählen.",
  remembered: "Laufwerke gemerkt.", newDrive: "Neues Laufwerk: ", noNewDrive: "Kein neues Laufwerk. Knopf beim Anstecken gehalten? Blinkt D1 schnell? Notfalls das Laufwerk in der Liste selbst wählen.",
  copied: "Kopiert nach ", wait: "Der Cube startet neu. Wenn D1 im Sekundentakt blinkt: weiter mit Schritt 7.", noDrive: "Laufwerk nicht mehr da.", workDir: "Arbeitsordner (Export, Firmware):",
  failed: "Das hat nicht geklappt. Bitte diese Meldung und die Ausgabe im Konsolenfenster in den Diskussionen posten: ", noAnswer: "Der Assistent antwortet nicht – läuft das Konsolenfenster noch?",
  found: "a-culfw antwortet: ", notFound: "Kein Cube mit a-culfw gefunden. Netzwerkkabel? Ein paar Sekunden warten und erneut suchen, oder die IP aus dem Router eintragen.",
  neighbour: "Im Netz gesehen (MAC 00:80:41…): ", bye: "Assistent beendet. Fenster kann geschlossen werden.",
},
en: {
  title: "Cube assistant for eq3_max",
  subtitle: "From the MAX! Cube with eQ-3 firmware to a radio module with a-culfw – without pairing any device again.",
  untested: "<b>Tested on one real Cube so far.</b> Built after the a-culfw guide. Flashing erases the eQ-3 firmware for good; it cannot be restored. Please read the steps first and ask in the <a href='https://github.com/ma-schmitz/eq3_max/discussions' target='_blank'>discussions</a> if unsure.",
  s1: "Before you start", s1a: "Afterwards the MAX! software, the app and Home Assistant's \"MAX! Cube\" integration no longer work with this Cube.",
  s1b: "For step 4 the Cube is opened and the contacts <b>J1</b> on the board are bridged briefly.",
  s1c: "Firmware: the original a-culfw by heliflieger, <b>not</b> fensoft/a-culfw (MQTT firmware, different flash layout).",
  s1d: "Step 5 needs <a href='https://github.com/shumatech/BOSSA/releases' target='_blank'>bossac (BOSSA)</a> – or Microchip's SAM-BA on Windows.",
  s1ok: "Understood – continue",
  s2: "Save the devices (export)",
  s2a: "The Cube still runs the eQ-3 firmware and is in the network. Close the MAX! software, the app and Home Assistant's \"MAX! Cube\" integration first (the Cube serves one connection). IP address of the Cube:",
  s2btn: "Export", s2skip: "Already exported with cube_export.py? Then go on with step 3. Without an export every device has to be paired again after flashing.",
  s3: "Choose the firmware",
  s3a: "Download <code>" + ZIP + "</code> from the <a href='https://www.mediafire.com/folder/iuf7lue8r578c/a-culfw' target='_blank'>a-culfw download folder</a> and choose it here. The assistant checks the checksum and takes <code>bootloader_CUBE.bin</code> and <code>CUBE_BL.bin</code> from the CUBe folder.",
  s4: "Erase the eQ-3 firmware",
  s4a: "Disconnect the Cube from power, network and USB, open the case.",
  s4b: "Bridge the two contacts <b>J1</b> on the board (jumper or wire).",
  s4c: "Connect the USB cable to the computer, wait a few seconds, unplug it again. This erases the flash.",
  s4d: "Remove the bridge on J1, plug USB in again. The Cube now shows up as a SAM-BA device (USB 03eb:6124).",
  s4btn: "Look for the device",
  s5: "Write the bootloader",
  s5a: "bossac writes <code>bootloader_CUBE.bin</code>, verifies it and sets \"boot from flash\" (GPNVM2). Then unplug USB.",
  port: "Port:", bossacPath: "path to bossac (if not found)", bossacSet: "use",
  s5btn: "Write bootloader",
  sambaTitle: "Without bossac: with SAM-BA on Windows (a-culfw guide)",
  samba1: "Start SAM-BA 2.xx as administrator, choose the new COM port, board at91sam7x256-ek or at91sam7x512-ek (depending on the chip), Connect.",
  samba2: "Tab Flash: at \"Send File Name\" choose bootloader_CUBE.bin (in the work folder under firmware/), Send File.",
  samba3: "Answer the question about locking the flash with <b>No</b>.",
  samba4: "At Scripts choose \"Boot from Flash (GPNVM2)\", Execute. Close SAM-BA, unplug USB.",
  s6: "Install a-culfw",
  s6a: "Cube still unplugged: press \"Remember drives\" first.",
  s6b: "Hold the button on the bottom, plug USB in, let go. LED D1 blinks four times a second, a USB drive appears.",
  s6c: "\"Find drive\", then \"Copy CUBE_BL.bin\". The Cube restarts; D1 then blinks once a second.",
  s6before: "Remember drives", s6btn: "Find drive", s6copy: "Copy CUBE_BL.bin",
  s6update: "Updating a Cube that already runs a-culfw: only steps 6 and 7 (instead of the button the command B01 works too).",
  s7: "Check and set up in eq3_max",
  s7a: "Connect the Cube to the network (power through USB). a-culfw gets an address by DHCP; the MAC starts with 00:80:41. The assistant looks for it and asks for the version (port 2323).",
  ipOptional: "IP (optional)", s7btn: "Find the Cube",
  s7b: "Then set up eq3_max in Home Assistant: network radio module with this address, as hub address the one from step 2, for \"Take over devices\" JSON, and copy the export file to /config/eq3_max_export.json. Guide: <a href='https://ma-schmitz.github.io/eq3_max/umstieg/cube/' target='_blank'>From the MAX! Cube</a>.",
  footer: "Please tell us briefly in the discussions whether it worked – thank you!", quit: "Quit the assistant",
  busy: "working …", noConn: "No connection to the Cube: ", devices: "{n} devices exported to ", address: "Hub address (note it down!): ",
  room: "Room", problems: "Problems: ", noAddress: "No hub address received – do not flash!",
  shaOk: "Checksum matches.", shaBad: "Checksum differs – this is not the expected file. Only go on if you know why.",
  filesOk: "Found: ", filesMissing: "bootloader_CUBE.bin or CUBE_BL.bin is missing in the ZIP.", badZip: "This is no ZIP file.",
  samba: "SAM-BA device found: ", noSamba: "No SAM-BA device (03eb:6124) found. Repeat step 4; without USB IDs (macOS/Windows without pyserial) choose the port below yourself.",
  bossacOk: "bossac: ", noBossac: "bossac not found. Install it (Linux: package bossa-cli; otherwise <a href='https://github.com/shumatech/BOSSA/releases' target='_blank'>BOSSA</a>) or give the path – or SAM-BA below.",
  bootOk: "Bootloader written. Unplug USB and go on with step 6.", bootFail: "bossac reports an error (output below). Do not go on; ask in the discussions with the output.",
  noFirmware: "Choose the firmware in step 3 first.", noPort: "Choose a port.",
  remembered: "Drives remembered.", newDrive: "New drive: ", noNewDrive: "No new drive. Button held while plugging in? Is D1 blinking fast? If need be choose the drive in the list yourself.",
  copied: "Copied to ", wait: "The Cube restarts. When D1 blinks once a second: go on with step 7.", noDrive: "Drive is gone.", workDir: "Work folder (export, firmware):",
  failed: "That did not work. Please post this message and the output of the console window in the discussions: ", noAnswer: "The assistant does not answer – is the console window still running?",
  found: "a-culfw answers: ", notFound: "No Cube with a-culfw found. Network cable? Wait a few seconds and search again, or enter the IP from the router.",
  neighbour: "Seen in the network (MAC 00:80:41…): ", bye: "Assistant stopped. You can close the window.",
}};
const lang = (navigator.language || "en").toLowerCase().startsWith("de") ? "de" : "en";
document.documentElement.lang = lang;
const t = (k, v = {}) => (T[lang][k] || k).replace(/\{(\w+)\}/g, (_, n) => v[n]);
document.querySelectorAll("[data-t]").forEach((el) => { el.innerHTML = t(el.dataset.t); });
document.querySelectorAll("[data-tp]").forEach((el) => { el.placeholder = t(el.dataset.tp); });
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const say = (id, text, cls = "") => { $(id).className = "msg " + cls; $(id).innerHTML = text; };
const done = (id) => $(id).classList.add("done");

async function api(action, body, raw) {
  // Never fail silently (#25): a broken connection or an answer that is no JSON becomes an error.
  let res;
  try { res = await fetch("/api/" + action, { method: "POST", headers: { "X-Token": TOKEN, "Content-Type": raw ? "application/zip" : "application/json" }, body: raw || JSON.stringify(body || {}) }); }
  catch (err) { return { error: t("noAnswer") + " (" + err + ")" }; }
  try { return await res.json(); } catch (err) { return { error: "HTTP " + res.status }; }
}
// Anything still going wrong in a step shows up instead of doing nothing.
window.addEventListener("unhandledrejection", (ev) => alert(t("failed") + (ev.reason && ev.reason.message || ev.reason)));
async function busy(button, fn) { button.disabled = true; const label = button.innerHTML; button.innerHTML = t("busy"); try { await fn(); } finally { button.disabled = false; button.innerHTML = label; } }

const steps = ["s2", "s3", "s4", "s5", "s6", "s7"];
function lock() { const on = $("understood").checked; steps.forEach((s) => $(s).querySelectorAll("button,input,select").forEach((el) => { if (el.id !== "copy") el.disabled = !on; })); if (on) done("s1"); }
$("understood").addEventListener("change", lock); lock();

$("export").onclick = () => busy($("export"), async () => {
  const r = await api("export", { host: $("host").value });
  if (r.error) return say("exportMsg", t("noConn") + esc(r.detail || r.error), "err");
  let text = t("devices", { n: r.count }) + "<code>" + esc(r.file) + "</code><br>";
  text += r.address ? "<b>" + t("address") + esc(r.address) + "</b>" : "<b class='err'>" + t("noAddress") + "</b>";
  text += "<ul>" + r.rooms.map((x) => "<li>" + esc(x.name) + ": " + esc(x.devices.join(", ") || "–") + "</li>").join("") + "</ul>";
  if (r.problems.length) text += "<div class='warn'>" + t("problems") + esc(r.problems.join("; ")) + "</div>";
  say("exportMsg", text, r.address && r.count ? "" : "err");
  if (r.address && r.count) done("s2");
});

$("zip").onchange = async () => {
  const file = $("zip").files[0]; if (!file) return;
  const r = await api("firmware", null, await file.arrayBuffer());
  if (r.error === "bad_zip") return say("zipMsg", t("badZip"), "err");
  if (r.error && r.error !== "files_missing") return say("zipMsg", t("failed") + "<code>" + esc(r.error) + "</code>", "err");
  let text = r.sha_ok ? "<span class='ok'>" + t("shaOk") + "</span>" : "<span class='err'>" + t("shaBad") + "</span><br><code>" + esc(r.sha256) + "</code>";
  text += "<br>" + (r.error === "files_missing" ? "<span class='err'>" + t("filesMissing") + "</span>" : t("filesOk") + Object.values(r.files).map((f) => "<code>" + esc(f.member) + "</code>").join(", "));
  say("zipMsg", text);
  if (!r.error) done("s3");
};

function fillPorts(r) {
  const sel = $("port"); sel.innerHTML = "";
  r.ports.forEach((p) => { const o = document.createElement("option"); o.value = p.device; o.textContent = p.device + (p.vid != null ? ` (${p.vid.toString(16).padStart(4, "0")}:${p.pid.toString(16).padStart(4, "0")})` : ""); if (r.samba.includes(p.device)) o.selected = true; sel.appendChild(o); });
  say("bossacMsg", r.bossac ? t("bossacOk") + "<code>" + esc(r.bossac) + "</code>" : t("noBossac"), r.bossac ? "ok" : "warn");
}
$("ports").onclick = () => busy($("ports"), async () => {
  const r = await api("ports", {});
  say("portsMsg", r.samba.length ? t("samba") + "<code>" + esc(r.samba.join(", ")) + "</code>" : t("noSamba"), r.samba.length ? "ok" : "warn");
  if (r.samba.length) done("s4");
  fillPorts(r);
});
$("bossacSet").onclick = async () => fillPorts(await api("ports", { bossac: $("bossac").value }));
$("writeBoot").onclick = () => busy($("writeBoot"), async () => {
  const r = await api("bootloader", { port: $("port").value });
  if (r.error) return say("bootMsg", t({ no_firmware: "noFirmware", no_bossac: "noBossac", no_port: "noPort" }[r.error] || "bootFail") + (r.error.includes(" ") ? " " + esc(r.error) : ""), "err");
  $("bootOut").textContent = "$ " + r.command + "\n" + r.output; $("bootOut").classList.add("show");
  say("bootMsg", r.rc === 0 ? t("bootOk") : t("bootFail"), r.rc === 0 ? "ok" : "err");
  if (r.rc === 0) done("s5");
});

$("before").onclick = async () => { await api("drives_before", {}); say("copyMsg", t("remembered")); };
$("drives").onclick = () => busy($("drives"), async () => {
  const r = await api("drives_new", {});
  const sel = $("drive"); sel.innerHTML = "";
  r.all.forEach((d) => { const o = document.createElement("option"); o.value = d; o.textContent = d; if (r.new.includes(d)) o.selected = true; sel.appendChild(o); });
  $("copy").disabled = !r.all.length;
  say("copyMsg", r.new.length ? t("newDrive") + "<code>" + esc(r.new.join(", ")) + "</code>" : t("noNewDrive"), r.new.length ? "ok" : "warn");
});
$("copy").onclick = () => busy($("copy"), async () => {
  const r = await api("copy", { drive: $("drive").value });
  if (r.error) return say("copyMsg", t(r.error === "no_firmware" ? "noFirmware" : r.error === "no_drive" ? "noDrive" : "") + (r.error.length > 12 ? esc(r.error) : ""), "err");
  say("copyMsg", t("copied") + "<code>" + esc(r.copied) + "</code><br>" + t("wait"), "ok"); done("s6");
});

$("check").onclick = () => busy($("check"), async () => {
  const r = await api("check", { host: $("cubeIp").value });
  const hits = r.results.filter((x) => x.version);
  let text = hits.length ? hits.map((x) => "<span class='ok'>" + t("found") + "</span><b>" + esc(x.host) + "</b> – <code>" + esc(x.version) + "</code>").join("<br>") : "<span class='warn'>" + t("notFound") + "</span>";
  if (r.neighbours.length) text += "<br><span class='hint'>" + t("neighbour") + esc(r.neighbours.map((n) => n.ip + " (" + n.mac + ")").join(", ")) + "</span>";
  say("checkMsg", text); if (hits.length) done("s7");
});
$("quit").onclick = async () => { await api("quit", {}); document.body.innerHTML = "<main><section>" + t("bye") + "</section></main>"; };
</script>
</body>
</html>
"""


if __name__ == "__main__":
    raise SystemExit(main())
