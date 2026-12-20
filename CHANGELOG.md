# Changelog

**English** · [Deutsch](https://github.com/ma-schmitz/eq3_max/blob/main/CHANGELOG.de.md)

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.14.0] – 2026-12-20

A card for the whole house, swapping a broken device in one step, and an optional hydraulic balancing light
that throttles fast rooms so the slow ones get more water.

### New
- **Replace a device** (#29, requested by lpaolini): a broken or swapped thermostat, window contact or eco
  button can now be replaced in one step by a freshly paired device of the same type. On the "eQ-3 MAX!" page,
  open the old device and pick the new one under "Replace device" in the "Links" tab. The new device takes over
  name, area, radio module, group, links, settings, temperature polling and the known days of the week program;
  entity IDs and history stay. The old one gets a factory reset if it answers and disappears; its partners are
  told to remove it. For a week, a freshly paired device shows a hint that it might replace an old one.
- **House card and admin card** (#27, requested by Black2Jack77): the new dashboard card
  `eq3-max-overview-card` shows all MAX! rooms by area with current and target temperature, valve, open
  windows and low batteries, and sets the whole house or single areas to away. It shows which rooms have not
  acknowledged the command yet and ends the away again. It needs no admin rights. `eq3-max-panel-card` embeds
  the "eQ-3 MAX!" page in a dashboard of your own, for admins. Thermostats have the new attribute
  `abwesend_temperatur` for this.
- **Hydraulic balancing light** (#30, idea and thanks to Hansjshx): eq3_max compares how fast the rooms warm
  up and how far their valves are open on average, and suggests a "valve maximum" per room in steps of 10 %.
  Rooms without a wall thermostat are judged by the valve only. Selectable in the options: off (default),
  suggestions only (a "Balancing" tab on the "eQ-3 MAX!" panel with "Apply" after a question) or automatic (at
  night, one room per night). The tab shows an animated graphic of how the hot water is spread: a house by the
  floors of Home Assistant, without floors a pipe run, and per room a chart of the heat-up rates. The new card
  `eq3-max-balancing-card` puts the graphic on a dashboard, also for users without admin rights. Brakes: one step per room and week, frozen when it goes back and forth, 28 days of rest
  after a change by hand, no write without a read valve set, rooms can be excluded. It only throttles; it does
  not replace balancing by a heating engineer. The heat demand sensor gets the attributes `am_limit` and
  `median`, the diagnostics the table with history.
- **Silent radiator thermostats no longer eat the airtime:** a radiator thermostat that leaves the room
  temperature of a virtual wall thermostat unanswered three times in a row (empty battery, out of range) gets it
  only after 10, then 20, then every 30 minutes. Each of these telegrams costs over a second of the 36 seconds an
  hour. The room's other radiator thermostats keep their normal rhythm. As soon as the device sends anything
  again, it is back at once. The log reports both; the diagnostics list the devices (`silent_room_mates`).
  The idea comes from MAX-via-Cul.

### Fixed
- **Card picker:** the house and admin card had German names in every language; names and descriptions of all three cards now follow the language of Home Assistant.
- **Website:** the buttons and tiles of the German and Dutch home page led to the English pages.
- **Acknowledgement table of the ESP32 radio module after a restart:** a wall thermostat's time report is no
  longer acknowledged twice before the first connect. If the main module does not come within 10 minutes of the
  start, Home Assistant acknowledges for the virtual devices itself again. A USB main module takes over no stored
  table. If writing the table breaks off halfway, what was written counts.
- **Thermostat card:** screen readers now announce "Battery low" and "Radio error" (the announcement region was
  rebuilt on every update). Notes in the warning colour are shown that way. The tile stays usable in very narrow
  columns (about 155 px): symbols and valve move below the value.

## [0.13.1] – 2026-12-14

Polish after the long run of the ESP32 radio module, a thermostat card that is easier to read, and settings
read from the device instead of guessed.

### New
- **Thermostat card:** the week bars show a preview (dashed outline) while you edit – for the open day
  and the days chosen under "Write to". Thanks to Hansjshx (#26, #28).
- **ESP32 radio module:** the example configurations bring the sensor **Uptime** – if it drops to zero,
  the module restarted (for example because of a shaky power supply).

### Changed
- **Thermostat card:** "Battery low" and "Radio error" now show as a note with text on the card instead of
  colouring all controls red; the stripe on the left edge is gone. The active mode has a light fill and an
  outline instead of white on orange; warning and error colours are readable in light and dark themes
  (contrast measured). Mode buttons, plus/minus and the gear are 44 px high – easier to hit.

### Changed (please read)
- **Settings and week program are read from the device instead of guessed.** A MAX! device only takes its
  settings as a whole set (temperatures or valve). Until now, changing one value sent the values of the set
  eq3_max never learned as factory settings – values set at the device were silently lost. Now eq3_max asks
  the device: a minute after the start it reads, one after another (with pauses, as a background telegram
  within the airtime), from every radiator and wall thermostat the sets it did not set itself and missing week
  programs – the whole program with one request. Values read show the source `gemeldet` (reported). This
  includes values taken over from the Cube, Homegear or FHEM. Wzut found the way in the FHEM forum (the set's
  type with flag 08).
- **If a device does not answer** (three times, 15 minutes apart), its unknown values stay unknown: a change
  through an entity is refused, a thermostat does not take over values of its room, and **Settings → Repairs**
  shows "Settings unknown on N devices". **OK** there writes the factory settings shown for all of them, known
  values stay; other values are entered on the page **eQ-3 MAX!**. While reading is still going on, an entity
  refuses a change and asks to try again in a few minutes; automations that set configuration values get an
  error until then.
- **Newly paired devices** are read the same way; nothing is written when pairing.
- **Not readable** are the group id (room), links and firmware: a MAX! device does not answer for those.

### Fixed
- **Acknowledgement table of the ESP main module:** with more than 32 virtual devices, eq3_max acknowledges
  the rest itself instead of leaving them unanswered. After a restart of Home Assistant, eq3_max does not also
  answer over another radio module while the ESP still acknowledges from its table (no double acknowledgement).
  The warning "table full" comes again when it fills up again after space was freed.
- **ESP32 radio module:** a command that did not go out because the queue was full no longer uses up airtime;
  malformed send lines are dropped; the receive time is read safely against interrupts.
- **Import of week programs** (action `import_week_profile` and setup from a JSON file) only reads files in
  the configuration folder or in a folder allowed under `allowlist_external_dirs`.
- **Failed start:** if starting the radio connection fails halfway, what already runs is stopped again
  instead of running on and keeping the port busy.

## [0.13.0] – 2026-12-13

A home-built radio module made of an ESP32 and a CC1101 replaces a stick or Cube – and as main module it
acknowledges for the virtual devices itself, so the virtual wall thermostat works over Wi-Fi too.

### New
- **ESP32 + CC1101 as radio module:** own ESPHome component `eq3_max_radio` in the repository
  (`esphome/components`). To eq3_max the ESP is a network module like a flashed Cube, and it also acknowledges
  for the **virtual devices** – so the virtual wall thermostat works over Wi-Fi too when the ESP is the main
  module. eq3_max recognises it by its version line (`caps=zv`), sends the acknowledgement table after every
  connect and keeps the setpoints in it up to date. Measured: acknowledgement 21 ms after the telegram.
  The example configurations set `reboot_timeout: 0s` under `api:` – otherwise ESPHome restarts the module
  every 15 minutes while it is not added to Home Assistant (found in the long-run test).
  Examples for ESP32 DevKit, ESP32-S3 and ESP32-CAM; tested so far on the ESP32-CAM.
  Hardened after an independent code review: the CC1101 receive buffer is flushed before sending and drained
  completely per signal, a stuck radio chip resets itself, a due acknowledgement goes out before a command, and
  an ESP used as extra module no longer answers from an old table.
- Virtual wall thermostat: with an ESP radio module as main module the "USB only" restriction no longer
  applies; the thermostats then have to be on the main module.
- The menus for adding a network radio module now mention the ESP32 as well.

### Fixed
- Two device registry calls that Home Assistant reports as deprecated and removes in 2027.8 (heat demand
  sensor, removing virtual and reset devices).

### Documentation
- **New page "Building an ESP32 radio module"** (DE/EN/NL): step-by-step build guide with parts list,
  diagram, wiring for DevKit, S3 and ESP32-CAM, firmware, checking and adding it, with the pitfalls found
  in testing; the hardware page points to it. **Comparison:** esphome-max added.
- **New page "Keep using MAX!"** (DE/EN/NL): what eQ-3 discontinued in 2020 and shut down in 2023 (only the
  cloud), which ways there are with Home Assistant, and answers to typical questions (app shows nothing, broken
  Cube, used devices).
- FAQ: the Cube entry still said a Cube with original firmware does not work; it now points to moving from the
  Cube.

## [0.12.1] – 2026-12-11

The first move from a real MAX! Cube worked (10 devices, Windows 11, #25): export, flashing and takeover. This
release fixes the two things that test found; docs and tools now say "tested on one real Cube" instead of
"not yet tested".

### Added
- **Takeover from MassiPi/maxcube:** this reworked "MAX! Cube" integration (same domain `maxcube`) adds a
  valve sensor and a link error per device. eq3_max now takes those over as well (`…_valve_aperture` → valve,
  `…_link_error` → radio error), so they keep entity ID and history. Reported by the first real Cube test (#25).

### Fixed
- **Cube assistant:** a failed firmware upload showed nothing below the file name, and the bootloader step then
  asked for the firmware again (#25). Every error now shows up on the page, with a hint to post it, and the
  console window prints the whole traceback; a lost connection to the assistant is reported too.
- **Cube assistant, work folder:** the cause in #25 was a start folder the user may not write to (below the
  Python installation under `C:\Program Files`). The assistant now checks the folder at start and, if it cannot
  write there, uses `eq3_max-cube` in the user folder; console and page name the folder. A folder given with
  `--work` that cannot be written stops the start with a clear message.

### Documentation
- **Cube move:** the notes in the guides, on the home page, in the README and in `cube_export.py` /
  `cube_flash.py` now name the first real test instead of "not yet tested"; the warning that flashing erases the
  eQ-3 firmware for good stays.
- **Comparison page** ([Comparison](https://ma-schmitz.github.io/eq3_max/vergleich/), DE/EN/NL): eq3_max next to
  the "MAX! Cube" integration, Homegear, FHEM and MAX-via-Cul – features, moving over without re-pairing,
  which way suits whom. Linked from the migration overview.
- **README:** an animated tour (panel, reception overview, thermostat card, week program) replaces the still
  image; `tools/screenshots.py tour` makes it.
- **Link preview:** image for shared links of the website and the repository (`tools/screenshots.py social`).

## [0.12.0] – 2026-12-09

### Added
- **Moving from a MAX! Cube with original firmware – not yet tested on a real Cube, testers
  wanted.** `tools/cube_export.py` reads from the Cube (port 62910, read only) its radio
  address, devices, rooms, the thermostats' configuration and their week programs and writes
  the export file for "Take over devices". Then the Cube is flashed with a-culfw (or a nanoCUL
  is used); with the same hub address no device has to be paired again. The script derives
  links from the rooms. Built after the documented Cube protocol, checked against the sample
  data of python-maxcube-api. Check the result before flashing:
  [From the MAX! Cube](https://ma-schmitz.github.io/eq3_max/umstieg/cube/).
- **Cube assistant for flashing – also not yet tested:** `tools/cube_flash.py` opens a page in
  the browser that leads through export, erasing the eQ-3 firmware (J1), bootloader (bossac),
  a-culfw (USB drive) and the check in the network; firmware ZIP checked by checksum, only on
  `127.0.0.1` with a random token. Guide including the way by hand and a warning about
  fensoft/a-culfw: [Flashing the MAX! Cube](https://ma-schmitz.github.io/eq3_max/loslegen/cube-flashen/).
- **Take over the entities of the "MAX! Cube" integration:** whoever used `maxcube:` keeps
  entity IDs, area, name, icon, aliases and labels – as when moving from Homegear, through a
  repair that changes nothing until confirmed. As long as `maxcube:` is loaded, eq3_max refuses
  setup (repair "MAX! Cube integration still active").
- **Heat demand** (`sensor.eq3_max_waermebedarf`): the widest open valve of all radiator
  thermostats in %, with mean, number of open valves and demand per area as attributes. For
  switching a boiler, pellet stove or heat pump on demand.
- **Blueprints** to import: heat source by heat demand (two thresholds, delay, extra
  condition), setback while away, vacation until an end date.
  [Blueprints](https://ma-schmitz.github.io/eq3_max/handbuch/blaupausen/).
- **Reception overview** on the "eQ-3 MAX!" page: all devices by signal strength, weakest
  first, with "weak" and – with several radio modules – "better via …" when another module
  hears the device clearly better than the assigned one.
- **Dutch:** setup, entities, messages, the "eQ-3 MAX!" page, the thermostat card and the
  documentation.

### Documentation
- New pictures of the pop-ups (week program with hour and minute pickers);
  `tools/screenshots.py` also makes the pop-ups.

## [0.11.6] – 2026-12-08

### Added
- **Current temperature as a sensor of its own** (#23): `sensor.<name>_temperatur` (°C,
  device class temperature) for wall and radiator thermostats. Home Assistant takes only a
  sensor as an area's room temperature; the climate entity's `current_temperature` attribute
  is not enough. On for wall thermostats; off by default for radiator thermostats, which
  report the temperature only with their status (switch it on if needed, best together with
  "Poll current temperature").

### Documentation
- README: link to the sister project [MAX-via-Cul](https://github.com/thnow/MAX-via-Cul).

## [0.11.5] – 2026-12-06

### Fixed
- **Removing a link counted as refused although it had worked.** If the acknowledgement of
  RemoveLinkPartner got lost, the repeat is answered with "refused" (the partner is no longer
  in the device's table). eq3_max showed the link as "failed (refused)"; a removal refused on
  a repeat now counts as done. A refusal at the first attempt stays a refusal.
- Repair "Thermostat card installed twice" and manual: reloading the integration is enough
  after removing the separate card, no restart of Home Assistant needed.

## [0.11.4] – 2026-12-02

### Added
- **FHEM move: week programs** (#21). `tools/fhem_export.py` also takes the week program of
  thermostats (readings `weekprofile-<n>-<day>-time/-temp`), and the setup imports it: each
  day the device would take, the others stay unknown. So far eq3_max only knew a program
  after writing it itself.
- **Take over week programs afterwards:** new action `eq3_max.import_week_profile` reads the
  week programs from an export file into installations already set up, matched by serial.
  It sends nothing – the programs are on the devices, eq3_max only learns them; without
  `overwrite` only days still unknown.

### Fixed
- **A Cube entered by host name was reported as found again** (#21). Home Assistant reports
  a Cube by its IP address (DHCP), the search finds it by address, too; eq3_max compared that
  with the host name only. It now resolves host names first – and no longer connects to a
  Cube in use to probe it.

## [0.11.3] – 2026-12-02

### Changed
- **Virtual devices follow a renamed source.** If the source entity of a virtual window
  contact or wall thermostat gets a new entity ID in Home Assistant, eq3_max takes it as the
  new source. So far the virtual device became unavailable until the source was picked again
  by hand.

## [0.11.2] – 2026-12-02

### Added
- **Moving from FHEM** (#21): `tools/fhem_export.py` turns an FHEM installation with
  CUL_MAX into the export file that the setup imports ("JSON"). It reads either fhem.cfg plus
  fhem.save or the output of `jsonlist2 TYPE=MAX,TYPE=CUL_MAX` (works with configDB, too) and
  takes over address, serial, type, name (alias), group, links and configuration; it prints the
  CUL_MAX address to enter as hub address. Standard library only, runs on the FHEM host.
- Import: window open duration, maximum valve setting and valve offset are taken from the
  export file when present (the FHEM export has them, Homegear does not).

### Documentation
- New manual page **"Migrating from FHEM"** (Migration → From FHEM): create the export
  file, move over, what is taken over.

## [0.11.1] – 2026-11-26

### Changed
- **Polling the measured temperature pauses from half the airtime on** (#20). Polling is the
  most dispensable radio traffic. Once a radio module sent 18 s or more in the last hour (half
  the 36 s allowed), eq3_max nudges no thermostats through that module until airtime is free
  again; commands and week programs still go out right away. This holds with the airtime brake
  switched off, too. So far polling paused only once the module was already waiting for
  airtime – six thermostats every 15 minutes could use up the whole airtime on their own.

### Documentation
- README: a section of its own for the thermostat card; project site: "What's new in 0.8"
  replaced by "What's new" (0.8 to 0.11), home page with the additions of 0.10 and 0.11.
- Manual: new page **"Actions and automations"** – every action (eq3_max and Home Assistant's
  standard actions on MAX! devices) with fields, permissions, feedback and examples, plus
  triggers, attributes and ready-made automations. The former "Services" page is now
  "Options and permissions".
- New screenshots (as of 0.11): the "eQ-3 MAX!" panel with door and garage door symbols and
  an own order, "Arrange" on a phone, the card with the new tile row; panel and hero image now
  in English too. Made by `tools/screenshots.py` from test pages with demo data
  (`tests/card/panel-harness.html`).

## [0.11.0] – 2026-11-25

The thermostat card is now part of the integration, and both the panel and the card take
their icons from Home Assistant.

### Added
- **The thermostat card ships with the integration.** The card `eq3-max-thermostat-card`
  now lives in the integration, which enters it as a dashboard resource; it is always there
  in the matching version and no longer needs to be installed separately. Card and
  integration share one version number from now on. Existing dashboards keep working
  unchanged (`type: custom:eq3-max-thermostat-card`). Where resources are kept in
  `configuration.yaml`, the integration loads the card itself. Removing the integration
  removes the entry again.
- **Icons from Home Assistant** (discussion #18). The "eQ-3 MAX!" panel and the card show
  the icon chosen for the entity in Home Assistant, for example one of your own for
  underfloor heating. A window contact with the device class "Door" or "Garage door" shows
  as a door or garage door, open and closed; the card then also says "Door open". Both are
  set as usual in the entity's settings ("Icon" and "Show as").
- **Collapse and arrange areas** (discussion #18). On the "eQ-3 MAX!" panel a click on an
  area's heading folds its devices away and back; the browser remembers this, so other
  areas can be closed on the phone than on the desktop. "Arrange" lets you move areas and
  the devices within them with arrow buttons. The order is stored per user in Home
  Assistant and applies on every device; new areas and devices line up behind, and "Reset
  order" brings back the alphabetical one.

### Changed
- **"Radio module waiting for airtime"** (#20). The panel now tells who holds a command
  back: the integration's airtime limit ("waiting for airtime") or the radio module
  itself, whose firmware keeps the 1% rule and refuses the command with `LOVF` ("radio
  module waiting for airtime"). The hint on the radio module adds that the setting "Limit
  airtime" does not change that.

### Fixed
- **Card, layout "kachel": text ran into the target buttons.** With an external sensor and
  humidity, the line below the reading ("47 % · Thermostat 20.5 °C") reached into the target
  buttons on narrow cards such as on a phone. It now sits below the row with reading and
  buttons and has the full width.

### Moving from the separately installed card
If you installed the card as its own repository in HACS (or by hand under `/config/www/`),
you keep it for now: the integration sees the existing entry, does not load its own card on
top and reports this under Settings → Repairs. Remove the card in HACS and restart Home
Assistant – the integration then enters its card, and nothing has to change in the
dashboards.

## [0.10.1] – 2026-11-22

Less airtime, and the airtime limit holds across a restart.

### Changed
- **Virtual wall thermostat: cadence by the number of rooms.** Up to two rooms per radio
  module the room temperature still goes out every 5 minutes. With more rooms the cadence
  of all rooms of that module slows in proportion (three rooms: every 7.5 minutes), 8 minutes
  at most. Three rooms then need about 27 instead of 40 s of airtime per hour and fit into a
  module's 36 s. A room that sends addressed (no group) counts once per thermostat. A
  thermostat waits just under 10 minutes for its wall thermostat: if a telegram is lost on
  the slower cadence, it regulates on its own sensor until the next one. The log names the
  cadence whenever it changes.
- **Week program: unchanged days are not sent again.** A day a thermostat acknowledged
  exactly like this is not sent to it again; this applies per device, also to the room's
  other thermostats. A day whose telegrams went out without its acknowledgement (a failed or
  aborted write, also before a restart) always goes out. The service
  `eq3_max.set_week_profile` has the new field `force` (write unchanged days too), e.g.
  after the program was changed at the device. "Write factory program" and "Write fixed
  temperature" on the page always write everything.

### Fixed
- **The airtime of the last hour survives a restart.** The bookkeeping used to start at zero
  after a restart of Home Assistant or the integration; with "Limit airtime" up to 72 s could
  go out within one hour. The transmissions of the last hour are now stored and counted
  again at start.
- **`ZERR…` lines of the radio module no longer count as reception.** culfw reports the
  state of its transmitter after a telegram that way. The line used to count as a received
  telegram and could hide that a radio module had stopped hearing.

## [0.10.0] – 2026-11-21

### Added
- **Virtual window contact.** On the "eQ-3 MAX!" panel, "Create virtual device" creates a
  window contact that exists only in Home Assistant. The source is any `binary_sensor` (for
  example a Zigbee contact); "open" and "closed" go to every linked radiator thermostat with
  acknowledgement (the thermostat confirms receipt). If a thermostat does not acknowledge, the
  state is repeated every 5 minutes, after three failures in a row every 15 minutes, and once
  when the radio module is back; two state changes to the same thermostat are at least one
  minute apart, and at most 12 telegrams per hour go to each thermostat. Nothing is sent
  periodically. After a restart it only sends if the state differs from the last delivered
  one. Works with any radio module. You do not choose a radio module when creating it: a
  virtual device sends through the module of the thermostat concerned.
- **Virtual wall thermostat.** The source is a temperature `sensor` (°F and K are converted).
  The thermostats of a room regulate on that temperature instead of their own sensor. A
  source that has not reported for 3 hours counts as unavailable; sensors that only write a
  new state when the value changes (template or helper sensors) can therefore drop out at
  times; better use a device sensor that reports regularly.
- **Virtual wall thermostat: temperature.** The temperature is sent every 5 minutes, fixed
  and on time. A thermostat waits just under 10 minutes for its wall thermostat and then
  regulates on its own sensor (with a radio error) until the next telegram arrives. A window
  change goes out at once (at most once a minute). One telegram (a radio message) is enough
  for the whole room if all its thermostats share a group and a radio module (the
  integration assigns the group when you link), otherwise one is sent to each thermostat in
  turn (about 13 s per hour per thermostat; with more than one thermostat they regulate on
  their own sensor at times; the panel then shows a hint and offers "Assign for the
  room"). A thermostat that leaves the
  virtual room loses its group ID. A falling temperature is passed on in steps of at most
  1.0 °C per telegram so that the thermostats' built-in open-window detection does not
  trigger.
- **Virtual wall thermostat: setpoint and boost.** Setpoints stay in sync across the room: a
  change at a handwheel reaches all thermostats of the room after a few seconds, and so does a
  setpoint set in Home Assistant. Auto is only available with a complete week program
  written through eq3_max (every temperature telegram also sets the thermostats' setpoint);
  without one the room runs manually, and the panel says so. In automatic mode the room
  follows the week program; a change at the handwheel or in Home Assistant holds until the
  next switch point. An away period ends by itself at the set time; then what applied before
  applies again. Boost stays with the thermostat where it was
  started (the wall thermostat keeps showing the room's mode); a boost on the virtual wall
  thermostat applies to the whole room and ends with the thermostats' boost duration, after
  an hour at the latest.
- **Virtual wall thermostat: first link.** The first thermostat you link hands its setpoint,
  mode, week program and comfort/eco/window settings over to a virtual wall thermostat that
  has no setpoint of its own yet; what was already entered there stays, and a window-open
  temperature or a boost does not become the room's setpoint. Thermostats
  linked later get the room's setpoint and mode. Their week program is not overwritten
  unasked (the panel shows a hint and offers to copy the room's program).
- **Virtual devices: good to know.** A virtual wall thermostat costs about 13 s of airtime per
  hour (of 36 s per radio module); one radio module is enough for two. With the option "Limit
  airtime to 36 s" 10 s per hour stay free for commands; without it the radio module itself
  decides. The thermostats linked with a virtual wall thermostat must be on a radio module
  connected by USB or serial, not on a network module; there is no eco button. A long job
  can leave a room without temperature for up to about an hour. If
  Home Assistant is not running, nobody answers for the wall thermostat: the thermostats keep
  heating with their own sensor, but a setpoint change at the handwheel can leave them
  silent for up to an hour; there is no technical remedy. The same applies while the
  integration is not loaded (radio module missing, integration disabled or reloading).
  Before going back to a version older than 0.10.0, remove all virtual devices: an older
  version takes them for real devices at an address nobody answers. "Remove" first removes the links.
  "Remove anyway" deletes at once; a thermostat that still knows the link can then fall
  silent for up to an hour. Details in the manual under "Virtual devices".

### Changed
- **Change in behaviour: a setpoint in Auto holds until the next switch point.** Changing the
  temperature in Home Assistant (or on the thermostat card) of a thermostat that runs in Auto
  now does the same as the handwheel: the value holds until the next switch point of the week
  program, the thermostat stays in Auto and follows its program again afterwards. Until now
  every change from Home Assistant switched to manual for good. The same applies to the
  presets "Comfort" and "Eco". To keep a value permanently, switch to "Heat" (manual) first or
  send `hvac_mode: heat` with the temperature. `hvac_mode: auto` with a temperature returns to
  the program and holds that temperature until the next switch point (until now the
  temperature was ignored there). The preset "None" in Auto ends such a change and returns to
  the program; "Comfort" and "Eco" stay shown in Auto while the value holds. If the command
  does not reach the thermostat in time – by the next switch point or, when eq3_max does not
  know the week program, within 15 minutes – it is no longer repeated; instead the thermostat
  goes back to plain Auto (its program). While such a change from Home Assistant holds,
  polling the current temperature pauses for that thermostat (at most 12 hours). Nothing changes in manual mode
  or during "Away" or "Boost". In the room of a virtual wall thermostat without a week program
  every setpoint stays manual.
- **Installation through the HACS search.** eq3_max has been in the HACS default catalog since
  2026-11-19. README and website therefore lead with searching for "eQ-3 MAX!" in HACS; the
  detour via "Custom repositories" is gone.

### Fixed

- **Week program for a room day by day: no thermostat of the room is left with missing days
  any more.** When days were written for a room in quick succession (say Monday to Friday
  first, then the weekend), a thermostat of the room still busy with the first days did not
  get the others – only a warning in the log. Now the integration writes them to it right
  afterwards; until then the "Week program" tab shows them as outstanding. For a virtual wall
  thermostat the call waits until the room's thermostats are done; if one fails, the reason
  is shown at that thermostat.
- **Week program for a whole room: each thermostat is written once.** When the wall
  thermostat and its radiators were selected together (say by area in the "Week program"
  tab, or when copying), the radiators got the program twice – once as room mates, once as a
  target of their own – which cost airtime. The source of a copy within a room is no longer
  written again.

## [0.9.3] – 2026-11-19

### Added
- **Look into the queue.** "Queue N" in the header of the "eQ-3 MAX!" page is now a button:
  a click unfolds the list of pending commands – per command the device, the kind (setpoint
  / mode, week program with weekday, settings, link with partner, time, factory reset …) and
  the state ("being sent", "waiting for airtime", "waiting", from the second attempt on with
  a counter). The order is the sending order; the command on air comes first. With several
  radio modules the list is grouped by module. The WebSocket overview (`eq3_max/overview`)
  carries the new field `pending` per radio module for this.

### Fixed
- **Page: "waiting for airtime" not centred.** With little room the hint at the radio module
  wrapped inside and was left-aligned then. It now stays on one line and centred; when space
  runs out it moves to the next line as a whole.

## [0.9.2] – 2026-11-19

### Added
- **Pairing: warning for devices still paired to another central.** Such a device (bought
  used, from another MAX! system) sends its pairing request to its old central, which the
  integration never answers – so far without a word. While the pairing window is open it
  now logs one warning per device and the "eQ-3 MAX!" panel shows a hint below the pairing
  button: reset the device to factory settings and pair it again. With the window closed it
  stays silent, so the neighbours' MAX! devices do not fill the log.
- **Cancel link requests.** An open or failed link request can now be dropped without
  sending anything: button "Cancel request" on the "eQ-3 MAX!" page (tab Links), service
  `eq3_max.cancel_link` and WebSocket command `eq3_max/cancel_link`. Until now a request that
  could never complete – e.g. a removal the device refused, towards a partner deleted since –
  stayed for good and could only be removed by stopping Home Assistant and editing the
  storage file.

### Changed
- **Links and requests to deleted devices are dropped at startup,** as far as nothing can be
  done about them any more: a link without an open request, a removal the device refused, an
  addition. A removal still waiting stays – it can still arrive (e.g. at a window contact
  after its thermostat was reset and deleted) and can otherwise be dropped with "Cancel
  request". After "Delete device" the other devices used to keep the deleted one as partner
  and its open requests.
- **Page "eQ-3 MAX!": links with their area.** Partners and open requests read "name · area",
  as the selection list already did (discussion #12).

### Fixed
- **Page "eQ-3 MAX!": the week program could not be edited.** "Add point" did nothing, and for
  a device without a valid program (e.g. after a factory reset) the tab did not open at all:
  the check of the points crashed as soon as it had something to report
  (`t is not a function`). The thermostat card was not affected (#13).

The pairing warning and cancelling requests were contributed by @BSass (#14, #15).

## [0.9.1] – 2026-11-17

### Added
- **Page "eQ-3 MAX!": targets 4.5 and 30.5 °C optionally as "Off" and "On",** as on the
  devices' display. Turn it on under Settings → Devices & services → eQ-3 MAX! → Configure →
  Settings; without the option the numbers stay. The thermostat entities still report the
  temperature (#11).

## [0.9.0] – 2026-11-17

### Changed
- **Entities of a predecessor are only taken over after confirmation.** Until now the setup
  replaced the registry entries of the predecessors (`homematic`, `max_cul`) on its own. Now it
  leaves them alone and raises a repair that lists them; only **Submit** removes them and moves
  entity ID, area, name, icon, aliases and labels to the eQ-3 MAX! entities. Until then these
  sit next to them with a suffix (`_2`).
- **Template entities are never touched.** A template entity on an entity ID eQ-3 MAX! would
  like (e.g. `sensor.<name>_ventil`) keeps its place; delete it yourself to free the ID.

## [0.8.6] – 2026-11-17

### Fixed
- **A window contact reporting to a partner proves the link (#6).** A contact took a link,
  but its acknowledgement never arrived, so the link stayed "waiting" or "failed" although
  thermostat and wall thermostat already followed the window. A telegram from the contact (or
  eco button) to the partner now counts as the acknowledgement; nothing is sent again.
- The telegram trace shows the state of each waiting link change of a sleeping device.

### Changed
- **Copying a week program: targets grouped by area, with a "whole area" tick** (discussion #9).
  Devices of the same name are told apart by their room. A note says that thermostats linked
  in a room get the program along with it, so one device per room is enough.

## [0.8.5] – 2026-11-16

### Fixed
- **A late repeat of an eco button press no longer counts as a new press.** A button that
  misses the acknowledgement sends the press again with the same number, on 15.11.2026 still
  52 s later, which toggled a light back on (the filter only covered 30 s). The same number
  as the last press now counts as that press for 10 minutes; each repeat shows in the
  telegram trace.
- **One link per teach-in press.** After taking one link a window contact stopped listening,
  and the next one went out nine times in vain (#6). Now the next press brings the next link;
  once the contact has a partner, the others also follow on the next window event.
- **"To the editor" on the week program shows temperatures with a decimal (#10).** 17.5 °C
  came into the editor as "17,5" in German, which a number field does not take, so it stayed
  empty.

## [0.8.4] – 2026-11-15

### Fixed
- **Window contacts without a partner can be linked (#6).** Such a contact only talks to the
  central and goes back to sleep on its acknowledgement, so a link waited forever. Now the
  waiting links go out as soon as the contact reports to its central again: press its
  teach-in button briefly (LED blinks). It listens for a few seconds then, the link is retried
  every half second meanwhile. Links given up after 5 rounds are sent again then as well.
  (New batteries are not enough: a window contact does not report to its central after a
  restart.)
- A window contact no longer gets the time after reporting to its central: it has no clock
  and never acknowledged it (four useless sends).
- **Link changes for sleeping devices count rounds per event.** Retries and reports to
  partners within a few seconds count as one of the 5 rounds; before, one window event used up
  several, and a link was given up after two events.
- **The panel suggests the pairing button for waiting window contacts** ("press its pairing
  button briefly (or open and close the window)") – the only way for a contact without partners.

## [0.8.3] – 2026-11-14

### Fixed
- **Window contacts keep the time they really opened or closed across a reload or restart.**
  Home Assistant dated every window to the reload, so schedules waiting for a window to stay
  closed (e.g. the Advanced Heating Control blueprint) treated every room as "window just
  closed" and skipped a setback in that time.

### Changed
- **Link changes for window contacts and eco buttons give up after 5 reports of the device
  without acknowledgement** and show as "failed"; "Send again" on the "eQ-3 MAX!" page starts
  over. Before, every report of a device that never took the change cost airtime for good
  (e.g. behind a radio module whose firmware acknowledges, #6, discussion #8).

## [0.8.2] – 2026-11-14

### Added
- **Set the area right on the "eQ-3 MAX!" page**: the device drawer has an area selection next
  to the device type (writes to Home Assistant's device registry) – no jump to the device page
  for new devices (#7).

### Changed
- **The pairing button (`button.eq3_max_anlernen`) is for administrators only**, like linking and
  factory reset (automations still may). The pairing on the "eQ-3 MAX!" page always was.

## [0.8.1] – 2026-11-14

### Added
- **Area in the partner list** of the "eQ-3 MAX!" page ("Radiator · Living room"): devices with
  the same name can be told apart (#7).
- **"Link with all devices in the area"**: links a device with all suitable devices in the same
  Home Assistant area (wall thermostat ↔ radiators, window contact/button ↔ thermostats); the page
  lists the links before they are requested (#7).

## [0.8.0] – 2026-11-14

### Added
- **Wall thermostat display: set or current temperature.** New select
  `select.<device>_anzeige` (category configuration) and set **Display** on the "eQ-3 MAX!"
  page. The wall thermostat's own menu item "S-A" is locked while it is paired with a
  central, so the integration sets it by radio (telegram 0x82, as FHEM does). The device
  reports the setting itself in its full status: the value is unknown until that report
  (source `gemeldet`) or the acknowledgement (source `gesetzt`); no factory value is assumed.
  Requested in Discussion #5.
- **Presets "Comfort" and "Eco"** on every thermostat: manual mode at the comfort or eco
  temperature of the device configuration (telegram 0x40, as FHEM does). Shown as well when
  the target gets there another way; an open window wins. Eco is no comfort value to return
  to after Away/Boost.
- **Group id**: set (0x22) or remove (0x23) per thermostat, or "Assign for the room" for a
  thermostat and the thermostats linked with it (one free or already common id). Counts
  after the acknowledgement, resent with the next report otherwise, given back after a
  factory reset. "Assign for the room" removes that id once from all other thermostats (devices
  do not report their group; an old one from Cube/Homegear times would follow the room). Panel: tab
  Links; websocket command `eq3_max/set_group`.
- **Plug adapter (BC-TS-Sw-Pl, device type 8)** is paired instead of being dropped as an
  unknown type: shown with RSSI and "last seen", its telegrams logged at INFO for a capture.
  Not controlled yet.
- **Attributes for the thermostat card** (`eq3-max-thermostat-card`, own repository) on every
  thermostat: `fenster` (window contacts of the device and its room), `raum` (thermostats of
  the room), `wochenprogramm`, `wochenprogramm_schreibt`, `wochenprogramm_fehler`,
  `einstellungen_frei`, `wochenprogramm_frei`. Not recorded by the recorder.
- **Options "Users without admin rights may change device settings / week programs"**
  (both on by default). Enforced by the integration: entities and services refuse users
  without admin rights when off; automations and admins always may.
- **Poll the current temperature** of radiator thermostats: `select.<device>_ist_abfragen`
  (off, every 15/30/60/120/240 min). Only when the device did not report by itself: target
  +0.5 °C until it sends its status (about 1 min), then back; invisible in Home Assistant.
- **Explanations** for every setting on the "eQ-3 MAX!" page: hover text and an ⓘ that unfolds
  it (for phones and tablets).
- WakeUp telegram (0xF1) in the protocol and the hub (`wake_up`); not used on its own yet,
  whether it helps with series of telegrams is to be measured first.

### Fixed
- **Several radio modules no longer transmit at the same time.** Each module had its own queue;
  a room-wide change (wall thermostat on one module, radiator on the other) went out on both
  within milliseconds, the telegrams overlapped, and with the same retry interval they did so on
  every attempt – neither device acknowledged and both showed a radio error. Now one module
  transmits and waits for its acknowledgement at a time.

### Changed
- **Factory reset, link, unlink and the radio module selection are for administrators only.**
  Automations run by their triggers (no user) still may; a script a user starts counts as that user. Before, every Home Assistant user could
  call these services.

## [0.7.2] – 2026-11-13

### Fixed
- A push button repeats a press whose acknowledgement it did not take, with the same
  counter, sometimes only 8–12 s later. Repeats were filtered for 5 s only, so a late one
  counted as a second press, and an automation toggling a light switched it back. Repeats
  are now recognised for 30 s; a new press always has a new counter.

### Added
- Community files: issue forms (bug report, feature request), pull request template,
  CONTRIBUTING.md, code of conduct (Contributor Covenant 2.1), SECURITY.md with private
  vulnerability reporting; GitHub Discussions for questions.

## [0.7.1] – 2026-11-11

### Fixed

- The weekday selection of the week program actions used option keys with capital letters
  (`Montag`), which Home Assistant does not accept for translations (hassfest failed, the
  selection was not translated). The options are now lower case (`montag` …); the actions
  accept any capitalisation as before.

## [0.7.0] – 2026-11-11

### Added

- **German and English:** device and entity names, select options, error messages,
  setup and options dialogs as well as the "eQ-3 MAX!" panel follow the language of Home
  Assistant or of the user. Entity IDs of existing installations stay as they are.
  The project website and README are available in English and German, the changelog in English
  from this version on.
- **Rename radio modules**, including the main module: pencil on the module's tile on the
  "eQ-3 MAX!" panel, or options → "Radio modules" → "Rename a radio module" (WebSocket
  `eq3_max/rename_radio`), e.g. "Ground floor" instead of "Main module". Entity IDs, the attributes
  `rssi_<module>` and the assignment of the devices stay.
- **Pairing through a chosen radio module:** on the "eQ-3 MAX!" panel the module can be chosen
  next to "Pair"; only this module answers, and the device is assigned to it
  (WebSocket `eq3_max/pair` with `radio`, overview `pairing_radio`).
- **Search the network:** setup, "Radio modules" and "Change connection" can query
  all addresses in Home Assistant's network on port 2323 (at most 254, a few seconds)
  and list whatever answers as culfw. Modules already set up are not queried.
- **A flashed MAX! Cube is discovered automatically:** a-culfw gives the Cube a
  network address `00:80:41:…`; Home Assistant reports it under "Discovered". From there it
  becomes a new central unit or a further radio module of an existing entry.
- If a Cube discovered this way gets a new IP address via DHCP, the integration updates it
  by itself and reloads.
- **Room values apply to the whole room.** The devices store their settings each on
  their own and do not synchronise them with each other; when paired to a central unit, the
  wall thermostat's menu is locked. Changing a room value on one thermostat now applies it to
  all thermostats linked with it via a wall thermostat: comfort and
  eco temperature, minimum and maximum temperature, window-open temperature and duration,
  boost duration and valve opening, decalcification and the **week program**. Temperature
  offset and valve limits stay per device.
- **Boost duration on the wall thermostat:** it counts the boost down by its own duration and
  gets `select.<wt>_boost_dauer` for it.
- **A reset device is restored:** if a known device is paired again after a
  factory reset (it keeps its address and serial number, its name and its entities
  stay), the integration writes back everything it knows about it: its side
  of the links, both settings sets, the target temperature, the stored week program
  and the time. This is the way to get rid of old unknown links in a device.
- **Set a thermostat's clock:** service `eq3_max.set_time` and button "Set clock now"
  in the "Week program" tab. Sets it to Home Assistant's local time, the device
  acknowledges. The thermostats switch their week program by their own clock; after a
  battery change with manual entry it is often wrong.
- **Delete a leftover link on one device:** `eq3_max.unlink` with `force: true` removes a
  partner only on the given device, even if the integration does not know the link. For
  leftovers of swapped or moved thermostats: otherwise the device keeps transmitting to the
  old partner, so a wall thermostat reports radio errors on every target temperature change and a
  window contact repeats for minutes.
- **Network modules are monitored:** if nothing arrived for 20 s, the integration asks the module
  for its state (`X`). If it does not answer or has lost its settings
  (Cube restarted), it is reconnected and set up again immediately. Previously a freshly
  restarted Cube stayed "connected" and deaf for up to one and a half minutes.

### Changed

- The integration now depends on Home Assistant's `network` integration (for the search).
- Log messages and device model names are in English ("Radiator thermostat",
  "Wall thermostat+" …). The services accept weekdays in German or English, in any
  capitalisation (`montag`, `Monday`, `alle`, `all`); the selection in the action dialog shows them in the user's language.
- After a connection loss, the first new attempt comes after 3 s instead of 30 s.
- **Acknowledgements: exactly one per message.** With a **USB main module**, the messages of
  window contacts, buttons and wall thermostats are no longer answered by the firmware (`Za`)
  but by the integration: immediately and before any further processing, without wake-up
  preamble (`Zf`), through the radio module that delivered the telegram first, in the form used by
  Homegear (flags `02`); all modules get `Za000000`. With a **network main module**
  (Cube, CUN) its firmware still acknowledges, because the route over the network takes too
  long for a window contact; additional modules never acknowledge by themselves any more.

### Fixed

- **Multiple radio modules: devices reported radio errors.** Every module acknowledged telegrams to
  the central unit itself (`Za`); two acknowledgements at the same moment interfered, the device
  repeated and reported radio errors (wall thermostat). Now the firmware's auto-acknowledgement
  is switched off on all modules and the integration acknowledges itself (see
  "Changed").
- **Restart of a device (battery change):** it requests the time and right afterwards
  registers with its central unit again. The time answer with its repetitions (12 s) got in
  the way of the registration answer. Now the running time answer is abandoned on registration,
  the registration is answered immediately and the time is sent afterwards. A wall thermostat
  still asks for date and time on the device: during this entry it accepts no
  radio answer.
- **Wall thermostat reported radio errors after its clock had been set manually.** It then
  passes its time on to the central unit and expects an acknowledgement; without an answer
  it repeats three times and sets the radio error, which stays until the next battery
  change. The integration now acknowledges this time message and sends the correct time
  back if the reported one is off by more than a minute.
- **nanoCUL hung after two send commands in quick succession.** If an answer was abandoned in
  favour of a more urgent one (time answer for the registration of a freshly restarted device),
  the stick got the next telegram while it was still sending the previous one, and stayed silent
  until unplugged and plugged in again. The next telegram now waits until the previous one has been sent.
- **The "eQ-3 MAX!" panel on a phone:** there was no way back out of the device window (it fills
  the screen there, the close cross was under the status bar). Now there is a back button at the
  top left, spacing to the status bar, and the back gesture closes the
  window instead of leaving the page. The tabs can be scrolled sideways, and a
  swipe left or right switches the tab.
- A rejected removal request for a partner that the integration does not know either remained
  as "rejected" and made the device appear as pending.
- Home Assistant 2026.11 reported the deprecated access `DeviceEntry.config_entries`
  (removal in 2027.10) for services and on the "eQ-3 MAX!" panel; the integration now uses
  `config_entry_id`.
- Docs: the FAQ still described acknowledgement by the firmware; new is an entry about
  thermostats that suddenly show 12 °C (their own window-open detection,
  heating automations with snapshot). A wall thermostat's radio error indicator
  also goes off again without a battery change.
- Docs: the firmware's airtime reserve depends on the device (nanoCUL/CUL 9 s, Cube and
  MapleCUN 36 s); 0.6.4 stated 9 s across the board.
- Docs: a flashed Cube that is on the LAN and powered from a USB port of a router, NAS
  or computer restarts again and again during radio operation (bug in a-culfw);
  it belongs on a power supply.

## [0.6.4] – 2026-11-10

### Fixed

- **Week program stopped after a few days** (GitHub #2). On the nanoCUL/CUL, culfw/a-culfw
  allows at most 9 s of airtime in one go (on the Cube 36 s; the first version of this entry
  stated 9 s across the board) and then rejects with `LOVF` until time has built up again
  (10 ms per second). A whole week needs more; the service gave up after 10 minutes and left
  out the remaining days. Now there is no time limit any more: writing continues as a job of
  the integration, even if the page is closed or the caller no longer waits, and with an empty
  reserve it simply takes a quarter of an hour and more.
- On `LOVF` the integration asked again every second and wrote a warning to the log each time.
  Now it waits 10 s and reports it once per command. A rejected telegram no longer counts as
  airtime or as a send attempt.
- "Write factory program" sent weekdays and weekend as two jobs one after the other from the
  page; if the page was closed in between, the weekend was missing. Now it is one job.
- Additional radio modules were still linked with the deprecated parameter `via_device` when
  created; Home Assistant reported "deprecated `via_device` parameter … stops working in
  2027.8.0" on every start. The radio module is now placed under the main module directly with
  `via_device_id`. (Thanks to BSass, GitHub #3.)

### Added

- Tab "Week program": shows a running write (days still open, also after reopening the page)
  and the reason if the last write was aborted.
- Radio module tile: "waiting for airtime" while a command is held back because of the 1 % rule
  (the integration's brake or the firmware's `LOVF`).
- Overview (WebSocket): `week_profile_writing`, `week_profile_error` per device,
  `waiting_budget` per radio module; `eq3_max/set_week_profile` takes its own program per
  weekday with `days`.

### Changed

- While a week program is being written to a thermostat, a second write for the same device is
  rejected ("being written").

## [0.6.3] – 2026-11-09

### Added

- Tab "Week program", section **Clear** with two buttons (each with a confirmation, all seven
  days): **Write factory program** (the program ex works, as stored in FHEM) and **Write fixed
  temperature** (one point until 24:00). The overview delivers the factory program as
  `factory_week_profile`; the services documentation shows the same programs as YAML.

## [0.6.2] – 2026-11-09

### Removed

- "Forget week program" from 0.6.1 (service `eq3_max.forget_week_profile`, ✕ per day and
  "Forget all" in the tab) removed again: it only cleared the integration's memory and looked
  like deleting, although the device kept its program. A thermostat always has a program;
  whoever wants to "delete" it writes a new one.

## [0.6.1] – 2026-11-09

### Added

- Forget week program: service `eq3_max.forget_week_profile` and in the tab "Week program" an ✕
  per stored day as well as "Forget all" – only discards the integration's memory, nothing is
  sent. A thermostat always has a program; "deleting" on the device means: write a single point
  (e.g. 17 °C until 24:00).

### Changed

- Tab "Week program": until-time without keyboard restriction, the colon comes by itself after
  two digits (`06` → `06:`, `0600` → `06:00`), the cursor position survives a rebuild of the
  page; "Forget all" asks for confirmation first.

## [0.6.0] – 2026-11-09

### Added

- **Write week programs** (GitHub #2): service `eq3_max.set_week_profile` writes whole days
  (up to 13 points "temperature until time", 5-minute steps, last point until 24:00) to one or
  more thermostats and waits for the acknowledgements (telegram 0x10 `ConfigWeekProfile`, one
  or two parts per day, as FHEM does). `eq3_max.copy_week_profile` transfers the program stored
  for one thermostat to others. The devices do not report their program; the integration
  remembers the last acknowledged days per device (diagnostics, "eQ-3 MAX!" page as
  `week_profile`).
- "eQ-3 MAX!" page: tab **Week program** in a thermostat's side window with the stored days,
  an editor (tick days, points with temperature and until-time, "To the editor" takes over a
  stored day) and "Copy to other thermostats"; WebSocket commands `eq3_max/set_week_profile`
  and `eq3_max/copy_week_profile`.
- Telegram trace: the logger `custom_components.eq3_max.trace` logs at level `info` every line
  to and from the radio module (`-> Zs…`, `<- Z…`) and the send window of sleeping devices –
  the log needed for "device does not respond". Switch on with
  `logger: logs: custom_components.eq3_max: debug` (or only the trace logger at `info`).
  Deliberately `info`, because Home Assistant OS does not write `debug` lines to
  `home-assistant.log`.

### Changed

- Link with window contact or push button (GitHub #1): the fast send attempt (`Zf`) went out
  to it 80 ms after the contact's telegram to us – in the middle of its burst, because the
  contact then also reports to every partner thermostat (40–110 ms apart, capture of
  09.11.2026) and only listens after that. Now every telegram from or to the contact restarts
  the waiting time, so the attempt goes out after the last telegram of the burst; a repeat
  attempt of the contact to an unreachable partner is an opportunity as well. If the contact
  transmits while our fast attempt is still waiting for an acknowledgement, the attempt is
  abandoned immediately (it cannot have been heard) and sent again after the burst. No more
  fallback to the wake-up preamble (`Zs`): a contact listens only for a moment after its own
  transmission, a `Zs` telegram always comes too late after its 1 s preamble (twelve attempts
  on 09.11.2026 without acknowledgement) and blocks the next opportunities while doing so.
  Confirmed in the maintainer's installation: link acknowledged after a window event.
- A second radio module now also recognises the same transmission by its destination (contact
  to two partners with the same counter and content are two telegrams).

### Documentation

- MAX! Cube with a-culfw: confirmed in two further installations with flashed Cubes
  (November 2026); the notes "not yet tested on a real Cube" are gone.

## [0.5.1] – 2026-11-09

### Fixed

- Home Assistant 2026.11 reported three deprecated climate properties at startup
  (`_attr_temperature_unit`, `current_temperature`, `target_temperature`; removal with
  HA 2027.11). The thermostats now deliver current and target temperature through the new
  `native_*` properties; the old names remain as aliases for HA 2026.8 to 2026.10.

## [0.5.0] – 2026-10-21

### Fixed

- Integration can only be set up through the UI, declared as `CONFIG_SCHEMA` (hint from
  hassfest); an `eq3_max:` block in `configuration.yaml` is now skipped with a warning.
- A single unreachable device made the deafness detection think the stick was deaf: after
  every heard telegram of another device the port could be reopened "quickly" again, and after
  every reconnect the failed command went out again – a loop of sending, no acknowledgement and
  reopening (seen on 19.10.2026 with a thermostat at −90 dBm). If the module hears other
  devices after reopening, the device now counts as silent: its commands no longer reopen the
  port and only go out again with its next report; one-time warning "does not respond … check
  device".
- The warning "port is being reopened" now only appears when the port is really reopened
  (before, also when the radio connection refused the reopening).
- After a restart a pending command that had already failed once went out twice: once at
  startup and again on the first connect, because according to the store it still counted as
  failed.

### Changed

- "eQ-3 MAX!" page redesigned: header with status pill and one tile per radio module, key
  figure bar (thermostats, currently heating, window open, battery low, conspicuous), section
  headings with count, cards with coloured state (orange = valve or window open, red =
  problem), large current temperature, target as a pill and a footer with icons; side window
  with coloured device icon, properties as chips and tabs as a toggle. Colours from the HA
  theme (light/dark), motion can be switched off via "reduced motion".

- New entries start with the airtime brake switched on (1 % = 36 s per hour per module);
  existing entries without a stored option continue unchanged.

### Added

- Checks for HACS: GitHub workflow with HACS action and hassfest; manifest keys sorted.
- MIT licence; README with trademark notice, note on the 1 % limit and sources of inspiration.

### Documentation

- README and project website without the former name `max_cul` (migration guide stays in the
  internal wiki; the migration itself keeps working).
- Radio budget described neutrally (standard culfw, brake on); no more reference to culfw builds
  without budget check as proven firmware.

- Project website with Material for MkDocs (folder `website/`, `mkdocs.yml`): home page with
  feature overview and screenshot, docs in "Getting started", "Migration", "Manual" (split into
  individual pages), FAQ and changelog; search, light/dark, fonts served locally (privacy
  plugin). Published via GitHub Pages (`.github/workflows/pages.yml`), versions pinned in
  `requirements_docs.txt`.
- `docs/handbuch.md` and `docs/migration.md` are dropped, the website is now the source. The
  Gitea wiki remains as the internal version.
- "eQ-3 MAX!" page: radio module indication on the cards with a smaller icon on the text line.

## [0.4.0] – 2026-10-19

Several radio modules with one central address; devices can be assigned to another module
without re-pairing. Not yet tried on real radio with two modules.

### Added

- Several radio modules in one entry, all with the same central address (like the interfaces
  in Homegear): options → "Radio modules" adds USB sticks or network CULs with a name (checked
  with `V`) or removes them (their devices go back to the main module).
- Every device has an assigned radio module (`radio` in the entry data, empty = main module).
  All commands to the device go through it; reception is through all modules. Switching sends
  nothing to the device, waiting commands move along. New devices stay on the module that
  heard their registration first.
- A telegram that a second module hears within 1 s is not evaluated again; the signal strength
  per module is stored in the device (`rssi_by_radio`). The RSSI entity shows the assigned
  module.
- Entity `select.<device>_funkmodul` (only with more than one module) with the attributes
  `rssi_<module>`; "eQ-3 MAX!" page: modules in the entry's header, module on every card, tab
  "Radio module" with signal strength per module and "Assign"; WebSocket command
  `eq3_max/set_radio`.
- Every additional module is an HA device of its own; the MAX! devices are placed under their
  module.
- Own radio budget, own repair issues (`port_lost_<id>`, `stick_deaf_<id>`) and own deafness
  detection per module. `binary_sensor.eq3_max_verbunden` is on when all modules are
  connected; `sensor.eq3_max_sendezeit_1h` shows the most loaded one,
  `sensor.eq3_max_warteschlange` the sum, each with the attribute `funkmodule`. Diagnostics
  with modules and their state.

### Changed

- Pairing now only needs any connected module, a factory reset only the device's module.
- All modules share one telegram counter (an acknowledgement never matches commands of two
  modules). "CUL stick receives nothing" only disappears when exactly this module receives
  again.
- Removing a module: its devices move to the main module immediately (no writing back until
  reload), its repair issues and RSSI values go with it, its ID is never assigned again.

- Homegear host no longer has a default (setup dialog and `tools/homegear_export.py`, where
  `--host` is now required).

### Documentation

- README: installation via HACS (custom repository), reference to the migration guide.
- Migration guide Homegear → eq3_max extended: table of what becomes of what (entities,
  configuration, links, push button events) and what stays at the factory default
  (window-open duration, maximum valve, valve offset); determining the central address from the
  Homegear log; live source "Homegear" in the setup dialog; acceptance via the "eQ-3 MAX!" page;
  two new pitfalls.
- Migration restructured (overview, Homegear, max_cul; in the wiki as separate pages with a
  sidebar).
- Manual section 6a "Several radio modules", README section on it.
- MAX! Cube with a-culfw described as a second radio module next to the nanoCUL (wiki:
  hardware, setup, migration, FAQ): interchangeable without re-pairing, because the central
  address is what counts; check with `nc` and `V`; switch on the airtime brake because of
  `LOVF`.

## [0.3.0] – 2026-10-09

"eQ-3 MAX!" page in the sidebar: overview of all devices by area, radio module status with
airtime and pairing, links and device configuration in the side window. Reviewed by the
maintainer in a real HA (2026.9.4). Also: device lookup without the deprecated
`async_get_device`.

### Added
- **"eQ-3 MAX!"** page in the sidebar (administrators only): header per radio module
  (connection, airtime against 36 s, queue, pairing with countdown), device cards by HA area,
  side window with links (state, unlink, add partner only with permitted devices, hints for
  window contact/push button) and device configuration per set (source, pending, the
  integration's grid, note on factory defaults sent along, one telegram per set). Vanilla
  custom element without build and third-party libraries, light/dark, narrow screens.
- WebSocket commands `eq3_max/overview`, `subscribe` (debounced 250 ms), `link`, `unlink`,
  `pair`, `set_config` (all for administrators only, errors with German text).
- Hub method `set_config_set`: several values of a set at once, exactly one telegram; returns
  the factory defaults sent along.
- `configuration_url` on the radio module and on all devices leads to the page.

### Changed
- Manifest: `dependencies` `http` and `websocket_api`, `after_dependencies` additionally
  `frontend` and `panel_custom`.
- Ranges and grid of the configuration values are in a shared table (`config_defs.py`) for
  entities and page.

## [0.2.0] – 2026-10-09

On the same day after 0.1.0: preset "away" and factory reset (block 1), device configuration
(block 2), links (block 3), CUL over the network (block 4), plus corrections from operation.
All rolled out in the maintainer's installation; network CUL only tested simulated (no device
connected).

### Measured
- Links accepted on the thermostat side on 09.10.2026: wall thermostat ↔ a radiator
  thermostat unlinked and created again. The wall thermostat acknowledged the unlinking, **the
  radiator thermostat rejected removing the wall thermostat (NAK)**; both acknowledged adding
  it again. Window contacts were deliberately not tested.

### Added
- CUL over the network: besides the USB stick, a CUL can be connected via TCP (a-culfw on a
  CUN or a flashed MAX! Cube, default port 2323). The first setup step asks "USB stick" or
  "Network (CUN, flashed Cube)"; network checks host and port with `V` (answer within 5 s,
  otherwise "No culfw answers there"). Connection setup with 10 s timeout, TCP keepalive and
  TCP_USER_TIMEOUT 120 s (where available); interruptions are reconnected after 30 s as with
  the stick. The host must be a plain host name or IP address ("Only enter a host name or IP
  address …"), a manually entered serial port a path under `/dev/`.
- Options: menu "Settings" / "Change connection". The connection can be switched between USB
  and network without creating a new entry (checked as during setup); a changed connection
  reloads the integration, away values still do not. The connection currently in use is not
  checked (the integration holds it); saved unchanged, the dialog ends without a check and
  without a restart.
- Diagnostics contain `connection` with type (`usb`/`network`) and target (path or
  `host:port`).
- Preset "Away" (`away`) switches the MAX! mode temporarily with an end time: away temperature
  and duration come from the new options (default 18.0 °C, 24 h), the end is rounded up to the
  next full or half hour (started minutes count). The end reported by the device is in the
  attribute `bis` (local time with time zone offset). Changing the away values does not
  restart the integration. A pending command whose end has already passed is discarded
  instead of repeated.
- Service `eq3_max.set_away`: set thermostats to a temperature until a point in time (without
  a temperature the away temperature applies).
- Service `eq3_max.factory_reset`: factory reset of a device by radio; only on acknowledgement
  is it removed from the integration. Without a connected radio module it is rejected; the
  reset goes out for at most 30 s. Error messages: "Factory reset not sent" or "Device did not
  acknowledge the factory reset – it may have been reset anyway" (then remove it via "Delete
  device" and pair it again).
- Devices can be deleted on the device page ("Delete device"); this only forgets them, without
  radio. The radio module is excluded.
- Device configuration as entities of the category "Configuration": comfort, eco, maximum,
  minimum and window-open temperature, temperature offset and window-open duration for radiator
  and wall thermostats (telegram 0x11), additionally boost duration and valve position,
  decalcification day and hour, maximum valve position and valve offset for radiator
  thermostats only (0x12). `number`/`select`, entity_id `<platform>.<base>_<key>` (e.g.
  `number.<base>_komfort`, `select.<base>_entkalkung_tag`); the migration also creates them
  for existing devices.
  Devices only take whole sets: a change sends the whole set with the other values. The
  devices do not report their configuration back; shown is the last acknowledged value, a sent
  but not yet acknowledged one is in the attribute `ausstehend` and goes out again like
  control commands (next status after failure, reconnect, start; the newest wins). Attribute
  `quelle`: `homegear` (taken over), `werksvorgabe` (assumed) or `gesetzt` (sent from HA and
  acknowledged; applies to all values of the acknowledged set). An unacknowledged set also
  shows on the radio error sensor; the failure applies per set, a change to the other set does
  not clear it. If assumed factory defaults are sent along, the log warns ("Sending assumed
  factory defaults along: …"). Boost duration is offered as "5 min" etc.; invalid values are
  rejected with a German message ("Value must be between 4.5 and 30.5 in steps of 0.5").
- Homegear takeover reads the configuration from the export (`COMFORT_TEMPERATURE`,
  `ECO_TEMPERATURE`, `MAX_TEMPERATURE`, `TEMPERATURE_OFFSET`, `WINDOW_OPEN_TEMPERATURE`,
  `BOOST_POSITION`, `BOOST_TIME_PERIOD`, `DECALCIFICATION_WEEKDAY`, `DECALCIFICATION_TIME`);
  missing values (minimum temperature, window-open duration, valve maximum, valve offset) count
  as factory default. Newly paired devices and existing entries without configuration get the
  factory defaults (21.0 / 17.0 / 30.5 / 4.5 °C, offset 0.0 K, window 12.0 °C for 15 min,
  boost 5 min at 80 %, decalcification Saturday 12:00, valve 100 % / 0 %).
- Creating and removing links: services `eq3_max.link` and `eq3_max.unlink` (fields
  `device_id`, `partner_device_id`, device selection) with the telegrams 0x20 AddLinkPartner
  and 0x21 RemoveLinkPartner (partner address + device type, after FHEM
  `associate`/`deassociate`). Each of the two devices gets the other as partner and
  acknowledges separately; the pair only counts as complete when both have acknowledged.
  Permitted are window contact and eco button with radiator or wall thermostat, wall
  thermostat with radiator thermostat and radiator thermostats among each other; other pairs,
  self-links, already existing or non-existing links and changes already requested are
  rejected with a German message. The services return immediately after queueing.
- Sleeping devices (window contacts, eco buttons) only get their job after their next telegram
  to the central (not to their thermostats), 80 ms after the last one of a sequence, without
  wake-up preamble (`Zf`, airtime without the 1 s): one attempt, at the latest 0.3 s after the
  trigger, 0.5 s acknowledgement wait. Missed or unacknowledged, the job waits for the next
  telegram again; after two unacknowledged `Zf` attempts the next one goes with preamble
  (`Zs`). Until then the link shows "waiting for window contact – please open and close the
  window once" (push button: "waiting for eco button – please press the button once (or the
  pairing button)"). Waiting jobs survive restarts. Unacknowledged jobs to thermostats go out
  again like configuration sets (next status, reconnect, start); a rejection (NAK) is final
  ("failed (rejected)"), only a new service call sends again.
- Diagnostic sensor `sensor.<base>_verknuepfungen` for all devices: number of complete links,
  attributes `partner` (names) and `ausstehend` ("<partner>: pending / waiting … / failed /
  failed (rejected) / one-sided"). The migration also creates it for existing devices.
- Acknowledged links (`links`, partner serial numbers) are stored in the config entry and in
  the store, open jobs only in the store.
- Homegear takeover reads the links via `getLinks` (none on error).
- An acknowledged factory reset also removes the device from the links of the other devices
  and discards open link jobs with it; partners that knew it as acknowledged get
  RemoveLinkPartner (shown as pending unlink, sleepers at their next telegram).

### Changed
- Existing entries without `connection` count as USB and run unchanged over the serial port.
  New entries store `connection` (`usb` or `network` with `host`/`port`).
- The repair issue is called "CUL not reachable" and names the target (path or `host:port`);
  "CUL stick receives nothing" advises restarting the device for a network CUL.
- The handshake skips lines before the answer to `V` (over TCP culfw keeps receiving between
  sessions) instead of using up an attempt for them.
- The window-open temperature is now the configuration value `fenster_temperatur` (one value
  for display, sending and recognising the comfort temperature); the old field
  `window_open_temperature` in the entry is taken over at startup. "Heat" without a remembered
  comfort temperature takes the configured comfort temperature, only after that 21.0 °C.
- A deaf radio stick is reopened immediately: if a control command or factory reset remains
  unacknowledged after all repetitions and the stick has received nothing at all since this
  command was first sent, the port is reopened right away (warning "CUL receives nothing after
  sending – port is being reopened") instead of only after 600 s of radio silence – at most
  once per radio silence; only a received telegram allows the next one. After that the
  watchdog takes over. Pending commands go out again after reconnecting. The quick reopening
  does not trigger a "stick deaf" repair issue (an unreachable device should not create one).
  Rejection (NAK), expired and unsent commands, time answers and pairing answers do not
  trigger it.
- Reopening by the watchdog reports the stick as disconnected immediately.

### Fixed
- "Heat" (also switching on and preset "none") from "Away" or "Boost" restores the last comfort
  temperature again instead of fixing the away or boost temperature manually. The comfort
  temperature is the last manual target above 4.5 °C, sent from HA or reported by the device
  (the latest applies); it survives restarts (device store), otherwise 21.0 °C applies. The
  window-open temperature (default 12.0 °C, taken over from Homegear
  `WINDOW_OPEN_TEMPERATURE`) does not count as comfort temperature.
- Device and entity names after takeover: the Homegear takeover gets the name from the
  Homegear metadata (`NAME`) instead of taking the serial number. If there is still only the
  serial number (or nothing) in the entry, the migration takes over the name of the
  predecessor entity (`homematic`/`max_cul`, without suffixes like " STATE" or " LOWBAT") and
  stores it in the entry. At startup the device names in the device registry are aligned with
  the names in the entry, unless the user has renamed the device themselves.

## [0.1.0] – 2026-10-09

First production version. Since 09.10.2026 ~14:10 the integration replaces Homegear and the
legacy `homematic` integration in the maintainer's installation (24 devices).

### Added
- Protocol layer without HA dependency: telegrams (layout after FHEM `14_CUL_MAX`/`10_MAX`),
  serial transport with watchdog (deaf stick, lost port), radio scheduler (one telegram in
  flight, acknowledgement via sender+counter, repetition, airtime), device model, hub.
- HA integration: setup dialog with takeover from Homegear (live or JSON), takeover of the
  entity IDs from `homematic`, platforms climate, sensor, binary_sensor, event, button,
  diagnostics, repair issues.
- Logo (icon and logo, light and dark) under `custom_components/eq3_max/brand/`, generated
  with `tools/make_brand.py`; HA from 2026.9 loads it directly from the integration.
- Tools `tools/homegear_export.py`, `tools/mitschnitt_umwandeln.py`, `tools/make_brand.py`.

### Changed
- Renamed max_cul → eq3_max (on the same day, after the switchover): domain `eq3_max`, name
  "eQ-3 MAX!", hub device "eQ-3 MAX! Funkmodul" with fixed entity_ids `*.eq3_max_*`, store
  `eq3_max.devices.<entry_id>`, export file `eq3_max_export.json`. Entities of `max_cul` are
  taken over like those of `homematic` with the same entity_id; as long as `max_cul` is
  loaded, setup aborts with the repair issue `max_cul_active`.
- Control commands go to all devices without a group (group 00, flags 00); Homegear had used
  group 01 for three thermostats.

### Fixed
- Deprecated parameter `via_device` (breaks in HA 2027.8) replaced: devices are linked to the
  radio module via `via_device_id` after the platform setup.

### Measured
- Capture of the radio traffic (1.5 h, 94 telegrams), see `docs/mitschnitt.md`: 0x60/0x70 are
  broadcasts without acknowledgement; 0x30/0x40/0x50 to the central are acknowledged by culfw
  with `Za`.
- Switchover and acceptance, see `docs/umschaltung.md`: acknowledgement after 2–10 s
  (incl. 1 s wake-up preamble), group 0 commands work, two lost acknowledgements with
  simultaneous operation.
