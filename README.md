**English** · [Deutsch](README.de.md)

# eq3_max

**Everything MAX! can do. And more than the Cube ever could.**
Local in Home Assistant – migration without re-pairing, virtual window contacts and wall
thermostats, multiple radio modules, and from 0.13.0 an ESP32 with CC1101 as radio module.

Home Assistant integration for eQ-3 MAX! via a CUL with culfw: USB stick (e.g. nanoCUL868)
or on the network (a-culfw on a CUN or a flashed MAX! Cube, or from 0.13.0 an ESP32 with CC1101
and the ESPHome component `eq3_max_radio` from this repository).
Replaces Homegear with the legacy `homematic` integration, FHEM (CUL_MAX) or the MAX! Cube with the "MAX! Cube" integration.

![Tour: the "eQ-3 MAX!" panel, reception overview, thermostat card, week program](website/assets/tour-en.gif)

> [!IMPORTANT]
> **New in 0.14.0: house card, device swap and hydraulic balancing light.**
> The dashboard card `eq3-max-overview-card` shows all rooms by area and sets the whole house or
> single areas to away, without admin rights too. A broken thermostat can be replaced in one step
> by a freshly paired one; name, settings, links and entity IDs stay. And if you like, eq3_max
> throttles fast rooms so the slow ones get more water. [House card](https://ma-schmitz.github.io/eq3_max/handbuch/karte/#house-card) ·
> [Replace a device](https://ma-schmitz.github.io/eq3_max/handbuch/anlernen/#replacing-a-device) · [Hydraulic balancing](https://ma-schmitz.github.io/eq3_max/handbuch/abgleich/)
>
> **Since 0.13.0: ESP32 with CC1101 as radio module.**
> A home-built radio module with the ESPHome component `eq3_max_radio` replaces stick or Cube and
> connects over Wi-Fi. As main module it also acknowledges for the virtual devices – so the
> virtual wall thermostat works over Wi-Fi too.
> [Building an ESP32 radio module](https://ma-schmitz.github.io/eq3_max/loslegen/esp32-funkmodul/)
>
> **Since 0.12.0: move from the MAX! Cube – without pairing a single device again.**
> `tools/cube_export.py` reads devices, rooms, configuration and week programs from the Cube with
> eQ-3 firmware, the **Cube assistant** (`tools/cube_flash.py`) flashes it with a-culfw in the
> browser, and eq3_max takes over everything with the same radio address – including the entity
> IDs of the "MAX! Cube" integration. **Tested on a real Cube** (10 devices) – more reports welcome!
> [From the MAX! Cube](https://ma-schmitz.github.io/eq3_max/umstieg/cube/) ·
> [Flashing the MAX! Cube](https://ma-schmitz.github.io/eq3_max/loslegen/cube-flashen/)

Also: settings and week program are **read from the device** (0.13.1), **heat demand** sensor with ready-made [blueprints](https://ma-schmitz.github.io/eq3_max/handbuch/blaupausen/),
**reception overview** on the panel, everything in **Dutch** –
[what's new](https://ma-schmitz.github.io/eq3_max/neu/).

![Thermostat card](website/assets/karte/card-kompakt-en-light.png)

**Documentation:** https://ma-schmitz.github.io/eq3_max/ – installation, migration from Homegear, FHEM or the Cube,
manual and FAQ. Source in the folder `website/` (Material for MkDocs, locally:
`uv venv .venv-docs && uv pip install -p .venv-docs -r requirements_docs.txt &&
.venv-docs/bin/mkdocs serve`).

## Features

- Radiator and wall thermostats as `climate`, valve position as a separate sensor
- Window contacts, eco buttons (as event entities), battery, RSSI, radio errors
- State survives restarts, lost commands are detected and repeated
- Takes over existing pairings from Homegear, FHEM or the MAX! Cube without re-pairing; entity IDs (Homegear,
  "MAX! Cube" integration) after confirmation (repair)
- Airtime sensor and brake at 1 % (36 s per hour, on for new entries)
- Presets "Comfort", "Eco" and "Away" (temporary with end time), factory reset and deleting devices
- A setpoint acts as at the device, depending on the mode: in **Auto** a change holds until the
  next switch point of the week program (the thermostat stays in Auto), in **Heat** (manual)
  permanently; **Away** holds a temperature until the end time, a new setpoint ends it
- Group ids (set per thermostat or for a whole room)
- Own dashboard cards, shipped with the integration: [thermostat card](#thermostat-card) (valve, battery, radio, window, settings and week program in a pop-up),
  [house card](https://ma-schmitz.github.io/eq3_max/handbuch/karte/#house-card) (all rooms, house or areas to away, without admin rights too)
  and [admin card](https://ma-schmitz.github.io/eq3_max/handbuch/karte/#admin-card) (the "eQ-3 MAX!" panel in a dashboard of your own)
- Replace a broken device in one step by a freshly paired one; name, settings, links and entity IDs stay
- [Hydraulic balancing light](https://ma-schmitz.github.io/eq3_max/handbuch/abgleich/), optional: off, suggestions only or automatic
- Permissions: device settings and week programs can be locked for users without admin rights
- Device configuration (comfort/eco temperature, offset, window, boost, decalcification, valve;
  wall thermostat display: set or current temperature), every value explained on hover and with ⓘ
- Poll the current temperature of radiator thermostats at an interval of your choice (for history graphs)
- Create and remove links between devices (window contact, button, wall and radiator thermostat)
- Virtual devices: Home Assistant acts as a window contact or a wall thermostat towards your thermostats, fed by any entity
- CUL via USB or on the network (CUN, flashed Cube, ESP32 with CC1101), switchable in the options
- Several radio modules with one central address (e.g. one per floor); assign devices to
  another module without re-pairing
- The "eQ-3 MAX!" panel in the sidebar: overview, links, device configuration, device swap and hydraulic balancing
- English, German and Dutch: names, messages, dialogs and the panel follow the language of Home Assistant

## Thermostat card

The integration brings its own dashboard card: `custom:eq3-max-thermostat-card`. There is
nothing to install – it is entered as a dashboard resource and arrives in the matching
version with every update.

| Ring – drag to set | Tile |
|---|---|
| ![Ring layout](website/assets/karte/card-ring-en-light.png) | ![Tile layout](website/assets/karte/card-kachel-en-light.png) |

- Current and target temperature, −/+ and the modes manual, auto, comfort, eco, boost, off
- Valve position, battery, radio reception, linked window, operation lock and pending
  commands as symbols
- Settings and the **week program in a pop-up**, without leaving the dashboard
- Three layouts: `kompakt` (compact), `ring` (drag to set the target), `kachel` (tile)
- Optionally an external temperature sensor and a humidity sensor

In the dashboard **Add card → "eQ-3 MAX! Thermostat"** or as YAML:

```yaml
type: custom:eq3-max-thermostat-card
entity: climate.living_room
layout: kompakt      # kompakt | ring | kachel
```

Everything else in the [manual](https://ma-schmitz.github.io/eq3_max/handbuch/karte/). If you
had installed the card separately through HACS: remove it there and reload the integration;
nothing changes in the dashboards.

Two more cards cover the whole house: `custom:eq3-max-overview-card` shows all rooms by area and
sets the house or single areas to away (no admin rights needed), `custom:eq3-max-panel-card`
brings the "eQ-3 MAX!" page into a dashboard of your own, for admins
([manual](https://ma-schmitz.github.io/eq3_max/handbuch/karte/#house-card)).

If some rooms warm up much faster than others, the optional hydraulic balancing light suggests a
"valve maximum" per room or sets it itself at night. An animated graphic on the panel and the card
`custom:eq3-max-balancing-card` show how the hot water is spread through the house
([manual](https://ma-schmitz.github.io/eq3_max/handbuch/abgleich/)).

## Connection (USB or network)

The first setup step asks for the connection:

- **"USB stick"**: serial port from `/dev/serial/by-path/` (38400 baud), as before.
- **"Search the network"**: queries the own network on port 2323 and lists the
  culfw modules to choose from. Home Assistant also reports a flashed MAX! Cube by
  itself under "Discovered".
- **"Network: enter the address (CUN, flashed Cube, ESP32)"**: host and port (default 2323). a-culfw on
  a CUN or on a MAX! Cube flashed with a-culfw speaks the same
  text protocol there as the stick, and so does an ESP32 with CC1101 and the ESPHome component
  `eq3_max_radio` ([Building an ESP32 radio module](https://ma-schmitz.github.io/eq3_max/loslegen/esp32-funkmodul/)).
  Before continuing, `V` is sent; without an answer
  "V …" within 5 s, "No culfw answered (no reply to V)." appears.

After that it continues as usual with central address and device import. The
unique_id remains the central address.

The connection can be changed later under options → "Change connection"
(USB ↔ network or a different port/host) without creating the integration again. It
is checked as during setup; a changed connection reloads the
integration. The connection currently in use is not checked because the
integration holds it; saved unchanged, it stays without a restart. Entries from before this option (without `connection`) count as USB.

Network connection: connection setup with a 10 s timeout, TCP keepalive (a
vanished device is noticed after about 90 s) and TCP_USER_TIMEOUT 120 s where the
system supports it; reconnect every 30 s. Enter only a host name or IP address as host
(no `http://`, no path). When
the watchdog or the fast reopen "reopens" the CUL, only the
TCP connection is closed and re-established. Unlike reopening the stick
(DTR), this does not reset the radio module itself; if that does not help, cut the
device's power. Depending on the build, a-culfw accepts only one TCP client at a time;
other programs on the same port interfere. Line endings `\r\n` and `\n` are
both accepted.

The diagnostics show the type (`usb`/`network`) and target (path or `host:port`), the
repair issue "CUL not reachable" shows the target.

## Multiple radio modules

Under options → "Radio modules" further USB sticks or network CULs can be added, each with
a name. All work with the same central address (like the interfaces in
Homegear). Every device sends through an assigned module, receiving works through all of them;
telegrams heard twice are evaluated once, the signal strength per module is remembered.
The assignment is changed by the entity `select.<device>_funkmodul` ("Radio module") or the
"Radio module" tab on the "eQ-3 MAX!" panel. Nothing happens on the device, pending commands move along.
Every module has its own radio budget and its own repair issue. Details:
`website/handbuch/funkmodule.md`.

## Device configuration

Every thermostat has configuration entities (category "Configuration" on
the device page):

| Key | HT | WT | Range |
|---|---|---|---|
| `komfort`, `eco`, `maximal`, `minimal`, `fenster_temperatur` | yes | yes | 4.5–30.5 °C, step 0.5 |
| `offset` (measurement offset) | yes | yes | −3.5…+3.5 K, step 0.5 |
| `fenster_dauer` | yes | yes | 0–60 min, step 5 |
| `boost_dauer` (select) | yes | – | "0 min" … "60 min" (0, 5, 10, 15, 20, 25, 30, 60) |
| `boost_ventil` | yes | – | 0–100 %, step 5 |
| `entkalkung_tag` (select) | yes | – | Saturday … Friday |
| `entkalkung_stunde` | yes | – | 0–23 |
| `ventil_max`, `ventil_offset` | yes | – | 0–100 % |
| `anzeige` (select, display) | – | yes | set / current temperature; reported by the device |

(HT = radiator thermostat, WT = wall thermostat; the keys stand for comfort, eco, maximum,
minimum, window-open temperature/duration, boost duration/valve, decalcification day/hour,
maximum valve opening and valve offset.)

The entity_ids follow the device, e.g. `number.ht_bad_komfort` or
`select.ht_bad_entkalkung_tag`.

- The devices only accept whole sets (temperatures: telegram 0x11, valve:
  0x12). Changing one value sends the whole set with the other
  stored values.
  Values eq3_max does not know for sure are read from the device a minute
  after the start (0.13.1); if the device does not answer, a change is refused
  and a repair "Settings unknown" offers to write the factory settings.
- Shown is the last acknowledged or read value; a sent but not yet acknowledged one is in the
  attribute `ausstehend` (pending) and is repeated like a set command (next
  status after a failure, after reconnecting and at startup). With several
  quick changes, only the newest set goes out.
- Attribute `quelle` (source): `homegear` (taken over from the export), `werksvorgabe`
  (assumed because unknown), `gemeldet` (read from the device) or `gesetzt` (sent from HA and acknowledged by the device
  – applies to all values of the set).
- Factory defaults after pairing: comfort 21.0, eco 17.0, maximum 30.5,
  minimum 4.5 °C, offset 0.0 K, window 12.0 °C for 15 min, boost 5 min at
  80 %, decalcification Saturday 12:00, valve maximum 100 %, valve offset 0 %.
- Configuration and source are stored in the config entry (and in
  storage); pending sets only in storage. At startup, the
  entry takes precedence over storage for each value.
- The window-open temperature is also the value by which the integration
  tells a reported window-open target temperature from a comfort temperature.
  "Heat" without a remembered manual target temperature uses the
  comfort temperature from the configuration.

## Links

Linked devices talk to each other directly: a window contact reports "open"
to its thermostat, a wall thermostat leads its radiator thermostats. The
services `eq3_max.link` and `eq3_max.unlink` create or remove a link
(telegrams 0x20 AddLinkPartner and 0x21 RemoveLinkPartner, like FHEM
`associate`/`deassociate`).

- Allowed: window contact–radiator thermostat, window contact–wall thermostat,
  wall thermostat–radiator thermostat, radiator thermostat–radiator thermostat,
  eco button–radiator or wall thermostat. Other pairs, a device with
  itself, already linked (or, when unlinking, unlinked) pairs and already
  requested changes are rejected by the service with a message.
- A link always has two directions: each of the two devices gets
  the other as partner and acknowledges this separately. A direction that already
  exists is not sent again.
- The service returns right after queuing. Thermostats get their
  part immediately. Window contacts and eco buttons sleep and only listen for a moment
  after sending themselves. After a window event a contact first reports
  to the central unit, then to each partner thermostat (40–110 ms apart), and with
  unreachable partners again and again for minutes: their part waits until they
  report, and goes out 80 ms after the most recent telegram from or to them without
  wake-up preamble (`Zf`) – one attempt per opportunity, 0.5 s acknowledgement wait;
  if the device sends itself meanwhile, the attempt is abandoned and repeated after the
  next telegram. Never with preamble (`Zs`): after 1 s it always comes
  too late. So press the pairing button briefly (works for both, even if the
  device is already paired), or open and close the window / press the button
  once. A window contact without partners only gets it through the pairing
  button: it then listens a few seconds and the request is retried every 0.5 s. One link
  goes out per press; after that it has a partner and the others follow on the next window
  event (or the next press). Pending requests survive restarts; a
  factory reset of the device discards them.
- Diagnostic sensor `sensor.<base>_verknuepfungen` ("Links") on every device: the state is the
  number of complete links (both directions acknowledged), attribute
  `partner` the names of the partners, attribute `ausstehend` for each unfinished pair
  "<partner>: <state>" with `ausstehend` (queued or in transit),
  "wartet auf Fensterkontakt – bitte Anlerntaste kurz drücken (oder Fenster öffnen und schließen)"
  (waiting for window contact – please press its pairing button briefly (or open and close the window); or "wartet auf
  Eco-Taster – bitte Taster einmal drücken (oder Anlerntaste)", waiting for eco button –
  please press the button once (or the pairing button)), `fehlgeschlagen` (failed),
  `fehlgeschlagen (abgelehnt)` (failed (rejected)) or
  `einseitig` (one-sided: only one of the two devices knows the link, nothing
  requested – complete it with `eq3_max.link`).
- Unacknowledged requests to thermostats go out again like set commands: on the
  device's next status, after reconnecting and at startup. If a
  device refuses (NAK), it stays at `fehlgeschlagen (abgelehnt)`; only a new
  service call sends again.
- Acknowledged links (partner serial numbers, field `links`) are stored in the
  config entry and in storage, open requests only in storage. At
  startup the entry applies; an entry without `links` takes them from storage.
- The Homegear import reads the links via `getLinks`.
- An acknowledged factory reset also removes the device from the links of the
  other devices. Partners that had it acknowledged in their list get
  RemoveLinkPartner (thermostats immediately, sleepers at their next telegram);
  until acknowledged, this shows on the partner under `ausstehend`.
- **Cancelling a request.** An open or failed request can be dropped without sending
  anything: button **"Cancel request"** on the "eQ-3 MAX!" page (tab Links) or the service
  `eq3_max.cancel_link`. For requests that can never complete, e.g. a removal the device
  refused (`fehlgeschlagen (abgelehnt)`). At startup, links and requests to devices the
  integration no longer has (deleted via "Delete device") are dropped by themselves; only a
  removal still waiting stays.

```yaml
action: eq3_max.link
data:
  device_id: 0123456789abcdef0123456789abcdef          # e.g. window contact
  partner_device_id: fedcba9876543210fedcba9876543210  # e.g. radiator thermostat
```

## Virtual devices

A virtual device exists only in Home Assistant, not as hardware. The integration uses it to
appear to your real radiator thermostats as a MAX! device, fed by an entity:

- **Virtual window contact:** the source is a `binary_sensor` (for example a Zigbee window
  contact). The integration sends "open" / "closed" to every linked thermostat.
- **Virtual wall thermostat:** the source is a temperature `sensor` (°F and K are
  converted). The thermostats of a room then regulate on that temperature instead of their
  own sensor, and a setpoint applies to the whole room. The temperature goes out every 5
  minutes, fixed, and a window change at once. Auto is only available with a complete week
  program written through eq3_max; without one the room runs manually, and the panel says so.
  In automatic mode a change at the handwheel or in Home Assistant holds until the next
  switch point. An away period ends by itself at the set time; then what applied before
  applies again.

**Create:** "eQ-3 MAX!" panel → "Create virtual device" (admins only): choose kind, name
and source (you do not choose a radio module; the virtual device sends through the module of
the thermostat concerned). Then **link** it with the thermostats like a bought device. If
open-window handling is to work in a room with a virtual wall thermostat, link the window
contact (real or virtual) with the virtual wall thermostat as well, not only with the
thermostats; the panel shows a hint if that is missing.

**Good to know:**

- **Airtime.** Every radio message (a "telegram") costs airtime. A virtual wall thermostat
  costs about 13 s per hour (of 36 s per hour per radio module; with the option "Limit
  airtime to 36 s per hour" 10 s are kept free for commands, without it the radio module itself
  decides). Rule of thumb: **one radio module is enough for three virtual wall thermostats, comfortably
  for two.** Without a
  common group on a common radio module the temperature is sent to each thermostat in turn
  (about 13 s per hour per thermostat; with more than one thermostat they regulate on their
  own sensor at times); the panel then shows a hint and offers "Assign for the room". A
  thermostat waits just under 10 minutes for its wall thermostat, then regulates on its own
  sensor and shows a radio error until the next telegram. A long job can leave a room
  without temperature for up to about an hour. A thermostat that leaves the
  virtual room loses its group ID.
- **Silent radiator thermostats (from 0.14.0).** If a radiator thermostat leaves the room
  temperature unanswered three times in a row (empty battery, out of range), it gets it only
  after 10, then 20, then every 30 minutes; the room's other thermostats keep their rhythm. As
  soon as it sends anything again, it is back at once.
- **Window contact.** An undelivered state is repeated every 5 minutes, after three
  failures every 15 minutes; two state changes to the same thermostat are at least one
  minute apart, and at most 12 telegrams per hour go to each thermostat.
- **Source.** A temperature source that has not reported for 3 hours counts as
  unavailable. Sensors that only write a new state when the value changes (template or
  helper sensors) therefore drop out at times; better use a device sensor that reports
  regularly.
- **Serial radio modules or an ESP main module.** The thermostats linked with a virtual wall
  thermostat must be on a radio module connected by USB or serial, not on a network module
  (for example a flashed Cube). From 0.13.0 an ESP32 radio module (`eq3_max_radio`) as main
  module also works; the thermostats then have to be on the main module. The virtual window
  contact works with any module. There is no
  eco button at a virtual wall thermostat, and a thermostat can have only one wall
  thermostat (real or virtual).
- **Home Assistant not running** (or the integration not loaded: radio module missing,
  integration disabled or reloading). Nobody answers for the virtual wall thermostat; the
  thermostats keep heating with their own sensor. If someone changes the setpoint at the
  handwheel meanwhile, it costs that thermostat airtime: in the worst case it repeats for
  about 16 minutes and is then silent for up to an hour (it keeps heating). There is no
  technical remedy.
- **Removing.** "Remove" first removes the links at the thermostats; the device shows as
  "being removed" and keeps answering until then. "Remove anyway" deletes it at once – a
  thermostat that still knows the link then sends into the void and can fall silent for up
  to an hour.
- **Going back to an older version.** Remove all virtual devices before going back to a
  version older than 0.10.0: an older version takes them for real devices at an address
  nobody answers.

Details: manual page "Virtual devices" (`website/handbuch/virtuelle-geraete.md`).

## The "eQ-3 MAX!" panel

Entry **"eQ-3 MAX!"** in the sidebar (administrators only, URL `/eq3-max`); the
device pages of the radio module and the devices link to it with "Visit"
(`configuration_url`). The page is a custom panel without a build step and without
third-party libraries (`custom_components/eq3_max/frontend/eq3-max-panel.js`, served under
`/eq3_max_static/`, cache buster from version and content); it follows the light or dark
HA theme and adapts to narrow screens.

- **Header per radio module:** connected/disconnected, connection (USB path or `host:port`),
  airtime of the last hour as a bar against 36 s, queue, button
  "Pair (60 s)" with countdown (only when the radio module is connected).
- **Device cards by HA area** ("No area" last): actual → target and mode or
  preset, valve bar (radiator thermostat), open/closed (window contact),
  battery, RSSI, "last reported", number of links; markers "pending",
  "not acknowledged", "Radio error", "Battery low".
- **Side panel** (click on a card), tab **"Links":** partners with state
  (linked, pending, waiting for device, failed, rejected, one-sided) and the
  text of the sensor `…_verknuepfungen`, "Unlink" per partner, "Send again" for
  failed ones, "Add partner" offering only the devices the service `link`
  would accept. For window contacts and buttons, the hint to open and close the
  window once or to press the button. At the bottom "Replace device" (from 0.14.0).
- Tab **"Configuration"** (radiator and wall thermostat): per set ("Temperatures",
  for the radiator thermostat also "Valve") a form on the integration's grid,
  per value the source (Homegear / Factory default / reported / set) and "pending" if applicable –
  only for values that differ from the acknowledged one (the whole set is always sent; that
  it is in transit is shown by "Set pending").
  Change as many values as you like, then **"Send set"**: before sending, the page lists the
  changes and the assumed factory defaults that go along; **one**
  telegram with the whole set is sent.
- Tab **Balancing** next to "Devices" (from 0.14.0, when switched on in the options): animated
  graphic of the house by floors, per room figures, suggestion, a chart of the heat-up rates, buttons
  "Apply", "Exclude" or "Include", "Unfreeze" and the history. `?tab=abgleich&room=…` opens it directly.
- The page updates itself (push, debounced 250 ms); while you type, the
  update waits until you leave the field.

WebSocket commands (all administrators only; errors with translated text):

| Command | Data | Effect |
|---|---|---|
| `eq3_max/overview` | – | radio modules, devices, areas, links, configuration |
| `eq3_max/subscribe` | – | event `{"type": "update"}` after changes |
| `eq3_max/link`, `eq3_max/unlink` | `device_id`, `partner_device_id` | like the services `link`/`unlink` |
| `eq3_max/cancel_link` | `device_id`, optional `partner` (serial number) | drop open link requests, nothing goes on air; answer `cancelled` |
| `eq3_max/pair` | `entry_id` | open pairing for 60 s |
| `eq3_max/rename_radio` | `entry_id`, `radio`, `name` | rename a radio module (the main one is `""`); the integration reloads |
| `eq3_max/set_config` | `device_id`, `kind` (`temp`/`valve`), `values` | whole set in one telegram; answer `factory_keys` = factory defaults sent along |
| `eq3_max/set_poll`, `set_group`, `set_radio`, `set_time` | `device_id` and the value | like the services of the same name |
| `eq3_max/set_week_profile`, `copy_week_profile` | `device_id` and days | write or copy a week program |
| `eq3_max/create_virtual`, `update_virtual`, `remove_virtual` | `entry_id` or `device_id`, source | virtual devices |
| `eq3_max/replace_device` | `device_id`, `new_device_id` | replace a broken device by a freshly paired one (from 0.14.0) |
| `eq3_max/balancing` | `entry_id` | hydraulic balancing table (from 0.14.0) |
| `eq3_max/balancing/summary` | – | balancing of all entries for the card, also without admin rights (from 0.14.0) |
| `eq3_max/balancing/apply`, `balancing/unfreeze` | `entry_id`, `room` | apply a suggestion or lift the freeze of a room |
| `eq3_max/balancing/exclude` | `entry_id`, `room`, `excluded` | exclude a room or take it back in |

## Services

- `eq3_max.set_away` – set thermostats to a temperature until a point in time
  (MAX! mode temporary, then back to auto). Without `temperature` the
  away temperature from the options applies; the end is rounded up to the next half
  hour and must be in the future. The preset "Away"
  does the same with the away duration from the options (default 18.0 °C, 24 h).
- `eq3_max.factory_reset` – reset a device to factory settings over the air.
  Only if it acknowledges is it removed from the integration; pair it
  again afterwards. Without acknowledgement it may have been reset anyway – then
  remove it via "Delete device". Only forgetting (without radio) works via "Delete device" on the
  device page.
- `eq3_max.link` / `eq3_max.unlink` – link two devices or remove the
  link, see "Links".
- `eq3_max.cancel_link` – drop the open link request of a device with one partner
  (`partner`: serial number or device) or all of them, without sending anything.

```yaml
action: eq3_max.set_away
target:
  entity_id: climate.ht_bad
data:
  temperature: 16
  until: "2026-10-12 18:00:00"
```

```yaml
action: eq3_max.factory_reset
data:
  device_id: 0123456789abcdef0123456789abcdef
```

## Installation

Requirement: Home Assistant 2026.8 or newer.

Via [HACS](https://hacs.xyz): search for "eQ-3 MAX!" in HACS, download it, restart Home Assistant
and add the integration "eQ-3 MAX!".

Manually: copy `custom_components/eq3_max` to `/config/custom_components/`, restart Home Assistant,
add the integration "eQ-3 MAX!".

Migration from Homegear, FHEM or the Cube: see `website/umstieg/`.

## Development

Contributions are welcome – see [CONTRIBUTING.md](.github/CONTRIBUTING.md). Questions go to the
[Discussions](https://github.com/ma-schmitz/eq3_max/discussions), security issues privately (see [SECURITY.md](.github/SECURITY.md)).

    uv venv -p 3.14 .venv && uv pip install -p .venv -r requirements_test.txt
    .venv/bin/pytest


## License and notes

MIT license, see [LICENSE](LICENSE).

eq3_max is a private project and not affiliated with eQ-3 AG. "eQ-3", "MAX!" and
"Homematic" are trademarks of their respective owners and are used descriptively only.

Radio regulations: in the 868 MHz band every transmitter may send at most 1 % of the time (36 s per hour).
eq3_max measures the airtime and keeps to the limit with the brake (on for new entries).
If you switch it off, you are responsible for compliance yourself.

Ideas and protocol knowledge come from [FHEM](https://fhem.de) (10_MAX.pm, 14_CUL_MAX.pm),
[Homegear](https://homegear.eu), [culfw](http://culfw.de)/a-culfw and the project
[maxcul](https://github.com/powerpaul17/maxcul), for the Cube protocol from
[python-maxcube-api](https://github.com/uebelack/python-maxcube-api) and FHEM (00_MAXLAN.pm).
eq3_max contains no code from them; the tests of the Cube export use the sample data of
python-maxcube-api (MIT, see `tests/fixtures/cube/README.md`).

Sister project with the same aim – MAX! devices through a CUL directly in Home Assistant:
[MAX-via-Cul](https://github.com/thnow/MAX-via-Cul). We share notes on protocol questions.

If eq3_max works for you, a ⭐ on GitHub helps other MAX! owners find it.
