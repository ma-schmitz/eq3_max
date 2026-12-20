import logging
import asyncio
from datetime import datetime

import pytest

from custom_components.eq3_max.protocol.devices import MaxDevice
from custom_components.eq3_max.protocol.hub import MaxHub, ResetResult
from custom_components.eq3_max.protocol.messages import DeviceType, FrameError, Mode, MsgType

from .fakes import FakeCul, line, until
from .hubkit import CENTRAL, FK, HT, PB, WT, LocalClock, Recorder, devices, sent


async def heard_other_after_first_send(cul):
    """Another device's frame arrives after the first attempt: the stick still
    receives, so an unacknowledged command does not trigger the fast reopen."""
    await until(lambda: len(sent(cul)) == 1)
    cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))


async def test_set_temperature_sends_and_ack_updates_state(hub):
    h, cul, rec = hub
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    assert h.devices[HT].has_pending
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0] == "Zs0B010040C0FFEEA1B005006A"
    cul.feed(line(1, 0x02, MsgType.ACK, HT, CENTRAL, 0, "0119302A"))
    await until(lambda: h.devices[HT].target == 21.0)
    d = h.devices[HT]
    assert not d.has_pending and d.valve == 48 and d.rssi == -42.5
    assert d.last_seen == 1_700_000_000.0


async def test_failed_command_marks_device_and_is_resent_on_next_status(hub):
    h, cul, rec = hub
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    await heard_other_after_first_send(cul)
    await until(lambda: h.devices[HT].command_failed, timeout=1.0)
    assert len(sent(cul)) == 4
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302800BE"))
    await until(lambda: len(sent(cul)) == 5)


async def test_thermostat_state_updates_measured(hub):
    h, cul, rec = hub
    cul.feed(line(5, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302A00BE"))
    await until(lambda: h.devices[HT].measured == 19.0)
    assert rec.updates[-1] is h.devices[HT]


async def test_shutter_contact(hub):
    h, cul, rec = hub
    cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "12"))
    await until(lambda: h.devices[FK].window_open is True)


async def test_button_event(hub):
    h, cul, rec = hub
    cul.feed(line(9, 0x06, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "1000"))
    await until(lambda: rec.buttons == [(PB, "eco")])


async def test_repeated_button_frame_fires_once(hub):
    h, cul, rec = hub
    frame = line(9, 0x06, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "1001")
    cul.feed(frame)
    cul.feed(frame)
    cul.feed(line(10, 0x06, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "1001"))
    await until(lambda: len(rec.buttons) == 2)
    await asyncio.sleep(0.02)
    assert rec.buttons == [(PB, "auto"), (PB, "auto")]


async def test_late_repeat_of_button_frame_fires_once(hub):
    """The button repeats an unaccepted press with the same counter up to 12 s later."""
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    frame = line(0xBA, 0x06, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "1000")
    cul.feed(frame)
    await until(lambda: len(rec.buttons) == 1)
    clock[0] += 12.0
    cul.feed(frame)
    clock[0] += 11.0
    cul.feed(line(0xBB, 0x06, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "1000"))
    await until(lambda: len(rec.buttons) == 2)
    await asyncio.sleep(0.02)
    assert rec.buttons == [(PB, "eco"), (PB, "eco")]


async def test_repeat_of_the_last_press_minutes_later_fires_once(hub):
    """15.11.2026: one press (counter D2) came again 52 s later with the radio-error bit
    (payload 50 instead of 10) and toggled the office light back on. The same counter as
    the last press is a repeat for up to 10 minutes; a new press brings a new counter."""
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    cul.feed(line(0xD2, 0x02, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "1000"))
    await until(lambda: len(rec.buttons) == 1)
    clock[0] += 52.0
    cul.feed(line(0xD2, 0x02, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "5000"))
    clock[0] += 500.0
    cul.feed(line(0xD2, 0x02, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "5000"))
    await asyncio.sleep(0.05)
    assert rec.buttons == [(PB, "eco")]
    cul.feed(line(0xD3, 0x02, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "1000"))
    await until(lambda: len(rec.buttons) == 2)


async def test_same_counter_after_ten_minutes_is_a_new_press(hub):
    """The counter wraps after 256 presses: much later the same number is a new press."""
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    cul.feed(line(0xD2, 0x02, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "1000"))
    await until(lambda: len(rec.buttons) == 1)
    clock[0] += 601.0
    cul.feed(line(0xD2, 0x02, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "1000"))
    await until(lambda: len(rec.buttons) == 2)


async def test_wall_thermostat_control_to_heating_thermostat(hub):
    h, cul, rec = hub
    cul.feed(line(3, 0x04, MsgType.WALL_THERMOSTAT_CONTROL, WT, HT, 0, "2AD2"))
    await until(lambda: h.devices[WT].measured == 21.0)


async def test_time_request_is_answered(hub):
    h, cul, rec = hub
    cul.feed(line(4, 0x0A, MsgType.TIME_INFORMATION, HT, CENTRAL, 0, ""))
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0][8:10] == "03"
    assert sent(cul)[0][6:8] == "04"


async def test_pairing_only_when_window_open(hub):
    h, cul, rec = hub
    ping = line(0, 0x04, MsgType.PAIR_PING, 0x123ABC, 0, 0, "100100" + b"ABC1234567".hex())
    cul.feed(ping)
    await asyncio.sleep(0.02)
    assert rec.added == [] and sent(cul) == []
    h.open_pairing(60)
    cul.feed(ping)
    # The pong goes out first; the new device is reported once it completed.
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0][8:10] == "01"
    assert h.devices[0x123ABC].device_type is DeviceType.HEATING_THERMOSTAT
    await until(lambda: len(rec.added) == 1, timeout=1.0)
    assert rec.added[0].serial == "ABC1234567"


async def test_plug_adapter_is_paired_and_its_telegrams_logged(hub, caplog):
    h, cul, rec = hub
    h.open_pairing(60)
    cul.feed(line(0, 0x04, MsgType.PAIR_PING, 0x123ABD, 0, 0, "100800" + b"PLG1234567".hex()))
    await until(lambda: len(rec.added) == 1, timeout=1.0)
    dev = h.devices[0x123ABD]
    assert dev.device_type is DeviceType.PLUG_ADAPTER and dev.config_keys == () and not dev.is_climate
    caplog.set_level(logging.INFO, logger="custom_components.eq3_max.protocol.hub")
    cul.feed(line(5, 0x04, MsgType.THERMOSTAT_STATE, 0x123ABD, CENTRAL, 0, "0100AA"))
    await until(lambda: "plug adapter, not supported yet" in caplog.text)
    assert "payload 0100aa" in caplog.text
    with pytest.raises(FrameError):
        h.set_group(0x123ABD, 1)


async def test_wake_up_is_sent_to_thermostats(hub):
    h, cul, rec = hub
    h.wake_up(HT)
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0] == "Zs" + "0B0100" + "F1C0FFEEA1B00500" + "3F"
    with pytest.raises(FrameError):
        h.wake_up(FK)


async def test_repairing_after_battery_change_keeps_device(hub):
    h, cul, rec = hub
    h.devices[HT].target = 20.0
    cul.feed(line(0, 0x04, MsgType.PAIR_PING, HT, CENTRAL, 0, "100100" + b"MEQ9000007".hex()))
    await until(lambda: len(sent(cul)) == 1)
    assert rec.added == [] and h.devices[HT].target == 20.0


async def test_frames_from_unknown_or_own_address_are_ignored(hub):
    h, cul, rec = hub
    cul.feed(line(5, 0x04, MsgType.THERMOSTAT_STATE, 0xAAAAAA, CENTRAL, 0, "19302A00BE"))
    cul.feed(line(5, 0x04, MsgType.THERMOSTAT_STATE, CENTRAL, HT, 0, "19302A00BE"))
    await asyncio.sleep(0.02)
    assert [u for u in rec.updates if u is not None] == []


async def test_garbage_lines_are_ignored(hub):
    h, cul, rec = hub
    for junk in ("Z0E", "ZXYZ", "Z0EF20202A1B005C0FFEE00011930", "V 1.66", line(1, 0, 0x60, HT, CENTRAL, 0, "19")):
        cul.feed(junk)
    cul.feed(line(5, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302A00BE"))
    await until(lambda: h.devices[HT].measured == 19.0)


async def test_pending_command_is_resent_after_start():
    cul = FakeCul()
    devs = devices()
    devs[0].set_pending(22.0, Mode.MANUAL)
    h = MaxHub("/dev/x", CENTRAL, devs, on_update=lambda d: None, on_button=lambda d, t: None,
               on_device_added=lambda d: None, on_problem=lambda k: None,
               open_connection=cul.open, ack_timeout=0.05)
    await h.start()
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0].endswith("6C")
    await h.stop()


# --- fix round 1 ---

def _make(cul, **over):
    kwargs = dict(
        on_update=lambda d: None, on_button=lambda d, t: None,
        on_device_added=lambda d: None, on_problem=lambda k: None,
        open_connection=cul.open, ack_timeout=0.05, now=lambda: 1_700_000_000.0,
        local_now=LocalClock(),
    )
    kwargs.update(over)
    return MaxHub("/dev/x", CENTRAL, devices(), **kwargs)


async def test_wall_thermostat_failed_command_is_resent_on_next_status(hub):
    h, cul, rec = hub
    h.set_temperature(WT, 21.0, Mode.MANUAL)
    await heard_other_after_first_send(cul)
    await until(lambda: h.devices[WT].command_failed, timeout=1.0)
    assert len(sent(cul)) == 4
    cul.feed(line(9, 0x04, MsgType.WALL_THERMOSTAT_STATE, WT, CENTRAL, 0, "010028"))
    await until(lambda: len(sent(cul)) == 5)


async def test_failed_command_not_resent_when_status_shows_target_reached(hub):
    h, cul, rec = hub
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    await heard_other_after_first_send(cul)
    await until(lambda: h.devices[HT].command_failed, timeout=1.0)
    assert len(sent(cul)) == 4
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302A00BE"))
    await until(lambda: not h.devices[HT].has_pending)
    await asyncio.sleep(0.02)
    assert len(sent(cul)) == 4 and not h.devices[HT].command_failed


async def test_nak_marks_command_failed_after_one_send(hub):
    h, cul, rec = hub
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    await until(lambda: len(sent(cul)) == 1)
    cul.feed(line(1, 0x02, MsgType.ACK, HT, CENTRAL, 0, "81"))
    await until(lambda: h.devices[HT].command_failed)
    assert len(sent(cul)) == 1


@pytest.mark.parametrize("temperature,mode", [(21.0, Mode.TEMPORARY), (None, Mode.MANUAL)])
async def test_set_temperature_rejects_invalid_without_pending(hub, temperature, mode):
    h, cul, rec = hub
    with pytest.raises(FrameError):
        h.set_temperature(HT, temperature, mode)
    assert not h.devices[HT].has_pending
    await asyncio.sleep(0.02)
    assert sent(cul) == []


async def test_raising_button_callback_does_not_stop_frame_handling():
    cul = FakeCul()

    def boom(d, t):
        raise RuntimeError("boom")

    h = _make(cul, on_button=boom)
    await h.start()
    await until(lambda: h.connected)
    try:
        cul.feed(line(9, 0x06, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "8001"))
        cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "12"))
        await until(lambda: h.devices[FK].window_open is True)
        assert h.devices[PB].battery_low is True
    finally:
        await h.stop()


async def test_raising_device_added_callback_still_sends_pong():
    cul = FakeCul()

    def boom(d):
        raise RuntimeError("boom")

    h = _make(cul, on_device_added=boom)
    await h.start()
    await until(lambda: h.connected)
    try:
        h.open_pairing(60)
        cul.feed(line(0, 0x04, MsgType.PAIR_PING, 0x123ABC, 0, 0, "100100" + b"ABC1234567".hex()))
        await until(lambda: len(sent(cul)) == 1)
        assert sent(cul)[0][8:10] == "01"
    finally:
        await h.stop()


async def test_repairing_under_new_address_rekeys_and_notifies(hub):
    h, cul, rec = hub
    new = 0xA1B006
    dev = h.devices[HT]
    cul.feed(line(0, 0x04, MsgType.PAIR_PING, new, CENTRAL, 0, "100100" + b"MEQ9000007".hex()))
    await until(lambda: len(sent(cul)) == 1)
    assert HT not in h.devices and h.devices[new] is dev and dev.address == new
    assert dev in rec.updates
    assert sent(cul)[0][16:22] == "A1B006"


async def test_pair_ping_to_own_address_from_unknown_device_is_accepted(hub):
    h, cul, rec = hub
    cul.feed(line(0, 0x04, MsgType.PAIR_PING, 0x123ABC, CENTRAL, 0, "100100" + b"ABC1234567".hex()))
    await until(lambda: len(sent(cul)) == 1)
    await until(lambda: len(rec.added) == 1, timeout=1.0)


async def test_pair_ping_to_foreign_central_is_ignored(hub):
    h, cul, rec = hub
    h.open_pairing(60)
    cul.feed(line(0, 0x04, MsgType.PAIR_PING, 0x123ABC, 0xAABBCC, 0, "100100" + b"ABC1234567".hex()))
    await asyncio.sleep(0.02)
    assert rec.added == [] and sent(cul) == []


# --- final fix wave ---

def _counter(sent_line):
    return int(sent_line[4:6], 16)


@pytest.mark.parametrize(("temperature", "expected", "tail"), [(20.8, 21.0, "6A"), (20.25, 20.5, "69")])
async def test_pending_stores_the_normalized_temperature(hub, temperature, expected, tail):
    h, cul, rec = hub
    h.set_temperature(HT, temperature, Mode.MANUAL)
    assert h.devices[HT].pending_target == expected
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0].endswith(tail)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "011930" + f"{int(expected * 2):02X}"))
    await until(lambda: not h.devices[HT].has_pending)


async def test_ok_ack_clears_pending_even_if_status_shows_other_target(hub):
    h, cul, rec = hub
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    await until(lambda: len(sent(cul)) == 1)
    # The ack confirms the command but already carries an older target (18.0).
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01193024"))
    await until(lambda: not h.devices[HT].has_pending)
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302400BE"))
    await until(lambda: h.devices[HT].measured == 19.0)
    await asyncio.sleep(0.02)
    assert not h.devices[HT].has_pending and not h.devices[HT].command_failed
    assert len(sent(cul)) == 1


async def test_ok_ack_for_superseded_command_keeps_newer_pending(hub):
    h, cul, rec = hub
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    await until(lambda: len(sent(cul)) == 1)
    h.set_temperature(HT, 22.0, Mode.MANUAL)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "0119302A"))
    await until(lambda: len(sent(cul)) == 2)
    assert h.devices[HT].pending_target == 22.0


async def test_failed_command_keeps_pending(hub):
    h, cul, rec = hub
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    await until(lambda: len(sent(cul)) == 1)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "81"))
    await until(lambda: h.devices[HT].command_failed)
    assert h.devices[HT].has_pending and h.devices[HT].pending_target == 21.0


async def test_commands_before_connect_are_sent_after_connect_without_failing():
    cul = FakeCul()
    cul.fail_open = True
    h = _make(cul, transport_kwargs={"reconnect_delay": 0.01})
    await h.start()
    try:
        h.set_temperature(HT, 21.0, Mode.MANUAL)
        await asyncio.sleep(0.3)
        assert not h.devices[HT].command_failed and h.devices[HT].has_pending
        cul.fail_open = False
        await until(lambda: len(sent(cul)) == 1)
        cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "0119302A"))
        await until(lambda: not h.devices[HT].has_pending)
        assert not h.devices[HT].command_failed
    finally:
        await h.stop()


async def test_failed_pending_command_is_resent_after_reconnect():
    cul = FakeCul()
    h = _make(cul, transport_kwargs={"reconnect_delay": 0.01})
    await h.start()
    await until(lambda: h.connected)
    try:
        h.set_temperature(HT, 21.0, Mode.MANUAL)
        await heard_other_after_first_send(cul)
        await until(lambda: h.devices[HT].command_failed, timeout=1.0)
        assert len(sent(cul)) == 4 and cul.opened == 1
        cul.unplug()
        await until(lambda: cul.opened == 2 and h.connected)
        await until(lambda: len(sent(cul)) == 1)
        assert sent(cul)[0].endswith("6A")
        assert not h.devices[HT].command_failed
    finally:
        await h.stop()


async def test_wall_thermostat_set_temperature_to_ht_is_overheard(hub):
    h, cul, rec = hub
    h.devices[WT].set_pending(18.0, Mode.MANUAL)
    h.devices[WT].command_failed = True
    cul.feed(line(3, 0x04, MsgType.SET_TEMPERATURE, WT, HT, 0, "64"))
    await until(lambda: h.devices[WT].target == 18.0)
    wt = h.devices[WT]
    assert wt.mode is Mode.MANUAL and not wt.has_pending and not wt.command_failed
    await asyncio.sleep(0.02)
    assert sent(cul) == []


async def test_set_temperature_from_heating_thermostat_is_not_applied(hub):
    h, cul, rec = hub
    cul.feed(line(3, 0x04, MsgType.SET_TEMPERATURE, HT, WT, 0, "64"))
    await asyncio.sleep(0.02)
    assert h.devices[HT].target is None and h.devices[HT].mode is None


async def test_new_device_is_reported_only_after_pong_completed(hub):
    h, cul, rec = hub
    at_callback = []
    h._on_device_added = lambda d: at_callback.append((d.serial, len(sent(cul))))
    cul.feed(line(0, 0x04, MsgType.PAIR_PING, 0x123ABC, CENTRAL, 0, "100100" + b"ABC1234567".hex()))
    await until(lambda: len(sent(cul)) == 1)
    assert at_callback == []
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, 0x123ABC, CENTRAL, 0, "00"))
    await until(lambda: at_callback == [("ABC1234567", 1)])


async def test_new_device_is_reported_even_if_pong_unacknowledged(hub):
    h, cul, rec = hub
    cul.feed(line(0, 0x04, MsgType.PAIR_PING, 0x123ABC, CENTRAL, 0, "100100" + b"ABC1234567".hex()))
    await until(lambda: len(rec.added) == 1, timeout=1.0)
    assert len(sent(cul)) == 4


async def test_raw_history_keeps_last_ten_lines_per_known_device(hub):
    h, cul, rec = hub
    lines = [line(i, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302A00BE") for i in range(12)]
    for text in lines:
        cul.feed(text)
    cul.feed(line(1, 0x04, MsgType.THERMOSTAT_STATE, 0xAAAAAA, CENTRAL, 0, "19302A00BE"))
    cul.feed("ZXYZ")
    await until(lambda: len(h.raw_history.get(HT, ())) == 10 and h.devices[HT].last_seen is not None)
    await asyncio.sleep(0.02)
    assert list(h.raw_history[HT]) == lines[2:]
    assert 0xAAAAAA not in h.raw_history


# --- Block 1: temporaer (Urlaub) und Werksreset ---

async def test_set_temperature_temporary_puts_until_into_frame(hub):
    from datetime import datetime

    h, cul, rec = hub
    h.set_temperature(HT, 18.0, Mode.TEMPORARY, until=datetime(2026, 10, 10, 14, 30))
    d = h.devices[HT]
    assert d.pending_mode is Mode.TEMPORARY and d.pending_until == datetime(2026, 10, 10, 14, 30)
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0] == "Zs0E010040C0FFEEA1B00500A4AA1A1D"
    # Status meldet temporaer mit 18 Grad -> ausstehend erledigt, Ende uebernommen
    cul.feed(line(1, 0x02, MsgType.ACK, HT, CENTRAL, 0, "011A3024AA1A1D"))
    await until(lambda: not h.devices[HT].has_pending)
    assert d.mode is Mode.TEMPORARY and d.target == 18.0 and d.until == datetime(2026, 10, 10, 14, 30)


async def test_set_temperature_until_in_past_is_rejected(hub):
    from datetime import datetime

    h, cul, rec = hub
    # Hub-Ortszeit steht auf 09.10.2026 12:00
    with pytest.raises(FrameError):
        h.set_temperature(HT, 18.0, Mode.TEMPORARY, until=datetime(2023, 1, 1, 0, 0))
    assert not h.devices[HT].has_pending
    await asyncio.sleep(0.02)
    assert sent(cul) == []


async def test_pending_temporary_is_resent_with_until_after_start():
    from datetime import datetime

    cul = FakeCul()
    devs = devices()
    devs[0].set_pending(18.0, Mode.TEMPORARY, until=datetime(2026, 10, 10, 14, 30))
    h = MaxHub(
        "/dev/x", CENTRAL, devs, on_update=lambda d: None, on_button=lambda d, t: None,
        on_device_added=lambda d: None, on_problem=lambda k: None, open_connection=cul.open,
        ack_timeout=0.05, now=lambda: 1_700_000_000.0, local_now=LocalClock(),
    )
    await h.start()
    try:
        await until(lambda: len(sent(cul)) >= 1)
        assert sent(cul)[0].endswith("00A4AA1A1D")
    finally:
        await h.stop()


async def test_factory_reset_acked_removes_device(hub):
    h, cul, rec = hub
    task = asyncio.create_task(h.factory_reset(HT))
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0] == "Zs0A0100F0C0FFEEA1B00500"
    cul.feed(line(1, 0x02, MsgType.ACK, HT, CENTRAL, 0, "00"))
    assert await asyncio.wait_for(task, 1) is ResetResult.ACKED
    assert HT not in h.devices


