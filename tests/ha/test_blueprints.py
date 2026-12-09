"""The automation blueprints in blueprints/automation/eq3_max: they load and do what they say."""

import shutil
from pathlib import Path

import pytest
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import async_mock_service

SOURCE = Path(__file__).resolve().parents[2] / "blueprints" / "automation" / "eq3_max"


@pytest.fixture
def blueprints(hass):
    target = Path(hass.config.path("blueprints/automation/eq3_max"))
    shutil.copytree(SOURCE, target, dirs_exist_ok=True)
    yield
    shutil.rmtree(target, ignore_errors=True)


async def automation(hass, name, inputs):
    assert await async_setup_component(
        hass, "automation",
        {"automation": {"alias": name, "use_blueprint": {"path": f"eq3_max/{name}.yaml", "input": inputs}}},
    )
    await hass.async_block_till_done()
    state = hass.states.get(f"automation.{name}")
    assert state is not None and state.state == "on", state


async def test_heat_demand_switches_the_heat_source(hass, blueprints):
    hass.states.async_set("sensor.eq3_max_waermebedarf", "0")
    on = async_mock_service(hass, "homeassistant", "turn_on")
    off = async_mock_service(hass, "homeassistant", "turn_off")
    await automation(hass, "waermebedarf", {
        "heater": "switch.kessel", "on_delay": {"seconds": 0}, "off_delay": {"seconds": 0},
    })
    hass.states.async_set("sensor.eq3_max_waermebedarf", "40")
    await hass.async_block_till_done()
    assert [c.data["entity_id"] for c in on] == [["switch.kessel"]] and not off
    hass.states.async_set("sensor.eq3_max_waermebedarf", "15")  # between the thresholds
    await hass.async_block_till_done()
    assert not off
    hass.states.async_set("sensor.eq3_max_waermebedarf", "5")
    await hass.async_block_till_done()
    assert len(off) == 1 and len(on) == 1


async def test_heat_demand_respects_the_condition(hass, blueprints):
    hass.states.async_set("sensor.eq3_max_waermebedarf", "0")
    hass.states.async_set("input_boolean.heizperiode", "off")
    on = async_mock_service(hass, "homeassistant", "turn_on")
    await automation(hass, "waermebedarf", {
        "heater": "switch.kessel", "on_delay": {"seconds": 0},
        "condition": [{"condition": "state", "entity_id": "input_boolean.heizperiode", "state": "on"}],
    })
    hass.states.async_set("sensor.eq3_max_waermebedarf", "60")
    await hass.async_block_till_done()
    assert not on


async def test_away_sets_eco_and_return_auto(hass, blueprints):
    hass.states.async_set("person.marie", "home")
    preset = async_mock_service(hass, "climate", "set_preset_mode")
    hvac = async_mock_service(hass, "climate", "set_hvac_mode")
    await automation(hass, "abwesenheit", {
        "presence": "person.marie", "thermostats": {"entity_id": ["climate.ht_bad"]},
        "away_after": {"seconds": 0},
    })
    hass.states.async_set("person.marie", "not_home")
    await hass.async_block_till_done()
    assert [c.data["preset_mode"] for c in preset] == ["eco"]
    assert preset[0].data["entity_id"] == ["climate.ht_bad"]
    hass.states.async_set("person.marie", "home")
    await hass.async_block_till_done()
    assert [c.data["hvac_mode"] for c in hvac] == ["auto"] and len(preset) == 1


async def test_away_return_to_comfort(hass, blueprints):
    hass.states.async_set("zone.home", "1")
    preset = async_mock_service(hass, "climate", "set_preset_mode")
    await automation(hass, "abwesenheit", {
        "presence": "zone.home", "thermostats": {"entity_id": "climate.ht_bad"},
        "away_after": {"seconds": 0}, "on_return": "comfort",
    })
    hass.states.async_set("zone.home", "0")
    await hass.async_block_till_done()
    hass.states.async_set("zone.home", "2")
    await hass.async_block_till_done()
    assert [c.data["preset_mode"] for c in preset] == ["eco", "comfort"]


async def test_vacation(hass, blueprints):
    hass.states.async_set("input_boolean.urlaub", "off")
    hass.states.async_set("input_datetime.urlaub_ende", "2026-12-27 18:00:00")
    away = async_mock_service(hass, "eq3_max", "set_away")
    preset = async_mock_service(hass, "climate", "set_preset_mode")
    await automation(hass, "urlaub", {
        "switch": "input_boolean.urlaub", "end": "input_datetime.urlaub_ende",
        "thermostats": {"entity_id": ["climate.ht_bad"]}, "temperature": 14,
    })
    hass.states.async_set("input_boolean.urlaub", "on")
    await hass.async_block_till_done()
    assert away[0].data["until"] == "2026-12-27 18:00:00" and away[0].data["temperature"] == 14
    hass.states.async_set("input_boolean.urlaub", "off")
    await hass.async_block_till_done()
    assert [c.data["preset_mode"] for c in preset] == ["none"]
