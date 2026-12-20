"""Hydraulic balancing light (#30): how fast each MAX! room heats, and what "ventil_max"
(maximum valve opening) to suggest for it.

Pure calculation, no Home Assistant: the manager (balancing_manager.py) feeds one
`Observation` per room on every device update and keeps the JSON state of `RoomLog` and
`RoomControl` in a store. The rules follow Hansjshx's proposal in #30 (own implementation),
extended by the steady valve position, which also works without setpoint jumps.

Two kinds of rooms: "wall" (a real or virtual wall thermostat reports the room temperature
all the time) records heat-up events and the steady valve; "valve" (radiator thermostats
only: their temperature comes only shortly after a setpoint change, and from the radiator)
records the steady valve only.
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import median
from typing import Any

# --- heat-up events -----------------------------------------------------------------------
# A setpoint rise of at least this (K), from above OLD_MIN to at least NEW_MIN (°C), with
# the room more than BELOW (K) under the new setpoint, starts an event.
RISE_MIN_K = 1.0
OLD_MIN_C = 6.0
NEW_MIN_C = 15.0
BELOW_K = 0.2
# Observed this long (s).
EVENT_S = 4 * 3600.0
# A window open this long (s) before the jump spoils it (the room is still cold from it).
PRE_WINDOW_S = 1800.0
# An event cut by the next setpoint change counts if it reached its target or ran this long (s).
MIN_CUT_S = 3600.0
# "At the limit": valve at least ventil_max − this (%).
LIMIT_MARGIN = 3
# Warm outside (°C): heating hardly works, the event says nothing.
OUTDOOR_MAX_C = 15.0
# Events kept per room.
KEEP_EVENTS = 20
# A room "heats" from this mean valve (%): someone else must heat during an event, otherwise
# the boiler is off (summer, fault) and the room's slowness is not its own.
HEATING_VALVE = 10.0

# --- steady valve -------------------------------------------------------------------------
# Daily mean valve while the room is meant to be warm (target ≥ NEW_MIN), without window
# times and without the first hours of a heat-up event.
STEADY_SKIP_S = 3 * 3600.0
KEEP_DAYS = 14
# Statistics look back this far (s).
LOOKBACK_S = 7 * 86400.0

# --- suggestions --------------------------------------------------------------------------
MIN_ROOMS = 3
STEP_PCT = 10
MIN_LIMIT = 30
MAX_LIMIT = 100
SLOW_FACTOR = 1.5
NOT_REACHED_SHARE = 0.5
STEADY_HIGH_FACTOR = 1.6
STEADY_HIGH_MIN = 60.0
FAST_RISE_FACTOR = 1.4
FAST_TIME_FACTOR = 0.6
STEADY_LOW_FACTOR = 0.5
OVERSUPPLIED_VALVE = 8.0
# Steady valve rules only when the median room has its valve open at least this far (%).
STEADY_HOUSE_MIN = 15


@dataclass
class Observation:
    """One look at a room: target/measured of the leading thermostat, mean valve and
    smallest ventil_max of its radiators."""

    t: float
    day: str
    target: float | None
    measured: float | None
    valve: float | None
    limit: int
    mode: str  # auto | manual | temporary | boost | off
    window: bool
    others_heating: bool
    outdoor: float | None = None
    window_temperature: float | None = None


class RoomLog:
    """What one room did: closed heat-up events and (Task 2) daily mean valves."""

    def __init__(self, kind: str) -> None:
        self.kind = kind
        self.events: list[dict[str, Any]] = []
        self._event: dict[str, Any] | None = None
        self._last_target: float | None = None
        self._window_at: float | None = None
        # [day, mean valve, time of the day's last sample]
        self.day_valves: list[list[Any]] = []
        self._day: list[Any] | None = None  # [day, sum, n, last t]
        self._event_started: float | None = None

    # -- feeding --
    def observe(self, obs: Observation) -> None:
        if obs.window:
            self._window_at = obs.t
            self._event = None
        if self.kind == "wall":
            self._observe_event(obs)
        self._observe_day(obs)
        if obs.target is not None:
            self._last_target = obs.target

    def _observe_event(self, obs: Observation) -> None:
        prev = self._last_target
        jumped = prev is not None and obs.target is not None and obs.target != prev
        if jumped and self._event is not None:
            self._close(obs.t, cut=True)
        if jumped and prev is not None and self._starts(prev, obs):
            self._event_started = obs.t
            self._event = {
                "t": obs.t, "start": obs.measured, "target": obs.target, "last": obs.measured,
                "rise": None, "reached_t": None, "valve_sum": 0.0, "valve_n": 0, "limit_n": 0, "others": False,
            }
        ev = self._event
        if ev is None:
            return
        if obs.mode in ("boost", "off"):
            self._event = None
            return
        elapsed = obs.t - ev["t"]
        if obs.valve is not None:
            ev["valve_sum"] += obs.valve
            ev["valve_n"] += 1
            if obs.valve >= obs.limit - LIMIT_MARGIN:
                ev["limit_n"] += 1
        ev["others"] = ev["others"] or obs.others_heating
        if obs.measured is not None:
            ev["last"] = obs.measured
            if ev["rise"] is None and elapsed >= 3600:
                ev["rise"] = (obs.measured - ev["start"]) / (elapsed / 3600)
            if ev["reached_t"] is None and obs.measured >= ev["target"] - BELOW_K:
                ev["reached_t"] = obs.t
        if elapsed >= EVENT_S:
            self._close(obs.t, cut=False)

    def _observe_day(self, obs: Observation) -> None:
        if self._day is not None and self._day[0] != obs.day:
            self._push_day()
        if obs.valve is None or obs.window or obs.target is None or obs.target < NEW_MIN_C:
            return
        # Only while the house heats: another room's valve open, not warm outside (summer,
        # boiler off, spring sun would skew the steady valve).
        if not obs.others_heating or (obs.outdoor is not None and obs.outdoor >= OUTDOOR_MAX_C):
            return
        if self._event_started is not None and obs.t - self._event_started < STEADY_SKIP_S:
            return
        if self._day is None:
            self._day = [obs.day, 0.0, 0, obs.t]
        self._day[1] += obs.valve
        self._day[2] += 1
        self._day[3] = obs.t

    def _push_day(self) -> None:
        day, total, n, last = self._day  # type: ignore[misc]
        self._day = None
        if n:
            self.day_valves.append([day, round(total / n, 1), last])
            del self.day_valves[:-KEEP_DAYS]

    def days(self) -> list[list[Any]]:
        """Closed days and the running one."""
        out = list(self.day_valves)
        if self._day is not None and self._day[2]:
            out.append([self._day[0], round(self._day[1] / self._day[2], 1), self._day[3]])
        return out

    def _starts(self, prev: float, obs: Observation) -> bool:
        target = obs.target
        if target is None or obs.measured is None:
            return False
        if target - prev < RISE_MIN_K or prev <= OLD_MIN_C or target < NEW_MIN_C:
            return False
        if obs.measured >= target - BELOW_K:
            return False
        if obs.window_temperature is not None and prev == obs.window_temperature:
            return False  # back from the window-open temperature: a closed window, no heat-up
        if self._window_at is not None and obs.t - self._window_at <= PRE_WINDOW_S:
            return False
        if obs.mode in ("boost", "off"):
            return False
        return obs.outdoor is None or obs.outdoor < OUTDOOR_MAX_C

    def _close(self, now: float, *, cut: bool) -> None:
        ev, self._event = self._event, None
        if ev is None or not ev["others"]:
            return
        elapsed = now - ev["t"]
        reached_t = ev["reached_t"]
        if cut and reached_t is None and elapsed < MIN_CUT_S:
            return
        rise = ev["rise"]
        if rise is None and elapsed > 0 and ev["last"] is not None:
            rise = (ev["last"] - ev["start"]) / (elapsed / 3600)
        if reached_t is not None:
            minutes, reached = round((reached_t - ev["t"]) / 60), True
        else:
            # Cut before its time and not there yet: unknown, not "not reached".
            minutes, reached = None, (None if cut else False)
        n = ev["valve_n"]
        self.events.append({
            "t": ev["t"],
            "rise": None if rise is None else round(rise, 3),
            "minutes": minutes,
            "reached": reached,
            "valve": round(ev["valve_sum"] / n, 1) if n else None,
            "at_limit": round(ev["limit_n"] / n, 3) if n else None,
        })
        del self.events[:-KEEP_EVENTS]

    # -- storage --
    def to_dict(self) -> dict[str, Any]:
        # The running day separately: restored as running, not as a closed day of its own.
        return {"kind": self.kind, "events": [dict(e) for e in self.events], "days": [list(d) for d in self.day_valves],
                "day": list(self._day) if self._day is not None else None}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RoomLog:
        """A restart drops a running event: its start is no longer known for sure."""
        log = cls(data.get("kind", "wall"))
        log.events = [dict(e) for e in data.get("events", [])][-KEEP_EVENTS:]
        log.day_valves = [list(d) for d in data.get("days", [])][-KEEP_DAYS:]
        day = data.get("day")
        if isinstance(day, list) and len(day) == 4:
            log._day = list(day)
        return log


@dataclass
class RoomStats:
    kind: str
    events: int
    rise: float | None  # K/h in the first hour, median
    minutes: float | None  # to target, median of the events that reached it
    not_reached: float | None  # share of events that did not reach the target
    steady: float | None  # median daily valve (%)


def _median(values: list[float]) -> float | None:
    return median(values) if values else None


def room_stats(log: RoomLog, now: float, since: float = 0.0) -> RoomStats:
    """Medians of the last 7 days, only data after `since` (the room's last step)."""
    start = max(since, now - LOOKBACK_S)
    events = [e for e in log.events if e["t"] >= start]
    known = [e for e in events if e.get("reached") is not None]
    return RoomStats(
        kind=log.kind,
        events=len(events),
        rise=_median([e["rise"] for e in events if e.get("rise") is not None]),
        minutes=_median([e["minutes"] for e in events if e.get("minutes") is not None]),
        not_reached=(sum(1 for e in known if e["reached"] is False) / len(known)) if known else None,
        steady=_median([d[1] for d in log.days() if d[2] >= start]),
    )


@dataclass
class Suggestion:
    delta: int  # change of ventil_max (%), 0 = none
    reason: str | None  # not_reached | slow | steady_high | fast | steady_low | relieve
    hint: str | None = None  # check_supply | oversupplied | learning


def _step(limit: int, delta: int) -> int:
    """The change that keeps limit within 30..100; never against the wanted direction."""
    change = max(MIN_LIMIT, min(MAX_LIMIT, limit + delta)) - limit
    return change if change * delta > 0 else 0


def house_medians(stats: dict[str, RoomStats]) -> tuple[float | None, float | None]:
    """The house's median heat-up rate and steady valve, as the suggestions compare them:
    rise among at least three wall rooms with events, steady valve among at least three rooms
    and only while the house really heats (STEADY_HOUSE_MIN)."""
    walls = [s.rise for s in stats.values() if s.kind == "wall" and s.events and s.rise is not None]
    med_rise = _median(walls) if len(walls) >= MIN_ROOMS else None
    steadies = [s.steady for s in stats.values() if s.steady is not None]
    med_steady = _median(steadies) if len(steadies) >= MIN_ROOMS else None
    if med_steady is not None and med_steady < STEADY_HOUSE_MIN:
        med_steady = None  # the house hardly heats: steady valves say nothing
    return med_rise, med_steady


def suggest(stats: dict[str, RoomStats], limits: dict[str, Any]) -> dict[str, Suggestion]:
    """Compare each room with the median of all rooms. Heat-up rules only among at least
    three wall rooms with events, steady valve rules among at least three rooms with days
    and only while the house really heats (median steady valve at least STEADY_HOUSE_MIN).

    `limits` per room: one ventil_max, or (lowest, highest) of its radiators: opening
    goes by the lowest, throttling by the highest."""
    walls = {k: s for k, s in stats.items() if s.kind == "wall" and s.events and s.rise is not None}
    wall_cmp = len(walls) >= MIN_ROOMS
    med_rise, med_steady = house_medians(stats)
    med_min = _median([s.minutes for s in walls.values() if s.minutes is not None]) if wall_cmp else None
    steadies = {k: s.steady for k, s in stats.items() if s.steady is not None}

    def bounds(room: str) -> tuple[int, int]:
        lim = limits.get(room, MAX_LIMIT)
        return (int(lim[0]), int(lim[1])) if isinstance(lim, (tuple, list)) else (int(lim), int(lim))

    def wall_rules(room: str) -> bool:
        return wall_cmp and room in walls

    def steady_rules(room: str) -> bool:
        return med_steady is not None and room in steadies

    def up_reason(room: str, s: RoomStats) -> str | None:
        if wall_rules(room):
            if s.not_reached is not None and s.not_reached > NOT_REACHED_SHARE:
                return "not_reached"
            if med_min and s.minutes is not None and s.minutes > SLOW_FACTOR * med_min:
                return "slow"
        if steady_rules(room) and s.steady >= STEADY_HIGH_MIN and s.steady > STEADY_HIGH_FACTOR * med_steady:  # type: ignore[operator]
            return "steady_high"
        return None

    def down_reason(room: str, s: RoomStats) -> str | None:
        if wall_rules(room) and med_rise and med_min and s.rise is not None and s.minutes is not None:
            if s.rise > FAST_RISE_FACTOR * med_rise and s.minutes < FAST_TIME_FACTOR * med_min:
                return "fast"
        if steady_rules(room) and s.steady < STEADY_LOW_FACTOR * med_steady:  # type: ignore[operator]
            return "steady_low"
        return None

    out: dict[str, Suggestion] = {}
    saturated = False
    for room, s in stats.items():
        low, high = bounds(room)
        hint = "oversupplied" if s.steady is not None and s.steady < OVERSUPPLIED_VALVE else None
        if not wall_rules(room) and not steady_rules(room):
            out[room] = Suggestion(0, None, "learning")
            continue
        up, down = up_reason(room, s), down_reason(room, s)
        if hint == "oversupplied" and down == "steady_low":
            down = None  # a hardly open valve is a hint, not a reason to throttle further
        if up and down:
            out[room] = Suggestion(0, None, hint)  # contradicting signals: no step
        elif up:
            if low >= MAX_LIMIT:
                saturated = True
                out[room] = Suggestion(0, up, "check_supply")
            else:
                out[room] = Suggestion(_step(low, STEP_PCT), up, hint)
        elif down:
            out[room] = Suggestion(_step(high, -STEP_PCT), down, hint)
        else:
            out[room] = Suggestion(0, None, hint)
    if saturated:
        # A room at 100 % that is still slow gets more water only when others take less:
        # rooms quicker than the median give some away.
        for room, s in stats.items():
            cur = out[room]
            if cur.delta or cur.reason:
                continue
            quicker = (wall_rules(room) and med_rise and med_min and s.rise is not None and s.minutes is not None
                       and s.rise > med_rise and s.minutes < med_min)
            if quicker:
                out[room] = Suggestion(_step(bounds(room)[1], -STEP_PCT), "relieve", cur.hint)
    return out


# --- brakes -------------------------------------------------------------------------------
WEEK_S = 7 * 86400.0
PENDULUM_S = 28 * 86400.0
MANUAL_LOCK_S = 28 * 86400.0
KEEP_STEPS = 20


class RoomControl:
    """What may happen to a room: one step a week, frozen after swinging back and forth,
    locked after a change by hand, or excluded altogether. Keeps the last changes."""

    def __init__(self) -> None:
        self.steps: list[dict[str, Any]] = []
        self.frozen = False
        self.manual_until = 0.0
        self.excluded = False

    def may_step(self, now: float) -> str | None:
        """Why the room may not change now, or None."""
        if self.excluded:
            return "excluded"
        if self.frozen:
            return "frozen"
        if now < self.manual_until:
            return "manual"
        if self.steps and now - self.steps[-1]["t"] < WEEK_S:
            return "week"
        return None

    def since(self) -> float:
        """Only data after the last step count."""
        return self.steps[-1]["t"] if self.steps else 0.0

    def record(self, now: float, old: int, new: int, source: str, reason: str | None) -> None:
        direction = (new > old) - (new < old)
        for step in reversed(self.steps):
            if now - step["t"] > PENDULUM_S:
                break
            before = (step["new"] > step["old"]) - (step["new"] < step["old"])
            if before and direction and before != direction:
                self.frozen = True
                break
        self.steps.append({"t": now, "old": old, "new": new, "source": source, "reason": reason})
        del self.steps[:-KEEP_STEPS]

    def manual(self, now: float) -> None:
        self.manual_until = now + MANUAL_LOCK_S

    def unfreeze(self) -> None:
        self.frozen = False

    def to_dict(self) -> dict[str, Any]:
        return {"steps": [dict(s) for s in self.steps], "frozen": self.frozen,
                "manual_until": self.manual_until, "excluded": self.excluded}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RoomControl:
        c = cls()
        c.steps = [dict(s) for s in data.get("steps", [])][-KEEP_STEPS:]
        c.frozen = bool(data.get("frozen", False))
        c.manual_until = float(data.get("manual_until", 0.0))
        c.excluded = bool(data.get("excluded", False))
        return c
