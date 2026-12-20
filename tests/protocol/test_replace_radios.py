"""Replacing across radio modules: the new device's queued commands move with it."""

import asyncio

from custom_components.eq3_max.protocol.devices import MaxDevice
from custom_components.eq3_max.protocol.messages import DeviceType

from .test_radios import HT_UP, two  # noqa: F401

NEW = 0x1A0001


async def test_the_new_devices_queue_moves_to_the_old_ones_module(two):  # noqa: F811
    h, main, og, rec, clock = two
    new = MaxDevice(NEW, "NEW0000001", DeviceType.HEATING_THERMOSTAT, name="NEW0000001")
    new.ensure_config_defaults()
    h.devices[NEW] = new
    old = h.devices[HT_UP]
    old.config["komfort"] = 23.0
    busy = MaxDevice(0x1A0002, "BUSY000001", DeviceType.HEATING_THERMOSTAT, name="busy")
    busy.ensure_config_defaults()
    h.devices[busy.address] = busy
    h.set_config_set(busy.address, "temp", {"komfort": 20.0})                # belegt das Hauptmodul
    h.set_config_set(NEW, "temp", {"komfort": 21.0})                         # Werksvorgabe noch unterwegs
    task = asyncio.ensure_future(h.replace(HT_UP, NEW, reset_window=0.05))
    await asyncio.sleep(0)
    # Waiting ones (one already on air has gone out and cannot be taken back; it acks first).
    keys = [c["key"] for r in h._radios.values() for c in r.scheduler.pending() if c["dst"] == NEW and not c["on_air"]]
    assert keys.count(f"cfg_temp:{NEW}") == 1
    assert new.radio == old.radio
    await task
