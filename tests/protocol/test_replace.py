"""Replacing a device by a freshly paired one of the same type (#29): the new one takes
over module, group, settings, poll, week program and links; the old one is reset if it
answers and is gone either way, its partners told to let go of it."""

import asyncio

import pytest

from custom_components.eq3_max.protocol.devices import LINK_ADD, LINK_REMOVE, MaxDevice
from custom_components.eq3_max.protocol.hub import ResetResult
from custom_components.eq3_max.protocol.messages import DeviceType, FrameError, MsgType

from .fakes import line, until
from .hubkit import CENTRAL, FK, HT, HT2, VW, WT, room, sent, thermostat

NEW_HT = 0x1A0001
NEW_FK = 0x1A0002


def _new(h, address=NEW_HT, device_type=DeviceType.HEATING_THERMOSTAT):
    dev = MaxDevice(address, f"NEW{address:07X}", device_type, name=f"NEW{address:07X}")
    dev.ensure_config_defaults()
    h.devices[address] = dev
    return dev


def _types(cul, dst):
    return [l[8:10] for l in sent(cul) if l[16:22] == f"{dst:06X}"]


async def test_replace_takes_over_radio_group_config_poll_and_name(hub):
    h, cul, _ = hub
    old, new = h.devices[HT], _new(h)
    old.group, old.poll_minutes = 7, 15
    old.config["komfort"], old.config["ventil_max"] = 22.5, 60
    await h.replace(HT, NEW_HT, reset_window=0.05)
    assert new.name == "ht-bad"
    assert new.pending_group == 7
    assert new.poll_minutes == 15
    assert new.pending_config["temp"]["komfort"] == 22.5
    assert new.pending_config["valve"]["ventil_max"] == 60
    assert HT not in h.devices


async def test_replace_links_every_partner_and_removes_the_old_at_real_partners(hub):
    h, cul, _ = hub
    old, wt, fk = h.devices[HT], h.devices[WT], h.devices[FK]
    new = _new(h)
    old.links, wt.links, fk.links = [wt.serial, fk.serial], [old.serial], [old.serial]
    await h.replace(HT, NEW_HT, reset_window=0.05)
    for partner in (wt, fk):
        assert partner.link_op(old.serial)["op"] == LINK_REMOVE              # altes Gerät loslassen
        assert partner.link_op(new.serial)["op"] == LINK_ADD                 # neues aufnehmen
        assert new.link_op(partner.serial)["op"] == LINK_ADD
    h._forget_unknown_partners()                                               # wie nach einem Neustart
    assert wt.link_op(old.serial)["op"] == LINK_REMOVE


async def test_replace_with_a_virtual_wall_thermostat_moves_the_room(hub):
    h, cul, _ = hub
    vw = room(h, mates=(HT,), group=0)
    new = _new(h)
    task = asyncio.create_task(h.replace(HT, NEW_HT, reset_window=0.05))
    await until(lambda: "20" in _types(cul, NEW_HT))                           # Verknüpfung geht raus
    add = next(l for l in sent(cul) if l[8:10] == "20" and l[16:22] == f"{NEW_HT:06X}")
    cul.feed(line(int(add[4:6], 16), 0x02, MsgType.ACK, NEW_HT, CENTRAL, 0, "00"))
    await task
    assert new.serial in vw.links and vw.serial in new.links and h.devices.get(HT) is None
    assert [m.address for m in h.virtual._mates(vw)] == [NEW_HT]


async def test_replace_writes_only_known_days_only_to_the_new(hub):
    h, cul, _ = hub
    old, new = h.devices[HT], _new(h)
    day = [{"temperature": 21.0, "until": "24:00"}]
    old.week_profile = {"Montag": day, "Dienstag": day, "Mittwoch": day}
    old.week_profile_doubt = ["Mittwoch"]
    mate = thermostat(h, HT2)
    old.links, mate.links = [mate.serial], [old.serial]
    await h.replace(HT, NEW_HT, reset_window=0.05)
    assert set(new.week_profile_pending) == {"Montag", "Dienstag"}
    assert "10" not in _types(cul, HT2)                                         # Raumpartner bekommt nichts


