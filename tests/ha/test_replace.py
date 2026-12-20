"""Replacing a device (#29), Home Assistant side: the old device entry (id, area, name,
entity ids, history) carries on under the new serial, the new device's own entry goes."""

from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from custom_components.eq3_max.const import DOMAIN
from custom_components.eq3_max.protocol.devices import MaxDevice
from custom_components.eq3_max.protocol.messages import DeviceType

from .conftest import HT

NEW = 0x1A0001
OLD_SERIAL, NEW_SERIAL = "MEQ9000007", "NEW0000001"


async def _with_new(hass, entry, fake_hub):
    """Pair a new radiator thermostat (entry + reload, as after a PairPong)."""
    fake_hub.last.on_device_added(MaxDevice(NEW, NEW_SERIAL, DeviceType.HEATING_THERMOSTAT, name=NEW_SERIAL))
    await hass.async_block_till_done()
    assert NEW in fake_hub.last.devices
    return entry.runtime_data


def _entities(hass, entry, device_id):
    ent_reg = er.async_get(hass)
    return {e.unique_id: e.entity_id for e in er.async_entries_for_device(ent_reg, device_id, include_disabled_entities=True)}


async def test_replace_keeps_entity_ids_device_id_area_and_name(hass, setup_entry, fake_hub):
    coordinator = await _with_new(hass, setup_entry, fake_hub)
    dev_reg = dr.async_get(hass)
    old_entry = dev_reg.async_get_device(identifiers={(DOMAIN, OLD_SERIAL)})
    area = ar.async_get(hass).async_create("Bad")
    dev_reg.async_update_device(old_entry.id, area_id=area.id, name_by_user="Heizung Bad")
    before = _entities(hass, setup_entry, old_entry.id)
    await coordinator.async_replace(OLD_SERIAL, NEW_SERIAL)
    await hass.async_block_till_done()
    kept = dev_reg.async_get(old_entry.id)
    assert kept is not None and (DOMAIN, NEW_SERIAL) in kept.identifiers
    assert kept.area_id == area.id and kept.name_by_user == "Heizung Bad"
    after = _entities(hass, setup_entry, old_entry.id)
    assert sorted(after.values()) == sorted(before.values())                  # gleiche Entity-IDs
    assert all(uid.startswith(f"{NEW_SERIAL}_") for uid in after)
    assert hass.states.get("climate.ht_bad") is not None


async def test_replace_removes_the_old_from_entry_and_the_new_devices_own_entry(hass, setup_entry, fake_hub):
    coordinator = await _with_new(hass, setup_entry, fake_hub)
    dev_reg = dr.async_get(hass)
    own = dev_reg.async_get_device(identifiers={(DOMAIN, NEW_SERIAL)})
    own_entities = list(_entities(hass, setup_entry, own.id).values())
    await coordinator.async_replace(OLD_SERIAL, NEW_SERIAL)
    await hass.async_block_till_done()
    serials = [d["serial"] for d in setup_entry.data["devices"]]
    assert OLD_SERIAL not in serials and NEW_SERIAL in serials
    item = next(d for d in setup_entry.data["devices"] if d["serial"] == NEW_SERIAL)
    assert item["name"] == "ht-bad"
    assert dev_reg.async_get(own.id) is None
    for entity_id in own_entities:
        assert er.async_get(hass).async_get(entity_id) is None
        assert hass.states.get(entity_id) is None or hass.states.get(entity_id).attributes.get("restored")
    assert HT not in fake_hub.last.devices and NEW in fake_hub.last.devices


async def test_replace_creates_entities_the_old_did_not_have(hass, setup_entry, fake_hub):
    coordinator = await _with_new(hass, setup_entry, fake_hub)
    dev_reg = dr.async_get(hass)
    ent_reg = er.async_get(hass)
    old_entry = dev_reg.async_get_device(identifiers={(DOMAIN, OLD_SERIAL)})
    old_entities = _entities(hass, setup_entry, old_entry.id)
    gone_uid, gone_id = next((uid, eid) for uid, eid in old_entities.items() if not eid.startswith("climate."))
    ent_reg.async_remove(gone_id)                                              # beim alten nie angelegt
    await coordinator.async_replace(OLD_SERIAL, NEW_SERIAL)
    await hass.async_block_till_done()
    key = gone_uid[len(OLD_SERIAL) + 1:]
    assert ent_reg.async_get_entity_id(gone_id.split(".")[0], DOMAIN, f"{NEW_SERIAL}_{key}") is not None


async def test_replace_saves_before_the_reload(hass, setup_entry, fake_hub, hass_storage):
    coordinator = await _with_new(hass, setup_entry, fake_hub)
    hub = fake_hub.last
    hub.devices[NEW].week_profile_pending = {"Montag": [{"temperature": 21.0, "until": "24:00"}]}
    started = []
    orig_init = fake_hub.__init__

    def snapshot(self, *a, **kw):
        stored = next(v for k, v in hass_storage.items() if k.startswith(DOMAIN))
        started.append(stored["data"]["devices"].get(str(NEW), {}).get("week_profile_pending"))
        orig_init(self, *a, **kw)

    fake_hub.__init__ = snapshot
    try:
        await coordinator.async_replace(OLD_SERIAL, NEW_SERIAL)
        await hass.async_block_till_done()
    finally:
        fake_hub.__init__ = orig_init
    assert started == [{"Montag": [{"temperature": 21.0, "until": "24:00"}]}]
