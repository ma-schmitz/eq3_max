"""Acknowledgement table on an eq3_max_radio main module ("caps=zv"): the module answers
for the virtual devices, the hub keeps the table and stops answering for them itself."""

import asyncio
import logging

import pytest

from custom_components.eq3_max.protocol.devices import MaxDevice
from custom_components.eq3_max.protocol.hub import MAIN_RADIO, MaxHub, RadioSpec
from custom_components.eq3_max.protocol.messages import DeviceType, FrameError, Mode, MsgType

from .fakes import FakeCul, line, until
from .hubkit import CENTRAL, HT, HT2, VC, VW, devices, room

RADIO = "V 0.13.0 eq3_max_radio caps=zv"
CUBE = "V 1.26.08 a-culfw CUBE"


def _network(open_fn):
    async def _open(target):
        return await open_fn(target)

    _open.network = True
    return _open


def fast(cul):
    return [l for l in cul.written if l.startswith("Zf")]


def table(cul):
    return [l for l in cul.written if l.startswith("Zv")]


async def make(version=RADIO, extra=(), radios=()):
    cul = FakeCul(version)
    h = MaxHub(
        "192.0.2.60:2323", CENTRAL, [*devices(), *extra],
        on_update=lambda d: None, on_button=lambda d, t: None, on_device_added=lambda d: None,
        on_problem=lambda *a: None, open_connection=_network(cul.open), ack_timeout=0.05,
        transport_kwargs={"health_interval": 0, "reconnect_delay": 0.01, "first_retry_delay": 0.01},
        radios=list(radios),
    )
    await h.start()
    await until(lambda: h.connected)
    return h, cul


def _virtual_contact(address=VC):
    return MaxDevice(address, f"VIRT{address:06X}", DeviceType.SHUTTER_CONTACT, name="F", virtual=True,
                     source="binary_sensor.f")


async def test_no_hub_ack_for_virtual_with_zv():
    h, cul = await make()
    try:
        assert h.zv_active
        h.virtual.create(DeviceType.SHUTTER_CONTACT, "F", "binary_sensor.f", address=VC)
        cul.feed(line(1, 0x04, MsgType.WAKE_UP, HT, VC, 0, "03"))
        await until(lambda: f"Zv{VC:06X}00" in cul.written)
        assert fast(cul) == []
    finally:
        await h.stop()


async def test_setpoint_still_taken_with_zv():
    h, cul = await make()
    try:
        wall = room(h, mates=(HT,))
        h._sync_ack_table()
        assert f"ZvW{VW:06X}0119042A" in cul.written  # manual 21.0
        cul.feed(line(5, 0x04, MsgType.SET_TEMPERATURE, HT, VW, 0, f"{(1 << 6) | 44:02X}"))  # manual 22.0
        await until(lambda: f"ZvW{VW:06X}0119042C" in cul.written)
        assert wall.target == 22.0
        assert fast(cul) == []
    finally:
        await h.stop()


async def test_table_on_connect():
    h, cul = await make(extra=[_virtual_contact()])
    try:
        await until(lambda: table(cul)[-1:] == [f"Zv{VC:06X}00"])
        za = cul.written.index(f"Za{CENTRAL:06X}")
        assert cul.written[za + 1:za + 3] == ["Zv-", f"Zv{VC:06X}00"]
    finally:
        await h.stop()


async def test_zv_replayed_after_reconnect():
    h, cul = await make(extra=[_virtual_contact()])
    try:
        room(h, mates=(HT,))
        h._sync_ack_table()
        # Created without a target (00), then the room's 21.0: each change once.
        assert table(cul) == ["Zv-", f"Zv{VC:06X}00", f"ZvW{VW:06X}00", f"ZvW{VW:06X}0119042A"]
        opened = cul.opened
        cul.unplug()
        await until(lambda: cul.opened > opened and h.connected)
        await until(lambda: len(table(cul)) >= 3)
        assert sorted(table(cul)) == sorted(["Zv-", f"Zv{VC:06X}00", f"ZvW{VW:06X}0119042A"])
        assert table(cul)[0] == "Zv-"
    finally:
        await h.stop()