async def test_replace_rejects_other_type_virtual_same_and_linked_new(hub):
    h, cul, _ = hub
    new = _new(h)
    fk_new = _new(h, NEW_FK, DeviceType.SHUTTER_CONTACT)
    with pytest.raises(FrameError) as err:
        await h.replace(HT, NEW_FK)
    assert err.value.key == "replace_type"
    with pytest.raises(FrameError) as err:
        await h.replace(HT, HT)
    assert err.value.key == "replace_same"
    vw = room(h, mates=(), group=None)
    with pytest.raises(FrameError) as err:
        await h.replace(VW, NEW_HT)
    assert err.value.key == "replace_virtual"
    new.links = [h.devices[WT].serial]
    with pytest.raises(FrameError) as err:
        await h.replace(HT, NEW_HT)
    assert err.value.key == "replace_not_free"
    assert HT in h.devices and fk_new.address in h.devices and vw.address in h.devices


async def test_a_silent_old_thermostat_is_dropped_after_the_reset_window(hub):
    h, cul, _ = hub
    _new(h)
    result = await h.replace(HT, NEW_HT, reset_window=0.05)
    assert result in (ResetResult.UNACKED, ResetResult.NOT_SENT)
    assert HT not in h.devices


async def test_an_answering_old_thermostat_is_reset(hub):
    h, cul, _ = hub
    _new(h)
    task = asyncio.create_task(h.replace(HT, NEW_HT, reset_window=1.0))
    await until(lambda: "F0" in _types(cul, HT))
    reset = next(l for l in sent(cul) if l[8:10] == "F0")
    cul.feed(line(int(reset[4:6], 16), 0x02, MsgType.ACK, HT, CENTRAL, 0, "00"))
    assert await task is ResetResult.ACKED
    assert HT not in h.devices


async def test_an_old_window_contact_gets_no_reset(hub):
    h, cul, _ = hub
    _new(h, NEW_FK, DeviceType.SHUTTER_CONTACT)
    result = await h.replace(FK, NEW_FK, reset_window=0.05)
    assert result is None
    assert "F0" not in _types(cul, FK)
    assert FK not in h.devices


async def test_replace_overrides_the_factory_sets_still_being_written(hub):
    h, cul, _ = hub
    old, new = h.devices[HT], _new(h)
    h.set_config_set(NEW_HT, "temp", {"komfort": 21.0})                         # Werksvorgaben laufen noch
    old.config["komfort"] = 23.0
    await h.replace(HT, NEW_HT, reset_window=0.05)
    assert new.pending_config["temp"]["komfort"] == 23.0
    keys = [c["key"] for c in h._scheduler_for(NEW_HT).pending()]
    assert keys.count(f"cfg_temp:{NEW_HT}") <= 1


# --- the week program taken over is written after the swap, after a start, and again
# --- with a later status when it did not get through

from custom_components.eq3_max.protocol import hub as hub_module  # noqa: E402
from custom_components.eq3_max.protocol.hub import MaxHub  # noqa: E402

from .fakes import FakeCul  # noqa: E402
from .hubkit import LocalClock, Recorder, devices  # noqa: E402

DAY = [{"temperature": 21.0, "until": "24:00"}]
NIGHT = [{"temperature": 17.0, "until": "06:00"}, {"temperature": 21.0, "until": "24:00"}]


def _wp(cul, dst=HT):
    """Week program telegrams to dst, each distinct telegram once (repeats share it)."""
    out, seen = [], set()
    for l in sent(cul):
        if l[8:10] == "10" and l[16:22] == f"{dst:06X}" and (l[4:6], l[24:]) not in seen:
            seen.add((l[4:6], l[24:]))
            out.append(l)
    return out


def _answer(cul, l, ok=True):
    cul.feed(line(int(l[4:6], 16), 0x02, MsgType.ACK, int(l[16:22], 16), CENTRAL, 0, "00" if ok else "80"))


async def _started(pending, clock):
    cul, rec = FakeCul(), Recorder()
    devs = devices()
    devs[0].week_profile_pending = pending
    h = MaxHub(
        "/dev/serial/by-path/x", CENTRAL, devs, on_update=rec.updates.append,
        on_button=lambda d, t: None, on_device_added=rec.added.append, on_device_removed=rec.removed.append,
        on_problem=rec.problems.append, open_connection=cul.open, ack_timeout=0.05,
        now=lambda: clock[0], local_now=LocalClock(), wake_series=False, read_back_delay=0.01,
    )
    await h.start()
    await until(lambda: h.connected)
    return h, cul


