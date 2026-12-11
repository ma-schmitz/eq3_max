"""tools/cube_flash.py: the Cube assistant (no hardware: ZIP, ports, network check, web API)."""

import json
import socket
import threading
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

import pytest

from tools import cube_flash
from tools.cube_flash import (
    BOOTLOADER,
    FIRMWARE,
    bossac_command,
    check_zip,
    make_server,
    parse_neighbours,
    probe_culfw,
    samba_ports,
)

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "cube"
pytestmark = pytest.mark.usefixtures("socket_enabled")


def make_zip(path: Path, members: dict[str, bytes]) -> Path:
    with zipfile.ZipFile(path, "w") as archive:
        for name, data in members.items():
            archive.writestr(name, data)
    return path


def test_zip_takes_the_cube_files_not_cubex4(tmp_path):
    z = make_zip(tmp_path / "fw.zip", {
        "a-culfw/CUBEx4/CUBEx4_BL.bin": b"x4",
        "a-culfw/CUBEx4/bootloader_CUBE.bin": b"wrong",
        "a-culfw/CUBe/bootloader_CUBE.bin": b"boot",
        "a-culfw/CUBe/CUBE_BL.bin": b"firmware",
    })
    result = check_zip(z, tmp_path / "out")
    assert result["error"] is None and result["sha_ok"] is False
    assert Path(result["files"][BOOTLOADER]["path"]).read_bytes() == b"boot"
    assert Path(result["files"][FIRMWARE]["path"]).read_bytes() == b"firmware"


def test_zip_missing_files_and_no_zip(tmp_path):
    assert check_zip(make_zip(tmp_path / "a.zip", {"x/CUBE_BL.bin": b"f"}), tmp_path / "o")["error"] == "files_missing"
    bad = tmp_path / "b.zip"
    bad.write_bytes(b"not a zip")
    assert check_zip(bad, tmp_path / "o")["error"] == "bad_zip"


def test_sha_of_the_known_firmware(tmp_path, monkeypatch):
    z = make_zip(tmp_path / "fw.zip", {"CUBe/bootloader_CUBE.bin": b"b", "CUBe/CUBE_BL.bin": b"f"})
    import hashlib
    monkeypatch.setattr(cube_flash, "FIRMWARE_SHA256", hashlib.sha256(z.read_bytes()).hexdigest())
    assert check_zip(z, tmp_path / "o")["sha_ok"] is True


def test_ports_from_sysfs(tmp_path):
    usb = tmp_path / "devices" / "usb1" / "1-1"
    iface = usb / "1-1:1.0"
    iface.mkdir(parents=True)
    (usb / "idVendor").write_text("03eb\n")
    (usb / "idProduct").write_text("6124\n")
    tty = tmp_path / "class" / "ttyACM0"
    tty.mkdir(parents=True)
    (tty / "device").symlink_to(iface)
    other = tmp_path / "class" / "ttyS0"
    other.mkdir()
    import builtins
    real_import = builtins.__import__

    def no_pyserial(name, *args, **kwargs):
        if name.startswith("serial"):
            raise ImportError(name)
        return real_import(name, *args, **kwargs)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(builtins, "__import__", no_pyserial)
        ports = cube_flash.list_serial_ports(tmp_path / "class")
    assert ports == [{"device": "/dev/ttyACM0", "vid": 0x03EB, "pid": 0x6124, "description": ""}]
    assert samba_ports(ports) == ["/dev/ttyACM0"]


def test_bossac_command():
    cmd = bossac_command("/usr/bin/bossac", "/dev/ttyACM0", "/w/bootloader_CUBE.bin")
    assert cmd == ["/usr/bin/bossac", "--port=/dev/ttyACM0", "--erase", "--write", "--verify", "--boot=1",
                   "--reset", "/w/bootloader_CUBE.bin"]


