// Shared balancing graphic (eq3-max-balancing.js): pure functions.
import { test } from "node:test";
import assert from "node:assert/strict";

globalThis.HTMLElement = undefined;
const mod = await import("../../custom_components/eq3_max/frontend/eq3-max-balancing.js");
const { tone, flow, fillSeconds, floors, historyPoints, esc, graphicSvg, moduleUrl } = mod;

const row = (extra = {}) => ({ room: "r", name: "Raum", kind: "wall", limit: 100, suggested: null, hint: null, blocked: null,
  rise: 2, steady: 30, rises: [], history: [], area_id: null, ...extra });

test("tone follows the suggestion and the hints", () => {
  assert.equal(tone(row({ suggested: 90 })), "fast");
  assert.equal(tone(row({ limit: 80, suggested: 90 })), "slow");
  assert.equal(tone(row()), "ok");
  assert.equal(tone(row({ hint: "learning" })), "learning");
  assert.equal(tone(row({ hint: "unread", suggested: 90 })), "learning");
  assert.equal(tone(row({ rise: null, steady: null })), "learning");
  assert.equal(tone(row({ blocked: "excluded", suggested: 90 })), "off");
});

test("flow: width and speed grow with valve maximum, no NaN without a limit", () => {
  assert.deepEqual(flow(100), { width: 10, seconds: 0.9 });
  assert.deepEqual(flow(0), { width: 3, seconds: 2.4 });
  assert.deepEqual(flow(null), flow(100));
  assert.deepEqual(flow(250), flow(100));
  assert.ok(flow(50).width > 3 && flow(50).width < 10);
});

test("fillSeconds: faster rooms fill faster, none without a rate", () => {
  assert.equal(fillSeconds(null), 0);
  assert.equal(fillSeconds(0), 0);
  assert.equal(fillSeconds(3), 2);
  assert.equal(fillSeconds(0.1), 12);
  assert.equal(fillSeconds(100), 1.5);
});

test("floors: by level from the top, rooms without floor last, null without any floor", () => {
  const hass = {
    areas: { eg: { floor_id: "f0" }, og: { floor_id: "f1" }, og2: { floor_id: "f1" }, flur: { floor_id: null } },
    floors: { f0: { name: "Erdgeschoss", level: 0 }, f1: { name: "Obergeschoss", level: 1 } },
  };
  const rows = [row({ room: "a", name: "Bad", area_id: "og2" }), row({ room: "b", name: "Küche", area_id: "eg" }),
    row({ room: "c", name: "Arbeitszimmer", area_id: "og" }), row({ room: "d", name: "Flur", area_id: "flur" }),
    row({ room: "e", name: "Keller", area_id: null })];
  const out = floors(rows, hass);
  assert.deepEqual(out.map((f) => f.name), ["Obergeschoss", "Erdgeschoss", null]);
  assert.deepEqual(out[0].rooms.map((r) => r.room), ["c", "a"]);
  assert.deepEqual(out[2].rooms.map((r) => r.room), ["d", "e"]);
  assert.equal(floors(rows, { areas: {}, floors: {} }), null);
  assert.equal(floors(rows, undefined), null);
});

test("historyPoints: rise line, valve steps and median inside the box", () => {
  const r = row({ limit: 90, rises: [[1000, 3], [2000, 2], [3000, 1]],
    history: [{ t: 1500, old: 100, new: 90, source: "auto", reason: "fast" }] });
  const p = historyPoints(r, 300, 100, 2);
  const pts = (s) => s.split(" ").map((xy) => xy.split(",").map(Number));
  for (const [x, y] of [...pts(p.rise), ...pts(p.limit)]) {
    assert.ok(x >= 0 && x <= 300 && y >= 0 && y <= 100, `${x},${y}`);
  }
  assert.equal(pts(p.rise).length, 3);
  assert.ok(pts(p.rise)[0][1] < pts(p.rise)[2][1]);                    // höhere Rate = weiter oben
  assert.deepEqual(pts(p.limit).map(([, y]) => y), [0, 0, 10, 10]);     // 100 → 90 als Stufe
  assert.ok(p.median > 0 && p.median < 100);
  const empty = historyPoints(row({ rises: [], history: [] }), 300, 100, null);
  assert.equal(empty.rise, "");
  assert.equal(empty.median, null);
  assert.ok(!/NaN/.test(empty.limit));
});

test("esc keeps names as text", () => {
  assert.equal(esc(`<b>"A" & 'B'</b>`), "&lt;b&gt;&quot;A&quot; &amp; &#39;B&#39;&lt;/b&gt;");
  assert.equal(esc(null), "");
});

test("graphicSvg: escapes names, no NaN, house only with floors", () => {
  const data = { mode: "suggest", median_rise: 2.1, median_steady: 30, rooms: [
    row({ room: "x", name: "<img onerror=1>", suggested: 90 }), row({ room: "y", name: "Flur", rise: null, steady: null, hint: "learning", limit: null })] };
  const pipes = graphicSvg(data, { lang: "de", layout: "pipes" });
  assert.ok(!pipes.includes("<img"));
  assert.ok(pipes.includes("&lt;img onerror=1&gt;"));
  assert.ok(!/NaN|undefined/.test(pipes));
  assert.ok(pipes.includes('data-room="x"'));
  const auto = graphicSvg(data, { lang: "de", layout: "auto", hass: { areas: {}, floors: {} } });
  assert.ok(auto.includes('data-layout="pipes"'));
  const hass = { areas: { a: { floor_id: "f" } }, floors: { f: { name: "EG", level: 0 } } };
  data.rooms[0].area_id = "a";
  const house = graphicSvg(data, { lang: "en", layout: "auto", hass });
  assert.ok(house.includes('data-layout="house"'));
  assert.ok(house.includes("No floor"));
  assert.ok(!/NaN|undefined/.test(house));
});

test("moduleUrl keeps the cache buster of the importing file", () => {
  assert.equal(moduleUrl("http://h/eq3_max_static/eq3-max-panel.js?v=0.14.0-abc"), "http://h/eq3_max_static/eq3-max-balancing.js?v=0.14.0-abc");
  assert.equal(moduleUrl("http://h/eq3_max_static/eq3-max-thermostat-card.js"), "http://h/eq3_max_static/eq3-max-balancing.js");
});

test("graphicSvg: no rooms keeps the boiler inside the picture", () => {
  const svg = graphicSvg({ mode: "suggest", rooms: [] }, { lang: "de", layout: "pipes" });
  assert.ok(!/[ "=](y|y1|y2)="-/.test(svg), svg);
  assert.ok(!/M64 -|V-/.test(svg), svg);
});

test("historyPoints: one heat-up event still gives a point to draw", () => {
  const pts = historyPoints({ limit: 100, rises: [[1000, 2]], history: [] }, 300, 110, 2);
  assert.equal(pts.dots.length, 1);
  assert.ok(pts.dots.every(([x, y]) => Number.isFinite(x) && Number.isFinite(y)));
});
