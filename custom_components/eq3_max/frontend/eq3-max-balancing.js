// eq3_max: the hydraulic balancing graphic (#30), shared by the page "eQ-3 MAX!" (tab
// "Abgleich") and the dashboard card eq3-max-balancing-card. Pure functions on top, the
// element eq3-max-balancing-graphic below. Animation in CSS, off with reduced motion.

const TEXTS = {
  en: {
    "Kessel": "Boiler", "Hausmittel": "House median", "Ohne Etage": "No floor", "lernt noch": "still learning",
    "passt": "fits", "ausgenommen": "excluded", "Dauerventil {v} %": "steady valve {v} %", "max. {v} %": "max. {v} %",
    "Aufheizrate": "Heat-up rate", "zu schnell": "too fast", "zu langsam": "too slow",
    "Strömung je Raum nach „Ventil maximal“": "Flow per room by \"valve maximum\"",
  },
  nl: {
    "Kessel": "Ketel", "Hausmittel": "Huisgemiddelde", "Ohne Etage": "Zonder verdieping", "lernt noch": "leert nog",
    "passt": "klopt", "ausgenommen": "uitgesloten", "Dauerventil {v} %": "vaste klep {v} %", "max. {v} %": "max. {v} %",
    "Aufheizrate": "Opwarmsnelheid", "zu schnell": "te snel", "zu langsam": "te langzaam",
    "Strömung je Raum nach „Ventil maximal“": "Stroming per ruimte naar „klep maximaal”",
  },
};

export function t(lang, key, vars = {}) {
  const short = String(lang || "de").split("-")[0];
  const text = (TEXTS[short] && TEXTS[short][key]) || key;
  return text.replace(/\{(\w+)\}/g, (_, k) => (vars[k] ?? ""));
}

export function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;" })[c]);
}

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const round = (v, d = 2) => Math.round(v * 10 ** d) / 10 ** d;

/** Room tone: fast (throttled), slow (gets more), ok, learning, off (excluded). */
export function tone(row) {
  if (row.blocked === "excluded") return "off";
  if (row.hint === "learning" || row.hint === "unread") return "learning";
  if (row.suggested != null && row.limit != null && row.suggested < row.limit) return "fast";
  if (row.suggested != null && row.limit != null && row.suggested > row.limit) return "slow";
  if (row.rise == null && row.steady == null) return "learning";
  return "ok";
}

/** Pipe width (px) and duration of one flow cycle (s) by valve maximum. */
export function flow(limit) {
  const v = clamp(limit == null || Number.isNaN(Number(limit)) ? 100 : Number(limit), 0, 100) / 100;
  return { width: round(3 + 7 * v, 1), seconds: round(2.4 - 1.5 * v, 2) };
}

/** Seconds the radiator takes to fill in the graphic: faster rooms fill faster. */
export function fillSeconds(rise) {
  if (rise == null || !(rise > 0)) return 0;
  return round(clamp(6 / rise, 1.5, 12), 1);
}

/** Rows by Home Assistant floor, top floor first; null if no row's area has a floor. */
export function floors(rows, hass) {
  const areas = hass?.areas || {};
  const known = hass?.floors || {};
  const floorOf = (row) => {
    const id = row.area_id ? areas[row.area_id]?.floor_id : null;
    return id && known[id] ? id : null;
  };
  if (!rows.some((r) => floorOf(r))) return null;
  const byName = (a, b) => String(a.name).localeCompare(String(b.name));
  const groups = new Map();
  for (const row of rows) {
    const id = floorOf(row);
    if (!groups.has(id)) groups.set(id, []);
    groups.get(id).push(row);
  }
  const level = (id) => (typeof known[id]?.level === "number" ? known[id].level : -Infinity);
  return [...groups.entries()]
    .sort(([a], [b]) => (a === null) - (b === null) || level(b) - level(a) || String(known[a]?.name).localeCompare(String(known[b]?.name)))
    .map(([id, rooms]) => ({ id, name: id ? known[id].name : null, level: id ? known[id].level ?? null : null, rooms: rooms.sort(byName) }));
}