@pytest.mark.parametrize("text", [
    "192.0.2.77 dev eth0 lladdr 00:80:41:ab:cd:ef REACHABLE\n192.0.2.1 dev eth0 lladdr 11:22:33:44:55:66 STALE",
    "? (192.0.2.77) at 0:80:41:ab:cd:ef on en0 ifscope [ethernet]",  # macOS
    "  192.0.2.77          00-80-41-ab-cd-ef     dynamisch",  # Windows
])
def test_neighbours_find_the_cube(text):
    assert parse_neighbours(text) == [("192.0.2.77", "00:80:41:ab:cd:ef")]


def fake_server(reply: bytes):
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)

    def serve():
        conn, _ = srv.accept()
        with conn:
            conn.recv(64)
            conn.sendall(reply)
        srv.close()

    threading.Thread(target=serve, daemon=True).start()
    return srv.getsockname()[1]


def test_probe_culfw():
    port = fake_server(b"V 1.26.08 a-culfw Build: 324 (2019-01-01) CUBe (F-Band: 868MHz)\r\n")
    assert probe_culfw("127.0.0.1", port).startswith("V 1.26.08 a-culfw")
    assert probe_culfw("127.0.0.1", fake_server(b"HTTP/1.0 400 Bad\r\n")) is None


@pytest.fixture
def assistant(tmp_path):
    server, session = make_server(tmp_path)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}", session
    server.shutdown()
    server.server_close()


def post(base, action, body=None, token=None, raw=None):
    req = urllib.request.Request(f"{base}/api/{action}", data=raw if raw is not None else json.dumps(body or {}).encode(),
                                 headers={"X-Token": token or ""}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.load(resp)


def test_page_carries_the_token(assistant):
    base, session = assistant
    with urllib.request.urlopen(base + "/", timeout=10) as resp:
        page = resp.read().decode()
    assert session.token in page and "__TOKEN__" not in page


def test_actions_need_the_token(assistant):
    base, _ = assistant
    with pytest.raises(urllib.error.HTTPError) as err:
        post(base, "state", token="falsch")
    assert err.value.code == 403


def test_foreign_host_header_refused(assistant):
    base, session = assistant
    req = urllib.request.Request(f"{base}/api/state", data=b"{}", method="POST",
                                 headers={"X-Token": session.token, "Host": "evil.example:80"})
    with pytest.raises(urllib.error.HTTPError) as err:
        urllib.request.urlopen(req, timeout=10)
    assert err.value.code == 403


def test_export_through_the_page(assistant, tmp_path):
    base, session = assistant
    greeting = (FIXTURES / "maxcube_api_2.txt").read_bytes()
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)

    def serve():
        conn, _ = srv.accept()
        with conn:
            conn.sendall(greeting)
        srv.close()

    threading.Thread(target=serve, daemon=True).start()
    result = post(base, "export", {"host": "127.0.0.1", "port": srv.getsockname()[1]}, session.token)
    assert (result["address"], result["count"]) == ("015D2A", 3)
    assert json.loads((tmp_path / "eq3_max_export.json").read_text())["source"] == "cube"
    assert (tmp_path / "cube_dump.txt").exists()


def test_export_without_cube(assistant):
    base, session = assistant
    closed = socket.socket()
    closed.bind(("127.0.0.1", 0))
    port = closed.getsockname()[1]
    closed.close()
    assert post(base, "export", {"host": "127.0.0.1", "port": port}, session.token)["error"] == "no_connection"


def test_firmware_upload_and_bootloader_needs_bossac(assistant, tmp_path):
    base, session = assistant
    z = make_zip(tmp_path / "up.zip", {"CUBe/bootloader_CUBE.bin": b"b", "CUBe/CUBE_BL.bin": b"f"})
    result = post(base, "firmware", token=session.token, raw=z.read_bytes())
    assert result["error"] is None and set(result["files"]) == {BOOTLOADER, FIRMWARE}
    session.bossac = None
    assert post(base, "bootloader", {"port": "/dev/ttyACM0"}, session.token)["error"] == "no_bossac"


