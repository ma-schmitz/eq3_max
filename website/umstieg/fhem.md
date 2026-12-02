# Migrating from FHEM

For FHEM installations with **CUL_MAX** (nanoCUL or CUL). No device has to be paired again.
Overview and requirements: [Migration](index.md).

!!! note "New in 0.11.2"
    The converter is new; it has run on one real FHEM installation so far (#21). Feedback is
    welcome.

## What is taken over

| From FHEM | In eq3_max |
|---|---|
| Address of the CUL_MAX | the same hub address, no pairing again |
| Radio address, serial (reading `SerialNr`), type | device in Home Assistant |
| Attribute `alias` (else the FHEM name) | device name |
| Reading `groupid` | group |
| Readings `peers`/`peerIDs` | links |
| Configuration (comfort, eco, maximum, minimum, offset, window open temperature and duration, boost, decalcification, maximum valve, valve offset) | `number.*`/`select.*` |

There are no entity IDs to take over from FHEM; automations from FHEM are rebuilt in Home
Assistant.

## 1. Create the export file

[`tools/fhem_export.py`](https://github.com/ma-schmitz/eq3_max/blob/main/tools/fhem_export.py)
needs only Python 3 and runs on the FHEM host. Two ways, one is enough:

- **From the FHEM command line** (works with configDB, too): run
  `jsonlist2 TYPE=MAX,TYPE=CUL_MAX`, save the output as `jsonlist.json`, then

  ```bash
  python3 fhem_export.py --jsonlist jsonlist.json
  ```

- **From the files:** run `save` in FHEM first (the readings are in `fhem.save`), then

  ```bash
  python3 fhem_export.py --cfg /opt/fhem/fhem.cfg --save /opt/fhem/log/fhem.save
  ```

The script writes `eq3_max_export.json` and prints the **hub address**.

Devices without `SerialNr` (created in FHEM by autocreate instead of pairing) are listed.
The serial is on the device label; pass it with `--serial MAX_0a1b2c=KEQ0123456` (repeatable).

The export file holds the addresses and serials of your devices – do not post it publicly.

## 2. Move over

1. **Stop FHEM** or switch off the MAX! devices there. Never two central units at once.
2. Copy `eq3_max_export.json` to `/config/eq3_max_export.json`.
3. Set up eq3_max ([Setup](../loslegen/einrichtung.md)): enter the same hub address, choose
   **JSON** under "Take over devices".
4. Check: thermostats show up with their next status message, window contacts the next time
   they open. The "eQ-3 MAX!" panel lists the links per device.