/** Points for the history chart: heat-up rates, valve maximum as steps, the house median. */
export function historyPoints(row, width, height, medianRise) {
  const rises = (row.rises || []).filter(([tt, v]) => tt != null && v != null);
  const steps = (row.history || []).filter((s) => s.t != null);
  const times = [...rises.map(([tt]) => tt), ...steps.map((s) => s.t)];
  const t0 = times.length ? Math.min(...times) : 0;
  const t1 = times.length ? Math.max(...times) : 1;
  const span = t1 > t0 ? t1 - t0 : 1;
  const x = (tt) => round(times.length > 1 ? ((tt - t0) / span) * width : width / 2, 1);
  const top = Math.max(1, ...rises.map(([, v]) => v), medianRise || 0) * 1.2;
  const yRise = (v) => round(height - (clamp(v, 0, top) / top) * height, 1);
  const yLimit = (v) => round(height - (clamp(v, 0, 100) / 100) * height, 1);
  const dots = rises.map(([tt, v]) => [x(tt), yRise(v)]);
  const rise = dots.map(([px, py]) => `${px},${py}`).join(" ");
  let current = steps.length ? steps[0].old : row.limit ?? 100;
  const limit = [`0,${yLimit(current)}`];
  for (const s of steps) {
    limit.push(`${x(s.t)},${yLimit(current)}`, `${x(s.t)},${yLimit(s.new)}`);
    current = s.new;
  }
  limit.push(`${width},${yLimit(row.limit ?? current)}`);
  // Steps at the very start collapse onto x=0: drop the repeated first point.
  const unique = limit.filter((p, i) => i === 0 || p !== limit[i - 1]);
  return { rise, dots, limit: unique.join(" "), median: medianRise ? yRise(medianRise) : null };
}

/** URL of this module next to the importing file, with its cache buster. */
export function moduleUrl(importerUrl) {
  const url = new URL(importerUrl);
  url.pathname = url.pathname.replace(/[^/]*$/, "eq3-max-balancing.js");
  return url.toString();
}

const num = (value, lang, digits = 1) =>
  Number(value).toLocaleString(String(lang || "de").split("-")[0], { maximumFractionDigits: digits });

const short = (name, max) => (String(name).length > max ? `${String(name).slice(0, max - 1)}…` : String(name));

function chip(row, lang) {
  const kind = tone(row);
  if (kind === "fast" || kind === "slow") {
    const delta = row.suggested - row.limit;
    return { text: `${delta > 0 ? "+" : "−"}${num(Math.abs(delta), lang, 0)} %`, cls: kind };
  }
  return { text: kind === "ok" ? "✓" : kind === "off" ? "–" : "…", cls: kind };
}

function subline(row, lang) {
  const kind = tone(row);
  if (kind === "off") return t(lang, "ausgenommen");
  if (kind === "learning" && row.rise == null && row.steady == null) return t(lang, "lernt noch");
  const parts = [];
  if (row.kind === "wall" && row.rise != null) parts.push(`${num(row.rise, lang)} K/h`);
  else if (row.steady != null) parts.push(t(lang, "Dauerventil {v} %", { v: num(row.steady, lang, 0) }));
  if (row.limit != null) parts.push(t(lang, "max. {v} %", { v: num(row.limit, lang, 0) }));
  return parts.join(" · ");
}

function roomAttrs(row, selected) {
  return `class="room tone-${tone(row)}${selected === row.room ? " sel" : ""}" data-room="${esc(row.room)}" tabindex="0" role="button"`;
}