async def test_factory_reset_without_ack_keeps_device(hub):
    h, cul, rec = hub
    assert await asyncio.wait_for(h.factory_reset(HT), 2) is ResetResult.UNACKED
    assert HT in h.devices
    assert len(sent(cul)) == 4


async def test_overheard_wall_thermostat_temporary_carries_until(hub):
    from datetime import datetime

    h, cul, rec = hub
    cul.feed(line(3, 0x04, MsgType.SET_TEMPERATURE, WT, HT, 0, "A4AA1A1D"))
    await until(lambda: h.devices[WT].mode is Mode.TEMPORARY)
    assert h.devices[WT].until == datetime(2026, 10, 10, 14, 30) and h.devices[WT].target == 18.0
    cul.feed(line(4, 0x04, MsgType.SET_TEMPERATURE, WT, HT, 0, "64"))
    await until(lambda: h.devices[WT].mode is Mode.MANUAL)
    assert h.devices[WT].until is None



# --- Block 1, Fix-Runde 1 ---

U0 = datetime(2026, 10, 10, 14, 30)  # Ende, das das Geraet schon kennt
U1 = datetime(2026, 10, 11, 9, 0)  # neues Ende, gleiche Temperatur
U2 = datetime(2026, 10, 12, 9, 0)


def _temporary_state(until_dt):
    from custom_components.eq3_max.protocol.messages import encode_until

    return "1A3024" + encode_until(until_dt).hex().upper()


async def _device_in_temporary(h, cul, until_dt=U0):
    cul.feed(line(0x50, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, _temporary_state(until_dt)))
    await until(lambda: h.devices[HT].until == until_dt)


async def test_i2_same_temperature_new_until_not_cleared_by_status_without_new_until(hub):
    h, cul, rec = hub
    await _device_in_temporary(h, cul)
    h.set_temperature(HT, 18.0, Mode.TEMPORARY, until=U1)
    await until(lambda: len(sent(cul)) == 1)
    # Kurzer Status (3 Byte) und Status mit altem Ende: beide nicht erledigt
    cul.feed(line(0x51, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "1A3024"))
    cul.feed(line(0x52, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, _temporary_state(U0)))
    await asyncio.sleep(0.02)
    assert h.devices[HT].has_pending and h.devices[HT].pending_until == U1
    cul.feed(line(0x53, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, _temporary_state(U1)))
    await until(lambda: not h.devices[HT].has_pending)


async def test_i2_ok_ack_of_that_command_clears(hub):
    h, cul, rec = hub
    await _device_in_temporary(h, cul)
    h.set_temperature(HT, 18.0, Mode.TEMPORARY, until=U1)
    await until(lambda: len(sent(cul)) == 1)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "011A3024"))
    await until(lambda: not h.devices[HT].has_pending)
    # Kurze Quittung loescht das bekannte Ende nicht (I1)
    assert h.devices[HT].until == U0


async def test_i2_stale_ack_does_not_clear_newer_pending(hub):
    h, cul, rec = hub
    await _device_in_temporary(h, cul)
    h.set_temperature(HT, 18.0, Mode.TEMPORARY, until=U1)
    await until(lambda: len(sent(cul)) == 1)
    first = _counter(sent(cul)[0])
    h.set_temperature(HT, 18.0, Mode.TEMPORARY, until=U2)
    cul.feed(line(first, 0x02, MsgType.ACK, HT, CENTRAL, 0, "011A3024"))
    await until(lambda: len(sent(cul)) == 2)
    assert h.devices[HT].has_pending and h.devices[HT].pending_until == U2


async def test_i4_expired_pending_after_start_is_dropped():
    cul = FakeCul()
    updates = []
    devs = devices()
    devs[0].set_pending(18.0, Mode.TEMPORARY, until=datetime(2026, 10, 9, 11, 30))
    h = MaxHub(
        "/dev/x", CENTRAL, devs, on_update=updates.append, on_button=lambda d, t: None,
        on_device_added=lambda d: None, on_problem=lambda k: None, open_connection=cul.open,
        ack_timeout=0.05, now=lambda: 1_700_000_000.0, local_now=LocalClock(),
    )
    await h.start()
    try:
        await until(lambda: h.connected)
        await asyncio.sleep(0.05)
        assert not h.devices[HT].has_pending
        assert h.devices[HT] in updates
        assert sent(cul) == []
    finally:
        await h.stop()


async def test_i4_expired_pending_after_reconnect_is_dropped():
    cul = FakeCul()
    clock = LocalClock()
    h = _make(cul, local_now=clock, transport_kwargs={"reconnect_delay": 0.01})
    await h.start()
    await until(lambda: h.connected)
    try:
        h.set_temperature(HT, 18.0, Mode.TEMPORARY, until=datetime(2026, 10, 9, 12, 30))
        await heard_other_after_first_send(cul)
        await until(lambda: h.devices[HT].command_failed, timeout=1.0)
        assert cul.opened == 1
        clock.t = datetime(2026, 10, 9, 12, 31)
        cul.unplug()
        await until(lambda: cul.opened == 2 and h.connected)
        await asyncio.sleep(0.05)
        assert not h.devices[HT].has_pending
        assert sent(cul) == []
    finally:
        await h.stop()


async def test_i4_queued_command_expiring_while_offline_is_not_sent():
    cul = FakeCul()
    cul.fail_open = True
    clock = LocalClock()
    h = _make(cul, local_now=clock, transport_kwargs={"reconnect_delay": 0.01})
    await h.start()
    try:
        h.set_temperature(HT, 18.0, Mode.TEMPORARY, until=datetime(2026, 10, 9, 12, 30))
        await asyncio.sleep(0.05)
        clock.t = datetime(2026, 10, 9, 12, 30)
        cul.fail_open = False
        await until(lambda: not h.devices[HT].has_pending)
        await asyncio.sleep(0.05)
        assert sent(cul) == []
        assert not h.devices[HT].command_failed
    finally:
        await h.stop()


async def test_m5_time_reply_uses_injected_local_clock(hub):
    h, cul, rec = hub
    h._local_now.t = datetime(2026, 10, 9, 14, 17, 12)
    cul.feed(line(4, 0x0A, MsgType.TIME_INFORMATION, HT, CENTRAL, 0, ""))
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0].endswith("1A090E918C")


async def test_m5_future_check_uses_local_clock(hub):
    h, cul, rec = hub
    h._local_now.t = datetime(2026, 10, 10, 14, 30)
    with pytest.raises(FrameError):
        h.set_temperature(HT, 18.0, Mode.TEMPORARY, until=datetime(2026, 10, 10, 14, 30))


async def test_i3_reset_not_sent_when_window_passes_offline():
    cul = FakeCul()
    cul.fail_open = True
    h = _make(cul, transport_kwargs={"reconnect_delay": 0.01})
    await h.start()
    try:
        result = await asyncio.wait_for(h.factory_reset(HT, send_window=0.05, margin=0.05), 2)
        assert result is ResetResult.NOT_SENT
        assert HT in h.devices
        cul.fail_open = False
        await until(lambda: h.connected)
        await asyncio.sleep(0.1)
        assert sent(cul) == []
    finally:
        await h.stop()


async def test_i3_stop_during_reset_resolves_without_hang(hub):
    h, cul, rec = hub
    task = asyncio.create_task(h.factory_reset(HT))
    await until(lambda: len(sent(cul)) == 1)
    await h.stop()
    result = await asyncio.wait_for(task, 1)
    assert result is ResetResult.UNACKED
    assert HT in h.devices


async def test_m7_successful_reset_drops_queued_set_commands(hub):
    h, cul, rec = hub
    task = asyncio.create_task(h.factory_reset(HT))
    await until(lambda: len(sent(cul)) == 1)
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    assert h.queue_length == 1
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "00"))
    assert await asyncio.wait_for(task, 1) is ResetResult.ACKED
    assert h.queue_length == 0
    await asyncio.sleep(0.1)
    assert len(sent(cul)) == 1


async def test_m8_concurrent_reset_and_unknown_device_are_refused(hub):
    h, cul, rec = hub
    task = asyncio.create_task(h.factory_reset(HT))
    await until(lambda: len(sent(cul)) == 1)
    with pytest.raises(FrameError):
        await h.factory_reset(HT)
    with pytest.raises(FrameError):
        await h.factory_reset(0x123456)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "00"))
    assert await asyncio.wait_for(task, 1) is ResetResult.ACKED


# --- Fix: heat nach away/boost ---

async def test_overheard_wall_thermostat_manual_set_updates_last_comfort(hub):
    h, cul, rec = hub
    cul.feed(line(3, 0x04, MsgType.SET_TEMPERATURE, WT, HT, 0, "6A"))  # manual 21.0
    await until(lambda: h.devices[WT].last_comfort == 21.0)
    cul.feed(line(4, 0x04, MsgType.SET_TEMPERATURE, WT, HT, 0, "49"))  # manual 4.5
    await until(lambda: h.devices[WT].target == 4.5)
    assert h.devices[WT].last_comfort == 21.0


# --- Fix: schnelles Wiederoeffnen bei tauben Stick ---

def _count_reopens(h):
    calls = []
    orig = h._transport.request_reopen

    def wrapped():
        calls.append(1)
        return orig()

    h._transport.request_reopen = wrapped
    return calls


async def test_failed_command_without_rx_reopens_at_once_and_resends(caplog):
    cul = FakeCul()
    problems = []
    h = _make(cul, on_problem=problems.append)
    await h.start()
    await until(lambda: h.connected)
    reopens = _count_reopens(h)
    try:
        h.set_temperature(HT, 21.0, Mode.MANUAL)
        await until(lambda: cul.opened == 2 and h.connected, timeout=1.0)
        assert reopens == [1]
        assert "CUL receives nothing after sending, reopening the port" in caplog.text
        assert len([l for l in cul.all_written if l.startswith("Zs")]) == 4
        await until(lambda: len(sent(cul)) == 1)
        assert sent(cul)[0].endswith("6A")
        cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "0119302A"))
        await until(lambda: not h.devices[HT].has_pending)
        await asyncio.sleep(0.1)
        assert reopens == [1] and cul.opened == 2
        assert problems == []
    finally:
        await h.stop()


async def test_unreachable_device_gets_one_fast_reopen_per_quiet_episode():
    cul = FakeCul()
    problems = []
    h = _make(cul, on_problem=problems.append)
    await h.start()
    await until(lambda: h.connected)
    reopens = _count_reopens(h)
    try:
        h.set_temperature(HT, 21.0, Mode.MANUAL)
        await until(lambda: cul.opened == 2 and h.connected, timeout=1.0)
        # The resend after the reconnect fails as well, then the set is retried twice more.
        for _ in range(3):
            await until(lambda: h.devices[HT].command_failed, timeout=1.0)
            await asyncio.sleep(0.02)
            h.set_temperature(HT, 21.0, Mode.MANUAL)
        await until(lambda: h.devices[HT].command_failed, timeout=1.0)
        await asyncio.sleep(0.05)
        assert cul.opened == 2
        assert len(reopens) >= 2  # requested again, but ignored
        assert problems == []
        # Another device is heard: the stick works, HT itself is unreachable. Its
        # commands no longer reopen the port until HT is heard again.
        cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
        await until(lambda: h.devices[FK].window_open is False)
        h.set_temperature(HT, 22.0, Mode.MANUAL)
        await until(lambda: h.devices[HT].command_failed, timeout=1.0)
        await asyncio.sleep(0.05)
        assert cul.opened == 2
        assert problems == []
    finally:
        await h.stop()


async def test_unacked_time_reply_and_pong_do_not_reopen(hub):
    h, cul, rec = hub
    reopens = _count_reopens(h)
    cul.feed(line(4, 0x0A, MsgType.TIME_INFORMATION, HT, CENTRAL, 0, ""))
    cul.feed(line(0, 0x04, MsgType.PAIR_PING, 0x123ABC, CENTRAL, 0, "100100" + b"ABC1234567".hex()))
    await until(lambda: len(rec.added) == 1, timeout=1.0)
    await until(lambda: len(sent(cul)) == 8, timeout=1.0)
    await asyncio.sleep(0.05)
    assert reopens == [] and cul.opened == 1


async def test_unacked_factory_reset_without_rx_reopens():
    cul = FakeCul()
    h = _make(cul)
    await h.start()
    await until(lambda: h.connected)
    reopens = _count_reopens(h)
    try:
        result = await h.factory_reset(HT, send_window=1.0, margin=0.5)
        assert result is ResetResult.UNACKED
        await until(lambda: reopens == [1], timeout=1.0)
    finally:
        await h.stop()


async def test_failed_command_with_other_frames_received_does_not_reopen(hub):
    h, cul, rec = hub
    reopens = _count_reopens(h)
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    await until(lambda: len(sent(cul)) == 1)
    cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "12"))
    await until(lambda: h.devices[HT].command_failed, timeout=1.0)
    await asyncio.sleep(0.05)
    assert reopens == [] and cul.opened == 1 and h.connected


async def test_nak_does_not_reopen(hub):
    h, cul, rec = hub
    reopens = _count_reopens(h)
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    await until(lambda: len(sent(cul)) == 1)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "81"))
    await until(lambda: h.devices[HT].command_failed)
    await asyncio.sleep(0.05)
    assert reopens == [] and cul.opened == 1


async def test_expired_command_does_not_reopen():
    cul = FakeCul()
    clock = LocalClock()
    h = _make(cul, local_now=clock)
    await h.start()
    await until(lambda: h.connected)
    reopens = _count_reopens(h)
    try:
        h.set_temperature(HT, 18.0, Mode.TEMPORARY, until=datetime(2026, 10, 9, 12, 30))
        await until(lambda: len(sent(cul)) == 1)
        clock.t = datetime(2026, 10, 9, 12, 31)
        await until(lambda: not h.devices[HT].has_pending, timeout=1.0)
        await asyncio.sleep(0.05)
        assert reopens == [] and cul.opened == 1
    finally:
        await h.stop()


# --- Block 2: Geraetekonfiguration ---

FACTORY_TEMP_PAYLOAD = "2A223D09071803"


def cfg_sent(cul, msg_type):
    # "Zs" + len(2) + counter(2) + flags(2) + type(2)
    return [l for l in sent(cul) if l[8:10] == f"{msg_type:02X}"]


async def test_devices_get_factory_config_at_start(hub):
    h, cul, rec = hub
    assert h.devices[HT].config["komfort"] == 21.0
    assert h.devices[HT].config_source["entkalkung_tag"] == "werksvorgabe"
    assert h.devices[WT].config["boost_dauer"] == 5 and "boost_ventil" not in h.devices[WT].config
    assert h.devices[FK].config == {}


async def test_set_config_sends_whole_temperature_set_and_ack_commits(hub):
    h, cul, rec = hub
    h.devices[HT].config["eco"] = 16.0
    h.devices[HT].config_source["eco"] = "homegear"
    h.set_config(HT, "komfort", 22.5)
    dev = h.devices[HT]
    assert dev.pending_config["temp"]["komfort"] == 22.5 and dev.config["komfort"] == 21.0
    assert dev in rec.updates
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0] == "Zs" + "110100" + "11C0FFEEA1B00500" + "2D203D09071803"
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01"))
    await until(lambda: not dev.pending_config)
    assert dev.config["komfort"] == 22.5 and dev.config["eco"] == 16.0
    assert dev.config_source["komfort"] == "gesetzt" and dev.config_source["eco"] == "gesetzt"
    assert dev.config_source["boost_dauer"] == "werksvorgabe"


async def test_set_config_valve_limits_go_to_heating_thermostats_only(hub):
    h, cul, rec = hub
    h.set_config(HT, "entkalkung_tag", "Mittwoch")
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0] == "Zs" + "0E0100" + "12C0FFEEA1B00500" + "308CFF00"
    with pytest.raises(FrameError):
        h.set_config(WT, "ventil_max", 80)
    assert "valve" not in h.devices[WT].pending_config


async def test_set_config_wall_thermostat_temperatures(hub):
    h, cul, rec = hub
    h.set_config(WT, "offset", -1.0)
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0] == "Zs" + "110100" + "11C0FFEE1590B400" + "2A223D09051803"


async def test_set_config_invalid_sends_nothing(hub):
    h, cul, rec = hub
    with pytest.raises(FrameError):
        h.set_config(HT, "komfort", 31.0)
    with pytest.raises(FrameError):
        h.set_config(FK, "komfort", 21.0)
    await asyncio.sleep(0.05)
    assert sent(cul) == [] and h.devices[HT].pending_config == {}


async def test_rapid_config_changes_newest_wins(hub):
    h, cul, rec = hub
    h.set_config(HT, "komfort", 22.0)
    h.set_config(HT, "eco", 16.0)
    h.set_config(HT, "komfort", 23.0)
    await until(lambda: len(sent(cul)) == 1)
    await asyncio.sleep(0.02)
    assert len(sent(cul)) == 1
    assert sent(cul)[0].endswith("2E203D09071803")
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01"))
    await until(lambda: not h.devices[HT].pending_config)
    assert (h.devices[HT].config["komfort"], h.devices[HT].config["eco"]) == (23.0, 16.0)


async def test_ack_of_older_config_set_keeps_newer_pending(hub):
    h, cul, rec = hub
    h.set_config(HT, "komfort", 22.0)
    await until(lambda: len(sent(cul)) == 1)
    h.set_config(HT, "komfort", 23.0)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01"))
    await until(lambda: h.devices[HT].config["komfort"] == 22.0)
    assert h.devices[HT].pending_config["temp"]["komfort"] == 23.0
    await until(lambda: len(sent(cul)) == 2)
    assert sent(cul)[1].endswith("2E223D09071803")


async def test_unacked_config_is_marked_failed_and_resent_on_next_status(hub):
    h, cul, rec = hub
    h.set_config(HT, "komfort", 22.0)
    await heard_other_after_first_send(cul)
    await until(lambda: h.devices[HT].config_failed, timeout=1.0)
    assert len(sent(cul)) == 4
    dev = h.devices[HT]
    assert dev.pending_config["temp"]["komfort"] == 22.0 and dev.config["komfort"] == 21.0
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302800BE"))
    await until(lambda: len(sent(cul)) == 5)
    assert sent(cul)[4].endswith("2C223D09071803") and not dev.config_failed
    cul.feed(line(_counter(sent(cul)[4]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01"))
    await until(lambda: dev.config["komfort"] == 22.0)
    assert dev.pending_config == {} and dev.config_source["komfort"] == "gesetzt"


async def test_nak_keeps_config_pending(hub):
    h, cul, rec = hub
    h.set_config(HT, "komfort", 22.0)
    await until(lambda: len(sent(cul)) == 1)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "81"))
    await until(lambda: h.devices[HT].config_failed)
    assert h.devices[HT].config["komfort"] == 21.0 and "temp" in h.devices[HT].pending_config


async def test_set_display_sends_0x82_and_ack_commits(hub):
    h, cul, rec = hub
    assert "anzeige" not in h.devices[WT].config
    h.set_config(WT, "anzeige", "ist")
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0] == "Zs" + "0B0100" + "82C0FFEE1590B400" + "04"
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, WT, CENTRAL, 0, "01"))
    await until(lambda: not h.devices[WT].pending_config)
    assert h.devices[WT].config["anzeige"] == "ist" and h.devices[WT].config_source["anzeige"] == "gesetzt"
    with pytest.raises(FrameError):
        h.set_config(HT, "anzeige", "ist")


