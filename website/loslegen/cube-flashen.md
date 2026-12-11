# Flashing the MAX! Cube

A MAX! Cube with eQ-3's firmware becomes a radio module for eq3_max: with **a-culfw** it
speaks the same protocol as a nanoCUL, only over the network
([Hardware](hardware.md#max-cube-with-a-culfw-network)).

!!! danger "New in 0.12.0 – tested on one real Cube"
    The Cube assistant is built after the
    [a-culfw guide for the Cube](https://github.com/heliflieger/a-culfw/blob/master/culfw/Devices/CUBe/README.md)
    and has flashed a real Cube once (Windows 11,
    [report](https://github.com/ma-schmitz/eq3_max/discussions/25)). Flashing **erases the eQ-3
    firmware for good**; it cannot be restored. Please report how it went in a
    [discussion](https://github.com/ma-schmitz/eq3_max/discussions) – thank you!

**Save the devices first.** Without an export every device has to be paired again after
flashing. The assistant does the export as step 2; details in
[From the MAX! Cube](../umstieg/cube.md).

## What you need

- A computer with **Python 3** (Linux, macOS or Windows) and a USB cable (micro USB).
- The firmware **`a-culfw_1.26.08_build_324.zip`** from the
  [a-culfw download folder](https://www.mediafire.com/folder/iuf7lue8r578c/a-culfw) (linked by
  the [a-culfw project](https://github.com/heliflieger/a-culfw)). Needed from its `CUBe` folder:
  `bootloader_CUBE.bin` (first installation only) and `CUBE_BL.bin` (the firmware);
  `CUBEx4_BL.bin` is for Cubes with four radio modules.
- **bossac** from [BOSSA](https://github.com/shumatech/BOSSA/releases) (Linux: package
  `bossa-cli`) – or on Windows Microchip's SAM-BA, as in the a-culfw guide.
- Tools to open the Cube and a bridge for the contacts **J1** (jumper or wire).

!!! warning "Not fensoft/a-culfw"
    [fensoft/a-culfw](https://github.com/fensoft/a-culfw) has a similar name and runs on the
    Cube too, but it is a separate firmware for MQTT with a different flash layout and its own
    bootloader. It is not tested with eq3_max. Do not copy its `CUBE_BL.bin` to a Cube with the
    usual a-culfw bootloader, even though the file name is the same.

## With the Cube assistant

Download [`tools/cube_flash.py`](https://github.com/ma-schmitz/eq3_max/blob/main/tools/cube_flash.py)
together with
[`tools/cube_export.py`](https://github.com/ma-schmitz/eq3_max/blob/main/tools/cube_export.py)
into the same folder and start it:

```bash
python3 cube_flash.py
```

The browser opens a page that leads through the steps. It runs on your own computer only
(`127.0.0.1`). Export, raw data and unpacked firmware go to the folder the script was started
in; if it cannot write there (e.g. below `C:\Program Files`), to `eq3_max-cube` in your user folder.
The page and the console name the folder (another one: `--work <folder>`; bossac in an unusual place:
`--bossac <path>`).

1. **Before you start** – read the notes, confirm.
2. **Save the devices** – enter the Cube's IP, export. Note the **hub address**.
3. **Choose the firmware** – the ZIP file; the checksum is checked.
4. **Erase the eQ-3 firmware** – disconnect the Cube from everything, open it, bridge J1, plug
   USB in briefly and out, remove the bridge, plug USB in again. The assistant looks for the
   device (USB `03eb:6124`).
5. **Write the bootloader** – bossac writes `bootloader_CUBE.bin` and sets "boot from flash".
   Then unplug USB.
6. **Install a-culfw** – "Remember drives", then hold the button on the bottom, plug USB in,
   let go: LED D1 blinks fast, a USB drive appears. The assistant copies `CUBE_BL.bin` onto it;
   the Cube restarts, D1 blinks once a second.
7. **Check** – Cube to the network; the assistant looks for it (MAC `00:80:41…`) and asks for
   the version on port 2323.

Then set up eq3_max as described in [From the MAX! Cube](../umstieg/cube.md#3-move).

## By hand

The same steps without the assistant, after the a-culfw guide:

1. Open the Cube, bridge **J1**, plug USB in and out briefly (erases the flash), remove the
   bridge, plug USB in again.
2. Write the bootloader, e.g.
   `bossac --port=/dev/ttyACM0 --erase --write --verify --boot=1 --reset bootloader_CUBE.bin`
   (Windows: `--port=COM5`). With SAM-BA: board `at91sam7x256-ek` or `at91sam7x512-ek`, tab
   Flash, send `bootloader_CUBE.bin`, answer **no** to locking the flash, run the script
   "Boot from Flash (GPNVM2)".
3. Hold the button on the bottom, plug USB in, let go; copy `CUBE_BL.bin` to the drive that
   appears.
4. To the network, check: `nc <cube-ip> 2323`, then `V` – answer like
   `V 1.26.08 a-culfw … CUBe`.

## Updating a Cube with a-culfw

Only steps 6 and 7 of the assistant (or 3 and 4 by hand). Instead of the button the command
`B01` starts the bootloader too.
