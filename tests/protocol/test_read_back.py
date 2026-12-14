"""Reading settings back (0.13.1): the device's own telegram type with flag 08 and payload
00 makes it answer with what it holds, in the layout it is set with (captures 14.12.2026)."""

from __future__ import annotations

import asyncio

import pytest

from custom_components.eq3_max.protocol.devices import WEEKDAYS, MaxDevice
from custom_components.eq3_max.protocol.hub import MaxHub
from custom_components.eq3_max.protocol.messages import (
    DeviceType,
    Mode,
    MsgType,
    build_read_request,
    encode_frame,
)

from .fakes import FakeCul, line, until
from .hubkit import CENTRAL, FK, HT, PB, WT, LocalClock, Recorder, devices, sent

# Answers as captured (addresses replaced): comfort 21.5, eco 17, max 30.5, min 4.5,
# offset 0, window 12 degrees / 15 min.
TEMP_ANSWER = "2B223D09071803"
# Boost 5 min / 80 %, decalcification Saturday 11 h, valve max 100 %, offset 0.
VALVE_ANSWER = "300BFF00"


def reads(cul, kind: str) -> list[str]:
    return [l for l in sent(cul) if l[6:8] == "08" and l[8:10] == kind]


def counter(sent_line: str) -> int:
    return int(sent_line[4:6], 16)


def answer(cul, sent_line: str, src: int, msg_type: int, payload: str, flags: int = 0x02) -> None:
    cul.feed(line(counter(sent_line), flags, msg_type, src, CENTRAL, 0, payload))


def week_parts(day_words: dict[int, tuple[str, str]]) -> list[str]:
    """Payloads of the 14 telegrams of a week answer."""
    out = []
    for day in range(7):
        first, second = day_words[day]
        out.append(f"{day:02X}{first}")
        out.append(f"{0x10 | day:02X}{second}")
    return out


def word(temp: float, until: int) -> str:
    return f"{(int(temp * 2) << 9) | (until // 5):04X}"


def day_words(points: list[tuple[float, int]]) -> tuple[str, str]:
    words = [word(t, u) for t, u in points]
    padded = words + [words[-1]] * (14 - len(words))
    return "".join(padded[:7]), "".join(padded[7:])


WORKDAY = [(18.0, 330), (21.0, 660), (18.0, 1080), (21.0, 1320), (18.0, 1440)]
WEEKEND = [(18.0, 360), (21.0, 690), (18.0, 1080), (21.0, 1320), (18.0, 1440)]
FULL_WEEK = {day: day_words(WEEKEND if day < 2 else WORKDAY) for day in range(7)}


def known(dev: MaxDevice, *, week: bool = True) -> MaxDevice:
    dev.ensure_config_defaults()
    for key in dev.config_keys:
        dev.config_source[key] = "gesetzt"
    if week:
        for day in WEEKDAYS:
            dev.week_profile[day] = [{"temperature": 21.0, "until": "24:00"}]
    return dev


def make_hub(cul, rec, devs, **kw):
    kw.setdefault("ack_timeout", 0.05)
    return MaxHub(
        "/dev/serial/by-path/x", CENTRAL, devs,
        on_update=rec.updates.append,
        on_button=lambda d, t: None,
        on_device_added=rec.added.append,
        on_device_removed=rec.removed.append,
        on_problem=rec.problems.append,
        open_connection=cul.open,
        now=lambda: 1_700_000_000.0,
        local_now=LocalClock(),
        wake_series=False,
        read_back_delay=0.0,
        read_back_spacing=0.01,
        read_back_retry=0.05,
        **kw,
    )


@pytest.fixture
async def reading():
    """HT unknown, the wall thermostat fully known."""
    cul, rec = FakeCul(), Recorder()
    devs = devices()
    for dev in devs:
        if dev.address == WT:
            known(dev)
    h = make_hub(cul, rec, devs)
    await h.start()
    await until(lambda: h.connected)
    yield h, cul, rec
    await h.stop()


def test_read_request_is_the_type_with_flag_08_and_payload_00():
    frame = build_read_request(0x51, CENTRAL, HT, MsgType.CONFIG_TEMPERATURES)
    assert encode_frame(frame) == "0B510811C0FFEEA1B0050000"


