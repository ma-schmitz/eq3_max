// Pure functions of the panel "eQ-3 MAX!" (order of areas and devices).
import { test } from "node:test";
import assert from "node:assert/strict";

// The module defines its element at load: stand-ins for the browser.
globalThis.HTMLElement = class {};
globalThis.customElements = { get: () => undefined, define: () => {} };
const { applyOrder, balancingReason, moveKey, panelTabs, panelView, reception, replaceOptions } = await import("../../custom_components/eq3_max/frontend/eq3-max-panel.js");

const key = (item) => item.id;
const items = [{ id: "bad" }, { id: "flur" }, { id: "kueche" }, { id: "" }];

test("applyOrder: without a stored order the default stays", () => {
  assert.equal(applyOrder(items, key, undefined), items);
  assert.equal(applyOrder(items, key, []), items);
});

test("applyOrder: stored keys first, new ones behind in default order, gone ones ignored", () => {
  const result = applyOrder(items, key, ["kueche", "weg", "bad"]);
  assert.deepEqual(result.map(key), ["kueche", "bad", "flur", ""]);
});

test("moveKey: one place forward or back, nothing at the ends or for an unknown key", () => {
  const keys = ["a", "b", "c"];
  assert.deepEqual(moveKey(keys, "b", -1), ["b", "a", "c"]);
  assert.deepEqual(moveKey(keys, "b", +1), ["a", "c", "b"]);
  assert.equal(moveKey(keys, "a", -1), keys);
  assert.equal(moveKey(keys, "c", +1), keys);
  assert.equal(moveKey(keys, "x", +1), keys);
  assert.deepEqual(keys, ["a", "b", "c"]);
});

test("reception: verdict over the modules", () => {
  const radios = [{ id: "" }, { id: "keller" }];
  const dev = (rssi_by_radio, radio = "") => ({ radio, state: { rssi_by_radio } });
  assert.equal(reception(radios, dev({})).verdict, "none");
  assert.deepEqual(reception(radios, dev({ "": -60, keller: -75 })), { best: "", value: -60, verdict: "good" });
  assert.equal(reception(radios, dev({ "": -88, keller: -90 })).verdict, "weak");
  // Assigned to the main module, the cellar one hears it 10 dB better.
  assert.deepEqual(reception(radios, dev({ "": -80, keller: -70 })), { best: "keller", value: -70, verdict: "better" });
  // Less than 6 dB: not worth switching.
  assert.equal(reception(radios, dev({ "": -74, keller: -70 })).verdict, "good");
  // Assigned module never heard it, another did.
  assert.equal(reception(radios, dev({ keller: -70 })).verdict, "better");
});

test("reception: one module falls back to the device's RSSI", () => {
  assert.equal(reception([], { radio: "", state: { rssi: -70 } }).verdict, "good");
  assert.equal(reception([{ id: "" }], { radio: "", state: { rssi: -90, rssi_by_radio: {} } }).verdict, "weak");
  assert.equal(reception([], { radio: "", state: { rssi: null } }).verdict, "none");
});


test("replaceOptions: the candidates named by the server, by name, with serial", () => {
  const entry = { devices: [
    { serial: "B2", name: "Neu Bad" }, { serial: "A1", name: "Alt" }, { serial: "C3", name: "Anderes" },
  ] };
  const dev = { serial: "A1", replace_candidates: ["C3", "B2", "X9"] };
  assert.deepEqual(replaceOptions(entry, dev), [
    { serial: "C3", name: "Anderes", label: "Anderes · C3", fresh: false },
    { serial: "B2", name: "Neu Bad", label: "Neu Bad · B2", fresh: false },
  ]);
  assert.deepEqual(replaceOptions(entry, { serial: "A1" }), []);
});

test("replaceOptions: freshly paired ones (server hint) first and marked", () => {
  const entry = { devices: [
    { serial: "B2", name: "Bad" }, { serial: "N9", name: "NEQ9", replace_hint: true }, { serial: "A1", name: "Alt" },
  ] };
  const result = replaceOptions(entry, { serial: "A1", replace_candidates: ["B2", "N9"] });
  assert.deepEqual(result.map((o) => [o.serial, o.fresh]), [["N9", true], ["B2", false]]);
});


// --- Abgleich (#30) ------------------------------------------------------------------------
const row = (extra) => ({ reason: null, hint: null, blocked: null, events: 0, days: 0, ...extra });

test("balancingReason: ein Satz je Grund", () => {
  const cases = {
    not_reached: "Erreicht", slow: "langsamer", steady_high: "weiter offen",
    fast: "schneller", relieve: "Entlastet", steady_low: "weniger offen",
  };
  for (const [reason, word] of Object.entries(cases)) {
    assert.ok(balancingReason(row({ reason }), "de").includes(word), reason);
  }
});

test("balancingReason: Hinweise und Sperren", () => {
  assert.equal(balancingReason(row({ hint: "learning", events: 2, days: 5 }), "de"), "Lernt noch – 2 Ereignisse, 5 Tage.");
  assert.ok(balancingReason(row({ hint: "check_supply" }), "de").includes("Vorlauf"));
  assert.ok(balancingReason(row({ hint: "oversupplied" }), "de").includes("reichlich"));
  assert.ok(balancingReason(row({ hint: "unread" }), "de").includes("nicht gelesen"));
  assert.ok(balancingReason(row({ blocked: "excluded" }), "de").includes("ausgenommen"));
  assert.ok(balancingReason(row({ blocked: "frozen" }), "de").includes("Eingefroren"));
  assert.ok(balancingReason(row({ blocked: "manual" }), "de").includes("Hand"));
  assert.ok(balancingReason(row({ blocked: "week" }), "de").includes("Woche"));
  assert.equal(balancingReason(row({}), "de"), "Passt – kein Schritt nötig.");
});

test("balancingReason: Grund und Sperre zusammen, andere Sprachen", () => {
  const both = balancingReason(row({ reason: "slow", blocked: "week" }), "de");
  assert.ok(both.includes("langsamer") && both.includes("Woche"));
  assert.equal(balancingReason(row({ hint: "learning", events: 1, days: 2 }), "en"), "Still learning – 1 heat-ups, 2 days.");
  assert.ok(balancingReason(row({ reason: "fast" }), "nl").includes("sneller"));
  assert.equal(balancingReason(row({}), "de"), "Passt – kein Schritt nötig.");   // Sprache zurückgesetzt
});

test("panelTabs: Reiter nur mit eingeschaltetem Abgleich", () => {
  assert.deepEqual(panelTabs({}), []);
  assert.deepEqual(panelTabs(undefined), []);
  assert.deepEqual(panelTabs({ a: { mode: "off", rooms: [] } }), []);
  assert.deepEqual(panelTabs({ a: { mode: "off", rooms: [] }, b: { mode: "suggest", rooms: [] } }), ["devices", "balancing"]);
  assert.deepEqual(panelTabs({ a: { mode: "auto", rooms: [] } }), ["devices", "balancing"]);
});

test("panelView: Adresse wählt Reiter und Raum", () => {
  assert.deepEqual(panelView("?tab=abgleich&room=NEQ1"), { view: "balancing", room: "NEQ1" });
  assert.deepEqual(panelView("?tab=abgleich"), { view: "balancing", room: null });
  assert.deepEqual(panelView(""), { view: "devices", room: null });
  assert.deepEqual(panelView("?tab=quatsch&room=x"), { view: "devices", room: null });
});