async def test_unacked_display_is_resent_and_a_report_confirms_it(hub):
    h, cul, rec = hub
    h.set_config(WT, "anzeige", "ist")
    await heard_other_after_first_send(cul)
    dev = h.devices[WT]
    await until(lambda: dev.config_failed, timeout=1.0)
    # The full state reports the display in byte 1: measured, as asked.
    cul.feed(line(9, 0x04, MsgType.WALL_THERMOSTAT_STATE, WT, CENTRAL, 0, "19042A00D841"))
    await until(lambda: not dev.pending_config)
    assert dev.config["anzeige"] == "ist" and dev.config_source["anzeige"] == "gemeldet" and not dev.config_failed


async def test_set_group_counts_after_ack_and_group_commands_follow(hub):
    h, cul, rec = hub
    h.set_group(HT, 3)
    dev = h.devices[HT]
    assert dev.pending_group == 3 and dev.group == 0
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0] == "Zs" + "0B0100" + "22C0FFEEA1B00500" + "03"
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01"))
    await until(lambda: dev.pending_group is None)
    assert dev.group == 3 and not dev.group_failed
    # Commands now go out with the group flag and id.
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    await until(lambda: len(sent(cul)) == 2)
    assert sent(cul)[1][6:8] == "04" and sent(cul)[1][22:24] == "03"
    cul.feed(line(_counter(sent(cul)[1]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01"))
    h.set_group(HT, 0)
    await until(lambda: any(l[8:10] == "23" for l in sent(cul)))
    assert [l for l in sent(cul) if l[8:10] == "23"][0].endswith("00")
    with pytest.raises(FrameError):
        h.set_group(FK, 2)


async def test_unacked_group_is_resent_on_next_status(hub):
    h, cul, rec = hub
    h.set_group(HT, 4)
    await heard_other_after_first_send(cul)
    dev = h.devices[HT]
    await until(lambda: dev.group_failed, timeout=1.0)
    assert dev.group == 0 and dev.pending_group == 4
    before = len(sent(cul))
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302800BE"))
    await until(lambda: len(sent(cul)) > before)
    assert sent(cul)[-1][8:10] == "22" and not dev.group_failed


async def test_room_group_uses_a_free_id_for_all(hub):
    h, cul, rec = hub
    h.devices[WT].links = [h.devices[HT].serial]
    h.devices[FK].group = 1  # taken (contacts never get one from us, but the id counts)
    room = h.set_room_group(WT)
    assert {d.address for d in room} == {WT, HT}
    assert h.devices[WT].pending_group == h.devices[HT].pending_group == 2
    # Asking again keeps the common id.
    assert h.free_group(room) == 2


async def test_room_group_clears_that_id_on_the_other_thermostats(hub):
    """Devices do not report their group; one from Cube/Homegear times would make an
    unrelated thermostat follow the room. The other thermostats get RemoveGroupId once."""
    h, cul, rec = hub
    h.devices[WT].links = [h.devices[HT].serial]
    other = MaxDevice(0x123ABE, "OTH0000001", DeviceType.HEATING_THERMOSTAT, name="anderes")
    h.devices[other.address] = other
    room = h.set_room_group(WT)
    assert {d.address for d in room} == {WT, HT}
    assert other.pending_group == 0
    await until(lambda: any(l[8:10] == "23" and l[16:22] == "123ABE" for l in sent(cul)), timeout=2.0)
    assert h.devices[FK].pending_group is None  # contacts take no group


# --- polling the measured temperature of radiator thermostats ---

async def test_poll_pokes_target_waits_for_status_and_restores(hub):
    """The radiator reports its measured temperature only in its own status, about a
    minute after a target change. eq3_max moves the target by 0.5, waits for that status
    and puts the target back; Home Assistant keeps seeing the real target."""
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    dev = h.devices[HT]
    dev.mode, dev.target, dev.measured_at = Mode.MANUAL, 21.0, clock[0] - 4000
    h.set_poll(HT, 60)
    assert dev.poll_minutes == 60
    h._poll_check()
    await until(lambda: len(sent(cul)) == 1)
    # 21.5 manual, no group flag even if the device has a group.
    assert sent(cul)[0] == "Zs" + "0B0100" + "40C0FFEEA1B00500" + "6B"
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01192B2B"))
    await asyncio.sleep(0.02)
    assert dev.target == 21.0 and dev.mode is Mode.MANUAL  # the poke stays invisible
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "192B2B00D6"))
    await until(lambda: len(sent(cul)) == 2)
    assert dev.measured == 21.4 and dev.measured_at == clock[0] and dev.target == 21.0
    assert sent(cul)[1].endswith("6A")  # back to 21.0 manual
    assert HT not in h._pokes


async def test_poll_finishes_with_a_running_clock(hub):
    """Real clocks move between two reads; the status must still end the poke."""
    h, cul, rec = hub
    clock = [1_700_000_000.0]

    def now():
        clock[0] += 0.001
        return clock[0]

    h._now = now
    dev = h.devices[HT]
    dev.mode, dev.target, dev.measured_at = Mode.MANUAL, 21.0, None
    h.set_poll(HT, 15)
    h._poll_check()
    await until(lambda: len(sent(cul)) == 1)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01192B2B"))
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "192B2B00DF"))
    await until(lambda: len(sent(cul)) == 2)
    assert dev.measured == 22.3 and HT not in h._pokes and sent(cul)[1].endswith("6A")


async def test_poll_auto_mode_returns_to_auto(hub):
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    dev = h.devices[HT]
    dev.mode, dev.target, dev.measured_at = Mode.AUTO, 17.0, None
    h.set_poll(HT, 15)
    h._poll_check()
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0].endswith("63")  # 17.5 manual
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01192B23"))
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "192B2300C8"))
    await until(lambda: len(sent(cul)) == 2)
    assert sent(cul)[1].endswith("00") and dev.mode is Mode.AUTO  # auto, program target


async def test_poll_skips_when_fresh_busy_or_off(hub):
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    dev = h.devices[HT]
    dev.mode, dev.target = Mode.MANUAL, 21.0
    h.set_poll(HT, 60)
    dev.measured_at = clock[0] - 600  # reported 10 min ago by itself
    h._poll_check()
    dev.measured_at = None
    dev.mode = Mode.BOOST
    h._poll_check()
    dev.mode = Mode.MANUAL
    dev.set_pending(22.0, Mode.MANUAL)
    h._poll_check()
    dev.clear_pending()
    h.set_poll(HT, 0)
    h._poll_check()
    await asyncio.sleep(0.05)
    assert sent(cul) == []
    with pytest.raises(FrameError):
        h.set_poll(WT, 60)  # the wall thermostat reports by itself
    with pytest.raises(FrameError):
        h.set_poll(HT, 45)


async def test_poll_pauses_while_half_the_airtime_is_used(hub):
    """#20: polling is the first traffic to give way, from 18 s of airtime in the last
    hour on, also with the brake off; below that it goes on."""
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    dev = h.devices[HT]
    dev.mode, dev.target, dev.measured_at = Mode.MANUAL, 21.0, None
    h.set_poll(HT, 15)
    h._scheduler.book_airtime(18.0)
    h._poll_check()
    await asyncio.sleep(0.05)
    assert sent(cul) == [] and HT not in h._pokes
    h._scheduler._airtime.clear()
    h._scheduler.book_airtime(17.9)
    h._poll_check()
    await until(lambda: len(sent(cul)) == 1)
    assert HT in h._pokes


async def test_poll_gives_up_after_timeout_and_restores(hub):
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    dev = h.devices[HT]
    dev.mode, dev.target, dev.measured_at = Mode.MANUAL, 30.5, None
    h.set_poll(HT, 30)
    h._poll_check()
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0].endswith("7C")  # at the top it goes down: 30.0
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01193C3C"))
    clock[0] += 200  # some devices take over 3 min: still waiting
    h._poll_check()
    await asyncio.sleep(0.05)
    assert len(sent(cul)) == 1 and HT in h._pokes
    clock[0] += 110
    h._poll_check()
    await until(lambda: len(sent(cul)) == 2)
    assert sent(cul)[1].endswith("7D") and HT not in h._pokes


async def test_user_command_during_poll_wins(hub):
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    dev = h.devices[HT]
    dev.mode, dev.target, dev.measured_at = Mode.MANUAL, 21.0, None
    h.set_poll(HT, 60)
    h._poll_check()
    h.set_temperature(HT, 19.0, Mode.MANUAL)
    assert HT not in h._pokes
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19002600D6"))
    await asyncio.sleep(0.05)
    assert not any(l.endswith("6A") for l in sent(cul))  # no restore to 21


async def test_pending_config_is_resent_after_start():
    cul = FakeCul()
    devs = devices()
    devs[0].ensure_config_defaults()
    devs[0].stage_config("komfort", 22.0)
    devs[0].stage_config("boost_dauer", 10)
    h = MaxHub("/dev/x", CENTRAL, devs, on_update=lambda d: None, on_button=lambda d, t: None,
               on_device_added=lambda d: None, on_problem=lambda k: None,
               open_connection=cul.open, ack_timeout=0.05)
    await h.start()
    try:
        await until(lambda: len(sent(cul)) == 1)
        assert sent(cul)[0].endswith("2C223D09071803")
        cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01"))
        await until(lambda: len(sent(cul)) == 2)
        assert sent(cul)[1].endswith("500CFF00")
    finally:
        await h.stop()


async def test_failed_config_is_resent_after_reconnect():
    cul = FakeCul()
    h = _make(cul, transport_kwargs={"reconnect_delay": 0.01})
    await h.start()
    await until(lambda: h.connected)
    try:
        h.set_config(HT, "komfort", 22.0)
        await heard_other_after_first_send(cul)
        await until(lambda: h.devices[HT].config_failed, timeout=1.0)
        cul.unplug()
        await until(lambda: cul.opened == 2 and h.connected)
        await until(lambda: len(sent(cul)) == 1)
        assert sent(cul)[0].endswith("2C223D09071803")
        assert not h.devices[HT].config_failed
    finally:
        await h.stop()


async def test_unacked_config_without_rx_reopens_stick():
    cul = FakeCul()
    h = _make(cul)
    await h.start()
    await until(lambda: h.connected)
    reopens = _count_reopens(h)
    try:
        h.set_config(HT, "komfort", 22.0)
        await until(lambda: cul.opened == 2 and h.connected, timeout=1.0)
        assert reopens == [1]
        await until(lambda: len(sent(cul)) == 1)
        assert sent(cul)[0].endswith("2C223D09071803")
    finally:
        await h.stop()


async def test_newly_paired_device_gets_factory_config(hub):
    h, cul, rec = hub
    h.open_pairing()
    ping = "10" + "01" + "00" + "MEQ0000001".encode().hex().upper()
    cul.feed(line(1, 0x00, MsgType.PAIR_PING, 0x123456, 0, 0, ping))
    await until(lambda: 0x123456 in h.devices)
    dev = h.devices[0x123456]
    assert dev.config["ventil_max"] == 100 and dev.config_source["ventil_max"] == "werksvorgabe"


async def test_newly_paired_device_gets_no_guessed_settings_written(hub):
    """After the pong nothing is written: the reload that follows reads the settings
    back from the device (0.13.1) instead of writing assumed factory values."""
    h, cul, rec = hub
    h.open_pairing()
    ping = "10" + "01" + "00" + "MEQ0000001".encode().hex().upper()
    cul.feed(line(1, 0x00, MsgType.PAIR_PING, 0x123456, 0, 0, ping))
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, 0x123456, sent(cul)[0])  # the device acknowledges the pong
    await until(lambda: len(rec.added) == 1, timeout=1.0)
    await asyncio.sleep(0.1)
    dev = h.devices[0x123456]
    assert dev.pending_config == {}
    assert not [l for l in sent(cul) if l[8:10] in ("11", "12")]


async def test_a_known_device_pairing_again_gets_no_factory_sets(hub):
    h, cul, rec = hub
    h.open_pairing()
    serial = h.devices[HT].serial
    ping = "10" + "01" + "00" + serial.encode().hex().upper()
    cul.feed(line(1, 0x00, MsgType.PAIR_PING, HT, CENTRAL, 0, ping))
    await until(lambda: len(sent(cul)) >= 1)
    ack(cul, HT, sent(cul)[0])
    await asyncio.sleep(0.1)
    assert h.devices[HT].pending_config == {}
    assert not [l for l in sent(cul) if l[8:10] in ("11", "12")]


async def test_successful_reset_drops_queued_config(hub):
    h, cul, rec = hub
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    task = asyncio.create_task(h.factory_reset(WT))
    await until(lambda: len(sent(cul)) == 1)
    h.set_config(WT, "komfort", 22.0)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "0119302A"))
    await until(lambda: len(sent(cul)) == 2)
    cul.feed(line(_counter(sent(cul)[1]), 0x02, MsgType.ACK, WT, CENTRAL, 0, "00"))
    assert await task is ResetResult.ACKED
    await asyncio.sleep(0.1)
    assert len(sent(cul)) == 2


# --- Block 2, Fix-Runde 1 ---