async def test_unknown_temperature_set_is_read_and_reported(reading):
    h, cul, rec = reading
    await until(lambda: len(reads(cul, "11")) == 1)
    request = reads(cul, "11")[0]
    assert request[16:22] == f"{HT:06X}" and request.startswith("Zs")
    answer(cul, request, HT, MsgType.CONFIG_TEMPERATURES, TEMP_ANSWER)
    dev = h.devices[HT]
    await until(lambda: dev.config_source.get("komfort") == "gemeldet")
    assert (dev.config["komfort"], dev.config["eco"], dev.config["minimal"]) == (21.5, 17.0, 4.5)
    assert dev.config["fenster_dauer"] == 15
    assert all(dev.config_source[k] == "gemeldet" for k in ("komfort", "eco", "maximal", "minimal", "offset", "fenster_temperatur", "fenster_dauer"))
    assert dev.assumed_factory("temp") == []
    assert rec.updates and rec.updates[-1] is dev or dev in rec.updates


async def test_valve_set_is_read_after_the_temperatures(reading):
    h, cul, rec = reading
    await until(lambda: len(reads(cul, "11")) == 1)
    answer(cul, reads(cul, "11")[0], HT, MsgType.CONFIG_TEMPERATURES, TEMP_ANSWER)
    await until(lambda: len(reads(cul, "12")) == 1)
    answer(cul, reads(cul, "12")[0], HT, MsgType.CONFIG_VALVE, VALVE_ANSWER)
    dev = h.devices[HT]
    await until(lambda: dev.config_source.get("ventil_max") == "gemeldet")
    assert dev.config["boost_dauer"] == 5 and dev.config["boost_ventil"] == 80
    assert dev.config["entkalkung_tag"] == "Samstag" and dev.config["entkalkung_stunde"] == 11
    assert dev.config["ventil_max"] == 100 and dev.config["ventil_offset"] == 0
    assert dev.assumed_factory("valve") == []


async def test_whole_week_is_read_with_one_request(reading):
    h, cul, rec = reading
    await until(lambda: len(reads(cul, "11")) == 1)
    answer(cul, reads(cul, "11")[0], HT, MsgType.CONFIG_TEMPERATURES, TEMP_ANSWER)
    await until(lambda: len(reads(cul, "12")) == 1)
    answer(cul, reads(cul, "12")[0], HT, MsgType.CONFIG_VALVE, VALVE_ANSWER)
    await until(lambda: len(reads(cul, "10")) == 1)
    request = reads(cul, "10")[0]
    for payload in week_parts(FULL_WEEK):
        answer(cul, request, HT, MsgType.CONFIG_WEEK_PROFILE, payload, flags=0x00)
    dev = h.devices[HT]
    await until(lambda: len(dev.week_profile) == 7)
    assert dev.week_profile["Samstag"][0] == {"temperature": 18.0, "until": "06:00"}
    assert dev.week_profile["Montag"] == [
        {"temperature": 18.0, "until": "05:30"}, {"temperature": 21.0, "until": "11:00"},
        {"temperature": 18.0, "until": "18:00"}, {"temperature": 21.0, "until": "22:00"},
        {"temperature": 18.0, "until": "24:00"},
    ]


async def test_a_point_without_length_is_left_out():
    """The kitchen thermostat held 17 until 08:00 and then 20 until 08:00 again: a
    switching point that changes nothing; stored without it the day still means the same."""
    cul, rec = FakeCul(), Recorder()
    dev = known(MaxDevice(HT, "MEQ9000007", DeviceType.HEATING_THERMOSTAT, name="ht"), week=False)
    h = make_hub(cul, rec, [dev])
    await h.start()
    try:
        await until(lambda: len(reads(cul, "10")) == 1)
        week = dict(FULL_WEEK)
        week[0] = day_words([(17.0, 480), (20.0, 480), (20.0, 960), (17.0, 1440)])
        for payload in week_parts(week):
            answer(cul, reads(cul, "10")[0], HT, MsgType.CONFIG_WEEK_PROFILE, payload, flags=0x00)
        await until(lambda: len(dev.week_profile) == 7)
        assert dev.week_profile["Samstag"] == [
            {"temperature": 17.0, "until": "08:00"}, {"temperature": 20.0, "until": "16:00"},
            {"temperature": 17.0, "until": "24:00"},
        ]
    finally:
        await h.stop()


async def test_an_incomplete_week_is_not_stored_and_asked_again():
    cul, rec = FakeCul(), Recorder()
    dev = known(MaxDevice(HT, "MEQ9000007", DeviceType.HEATING_THERMOSTAT, name="ht"), week=False)
    h = make_hub(cul, rec, [dev])
    await h.start()
    try:
        await until(lambda: len(reads(cul, "10")) == 1)
        parts = week_parts(FULL_WEEK)
        for payload in parts[:13]:  # the last part of Friday never comes
            answer(cul, reads(cul, "10")[0], HT, MsgType.CONFIG_WEEK_PROFILE, payload, flags=0x00)
        await until(lambda: len(reads(cul, "10")) >= 2, timeout=1.0)
        assert dev.week_profile == {}
        for payload in parts:
            answer(cul, reads(cul, "10")[-1], HT, MsgType.CONFIG_WEEK_PROFILE, payload, flags=0x00)
        await until(lambda: len(dev.week_profile) == 7)
    finally:
        await h.stop()


