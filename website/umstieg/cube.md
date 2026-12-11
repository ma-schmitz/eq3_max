# Moving from the MAX! Cube

For installations that still run on the **MAX! Cube with eQ-3's original firmware** (MAX!
software, app or Home Assistant's "MAX! Cube" integration). Overview and requirements:
[Migration](index.md).

!!! danger "New in 0.12.0 – tested on a real Cube, further reports welcome"
    The export is built after the documented Cube protocol and checked against the sample
    data of the python-maxcube-api project. The first move from a real Cube (10 devices,
    Windows 11) went through: export, flashing and takeover worked
    ([report](https://github.com/ma-schmitz/eq3_max/discussions/25)). That is one Cube so far.

    **Flashing the Cube can practically not be undone.** If the export file is wrong, every
    device would have to be paired again afterwards. So: create the export, check the result
    (step 2) and preferably show it in a
    [discussion](https://github.com/ma-schmitz/eq3_max/discussions) before you flash.
    Every report helps everybody else – thank you!

## Two roles of the Cube

The Cube appears twice in the move, in two different roles:

1. **Before, with original firmware: the source.** It knows all devices, rooms and week
   programs and its own radio address. The script reads them.
2. **After, flashed with a-culfw: the radio module.** Then it is only the radio part of
   eq3_max, like a nanoCUL ([Hardware](../loslegen/hardware.md)). Instead of flashing it you
   can also put it in a drawer and use a nanoCUL.

No device has to be paired again, because eq3_max then sends with **the same radio address**
as the Cube did.

## What is taken over

| From the Cube | In eq3_max |
|---|---|
| radio address of the Cube | the same hub address, no new pairing |
| radio address, serial, type, name of every device | device in Home Assistant |
| room | group; the room names are in the export file (`room`) |
| devices of a room | links (derived, see below) |
| configuration of radiator thermostats (comfort, eco, maximum, minimum, offset, window open temperature and duration, boost, decalcification, maximum valve, valve offset) | `number.*`/`select.*` |
| configuration of wall thermostats (comfort, eco, maximum, minimum, offset, window open temperature, boost) | `number.*`/`select.*` |
| week programs of the thermostats | week program on the "eQ-3 MAX!" page and in the card |

!!! warning "Links are derived"
    The Cube only tells which device is in which room, not the links themselves. The script
    assumes the Cube linked within a room: thermostats with each other and with the wall
    thermostat, window contacts with all thermostats and the wall thermostat. Eco buttons get
    no links. Whether this holds is the first thing to check after the move (step 4).

If you used Home Assistant's "MAX! Cube" integration (`maxcube:`), you keep your **entity
IDs**: after setup a repair lists the old entities (thermostats, window contacts, battery);
confirming it puts eq3_max's entities in their place, with area, name, icon, aliases and
labels. Automations, dashboards and history keep working. This also holds for
[MassiPi/maxcube](https://github.com/MassiPi/maxcube), which replaces the built-in integration under the
same name: its valve sensor (`…_valve_aperture`) and its link error (`…_link_error`) are taken over too.

## 1. Create the export file

!!! tip "All in one: the Cube assistant"
    [`tools/cube_flash.py`](../loslegen/cube-flashen.md) leads through export, flashing and
    checking in the browser. If you use it, do steps 1 and 3.1 there.

[`tools/cube_export.py`](https://github.com/ma-schmitz/eq3_max/blob/main/tools/cube_export.py)
only needs Python 3 and runs on any computer in the same network as the Cube.

1. Close everything that talks to the Cube: the MAX! software, the app and, in Home
   Assistant, the "MAX! Cube" integration (take `maxcube:` out of `configuration.yaml` and
   restart; its entities stay for the takeover). The Cube serves one connection at a time.
2. Export:

   ```bash
   python3 cube_export.py --host 192.0.2.50 --dump cube_dump.txt
   ```

The script connects to port 62910 and only reads what the Cube sends every program on
connect; it sends nothing to it. It writes `eq3_max_export.json`, prints the **hub address**
and lists the rooms with their devices. `cube_dump.txt` keeps the raw data; with
`--from-dump cube_dump.txt` the export can be repeated later without the Cube.

The export file and the dump contain addresses and serials of your devices – do not put them
anywhere public. For questions, the script's output is enough.

## 2. Check before you flash

- **Number of devices:** as many as the MAX! software shows?
- **Rooms:** is every device in the right room?
- **Hub address:** six hex digits, note it down.
- In `eq3_max_export.json`, look at `week_profile` of a thermostat: does it match the week
  program in the MAX! software?

If something is off, do not flash, report it in a
[discussion](https://github.com/ma-schmitz/eq3_max/discussions).

## 3. Move

1. **Prepare the radio module:** flash the Cube with a-culfw
   ([Flashing the MAX! Cube](../loslegen/cube-flashen.md), easiest with the Cube assistant) or plug in a nanoCUL.
   From now on no Cube with original firmware may send – never two hubs at the same time.
2. Copy `eq3_max_export.json` to `/config/eq3_max_export.json`.
3. Set up eq3_max ([Setup](../loslegen/einrichtung.md)): enter the **hub address from
   step 1** (not the default `C0FFEE`), choose **JSON** for "Take over devices". As long as
   `maxcube:` is still loaded, eq3_max refuses setup.
4. Under **Settings → Repairs**, open "Entities of a predecessor can be taken over" and
   confirm.

## 4. Check after the move

1. Thermostats report with their next status message, window contacts on the next opening.
   Set a temperature from Home Assistant: the thermostat has to acknowledge it.
2. **Links:** in a room with a window contact, open the window. If the thermostats of the
   room go to the window open temperature, the assumption holds.
3. Look at the week program of a thermostat on the "eQ-3 MAX!" page.

Please tell us briefly in a [discussion](https://github.com/ma-schmitz/eq3_max/discussions)
whether it worked – also if everything went fine.