async def test_failed_temp_set_survives_valve_change_and_ack(hub):
    h, cul, rec = hub
    dev = h.devices[HT]
    h.set_config(HT, "komfort", 22.0)
    await heard_other_after_first_send(cul)
    await until(lambda: dev.config_failed == ["temp"], timeout=1.0)
    h.set_config(HT, "boost_dauer", 10)
    await until(lambda: len(sent(cul)) == 5)
    assert sent(cul)[4].endswith("500CFF00")
    cul.feed(line(_counter(sent(cul)[4]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01"))
    await until(lambda: "valve" not in dev.pending_config)
    assert dev.config_failed == ["temp"] and dev.pending_config["temp"]["komfort"] == 22.0
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302800BE"))
    await until(lambda: len(sent(cul)) == 6)
    assert sent(cul)[5].endswith("2C223D09071803") and dev.config_failed == []


async def test_sending_assumed_factory_values_logs_warning(hub, caplog):
    h, cul, rec = hub
    dev = h.devices[HT]
    for key in ("komfort", "eco", "maximal", "offset", "fenster_temperatur"):
        dev.config_source[key] = "homegear"
    h.set_config(HT, "komfort", 22.0)
    assert "sending assumed factory values along: minimal, fenster_dauer" in caplog.text
    caplog.clear()
    for key in ("minimal", "fenster_dauer"):
        dev.config_source[key] = "gesetzt"
    h.set_config(HT, "eco", 16.0)
    assert "assumed factory values" not in caplog.text


# --- Block 3: Verknuepfungen ---

from custom_components.eq3_max.protocol.hub import link_status  # noqa: E402

HT_S, FK_S, PB_S, WT_S = "MEQ9000007", "NEQ9000010", "KEQ9000001", "NEQ9000011"
WAIT_FK = "wartet auf Fensterkontakt \u2013 bitte Anlerntaste kurz dr\u00fccken (oder Fenster \u00f6ffnen und schlie\u00dfen)"


def link_frame(dst, partner, partner_type, msg_type=0x20):
    """Sent line without the counter: Zs/Zf + length, then flags..payload."""
    return f"0E??00{msg_type:02X}C0FFEE{dst:06X}00{partner:06X}{partner_type:02X}"


def matches(sent_line, expected):
    body = sent_line[2:]
    return body[:2] + body[4:] == expected[:2] + expected[4:]


def fast(cul):
    """Fast sends without the hub's own acknowledgements (type 02 from the central)."""
    return [l for l in cul.written if l.startswith("Zf") and l[8:10] != "02"]


def acks(cul):
    """Acknowledgements the hub sent: Zf, flags 02, type 02, from the central."""
    return [l for l in cul.written if l.startswith("Zf") and l[6:10] == "0202"]


def ack(cul, src, sent_line, ok=True):
    cul.feed(line(_counter(sent_line), 0x02, MsgType.ACK, src, CENTRAL, 0, "00" if ok else "80"))


async def test_link_ht_wt_sends_both_directions_and_pair_completes_after_both_acks(hub):
    h, cul, rec = hub
    h.link(HT, WT)
    st = link_status(h.devices, h.devices[HT])
    assert st.partners == [] and st.pending == [(WT_S, "ausstehend")]
    await until(lambda: len(sent(cul)) == 1)
    assert matches(sent(cul)[0], link_frame(HT, WT, 3))
    ack(cul, HT, sent(cul)[0])
    await until(lambda: h.devices[HT].links == [WT_S])
    assert h.devices[WT].links == []
    assert link_status(h.devices, h.devices[HT]).partners == []
    assert link_status(h.devices, h.devices[WT]).pending == [(HT_S, "ausstehend")]
    await until(lambda: len(sent(cul)) == 2)
    assert matches(sent(cul)[1], link_frame(WT, HT, 1))
    ack(cul, WT, sent(cul)[1])
    await until(lambda: h.devices[WT].links == [HT_S])
    for a, b in ((HT, WT_S), (WT, HT_S)):
        st = link_status(h.devices, h.devices[a])
        assert st.partners == [b] and st.pending == []
    assert h.devices[HT].pending_links == [] and h.devices[WT].pending_links == []
    assert h.devices[HT] in rec.updates and h.devices[WT] in rec.updates


async def test_link_contact_ht_side_now_contact_side_after_its_next_telegram_with_zf(hub):
    h, cul, rec = hub
    h.link(FK, HT)
    await until(lambda: len(sent(cul)) == 1)
    assert matches(sent(cul)[0], link_frame(HT, FK, 4))
    assert h.devices[FK].link_op(HT_S)["state"] == "wartet auf Ger\u00e4t"
    ack(cul, HT, sent(cul)[0])
    await until(lambda: h.devices[HT].links == [FK_S])
    await asyncio.sleep(0.05)
    assert fast(cul) == [] and len(sent(cul)) == 1
    assert link_status(h.devices, h.devices[HT]).pending == [(FK_S, WAIT_FK)]
    assert link_status(h.devices, h.devices[FK]).pending == [(HT_S, WAIT_FK)]
    cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "12"))
    await until(lambda: len(fast(cul)) == 1)
    assert matches(fast(cul)[0], link_frame(FK, HT, 1))
    assert h.devices[FK].link_op(HT_S)["state"] == "ausstehend"
    ack(cul, FK, fast(cul)[0])
    await until(lambda: h.devices[FK].links == [HT_S])
    assert link_status(h.devices, h.devices[FK]).partners == [HT_S]
    assert len(sent(cul)) == 1


async def test_deferred_link_survives_restart_and_goes_out_after_contact_telegram():
    devs = devices()
    devs[1].set_link_op(HT_S, HT, DeviceType.HEATING_THERMOSTAT, "add", "ausstehend")  # on air at shutdown
    devs = [MaxDevice.from_dict(d.to_dict()) for d in devs]
    cul = FakeCul()
    h = MaxHub("/dev/x", CENTRAL, devs, on_update=lambda d: None, on_button=lambda d, t: None,
               on_device_added=lambda d: None, on_problem=lambda k: None,
               open_connection=cul.open, ack_timeout=0.05, now=lambda: 1_700_000_000.0)
    await h.start()
    try:
        await until(lambda: h.connected)
        await asyncio.sleep(0.05)
        assert sent(cul) == [] and fast(cul) == []
        assert h.devices[FK].link_op(HT_S)["state"] == "wartet auf Ger\u00e4t"
        cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
        await until(lambda: len(fast(cul)) == 1)
        assert matches(fast(cul)[0], link_frame(FK, HT, 1))
    finally:
        await h.stop()


async def test_pending_thermostat_link_is_sent_after_start():
    devs = devices()
    devs[0].set_link_op(WT_S, WT, DeviceType.WALL_THERMOSTAT, "add", "fehlgeschlagen")
    cul = FakeCul()
    h = _make(cul)
    h.devices[HT].pending_links = devs[0].pending_links
    await h.start()
    try:
        await until(lambda: len(sent(cul)) == 1)
        assert matches(sent(cul)[0], link_frame(HT, WT, 3))
        assert h.devices[HT].link_op(WT_S)["state"] == "ausstehend"
    finally:
        await h.stop()


async def test_unlink_is_symmetric(hub):
    h, cul, rec = hub
    h.devices[HT].links = [FK_S]
    h.devices[FK].links = [HT_S]
    h.unlink(HT, FK)
    await until(lambda: len(sent(cul)) == 1)
    assert matches(sent(cul)[0], link_frame(HT, FK, 4, 0x21))
    ack(cul, HT, sent(cul)[0])
    await until(lambda: h.devices[HT].links == [])
    assert h.devices[FK].links == [HT_S]
    assert link_status(h.devices, h.devices[HT]).pending == [(FK_S, WAIT_FK)]
    cul.feed(line(8, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
    await until(lambda: len(fast(cul)) == 1)
    assert matches(fast(cul)[0], link_frame(FK, HT, 1, 0x21))
    ack(cul, FK, fast(cul)[0])
    await until(lambda: h.devices[FK].links == [])
    assert link_status(h.devices, h.devices[FK]) == link_status(h.devices, h.devices[HT])
    assert link_status(h.devices, h.devices[FK]).pending == []


async def test_disallowed_self_and_duplicate_links_are_rejected(hub):
    h, cul, rec = hub
    with pytest.raises(FrameError, match="cannot be linked"):
        h.link(FK, PB)
    with pytest.raises(FrameError, match="with itself"):
        h.link(HT, HT)
    with pytest.raises(FrameError, match="not known"):
        h.link(HT, 0x123456)
    h.devices[HT].links = [WT_S]
    h.devices[WT].links = [HT_S]
    with pytest.raises(FrameError, match="already linked"):
        h.link(WT, HT)
    with pytest.raises(FrameError, match="not linked"):
        h.unlink(HT, FK)
    h.link(HT, FK)
    with pytest.raises(FrameError, match="already requested"):
        h.link(FK, HT)
    await asyncio.sleep(0.05)
    assert len(sent(cul)) == 1  # only the HT side of HT-FK
    assert h.devices[PB].pending_links == [] and h.devices[WT].pending_links == []


async def test_half_link_sends_only_the_missing_direction(hub):
    h, cul, rec = hub
    h.devices[FK].links = [HT_S]
    assert link_status(h.devices, h.devices[HT]).pending == [(FK_S, "einseitig")]
    h.link(HT, FK)
    await until(lambda: len(sent(cul)) == 1)
    assert h.devices[FK].pending_links == []
    ack(cul, HT, sent(cul)[0])
    await until(lambda: link_status(h.devices, h.devices[HT]).partners == [FK_S])


async def test_unlinking_a_never_sent_contact_link_just_drops_it(hub):
    h, cul, rec = hub
    h.link(HT, FK)
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, HT, sent(cul)[0])
    await until(lambda: h.devices[HT].links == [FK_S])
    h.unlink(HT, FK)
    assert h.devices[FK].pending_links == []
    await until(lambda: len(sent(cul)) == 2)
    assert matches(sent(cul)[1], link_frame(HT, FK, 4, 0x21))


async def test_failed_link_is_retried_on_next_status(hub):
    h, cul, rec = hub
    h.link(HT, WT)
    await heard_other_after_first_send(cul)
    await until(lambda: h.devices[HT].link_op(WT_S)["state"] == "fehlgeschlagen", timeout=1.0)
    assert link_status(h.devices, h.devices[WT]).pending == [(HT_S, "fehlgeschlagen")]
    await until(lambda: len(sent(cul)) == 5)  # 4 attempts to HT, then the WT side
    assert matches(sent(cul)[4], link_frame(WT, HT, 1))
    ack(cul, WT, sent(cul)[4])
    await until(lambda: h.devices[WT].links == [HT_S])
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302800BE"))
    await until(lambda: len(sent(cul)) == 6)
    assert matches(sent(cul)[5], link_frame(HT, WT, 3))
    ack(cul, HT, sent(cul)[5])
    await until(lambda: link_status(h.devices, h.devices[HT]).partners == [WT_S])


async def test_failed_contact_link_waits_for_next_contact_telegram(hub):
    h, cul, rec = hub
    h.devices[HT].links = [FK_S]
    h.link(FK, HT)
    cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "12"))
    await until(lambda: len(fast(cul)) == 1)
    # Fix round 1: a missed fast send goes back to waiting (not failed).
    await until(lambda: h.devices[FK].link_op(HT_S)["state"] == "wartet auf Ger\u00e4t", timeout=1.5)
    n = len(fast(cul))
    cul.feed(line(9, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
    await until(lambda: len(fast(cul)) == n + 1)


async def test_contact_link_gives_up_after_five_unheard_rounds(hub):
    """A contact that never takes the link (e.g. behind a module whose firmware
    acknowledges for us, #6) must not burn airtime after every telegram forever."""
    h, cul, rec = hub
    h._sleeper_round_gap = 0  # every telegram here stands for a window event of its own
    h.devices[HT].links = [FK_S]
    h.link(FK, HT)
    waiting = "wartet auf Ger\u00e4t"
    for counter in range(10, 15):
        n = len(fast(cul))
        cul.feed(line(counter, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "12"))
        await until(lambda: len(fast(cul)) == n + 1)
        await until(lambda: h.devices[FK].link_op(HT_S)["state"] in (waiting, "fehlgeschlagen"), timeout=1.5)
    assert h.devices[FK].link_op(HT_S)["state"] == "fehlgeschlagen"
    n = len(fast(cul))
    cul.feed(line(20, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
    await asyncio.sleep(0.3)
    assert len(fast(cul)) == n  # no more attempts on their own
    # "Send again" (a new request) starts over.
    h.link(FK, HT)
    assert h.devices[FK].link_op(HT_S)["state"] == waiting
    cul.feed(line(21, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "12"))
    await until(lambda: len(fast(cul)) == n + 1)


async def test_failed_link_is_resent_after_reconnect():
    cul = FakeCul()
    h = _make(cul, transport_kwargs={"reconnect_delay": 0.01})
    await h.start()
    await until(lambda: h.connected)
    try:
        h.devices[WT].links = [HT_S]
        h.link(HT, WT)
        await heard_other_after_first_send(cul)
        await until(lambda: h.devices[HT].link_op(WT_S)["state"] == "fehlgeschlagen", timeout=1.0)
        cul.unplug()
        await until(lambda: cul.opened == 2 and h.connected)
        await until(lambda: len(sent(cul)) == 1)
        assert matches(sent(cul)[0], link_frame(HT, WT, 3))
    finally:
        await h.stop()


async def test_factory_reset_clears_links_and_pending_link_ops(hub):
    h, cul, rec = hub
    h.devices[HT].links = [FK_S, WT_S]
    h.devices[WT].links = [HT_S]
    h.devices[FK].links = [HT_S]
    h.link(WT, FK)  # WT side queued, FK side deferred
    task = asyncio.create_task(h.factory_reset(FK))
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, WT, sent(cul)[0])  # WT acks its AddLinkPartner(FK)
    await until(lambda: len(sent(cul)) == 2)
    assert sent(cul)[1][8:10] == "F0"
    ack(cul, FK, sent(cul)[1])
    assert await asyncio.wait_for(task, 1) is ResetResult.ACKED
    assert h.devices[HT].links == [WT_S]
    assert h.devices[WT].links == [HT_S]
    assert h.devices[HT] in rec.updates
    # Fix round 1: the former partners get RemoveLinkPartner(FK), shown as pending.
    for dev in (h.devices[HT], h.devices[WT]):
        assert dev.link_op(FK_S)["op"] == "remove"
        assert (FK_S, "ausstehend") in link_status(h.devices, dev).pending
    await until(lambda: len(sent(cul)) == 3)
    assert matches(sent(cul)[2], link_frame(HT, FK, 4, 0x21))
    ack(cul, HT, sent(cul)[2])
    await until(lambda: len(sent(cul)) == 4)
    assert matches(sent(cul)[3], link_frame(WT, FK, 4, 0x21))
    ack(cul, WT, sent(cul)[3])
    await until(lambda: h.devices[WT].pending_links == [])
    assert h.devices[HT].pending_links == []
    assert link_status(h.devices, h.devices[WT]).pending == []
    assert fast(cul) == []


async def test_factory_reset_drops_queued_link_commands_to_the_reset_device(hub):
    h, cul, rec = hub
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    task = asyncio.create_task(h.factory_reset(WT))
    await until(lambda: len(sent(cul)) == 1)
    h.link(WT, HT)  # both directions queued behind the reset
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "0119302A"))
    await until(lambda: len(sent(cul)) == 2)
    ack(cul, WT, sent(cul)[1])
    assert await task is ResetResult.ACKED
    await asyncio.sleep(0.1)
    assert len(sent(cul)) == 2
    assert h.devices[HT].pending_links == []


# --- Block 3, Fix-Runde 1 ---

def _fast_hub(cul, **over):
    kwargs = dict(fast_ack_timeout=0.1)
    kwargs.update(over)
    return _make(cul, **kwargs)


def to_us(counter, payload="10"):
    return line(counter, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, payload)


async def _started(h, cul):
    await h.start()
    await until(lambda: h.connected)
    h.devices[HT].links = [FK_S]
    h.link(FK, HT)  # only the contact side is missing


async def test_fast_send_blocked_behind_zs_expires_and_waits_again_without_airtime():
    cul = FakeCul()
    h = _fast_hub(cul, ack_timeout=0.2)
    await _started(h, cul)
    try:
        h.set_temperature(HT, 21.0, Mode.MANUAL)
        await until(lambda: len(sent(cul)) == 1)
        cul.feed(to_us(7))
        await until(lambda: h.devices[FK].link_op(HT_S)["state"] == "ausstehend")
        await until(lambda: h.devices[FK].link_op(HT_S)["state"] == "wartet auf Ger\u00e4t", timeout=2.0)
        await until(lambda: len(sent(cul)) == 4, timeout=2.0)  # the set command's attempts
        await asyncio.sleep(0.1)
        assert fast(cul) == [] and all(l[8:10] == "40" for l in sent(cul))
    finally:
        await h.stop()


async def test_fast_no_ack_waits_again_without_retries_and_stays_fast():
    """An unheard fast send is one attempt, no retries, and the next telegram brings the
    next fast attempt: no Zs for a sleeper, its listening moment is over long before a
    wake-up preamble ends."""
    cul = FakeCul()
    h = _fast_hub(cul)
    await _started(h, cul)
    waiting = "wartet auf Ger\u00e4t"
    try:
        for counter in (7, 8):
            cul.feed(to_us(counter))
            await until(lambda: len(fast(cul)) == counter - 6)
            await until(lambda: h.devices[FK].link_op(HT_S)["state"] == waiting)
            await asyncio.sleep(0.15)
            assert len(fast(cul)) == counter - 6 and sent(cul) == []  # one attempt each, no retries
        cul.feed(to_us(9))
        await until(lambda: len(fast(cul)) == 3)
        assert matches(fast(cul)[2], link_frame(FK, HT, 1)) and sent(cul) == []
        ack(cul, FK, fast(cul)[2])  # within the fast ack timeout
        await until(lambda: h.devices[FK].links == [HT_S])
    finally:
        await h.stop()


async def test_contact_frame_to_its_thermostat_triggers_too():
    """(To another partner than the one being linked: a telegram to that one would prove
    the link.) A contact retrying an unreachable partner (every 6-30 s in the trace of
    09.11.2026) waits for that partner's answer after each attempt: as good a moment
    as any to reach it, so every telegram of a sleeper arms the flush."""
    cul = FakeCul()
    h = _fast_hub(cul)
    await _started(h, cul)
    try:
        cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, WT, 0, "12"))
        await until(lambda: h.devices[FK].window_open is True)
        await until(lambda: len(fast(cul)) == 1)
        assert matches(fast(cul)[0], link_frame(FK, HT, 1))
    finally:
        await h.stop()


async def test_contact_talking_again_abandons_the_fast_attempt_on_air_and_retries_after():
    """Trace of 09.11.2026: the partner telegram came 146 ms after the one to us, so the
    fast send was already on air when the contact transmitted again – it cannot have heard
    it. Such an attempt is given up at once (no miss counted) and the next flush after the
    burst sends again instead of finding the operation still pending."""
    cul = FakeCul()
    h = _fast_hub(cul, fast_ack_timeout=0.4)
    await _started(h, cul)
    waiting = "wartet auf Ger\u00e4t"
    try:
        cul.feed(to_us(7))
        await until(lambda: len(fast(cul)) == 1)
        assert h.devices[FK].link_op(HT_S)["state"] == "ausstehend"
        cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, WT, 0, "12"))
        await until(lambda: h.devices[FK].link_op(HT_S)["state"] == waiting, timeout=0.2)  # long before the ack timeout
        await until(lambda: len(fast(cul)) == 2)
        ack(cul, FK, fast(cul)[1])
        await until(lambda: h.devices[FK].links == [HT_S])
    finally:
        await h.stop()


async def test_contact_burst_to_partners_delays_the_fast_send_until_the_burst_ends():
    """GitHub #1, trace of 09.11.2026: after its telegram to us the contact talks to each
    partner (40-110 ms apart) and listens only once the burst is over. A fast send 80 ms
    after the telegram to us landed in the middle of it and was never acknowledged, so
    every telegram from or to the sleeper restarts the debounce."""
    cul = FakeCul()
    h = _fast_hub(cul)
    await _started(h, cul)
    try:
        cul.feed(to_us(7))
        await asyncio.sleep(0.04)
        cul.feed(line(7, 0x04, MsgType.SHUTTER_CONTACT_STATE, FK, 0xA1B00F, 0, "12"))  # partner unknown to us
        await asyncio.sleep(0.04)
        cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, WT, 0, "12"))
        await asyncio.sleep(0.03)
        cul.feed(line(7, 0x00, MsgType.ACK, WT, FK, 0, "0012"))  # the partner answers the contact
        assert fast(cul) == []  # 110 ms in: a flush 80 ms after the first telegram would be out already
        await until(lambda: len(fast(cul)) == 1)
        assert matches(fast(cul)[0], link_frame(FK, HT, 1))
        ack(cul, FK, fast(cul)[0])
        await until(lambda: h.devices[FK].links == [HT_S])
        await asyncio.sleep(0.15)
        assert len(fast(cul)) == 1  # one flush for the whole burst
    finally:
        await h.stop()


async def test_frame_to_us_triggers_after_debounce_and_burst_flushes_once():
    cul = FakeCul()
    h = _fast_hub(cul)
    await _started(h, cul)
    flushes = []
    orig = h._flush_sleeper

    def counting(dev):
        flushes.append(dev.address)
        orig(dev)

    h._flush_sleeper = counting
    try:
        for counter in (7, 8, 9):
            cul.feed(to_us(counter))
            await asyncio.sleep(0.03)
        assert flushes == [] and fast(cul) == []
        await until(lambda: len(fast(cul)) == 1)
        await asyncio.sleep(0.1)
        assert flushes == [FK]
    finally:
        await h.stop()


async def test_nak_on_link_is_terminal_until_a_new_request(hub):
    h, cul, rec = hub
    h.link(HT, WT)
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, HT, sent(cul)[0], ok=False)
    rejected = "fehlgeschlagen (abgelehnt)"
    await until(lambda: h.devices[HT].link_op(WT_S)["state"] == rejected)
    assert link_status(h.devices, h.devices[HT]).pending == [(WT_S, rejected)]
    await until(lambda: len(sent(cul)) == 2)  # the WT side
    ack(cul, WT, sent(cul)[1])
    await until(lambda: h.devices[WT].links == [HT_S])
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302800BE"))
    await asyncio.sleep(0.1)
    assert len(sent(cul)) == 2  # no automatic resend
    h.link(HT, WT)
    await until(lambda: len(sent(cul)) == 3)
    assert matches(sent(cul)[2], link_frame(HT, WT, 3))


async def test_nak_on_fast_contact_link_is_terminal():
    cul = FakeCul()
    h = _fast_hub(cul)
    await _started(h, cul)
    try:
        cul.feed(to_us(7))
        await until(lambda: len(fast(cul)) == 1)
        ack(cul, FK, fast(cul)[0], ok=False)
        await until(lambda: h.devices[FK].link_op(HT_S)["state"] == "fehlgeschlagen (abgelehnt)")
        cul.feed(to_us(8))
        await asyncio.sleep(0.2)
        assert len(fast(cul)) == 1 and sent(cul) == []
    finally:
        await h.stop()


async def test_factory_reset_unlinks_former_partners_sleepers_deferred(hub):
    h, cul, rec = hub
    h.devices[HT].links = [FK_S, WT_S]
    h.devices[FK].links = [HT_S]
    h.devices[WT].links = [HT_S]
    task = asyncio.create_task(h.factory_reset(HT))
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, HT, sent(cul)[0])
    assert await asyncio.wait_for(task, 1) is ResetResult.ACKED
    assert h.devices[FK].links == [] and h.devices[WT].links == []
    assert h.devices[FK].link_op(HT_S) == {
        "partner": HT_S, "address": HT, "device_type": 1, "op": "remove", "state": "wartet auf Ger\u00e4t",
    }
    assert link_status(h.devices, h.devices[FK]).pending == [(HT_S, WAIT_FK)]
    await until(lambda: len(sent(cul)) == 2)
    assert matches(sent(cul)[1], link_frame(WT, HT, 1, 0x21))
    assert fast(cul) == []
    cul.feed(to_us(7))
    await until(lambda: len(fast(cul)) == 1)
    assert matches(fast(cul)[0], link_frame(FK, HT, 1, 0x21))


async def test_push_button_waiting_text(hub):
    h, cul, rec = hub
    h.link(PB, WT)
    assert link_status(h.devices, h.devices[WT]).pending == [
        (PB_S, "wartet auf Eco-Taster \u2013 bitte Taster einmal dr\u00fccken (oder Anlerntaste)")
    ]


async def test_fast_attempts_to_contact_without_ack_never_reopen_stick():
    cul = FakeCul()
    h = _fast_hub(cul)
    await _started(h, cul)
    reopens = _count_reopens(h)
    try:
        for counter in (7, 8, 9):
            cul.feed(to_us(counter))
            await until(lambda: len(fast(cul)) == counter - 6)
            await until(lambda: h.devices[FK].link_op(HT_S)["state"] == "wartet auf Ger\u00e4t", timeout=2.0)
        await asyncio.sleep(0.1)
        assert reopens == [] and cul.opened == 1
    finally:
        await h.stop()


async def test_set_config_set_sends_exactly_one_frame_for_several_values(hub):
    h, cul, rec = hub
    assumed = h.set_config_set(HT, "temp", {"komfort": 22.5, "eco": 16.0, "fenster_dauer": 20})
    assert assumed == ["maximal", "minimal", "offset", "fenster_temperatur"]
    dev = h.devices[HT]
    assert dev in rec.updates
    await until(lambda: len(sent(cul)) == 1)
    await asyncio.sleep(0.03)
    assert len(sent(cul)) == 1
    assert sent(cul)[0] == "Zs" + "110100" + "11C0FFEEA1B00500" + "2D203D09071804"
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01"))
    await until(lambda: not dev.pending_config)
    assert (dev.config["komfort"], dev.config["eco"], dev.config["fenster_dauer"]) == (22.5, 16.0, 20)


async def test_set_config_set_invalid_sends_nothing(hub):
    h, cul, rec = hub
    with pytest.raises(FrameError):
        h.set_config_set(HT, "temp", {"komfort": 22.5, "eco": 99})
    with pytest.raises(FrameError):
        h.set_config_set(0x123456, "temp", {"komfort": 22.5})
    await asyncio.sleep(0.05)
    assert sent(cul) == [] and h.devices[HT].pending_config == {}


