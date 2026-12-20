# What's new

The main additions of the last versions – all details in the [changelog](changelog.md).

## 0.14 – House card, device swap and hydraulic balancing

| New | What for | More |
|---|---|---|
| **House card** | all MAX! rooms by area on one dashboard card, with current and target temperature, valve, open windows and low batteries; sets the house or single areas to away and shows who has not acknowledged yet – without admin rights too; requested by Black2Jack77 | [Thermostat card](handbuch/karte.md#house-card) |
| **Admin card** | the "eQ-3 MAX!" panel as a card in a dashboard of your own, for admins | [Thermostat card](handbuch/karte.md#admin-card) |
| **Replace a device** | replace a broken thermostat, window contact or eco button in one step by a freshly paired device; name, area, settings, links and entity IDs stay; requested by lpaolini | [Pairing devices](handbuch/anlernen.md#replacing-a-device) |
| **Hydraulic balancing light** | compares how fast the rooms warm up and throttles the fast ones via "valve maximum"; off, suggestions only or automatic; with an animated graphic of the house on the panel and as a card; idea by Hansjshx | [Hydraulic balancing](handbuch/abgleich.md) |
| **Silent radiators save airtime** | a radiator thermostat that no longer answers the virtual wall thermostat gets the room temperature less often | [Virtual devices](handbuch/virtuelle-geraete.md) |

## 0.13 – ESP32 as radio module

| New | What for | More |
|---|---|---|
| **Settings read from the device** (0.13.1) | eq3_max asks the device for unknown settings and missing week programs instead of guessing factory settings; only if a device does not answer, a repair helps | [Configuration](handbuch/konfiguration.md) |
| **Week preview while editing** (0.13.1) | the week bars show dashed what is about to be written – contributed by Hansjshx | [Thermostat card](handbuch/karte.md) |
| **Easier-to-read card** (0.13.1) | battery and radio faults as a note with text instead of red controls, bigger buttons | [Thermostat card](handbuch/karte.md) |
| **ESP32 + CC1101 as radio module** | a home-built radio module for a few euros, connected over Wi-Fi like a flashed Cube; ESPHome component `eq3_max_radio` from this repository, examples for DevKit, S3 and ESP32-CAM | [Building an ESP32 radio module](loslegen/esp32-funkmodul.md) |
| **Virtual wall thermostat without USB** | as main module the ESP acknowledges for the virtual devices itself – so the virtual wall thermostat works over Wi-Fi too | [Virtual devices](handbuch/virtuelle-geraete.md) |
| **Comparison with esphome-max** | which ESP route suits whom | [Comparison](vergleich.md) |

## 0.12 – Moving from the MAX! Cube

| New | What for | More |
|---|---|---|
| **Moving from the MAX! Cube** | `cube_export.py` reads devices, rooms, configuration and week programs from the Cube with original firmware; then flash the Cube with a-culfw, no device paired again; entity IDs of the "MAX! Cube" integration stay | [From the MAX! Cube](umstieg/cube.md) |
| **Cube assistant** | `cube_flash.py` leads through export, flashing with a-culfw and the check in the browser | [Flashing the MAX! Cube](loslegen/cube-flashen.md) |
| **Heat demand and blueprints** | `sensor.eq3_max_waermebedarf` shows how much heat the house needs; ready-made blueprints switch the heat source by it, set back while away and handle vacations | [Blueprints](handbuch/blaupausen.md) |
| **Reception overview** | which devices are received poorly and which radio module hears them better | [Panel](handbuch/seite.md) |
| **Dutch** | setup, entities, messages, the “eQ-3 MAX!” panel, the thermostat card and the whole documentation in Dutch | [Home](index.md) |
| **Takeover from MassiPi/maxcube** (0.12.1) | valve sensor and link error of this reworked “MAX! Cube” integration are taken over too, entity ID and history stay | [From the MAX! Cube](umstieg/cube.md) |
| **Comparison** (0.12.1) | eq3_max next to the “MAX! Cube” integration and MAX-via-Cul | [Comparison](vergleich.md) |

## 0.11 – Thermostat card included

![Thermostat card](assets/karte/card-kompakt-en-light.png#only-light)
![Thermostat card](assets/karte/card-kompakt-en-dark.png#only-dark)

| New | What for | More |
|---|---|---|
| **The thermostat card ships with the integration** | nothing to install separately; the integration enters the card as a dashboard resource itself, always in the matching version | [Thermostat card](handbuch/karte.md) |
| **Icons from Home Assistant** | an icon of your own (say, for underfloor heating) and "Show as" door or garage door appear on the panel and in the card | [Panel](handbuch/seite.md) |
| **Collapse and arrange areas** | sort the "eQ-3 MAX!" panel to match your home, keep only the rooms open on the phone that you need | [Panel](handbuch/seite.md) |
| **"Radio module waiting for airtime"** | shows whether the integration holds back or the radio module itself refuses | [Panel](handbuch/seite.md) |
| **Moving from FHEM** (0.11.2, 0.11.4) | `fhem_export.py` creates the export file including configuration and week programs; those who already moved fetch the programs with `eq3_max.import_week_profile` | [From FHEM](umstieg/fhem.md) |

!!! info "Card installed through HACS so far?"
    Remove it there and reload the integration – nothing changes in the dashboards. Until
    then the old card stays in use, and Repairs shows a hint.

## 0.10 – Virtual devices and less airtime

| New | What for | More |
|---|---|---|
| **Virtual window contact** | any contact in Home Assistant (e.g. Zigbee) reports "open" straight to the thermostats | [Virtual devices](handbuch/virtuelle-geraete.md) |
| **Virtual wall thermostat** | any temperature sensor regulates a room like a real wall thermostat | [Virtual devices](handbuch/virtuelle-geraete.md) |
| **Auto and manual as on the device** | a target in auto mode applies until the next switching point, in manual mode for good | [Operation](handbuch/bedienung.md) |
| **Less airtime** (0.10.1) | unchanged days of the week program are not sent again; the airtime survives a restart | [Actions](handbuch/aktionen.md#eq3_maxset_week_profile) |
| **Installation through the HACS search** | eq3_max is in the HACS default catalog | [Installation](loslegen/installation.md) |

## 0.9 – More overview on the panel

| New | What for |
|---|---|
| **View the queue** | which command is on air right now and what is still waiting |
| **Warning while pairing** | a device still paired to another central is recognised |
| **Cancel link jobs** | a stuck job can be withdrawn |
| **"On"/"Off" instead of 30.5/4.5 °C** | optionally like on the devices' display |
| **Takeover only after confirmation** | entities of Homegear or max_cul are taken over only after a repair is confirmed |

## 0.8 – Rooms like the Cube

| New | What for | More |
|---|---|---|
| **Presets comfort and eco** | one click to the set comfort or eco temperature, like the buttons on the device | [Operation](handbuch/bedienung.md#presets) |
| **Group id** | a target sent to the wall thermostat reaches the whole room in one telegram | [Links](handbuch/verknuepfungen.md#group-id-from-080) |
| **Room values** | comfort, eco, window and boost apply to all thermostats of a room | [Device configuration](handbuch/konfiguration.md) |
| **Display set/current on the wall thermostat** | the display shows the current temperature | [Device configuration](handbuch/konfiguration.md) |
| **Poll the current temperature** | radiators report their temperature regularly – for history graphs | [Device configuration](handbuch/konfiguration.md#poll-the-current-temperature-from-080) |
| **Permissions** | device settings and week programs lockable for users without admin rights | [Who may do what](handbuch/dienste.md#who-may-do-what-from-080) |
| **Thermostat card of its own** | valve, battery, radio and window at a glance, settings and week program in a pop-up | [Thermostat card](handbuch/karte.md) |
