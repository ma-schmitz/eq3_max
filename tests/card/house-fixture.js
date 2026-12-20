// A small house for the house card tests (node and browser): a wall thermostat leads a room with
// two radiators (one filed under the dining room), a lone radiator in the bath (away, pending),
// an unavailable thermostat without area, and a climate of another integration.
function ent(entity_id, device_id, translation_key, extra = {}) {
  return { entity_id, device_id, platform: "eq3_max", translation_key, ...extra };
}

/** Wall thermostat in the living room leads a room with two radiators, one of them filed under
 *  the dining room; a lone radiator in the bath; an unavailable one in the hall. */
export function house() {
  const states = {
    "climate.wz_wand": { state: "heat", attributes: { friendly_name: "Wohnzimmer", current_temperature: 21.0, temperature: 21.5, preset_mode: "none", abwesend_temperatur: 16,
      raum: ["climate.wz_wand", "climate.wz_hk1", "climate.wz_hk2"], fenster: ["binary_sensor.wz_fenster"] } },
    "climate.wz_hk1": { state: "heat", attributes: { valve: 12, current_temperature: 20.5, temperature: 21.5, raum: ["climate.wz_wand", "climate.wz_hk1", "climate.wz_hk2"] } },
    "climate.wz_hk2": { state: "heat", attributes: { valve: 40, current_temperature: 20.0, temperature: 21.5, raum: ["climate.wz_wand", "climate.wz_hk1", "climate.wz_hk2"] } },
    "binary_sensor.wz_fenster": { state: "on", attributes: {} },
    "climate.bad": { state: "auto", attributes: { valve: 0, current_temperature: 22.4, temperature: 22.0, preset_mode: "away", bis: "2026-12-26T18:00:00+01:00",
      raum: ["climate.bad"], ausstehend: 15.0 } },
    "binary_sensor.bad_batterie": { state: "on", attributes: {} },
    "climate.flur": { state: "unavailable", attributes: {} },
    "climate.fremd": { state: "heat", attributes: { current_temperature: 19 } },
  };
  const entities = {
    "climate.wz_wand": ent("climate.wz_wand", "dw", "climate"),
    "climate.wz_hk1": ent("climate.wz_hk1", "d1", "climate"),
    "climate.wz_hk2": ent("climate.wz_hk2", "d2", "climate"),
    "sensor.wz_hk1_ventil": ent("sensor.wz_hk1_ventil", "d1", "ventil"),
    "sensor.wz_hk2_ventil": ent("sensor.wz_hk2_ventil", "d2", "ventil"),
    "climate.bad": ent("climate.bad", "db", "climate"),
    "sensor.bad_ventil": ent("sensor.bad_ventil", "db", "ventil"),
    "binary_sensor.bad_batterie": ent("binary_sensor.bad_batterie", "db", "lowbat"),
    "climate.flur": ent("climate.flur", "df", "climate"),
    "climate.fremd": { entity_id: "climate.fremd", device_id: "dx", platform: "other" },
  };
  const devices = {
    dw: { area_id: "wz", name: "Wohnzimmer Wand" }, d1: { area_id: "wz" }, d2: { area_id: "ez" },
    db: { area_id: "bad", name: "Bad" }, df: { area_id: null, name: "Flur" }, dx: { area_id: "wz" },
  };
  const areas = { wz: { area_id: "wz", name: "Wohnzimmer", floor_id: "eg" }, ez: { area_id: "ez", name: "Esszimmer", floor_id: "eg" },
    bad: { area_id: "bad", name: "Bad", floor_id: "og" } };
  const floors = { eg: { floor_id: "eg", name: "Erdgeschoss", level: 0 }, og: { floor_id: "og", name: "Obergeschoss", level: 1 } };
  return { states, entities, devices, areas, floors, locale: { language: "de" } };
}

