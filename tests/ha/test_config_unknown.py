"""Unknown configuration values: never sent as guesses (0.13.1).

A MAX! device only takes whole sets and never reports its settings. A change through an
entity whose set still holds values eq3_max never learned is refused. One repair lists
every device with such values and, once an admin confirms, writes them as the factory
settings shown (known values stay).
"""

import pytest
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import issue_registry as ir

from custom_components.eq3_max.const import DOMAIN
from custom_components.eq3_max.repairs import async_create_fix_flow

from .conftest import HT, WT

ALL_TEMP = ("komfort", "eco", "maximal", "minimal", "offset", "fenster_temperatur", "fenster_dauer")
ALL_VALVE = ("boost_dauer", "boost_ventil", "entkalkung_tag", "entkalkung_stunde", "ventil_max", "ventil_offset")


def _issue(hass, entry):
    return ir.async_get(hass).async_get_issue(DOMAIN, f"config_unknown_{entry.entry_id}")


def _know(dev, keys):
    for key in keys:
        dev.config_source[key] = "homegear"


async def _flow(hass, entry):
    flow = await async_create_fix_flow(hass, f"config_unknown_{entry.entry_id}", {"entry_id": entry.entry_id})
    flow.hass = hass
    return flow


async def test_one_repair_lists_every_device_with_unknown_settings(hass, setup_entry, fake_hub):
    issue = _issue(hass, setup_entry)
    assert issue is not None and issue.is_fixable and issue.translation_key == "config_unknown"
    assert issue.translation_placeholders["count"] == "2"
    devices = issue.translation_placeholders["devices"]
    assert "- ht-bad: Comfort temperature" in devices and "- wt-wohnzimmer:" in devices
    assert "fk-schlafzimmer" not in devices and "taster" not in devices  # no such settings
    assert issue.data == {"entry_id": setup_entry.entry_id}


async def test_repair_goes_once_everything_is_known(hass, setup_entry, fake_hub):
    hub = fake_hub.last
    _know(hub.devices[WT], ALL_TEMP + ALL_VALVE)
    hub.on_update(hub.devices[WT])
    await hass.async_block_till_done()
    assert _issue(hass, setup_entry).translation_placeholders["count"] == "1"
    _know(hub.devices[HT], ALL_TEMP + ALL_VALVE)
    hub.on_update(hub.devices[HT])
    await hass.async_block_till_done()
    assert _issue(hass, setup_entry) is None


async def test_entity_change_with_unknown_values_is_refused(hass, setup_entry, fake_hub):
    hub = fake_hub.last
    _know(hub.devices[HT], ("eco", "maximal", "offset", "fenster_temperatur"))
    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            "number", "set_value", {ATTR_ENTITY_ID: "number.ht_bad_komfort", "value": 22.5}, blocking=True
        )
    assert err.value.translation_key == "config_set_unknown"
    assert err.value.translation_placeholders["values"] == "Minimum temperature, Window-open duration"
    assert not [c for c in hub.commands if c[0] == "config"]
    assert hub.devices[HT].pending_config == {}
    assert _issue(hass, setup_entry) is not None


async def test_entity_change_with_known_set_goes_out(hass, setup_entry, fake_hub):
    hub = fake_hub.last
    _know(hub.devices[HT], ALL_TEMP)
    await hass.services.async_call(
        "number", "set_value", {ATTR_ENTITY_ID: "number.ht_bad_komfort", "value": 22.5}, blocking=True
    )
    assert hub.commands[-1] == ("config", HT, "komfort", 22.5)


async def test_repair_writes_the_unknown_values_and_keeps_the_known(hass, setup_entry, fake_hub):
    hub = fake_hub.last
    hub.devices[HT].config["komfort"] = 22.0
    _know(hub.devices[HT], ("komfort", "eco", "maximal", "offset", "fenster_temperatur") + ALL_VALVE)
    _know(hub.devices[WT], ALL_TEMP + ALL_VALVE)
    hub.on_update(hub.devices[WT])
    await hass.async_block_till_done()
    flow = await _flow(hass, setup_entry)
    form = await flow.async_step_init()
    assert form["type"] == "form" and form["step_id"] == "confirm"
    assert form["description_placeholders"]["count"] == "1"
    assert form["description_placeholders"]["devices"] == (
        "- ht-bad: Minimum temperature 4.5 °C, Window-open duration 15 min"
    )
    done = await flow.async_step_confirm({})
    assert done["type"] == "create_entry"
    cmd = [c for c in hub.commands if c[0] == "config_set"]
    assert len(cmd) == 1 and cmd[0][:3] == ("config_set", HT, "temp")
    assert cmd[0][3]["komfort"] == 22.0  # known: stays
    assert cmd[0][3]["minimal"] == 4.5 and cmd[0][3]["fenster_dauer"] == 15
    hub.ack_config(HT, "temp")
    await hass.async_block_till_done()
    assert hub.devices[HT].assumed_factory("temp") == []
    assert _issue(hass, setup_entry) is None


async def test_repair_writes_every_device_and_set(hass, setup_entry, fake_hub):
    hub = fake_hub.last
    flow = await _flow(hass, setup_entry)
    await flow.async_step_init()
    await flow.async_step_confirm({})
    sets = sorted((c[1], c[2]) for c in hub.commands if c[0] == "config_set")
    assert sets == sorted([(HT, "temp"), (HT, "valve"), (WT, "temp"), (WT, "valve")])


async def test_repair_aborts_when_nothing_is_unknown_any_more(hass, setup_entry, fake_hub):
    hub = fake_hub.last
    for dev in (hub.devices[HT], hub.devices[WT]):
        _know(dev, ALL_TEMP + ALL_VALVE)
    flow = await _flow(hass, setup_entry)
    result = await flow.async_step_init()
    assert result["type"] == "abort" and result["reason"] == "config_known"


async def test_room_mate_left_out_brings_the_repair_back(hass, setup_entry, fake_hub):
    hub = fake_hub.last
    ir.async_delete_issue(hass, DOMAIN, f"config_unknown_{setup_entry.entry_id}")  # as after an earlier submit
    hub.on_config_unknown(hub.devices[HT], "temp", ["minimal", "fenster_dauer"])
    await hass.async_block_till_done()
    assert _issue(hass, setup_entry) is not None


async def test_repair_waits_while_the_settings_are_being_read(hass, setup_entry, fake_hub):
    """The hub still asks the device: no repair for that set until it gives up."""
    hub = fake_hub.last
    assert hub.read_back_delay is not None  # the coordinator turns reading on
    hub.reading = {(HT, "temp"), (HT, "valve")}
    await setup_entry.runtime_data.async_refresh_config_issue()
    devices = _issue(hass, setup_entry).translation_placeholders["devices"]
    assert "ht-bad" not in devices and "wt-wohnzimmer" in devices
    hub.reading = set()
    hub.on_config_unknown(hub.devices[HT], "temp", ["eco"])  # given up
    await hass.async_block_till_done()
    assert "ht-bad" in _issue(hass, setup_entry).translation_placeholders["devices"]


async def test_repair_stays_while_reading_so_ignoring_it_lasts(hass, setup_entry, fake_hub):
    """Deleting the issue at the start (nothing settled yet) would forget that the user
    ignored it; it stays until the sets are known or settled again."""
    hub = fake_hub.last
    assert _issue(hass, setup_entry) is not None
    hub.reading = {(HT, "temp"), (HT, "valve"), (WT, "temp"), (WT, "valve")}
    await setup_entry.runtime_data.async_refresh_config_issue()
    assert _issue(hass, setup_entry) is not None
