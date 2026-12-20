"""Hydraulic balancing light (#30): pure calculation, no Home Assistant."""

from custom_components.eq3_max.balancing import KEEP_EVENTS, Observation, RoomControl, RoomLog, RoomStats, house_medians, room_stats, suggest

T0 = 1_766_000_000.0
STEP = 300.0  # one observation every 5 min


def obs(t, *, target=21.0, measured=20.0, valve=30.0, limit=100, mode="auto", window=False,
        others=True, outdoor=None, window_temperature=12.0, day="2026-12-20"):
    return Observation(t=t, day=day, target=target, measured=measured, valve=valve, limit=limit, mode=mode,
                       window=window, others_heating=others, outdoor=outdoor, window_temperature=window_temperature)


def heat_up(log, *, start=T0, before=17.0, target=21.0, measured0=18.0, rate=1.2, hours=4.5, **kw):
    """Half an hour at `before`, then a jump to `target`; the room rises by `rate` K/h up to target."""
    t = start - 1800
    while t < start:
        log.observe(obs(t, target=before, measured=measured0, **kw))
        t += STEP
    t = start
    while t <= start + hours * 3600:
        m = min(target, measured0 + rate * (t - start) / 3600)
        log.observe(obs(t, target=target, measured=m, **kw))
        t += STEP
    return t


def test_event_measures_rise_minutes_valve():
    log = RoomLog("wall")
    heat_up(log, valve=60.0, limit=62)
    assert len(log.events) == 1
    ev = log.events[0]
    assert abs(ev["rise"] - 1.2) < 0.05
    assert ev["minutes"] == 140                 # (20,8 − 18,0) / 1,2 K/h = 2 h 20 min
    assert ev["reached"] is True
    assert ev["valve"] == 60.0
    assert ev["at_limit"] == 1.0                # 60 ≥ 62 − 3


def test_event_not_reached_after_4h():
    log = RoomLog("wall")
    heat_up(log, rate=0.5)
    ev = log.events[0]
    assert ev["minutes"] is None and ev["reached"] is False


def test_window_before_or_during_discards():
    during = RoomLog("wall")
    t = T0 - 1800
    for i in range(70):
        during.observe(obs(t + i * STEP, target=17.0 if i < 6 else 21.0, measured=18.0 + 0.1 * max(0, i - 6),
                           window=(i == 20)))
    assert during.events == []
    before = RoomLog("wall")
    before.observe(obs(T0 - 1500, target=17.0, measured=18.0, window=True))   # 25 min vor dem Sprung
    heat_up(before, start=T0)
    assert before.events == []


def test_return_from_window_temperature_is_no_event():
    log = RoomLog("wall")
    heat_up(log, before=12.0, window_temperature=12.0)
    assert log.events == []


def test_boost_or_off_discards():
    log = RoomLog("wall")
    t = T0 - 600
    log.observe(obs(t, target=17.0, measured=18.0))
    for i in range(60):
        log.observe(obs(T0 + i * STEP, target=21.0, measured=18.0 + 0.1 * i, mode="boost" if i == 10 else "auto"))
    assert log.events == []


def test_nobody_else_heating_discards():
    log = RoomLog("wall")
    heat_up(log, others=False)
    assert log.events == []


def test_warm_outdoor_discards():
    log = RoomLog("wall")
    heat_up(log, outdoor=16.0)
    assert log.events == []


def test_setpoint_change_cuts_and_keeps_after_60min_or_reached():
    log = RoomLog("wall")
    end = heat_up(log, hours=1.5, rate=0.5)          # 90 min, nicht erreicht
    log.observe(obs(end, target=17.0, measured=18.8))
    assert len(log.events) == 1
    assert log.events[0]["reached"] is None          # abgeschnitten: unbekannt, nicht „nicht erreicht“
    assert log.events[0]["minutes"] is None
    fast = RoomLog("wall")
    end = heat_up(fast, hours=0.75, rate=4.0)        # nach 42 min erreicht, nach 45 min zurück
    fast.observe(obs(end, target=17.0, measured=21.0))
    assert fast.events[0]["reached"] is True


def test_setpoint_change_before_60min_discards():
    log = RoomLog("wall")
    end = heat_up(log, hours=0.5, rate=0.5)
    log.observe(obs(end, target=17.0, measured=18.3))
    assert log.events == []


def test_valve_rooms_record_no_events():
    log = RoomLog("valve")
    heat_up(log)
    assert log.events == []


def test_roundtrip_drops_open_event():
    log = RoomLog("wall")
    heat_up(log)
    heat_up(log, start=T0 + 86400, hours=1.0)        # noch offen
    back = RoomLog.from_dict(log.to_dict())
    assert back.kind == "wall" and back.events == log.events
    t = T0 + 86400 + 1.5 * 3600
    back.observe(obs(t, target=21.0, measured=20.0))
    back.observe(obs(t + 4 * 3600, target=21.0, measured=21.0))
    assert len(back.events) == 1