async def test_known_device_is_not_read():
    cul, rec = FakeCul(), Recorder()
    devs = [known(MaxDevice(HT, "MEQ9000007", DeviceType.HEATING_THERMOSTAT, name="ht"))]
    h = make_hub(cul, rec, devs)
    await h.start()
    try:
        await until(lambda: h.connected)
        await asyncio.sleep(0.2)
        assert [l for l in sent(cul) if l[6:8] == "08"] == []
    finally:
        await h.stop()


async def test_values_taken_over_from_homegear_are_read_too():
    cul, rec = FakeCul(), Recorder()
    dev = known(MaxDevice(HT, "MEQ9000007", DeviceType.HEATING_THERMOSTAT, name="ht"))
    dev.config_source["eco"] = "homegear"
    h = make_hub(cul, rec, [dev])
    await h.start()
    try:
        await until(lambda: len(reads(cul, "11")) == 1)
        await asyncio.sleep(0.1)
        assert reads(cul, "12") == [] and reads(cul, "10") == []
    finally:
        await h.stop()


async def test_wall_thermostat_is_asked_for_temperatures_and_week_only():
    cul, rec = FakeCul(), Recorder()
    wt = MaxDevice(WT, "NEQ9000011", DeviceType.WALL_THERMOSTAT, name="wt")
    h = make_hub(cul, rec, [wt])
    await h.start()
    try:
        await until(lambda: len(reads(cul, "11")) == 1)
        answer(cul, reads(cul, "11")[0], WT, MsgType.CONFIG_TEMPERATURES, "2B223D09071800", flags=0x00)
        await until(lambda: wt.config_source.get("komfort") == "gemeldet")
        await until(lambda: len(reads(cul, "10")) == 1)
        assert reads(cul, "12") == []
        assert wt.config["fenster_dauer"] == 0
    finally:
        await h.stop()


async def test_only_climate_devices_are_read(reading):
    h, cul, rec = reading
    await asyncio.sleep(0.3)
    targets = {l[16:22] for l in sent(cul) if l[6:8] == "08"}
    assert targets <= {f"{HT:06X}"}
    assert f"{FK:06X}" not in targets and f"{PB:06X}" not in targets


async def test_silent_device_is_asked_again_later_then_given_up(caplog):
    cul, rec = FakeCul(), Recorder()
    dev = known(MaxDevice(HT, "MEQ9000007", DeviceType.HEATING_THERMOSTAT, name="ht"))
    dev.config_source["eco"] = "werksvorgabe"
    unknown = []
    h = make_hub(cul, rec, [dev], on_config_unknown=lambda d, kind, keys: unknown.append((d.address, kind, keys)))
    await h.start()
    try:
        assert not h.read_settled(HT, "temp")  # the repair waits for the reading
        # Three rounds of two attempts each, then it stays with the fallback (repair).
        await until(lambda: len(reads(cul, "11")) == 6, timeout=2.0)
        await until(lambda: h.read_settled(HT, "temp"), timeout=1.0)
        await asyncio.sleep(0.3)
        assert len(reads(cul, "11")) == 6
        assert "does not answer" in caplog.text
        assert dev.config_source["eco"] == "werksvorgabe"
        assert unknown == [(HT, "temp", ["eco"])]
    finally:
        await h.stop()


async def test_answer_nobody_asked_for_is_ignored(hub):
    h, cul, rec = hub
    dev = h.devices[HT]
    before = dict(dev.config)
    cul.feed(line(0x33, 0x02, MsgType.CONFIG_TEMPERATURES, HT, CENTRAL, 0, TEMP_ANSWER))
    await asyncio.sleep(0.05)
    assert dev.config == before and "gemeldet" not in dev.config_source.values()


async def test_a_pending_change_stays_when_the_answer_comes(reading):
    h, cul, rec = reading
    await until(lambda: len(reads(cul, "11")) == 1)
    dev = h.devices[HT]
    dev.stage_config("komfort", 23.0)  # the user changed it meanwhile (not sent yet)
    answer(cul, reads(cul, "11")[0], HT, MsgType.CONFIG_TEMPERATURES, TEMP_ANSWER)
    await until(lambda: dev.config_source.get("komfort") == "gemeldet")
    assert dev.pending_config["temp"]["komfort"] == 23.0


