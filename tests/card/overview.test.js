// House card (eq3-max-overview-card): rooms, groups, counts, away (#27).
import { test } from "node:test";
import assert from "node:assert/strict";

globalThis.HTMLElement = undefined;
const card = await import("../../custom_components/eq3_max/frontend/eq3-max-thermostat-card.js");
const { overviewRows, overviewGroups, overviewCounts, awayDefaults, awayUntilValue, awayState, awayTargets, endTargets, pendingAway, AWAY_WARN_S, panelUrl } = card;
const { house } = await import("./house-fixture.js");

const byEntity = (rows) => Object.fromEntries(rows.map((r) => [r.entity, r]));

test("overviewRows: a wall thermostat leads its room, its radiators are no rows", () => {
  const rows = byEntity(overviewRows(house()));
  assert.ok(rows["climate.wz_wand"]);
  assert.equal(rows["climate.wz_hk1"], undefined);
  assert.equal(rows["climate.wz_hk2"], undefined);                // auch nicht im Esszimmer
  const wz = rows["climate.wz_wand"];
  assert.equal(wz.isWall, true);
  assert.equal(wz.areaId, "wz");
  assert.equal(wz.valve, 40);
  assert.deepEqual(wz.members, ["climate.wz_wand"]);
  assert.equal(wz.heating, true);
  assert.equal(wz.window, true);
});

test("overviewRows: radiators without a wall are one row each", () => {
  const bad = byEntity(overviewRows(house()))["climate.bad"];
  assert.equal(bad.isWall, false);
  assert.equal(bad.areaId, "bad");
  assert.equal(bad.valve, 0);
  assert.equal(bad.heating, false);
  assert.equal(bad.lowBattery, true);
  assert.equal(bad.preset, "away");
  assert.equal(bad.pending, true);
  assert.equal(bad.until, "2026-12-26T18:00:00+01:00");
  assert.equal(bad.name, "Bad");
});

test("overviewRows: an unavailable thermostat stays, marked, not heating", () => {
  const flur = byEntity(overviewRows(house()))["climate.flur"];
  assert.equal(flur.unavailable, true);
  assert.equal(flur.heating, false);
  assert.equal(flur.areaId, null);
  assert.deepEqual(flur.members, ["climate.flur"]);
});

test("overviewRows: only climate entities of eq3_max", () => {
  const rows = overviewRows(house());
  assert.deepEqual(rows.map((r) => r.entity).sort(), ["climate.bad", "climate.flur", "climate.wz_wand"]);
});

test("overviewGroups: floors then names, no area last, filter", () => {
  const hass = house();
  const rows = overviewRows(hass);
  assert.deepEqual(overviewGroups(hass, rows, []).map((g) => [g.areaId, g.name, g.rows.length]),
    [["wz", "Wohnzimmer", 1], ["bad", "Bad", 1], [null, "Ohne Bereich", 1]]);
  assert.deepEqual(overviewGroups(hass, rows, ["bad"]).map((g) => g.areaId), ["bad"]);
});

test("overviewGroups: a filter without hits gives nothing", () => {
  const hass = house();
  assert.deepEqual(overviewGroups(hass, overviewRows(hass), ["ez"]), []);
});

test("overviewCounts: heating, open windows, weak batteries", () => {
  const rows = overviewRows(house());
  assert.deepEqual(overviewCounts(rows), { heating: 1, windows: 1, lowBattery: 1 });
  assert.deepEqual(overviewCounts([]), { heating: 0, windows: 0, lowBattery: 0 });
});

test("awayDefaults: tomorrow 18:00", () => {
  const { until } = awayDefaults(new Date(2026, 11, 31, 22, 15));
  assert.deepEqual([until.getFullYear(), until.getMonth(), until.getDate(), until.getHours(), until.getMinutes()], [2027, 0, 1, 18, 0]);
  assert.equal(awayUntilValue(until), "2027-01-01 18:00:00");
  assert.equal(AWAY_WARN_S, 600);
});

test("awayTargets: all, filtered, wall room once", () => {
  const rows = overviewRows(house());
  assert.deepEqual(awayTargets(rows, "all").sort(), ["climate.bad", "climate.flur", "climate.wz_wand"]);
  assert.deepEqual(awayTargets(rows, ["wz"]), ["climate.wz_wand"]);      // nicht die Heizkörper des Raums
  assert.deepEqual(awayTargets(rows, ["wz", "bad"]).sort(), ["climate.bad", "climate.wz_wand"]);
  assert.deepEqual(awayTargets(rows, []), []);
});

test("endTargets: only rooms that are away", () => {
  const rows = overviewRows(house());
  assert.deepEqual(endTargets(rows), ["climate.bad"]);                   // Wohnzimmer steht manuell: bleibt
});

test("pendingAway: only sent rows still pending", () => {
  const rows = overviewRows(house());
  assert.deepEqual(pendingAway(rows, ["climate.bad", "climate.wz_wand"]).map((r) => r.entity), ["climate.bad"]);
  assert.deepEqual(pendingAway(rows, ["climate.wz_wand"]), []);
});

test("awayState: earliest end", () => {
  const hass = house();
  hass.states["climate.wz_wand"].attributes = { ...hass.states["climate.wz_wand"].attributes, preset_mode: "away", bis: "2026-12-24T12:00:00+01:00" };
  const state = awayState(overviewRows(hass));
  assert.deepEqual(state.active.map((r) => r.entity).sort(), ["climate.bad", "climate.wz_wand"]);
  assert.equal(state.until, "2026-12-24T12:00:00+01:00");
  assert.deepEqual(awayState([]), { active: [], until: null });
});