async def test_pairing_remaining():
    clock = {"t": 1000.0}
    h = MaxHub(
        "/dev/x", CENTRAL, devices(), on_update=lambda d: None, on_button=lambda d, t: None,
        on_device_added=lambda d: None, on_problem=lambda k: None, now=lambda: clock["t"],
    )
    assert h.pairing_remaining == 0
    h.open_pairing(60)
    clock["t"] += 15.5
    assert h.pairing_remaining == 44.5
    clock["t"] += 100
    assert h.pairing_remaining == 0


async def test_factory_log_lists_only_values_going_along(hub, caplog):
    h, cul, rec = hub
    caplog.set_level("WARNING")
    assumed = h.set_config_set(HT, "temp", {"komfort": 22.5, "eco": 16.0})
    logs = [r.getMessage() for r in caplog.records if "assumed factory values" in r.getMessage()]
    assert logs and logs[-1].endswith(": " + ", ".join(assumed))
    assert "komfort" not in logs[-1] and "eco" not in logs[-1]
    caplog.clear()
    h.set_config(HT, "boost_dauer", 10)
    logs = [r.getMessage() for r in caplog.records if "assumed factory values" in r.getMessage()]
    assert logs[-1].endswith(": boost_ventil, entkalkung_tag, entkalkung_stunde, ventil_max, ventil_offset")



# --- one unreachable device must not reopen the stick again and again ---


def _all_sent(cul):
    """Zs lines of all connections so far (all_written holds only the closed ones)."""
    return [l for l in cul.all_written + cul.written if l.startswith("Zs")]