def test_keeps_only_the_last_events():
    log = RoomLog("wall")
    for n in range(KEEP_EVENTS + 3):
        heat_up(log, start=T0 + n * 86400)
    assert len(log.events) == KEEP_EVENTS
    assert log.events[-1]["t"] == T0 + (KEEP_EVENTS + 2) * 86400


def steady_days(log, values, *, start=T0, target=21.0):
    """One day per value: 12 observations at that valve (no events: target stays)."""
    for n, v in enumerate(values):
        for i in range(12):
            log.observe(obs(start + n * 86400 + i * 3600, target=target, measured=target, valve=v, day=f"d{n}"))


def test_steady_valve_median_of_days():
    log = RoomLog("valve")
    steady_days(log, [20, 30, 40, 90, 10])
    st = room_stats(log, T0 + 5 * 86400)
    assert st.kind == "valve" and st.events == 0
    assert st.steady == 30
    eco = RoomLog("valve")
    steady_days(eco, [50], target=12.0)               # Soll unter 15 °C zählt nicht
    assert room_stats(eco, T0 + 86400).steady is None


def walls(**rooms):
    return {name: RoomStats("wall", 3, rise, minutes, not_reached, steady) for name, (rise, minutes, not_reached, steady) in rooms.items()}


def test_slow_room_gets_plus_10():
    stats = walls(a=(1.0, 100, 0.0, 30), b=(1.0, 110, 0.0, 30), c=(0.6, 200, 0.0, 30), d=(1.0, 100, 1.0, 30))
    out = suggest(stats, {"a": 80, "b": 80, "c": 80, "d": 95})
    assert (out["c"].delta, out["c"].reason) == (10, "slow")
    assert (out["d"].delta, out["d"].reason) == (5, "not_reached")      # höchstens 100
    assert out["a"].delta == 0 and out["a"].reason is None


def test_fast_room_gets_minus_10_not_below_30():
    stats = walls(a=(1.0, 100, 0.0, 30), b=(1.0, 100, 0.0, 30), c=(2.0, 40, 0.0, 30), d=(2.0, 40, 0.0, 30), e=(1.0, 100, 0.0, 30))
    out = suggest(stats, {"a": 100, "b": 100, "c": 70, "d": 35, "e": 100})
    assert (out["c"].delta, out["c"].reason) == (-10, "fast")
    assert out["d"].delta == -5                                           # nicht unter 30
    nothing = suggest(stats, {"a": 100, "b": 100, "c": 70, "d": 30, "e": 100})
    assert nothing["d"].delta == 0


def test_room_at_100_and_slow_throttles_fast_and_hints_check_supply():
    stats = walls(a=(1.0, 100, 0.0, 30), b=(1.0, 100, 0.0, 30), slow=(0.5, 220, 0.0, 30), quick=(1.3, 80, 0.0, 30))
    out = suggest(stats, {"a": 100, "b": 100, "slow": 100, "quick": 100})
    assert out["slow"].delta == 0 and out["slow"].hint == "check_supply"
    assert (out["quick"].delta, out["quick"].reason) == (-10, "relieve")  # schneller als der Median
    assert out["a"].delta == 0


def test_oversupplied_hint():
    stats = {k: RoomStats("valve", 0, None, None, None, v) for k, v in {"a": 30, "b": 35, "c": 5}.items()}
    out = suggest(stats, {"a": 100, "b": 100, "c": 100})
    assert out["c"].hint == "oversupplied"
    assert (out["c"].delta, out["c"].reason) == (0, None)              # nur Hinweis (Entwurf)


def test_wall_rules_need_three_wall_rooms():
    stats = walls(a=(1.0, 100, 0.0, None), b=(0.5, 300, 0.0, None))
    stats["c"] = RoomStats("valve", 0, None, None, None, 30)
    out = suggest(stats, {"a": 100, "b": 80, "c": 100})
    assert out["b"].delta == 0 and out["b"].hint == "learning"


def test_only_valve_rooms_use_steady_rules():
    stats = {k: RoomStats("valve", 0, None, None, None, v) for k, v in {"a": 30, "b": 32, "c": 28, "d": 70}.items()}
    out = suggest(stats, {"a": 100, "b": 100, "c": 100, "d": 80})
    assert (out["d"].delta, out["d"].reason) == (10, "steady_high")
    assert all(out[k].delta == 0 for k in "abc")


def test_less_than_three_rooms_learning():
    stats = {k: RoomStats("valve", 0, None, None, None, v) for k, v in {"a": 30, "b": 90}.items()}
    out = suggest(stats, {"a": 100, "b": 80})
    assert all(s.hint == "learning" and s.delta == 0 for s in out.values())