test("panelUrl: from the registered panel, else the static path", () => {
  const url = "/eq3_max_static/eq3-max-panel.js?v=0.13.1-abc";
  assert.equal(panelUrl({ panels: { "eq3-max": { config: { _panel_custom: { module_url: url } } } } }), url);
  assert.equal(panelUrl({ panels: {} }), "/eq3_max_static/eq3-max-panel.js");
  assert.equal(panelUrl({}), "/eq3_max_static/eq3-max-panel.js");
});

test("overviewRows: a room row carries pending, battery and radio error of its hidden radiators", () => {
  const hass = house();
  // Virtual wall: the wall itself never pends, its radiators do (virtual_wall._adopt).
  hass.states["climate.wz_hk2"].attributes = { ...hass.states["climate.wz_hk2"].attributes, ausstehend: 16 };
  hass.entities["binary_sensor.wz_hk1_batterie"] = { entity_id: "binary_sensor.wz_hk1_batterie", device_id: "d1", platform: "eq3_max", translation_key: "lowbat" };
  hass.states["binary_sensor.wz_hk1_batterie"] = { state: "on", attributes: {} };
  hass.entities["binary_sensor.wz_hk2_funk"] = { entity_id: "binary_sensor.wz_hk2_funk", device_id: "d2", platform: "eq3_max", translation_key: "funkfehler" };
  hass.states["binary_sensor.wz_hk2_funk"] = { state: "on", attributes: {} };
  const rows = overviewRows(hass);
  const wz = rows.find((r) => r.entity === "climate.wz_wand");
  assert.equal(wz.pending, true);
  assert.equal(wz.lowBattery, true);
  assert.equal(wz.rf, true);
  assert.deepEqual(pendingAway(rows, ["climate.wz_wand"]).map((r) => r.entity), ["climate.wz_wand"]);
  assert.equal(overviewCounts(rows).lowBattery, 2);
});

test("card picker names follow the language of Home Assistant", async () => {
  const { pickerInfo, pickerLang } = await import("../../custom_components/eq3_max/frontend/eq3-max-thermostat-card.js");
  assert.equal(pickerInfo("de").house.name, "eQ-3 MAX! Haus");
  assert.equal(pickerInfo("de").admin.name, "eQ-3 MAX! Verwaltung");
  assert.equal(pickerInfo("en").house.name, "eQ-3 MAX! House");
  assert.equal(pickerInfo("en").admin.name, "eQ-3 MAX! Admin");
  assert.equal(pickerInfo("nl").house.name, "eQ-3 MAX! Huis");
  assert.equal(pickerInfo("nl").admin.name, "eQ-3 MAX! Beheer");
  assert.equal(pickerInfo("fr").house.name, "eQ-3 MAX! House");
  for (const lang of ["de", "en", "nl"]) {
    for (const key of ["thermostat", "house", "admin"]) assert.ok(pickerInfo(lang)[key].description.length > 20);
  }
  assert.equal(pickerLang({ language: "de-DE" }, "en-US"), "de");
  assert.equal(pickerLang(undefined, "nl-BE"), "nl");
  assert.equal(pickerLang(undefined, undefined), "en");
});

test("balancing card: picker, module url, model", async () => {
  const { pickerInfo, balancingModuleUrl, balancingCardModel, balancingPanelPath } = await import("../../custom_components/eq3_max/frontend/eq3-max-thermostat-card.js");
  assert.equal(pickerInfo("de").balancing.name, "eQ-3 MAX! Abgleich");
  assert.equal(pickerInfo("en").balancing.name, "eQ-3 MAX! Balancing");
  assert.equal(pickerInfo("nl").balancing.name, "eQ-3 MAX! Inregelen");
  assert.equal(balancingModuleUrl("http://h/eq3_max_static/eq3-max-thermostat-card.js?v=0.14.0-ab"), "http://h/eq3_max_static/eq3-max-balancing.js?v=0.14.0-ab");
  const room = (r, limit, suggested, extra = {}) => ({ room: r, name: r, limit, suggested, hint: null, blocked: null, ...extra });
  const result = { entries: [
    { entry_id: "a", title: "A", mode: "suggest", rooms: [room("x", 100, 90), room("y", 80, null), room("z", 80, 90, { blocked: "excluded" })] },
    { entry_id: "b", title: "B", mode: "auto", rooms: [room("q", 70, 80)] },
  ] };
  const all = balancingCardModel(result, {});
  assert.deepEqual(all.entries.map((e) => e.entry_id), ["a", "b"]);
  assert.equal(all.entries[0].open, 1);                                 // ausgenommen zählt nicht
  assert.equal(all.multi, true);
  const one = balancingCardModel(result, { entry: "b" });
  assert.deepEqual(one.entries.map((e) => e.entry_id), ["b"]);
  assert.equal(one.multi, false);
  assert.deepEqual(balancingCardModel({ entries: [] }, {}).entries, []);
  assert.deepEqual(balancingCardModel(undefined, {}).entries, []);
  assert.equal(balancingPanelPath("x y"), "/eq3-max?tab=abgleich&room=x%20y");
  assert.equal(balancingPanelPath(), "/eq3-max?tab=abgleich");
});