function pipesSvg(data, lang, selected) {
  const rows = data.rooms || [];
  const rowH = 76;
  const height = 40 + Math.max(1, rows.length) * rowH + 20;
  const rates = rows.map((r) => r.rise).filter((v) => v != null);
  const scale = Math.max(1, ...rates, (data.median_rise || 0) * 1.6);
  const barX = 208;
  const barW = 150;
  const firstY = 40;
  const lastY = 40 + Math.max(0, rows.length - 1) * rowH;
  const boilerY = (firstY + lastY) / 2;
  const parts = [
    `<path class="main" d="M64 ${boilerY} H96 M96 ${firstY} V${Math.max(firstY, lastY)}" />`,
    `<rect class="boiler" x="6" y="${boilerY - 34}" width="58" height="68" rx="10" />`,
    `<text class="boilertxt" x="35" y="${boilerY + 4}" text-anchor="middle">${esc(t(lang, "Kessel"))}</text>`,
  ];
  rows.forEach((row, i) => {
    const y = firstY + i * rowH;
    const f = flow(row.limit);
    const fill = fillSeconds(row.rise);
    const c = chip(row, lang);
    const bar = row.rise != null ? round((clamp(row.rise, 0, scale) / scale) * barW, 1) : 0;
    const median = data.median_rise ? round(barX + (clamp(data.median_rise, 0, scale) / scale) * barW, 1) : null;
    parts.push(`<g ${roomAttrs(row, selected)}><title>${esc(row.name)}</title>`,
      `<rect class="hit" x="110" y="${y - 30}" width="370" height="${rowH - 8}" rx="10" />`,
      `<path class="pipe" d="M96 ${y} H160" stroke-width="${f.width}" />`,
      `<path class="flow" d="M96 ${y} H160" stroke-width="${f.width}" style="animation-duration:${f.seconds}s" />`,
      `<rect class="rad" x="160" y="${y - 22}" width="34" height="44" rx="5" />`,
      `<rect class="heat${fill ? " warm" : ""}" x="164" y="${y - 18}" width="26" height="36" rx="3"${fill ? ` style="animation-duration:${fill}s"` : ""} />`,
      `<text class="name" x="208" y="${y - 4}">${esc(short(row.name, 16))}</text>`,
      `<text class="sub" x="208" y="${y + 14}">${esc(subline(row, lang))}</text>`,
      row.rise != null ? `<rect class="track" x="${barX}" y="${y + 22}" width="${barW}" height="6" rx="3" />` : "",
      bar ? `<rect class="bar" x="${barX}" y="${y + 22}" width="${bar}" height="6" rx="3" />` : "",
      median != null && row.rise != null ? `<line class="median" x1="${median}" y1="${y + 18}" x2="${median}" y2="${y + 32}" />` : "",
      `<text class="chip big ${c.cls}" x="472" y="${y + 6}" text-anchor="end">${esc(c.text)}</text>`,
      `</g>`);
  });
  if (data.median_rise) {
    parts.push(`<text class="legend" x="${barX}" y="${height - 6}">${esc(t(lang, "Aufheizrate"))} · ┆ ${esc(t(lang, "Hausmittel"))} ${esc(num(data.median_rise, lang))} K/h</text>`);
  }
  return `<svg data-layout="pipes" viewBox="0 0 480 ${height}" role="img" aria-label="${esc(t(lang, "Strömung je Raum nach „Ventil maximal“"))}">${parts.join("")}</svg>`;
}

