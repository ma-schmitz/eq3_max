"""Action import_week_profile: week programs from an export file, nothing on air (#21)."""

import json

import pytest
from homeassistant.exceptions import ServiceValidationError

from custom_components.eq3_max.const import DOMAIN

from .conftest import HT, WT

SAT = [{"temperature": 17.0, "until": "06:00"}, {"temperature": 21.0, "until": "24:00"}]
MON = [{"temperature": 18.5, "until": "05:30"}, {"temperature": 20.0, "until": "24:00"}]


def export_file(tmp_path, devices):
    path = tmp_path / "eq3_max_export.json"
    path.write_text(json.dumps({"version": 1, "devices": devices}))
    return str(path)


def item(serial, address, device_type, profile):
    return {"serial": serial, "address": address, "device_type": device_type, "week_profile": profile}


async def run(hass, path, **kw):
    return await hass.services.async_call(
        DOMAIN, "import_week_profile", {"path": path, **kw}, blocking=True, return_response=True
    )


async def test_unknown_days_are_taken_and_nothing_is_sent(hass, setup_entry, fake_hub, tmp_path):
    hass.config.allowlist_external_dirs.add(str(tmp_path))
    hub = fake_hub.last
    hub.devices[HT].week_profile["Montag"] = [{"temperature": 21.0, "until": "24:00"}]
    path = export_file(tmp_path, [
        item("MEQ9000007", HT, 1, {"Samstag": SAT, "Montag": MON}),
        item("NEQ9000011", WT, 3, {"Samstag": SAT, "Dienstag": [{"temperature": 17.0, "until": "20:00"}]}),
        item("MEQ0000099", 0x123456, 1, {"Samstag": SAT}),
    ])
    result = await run(hass, path)
    assert result == {
        "devices": [
            {"name": "ht-bad", "serial": "MEQ9000007", "days": ["Samstag"]},
            {"name": "wt-wohnzimmer", "serial": "NEQ9000011", "days": ["Samstag"]},
        ],
        "not_found": ["MEQ0000099"],
    }
    assert hub.devices[HT].week_profile["Samstag"] == SAT
    assert hub.devices[HT].week_profile["Montag"] == [{"temperature": 21.0, "until": "24:00"}]  # known, kept
    assert "Dienstag" not in hub.devices[WT].week_profile  # does not end at 24:00
    assert hub.week_profiles == [] and hub.profile_writes == []


async def test_overwrite_replaces_known_and_doubtful_days(hass, setup_entry, fake_hub, tmp_path):
    hass.config.allowlist_external_dirs.add(str(tmp_path))
    hub = fake_hub.last
    dev = hub.devices[HT]
    dev.week_profile["Montag"] = [{"temperature": 21.0, "until": "24:00"}]
    dev.week_profile_doubt = ["Samstag"]
    path = export_file(tmp_path, [item("MEQ9000007", HT, 1, {"Samstag": SAT, "Montag": MON})])
    assert (await run(hass, path))["devices"] == []  # nothing unknown
    result = await run(hass, path, overwrite=True)
    assert result["devices"][0]["days"] == ["Samstag", "Montag"]
    assert dev.week_profile["Montag"] == MON and dev.week_profile_doubt == []


async def test_day_being_written_is_left_alone(hass, setup_entry, fake_hub, tmp_path):
    hass.config.allowlist_external_dirs.add(str(tmp_path))
    dev = fake_hub.last.devices[HT]
    dev.week_profile_writing = ["Samstag"]
    path = export_file(tmp_path, [item("MEQ9000007", HT, 1, {"Samstag": SAT, "Montag": MON})])
    assert (await run(hass, path, overwrite=True))["devices"][0]["days"] == ["Montag"]


async def test_unreadable_file_and_file_without_programs(hass, setup_entry, fake_hub, tmp_path):
    hass.config.allowlist_external_dirs.add(str(tmp_path))
    with pytest.raises(ServiceValidationError) as err:
        await run(hass, str(tmp_path / "missing.json"))
    assert err.value.translation_key == "import_file_unreadable"
    path = export_file(tmp_path, [{"serial": "MEQ9000007", "address": HT, "device_type": 1}])
    with pytest.raises(ServiceValidationError) as err:
        await run(hass, path)
    assert err.value.translation_key == "import_no_week_profile"


async def test_a_file_outside_config_and_allowed_dirs_is_refused(hass, setup_entry, fake_hub, tmp_path):
    path = export_file(tmp_path, [item("MEQ9000007", HT, 1, {"Samstag": SAT})])
    with pytest.raises(ServiceValidationError) as err:
        await run(hass, path)
    assert err.value.translation_key == "import_path_not_allowed"
    with pytest.raises(ServiceValidationError) as err:
        await run(hass, hass.config.path("..", "etc", "passwd"))
    assert err.value.translation_key == "import_path_not_allowed"


async def test_a_file_in_the_config_dir_is_read(hass, setup_entry, fake_hub):
    path = hass.config.path("eq3_max_export.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump({"version": 1, "devices": [item("MEQ9000007", HT, 1, {"Samstag": SAT})]}, handle)
    result = await run(hass, path)
    assert result["devices"][0]["serial"] == "MEQ9000007"