async def test_unreachable_device_does_not_reopen_once_the_stick_proved_it_hears(caplog):
    cul = FakeCul()
    h = _make(cul)
    await h.start()
    await until(lambda: h.connected)
    try:
        h.set_temperature(HT, 21.0, Mode.MANUAL)
        await until(lambda: cul.opened == 2 and h.connected, timeout=1.0)
        # After the reopen the stick hears another device: it was never deaf.
        cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
        await until(lambda: h.devices[FK].window_open is False)
        assert h.silent_devices == [HT]
        caplog.clear()
        h.set_temperature(HT, 22.0, Mode.MANUAL)
        await until(lambda: h.devices[HT].command_failed, timeout=1.0)
        await asyncio.sleep(0.05)
        assert cul.opened == 2
        assert "reopening the port" not in caplog.text
        # HT is heard again: it is no longer silent, a later failure may reopen once more.
        cul.feed(line(5, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302A00BE"))
        await until(lambda: h.silent_devices == [])
    finally:
        await h.stop()


async def test_failed_command_of_silent_device_is_not_resent_on_reconnect():
    cul = FakeCul()
    h = _make(cul)
    await h.start()
    await until(lambda: h.connected)
    try:
        h.set_temperature(HT, 21.0, Mode.MANUAL)
        await until(lambda: cul.opened == 2 and h.connected, timeout=1.0)
        await until(lambda: h.devices[HT].command_failed, timeout=1.0)
        cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
        await until(lambda: h.silent_devices == [HT])
        before = len(_all_sent(cul))
        # A reconnect (e.g. the watchdog) must not fire the silent device's command again.
        h._transport.request_reopen = lambda: False
        h._on_connection(True)
        await asyncio.sleep(0.1)
        assert len(_all_sent(cul)) == before
        # Its next status (still 20.0 instead of 21.0) brings the command out again.
        cul.feed(line(5, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302800BE"))
        await until(lambda: len(_all_sent(cul)) > before)
    finally:
        await h.stop()


async def test_other_device_still_reopens_a_really_deaf_stick():
    cul = FakeCul()
    h = _make(cul)
    await h.start()
    await until(lambda: h.connected)
    try:
        h.set_temperature(HT, 21.0, Mode.MANUAL)
        await until(lambda: cul.opened == 2 and h.connected, timeout=1.0)
        cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
        await until(lambda: h.silent_devices == [HT])
        # A different, reachable device fails while nothing comes in: that is the stick.
        h.set_temperature(WT, 21.0, Mode.MANUAL)
        await until(lambda: cul.opened == 3 and h.connected, timeout=1.0)
    finally:
        await h.stop()


async def test_reopen_warning_only_when_the_port_is_really_reopened(caplog):
    cul = FakeCul()
    h = _make(cul)
    await h.start()
    await until(lambda: h.connected)
    try:
        h.set_temperature(HT, 21.0, Mode.MANUAL)
        await until(lambda: cul.opened == 2 and h.connected, timeout=1.0)
        assert caplog.text.count("reopening the port") == 1
        caplog.clear()
        # Same quiet episode: the transport refuses a second fast reopen.
        await until(lambda: h.devices[HT].command_failed, timeout=1.0)
        await asyncio.sleep(0.02)
        h.set_temperature(HT, 21.5, Mode.MANUAL)
        await until(lambda: h.devices[HT].command_failed and h.devices[HT].pending_target == 21.5, timeout=1.0)
        await asyncio.sleep(0.05)
        assert cul.opened == 2
        assert "reopening the port" not in caplog.text
    finally:
        await h.stop()


async def test_restored_failed_command_goes_out_once_at_start():
    """After a restart a pending command marked failed in the store went out twice:
    once from start() and once more from the first connect (it still looked failed)."""
    cul = FakeCul()
    h = _make(cul)
    dev = h.devices[HT]
    dev.set_pending(22.0, Mode.MANUAL, None)
    dev.command_failed = True
    await h.start()
    try:
        # The unreachable device makes the stick look deaf: one reopen, after it one resend.
        await until(lambda: cul.opened == 2, timeout=2.0)
        await until(lambda: h.devices[HT].command_failed and h.connected, timeout=2.0)
        await asyncio.sleep(0.3)
        sent = [l for l in cul.all_written + cul.written if l.startswith("Zs") and l[16:22] == "A1B005"]
        # Two commands (each with its retries): the one from start() and the resend after the
        # reopen - not a third from the first connect.
        assert len({l[4:6] for l in sent}) == 2
    finally:
        await h.stop()


# --- Week profile (0x10 ConfigWeekProfile) ---

from custom_components.eq3_max.protocol.messages import ProfilePoint as _P  # noqa: E402

FHEM_DAY = [_P(17.0, 360), _P(21.0, 1320), _P(17.0, 1440)]
FHEM_DAY_STORED = [
    {"temperature": 17.0, "until": "06:00"},
    {"temperature": 21.0, "until": "22:00"},
    {"temperature": 17.0, "until": "24:00"},
]


def wp_frame(dst, day, part, words_hex, msg_type=0x10):
    body = f"{part << 4 | day:02X}{words_hex}"
    return f"{(10 + len(body) // 2):02X}??00{msg_type:02X}C0FFEE{dst:06X}00{body}"


async def test_set_week_profile_sends_day_and_stores_it_on_ack(hub):
    h, cul, rec = hub
    task = asyncio.create_task(h.set_week_profile(HT, {2: FHEM_DAY}))
    await until(lambda: len(sent(cul)) == 1)
    assert matches(sent(cul)[0], wp_frame(HT, 2, 0, "444855084520" + "4520" * 4))
    assert h.devices[HT].week_profile == {}
    ack(cul, HT, sent(cul)[0])
    await asyncio.wait_for(task, 1.0)
    assert h.devices[HT].week_profile == {"Montag": FHEM_DAY_STORED}
    assert rec.updates[-1].address == HT


async def test_set_week_profile_two_parts_then_next_day_in_order(hub):
    h, cul, rec = hub
    long_day = [_P(16.0 + i * 0.5, 60 * (i + 1)) for i in range(7)] + [_P(22.0, 1440)]
    task = asyncio.create_task(h.set_week_profile(HT, {6: FHEM_DAY, 1: long_day}))
    await until(lambda: len(sent(cul)) == 1)
    assert matches(sent(cul)[0], wp_frame(HT, 1, 0, "400C" + "4218" + "4424" + "4630" + "483C" + "4A48" + "4C54"))
    ack(cul, HT, sent(cul)[0])
    await until(lambda: len(sent(cul)) == 2)
    assert matches(sent(cul)[1], wp_frame(HT, 1, 1, "5920" * 6))
    assert h.devices[HT].week_profile == {}  # a day counts once all its parts are acknowledged
    ack(cul, HT, sent(cul)[1])
    await until(lambda: "Sonntag" in h.devices[HT].week_profile)
    await until(lambda: len(sent(cul)) == 3)
    assert matches(sent(cul)[2], wp_frame(HT, 6, 0, "444855084520" + "4520" * 4))
    ack(cul, HT, sent(cul)[2])
    await asyncio.wait_for(task, 1.0)
    assert list(h.devices[HT].week_profile) == ["Sonntag", "Freitag"]
    assert h.devices[HT].week_profile["Sonntag"][0] == {"temperature": 16.0, "until": "01:00"}


async def test_set_week_profile_nak_raises_and_keeps_the_stored_day(hub):
    h, cul, rec = hub
    h.devices[HT].week_profile = {"Montag": FHEM_DAY_STORED}
    task = asyncio.create_task(h.set_week_profile(HT, {2: [_P(20.0, 1440)], 3: FHEM_DAY}))
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, HT, sent(cul)[0], ok=False)
    with pytest.raises(FrameError, match="Monday refused"):
        await asyncio.wait_for(task, 1.0)
    await asyncio.sleep(0.1)
    assert len(sent(cul)) == 1  # Tuesday is not sent any more
    assert h.devices[HT].week_profile == {"Montag": FHEM_DAY_STORED}


async def test_set_week_profile_without_ack_raises_after_the_attempts(hub):
    h, cul, rec = hub
    task = asyncio.create_task(h.set_week_profile(WT, {0: FHEM_DAY}))
    with pytest.raises(FrameError, match="Saturday not acknowledged"):
        await asyncio.wait_for(task, 2.0)
    # Four unheard attempts count as a deaf stick: the port was reopened meanwhile.
    lines = [l for l in (cul.all_written + cul.written) if l.startswith("Zs")]
    assert len(lines) == 4 and all(l[8:10] == "10" for l in lines)
    assert h.devices[WT].week_profile == {}


async def test_set_week_profile_refuses_unknown_sleepers_and_bad_points(hub):
    h, cul, rec = hub
    with pytest.raises(FrameError, match="not known"):
        await h.set_week_profile(0x999999, {0: FHEM_DAY})
    with pytest.raises(FrameError, match="only thermostats"):
        await h.set_week_profile(FK, {0: FHEM_DAY})
    with pytest.raises(FrameError, match="24:00"):
        await h.set_week_profile(HT, {0: [_P(20.0, 600)]})
    with pytest.raises(FrameError, match="weekday"):
        await h.set_week_profile(HT, {7: FHEM_DAY})
    await asyncio.sleep(0.05)
    assert sent(cul) == []


# --- week profile as a job of the hub: progress, no deadline, survives its caller ---


async def test_week_profile_shows_outstanding_days_while_writing(hub):
    h, cul, rec = hub
    dev = h.devices[HT]
    task = asyncio.create_task(h.set_week_profile(HT, {2: FHEM_DAY, 3: FHEM_DAY}))
    await until(lambda: len(sent(cul)) == 1)
    assert dev.week_profile_writing == ["Montag", "Dienstag"]
    ack(cul, HT, sent(cul)[0])
    await until(lambda: len(sent(cul)) == 2)
    assert dev.week_profile_writing == ["Dienstag"]
    ack(cul, HT, sent(cul)[1])
    await asyncio.wait_for(task, 1.0)
    assert dev.week_profile_writing == [] and dev.week_profile_error is None


async def test_week_profile_goes_on_when_the_caller_gives_up(hub):
    h, cul, rec = hub
    task = asyncio.create_task(h.set_week_profile(HT, {2: FHEM_DAY, 3: FHEM_DAY}))
    await until(lambda: len(sent(cul)) == 1)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    ack(cul, HT, sent(cul)[0])
    await until(lambda: len(sent(cul)) == 2)
    ack(cul, HT, sent(cul)[1])
    await until(lambda: list(h.devices[HT].week_profile) == ["Montag", "Dienstag"])
    await until(lambda: h.devices[HT].week_profile_writing == [])


async def test_week_profile_second_write_while_one_runs_is_refused(hub):
    h, cul, rec = hub
    task = asyncio.create_task(h.set_week_profile(HT, {2: FHEM_DAY}))
    await until(lambda: len(sent(cul)) == 1)
    with pytest.raises(FrameError, match="being written"):
        await h.set_week_profile(HT, {3: FHEM_DAY})
    ack(cul, HT, sent(cul)[0])
    await asyncio.wait_for(task, 1.0)


async def test_week_profile_failure_is_kept_until_the_next_write(hub):
    h, cul, rec = hub
    dev = h.devices[HT]
    task = asyncio.create_task(h.set_week_profile(HT, {2: FHEM_DAY, 3: FHEM_DAY}))
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, HT, sent(cul)[0], ok=False)
    with pytest.raises(FrameError, match="refused"):
        await asyncio.wait_for(task, 1.0)
    assert dev.week_profile_writing == []
    assert dev.week_profile_error["key"] == "week_profile_rejected"
    assert dev.week_profile_error["missing"] == ["Montag", "Dienstag"]
    assert rec.updates[-1].address == HT
    task = asyncio.create_task(h.set_week_profile(HT, {2: FHEM_DAY}))
    await until(lambda: len(sent(cul)) == 2)
    assert dev.week_profile_error is None
    ack(cul, HT, sent(cul)[1])
    await asyncio.wait_for(task, 1.0)


async def test_week_profile_waits_through_lovf_without_a_deadline():
    cul = FakeCul()
    rec = Recorder()
    h = MaxHub(
        "/dev/serial/by-path/x", CENTRAL, devices(),
        on_update=rec.updates.append,
        on_button=lambda d, t: None,
        on_device_added=rec.added.append,
        on_problem=rec.problems.append,
        open_connection=cul.open,
        ack_timeout=0.05,
        lovf_delay=0.2,
    )
    await h.start()
    await until(lambda: h.connected)
    try:
        await _lovf_week_profile(h, cul)
    finally:
        await h.stop()


async def _lovf_week_profile(h, cul):
    task = asyncio.create_task(h.set_week_profile(HT, {2: FHEM_DAY}))
    await until(lambda: len(sent(cul)) == 1)
    cul.feed("LOVF")
    await until(lambda: h.radio_status()[0]["waiting_budget"])
    await until(lambda: len(sent(cul)) == 2, timeout=3.0)
    assert not h.radio_status()[0]["waiting_budget"]
    ack(cul, HT, sent(cul)[1])
    await asyncio.wait_for(task, 1.0)
    assert h.devices[HT].week_profile == {"Montag": FHEM_DAY_STORED}


async def test_stop_ends_a_running_week_profile_write(hub):
    h, cul, rec = hub
    task = asyncio.create_task(h.set_week_profile(HT, {2: FHEM_DAY}))
    await until(lambda: len(sent(cul)) == 1)
    await h.stop()
    with pytest.raises(FrameError, match="aborted"):
        await asyncio.wait_for(task, 1.0)
    assert h.devices[HT].week_profile_writing == []


# --- leftover half links: the device still holds a partner the integration does not know of ---


async def test_forced_unlink_removes_an_unknown_partner_from_one_device_only(hub):
    """A wall thermostat keeps reporting a radio error because it still carries a
    thermostat that was moved away long ago."""
    h, cul, rec = hub
    assert h.devices[WT].links == [] and h.devices[HT].links == []
    with pytest.raises(FrameError, match="not linked"):
        h.unlink(WT, HT)
    h.unlink(WT, HT, force=True)
    await until(lambda: len(sent(cul)) == 1)
    assert matches(sent(cul)[0], link_frame(WT, HT, 1, 0x21))
    assert h.devices[WT].link_op(HT_S)["op"] == "remove"
    assert h.devices[HT].pending_links == []  # the other side is left alone
    ack(cul, WT, sent(cul)[0])
    await until(lambda: h.devices[WT].pending_links == [])
    await asyncio.sleep(0.05)
    assert len(sent(cul)) == 1
    assert h.devices[WT].links == [] and h.devices[HT].links == []


async def test_forced_unlink_at_a_contact_waits_for_its_next_telegram(hub):
    h, cul, rec = hub
    h.unlink(FK, HT, force=True)
    assert h.devices[FK].link_op(HT_S)["state"] == "wartet auf Gerät"
    await asyncio.sleep(0.05)
    assert sent(cul) == [] and fast(cul) == []
    cul.feed(line(8, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
    await until(lambda: len(fast(cul)) == 1)
    assert matches(fast(cul)[0], link_frame(FK, HT, 1, 0x21))
    ack(cul, FK, fast(cul)[0])
    await until(lambda: h.devices[FK].pending_links == [])


async def test_forced_unlink_keeps_the_basic_checks(hub):
    h, cul, rec = hub
    with pytest.raises(FrameError, match="with itself"):
        h.unlink(HT, HT, force=True)
    with pytest.raises(FrameError, match="not known"):
        h.unlink(HT, 0x123456, force=True)
    with pytest.raises(FrameError, match="cannot be linked"):
        h.unlink(FK, PB, force=True)
    h.unlink(WT, HT, force=True)
    with pytest.raises(FrameError, match="already requested"):
        h.unlink(WT, HT, force=True)


# --- the hub acknowledges telegrams to the central itself (no culfw auto-ack) ---


async def test_no_module_acknowledges_by_itself(hub):
    h, cul, rec = hub
    assert cul.written[:4] == ["V", "X21", "Zr", "Za000000"]


async def test_contact_telegram_to_the_central_is_acknowledged_at_once(hub):
    """Flags 02, the telegram's counter, payload 00, without wake-up preamble: the form
    Homegear used, which the wall thermostat accepts."""
    h, cul, rec = hub
    cul.feed(line(0x35, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
    await until(lambda: len(acks(cul)) == 1)
    assert acks(cul)[0] == f"Zf0B350202C0FFEE{FK:06X}0000"
    await asyncio.sleep(0.05)
    assert len(acks(cul)) == 1
    assert h.airtime_last_hour == pytest.approx(0.096)


async def test_wall_thermostat_and_button_telegrams_are_acknowledged_states_are_not(hub):
    h, cul, rec = hub
    cul.feed(line(0x9C, 0x05, MsgType.SET_TEMPERATURE, WT, CENTRAL, 0, "6A"))
    await until(lambda: len(acks(cul)) == 1)
    assert acks(cul)[0] == f"Zf0B9C0202C0FFEE{WT:06X}0000"
    cul.feed(line(0x59, 0x02, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "1000"))
    await until(lambda: len(acks(cul)) == 2)
    # A thermostat's status report to the central is never acknowledged (as FHEM, Homegear).
    cul.feed(line(0x11, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19002A"))
    # Telegrams to someone else are none of our business.
    cul.feed(line(0x12, 0x00, MsgType.SET_TEMPERATURE, WT, HT, 0, "6A"))
    await asyncio.sleep(0.05)
    assert len(acks(cul)) == 2


async def test_a_repeated_telegram_is_acknowledged_again(hub):
    """A button repeats with the same counter when it missed the acknowledgement."""
    h, cul, rec = hub
    telegram = line(0x59, 0x02, MsgType.PUSH_BUTTON_STATE, PB, CENTRAL, 0, "1000")
    cul.feed(telegram)
    await until(lambda: len(acks(cul)) == 1)
    h._ack_guard = 0.01
    await asyncio.sleep(0.03)
    cul.feed(telegram)
    await until(lambda: len(acks(cul)) == 2)


async def test_unknown_sender_is_acknowledged_too(hub):
    h, cul, rec = hub
    cul.feed(line(0x01, 0x06, MsgType.SHUTTER_CONTACT_STATE, 0x123456, CENTRAL, 0, "10"))
    await until(lambda: len(acks(cul)) == 1)


async def test_acknowledgement_is_on_the_line_before_anything_else_happens():
    """A window contact listens for a few tens of milliseconds only. The answer must be
    written before the telegram is processed: state changes start automations in Home
    Assistant, and that delayed the acknowledgement by 45 ms (seen 10.11.2026)."""
    cul = FakeCul()
    seen = []
    h = MaxHub(
        "/dev/serial/by-path/x", CENTRAL, devices(),
        on_update=lambda dev: seen.append(len(acks(cul))) if dev is not None and dev.address == FK else None,
        on_button=lambda d, t: None,
        on_device_added=lambda d: None,
        on_problem=lambda *a: None,
        open_connection=cul.open,
        ack_timeout=0.05,
    )
    await h.start()
    await until(lambda: h.connected)
    try:
        cul.feed(line(0x35, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "12"))
        await until(lambda: seen)
        assert seen[0] == 1  # already written when the first update of the contact fires
    finally:
        await h.stop()


# --- a device that restarted (new batteries): time request and re-pair ping in one breath ---


async def test_restarted_device_gets_its_pong_first_then_the_time(hub):
    """A wall thermostat asks for the time and 150 ms later pings its central again. The
    time reply (with its retries, 12 s) was in the way of the pong, the device gave up
    waiting and stopped answering (10.11.2026). The ping means it is not listening for
    the time reply: drop that, answer the ping at once, send the time after the pong."""
    h, cul, rec = hub
    cul.feed(line(0, 0x0A, MsgType.TIME_INFORMATION, WT, CENTRAL, 0, ""))
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0][8:10] == "03"  # the time reply is on air
    cul.feed(line(0, 0x00, MsgType.PAIR_PING, WT, CENTRAL, 0, "100300" + b"NEQ9000011".hex()))
    await until(lambda: len(sent(cul)) == 2)
    assert sent(cul)[1][8:10] == "01"  # pong at once, not after the time reply's retries
    await asyncio.sleep(0.03)
    assert [l[8:10] for l in sent(cul)] == ["03", "01"]  # the abandoned time reply is not repeated
    ack(cul, WT, sent(cul)[1])
    await until(lambda: len(sent(cul)) == 3)
    assert sent(cul)[2][8:10] == "03"  # now the time
    ack(cul, WT, sent(cul)[2])
    await asyncio.sleep(0.1)
    assert len(sent(cul)) == 3


async def test_ping_without_a_time_request_still_brings_the_time_after_the_pong(hub):
    h, cul, rec = hub
    cul.feed(line(0, 0x00, MsgType.PAIR_PING, WT, CENTRAL, 0, "100300" + b"NEQ9000011".hex()))
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0][8:10] == "01"
    ack(cul, WT, sent(cul)[0])
    await until(lambda: len(sent(cul)) == 2)
    assert sent(cul)[1][8:10] == "03"


async def test_time_a_device_sends_to_the_central_is_acknowledged(hub):
    """After its clock was set by hand the wall thermostat passes its time on to the
    central and its partners, three times at 5 s intervals to the central, and reports a
    radio error when nobody answers (seen 10.11.2026). A time *request* (no payload) is
    answered with the time instead."""
    h, cul, rec = hub
    cul.feed(line(0x03, 0x05, MsgType.TIME_INFORMATION, WT, CENTRAL, 0, _time_payload(h._local_now())))
    await until(lambda: len(acks(cul)) == 1)
    assert acks(cul)[0] == f"Zf0B030202C0FFEE{WT:06X}0000"
    await asyncio.sleep(0.05)
    assert sent(cul) == []  # its time is right: nothing to send
    cul.feed(line(0x04, 0x0A, MsgType.TIME_INFORMATION, WT, CENTRAL, 0, ""))
    await until(lambda: len(sent(cul)) == 1)
    assert len(acks(cul)) == 1  # the request gets the time, not an acknowledgement
    # Time passed on to another device is not ours to answer.
    cul.feed(line(0x05, 0x00, MsgType.TIME_INFORMATION, WT, HT, 0, "1A0A1595C2"))
    await asyncio.sleep(0.05)
    assert len(acks(cul)) == 1


def _time_payload(when):
    from custom_components.eq3_max.protocol.messages import build_time_information

    return build_time_information(0, 0, 0, when).payload.hex().upper()


async def test_device_telling_a_wrong_time_gets_the_right_one(hub):
    """A clock set by hand is minutes off (and the thermostat takes a stale time reply
    after its date dialog): once it tells us its time, correct it."""
    from datetime import timedelta

    h, cul, rec = hub
    wrong = h._local_now() - timedelta(minutes=3)
    cul.feed(line(0x03, 0x05, MsgType.TIME_INFORMATION, WT, CENTRAL, 0, _time_payload(wrong)))
    await until(lambda: len(acks(cul)) == 1)
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0][8:10] == "03" and sent(cul)[0].endswith(_time_payload(h._local_now()))
    ack(cul, WT, sent(cul)[0])
    # Its repeats of the same telling do not start a second correction.
    cul.feed(line(0x04, 0x05, MsgType.TIME_INFORMATION, WT, CENTRAL, 0, _time_payload(wrong)))
    await until(lambda: len(acks(cul)) == 2)
    await asyncio.sleep(0.05)
    assert len(sent(cul)) == 1


async def test_device_telling_the_right_time_is_only_acknowledged(hub):
    from datetime import timedelta

    h, cul, rec = hub
    close = h._local_now() - timedelta(seconds=20)
    cul.feed(line(0x03, 0x05, MsgType.TIME_INFORMATION, WT, CENTRAL, 0, _time_payload(close)))
    await until(lambda: len(acks(cul)) == 1)
    await asyncio.sleep(0.05)
    assert sent(cul) == []


# --- who acknowledges: the hub with a USB main module, the firmware with a network one ---


def _network(open_fn):
    async def _open(target):
        return await open_fn(target)

    _open.network = True
    return _open


async def _hub_with(open_connection, cul):
    h = MaxHub(
        "192.0.2.60:2323", CENTRAL, devices(),
        on_update=lambda d: None, on_button=lambda d, t: None, on_device_added=lambda d: None,
        on_problem=lambda *a: None, open_connection=open_connection, ack_timeout=0.05,
        transport_kwargs={"health_interval": 0},
    )
    await h.start()
    await until(lambda: h.connected)
    return h


async def test_network_main_module_keeps_the_firmware_acknowledgement():
    """A line from a flashed Cube reaches Home Assistant 80-160 ms after the stick's
    (measured 10.11.2026); a window contact has stopped listening by then (it missed an
    answer after 42 ms). There the firmware answers itself, 20 ms after the telegram, as
    up to 0.6.x; the hub only answers what the firmware does not know."""
    cul = FakeCul("V 1.26.08 a-culfw CUBE")
    h = await _hub_with(_network(cul.open), cul)
    try:
        assert cul.written[:4] == ["V", "X21", "Zr", "ZaC0FFEE"]
        cul.feed(line(0x35, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
        cul.feed(line(0x9C, 0x05, MsgType.SET_TEMPERATURE, WT, CENTRAL, 0, "6A"))
        await asyncio.sleep(0.05)
        assert acks(cul) == []
        cul.feed(line(0x03, 0x05, MsgType.TIME_INFORMATION, WT, CENTRAL, 0, _time_payload(h._local_now())))
        await until(lambda: len(acks(cul)) == 1)
    finally:
        await h.stop()


# --- set a device's clock on request ---


async def test_set_time_sends_the_time_and_returns_on_the_acknowledgement(hub):
    """The data go out after the 1 s wake-up preamble: the telegram carries the time
    the device will read it at."""
    from datetime import timedelta

    h, cul, rec = hub
    task = asyncio.create_task(h.set_time(WT))
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0][8:10] == "03"
    assert sent(cul)[0].endswith(_time_payload(h._local_now() + timedelta(seconds=1)))
    ack(cul, WT, sent(cul)[0])
    await asyncio.wait_for(task, 1.0)


async def test_set_time_repeats_with_the_time_of_the_repeat(hub):
    from datetime import timedelta

    h, cul, rec = hub
    task = asyncio.create_task(h.set_time(HT))
    await until(lambda: len(sent(cul)) == 1)
    first = sent(cul)[0]
    h._local_now.t = h._local_now.t + timedelta(seconds=3)
    await until(lambda: len(sent(cul)) == 2)
    second = sent(cul)[1]
    assert second[4:6] == first[4:6]  # same counter: the same command
    assert second.endswith(_time_payload(h._local_now() + timedelta(seconds=1))) and second != first
    ack(cul, HT, second)
    await asyncio.wait_for(task, 1.0)


async def test_set_time_reports_a_silent_device_and_refuses_devices_without_a_clock(hub):
    h, cul, rec = hub
    with pytest.raises(FrameError, match="no clock"):
        await h.set_time(FK)
    with pytest.raises(FrameError, match="not known"):
        await h.set_time(0x123456)
    with pytest.raises(FrameError, match="not acknowledged"):
        await asyncio.wait_for(h.set_time(WT), 2.0)


# --- boost duration: the wall thermostat has one too, and a room shares it ---


def _room():
    """Wall thermostat with two radiators, plus one radiator in another room."""
    wt = MaxDevice(WT, "NEQ9000011", DeviceType.WALL_THERMOSTAT, name="wt-wohnzimmer")
    a = MaxDevice(HT, "MEQ9000007", DeviceType.HEATING_THERMOSTAT, name="ht-wohnzimmer1")
    b = MaxDevice(0xA1B002, "MEQ9000021", DeviceType.HEATING_THERMOSTAT, name="ht-esszimmer2")
    other = MaxDevice(0xA1B00D, "NEQ9000022", DeviceType.HEATING_THERMOSTAT, name="ht-tom")
    wt.links = [a.serial, b.serial]
    a.links = [wt.serial]
    b.links = [wt.serial]
    # ht-esszimmer2 was set up by hand: its other valve values must survive.
    b.config.update({"boost_ventil": 60, "ventil_max": 90})
    b.config_source.update({"boost_ventil": "gesetzt", "ventil_max": "gesetzt"})
    return [wt, a, b, other]


async def _room_hub(cul, known=True, on_config_unknown=lambda dev, kind, keys: None):
    h = MaxHub(
        "/dev/serial/by-path/x", CENTRAL, _room(),
        on_update=lambda d: None, on_button=lambda d, t: None, on_device_added=lambda d: None,
        on_problem=lambda *a: None, open_connection=cul.open, ack_timeout=0.05,
        on_config_unknown=on_config_unknown,
    )
    if known:
        # Settings learned (Homegear/Cube): mates may follow the room.
        for dev in h.devices.values():
            for key in dev.config_source:
                dev.config_source[key] = "homegear"
    await h.start()
    await until(lambda: h.connected)
    return h


def _valve_line(dst):
    return lambda l: l[8:10] == "12" and l[16:22] == f"{dst:06X}"


async def test_wall_thermostat_takes_a_boost_duration(hub):
    """Its display counts the boost down by its own setting (600 after this telegram,
    seen 10.11.2026); the other valve values go along as factory settings."""
    h, cul, rec = hub
    assert "boost_dauer" in h.devices[WT].config_keys and "boost_ventil" not in h.devices[WT].config_keys
    h.set_config(WT, "boost_dauer", 10)
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0].endswith(f"{WT:06X}00500CFF00")
    ack(cul, WT, sent(cul)[0])
    await until(lambda: h.devices[WT].config["boost_dauer"] == 10)
    with pytest.raises(FrameError):
        h.set_config(WT, "boost_ventil", 60)


async def test_boost_duration_set_at_the_wall_thermostat_goes_to_its_radiators():
    cul = FakeCul()
    h = await _room_hub(cul)
    try:
        h.set_config(WT, "boost_dauer", 10)
        await until(lambda: len(sent(cul)) == 1)
        ack(cul, WT, sent(cul)[0])
        await until(lambda: len(sent(cul)) == 2)
        ack(cul, HT, sent(cul)[1])
        await until(lambda: len(sent(cul)) == 3)
        ack(cul, 0xA1B002, sent(cul)[2])
        await asyncio.sleep(0.05)
        lines = sent(cul)
        assert len(lines) == 3
        assert [l[16:22] for l in lines] == [f"{WT:06X}", f"{HT:06X}", "A1B002"]
        # 10 min with each device's own boost valve: 80 % factory, 60 % set by hand; max 90 %.
        assert lines[1].endswith("00500CFF00")
        assert lines[2].endswith("004C0CE500")
        assert h.devices[0xA1B00D].pending_config == {}  # another room
        assert all(h.devices[a].config["boost_dauer"] == 10 for a in (WT, HT, 0xA1B002))
    finally:
        await h.stop()


async def test_boost_duration_set_at_a_radiator_goes_to_the_whole_room():
    cul = FakeCul()
    h = await _room_hub(cul)
    try:
        h.set_config_set(0xA1B002, "valve", {"boost_dauer": 15, "boost_ventil": 70})
        await until(lambda: len(sent(cul)) == 1)
        assert sent(cul)[0][16:22] == "A1B002"
        ack(cul, 0xA1B002, sent(cul)[0])
        await until(lambda: len(sent(cul)) == 2)
        ack(cul, int(sent(cul)[1][16:22], 16), sent(cul)[1])
        await until(lambda: len(sent(cul)) == 3)
        assert sorted(l[16:22] for l in sent(cul)[1:]) == sorted([f"{WT:06X}", f"{HT:06X}"])
        # Duration and valve opening of the boost are the room's (the wall thermostat's
        # "bOS" menu sets both); the valve limits stay each radiator's own.
        assert h.devices[HT].pending_config["valve"]["boost_ventil"] == 70
        assert h.devices[HT].pending_config["valve"]["boost_dauer"] == 15
        assert h.devices[HT].pending_config["valve"]["ventil_max"] == 100
        assert "boost_ventil" not in h.devices[WT].config_keys
        assert h.devices[0xA1B00D].pending_config == {}
    finally:
        await h.stop()


async def test_boost_duration_that_is_already_shared_sends_nothing_more():
    cul = FakeCul()
    h = await _room_hub(cul)
    try:
        h.set_config(HT, "ventil_max", 80)  # another value: nobody else is concerned
        await until(lambda: len(sent(cul)) == 1)
        ack(cul, HT, sent(cul)[0])
        await asyncio.sleep(0.05)
        assert len(sent(cul)) == 1
    finally:
        await h.stop()


# --- what a room shares: temperatures, window settings and the week program ---


def _temp_line(l):
    return l[8:10] == "11"


async def test_comfort_and_eco_set_at_one_thermostat_go_to_the_room_in_one_telegram_each():
    cul = FakeCul()
    h = await _room_hub(cul)
    try:
        h.devices[HT].config["offset"] = -1.0  # this radiator's own sensor correction
        h.set_config_set(WT, "temp", {"komfort": 22.0, "eco": 18.0, "offset": 0.5})
        seen = []
        for _ in range(3):
            await until(lambda: len(sent(cul)) == len(seen) + 1)
            line_ = sent(cul)[-1]
            seen.append(line_)
            ack(cul, int(line_[16:22], 16), line_)
        await asyncio.sleep(0.05)
        assert len(sent(cul)) == 3 and all(_temp_line(l) for l in sent(cul))
        assert [l[16:22] for l in seen] == [f"{WT:06X}", f"{HT:06X}", "A1B002"]
        for address in (WT, HT, 0xA1B002):
            assert h.devices[address].config["komfort"] == 22.0 and h.devices[address].config["eco"] == 18.0
        # The offset belongs to the single device: not shared.
        assert h.devices[WT].config["offset"] == 0.5 and h.devices[HT].config["offset"] == -1.0
        assert h.devices[0xA1B002].config["offset"] == 0.0
        assert h.devices[0xA1B00D].config["komfort"] == 21.0  # another room
    finally:
        await h.stop()


async def test_window_and_limit_settings_are_shared_valve_limits_are_not():
    from custom_components.eq3_max.protocol.devices import ROOM_CONFIG_KEYS

    # What the wall thermostat's own menu sets for its room (comfort/eco, AEr, bOS, dEC).
    assert set(ROOM_CONFIG_KEYS) == {
        "komfort", "eco", "maximal", "minimal", "fenster_temperatur", "fenster_dauer",
        "boost_dauer", "boost_ventil", "entkalkung_tag", "entkalkung_stunde",
    }
    for own in ("offset", "ventil_max", "ventil_offset"):
        assert own not in ROOM_CONFIG_KEYS


async def test_a_value_the_mate_cannot_take_is_left_out_with_a_warning(caplog):
    cul = FakeCul()
    h = await _room_hub(cul)
    try:
        def refuse(key, value):
            raise FrameError(f"{key} {value} does not fit this device")

        h.devices[HT].stage_config = refuse
        h.set_config(WT, "eco", 8.0)
        await until(lambda: len(sent(cul)) == 1)
        ack(cul, WT, sent(cul)[0])
        await until(lambda: len(sent(cul)) == 2)
        assert sent(cul)[1][16:22] == "A1B002"
        assert "ht-wohnzimmer1" in caplog.text and "eco" in caplog.text
        assert h.devices[HT].pending_config == {}
    finally:
        await h.stop()


async def test_room_mate_with_unknown_settings_does_not_follow(caplog):
    """A mate whose set holds values never learned gets no guesses: it keeps its set,
    the hub reports it (repair), the rest of the room follows."""
    cul = FakeCul()
    reported = []
    h = await _room_hub(cul, on_config_unknown=lambda dev, kind, keys: reported.append((dev.address, kind, keys)))
    try:
        for key in ("minimal", "fenster_dauer"):
            h.devices[HT].config_source[key] = "werksvorgabe"
        h.set_config(WT, "eco", 16.0)
        await until(lambda: len(sent(cul)) == 1)
        ack(cul, WT, sent(cul)[0])
        await until(lambda: len(sent(cul)) == 2)
        ack(cul, 0xA1B002, sent(cul)[1])
        await asyncio.sleep(0.05)
        assert [l[16:22] for l in sent(cul)] == [f"{WT:06X}", "A1B002"]
        assert h.devices[HT].pending_config == {} and h.devices[HT].config["eco"] != 16.0
        assert reported == [(HT, "temp", ["minimal", "fenster_dauer"])]
        assert "ht-wohnzimmer1" in caplog.text and "unknown" in caplog.text
    finally:
        await h.stop()


async def test_week_profile_written_to_one_thermostat_goes_to_the_room():
    cul = FakeCul()
    h = await _room_hub(cul)
    try:
        task = asyncio.create_task(h.set_week_profile(HT, {2: FHEM_DAY}))
        targets = []
        for _ in range(3):
            await until(lambda: len(sent(cul)) == len(targets) + 1)
            line_ = sent(cul)[-1]
            targets.append(line_[16:22])
            ack(cul, int(line_[16:22], 16), line_)
        await asyncio.wait_for(task, 1.0)
        await until(lambda: all(h.devices[a].week_profile == {"Montag": FHEM_DAY_STORED} for a in (WT, HT, 0xA1B002)))
        assert sorted(targets) == sorted([f"{WT:06X}", f"{HT:06X}", "A1B002"])
        assert h.devices[0xA1B00D].week_profile == {}
        await asyncio.sleep(0.05)
        assert len(sent(cul)) == 3
    finally:
        await h.stop()


async def test_writing_the_same_days_to_a_room_mate_joins_the_running_write():
    """Copying a program to several thermostats of one room: the second target is
    already being written as a mate of the first."""
    cul = FakeCul()
    h = await _room_hub(cul)
    try:
        first = asyncio.create_task(h.set_week_profile(HT, {2: FHEM_DAY}))
        await until(lambda: len(sent(cul)) == 1)
        second = asyncio.create_task(h.set_week_profile(0xA1B002, {2: FHEM_DAY}))
        await asyncio.sleep(0.01)
        assert not second.done()  # no "wird gerade geschrieben": it waits for the mate's job
        other = asyncio.create_task(h.set_week_profile(0xA1B002, {3: FHEM_DAY}))
        with pytest.raises(FrameError, match="being written"):
            await asyncio.wait_for(other, 1.0)
        for n in range(3):
            await until(lambda: len(sent(cul)) == n + 1)
            line_ = sent(cul)[n]
            ack(cul, int(line_[16:22], 16), line_)
        await asyncio.wait_for(asyncio.gather(first, second), 1.0)
        assert len(sent(cul)) == 3
    finally:
        await h.stop()


# --- a known device comes back after a factory reset: put everything back on it ---


def _types_to(cul, dst):
    return [l[8:10] for l in sent(cul) if l[16:22] == f"{dst:06X}"]


async def _ack_all(cul, count, timeout=3.0):
    """Acknowledge whatever goes out until `count` telegrams were sent."""
    done = 0
    loop = asyncio.get_running_loop()
    end = loop.time() + timeout
    while done < count:
        if loop.time() > end:
            raise AssertionError(f"only {done} of {count} telegrams sent: {[l[8:10] for l in sent(cul)]}")
        if len(sent(cul)) > done:
            line_ = sent(cul)[done]
            ack(cul, int(line_[16:22], 16), line_)
            done += 1
        await asyncio.sleep(0.002)


async def test_reset_device_gets_links_config_program_setpoint_and_time_back():
    """A factory reset wipes the thermostat: links, settings, week program, the central.
    It keeps its address and serial. Pairing it again must leave it as it was."""
    cul = FakeCul()
    h = await _room_hub(cul)
    try:
        ht = h.devices[HT]
        ht.config.update({"komfort": 22.0, "boost_dauer": 10})
        ht.config_source.update({"komfort": "gesetzt", "boost_dauer": "gesetzt"})
        ht.week_profile = {"Montag": FHEM_DAY_STORED}
        ht.mode, ht.target = Mode.MANUAL, 18.0
        # Factory fresh, in pairing mode: the ping goes to nobody in particular.
        cul.feed(line(0, 0x00, MsgType.PAIR_PING, HT, 0, 0, "100100" + b"MEQ9000007".hex()))
        await _ack_all(cul, 7)
        await asyncio.sleep(0.05)
        types = _types_to(cul, HT)
        assert types[0] == "01"  # the pong first
        # link to the wall thermostat, both config sets, setpoint, the stored day, the time
        assert sorted(types[1:]) == sorted(["20", "11", "12", "40", "10", "03"])
        link = next(l for l in sent(cul) if l[8:10] == "20")
        assert link.endswith(f"{WT:06X}03")  # the wall thermostat as partner again
        assert _types_to(cul, WT) == []  # the wall thermostat still has it: nothing sent there
        assert ht.links == ["NEQ9000011"] and ht.pending_links == []
        assert ht.config["komfort"] == 22.0 and ht.pending_config == {}
        assert ht.week_profile == {"Montag": FHEM_DAY_STORED} and ht.week_profile_writing == []
    finally:
        await h.stop()


async def test_ping_to_the_central_is_no_reset_nothing_is_rewritten():
    """A device that restarted (batteries) still knows its central and pings it by
    address: it kept everything."""
    cul = FakeCul()
    h = await _room_hub(cul)
    try:
        h.devices[HT].week_profile = {"Montag": FHEM_DAY_STORED}
        cul.feed(line(0, 0x00, MsgType.PAIR_PING, HT, CENTRAL, 0, "100100" + b"MEQ9000007".hex()))
        await _ack_all(cul, 2)
        await asyncio.sleep(0.05)
        assert _types_to(cul, HT) == ["01", "03"]  # pong and time, as before
    finally:
        await h.stop()


async def test_reset_wall_thermostat_gets_its_radiators_back():
    cul = FakeCul()
    h = await _room_hub(cul)
    try:
        cul.feed(line(0, 0x00, MsgType.PAIR_PING, WT, 0, 0, "100300" + b"NEQ9000011".hex()))
        await _ack_all(cul, 6)
        await asyncio.sleep(0.05)
        types = _types_to(cul, WT)
        assert types[0] == "01"
        assert sorted(types[1:]) == sorted(["20", "20", "11", "12", "03"])  # two radiators, settings, time
        partners = sorted(l[24:30] for l in sent(cul) if l[8:10] == "20")
        assert partners == sorted([f"{HT:06X}", "A1B002"])
    finally:
        await h.stop()


async def test_reset_device_does_not_get_the_window_open_temperature_back():
    cul = FakeCul()
    h = await _room_hub(cul)
    try:
        ht = h.devices[HT]
        ht.mode, ht.target = Mode.MANUAL, ht.window_open_temperature
        cul.feed(line(0, 0x00, MsgType.PAIR_PING, HT, 0, 0, "100100" + b"MEQ9000007".hex()))
        await _ack_all(cul, 5)
        await asyncio.sleep(0.05)
        assert "40" not in _types_to(cul, HT)
    finally:
        await h.stop()


# --- a forced removal the device refuses: there was nothing to remove ---


async def test_refused_removal_of_an_unknown_partner_leaves_nothing_pending(hub):
    """Thermostats answer the removal of a partner they do not carry with a refusal.
    Kept as "rejected", it made the device look as if something were still outstanding."""
    h, cul, rec = hub
    h.unlink(HT, WT, force=True)
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, HT, sent(cul)[0], ok=False)
    await until(lambda: h.devices[HT].pending_links == [])
    assert link_status(h.devices, h.devices[HT]).pending == []


async def test_refused_removal_of_a_known_partner_stays_visible(hub):
    h, cul, rec = hub
    h.devices[HT].links = [WT_S]
    h.devices[WT].links = [HT_S]
    h.unlink(HT, WT)
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, HT, sent(cul)[0], ok=False)
    await until(lambda: h.devices[HT].link_op(WT_S)["state"] == "fehlgeschlagen (abgelehnt)")


async def test_leftover_refused_removals_are_dropped_at_start():
    cul = FakeCul()
    devs = devices()
    ht = next(d for d in devs if d.address == HT)
    ht.set_link_op(WT_S, WT, DeviceType.WALL_THERMOSTAT, "remove", "fehlgeschlagen (abgelehnt)")
    h = MaxHub(
        "/dev/serial/by-path/x", CENTRAL, devs,
        on_update=lambda d: None, on_button=lambda d, t: None, on_device_added=lambda d: None,
        on_problem=lambda *a: None, open_connection=cul.open, ack_timeout=0.05,
    )
    await h.start()
    try:
        assert h.devices[HT].pending_links == []
    finally:
        await h.stop()


async def test_contact_pinging_its_central_gets_its_links_right_after_the_pong(hub):
    """A window contact without partners only ever talks to the central and sleeps again
    on the acknowledgement: the flush after its telegram never reaches it (#6). After
    new batteries it pings its central and listens for its configuration: the waiting
    link goes out then, fast and before the time."""
    h, cul, rec = hub
    h.unlink(FK, HT, force=True)
    await asyncio.sleep(0.05)
    assert sent(cul) == [] and fast(cul) == []
    cul.feed(line(0, 0x00, MsgType.PAIR_PING, FK, CENTRAL, 0, "100400" + b"NEQ9000010".hex()))
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0][8:10] == "01"  # the pong
    ack(cul, FK, sent(cul)[0])
    await until(lambda: len(fast(cul)) == 1)
    assert matches(fast(cul)[0], link_frame(FK, HT, 1, 0x21))
    assert len(sent(cul)) == 1  # the time waits behind the link
    ack(cul, FK, fast(cul)[0])
    await until(lambda: h.devices[FK].pending_links == [])


async def test_contact_link_given_up_after_its_rounds_is_sent_again_after_a_ping(hub):
    h, cul, rec = hub
    h.unlink(FK, HT, force=True)
    h.devices[FK].set_link_state(HT_S, "remove", "fehlgeschlagen")
    cul.feed(line(0, 0x00, MsgType.PAIR_PING, FK, CENTRAL, 0, "100400" + b"NEQ9000010".hex()))
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, FK, sent(cul)[0])
    await until(lambda: len(fast(cul)) == 1)
    assert matches(fast(cul)[0], link_frame(FK, HT, 1, 0x21))


async def test_thermostat_ping_sends_no_links_out_of_turn(hub):
    h, cul, rec = hub
    h.link(HT, WT)
    await until(lambda: len(sent(cul)) == 1)
    before = len(cul.written)
    cul.feed(line(0, 0x00, MsgType.PAIR_PING, HT, CENTRAL, 0, "100100" + b"MEQ9000007".hex()))
    await asyncio.sleep(0.05)
    assert fast(cul) == []
    assert len(cul.written) > before


async def test_link_after_pong_is_retried_quickly_while_the_contact_listens(hub):
    """15.11.2026: the contact missed the first attempt after the pong and slept again
    before the next one 3 s later. While it listens, retries come at the fast pace."""
    h, cul, rec = hub
    h.unlink(FK, HT, force=True)
    cul.feed(line(0, 0x00, MsgType.PAIR_PING, FK, CENTRAL, 0, "100400" + b"NEQ9000010".hex()))
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, FK, sent(cul)[0])
    await until(lambda: len(fast(cul)) == 1)
    await until(lambda: len(fast(cul)) == 2, timeout=1.0)  # no ack: again within the window
    ack(cul, FK, fast(cul)[1])
    await until(lambda: h.devices[FK].pending_links == [])


