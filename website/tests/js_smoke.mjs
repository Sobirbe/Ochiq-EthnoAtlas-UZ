// JS execution smoke test (C1 regression guard): actually runs
// assets/js/map.js, trends.js and districts.js against generated
// pages in every language with a minimal DOM stub, switches
// dataset/group/measure and stepper stops, and fails on any throw.
// Run: node website/tests/js_smoke.mjs   (exit 1 on failure)
import { readFileSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
let failures = 0, runs = 0;
function fail(msg) { failures++; console.error("FAIL", msg); }

class El {
  constructor(tag = "div") {
    this.tagName = tag.toUpperCase(); this.children = [];
    this.attrs = {}; this.listeners = {}; this.textContent = "";
    this.innerHTML = ""; this.value = ""; this.hidden = false;
    this.disabled = false; this.options = []; this.style = {};
    this.classList = { _s: new Set(),
      contains: (c) => this.classList._s.has(c),
      toggle: (c, on) => { on ? this.classList._s.add(c)
                               : this.classList._s.delete(c); } };
  }
  get id() { return this.attrs.id || ""; }
  getAttribute(k) { return this.attrs[k] ?? null; }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  removeAttribute(k) { delete this.attrs[k]; }
  addEventListener(t, fn) { (this.listeners[t] ||= []).push(fn); }
  dispatch(t) { (this.listeners[t] || []).forEach((f) => f({})); }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
  querySelectorAll(sel) {
    const out = [];
    const walk = (el) => { for (const c of el.children) {
      if (matches(c, sel)) out.push(c); walk(c); } };
    walk(this); return out;
  }
  getBoundingClientRect() { return {left:0, top:0, width:800, height:400}; }
  appendChild(c) { this.children.push(c); return c; }
}
function matches(el, sel) {
  // supports: .class, .class[attr="v"], [attr], tag, .a .b (last part)
  const parts = sel.trim().split(/\s+/);
  sel = parts[parts.length - 1];
  const m = sel.match(/^([a-z]*)((?:\.[a-z-]+)*)(?:\[([a-z-]+)(?:="([^"]*)")?\])?$/i);
  if (!m) return false;
  if (m[1] && el.tagName !== m[1].toUpperCase()) return false;
  for (const c of (m[2] || "").split(".").filter(Boolean))
    if (!el.classList._s.has(c)) return false;
  if (m[3]) {
    const v = el.getAttribute(m[3]);
    if (v === null) return false;
    if (m[4] !== undefined && v !== m[4]) return false;
  }
  return true;
}
function makeEl(tag, attrs = {}, classes = []) {
  const e = new El(tag); Object.assign(e.attrs, attrs);
  classes.forEach((c) => e.classList._s.add(c)); return e;
}

function runScript(file, documentStub, lang, search = "") {
  const code = readFileSync(join(ROOT, "assets/js", file), "utf8");
  const fn = new Function("document", "window", "location",
                          "history", code);
  const win = { matchMedia: () => ({ matches: false }) };
  const loc = { pathname: "/Ochiq-EthnoAtlas-UZ/", search,
                hash: "", href: "" };
  const hist = { replaced: null,
    replaceState: (a, b, url) => { hist.replaced = url; } };
  fn(documentStub, win, loc, hist);
  return { win, loc, hist };
}

function testMapPage(rel, lang) {
  const html = readFileSync(join(ROOT, rel), "utf8");
  const blocks = [...html.matchAll(
    /<section class="map-block([^"]*)" id="([^"]+)-block"/g)];
  if (!blocks.length) { fail(`${rel}: no map block`); return; }
  for (const [, cls, uid] of blocks) {
    const jsonM = html.match(new RegExp(
      `<script type="application/json" id="${uid}-data">([\\s\\S]*?)</script>`));
    if (!jsonM) { fail(`${rel} ${uid}: no embedded JSON`); continue; }
    const data = JSON.parse(jsonM[1]);
    // C1 invariant: regions list keys == dataset cell keys == data-region
    const cellKeys = Object.keys(
      Object.values(Object.values(data.datasets)[0].groups)[0]);
    for (const r of data.regions)
      if (!cellKeys.includes(r))
        fail(`${rel} ${uid}: region key ${r} not in cells`);
    const byId = {};
    const block = makeEl("section", {id: uid + "-block"},
      ["map-block", ...(cls.includes("mini-map") ? ["mini-map"] : [])]);
    const dataEl = makeEl("script", {id: uid + "-data"});
    dataEl.textContent = jsonM[1]; byId[uid + "-data"] = dataEl;
    for (const suffix of ["caption", "legend", "table", "source",
                          "tooltip", "status", "class-note"]) {
      const e = makeEl("div", {id: `${uid}-${suffix}`});
      byId[e.id] = e; block.children.push(e);
    }
    const wrap = makeEl("div", {}, ["map-wrap"]); block.children.push(wrap);
    const sels = {};
    for (const suffix of ["dataset", "group", "measure", "classification"]) {
      if (!html.includes(`id="${uid}-${suffix}"`)) continue;
      const sel = makeEl("select", {id: `${uid}-${suffix}`});
      const seg = html.split(`id="${uid}-${suffix}"`)[1].split("</select>")[0];
      sel.options = [...seg.matchAll(/<option value="([^"]+)"/g)]
        .map((m) => { const o = makeEl("option"); o.value = m[1]; return o; });
      sel.value = sel.options[0]?.value || "";
      sels[suffix] = sel; byId[sel.id] = sel; block.children.push(sel);
    }
    for (const region of data.regions) {
      const a = makeEl("a", {"data-region": region}, ["map-region"]);
      const path = makeEl("path"); const title = makeEl("title");
      a.children.push(path, title); block.children.push(a);
    }
    const doc = { documentElement: { lang },
      querySelectorAll: (sel) => sel === ".map-block" ? [block] : [],
      getElementById: (id) => byId[id] || null,
      createElement: (t) => makeEl(t) };
    try {
      runScript("map.js", doc, lang); runs++;
      // switch every control through every option
      for (const sel of Object.values(sels))
        for (const opt of sel.options) {
          if (opt.disabled) continue;
          sel.value = opt.value; sel.dispatch("change"); runs++;
        }
      const legend = byId[uid + "-legend"].innerHTML;
      if (!legend.includes("n=")) fail(`${rel} ${uid}: legend lacks class counts`);
      if (!sels.classification) fail(`${rel} ${uid}: no classification toggle`);
      else {
        // fixed mode legend must show fixed thresholds; adaptive must not
        sels.classification.value = "fixed";
        sels.classification.dispatch("change"); runs++;
        const fixedLegend = byId[uid + "-legend"].innerHTML;
        if (!/(50%|1,000,000|1 000 000)/.test(fixedLegend))
          fail(`${rel} ${uid}: fixed legend thresholds missing`);
        sels.classification.value = "adaptive";
        sels.classification.dispatch("change"); runs++;
        if (!byId[uid + "-class-note"].textContent)
          fail(`${rel} ${uid}: adaptive class note empty`);
        const src = byId[uid + "-source"].innerHTML;
        if (/Denominator: 39|Maxraj: 39|Знаменатель: 39|Bóliwshi: 39/.test(src))
          fail(`${rel} ${uid}: misleading national denominator caption`);
      }
      if (/quantile/i.test(legend)) fail(`${rel} ${uid}: quantile legend`);
    } catch (e) { fail(`${rel} ${uid}: map.js threw: ${e.message}`); }
  }
}

function testTrends(rel, lang) {
  const html = readFileSync(join(ROOT, rel), "utf8");
  const jsonM = html.match(
    /<script type="application\/json" id="stepper-data">([\s\S]*?)<\/script>/);
  if (!jsonM) { fail(`${rel}: no stepper JSON`); return; }
  const byId = {};
  const dataEl = makeEl("script", {id: "stepper-data"});
  dataEl.textContent = jsonM[1]; byId["stepper-data"] = dataEl;
  const range = makeEl("input", {id: "stepper-range"});
  const stops = JSON.parse(jsonM[1]).stops;
  range.value = String(stops.length - 1); byId["stepper-range"] = range;
  for (const id of ["stepper-readout", "stepper-status",
                    "stepper-prev", "stepper-next", "stepper-play"]) {
    const e = makeEl("div", {id}); byId[id] = e;
  }
  const points = stops.map((st) => {
    const p = makeEl("circle", {"data-year": st.year, "data-cx": "10"},
                     ["hist-point"]); return p; });
  const doc = { documentElement: { lang },
    getElementById: (id) => byId[id] || null,
    querySelectorAll: (sel) => sel === ".hist-point" ? points : [],
    createElement: (t) => makeEl(t) };
  try {
    runScript("trends.js", doc, lang); runs++;
    for (let i = 0; i < stops.length; i++) {
      range.value = String(i); range.dispatch("input"); runs++;
      if (!byId["stepper-readout"].innerHTML.includes(stops[i].label.split(" — ")[0].slice(0, 4)))
        fail(`${rel}: readout missing stop ${stops[i].year}`);
    }
  } catch (e) { fail(`${rel}: trends.js threw: ${e.message}`); }
}

function testDistricts(rel, lang) {
  const html = readFileSync(join(ROOT, rel), "utf8");
  const byId = {};
  const select = makeEl("select", {id: "district-oblast"}); select.value = "";
  const input = makeEl("input", {id: "district-search"}); input.value = "";
  const status = makeEl("p", {id: "district-status"});
  const sections = [...html.matchAll(/data-oblast-section="([^"]+)"/g)]
    .map((m) => {
      const sec = makeEl("section", {"data-oblast-section": m[1]});
      for (let i = 0; i < 3; i++)
        sec.children.push(makeEl("tr", {"data-search": "test district"}, []));
      // rows need tbody tr[data-search] matching: our matcher uses last part
      return sec; });
  const doc = { documentElement: { lang },
    querySelector: (sel) => sel.includes("oblast") ? select
      : sel.includes("search") ? input
      : sel.includes("status") ? status : null,
    querySelectorAll: (sel) => sel.includes("oblast-section") ? sections : [],
    createElement: (t) => makeEl(t) };
  try {
    runScript("districts.js", doc, lang); runs++;
    input.value = "test"; input.dispatch("input"); runs++;
    input.value = "zzzz"; input.dispatch("input"); runs++;
  } catch (e) { fail(`${rel}: districts.js threw: ${e.message}`); }
}


function testSearch(lang) {
  const input = makeEl("input", {id: "site-search-input"});
  input.value = "";
  const results = makeEl("div", {id: "site-search-results"});
  results.hidden = true;
  const box = makeEl("div", {}, ["site-search"]);
  box.children.push(input, results);
  box.querySelector = (sel) => sel === "input" ? input : results;
  box.contains = () => true;
  const doc = { documentElement: { lang }, currentScript: null,
    querySelector: (sel) => sel === "[data-site-search]" ? box : null,
    addEventListener: () => {} };
  try {
    const { win } = runScript("search.js", doc, lang); runs++;
    const idx = JSON.parse(readFileSync(
      join(ROOT, "assets/search-index.json"), "utf8"));
    win.__ethnoSearch.setEntries(idx.entries);
    for (const q of ["Toshkent", "Toşkent", "Ташкент", "tatar",
                     "1939", "samarqand"]) {
      input.value = q; win.__ethnoSearch.run(); runs++;
      if (!win.__ethnoSearch.results().length)
        fail(`search ${lang}: no results for ${q}`);
    }
    input.value = "zzzzqq"; win.__ethnoSearch.run(); runs++;
    if (win.__ethnoSearch.results().length)
      fail(`search ${lang}: false positives`);
    if (win.__ethnoSearch.norm("Toşkent") !==
        win.__ethnoSearch.norm("Toshkent"))
      fail(`search ${lang}: old/new spelling fold broken`);
  } catch (e) { fail(`search ${lang}: threw ${e.message}`); }
}

function testCompare(rel, lang) {
  const html = readFileSync(join(ROOT, rel), "utf8");
  const jsonM = html.match(
    /<script type="application\/json" id="compare-data">([\s\S]*?)<\/script>/);
  if (!jsonM) { fail(`${rel}: no compare JSON`); return; }
  const data = JSON.parse(jsonM[1]);
  const byId = {};
  const dataEl = makeEl("script", {id: "compare-data"});
  dataEl.textContent = jsonM[1]; byId["compare-data"] = dataEl;
  for (const [id, val] of [["compare-a", data.regions[0]],
                           ["compare-b", data.regions[13]],
                           ["compare-dataset", "nsc2026"]]) {
    const sel = makeEl("select", {id}); sel.value = val;
    byId[id] = sel;
  }
  for (const id of ["compare-table", "compare-source"]) {
    const e = makeEl("div", {id}); byId[id] = e;
  }
  const doc = { documentElement: { lang },
    getElementById: (id) => byId[id] || null };
  try {
    runScript("compare.js", doc, lang); runs++;
    if (!byId["compare-table"].innerHTML.includes("<table"))
      fail(`${rel}: compare table not rendered`);
    byId["compare-dataset"].value = "egov2021";
    byId["compare-dataset"].dispatch("change"); runs++;
    if (!byId["compare-source"].innerHTML.includes("2021"))
      fail(`${rel}: compare source line not updated`);
    byId["compare-a"].value = data.regions[5];
    byId["compare-a"].dispatch("change"); runs++;
  } catch (e) { fail(`${rel}: compare.js threw: ${e.message}`); }
}

function testMapUrlState(rel, lang) {
  // Reuse map page harness shape with a query string: selection
  // must restore from URL and write back on change.
  const html = readFileSync(join(ROOT, rel), "utf8");
  const jsonM = html.match(
    /<script type="application\/json" id="home-map-data">([\s\S]*?)<\/script>/);
  if (!jsonM) { fail(`${rel}: no home map JSON for URL test`); return; }
  const data = JSON.parse(jsonM[1]);
  const uid = "home-map";
  const byId = {};
  const block = makeEl("section", {id: uid + "-block"}, ["map-block"]);
  const dataEl = makeEl("script", {id: uid + "-data"});
  dataEl.textContent = jsonM[1]; byId[uid + "-data"] = dataEl;
  for (const suffix of ["caption", "legend", "table", "source",
                        "tooltip", "status"]) {
    const e = makeEl("div", {id: `${uid}-${suffix}`});
    byId[e.id] = e; block.children.push(e);
  }
  block.children.push(makeEl("div", {}, ["map-wrap"]));
  const sels = {};
  for (const suffix of ["dataset", "group", "measure", "classification"]) {
    const sel = makeEl("select", {id: `${uid}-${suffix}`});
    const seg = html.split(`id="${uid}-${suffix}"`)[1]
      .split("</select>")[0];
    sel.options = [...seg.matchAll(/<option value="([^"]+)"/g)]
      .map((m) => { const o = makeEl("option"); o.value = m[1];
                    return o; });
    sel.value = sel.options[0]?.value || "";
    sels[suffix] = sel; byId[sel.id] = sel; block.children.push(sel);
  }
  for (const region of data.regions) {
    const a = makeEl("a", {"data-region": region}, ["map-region"]);
    a.children.push(makeEl("path"), makeEl("title"));
    block.children.push(a);
  }
  const doc = { documentElement: { lang },
    querySelectorAll: (sel) => sel === ".map-block" ? [block] : [],
    getElementById: (id) => byId[id] || null };
  try {
    const { hist } = runScript("map.js", doc, lang,
      "?dataset=egov2021&group=eth_tatar&measure=count"); runs++;
    if (sels.dataset.value !== "egov2021" ||
        sels.group.value !== "eth_tatar" ||
        sels.measure.value !== "count")
      fail(`${rel}: URL state not restored ` +
           `${sels.dataset.value}/${sels.group.value}/` +
           `${sels.measure.value}`);
    sels.measure.value = "share"; sels.measure.dispatch("change");
    runs++;
    if (!hist.replaced || !hist.replaced.includes("measure=share"))
      fail(`${rel}: URL state not written on change`);
  } catch (e) { fail(`${rel}: URL state threw: ${e.message}`); }
}

for (const [prefix, lang] of [["", "en"], ["uz/", "uz-Latn"],
                              ["ru/", "ru"], ["kaa/", "kaa"]]) {
  testMapPage(prefix + "index.html", lang);
  testMapPage(prefix + "communities/russian/index.html", lang);
  testMapPage(prefix + "communities/tatar/index.html", lang);
  testTrends(prefix + "trends/index.html", lang);
  testDistricts(prefix + "districts-1939/index.html", lang);
  testSearch(lang);
  testCompare(prefix + "regions/index.html", lang);
  testMapUrlState(prefix + "index.html", lang);
}
console.log(`js_smoke: ${runs} executions, ${failures} failures`);
process.exit(failures ? 1 : 0);