function houseSvg(data, groups, lang, selected) {
  const W = 640;
  const left = 124;
  const right = 632;
  const perRow = 5;
  const rowH = 118;
  const roof = 60;
  const lines = groups.map((g) => Math.ceil(g.rooms.length / perRow) || 1);
  const bodyH = lines.reduce((a, b) => a + b, 0) * rowH;
  const bottom = roof + bodyH;
  const height = bottom + 76;
  const riserX = 112;
  const parts = [
    `<path class="house" d="M${left} ${roof} L${(left + right) / 2} 8 L${right} ${roof} V${bottom} H${left} Z" />`,
    `<rect class="boiler" x="${riserX - 30}" y="${bottom + 14}" width="60" height="48" rx="8" />`,
    `<text class="boilertxt" x="${riserX}" y="${bottom + 43}" text-anchor="middle">${esc(t(lang, "Kessel"))}</text>`,
  ];
  let y = roof;
  const lineYs = [];
  groups.forEach((g, gi) => {
    const floorTop = y;
    for (let line = 0; line < lines[gi]; line += 1) {
      const rooms = g.rooms.slice(line * perRow, (line + 1) * perRow);
      const boxW = (right - left) / Math.max(rooms.length, 1);
      const lineY = y + rowH - 10;
      lineYs.push(lineY);
      parts.push(`<path class="main" d="M${riserX} ${lineY} H${right - 6}" />`);
      rooms.forEach((row, i) => {
        const x = left + i * boxW;
        const f = flow(row.limit);
        const fill = fillSeconds(row.rise);
        const c = chip(row, lang);
        const radX = x + boxW - 52;
        const radY = y + 56;
        const pipeX = radX + 20;
        parts.push(`<g ${roomAttrs(row, selected)}><title>${esc(row.name)}</title>`,
          `<rect class="box" x="${round(x + 3, 1)}" y="${y + 4}" width="${round(boxW - 6, 1)}" height="${rowH - 22}" rx="6" />`,
          `<text class="name" x="${round(x + 12, 1)}" y="${y + 26}">${esc(short(row.name, Math.max(6, Math.floor(boxW / 9))))}</text>`,
          `<text class="sub" x="${round(x + 12, 1)}" y="${y + 44}">${esc(short(subline(row, lang), Math.max(8, Math.floor(boxW / 7))))}</text>`,
          `<path class="pipe" d="M${round(pipeX, 1)} ${lineY} V${radY + 26}" stroke-width="${f.width}" />`,
          `<path class="flow" d="M${round(pipeX, 1)} ${lineY} V${radY + 26}" stroke-width="${f.width}" style="animation-duration:${f.seconds}s" />`,
          `<rect class="rad" x="${round(radX, 1)}" y="${radY}" width="40" height="26" rx="4" />`,
          `<rect class="heat${fill ? " warm" : ""}" x="${round(radX + 3, 1)}" y="${radY + 3}" width="34" height="20" rx="3"${fill ? ` style="animation-duration:${fill}s"` : ""} />`,
          `<text class="chip ${c.cls}" x="${round(x + 12, 1)}" y="${radY + 18}">${esc(c.text)}</text>`,
          `</g>`);
      });
      y += rowH;
    }
    const mid = (floorTop + y) / 2;
    parts.push(`<text class="floor" x="${riserX - 14}" y="${mid}" text-anchor="end">${esc(short(g.name ?? t(lang, "Ohne Etage"), 14))}</text>`);
    if (gi < groups.length - 1) parts.push(`<line class="slab" x1="${left}" y1="${y}" x2="${right}" y2="${y}" />`);
  });
  const topLine = Math.min(...lineYs);
  parts.splice(1, 0, `<path class="main" d="M${riserX} ${bottom + 14} V${topLine}" />`);
  return `<svg data-layout="house" viewBox="0 0 ${W} ${height}" role="img" aria-label="${esc(t(lang, "Strömung je Raum nach „Ventil maximal“"))}">${parts.join("")}</svg>`;
}

/** The whole graphic as SVG markup. layout: pipes | house | auto (house if HA has floors). */
export function graphicSvg(data, { lang = "de", layout = "auto", hass, selected } = {}) {
  const groups = layout === "pipes" ? null : floors(data?.rooms || [], hass);
  return groups ? houseSvg(data, groups, lang, selected) : pipesSvg(data || { rooms: [] }, lang, selected);
}