async def test_contact_gets_no_time_after_its_pong(hub):
    h, cul, rec = hub
    cul.feed(line(0, 0x00, MsgType.PAIR_PING, FK, CENTRAL, 0, "100400" + b"NEQ9000010".hex()))
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, FK, sent(cul)[0])
    await asyncio.sleep(0.1)
    assert [l[8:10] for l in cul.written if l[8:10] == "03"] == []


async def test_misses_within_one_burst_count_as_one_round(hub):
    """15.11.2026: one window event (retries, telegram to the partner) gave several
    unheard attempts within a second, and the link was given up after two events."""
    h, cul, rec = hub
    h.devices[HT].links = [FK_S]
    h.link(FK, HT)
    for counter in range(10, 16):
        n = len(fast(cul))
        cul.feed(line(counter, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "12"))
        await until(lambda: len(fast(cul)) == n + 1)
        await until(lambda: h.devices[FK].link_op(HT_S)["state"] == "wartet auf Ger\u00e4t", timeout=1.5)
    assert h.devices[FK].link_op(HT_S)["misses"] == 1


async def test_only_one_link_goes_out_per_pong(hub):
    """15.11.2026 (#6): after the first link the contact stopped listening, the second was
    sent nine times into the void. One link per teach-in press; the next press (or, now
    that it has a partner, the next window event) brings the next one."""
    h, cul, rec = hub
    h.unlink(FK, HT, force=True)
    h.unlink(FK, WT, force=True)
    cul.feed(line(0, 0x00, MsgType.PAIR_PING, FK, CENTRAL, 0, "100400" + b"NEQ9000010".hex()))
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, FK, sent(cul)[0])
    await until(lambda: len(fast(cul)) >= 1)
    await asyncio.sleep(0.05)
    assert {l[24:30] for l in fast(cul)} == {f"{HT:06X}"}
    assert h.devices[FK].link_op(WT_S)["state"] == "wartet auf Gerät"


async def test_contact_talking_to_a_partner_proves_a_link_we_gave_up_on():
    """#6, trace of 17.11.2026: the contact took the link, its acknowledgement never
    reached us and the operation ended as failed. It reports the window to that partner
    all the same, which only a device carrying the link does: the telegram counts as the
    acknowledgement, nothing is sent."""
    cul = FakeCul()
    h = _fast_hub(cul)
    await _started(h, cul)
    try:
        h.devices[FK].set_link_state(HT_S, "add", "fehlgeschlagen")
        cul.feed(line(2, 0x04, MsgType.SHUTTER_CONTACT_STATE, FK, HT, 0, "12"))
        await until(lambda: h.devices[FK].links == [HT_S])
        assert h.devices[FK].pending_links == []
        assert link_status(h.devices, h.devices[FK]).partners == [HT_S]
        await asyncio.sleep(0.15)
        assert fast(cul) == []
    finally:
        await h.stop()


async def test_contact_talking_to_a_partner_ends_the_attempt_on_air():
    cul = FakeCul()
    h = _fast_hub(cul, fast_ack_timeout=0.4)
    await _started(h, cul)
    try:
        cul.feed(to_us(7))
        await until(lambda: len(fast(cul)) == 1)
        cul.feed(line(7, 0x04, MsgType.SHUTTER_CONTACT_STATE, FK, HT, 0, "12"))
        await until(lambda: h.devices[FK].links == [HT_S])
        await asyncio.sleep(0.6)
        assert len(fast(cul)) == 1 and h.devices[FK].pending_links == []
    finally:
        await h.stop()


async def test_contact_talking_to_a_partner_we_want_removed_proves_nothing():
    cul = FakeCul()
    h = _fast_hub(cul)
    await h.start()
    await until(lambda: h.connected)
    try:
        h.devices[FK].links = [HT_S]
        h.unlink(FK, HT, force=True)
        cul.feed(line(2, 0x04, MsgType.SHUTTER_CONTACT_STATE, FK, HT, 0, "12"))
        await until(lambda: len(fast(cul)) == 1)
        assert matches(fast(cul)[0], link_frame(FK, HT, 1, 0x21))
        assert h.devices[FK].links == [HT_S]
    finally:
        await h.stop()


# --- Pairing request of a device still paired to another central ---

FOREIGN_DEV = 0x1A2B3C
FOREIGN_CENTRAL = 0x654321
FOREIGN_SERIAL = "MEQ9000099"


def foreign_ping(dst=FOREIGN_CENTRAL):
    payload = "1101A1" + FOREIGN_SERIAL.encode().hex().upper()
    return line(0, 0x04, MsgType.PAIR_PING, FOREIGN_DEV, dst, 0, payload)


def pongs(cul):
    return [l for l in cul.written if l[:2] in ("Zs", "Zf") and l[8:10] == "01"]


async def test_pairing_ping_to_another_central_warns_once_and_stays_unanswered(hub, caplog):
    h, cul, rec = hub
    h.open_pairing(60)
    with caplog.at_level(logging.WARNING):
        for _ in range(3):
            cul.feed(foreign_ping())
        await until(lambda: FOREIGN_SERIAL in h.pairing_foreign)
        await asyncio.sleep(0.2)
    warnings = [r.getMessage() for r in caplog.records if "still paired to the central" in r.getMessage()]
    assert warnings == [
        "MAX! MEQ9000099 (1A2B3C) wants to pair but is still paired to the central 654321 "
        f"(this central: {CENTRAL:06X}); reset the device to factory settings and pair it again"
    ]
    assert h.pairing_foreign == {FOREIGN_SERIAL: {"address": FOREIGN_DEV, "central": FOREIGN_CENTRAL}}
    assert None in rec.updates  # the panel learns about it
    assert pongs(cul) == []
    assert FOREIGN_DEV not in h.devices


async def test_pairing_ping_to_another_central_is_silent_with_window_closed(hub, caplog):
    h, cul, rec = hub
    with caplog.at_level(logging.WARNING):
        cul.feed(foreign_ping())
        await asyncio.sleep(0.3)
    assert not [r for r in caplog.records if "still paired" in r.getMessage()]
    assert h.pairing_foreign == {}


async def test_new_pairing_window_clears_foreign_and_reset_device_pairs(hub):
    h, cul, rec = hub
    h.open_pairing(60)
    cul.feed(foreign_ping())
    await until(lambda: FOREIGN_SERIAL in h.pairing_foreign)
    h.open_pairing(60)
    assert h.pairing_foreign == {}
    # After its factory reset the device pings nobody in particular and is answered.
    cul.feed(foreign_ping(dst=0))
    await until(lambda: len(pongs(cul)) == 1)
    assert FOREIGN_DEV in h.devices


# --- Cancelling open link requests ---

from custom_components.eq3_max.protocol.devices import LINK_ADD, LINK_REJECTED, LINK_REMOVE  # noqa: E402

GONE_SERIAL = "MEQ9000098"
GONE = 0x1A2B3D


def link_frames(cul):
    """Add/RemoveLinkPartner (0x20/0x21) in either send mode."""
    return [l for l in cul.written if l[:2] in ("Zs", "Zf") and l[8:10] in ("20", "21")]


async def test_cancel_link_drops_both_directions_and_sends_nothing(hub):
    h, cul, rec = hub
    h.link(HT, FK)
    await until(lambda: len(link_frames(cul)) == 1)  # the thermostat's part goes out at once
    ack(cul, HT, link_frames(cul)[0])
    await until(lambda: h.devices[HT].link_op(FK_S) is None)
    assert h.devices[FK].link_op(HT_S)["op"] == LINK_ADD
    assert h.cancel_link(FK, HT_S) == [HT_S]
    assert h.devices[FK].pending_links == []
    cul.feed(line(8, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
    await asyncio.sleep(0.3)
    assert len(link_frames(cul)) == 1  # the contact got nothing


async def test_without_cancel_the_contact_gets_its_part(hub):
    """Counterpart of the test above: the request does go out on the contact's telegram."""
    h, cul, rec = hub
    h.link(HT, FK)
    await until(lambda: len(link_frames(cul)) == 1)
    cul.feed(line(8, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
    await until(lambda: len(link_frames(cul)) == 2)


async def test_cancel_link_from_the_other_side_and_all_at_once(hub):
    h, cul, rec = hub
    h.link(HT, FK)
    # The panel shows the thermostat's view of the contact's request: cancelling there works too.
    assert h.cancel_link(HT, FK_S) == [FK_S]
    assert h.devices[HT].link_op(FK_S) is None and h.devices[FK].link_op(HT_S) is None
    fk = h.devices[FK]
    fk.set_link_op(GONE_SERIAL, GONE, DeviceType.HEATING_THERMOSTAT, LINK_REMOVE, LINK_REJECTED)
    fk.set_link_op(HT_S, HT, DeviceType.HEATING_THERMOSTAT, LINK_ADD, "wartet auf Gerät")
    assert sorted(h.cancel_link(FK)) == sorted([GONE_SERIAL, HT_S])
    assert fk.pending_links == []
    assert link_status(h.devices, fk).pending == []


async def test_cancel_link_without_request_is_refused(hub):
    h, cul, rec = hub
    with pytest.raises(FrameError) as err:
        h.cancel_link(FK, HT_S)
    assert err.value.key == "link_op_unknown" and err.value.placeholders == {"serial": HT_S}


async def test_start_drops_links_and_requests_to_deleted_devices():
    cul = FakeCul()
    devs = devices()
    fk = next(d for d in devs if d.address == FK)
    fk.links = [GONE_SERIAL, HT_S]
    fk.set_link_op(GONE_SERIAL, GONE, DeviceType.HEATING_THERMOSTAT, LINK_REMOVE, LINK_REJECTED)
    rec = Recorder()
    h = MaxHub(
        "/dev/serial/by-path/x", CENTRAL, devs, on_update=rec.updates.append, on_button=lambda d, t: None,
        on_device_added=rec.added.append, on_problem=rec.problems.append, open_connection=cul.open,
        ack_timeout=0.05, now=lambda: 1_700_000_000.0, local_now=LocalClock(),
    )
    await h.start()
    try:
        assert fk.links == [HT_S]
        assert fk.pending_links == []
    finally:
        await h.stop()


async def test_start_keeps_a_waiting_removal_towards_a_deleted_device():
    """Reset a thermostat, then delete it: the contact still has to be told, and the
    request carries the address it needs."""
    cul = FakeCul()
    devs = devices()
    fk = next(d for d in devs if d.address == FK)
    fk.links = [GONE_SERIAL]
    fk.set_link_op(GONE_SERIAL, GONE, DeviceType.HEATING_THERMOSTAT, LINK_REMOVE, "wartet auf Gerät")
    fk.set_link_op("MEQ9000097", 0x1A2B3E, DeviceType.HEATING_THERMOSTAT, LINK_ADD, "wartet auf Gerät")
    rec = Recorder()
    h = MaxHub(
        "/dev/serial/by-path/x", CENTRAL, devs, on_update=rec.updates.append, on_button=lambda d, t: None,
        on_device_added=rec.added.append, on_problem=rec.problems.append, open_connection=cul.open,
        ack_timeout=0.05, now=lambda: 1_700_000_000.0, local_now=LocalClock(),
    )
    await h.start()
    try:
        assert fk.links == [GONE_SERIAL]
        assert [(op["partner"], op["op"]) for op in fk.pending_links] == [(GONE_SERIAL, LINK_REMOVE)]
    finally:
        await h.stop()


# --- setpoint in automatic mode: holds until the next switch point (as at the handwheel) ---


async def test_set_temperature_auto_with_target_goes_out_as_auto(hub):
    h, cul, rec = hub
    h.set_temperature(HT, 22.0, Mode.AUTO)
    d = h.devices[HT]
    assert d.pending_mode is Mode.AUTO and d.pending_target == 22.0
    await until(lambda: len(sent(cul)) == 1)
    # Mode bits 0 (auto), 22.0 -> 0x2C; no group flag/byte, as for manual.
    assert sent(cul)[0] == "Zs0B010040C0FFEEA1B005002C"
    cul.feed(line(1, 0x02, MsgType.ACK, HT, CENTRAL, 0, "0118302C"))
    await until(lambda: not d.has_pending)
    assert d.mode is Mode.AUTO and d.target == 22.0


async def test_auto_with_target_pending_clears_on_matching_report(hub):
    """The device reports the override before the acknowledgement arrives."""
    h, cul, rec = hub
    d = h.devices[HT]
    h.set_temperature(HT, 22.0, Mode.AUTO)
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "18302C00BE"))
    await until(lambda: not d.has_pending)
    assert d.mode is Mode.AUTO and d.target == 22.0


async def test_auto_with_target_pending_clears_on_ack_after_switch_point(hub):
    """The device passed a switch point before it answered: the acknowledgement carries
    AUTO with the program's value; the command is done, nothing stays pending."""
    h, cul, rec = hub
    d = h.devices[HT]
    h.set_temperature(HT, 21.0, Mode.AUTO)
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0].endswith("002A")
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01183022"))
    await until(lambda: not d.has_pending)
    assert d.mode is Mode.AUTO and d.target == 17.0 and not d.command_failed
    await asyncio.sleep(0.1)
    assert len(sent(cul)) == 1  # not sent again


def _program(h):
    from custom_components.eq3_max.protocol.devices import WEEKDAYS

    h.devices[HT].week_profile = {
        day: [{"temperature": 17.0, "until": "12:10"}, {"temperature": 20.0, "until": "24:00"}] for day in WEEKDAYS
    }


async def _poke_auto(h, cul, target, measured_status, state_at=None):
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    dev = h.devices[HT]
    dev.mode, dev.target, dev.measured_at = Mode.AUTO, target, None
    dev.state_at = h._local_now() if state_at is None else state_at  # last reported now
    h.set_poll(HT, 15)
    h._poll_check()
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0][-2:-1] in "4567"  # the poke itself is manual
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01192B2D"))
    measured_status()
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "192B2D00C8"))
    await until(lambda: len(sent(cul)) == 2)
    return dev