async def test_table_follows_setpoint_from_ha():
    h, cul = await make()
    try:
        room(h, mates=(HT,))
        h._sync_ack_table()
        before = len(table(cul))
        h.set_temperature(VW, 22.5, Mode.MANUAL)
        await until(lambda: len(table(cul)) == before + 1)
        assert table(cul)[-1] == f"ZvW{VW:06X}0119042D"
        h.set_temperature(VW, 22.5, Mode.MANUAL)
        h._sync_ack_table()
        assert len(table(cul)) == before + 1  # unchanged: nothing written
    finally:
        await h.stop()


async def test_removed_virtual_deleted():
    h, cul = await make()
    try:
        h.virtual.create(DeviceType.SHUTTER_CONTACT, "F", "binary_sensor.f", address=VC)
        await until(lambda: f"Zv{VC:06X}00" in cul.written)
        h.virtual.remove(VC, force=True)
        await until(lambda: f"Zv-{VC:06X}" in cul.written)
    finally:
        await h.stop()


async def test_only_main_module():
    og = FakeCul(RADIO)
    h, cul = await make(radios=[RadioSpec("og", "192.0.2.61:2323", _network(og.open))])
    try:
        await until(lambda: og.writer is not None and f"Za000000" in og.written)
        h.virtual.create(DeviceType.SHUTTER_CONTACT, "F", "binary_sensor.f", address=VC)
        await until(lambda: f"Zv{VC:06X}00" in cul.written)
        assert table(og) == ["Zv-"]  # an extra module only gets its table cleared
    finally:
        await h.stop()


async def test_former_main_module_gets_its_table_cleared():
    """An eq3_max_radio module that was the main module keeps its table across a disconnect;
    as an extra module (main now a stick or Cube) it must not answer from it any more."""
    esp = FakeCul(RADIO)
    h, cul = await make(version=CUBE, radios=[RadioSpec("esp", "192.0.2.61:2323", _network(esp.open))])
    try:
        await until(lambda: esp.writer is not None and "Za000000" in esp.written)
        await until(lambda: "Zv-" in esp.written)
        assert esp.written.index("Zv-") > esp.written.index("Za000000")
        assert table(esp) == ["Zv-"]
        assert table(cul) == []  # the Cube does not know Zv
    finally:
        await h.stop()


async def test_wall_member_must_be_on_main_with_zv():
    usb = FakeCul()
    h, cul = await make(radios=[RadioSpec("og", "/dev/serial/by-path/og", usb.open)])
    try:
        h.devices[HT2] = MaxDevice(HT2, "MEQ9000023", DeviceType.HEATING_THERMOSTAT, name="ht2", radio="og")
        wall = h.virtual.create(DeviceType.WALL_THERMOSTAT, "B", "sensor.b", address=VW)
        with pytest.raises(FrameError) as err:
            h.link(HT2, wall.address)
        assert err.value.key == "virtual_zv_main_only"
        h.link(HT, wall.address)  # on the main module: allowed
    finally:
        await h.stop()


async def test_without_zv_unchanged():
    h, cul = await make(version=CUBE)
    try:
        assert not h.zv_active
        wall = h.virtual.create(DeviceType.WALL_THERMOSTAT, "B", "sensor.b", address=VW)
        with pytest.raises(FrameError) as err:
            h.link(HT, wall.address)
        assert err.value.key == "virtual_network_radio"
        h.virtual.create(DeviceType.SHUTTER_CONTACT, "F", "binary_sensor.f", address=VC)
        cul.feed(line(1, 0x04, MsgType.WAKE_UP, HT, VC, 0, "03"))
        await until(lambda: len(fast(cul)) == 1)
        assert table(cul) == []
    finally:
        await h.stop()


@pytest.mark.parametrize(("version", "answered"), [(RADIO, False), (CUBE, True)])
async def test_time_information_left_to_the_module_with_zv(version, answered):
    h, cul = await make(version=version)
    try:
        cul.feed(line(3, 0x04, MsgType.TIME_INFORMATION, HT, CENTRAL, 0, "1A0C0D172D"))
        await asyncio.sleep(0.1)
        assert bool(fast(cul)) is answered
    finally:
        await h.stop()