export const STYLE = `
:host{display:block}
svg{width:100%;height:auto;display:block;font-family:inherit}
svg[data-layout="pipes"]{max-width:560px;margin:0 auto}
.main{stroke:#e8743b;stroke-width:8;fill:none;stroke-linecap:round}
.boiler{fill:rgba(232,116,59,.12);stroke:#e8743b;stroke-width:2}
.boilertxt{font-size:12px;font-weight:600;fill:#b4531f}
.house{fill:var(--secondary-background-color,#f7f9fb);stroke:var(--divider-color,#c9d1dc);stroke-width:2}
.slab{stroke:var(--divider-color,#c9d1dc);stroke-width:2}
.floor{font-size:12px;fill:var(--secondary-text-color,#4a5566)}
.pipe{stroke:rgba(232,116,59,.3);fill:none}
.flow{stroke:#e8743b;fill:none;stroke-dasharray:6 14;animation:eq3flow linear infinite}
.rad{fill:var(--card-background-color,#fff);stroke:var(--divider-color,#c9d1dc)}
.heat{fill:#e8743b;opacity:.75;transform-box:fill-box;transform-origin:bottom}
.warm{animation:eq3warm ease-out infinite alternate}
.tone-learning .heat,.tone-off .heat{fill:var(--disabled-text-color,#bdc1c6);opacity:.4}
.name{font-size:14px;font-weight:600;fill:var(--primary-text-color,#1c2430)}
.sub,.legend{font-size:12px;fill:var(--secondary-text-color,#4a5566)}
.track{fill:var(--divider-color,#e7ebf1)}
.bar{fill:#9aa6b6}.tone-fast .bar{fill:#e8743b}.tone-slow .bar{fill:#1d5fd1}
.median{stroke:var(--primary-text-color,#1c2430);stroke-width:1.5;stroke-dasharray:3 2}
.chip{font-size:13px;font-weight:700}.chip.big{font-size:16px}
.chip.fast{fill:#b4531f}.chip.slow{fill:#1d5fd1}.chip.ok{fill:#2f7d4f}.chip.learning,.chip.off{fill:#8792a2}
.chip.fast,.chip.slow{animation:eq3pulse 1.6s ease-in-out infinite}
.box{fill:var(--card-background-color,#fff);stroke:none}
.tone-fast .box{fill:rgba(232,116,59,.18)}.tone-slow .box{fill:rgba(29,95,209,.15)}
.tone-ok .box{fill:rgba(47,125,79,.12)}.tone-learning .box,.tone-off .box{fill:rgba(135,146,162,.12)}
.hit{fill:transparent}
.room{cursor:pointer;outline:none}
.room:focus-visible .hit,.room:focus-visible .box{stroke:var(--primary-color,#1d5fd1);stroke-width:2}
.room.sel .hit,.room.sel .box{stroke:var(--primary-color,#1d5fd1);stroke-width:2}
@keyframes eq3flow{to{stroke-dashoffset:-40}}
@keyframes eq3warm{from{transform:scaleY(.15)}to{transform:scaleY(1)}}
@keyframes eq3pulse{0%,100%{opacity:.45}50%{opacity:1}}
@media (prefers-reduced-motion: reduce){.flow,.warm,.chip.fast,.chip.slow{animation:none}}
`;

if (typeof HTMLElement !== "undefined" && typeof customElements !== "undefined" && !customElements.get("eq3-max-balancing-graphic")) {
  class Eq3MaxBalancingGraphic extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this._sig = "";
      this._layout = "auto";
      // Properties set before the definition are plain fields that hide the setters: move them over.
      for (const name of ["data", "hass", "lang", "selected", "layout"]) {
        if (Object.prototype.hasOwnProperty.call(this, name)) {
          const value = this[name];
          delete this[name];
          this[name] = value;
        }
      }
      this.shadowRoot.addEventListener("click", (ev) => this._pick(ev));
      this.shadowRoot.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); this._pick(ev); }
      });
    }

    _pick(ev) {
      const room = ev.composedPath().find((el) => el.dataset && el.dataset.room)?.dataset.room;
      if (room) this.dispatchEvent(new CustomEvent("room-select", { detail: { room }, bubbles: true, composed: true }));
    }

    set data(value) { this._data = value; this._render(); }
    get data() { return this._data; }
    set hass(value) { this._hass = value; this._render(); }
    set lang(value) { this._lang = value; this._render(); }
    set selected(value) { this._selected = value; this._render(); }
    set layout(value) { this._layout = value; this._render(); }
    get layout() { return this._layout; }

    _render() {
      if (!this._data) return;
      const svg = graphicSvg(this._data, { lang: this._lang, layout: this._layout, hass: this._hass, selected: this._selected });
      if (svg === this._sig) return;
      this._sig = svg;
      this.shadowRoot.innerHTML = `<style>${STYLE}</style>${svg}`;
    }
  }
  customElements.define("eq3-max-balancing-graphic", Eq3MaxBalancingGraphic);
}
