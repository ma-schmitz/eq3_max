# Hydraulic balancing light

In many houses one room is warm in twenty minutes and another takes two hours. Often the reason
is simply that one radiator sits close to the pump and gets most of the water. Proper hydraulic
balancing with presettings on the valves, pump and flow temperature is a job for the heating
engineer. eq3_max can do something simpler: it sees how each room behaves and limits the
setting "valve maximum" in the fast rooms. That leaves more water for the slow ones.

This is a rule of thumb, not balancing by heat load. It **only throttles**. A room that gets
too little cannot get more than its valve lets through at 100 %. If a room is fully open and
still stays cold, the page says so and suggests having the flow temperature or the pump checked.
A badly set radiator, a covered thermostat or a radiator that is too small cannot be fixed this
way either, only made visible.

The suggestion and the idea came from Hansjshx in [#30](https://github.com/ma-schmitz/eq3_max/issues/30).

## Switching it on

Settings → Devices & services → eQ-3 MAX! → Configure → Settings, field "Hydraulic balancing
light". There are three positions:

| Position | What happens |
|---|---|
| Off (default) | Nothing is collected and nothing is shown. |
| Suggestions only | The integration collects data. The section "Hydraulic balancing" appears at the bottom of the "eQ-3 MAX!" panel. Something is written only when you press "Apply" and confirm. |
| Automatic | Like "Suggestions only", but the integration also writes the suggestions itself, at night and at most one room per night. "Apply" still works. |

Switching takes effect at once, without a restart. Going from "Automatic" back to "Suggestions
only" or "Off" keeps the collected data and the history. Values already written stay in the
devices; you can set "valve maximum" back at any time in the
[device configuration](konfiguration.md).

In the same form you can pick an **outdoor temperature sensor** (any temperature entity in Home
Assistant). It is optional. With it, heat-ups do not count when it is 15 °C or warmer outside;
the sun then helps and the result is of little use.

## How best to go about it

1. Switch to **Suggestions only** and let the house heat normally for a week. During that time
   most rooms say "Still learning".
2. Then look at the suggestions. Do they match your feeling of which room warms up too fast and
   which too slowly? Take rooms with a stove, a large south-facing window or a door that is always
   open out with "Exclude".
3. Apply single suggestions by hand and watch for a week. After a step, only the data since then
   counts for that room.
4. Once the suggestions make sense, you can switch to **Automatic**. It then goes on slowly: one
   room per night, each room at most once a week.

## The "Balancing" tab on the panel

![Tab "Balancing" with four example rooms on two floors](../assets/abgleich-en.png)

As soon as balancing is switched on, the "eQ-3 MAX!" panel has two tabs at the top: "Devices" and
"Balancing". The panel, and so the tab, is for administrators only. Next to the heading is the
chosen position ("Suggestions only" or "Automatic – one room per night").

On the left a graphic shows how the hot water is spread through the house. If you have set up
floors in Home Assistant and assigned the areas to them, it draws a house in cross-section: the
top floor first, the rooms of each floor side by side, and a riser from the boiler to every
floor. Rooms whose area has no floor are shown at the bottom under "No floor". Without any floors
the graphic shows a pipe run from the boiler to the rooms instead. A room's name is the Home
Assistant area of the wall thermostat or radiator thermostat, without an area the device name.

The graphic moves a little so it can be read without a legend. The water in the pipe to a room
flows wider and faster the higher its "valve maximum" is. The radiator fills faster the faster the
room warms up. The colour of a room says what balancing makes of it: orange is too fast and gets
throttled, blue is too slow and should get more, green fits, grey is still learning or excluded.
Next to it is the suggestion as "−10 %" or "+10 %". If "reduce motion" is switched on in your
operating system, the graphic stays still.

Clicking a room shows it on the right in detail: the room's devices, the figures, the reason, a
small chart and the buttons. The chart shows the heat-up rate of every measured heating cycle
(orange), "valve maximum" as steps (blue) and, dashed, the house median. After a step you can see
there whether the room really warmed up slower or faster afterwards. The label "valve only"
means the room has no wall thermostat and is judged by the valve only (see below); it has no chart.

### Figures

| Shown | Meaning |
|---|---|
| Heat-up: 2.6 K/h · 35 min | Only in rooms with a wall thermostat. Median of the last heat-ups: rise in the first hour in kelvin per hour, and the time until the target was reached. |
| Steady valve: 24 % | How far the room's valves were open on average over the day (median of the days), counted only while the target is at least 15 °C and the house heats. |
| Valve max.: 100 % | The current "valve maximum". If a room has several radiators with different values, the smallest is shown, for a suggestion to throttle the largest. |
| Valve max.: **100 → 90 %** | There is a suggestion: from 100 to 90 %. |

### Reason

Below the figures, one sentence says why balancing suggests something, what it is waiting for or
why it may not act right now. Several sentences can stand together.

| Sentence | Meaning | What to do |
|---|---|---|
| Often does not reach its target – more flow. | More than half of the heat-ups did not reach the target. | Apply the suggestion. |
| Heats up clearly slower than the other rooms – more flow. | Takes more than one and a half times as long to the target as the average. | Apply the suggestion. |
| The valve stays open wider than in the other rooms – more flow. | Steady valve at least 60 % and more than 1.6 times the average. | Apply the suggestion. |
| Heats up clearly faster than the other rooms – less flow. | Rises more than 1.4 times as fast in the first hour and reaches the target in less than 60 % of the time. | Apply the suggestion. |
| Relieves a room that is already fully open – less flow. | Another room needs more but is already at 100 %. This room is faster than average and gives some away. | Apply the suggestion. |
| The valve stays open far less than in the other rooms – less flow. | Steady valve below half of the average. | Apply the suggestion. |
| Already at 100 % and still short of heat: check the flow temperature or the pump. | The valve cannot give more. | Have the flow temperature or pump stage raised, bleed the radiator, check whether the thermostat is covered. |
| Valve hardly open: the radiator is generous for the room. | Steady valve below 8 %. Just a hint. | Nothing, or throttle on purpose. |
| Still learning – 2 heat-ups, 5 days. | Not enough data yet, or fewer than three comparable rooms. | Wait. |
| Valve settings not read yet – they are being requested. | A device of the room has not reported its valve set yet. Without read values, writing would set boost, descaling and offset to factory values. | Wait; the integration requests the set. |
| Excluded from balancing. | Taken out with "Exclude". | "Include" when the room should take part again. |
| Frozen: the last steps went back and forth. | Two steps in opposite directions within 28 days. | Look at the room (window, stove, sun?), then "Unfreeze" or "Exclude". |
| Changed by hand – the automatic mode waits 28 days. | Someone changed "valve maximum" themselves. | Nothing; your value wins. You can still apply by hand. |
| Last step less than a week ago. | The room just had a step. | Wait. |
| Fine – no step needed. | The room is in line with the others. | Nothing. |

### Buttons

| Button | Effect |
|---|---|
| Apply | Shown when there is a suggestion and nothing blocks it; a change by hand only blocks the automatic mode. After the question ("Set 'valve maximum' in … from 100 to 90 %?") the room's radiator thermostats get the new value by radio, one telegram per device. Each device moves 10 % from its own value; one already at the limit gets nothing. Until a device acknowledges, the setting shows as "pending" on its card like any other. |
| Exclude / Include | Takes the room out of balancing or back in. An excluded room does not count in the comparison of the others either. Nothing is sent; data is still collected. |
| Unfreeze | Only for frozen rooms. The room takes part again. |

Below the buttons is the history: the last 20 changes, newest first, with date, old → new,
"automatic" or "by hand", and the reason.

## The dashboard card

![Card "eQ-3 MAX! Balancing" with four example rooms](../assets/abgleich-karte-en.png)

The card "eQ-3 MAX! Balancing" (`custom:eq3-max-balancing-card`) puts the graphic on a dashboard,
also for users without admin rights. It shows the pipe run with all rooms, each room's heat-up
rate as a bar with the house median as a mark, and at the bottom the number of open suggestions.
Nothing can be applied or excluded on the card. Administrators get to the "Balancing" tab of the
panel through "Details" or by clicking a room, which is then selected there. If balancing is off,
the card says where to switch it on.

```yaml
type: custom:eq3-max-balancing-card
title: Balancing       # optional
layout: auto           # optional: pipes (default) or auto = house by floors
entry: 01J…            # optional: only this entry, otherwise all
```

The card fetches the values again every five minutes; they only change after heating cycles anyway.

## What is measured

A room is a MAX! room: a wall thermostat with its radiator thermostats, or a radiator thermostat
without a wall thermostat on its own. Virtual wall thermostats count like real ones. Rooms
without a radiator thermostat do not appear, because there is no valve.

If the room has a wall thermostat, what counts most is how fast it warms up. A heat-up starts
when the target rises by at least 1 K, from above 6 to at least 15 °C, while the room is below
the new target. Typical is the jump from 17 to 21 °C in the morning. The integration measures the
rise in the first hour and the time until the target is reached, for at most four hours. It only
counts when other rooms are heating at the same time, because only then do the radiators compete
for water. A window open in the half hour before or during the heat-up discards it, and so do
boost and a target jump back from the window-open temperature. After a restart of Home Assistant
a running heat-up is dropped; everything else stays.

Without a wall thermostat, a radiator thermostat reports the room temperature too rarely to
measure a heat-up. For these rooms only the **steady valve** counts: how far the valve is open on
average over the day, leaving out the first three hours after a heat-up starts and times with an
open window, and only while another room heats too and it is below 15 °C outside (with an outdoor
sensor). Rooms with a wall thermostat use it as well. If the valve of the middle room is open less
than 15 %, the house hardly heats and the steady valve does not justify a step.

Each room is compared with the median of the others, heat-up figures only among rooms with a
wall thermostat. For that to mean anything, there need to be at least three comparable rooms.
Data older than a week does not count, and after a change only the data since then counts. In
summer, when nothing heats, there are therefore no suggestions from old data either.

## The suggestions

A step is always 10 %, and "valve maximum" stays between 30 and 100 %. Balancing suggests more
flow when a room often does not reach its target, warms up clearly slower than the others, or
its valve is open much wider all the time. Less when it warms up clearly faster or its valve is
open much less all the time. If the signs contradict each other, it suggests nothing.

If a room that needs more is already at 100 %, balancing instead takes 10 % from the rooms that
are faster than average. That helps the cold room in a roundabout way.

## Brakes

There are fixed limits so nothing runs away:

| Brake | Rule |
|---|---|
| One week | At most one step per room in 7 days, whether applied by hand or automatically. |
| Pendulum guard | If a step within 28 days goes the opposite way of the one before, the room is frozen and waits for you. |
| Your change wins | Whoever changes "valve maximum" themselves, in the device configuration or through an action, keeps the automatic mode away from the room for 28 days; "Apply" by hand stays possible. Values written back during a [device swap](anlernen.md) do not count as your own change; the room keeps its data and history. |
| Read values only | The valve set (boost, descaling, valve maximum, offset) always goes out together in one telegram. If its values have not been read from the device yet, nothing is written, so that no real setting is replaced by a factory value. |
| At night and sparingly | The automatic mode writes only between 2 and 5 am (Home Assistant's time zone), one room per night, and only while the room's radio module sent less than 18 s in the last hour, i.e. less than half of the allowed airtime. Rooms short of heat go first. |

## Heat demand sensor

`sensor.eq3_max_waermebedarf` has two attributes for balancing:

| Attribute | Meaning |
|---|---|
| `am_limit` | Names of the radiator thermostats whose valve is open more than 10 % and stands at its "valve maximum" (at most 3 % below). |
| `median` | Median of all valve positions in %. |

Many radiators at the limit hint at a flow temperature that is too low. An example for a
template: `{{ state_attr('sensor.eq3_max_waermebedarf', 'am_limit') | count }}`.

## Diagnostics

The integration's diagnostics (Devices & services → eQ-3 MAX! → ⋮ → Download diagnostics)
contain under `balancing` the position and the whole table with figures, suggestion, lock and
history per room. The collected data itself is in `.storage/eq3_max.balancing.<entry>`.

## Frequently asked questions

**Why does every room still say "Still learning" after days?** It needs at least three rooms with
data. For heat-ups that means three rooms with a wall thermostat whose target jumps in the week
program while other rooms heat too. A house that keeps the same temperature all day only
provides the steady valve.

**A room has a wood stove and gets throttled because of it.** Take it out with "Exclude".
Balancing recognises an open window by itself, but not a stove.

**Can I go back to the old state?** Every old value is in the history. Set "valve maximum" back
in the device configuration; the automatic mode then leaves the room alone for 28 days.

**Does it cost airtime?** Only the writing: one telegram per radiator and step, at most once a
week per room. Measuring only uses what the devices send anyway.
