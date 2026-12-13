---
title: Keep using eQ-3 MAX!
description: eQ-3 discontinued MAX! and shut down its cloud in July 2023. What that means for the Cube, thermostats and window contacts, and how they keep running locally in Home Assistant.
---

# Keep using eQ-3 MAX!

MAX! radiator thermostats, wall thermostats and window contacts keep working after eQ-3 discontinued the product line. They need no cloud, only a central unit that speaks their radio protocol. This page explains what was discontinued and which ways there are with Home Assistant.

## What eQ-3 discontinued

On 1 July 2020 eQ-3 officially discontinued MAX! and pointed customers to Homematic IP
([press release, German](https://www.presseportal.de/en/download/document/5efc52643e00002dec62ebef-pi-wechsel-max-hmip.pdf)). From it:

- The **MAX! cloud** ran until **1 July 2023**. Since then the app and remote access via eQ-3 no longer work.
- **Local operation and programming from a PC** were to remain possible afterwards, according to eQ-3.
- New devices were sold by ELV only while stocks lasted. Used ones are cheap to find.

So the devices themselves do not expire. What is missing is a maintained central unit.

## The ways with Home Assistant

| You have … | Way | Pair again? |
|---|---|---|
| a MAX! Cube with original firmware and are happy with it | built-in integration "MAX! Cube" (`maxcube`): YAML setup only, no device configuration, no pairing in HA, rated "legacy" in HA | no |
| a MAX! Cube and want everything in Home Assistant | [Moving from the Cube](umstieg/cube.md): the Cube is read out, flashed with a-culfw and then serves eq3_max as its radio module | no |
| Homegear or FHEM | [Moving from Homegear](umstieg/homegear.md) or [from FHEM](umstieg/fhem.md) | no |
| only devices, no central unit (or a broken Cube) | get a [CUL stick](loslegen/hardware.md) or [build an ESP32 radio module](loslegen/esp32-funkmodul.md) and [pair](handbuch/anlernen.md) the devices in eq3_max | yes |

The [comparison](vergleich.md) shows which features each way offers.

## Frequent questions

??? question "The MAX! app shows nothing any more. Is my Cube broken?"
    Probably not. The app ran through eQ-3's cloud, which was shut down in July 2023. The Cube keeps controlling locally and Home Assistant can talk to it, either with the original firmware through the built-in integration or flashed through eq3_max.

??? question "My Cube is broken. Do I have to pair everything again?"
    The devices remember the radio address of their central unit. If the Cube can still be read, [moving from the Cube](umstieg/cube.md) takes this address along and nothing needs to be paired again. If it cannot be read at all, the address is lost: reset the devices and pair them in eq3_max. A nanoCUL on a USB port of the HA box or an ESP32 with CC1101 replaces the Cube.

??? question "Is it still worth it, or should I switch to Homematic IP?"
    Throwing away working MAX! devices is expensive and unnecessary. With eq3_max they run locally, without a cloud or an extra service, with week programs, links and device configuration from Home Assistant. If you move to Homematic IP later anyway, you can run both side by side in Home Assistant and replace room by room.

??? question "Can I buy used MAX! devices?"
    Yes. After a factory reset, used thermostats and window contacts can be [paired](handbuch/anlernen.md) in eq3_max, even if they belonged to another central unit before.