async def test_table_capacity_warning(caplog):
    many = [_virtual_contact(0x300000 + i) for i in range(33)]
    with caplog.at_level(logging.WARNING):
        h, cul = await make(extra=many)
    try:
        await until(lambda: len(table(cul)) >= 33)
        assert len(table(cul)) == 33  # "Zv-" + 32 entries
        assert sum("acknowledgement table" in r.message for r in caplog.records) == 1
        h._sync_ack_table()
        assert sum("acknowledgement table" in r.message for r in caplog.records) == 1
    finally:
        await h.stop()


async def test_virtual_device_beyond_capacity_is_acknowledged_by_the_hub():
    many = [_virtual_contact(0x300000 + i) for i in range(33)]
    h, cul = await make(extra=many)
    try:
        await until(lambda: len(table(cul)) >= 33)
        last = 0x300000 + 32
        assert all(f"{last:06X}" not in l for l in table(cul))
        cul.feed(line(1, 0x04, MsgType.WAKE_UP, HT, last, 0, "03"))
        await until(lambda: len(fast(cul)) == 1)
        cul.feed(line(2, 0x04, MsgType.WAKE_UP, HT, 0x300000, 0, "03"))  # in the table: the module answers
        await asyncio.sleep(0.1)
        assert len(fast(cul)) == 1
    finally:
        await h.stop()


async def test_hub_acknowledges_until_the_table_is_written():
    h, cul = await make()
    try:
        cul.fail_writes = True
        try:
            h.virtual.create(DeviceType.SHUTTER_CONTACT, "F", "binary_sensor.f", address=VC)
        finally:
            cul.fail_writes = False
        assert VC not in h._zv_sent
        cul.feed(line(1, 0x04, MsgType.WAKE_UP, HT, VC, 0, "03"))
        await until(lambda: len(fast(cul)) == 1)
    finally:
        await h.stop()


async def test_no_double_ack_before_main_connects():
    """After a restart the eq3_max_radio main module still answers from its table: until it
    is connected again, the hub must not answer the same telegram over another module."""
    esp = FakeCul(RADIO)
    esp.fail_open = True
    usb = FakeCul()
    h = MaxHub(
        "192.0.2.60:2323", CENTRAL, [*devices(), _virtual_contact()],
        on_update=lambda d: None, on_button=lambda d, t: None, on_device_added=lambda d: None,
        on_problem=lambda *a: None, open_connection=_network(esp.open), ack_timeout=0.05,
        transport_kwargs={"health_interval": 0, "reconnect_delay": 0.01, "first_retry_delay": 0.01},
        radios=[RadioSpec("og", "/dev/serial/by-path/og", usb.open)],
    )
    h.restore_ack_table({"zv": True, "addresses": [VC]})
    await h.start()
    try:
        await until(lambda: usb.writer is not None and "Za000000" in usb.written)
        usb.feed(line(1, 0x04, MsgType.WAKE_UP, HT, VC, 0, "03"))
        await asyncio.sleep(0.15)
        assert fast(usb) == []
    finally:
        await h.stop()


async def test_restored_table_skips_addresses_no_longer_virtual():
    h, cul = await make(version=CUBE)
    try:
        h.restore_ack_table({"zv": True, "addresses": [0x333333]})
        assert h._zv_sent == {}
    finally:
        await h.stop()


def _restarted(expiry=None):
    """Hub after a restart: the eq3_max_radio main module does not connect (yet), a USB
    extra module does; the stored table names VC."""
    esp = FakeCul(RADIO)
    esp.fail_open = True
    usb = FakeCul()
    kwargs = {} if expiry is None else {"zv_restore_expiry": expiry}
    h = MaxHub(
        "192.0.2.60:2323", CENTRAL, [*devices(), _virtual_contact()],
        on_update=lambda d: None, on_button=lambda d, t: None, on_device_added=lambda d: None,
        on_problem=lambda *a: None, open_connection=_network(esp.open), ack_timeout=0.05,
        transport_kwargs={"health_interval": 0, "reconnect_delay": 0.01, "first_retry_delay": 0.01},
        radios=[RadioSpec("og", "/dev/serial/by-path/og", usb.open)], **kwargs,
    )
    h.restore_ack_table({"zv": True, "addresses": [VC]})
    return h, esp, usb