async def test_pending_week_is_written_after_start_and_cleared_per_day():
    clock = [1_700_000_000.0]
    h, cul = await _started({"Montag": DAY, "Dienstag": NIGHT}, clock)
    try:
        await until(lambda: len(_wp(cul)) == 1)
        _answer(cul, _wp(cul)[0])                                              # erster Tag quittiert
        await until(lambda: len(_wp(cul)) == 2)
        _answer(cul, _wp(cul)[1], ok=False)                                    # zweiter abgelehnt
        await until(lambda: len(h.devices[HT].week_profile_pending) == 1)
        first = int(_wp(cul)[0][24:26], 16) & 0x0F
        left = {"Montag", "Dienstag"} - {("Samstag", "Sonntag", "Montag", "Dienstag")[first]}
        assert set(h.devices[HT].week_profile_pending) == left
    finally:
        await h.stop()


async def test_a_failed_pending_week_is_retried_with_the_next_status_not_before_15_min():
    clock = [1_700_000_000.0]
    h, cul = await _started({"Montag": DAY}, clock)
    try:
        await until(lambda: len(_wp(cul)) == 1)
        _answer(cul, _wp(cul)[0], ok=False)
        await until(lambda: not h._pending_week_tasks)
        assert h.devices[HT].week_profile_pending == {"Montag": DAY}
        clock[0] += 600                                                        # 10 min: zu früh
        cul.feed(line(9, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302800BE"))
        await asyncio.sleep(0.05)
        assert len(_wp(cul)) == 1
        clock[0] += 301                                                        # über 15 min
        cul.feed(line(10, 0x04, MsgType.THERMOSTAT_STATE, HT, CENTRAL, 0, "19302800BE"))
        await until(lambda: len(_wp(cul)) == 2)
        _answer(cul, _wp(cul)[1])
        await until(lambda: h.devices[HT].week_profile_pending == {})
        assert h.devices[HT].week_profile["Montag"] == DAY
    finally:
        await h.stop()


async def test_pending_week_survives_a_restart():
    dev = MaxDevice(HT, "MEQ9000007", DeviceType.HEATING_THERMOSTAT, name="ht-bad")
    dev.week_profile_pending = {"Montag": DAY}
    back = MaxDevice.from_dict(dev.to_dict())
    clock = [1_700_000_000.0]
    h, cul = await _started(back.week_profile_pending, clock)
    try:
        await until(lambda: len(_wp(cul)) == 1)
    finally:
        await h.stop()


async def test_replace_starts_writing_the_week_at_once(hub):
    h, cul, _ = hub
    old, new = h.devices[HT], _new(h)
    old.week_profile = {"Montag": DAY}
    await h.replace(HT, NEW_HT, reset_window=0.05)
    await until(lambda: len(_wp(cul, NEW_HT)) == 1)


def test_retry_gap_is_fifteen_minutes():
    assert hub_module.WEEK_PENDING_RETRY_S == 900.0


# --- review fixes ---

async def test_a_device_in_a_running_swap_is_no_candidate_for_another(hub):
    h, cul, _ = hub
    _new(h)
    task = asyncio.create_task(h.replace(HT, NEW_HT, reset_window=0.5))
    await until(lambda: "F0" in _types(cul, HT))                               # Reset-Fenster läuft
    other = thermostat(h, HT2)
    with pytest.raises(FrameError) as err:
        h.check_replace(HT2, NEW_HT)
    assert err.value.key == "replace_running"
    with pytest.raises(FrameError) as err:
        h.check_replace(HT, NEW_HT)
    assert err.value.key == "replace_running"
    await task
    assert other.address in h.devices


async def test_a_new_device_being_reset_is_no_candidate(hub):
    h, cul, _ = hub
    _new(h)
    task = asyncio.create_task(h.factory_reset(NEW_HT, send_window=0.5))
    await until(lambda: NEW_HT in h._resets)
    with pytest.raises(FrameError) as err:
        h.check_replace(HT, NEW_HT)
    assert err.value.key == "reset_running"
    await task


async def test_a_new_week_write_beats_the_taken_over_days(hub):
    h, cul, _ = hub
    _ = sent  # noqa
    new = _new(h)
    new.week_profile_pending = {"Montag": DAY, "Dienstag": DAY}
    from custom_components.eq3_max.protocol.messages import ProfilePoint  # noqa: PLC0415

    task = asyncio.create_task(h.set_week_profile(NEW_HT, {2: [ProfilePoint(19.0, 1440)]}))
    await until(lambda: "Montag" not in new.week_profile_pending)
    assert set(new.week_profile_pending) == {"Dienstag"}
    task.cancel()
    await asyncio.gather(task, return_exceptions=True)