async def test_poll_keeps_an_auto_override(hub):
    """A setpoint changed in automatic mode (here or at the handwheel) is no program value:
    after the poke the device gets it back as auto with that value, not the program's."""
    h, cul, rec = hub
    _program(h)
    dev = await _poke_auto(h, cul, 22.0, lambda: None)
    assert sent(cul)[1].endswith("002C") and dev.mode is Mode.AUTO and dev.target == 22.0


async def test_poll_auto_on_program_value_returns_to_plain_auto(hub):
    h, cul, rec = hub
    _program(h)
    await _poke_auto(h, cul, 17.0, lambda: None)
    assert sent(cul)[1].endswith("0000")


async def test_poll_auto_override_dropped_after_switch_point(hub):
    """A switch point passed while the poke ran: the override has ended at the device,
    the poke must not bring it back for a whole program period."""
    h, cul, rec = hub
    _program(h)
    clock = LocalClock(datetime(2026, 10, 9, 12, 5))
    h._local_now = clock

    def past_switch_point():
        clock.t = datetime(2026, 10, 9, 12, 11)

    await _poke_auto(h, cul, 22.0, past_switch_point)
    assert sent(cul)[1].endswith("0000")


async def test_poll_auto_with_open_window_returns_to_plain_auto(hub):
    h, cul, rec = hub
    _program(h)
    h.devices[HT].config["fenster_temperatur"] = 12.0
    await _poke_auto(h, cul, 12.0, lambda: None)
    assert sent(cul)[1].endswith("0000")


async def test_poll_does_not_bring_back_a_target_reported_before_a_switch_point(hub):
    """The last report (22.0) came before the 12:10 switch point and none since: 22.0 is
    the old period's value, not an override; the poke gives back plain AUTO."""
    h, cul, rec = hub
    _program(h)
    h._local_now = LocalClock(datetime(2026, 10, 9, 12, 15))
    await _poke_auto(h, cul, 22.0, lambda: None, state_at=datetime(2026, 10, 9, 12, 5))
    assert sent(cul)[1].endswith("0000")


async def test_set_temperature_auto_with_group(hub):
    h, cul, rec = hub
    h.devices[HT].group = 5
    h.set_temperature(HT, 22.0, Mode.AUTO)
    await until(lambda: len(sent(cul)) == 1)
    assert sent(cul)[0] == "Zs0B010440C0FFEEA1B005052C"


# --- an unacknowledged override that went stale becomes plain AUTO ---


def _setpoints(cul):
    return [l for l in sent(cul) if l[8:10] == "40" and l[16:22] == f"{HT:06X}"]


async def _failed_override(h, cul, clock, mode=Mode.AUTO):
    h._local_now = clock
    h.devices[HT].mode = mode
    h.set_temperature(HT, 22.0, Mode.AUTO)
    await heard_other_after_first_send(cul)
    await until(lambda: h.devices[HT].command_failed, timeout=1.0)
    assert len(sent(cul)) == 4
    return h.devices[HT]


async def test_stale_override_after_switch_point_becomes_plain_auto(hub, caplog):
    h, cul, rec = hub
    _program(h)  # switch point at 12:10
    clock = LocalClock(datetime(2026, 10, 9, 12, 5))
    dev = await _failed_override(h, cul, clock)
    clock.t = datetime(2026, 10, 9, 12, 11)
    with caplog.at_level(logging.INFO):
        cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "18302800BE"))
        await until(lambda: len(sent(cul)) == 5)
    assert sent(cul)[4].endswith("0000")
    assert dev.pending_mode is Mode.AUTO and dev.pending_target is None
    assert sum("override" in r.getMessage() and r.levelno == logging.INFO for r in caplog.records) == 1
    cul.feed(line(_counter(sent(cul)[4]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01183028"))
    await until(lambda: not dev.has_pending)


async def test_stale_override_on_manual_device_without_program_becomes_plain_auto(hub):
    """hvac_mode auto with a temperature on a manual device, never acknowledged: after 15
    minutes the device still gets what was asked for, the program (plain AUTO)."""
    h, cul, rec = hub
    clock = LocalClock(datetime(2026, 10, 9, 12, 0))
    dev = await _failed_override(h, cul, clock, mode=Mode.MANUAL)
    clock.t = datetime(2026, 10, 9, 12, 16)
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302800BE"))
    await until(lambda: len(sent(cul)) == 5)
    assert sent(cul)[4].endswith("0000") and dev.pending_target is None and dev.pending_mode is Mode.AUTO


async def test_stale_poke_restore_becomes_plain_auto(hub):
    """The poke's restore (AUTO with the override) is never acknowledged and the switch
    point passes: the device must not stay on the poke's manual value."""
    h, cul, rec = hub
    _program(h)
    clock = LocalClock(datetime(2026, 10, 9, 12, 5))
    h._local_now = clock
    dev = await _poke_auto(h, cul, 22.0, lambda: None)
    assert sent(cul)[1].endswith("002C")
    cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
    await until(lambda: dev.command_failed, timeout=1.0)
    n = len(sent(cul))
    clock.t = datetime(2026, 10, 9, 12, 11)
    cul.feed(line(10, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "192B2D00C8"))  # still the poke's 22.5
    await until(lambda: len(sent(cul)) == n + 1)
    assert sent(cul)[-1].endswith("0000") and dev.pending_target is None


async def test_stale_setpoint_given_during_a_poke_becomes_plain_auto(hub):
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    local = LocalClock(datetime(2026, 10, 9, 12, 0))
    h._local_now = local
    dev = h.devices[HT]
    dev.mode, dev.target, dev.measured_at = Mode.AUTO, 17.0, None
    h.set_poll(HT, 15)
    h._poll_check()
    await until(lambda: len(sent(cul)) == 1)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01192B23"))  # poke on: manual 17.5
    h.set_temperature(HT, 22.0, Mode.AUTO)
    assert HT not in h._pokes
    await until(lambda: len(sent(cul)) == 2)
    cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
    await until(lambda: dev.command_failed, timeout=1.0)
    n = len(sent(cul))
    local.t = datetime(2026, 10, 9, 12, 16)
    cul.feed(line(10, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "192B2300C8"))
    await until(lambda: len(sent(cul)) == n + 1)
    assert sent(cul)[-1].endswith("0000")


async def test_fresh_override_is_resent(hub):
    h, cul, rec = hub
    _program(h)  # switch point at 12:10
    clock = LocalClock(datetime(2026, 10, 9, 11, 50))
    dev = await _failed_override(h, cul, clock)
    clock.t = datetime(2026, 10, 9, 12, 5)  # 15 min later, still before the switch point
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "18302800BE"))
    await until(lambda: len(sent(cul)) == 5)
    assert sent(cul)[4].endswith("002C") and dev.pending_target == 22.0


async def test_fresh_override_without_program_is_resent_and_others_never_replaced(hub):
    h, cul, rec = hub
    clock = LocalClock(datetime(2026, 10, 9, 12, 0))
    dev = await _failed_override(h, cul, clock)
    clock.t = datetime(2026, 10, 9, 12, 14)
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "18302800BE"))
    await until(lambda: len(sent(cul)) == 5)
    assert sent(cul)[4].endswith("002C")
    # A manual command is resent however old it is.
    dev.set_pending(21.0, Mode.MANUAL, queued=datetime(2026, 10, 1, 12, 0))
    dev.command_failed = True
    cul.feed(line(10, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "18302800BE"))
    await until(lambda: any(l.endswith("006A") for l in sent(cul)))


async def test_override_gone_stale_while_waiting_goes_out_as_plain_auto(hub):
    """Even the first send: a command that waited past the switch point is not sent as
    an override for the next period."""
    h, cul, rec = hub
    _program(h)
    clock = LocalClock(datetime(2026, 10, 9, 12, 9))
    h._local_now = clock
    h.set_temperature(HT, 22.0, Mode.AUTO)
    clock.t = datetime(2026, 10, 9, 12, 11)  # before the scheduler got to it
    await until(lambda: len(sent(cul)) >= 1)
    assert not any(l.endswith("2C") for l in _setpoints(cul))
    assert _setpoints(cul)[0].endswith("0000") and h.devices[HT].pending_target is None


async def test_stale_override_from_the_store_goes_out_as_plain_auto_at_start():
    cul = FakeCul()
    devs = devices()
    devs[0].mode, devs[0].target = Mode.AUTO, 17.0
    stored = MaxDevice.from_dict(devs[0].to_dict() | {
        "pending_target": 22.0, "pending_mode": int(Mode.AUTO),
        "pending_queued": datetime(2026, 10, 9, 11, 0).isoformat(),
    })
    assert stored.pending_queued == datetime(2026, 10, 9, 11, 0)
    devs[0] = stored
    h = MaxHub(
        "/dev/x", CENTRAL, devs, on_update=lambda d: None, on_button=lambda d, t: None,
        on_device_added=lambda d: None, on_problem=lambda p: None, open_connection=cul.open,
        ack_timeout=0.05, now=lambda: 1_700_000_000.0, local_now=LocalClock(),  # 12:00
    )
    await h.start()
    try:
        await until(lambda: len(sent(cul)) >= 1)
        assert sent(cul)[0].endswith("0000") and not any(l.endswith("2C") for l in sent(cul))
    finally:
        await h.stop()


async def test_stale_rule_of_a_room_member_uses_the_room_program(hub):
    from custom_components.eq3_max.protocol.devices import WEEKDAYS

    from .hubkit import room

    h, cul, rec = hub
    vw = room(h)
    vw.week_profile = {day: [{"temperature": 17.0, "until": "12:10"}, {"temperature": 20.0, "until": "24:00"}] for day in WEEKDAYS}
    dev = h.devices[HT]
    assert not dev.week_profile
    clock = LocalClock(datetime(2026, 10, 9, 12, 11))
    h._local_now = clock
    dev.set_pending(22.0, Mode.AUTO, queued=datetime(2026, 10, 9, 12, 5))
    assert h._stale_override(dev)  # the room's switch point at 12:10 passed (6 min only)


async def test_restore_turns_a_pending_override_into_plain_auto(hub):
    h, cul, rec = hub
    dev = h.devices[HT]
    dev.mode, dev.target = Mode.MANUAL, 21.0
    dev.set_pending(22.0, Mode.AUTO, queued=datetime(2026, 10, 9, 12, 0))
    h._restore(dev)
    assert dev.pending_mode is Mode.AUTO and dev.pending_target is None
    await until(lambda: len(_setpoints(cul)) >= 1, timeout=2.0)
    assert _setpoints(cul)[0].endswith("0000")
    assert not any(l.endswith("6C") or l.endswith("2C") for l in _setpoints(cul))


# --- polling pauses while an override from Home Assistant is active ---


async def _ha_override(h, cul):
    h.set_temperature(HT, 22.0, Mode.AUTO)
    await until(lambda: len(sent(cul)) == 1)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "0118302C"))
    dev = h.devices[HT]
    await until(lambda: dev.ha_override_target == 22.0)
    return dev


async def test_poll_pauses_during_an_override_from_ha_and_resumes_after(hub):
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    dev = await _ha_override(h, cul)
    dev.measured_at = None
    h.set_poll(HT, 15)
    h._poll_check()
    await asyncio.sleep(0.05)
    assert len(sent(cul)) == 1 and HT not in h._pokes
    # The device reports another target: the override is over, polling goes on.
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "18302200BE"))
    await until(lambda: dev.ha_override_target is None)
    dev.measured_at = None
    h._poll_check()
    await until(lambda: len(sent(cul)) == 2)
    assert HT in h._pokes


async def test_ha_override_ends_at_the_switch_point_or_with_a_new_command(hub):
    h, cul, rec = hub
    _program(h)  # switch point at 12:10
    clock = LocalClock(datetime(2026, 10, 9, 12, 0))
    h._local_now = clock
    dev = await _ha_override(h, cul)
    assert h._override_active(dev)
    clock.t = datetime(2026, 10, 9, 12, 10)
    assert not h._override_active(dev) and dev.ha_override_target is None
    clock.t = datetime(2026, 10, 9, 12, 0)
    dev.ha_override_target, dev.ha_override_at = 22.0, clock.t
    h.set_temperature(HT, None, Mode.AUTO)
    assert dev.ha_override_target is None


async def test_lost_poke_restore_stays_pending_and_is_resent(hub):
    """The restore right after the poke is no longer taken as reached by the poke's own
    status (the device still sits on the poke's value): unacknowledged, it is resent."""
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    dev = h.devices[HT]
    dev.mode, dev.target, dev.measured_at = Mode.MANUAL, 21.0, None
    h.set_poll(HT, 15)
    h._poll_check()
    await until(lambda: len(sent(cul)) == 1)
    cul.feed(line(_counter(sent(cul)[0]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01192B2B"))
    cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "192B2B00D6"))
    await until(lambda: len(sent(cul)) == 2)
    assert sent(cul)[1].endswith("6A") and dev.pending_target == 21.0
    cul.feed(line(7, 0x06, MsgType.SHUTTER_CONTACT_STATE, FK, CENTRAL, 0, "10"))
    await until(lambda: dev.command_failed, timeout=1.0)
    n = len(sent(cul))
    cul.feed(line(10, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "192B2B00D6"))
    await until(lambda: len(sent(cul)) == n + 1)
    assert sent(cul)[-1].endswith("6A")


async def test_poke_restore_of_an_override_does_not_pause_polling(hub):
    h, cul, rec = hub
    _program(h)
    dev = await _poke_auto(h, cul, 22.0, lambda: None)
    cul.feed(line(_counter(sent(cul)[1]), 0x02, MsgType.ACK, HT, CENTRAL, 0, "0118302C"))
    await until(lambda: not dev.has_pending)
    await asyncio.sleep(0.05)
    assert dev.ha_override_target is None


async def test_poll_pause_ends_after_12_hours_without_known_program(hub):
    h, cul, rec = hub
    clock = [1_700_000_000.0]
    h._now = lambda: clock[0]
    local = LocalClock(datetime(2026, 10, 9, 12, 0))
    h._local_now = local
    dev = await _ha_override(h, cul)
    h.set_poll(HT, 15)
    dev.measured_at = None
    local.t = datetime(2026, 10, 9, 23, 59)
    h._poll_check()
    await asyncio.sleep(0.05)
    assert len(sent(cul)) == 1 and HT not in h._pokes
    local.t = datetime(2026, 10, 10, 0, 0)
    h._poll_check()
    await until(lambda: len(sent(cul)) == 2)
    assert HT in h._pokes and dev.ha_override_target is None


async def test_airtime_state_round_trip(hub):
    """What the hub stores of its airtime comes back with its age after a restart."""
    h, cul, _rec = hub
    h._scheduler.book_airtime(1.2)
    state = h.airtime_state()
    assert list(state) == [""] and state[""][0][1] == 1.2
    h._scheduler._airtime.clear()
    h.restore_airtime({**state, "gone": [[0, 1.0]], "": [*state[""], "junk", [True, 1.0]]})
    assert h.airtime_last_hour == pytest.approx(1.2)


async def test_removal_refused_on_repeat_counts_as_done(hub):
    """23.11.2026: the first RemoveLinkPartner went through but its ack got lost; the
    repeat is answered 0x81 (partner no longer in the table) – the goal is reached."""
    h, cul, rec = hub
    h.devices[HT].links = [WT_S]
    h.devices[WT].links = [HT_S]
    h.unlink(HT, WT)
    await until(lambda: len(sent(cul)) == 2)  # first attempt unanswered, then the repeat
    assert _counter(sent(cul)[0]) == _counter(sent(cul)[1])
    ack(cul, HT, sent(cul)[1], ok=False)
    await until(lambda: h.devices[HT].links == [])
    assert h.devices[HT].link_op(WT_S) is None


async def test_removal_refused_at_once_stays_rejected(hub):
    h, cul, rec = hub
    h.devices[HT].links = [WT_S]
    h.devices[WT].links = [HT_S]
    h.unlink(HT, WT)
    await until(lambda: len(sent(cul)) == 1)
    ack(cul, HT, sent(cul)[0], ok=False)
    await until(lambda: (h.devices[HT].link_op(WT_S) or {}).get("state") == "fehlgeschlagen (abgelehnt)")
    assert h.devices[HT].links == [WT_S]


async def test_new_device_gets_paired_at(hub):
    h, cul, rec = hub
    h.open_pairing(60)
    cul.feed(line(0, 0x04, MsgType.PAIR_PING, 0x123ABC, 0, 0, "100100" + b"ABC1234567".hex()))
    await until(lambda: len(rec.added) == 1, timeout=1.0)
    assert h.devices[0x123ABC].paired_at == 1_700_000_000.0                    # Hub-Uhr der Testumgebung


async def test_dropped_device_leaves_a_removal_at_each_partner_that_survives_a_restart(hub):
    from custom_components.eq3_max.protocol.devices import LINK_REMOVE  # noqa: PLC0415

    h, cul, _ = hub
    ht, wt, fk = h.devices[HT], h.devices[WT], h.devices[FK]
    ht.links, wt.links, fk.links = [wt.serial, fk.serial], [ht.serial], [ht.serial]
    changed = h._drop_device(ht)
    assert HT not in h.devices
    assert {d.address for d in changed} == {WT, FK}
    assert ht.serial not in wt.links and ht.serial not in fk.links
    for partner in (wt, fk):
        assert partner.link_op(ht.serial)["op"] == LINK_REMOVE
    h._forget_unknown_partners()                                               # wie beim nächsten Start
    for partner in (wt, fk):
        assert partner.link_op(ht.serial)["op"] == LINK_REMOVE


async def test_airtime_of_returns_the_device_module(hub):
    h, _cul, _rec = hub
    h.set_temperature(HT, 21.0, Mode.MANUAL)
    assert h.airtime_of(HT) == h.airtime_last_hour
    assert h.airtime_of(0x999999) == h.airtime_last_hour      # unknown: main module