async def test_no_second_time_ack_before_main_connects():
    """A wall thermostat's own time to the central: the main module still answers it from
    before the restart, the hub must not add its answer over the extra module."""
    h, esp, usb = _restarted()
    await h.start()
    try:
        await until(lambda: usb.writer is not None and "Za000000" in usb.written)
        usb.feed(line(3, 0x04, MsgType.TIME_INFORMATION, HT, CENTRAL, 0, "1A0C0D172D"))
        await asyncio.sleep(0.15)
        assert fast(usb) == []
    finally:
        await h.stop()


async def test_restored_table_expires_when_the_main_module_stays_away(caplog):
    h, esp, usb = _restarted(expiry=0.1)
    await h.start()
    try:
        await until(lambda: usb.writer is not None and "Za000000" in usb.written)
        with caplog.at_level(logging.INFO):
            await until(lambda: h._zv_sent == {})
        usb.feed(line(1, 0x04, MsgType.WAKE_UP, HT, VC, 0, "03"))
        await until(lambda: len(fast(usb)) == 1)                             # jetzt quittiert der Hub
        assert "acknowledgement table" in caplog.text
    finally:
        await h.stop()


async def test_usb_main_module_takes_over_no_table():
    cul = FakeCul(RADIO)
    h = MaxHub(
        "/dev/serial/by-path/x", CENTRAL, [*devices(), _virtual_contact()],
        on_update=lambda d: None, on_button=lambda d, t: None, on_device_added=lambda d: None,
        on_problem=lambda *a: None, open_connection=cul.open, ack_timeout=0.05,
    )
    h.restore_ack_table({"zv": True, "addresses": [VC]})
    assert h._zv_sent == {}


async def test_a_table_write_broken_off_keeps_what_was_written():
    h, cul = await make()
    try:
        transport = h._radios[MAIN_RADIO].transport
        real, calls = transport.write_now, []

        def flaky(text):
            calls.append(text)
            if len(calls) > 1:
                raise ConnectionError("gone")
            real(text)

        transport.write_now = flaky
        for address in (0x300001, 0x300002):
            h.devices[address] = _virtual_contact(address)
        h._sync_ack_table()
        assert 0x300001 in h._zv_sent and 0x300002 not in h._zv_sent
        transport.write_now = real
        h._sync_ack_table()                                                     # der Rest folgt
        assert 0x300002 in h._zv_sent
    finally:
        await h.stop()


async def test_ack_table_state_round_trip():
    h, cul = await make(extra=[_virtual_contact()])
    try:
        await until(lambda: f"Zv{VC:06X}00" in cul.written)
        assert h.ack_table_state() == {"zv": True, "addresses": [VC]}
    finally:
        await h.stop()
    h2, cul2 = await make(version=CUBE, extra=[_virtual_contact()])
    try:
        assert h2.ack_table_state() == {"zv": False, "addresses": []}
    finally:
        await h2.stop()


async def test_full_warning_comes_again_after_space_was_freed(caplog):
    many = [_virtual_contact(0x300000 + i) for i in range(33)]
    with caplog.at_level(logging.WARNING):
        h, cul = await make(extra=many)
    try:
        await until(lambda: len(table(cul)) >= 33)
        count = lambda: sum("acknowledgement table" in r.message for r in caplog.records)  # noqa: E731
        assert count() == 1
        h.virtual.remove(0x300000, force=True)
        h.virtual.remove(0x300001, force=True)
        h._sync_ack_table()
        h.virtual.create(DeviceType.SHUTTER_CONTACT, "F", "binary_sensor.f", address=0x310000)
        h.virtual.create(DeviceType.SHUTTER_CONTACT, "G", "binary_sensor.g", address=0x310001)
        h._sync_ack_table()
        assert count() == 2
    finally:
        await h.stop()


async def test_full_warning_says_home_assistant_answers_the_rest(caplog):
    many = [_virtual_contact(0x300000 + i) for i in range(33)]
    with caplog.at_level(logging.WARNING):
        h, cul = await make(extra=many)
    try:
        await until(lambda: len(table(cul)) >= 33)
        msg = next(r.getMessage() for r in caplog.records if "acknowledgement table" in r.message)
        assert "not answered" not in msg
        assert "Home Assistant acknowledges the others itself" in msg
    finally:
        await h.stop()
