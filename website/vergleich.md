---
title: Comparison
description: eq3_max compared with the "MAX! Cube" integration, Homegear, FHEM, MAX-via-Cul and esphome-max – which way suits whom.
---

# eq3_max compared

There are several ways to run eQ-3 MAX! devices with Home Assistant. This page compares them as
fairly as possible – as of December 2026. If something is wrong or out of date, please say so in
the [Discussions](https://github.com/ma-schmitz/eq3_max/discussions).

## The ways at a glance

| | Radio hardware | What runs where |
|---|---|---|
| **eq3_max** | CUL stick (USB or network), a MAX! Cube flashed with a-culfw or, from 0.13.0, an ESP32 with CC1101 | One integration in Home Assistant that speaks the MAX! radio protocol itself |
| **"MAX! Cube" (HA core, `maxcube`)** | MAX! Cube with its original eQ-3 firmware | The Cube is the central, Home Assistant polls it over the network |
| **Homegear + `homematic`** | CUL stick | Homegear as a separate service, linked through the legacy `homematic` integration |
| **FHEM** | CUL stick or flashed Cube | FHEM as its own home automation system, Home Assistant at most alongside |
| **[MAX-via-Cul](https://github.com/thnow/MAX-via-Cul)** | CUL/CUNO or a MAX! Cube flashed with a-culfw | One integration in Home Assistant, like eq3_max – a sister project |
| **[esphome-max](https://github.com/sonic1772/esphome-max)** | ESP32 with CC1101 | The radio protocol runs on the ESP, the device logic in an integration of its own in Home Assistant (older variant: everything in the ESPHome configuration) |

## Features

Homegear and FHEM are separate systems with their own tools and are left out here. esphome-max is
left out because it is developing quickly; its README has the current state.

| | eq3_max | MAX! Cube (core) | MAX-via-Cul |
|---|:-:|:-:|:-:|
| Setup in the UI | ✓ | – (YAML) | ✓ |
| Works with the original Cube firmware | – | ✓ | – |
| Pair new devices in Home Assistant | ✓ | – (eQ-3 software) | ✓ |
| Device configuration (comfort, eco, offset, window, boost …) | ✓ | – | ✓ |
| Edit week programs | ✓ | – | ✓ |
| Links between devices | ✓ | – | ✓ |
| Window contact / wall thermostat from any HA sensor | ✓ | – | ✓ |
| Several radio modules with **one** central address | ✓ | – | – (one entry per CUL) |
| Airtime sensor and 1 % brake | ✓ | – | ✓ (send budget) |
| Own panel and dashboard cards (thermostat, house, admin) | ✓ | – | ✓ (several cards) |
| Vacation | away preset, [house card](handbuch/karte.md#house-card) + [blueprint](handbuch/blaupausen.md) | away preset | ✓ (own card) |
| Summer mode (valves open or off) | – | – | ✓ |
| Heat demand sensor | ✓ | – | – |
| Hydraulic balancing (suggestions or automatic) | ✓ | – | – |
| Replace a broken device in one step | ✓ | – | – |
| Languages | EN, DE, NL | HA languages | EN, DE |
| Licence | MIT | Apache 2.0 (HA core) | GPL-3.0 |

## Moving over without re-pairing

MAX! devices remember their central. Whoever pairs them anew has to pair every thermostat and set
up every link again. This is where eq3_max is different:

| Coming from | eq3_max | MAX-via-Cul |
|---|---|---|
| **Homegear** | takes over pairings, links and entity IDs ([guide](umstieg/homegear.md)) | pair again |
| **FHEM** | takes over pairings, links and week programs ([guide](umstieg/fhem.md)) | pair again |
| **MAX! Cube (original)** | reads the Cube, flashes it in the browser, keeps the entity IDs of the "MAX! Cube" integration ([guide](umstieg/cube.md)) – *new in 0.12.0, tested on a real Cube* | pair again |

## Which way suits whom?

- **You run an original MAX! Cube and are happy with it:** the core integration "MAX! Cube" keeps
  working as long as the Cube does. eQ-3 no longer develops MAX!; once the Cube or its software
  fails, there is no way back to it – [moving to eq3_max](umstieg/cube.md) takes your setup along.
- **You come from Homegear, FHEM or a Cube and want to keep your pairings:** eq3_max.
- **You start from scratch with a CUL:** eq3_max and MAX-via-Cul both suit. MAX-via-Cul has
  ready-made cards for week programs, vacation and summer mode; eq3_max has its own panel, the
  thermostat and house card, several radio modules under one address, the heat demand sensor and
  hydraulic balancing light. Try the one
  whose screenshots you like better – both are local and free.
- **You want an ESP32 radio module instead of a stick:** both work. esphome-max is built for the ESP
  from the ground up (GPL-3.0); devices that are already paired have to be reset to factory settings
  and paired again. With eq3_max the ESP (component `eq3_max_radio`, from 0.13.0) is a radio module
  like a stick or a Cube: pairings stay, including the takeover from Homegear, FHEM or the Cube, and
  it can be mixed with other modules. The hardware is the same
  ([build guide](loslegen/esp32-funkmodul.md)).