def test_old_data_older_than_7_days_ignored():
    log = RoomLog("wall")
    heat_up(log)
    steady_days(log, [40], start=T0 + 3600 * 6)
    st = room_stats(log, T0 + 8 * 86400)
    assert st.events == 0 and st.rise is None and st.steady is None
    assert room_stats(log, T0 + 86400).events == 1
    assert room_stats(log, T0 + 86400, since=T0 + 3600).events == 0      # nur Daten nach dem letzten Schritt


DAY = 86400.0


def test_one_step_per_week():
    c = RoomControl()
    assert c.may_step(T0) is None and c.since() == 0.0
    c.record(T0, 100, 90, "auto", "fast")
    assert c.may_step(T0 + 6 * DAY) == "week"
    assert c.may_step(T0 + 7 * DAY) is None
    assert c.since() == T0


def test_pendulum_freezes():
    c = RoomControl()
    c.record(T0, 100, 90, "auto", "fast")
    c.record(T0 + 8 * DAY, 90, 100, "auto", "slow")       # Gegenrichtung innerhalb 28 Tagen
    assert c.frozen is True
    assert c.may_step(T0 + 60 * DAY) == "frozen"
    c.unfreeze()
    assert c.may_step(T0 + 60 * DAY) is None
    d = RoomControl()
    d.record(T0, 100, 90, "auto", "fast")
    d.record(T0 + 29 * DAY, 90, 100, "auto", "slow")      # später: kein Pendeln
    assert d.frozen is False


def test_manual_locks_28_days():
    c = RoomControl()
    c.manual(T0)
    assert c.may_step(T0 + 27 * DAY) == "manual"
    assert c.may_step(T0 + 28 * DAY) is None


def test_excluded_blocks():
    c = RoomControl()
    c.excluded = True
    assert c.may_step(T0) == "excluded"


def test_history_keeps_20_and_roundtrip():
    c = RoomControl()
    for n in range(25):
        c.record(T0 + n * 30 * DAY, 100, 90, "manual_apply", "fast")
    assert len(c.steps) == 20 and c.steps[-1]["t"] == T0 + 24 * 30 * DAY
    c.manual(T0)
    back = RoomControl.from_dict(c.to_dict())
    assert back.to_dict() == c.to_dict()


# --- Fixes nach dem Gesamtreview ---------------------------------------------------------------


def test_restart_keeps_the_running_day_whole():
    log = RoomLog("valve")
    for i in range(6):
        log.observe(obs(T0 + i * 600, valve=80))
    back = RoomLog.from_dict(log.to_dict())
    for i in range(6, 12):
        back.observe(obs(T0 + i * 600, valve=20))
    days = back.days()
    assert len(days) == 1 and days[0][0] == "2026-12-20" and days[0][1] == 50


def test_steady_day_needs_a_heating_house():
    log = RoomLog("valve")
    for i in range(6):
        log.observe(obs(T0 + i * 600, valve=80, others=False))   # niemand sonst heizt
    for i in range(6, 12):
        log.observe(obs(T0 + i * 600, valve=80, outdoor=18.0))   # warm draußen
    assert log.days() == []


def test_oversupplied_is_a_hint_only():
    stats = {k: RoomStats("valve", 0, None, None, None, v) for k, v in {"a": 40, "b": 30, "c": 30, "d": 5}.items()}
    out = suggest(stats, {k: 100 for k in stats})
    assert (out["d"].delta, out["d"].hint) == (0, "oversupplied")


def test_no_steady_steps_while_the_house_barely_heats():
    stats = {k: RoomStats("valve", 0, None, None, None, v) for k, v in {"a": 70, "b": 5, "c": 9, "d": 12}.items()}
    out = suggest(stats, {k: 100 for k in stats})
    assert all(s.delta == 0 for s in out.values())


def test_step_never_goes_the_wrong_way():
    from custom_components.eq3_max.balancing import _step

    assert _step(20, -10) == 0
    assert _step(25, -10) == 0
    assert _step(100, 10) == 0


def test_house_medians_match_suggest():
    stats = walls(a=(1.2, 100, 0.0, 30), b=(2.1, 60, 0.0, 40), c=(3.4, 30, 0.0, 20))
    assert house_medians(stats) == (2.1, 30)
    few = walls(a=(1.2, 100, 0.0, 30), b=(2.1, 60, 0.0, 40))
    assert house_medians(few) == (None, None)                         # unter drei Räumen kein Vergleich
    cold = {k: RoomStats("valve", 0, None, None, None, v) for k, v in {"a": 5, "b": 10, "c": 12}.items()}
    assert house_medians(cold) == (None, None)                        # das Haus heizt kaum