def test_unexpected_error_reaches_the_page(assistant, monkeypatch, capsys):
    """#25: the upload failed on Windows and the page showed nothing. Every failure comes back
    as an error the page shows, with the traceback in the console."""
    base, session = assistant

    def boom(*_args):
        raise RuntimeError("kaputt")

    monkeypatch.setattr(cube_flash, "check_zip", boom)
    result = post(base, "firmware", token=session.token, raw=b"PK")
    assert result["error"] == "RuntimeError: kaputt"
    assert "Traceback" in capsys.readouterr().err


def test_work_folder_falls_back_when_not_writable(tmp_path, monkeypatch):
    """#25: started in a folder the user may not write to (below Program Files)."""
    locked, home = tmp_path / "locked", tmp_path / "home"
    locked.mkdir()
    real = cube_flash.writable
    monkeypatch.setattr(cube_flash, "writable", lambda folder: folder != locked and real(folder))
    assert cube_flash.choose_work(None, locked, home) == (home / cube_flash.FALLBACK_WORK).resolve()
    assert cube_flash.choose_work(None, home, tmp_path) == home.resolve()
    # Asked for explicitly: no silent switch to another folder.
    assert cube_flash.choose_work(locked, home, tmp_path) is None


def test_writable_tries_a_real_file(tmp_path):
    assert cube_flash.writable(tmp_path / "neu") and not list((tmp_path / "neu").iterdir())
    blocker = tmp_path / "datei"
    blocker.write_text("x")
    assert not cube_flash.writable(blocker)


def test_page_names_the_work_folder(assistant):
    base, session = assistant
    with urllib.request.urlopen(base + "/", timeout=10) as resp:
        page = resp.read().decode()
    assert str(session.work) in page and "__WORK__" not in page


def test_page_shows_every_upload_error():
    page = cube_flash.PAGE
    assert 'r.error !== "files_missing"' in page and "unhandledrejection" in page
    for lang in ("failed:", "noAnswer:"):
        assert page.count(lang) == 2


def test_bootloader_runs_bossac(assistant, tmp_path):
    base, session = assistant
    z = make_zip(tmp_path / "up.zip", {"CUBe/bootloader_CUBE.bin": b"b", "CUBe/CUBE_BL.bin": b"f"})
    post(base, "firmware", token=session.token, raw=z.read_bytes())
    fake = tmp_path / "bossac"
    fake.write_text("#!/bin/sh\necho \"bossac $@\"\nexit 0\n")
    fake.chmod(0o755)
    session.bossac = str(fake)
    result = post(base, "bootloader", {"port": "/dev/ttyACM0"}, session.token)
    assert result["rc"] == 0 and "--boot=1" in result["output"] and "bootloader_CUBE.bin" in result["output"]


def test_copy_only_to_a_mounted_drive(assistant, tmp_path, monkeypatch):
    base, session = assistant
    z = make_zip(tmp_path / "up.zip", {"CUBe/bootloader_CUBE.bin": b"b", "CUBe/CUBE_BL.bin": b"firmware"})
    post(base, "firmware", token=session.token, raw=z.read_bytes())
    drive = tmp_path / "CUBEDISK"
    drive.mkdir()
    monkeypatch.setattr(cube_flash, "list_drives", lambda: {str(drive)})
    assert post(base, "copy", {"drive": "/etc"}, session.token)["error"] == "no_drive"
    assert post(base, "copy", {"drive": str(drive)}, session.token)["copied"].endswith("CUBE_BL.bin")
    assert (drive / "CUBE_BL.bin").read_bytes() == b"firmware"


def test_drives_new(assistant, monkeypatch):
    base, session = assistant
    drives = {"/media/u/USB"}
    monkeypatch.setattr(cube_flash, "list_drives", lambda: set(drives))
    post(base, "drives_before", {}, session.token)
    drives.add("/media/u/CUBE")
    assert post(base, "drives_new", {}, session.token)["new"] == ["/media/u/CUBE"]
