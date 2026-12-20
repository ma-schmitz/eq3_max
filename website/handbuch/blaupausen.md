# Blueprints

Ready-made automations for the most common cases. Import with the button (opens Home
Assistant), then create an automation from it under **Settings → Automations & scenes →
Blueprints**. The files are in the repository under `blueprints/automation/eq3_max/`.

## Heat source by heat demand

[![Import blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fma-schmitz%2Feq3_max%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Feq3_max%2Fwaermebedarf.yaml)

Switches a boiler, pellet stove, heat pump release or circulation pump on while the radiator
thermostats call for heat and off when they no longer do. It is based on
`sensor.eq3_max_waermebedarf`: the **widest open valve** of all radiator thermostats in percent
(one cold room is enough to need heat).

| Input | Default | Meaning |
|---|---|---|
| Heat source | – | `switch`, `input_boolean` or anything with on/off |
| On from valve opening | 25 % | switch on when a valve is open this far … |
| On after | 5 min | … and stays so this long |
| Off below valve opening | 10 % | switch off when no valve is open this far any more … |
| Off after | 15 min | … and stays so this long |
| Only when | – | extra condition for switching on, e.g. heating season or outdoor temperature |

The two thresholds and delays prevent frequent cycling. After a restart of Home Assistant the
automation decides from the current value.

!!! tip "Attributes of the sensor"
    `mittel` (mean valve opening), `offen` (number of open valves), `thermostate` and
    `bereiche` (widest valve opening per Home Assistant area), `am_limit` (radiators at their
    valve maximum) and `median` (median valve opening), see
    [Hydraulic balancing](abgleich.md#heat-demand-sensor). For one area alone:
    `{{ state_attr('sensor.eq3_max_waermebedarf', 'bereiche')['Living room'] }}` in a
    template sensor.

## Setback while away

[![Import blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fma-schmitz%2Feq3_max%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Feq3_max%2Fabwesenheit.yaml)

Sets the chosen thermostats to **eco** when nobody is home and back when someone returns –
either to the week program (auto) or to the comfort temperature. Presence is a person, a group,
`zone.home` (number of persons at home) or a binary sensor; away means `not_home`, `off` or
`0`. Default: away after 30 minutes.

## Vacation

[![Import blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fma-schmitz%2Feq3_max%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Feq3_max%2Furlaub.yaml)

Create an `input_boolean` (vacation switch) and an `input_datetime` (end) as helpers. Switching
on puts the thermostats to a fixed temperature until the end with
[`eq3_max.set_away`](aktionen.md#eq3_maxset_away). The thermostats return **on their own** at
the end time, even if Home Assistant is not running then. Switching off ends the vacation
early.

## Window through another sensor

No blueprint needed: a [virtual window contact](virtuelle-geraete.md) mirrors any window
sensor (Zigbee, Homematic IP …) and is linked with the thermostats. The thermostats then set
back on their own, without an automation having to run.
