---
title: Building an ESP32 radio module
description: Build guide for an eq3_max radio module made of an ESP32 and a CC1101 – parts, wiring, ESPHome, adding it to eq3_max.
---

# Building an ESP32 radio module

An ESP32 with a CC1101 radio module replaces a stick or Cube: it joins your network over Wi-Fi and,
to eq3_max, speaks the same as a flashed Cube (port 2323). As **main module** it can do more: it
acknowledges for the [virtual devices](../handbuch/virtuelle-geraete.md) itself, so the virtual
wall thermostat works without a USB stick too. The firmware is ESPHome with the component
`eq3_max_radio` from this repository.

**Effort:** about an hour. At most you solder the pin headers; with jumper wires (Dupont cables) no
soldering iron is needed at all.

!!! note "Tested so far: the ESP32-CAM"
    Only an ESP32-CAM was at hand for testing, so that is where the component has proven itself in
    long-term operation. DevKit and S3 use their chip's usual SPI pins and the same component, but are
    not yet tested on the device – feedback welcome in the
    [discussions](https://github.com/ma-schmitz/eq3_max/discussions).

## 1. Parts

| Part | What to look for |
|---|---|
| ESP32 | classic DevKit (ESP32-WROOM), ESP32-S3 (DevKitC-1 and clones, S3-Zero) or ESP32-CAM (AI-Thinker) |
| CC1101 module | the **868 MHz version**. The more common 433 MHz version looks the same but does not receive MAX! – check the print or the listing |
| Antenna | for 868 MHz; a spring or rod antenna usually comes with the module |
| 8 jumper wires | female–female, as short as possible |
| USB power supply and cable | 5 V, a simple phone charger will do |
| ESP32-CAM only: USB serial adapter | for the first flash (the CAM has no USB port) |

## 2. Wiring

![CC1101 to ESP32](../assets/esp32/verkabelung.svg)

| CC1101 | ESP32 DevKit | ESP32-S3 | ESP32-CAM |
|---|---|---|---|
| VCC | 3V3 | 3V3 | 3V3 |
| GND | GND | GND | GND next to IO0 |
| SCK | GPIO18 | GPIO12 | IO14 |
| MOSI | GPIO23 | GPIO11 | IO13 |
| MISO | GPIO19 | GPIO13 | IO12 |
| CSN | GPIO5 | GPIO10 | IO15 |
| GDO0 | GPIO26 | GPIO4 | IO2 |
| GDO2 | not connected | not connected | not connected |

!!! danger "Only 3.3 V to the CC1101"
    Connect the CC1101's VCC to **3V3**, never to 5V – 5 V destroys the module.

- **ESP32-CAM:** on many boards the pin labelled **GND/R** is not ground. Use the GND pin next to
  IO0. Leave camera and SD card out.
- **ESP32-S3:** do not use pins 0, 3, 45, 46 (boot behaviour), 19/20 (USB), 26–37 (flash and PSRAM),
  43/44 (console) and the RGB LED pin. The table above avoids them.
- Keep the jumper wires short and do not run the antenna right along the ESP.

## 3. Flashing the firmware

1. Install the **ESPHome Device Builder** add-on in Home Assistant (or ESPHome on another computer).
2. Create a **new device**, name e.g. `eq3-max-radio`, type matching your board.
3. Paste the content of the matching example:
   [`esp32.yaml`](https://github.com/ma-schmitz/eq3_max/blob/main/esphome/examples/esp32.yaml),
   [`esp32-s3.yaml`](https://github.com/ma-schmitz/eq3_max/blob/main/esphome/examples/esp32-s3.yaml) or
   [`esp32-cam.yaml`](https://github.com/ma-schmitz/eq3_max/blob/main/esphome/examples/esp32-cam.yaml).
   ESPHome fetches the component from this repository itself (`external_components`, `ref: v0.13.1`).
4. Under **Secrets**, enter your Wi-Fi name and password and keys for `api_key` and `ota_password`
   (ESPHome suggests an API key itself when you create a device).
5. **Install.** The first time over USB at your computer ("Plug into this computer"); after that,
   every installation goes over Wi-Fi.
   - **ESP32-CAM:** through the USB serial adapter (TX↔RX, RX↔TX, GND, **5 V to the CAM's 5 V pin**
     – the adapter's 3.3 V output is too weak). For flashing, connect IO0 to GND and press reset
     briefly; remove the bridge afterwards.

Two settings in the examples must stay:

- `reboot_timeout: 0s` under `api:` – otherwise ESPHome restarts the module every 15 minutes while
  it is not added to Home Assistant as an ESPHome device. eq3_max talks over port 2323, not over the
  ESPHome API.
- `power_save_mode: none` for Wi-Fi – keeps the acknowledgements fast (measured: 21 ms after the
  telegram).

## 4. Checking

In the ESPHome log (button **Logs**) you see something like this after the start:

```text
[C][eq3_max_radio]: eq3_max_radio 0.13.1:
[C][eq3_max_radio]:   CC1101-Version: 0x14
[I][eq3_max_radio]: wartet auf eq3_max an Port 2323
```

If it says **"CC1101 antwortet nicht"** (CC1101 does not answer), the wiring is wrong (mostly MISO,
CSN or 3.3 V) or a solder joint on the module is bad. As soon as a thermostat sends, the log (level
DEBUG) shows each telegram with sender, receiver, signal strength and frequency deviation. The
component's messages are in German for now.

The examples also bring the sensor **Uptime** (time since the last start). If it drops to zero in
Home Assistant, the module restarted – for example because of a shaky power supply.

## 5. Adding it to eq3_max

The devices stay paired: the ESP also sends with eq3_max's central address.

- **As an additional radio module** (recommended for trying it out): options → **Radio modules** →
  **"Add network CUL"**, host = IP of the ESP, port 2323. Then assign single devices to the ESP with
  their "Radio module" selection, see [Multiple radio modules](../handbuch/funkmodule.md).
- **As main module:** options → **"Change connection"**, host = IP of the ESP, port 2323. Only then
  does the ESP acknowledge for the virtual devices. The thermostats of a virtual wall thermostat then
  have to be on the main module.

"Search the network" finds the ESP as well. Best give the ESP a fixed IP address in your router.

## Good to know

- **Airtime budget:** the ESP keeps its send credit like a Cube (36 s in reserve, 18 s after a start)
  and refuses to send when it is empty (`LOVF`). Leave eq3_max's brake on.
- **One connection:** the ESP accepts only one connection on port 2323; a new one displaces the old
  one, and eq3_max reconnects by itself.
- **Virtual devices:** as main module the ESP acknowledges from a table that eq3_max sends after
  every connect. It holds up to 32 virtual devices. As an additional module the ESP does not
  acknowledge.
- **Security:** like the Cube, port 2323 has no password. Run the ESP only in your home network.
- **Licence:** the component is MIT like eq3_max. The built firmware contains ESPHome (GPL-3.0); for
  your own use that changes nothing.
- **esphome-max** uses the same hardware but is a system of its own with its own integration; devices
  already paired have to be paired again there. See [Comparison](../vergleich.md).