async def test_no_reading_without_the_option(hub):
    h, cul, rec = hub
    await asyncio.sleep(0.2)
    assert [l for l in sent(cul) if l[6:8] == "08"] == []


async def test_without_reading_every_set_counts_as_settled(hub):
    h, cul, rec = hub
    assert h.read_settled(HT, "temp")


async def test_reads_that_never_went_on_air_do_not_count():
    """No airtime left this hour (here: restored from before a restart): the reads wait
    instead of counting the device as silent (review 14.12.2026)."""
    cul, rec = FakeCul(), Recorder()
    dev = known(MaxDevice(HT, "MEQ9000007", DeviceType.HEATING_THERMOSTAT, name="ht"))
    dev.config_source["eco"] = "werksvorgabe"
    unknown = []
    h = make_hub(cul, rec, [dev], on_config_unknown=lambda d, kind, keys: unknown.append(kind))
    h._radios[next(iter(h._radios))].scheduler.restore_airtime([(10.0, 1.0)] * 25)
    await h.start()
    try:
        await asyncio.sleep(0.6)
        assert reads(cul, "11") == []
        assert not h.read_settled(HT, "temp") and unknown == []
    finally:
        await h.stop()


async def test_a_plain_acknowledgement_is_no_answer():
    """Only the set itself counts: an ACK to the request brings no values."""
    cul, rec = FakeCul(), Recorder()
    dev = known(MaxDevice(HT, "MEQ9000007", DeviceType.HEATING_THERMOSTAT, name="ht"))
    dev.config_source["eco"] = "werksvorgabe"
    h = make_hub(cul, rec, [dev], ack_timeout=0.3)
    await h.start()
    acked = set()

    def ack_reads():
        for request in reads(cul, "11"):
            if request not in acked:
                acked.add(request)
                cul.feed(line(counter(request), 0x02, MsgType.ACK, HT, CENTRAL, 0, "01"))
        return h.read_settled(HT, "temp")

    try:
        await until(ack_reads, timeout=3.0)
        assert dev.config_source["eco"] == "werksvorgabe"
    finally:
        await h.stop()


async def test_the_week_keeps_the_air_until_its_last_part():
    """Our next telegram waits for the rest of the burst: sent on the same module it
    would cut the week short."""
    cul, rec = FakeCul(), Recorder()
    dev = known(MaxDevice(HT, "MEQ9000007", DeviceType.HEATING_THERMOSTAT, name="ht"), week=False)
    h = make_hub(cul, rec, [dev], ack_timeout=0.3)
    await h.start()
    try:
        await until(lambda: len(reads(cul, "10")) == 1)
        parts = week_parts(FULL_WEEK)
        answer(cul, reads(cul, "10")[0], HT, MsgType.CONFIG_WEEK_PROFILE, parts[0], flags=0x00)
        await asyncio.sleep(0.01)
        h.set_temperature(HT, 22.0, Mode.MANUAL)
        await asyncio.sleep(0.05)
        assert [l for l in sent(cul) if l[8:10] == "40"] == []
        for payload in parts[1:]:
            answer(cul, reads(cul, "10")[0], HT, MsgType.CONFIG_WEEK_PROFILE, payload, flags=0x00)
        await until(lambda: len(dev.week_profile) == 7)
        await until(lambda: [l for l in sent(cul) if l[8:10] == "40"] != [])
    finally:
        await h.stop()


async def test_a_wall_thermostats_valve_set_counts_as_settled(reading):
    """Nothing reads it (it holds only the boost duration): the repair may list it."""
    h, cul, rec = reading
    assert h.read_settled(WT, "valve") and not h.read_settled(HT, "valve")


async def test_a_factory_reset_drops_a_queued_read(reading):
    h, cul, rec = reading
    await until(lambda: len(reads(cul, "11")) == 1)
    task = asyncio.create_task(h.factory_reset(HT))
    await until(lambda: [l for l in sent(cul) if l[8:10] == "F0"] != [], timeout=1.0)
    reset = [l for l in sent(cul) if l[8:10] == "F0"][0]
    cul.feed(line(counter(reset), 0x02, MsgType.ACK, HT, CENTRAL, 0, "00"))
    await task
    before = len([l for l in sent(cul) if l[6:8] == "08"])
    await asyncio.sleep(0.3)
    assert len([l for l in sent(cul) if l[6:8] == "08"]) == before
