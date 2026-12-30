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
    this.checked = false;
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
  dispatch(t, ev = {}) { (this.listeners[t] || []).forEach((f) =>
    f(Object.assign({preventDefault(){}, clientX:0, clientY:0,
                     target: this}, ev))); }
  focus() { this._focused = true; }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
  querySelectorAll(sel) {
    const out = [];
    const walk = (el) => { for (const c of el.children) {
      if (matches(c, sel)) out.push(c); walk(c); } };
    walk(this); return out;
  }
  getBoundingClientRect() { return {left:0, top:0, width:800, height:400}; }
  appendChild(c) { const i = this.children.indexOf(c);
    if (i !== -1) this.children.splice(i, 1);
    this.children.push(c); return c; }
  remove() {}
  click() { this.dispatch('click'); }
}
function matches(el, sel) {
  // supports: .class, .class[attr="v"], [attr], tag, .a .b (last part)
  if (!sel.includes("[")) {
    const parts = sel.trim().split(/\s+/);
    sel = parts[parts.length - 1];
  }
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

function runScript(file, documentStub, lang, search = "",
                   hash = "") {
  const code = readFileSync(join(ROOT, "assets/js", file), "utf8");
  const fn = new Function("document", "window", "location",
                          "history", code);
  const win = { matchMedia: () => ({ matches: false }),
    _listeners: {},
    addEventListener: (t, fn) => {
      (win._listeners[t] ||= []).push(fn); } };
  const loc = { pathname: "/Ochiq-EthnoAtlas-UZ/", search,
                hash, href: "" };
  const hist = { replaced: null, pushed: null,
    replaceState: (a, b, url) => { hist.replaced = url; },
    pushState: (a, b, url) => { hist.pushed = url; } };
  fn(documentStub, win, loc, hist);
  return { win, loc, hist };
}

function makeMapDoc(html, uid, cls) {
  const jsonM = html.match(new RegExp(
    `<script type="application/json" id="${uid}-data">([\\s\\S]*?)</script>`));
  if (!jsonM) return null;
  const data = JSON.parse(jsonM[1]);
  const byId = {};
  const isMini = cls.includes("mini-map");
  const block = makeEl("section", {id: uid + "-block"},
    ["map-block", ...(isMini ? ["mini-map"] : [])]);
  const dataEl = makeEl("script", {id: uid + "-data"});
  dataEl.textContent = jsonM[1]; byId[uid + "-data"] = dataEl;
  for (const suffix of ["caption", "legend", "table", "source",
                        "tooltip", "status", "class-note",
                        "mode-note", "panel", "panel-title",
                        "panel-body", "panel-profile",
                        "panel-compare", "panel-close", "callout",
                        "figure", "advanced", "regions", "unavailable", "unavailable-label",
                        "output", "restore", "inset-toggle", "atlas-link",
                        "zoom-in", "zoom-out", "zoom-reset",
                        "fullscreen", "download-csv",
                        "download-svg", "download-png"]) {
    if (!html.includes(`id="${uid}-${suffix}"`)) continue;
    const e = makeEl("div", {id: `${uid}-${suffix}`});
    // 3.0: panel is server-rendered visible (national summary)
    byId[e.id] = e; block.children.push(e);
  }
  const wrap = makeEl("div", {}, ["map-wrap"]); block.children.push(wrap);
  if (html.includes(`id="${uid}-svg"`)) {
    const svg = makeEl("svg", {id: uid + "-svg",
      viewBox: "0 0 960 720"}, ["territorial-map"]);
    byId[svg.id] = svg; block.children.push(svg);
  }
  for (const k of ["legend", "labels", "values"]) {
    if (!html.includes(`id="${uid}-toggle-${k}"`)) continue;
    const t = makeEl("input", {id: `${uid}-toggle-${k}`});
    t.checked = k !== "values";
    byId[t.id] = t; block.children.push(t);
  }
  if (html.includes(`id="${uid}-region-search"`)) {
    const inp = makeEl("input", {id: uid + "-region-search"});
    inp.value = ""; byId[inp.id] = inp; block.children.push(inp);
  }
  const sels = {};
  for (const suffix of ["dataset", "group", "measure", "classification"]) {
    if (!html.includes(`id="${uid}-${suffix}"`)) continue;
    const sel = makeEl("select", {id: `${uid}-${suffix}`});
    const seg = html.split(`id="${uid}-${suffix}"`)[1].split("</select>")[0];
    sel.options = [...seg.matchAll(/<option value="([^"]+)"([^>]*)>/g)]
      .map((m) => { const o = makeEl("option"); o.value = m[1];
                    o.disabled = m[2].includes("disabled"); return o; });
    sel.value = sel.options.find((o) => !o.disabled)?.value || "";
    // server-rendered defaults
    if (suffix === "dataset" && sel.options.some(o => o.value === "nsc2026"))
      sel.value = "nsc2026";
    if (suffix === "group") sel.value = "eth_uzbek";
    if (suffix === "measure") sel.value = "share";
    if (suffix === "classification") sel.value = "adaptive";
    sels[suffix] = sel; byId[sel.id] = sel; block.children.push(sel);
  }
  for (const region of data.regions) {
    const a = makeEl("a", {"data-region": region,
      href: "regions/x/"}, ["map-region"]);
    a.children.push(makeEl("path"), makeEl("title"));
    block.children.push(a);
    const lab = makeEl("text", {"data-region": region}, ["map-label"]);
    const val = makeEl("text", {"data-region": region}, ["map-value"]);
    const circ = makeEl("circle", {"data-region": region},
                        ["prop-circle"]);
    const call = makeEl("strong", {"data-callout": region});
    block.children.push(lab, val, circ, call);
  }
  const doc = { documentElement: { lang: "en" },
    body: makeEl("body"),
    querySelectorAll: (sel) => sel === ".map-block" ? [block] : [],
    getElementById: (id) => byId[id] || null,
    createElement: (t) => makeEl(t) };
  return {data, byId, block, sels, doc};
}

function expectedValue(data, dsKey, gid, mode, region) {
  const ds = data.datasets[dsKey];
  const cell = ds.groups[gid][region];
  if (mode === "share") return cell[1];
  if (mode === "count") return cell[0];
  if (mode === "lq")
    return cell[1] / (100 * ds.national[gid] / ds.denominator);
  if (mode === "largest" || mode === "second") {
    const ranked = Object.keys(ds.groups)
      .map((g) => ds.groups[g][region][1]).sort((a, b) => b - a);
    return ranked[mode === "largest" ? 0 : 1];
  }
  const shares = Object.keys(ds.groups).map((g) =>
    ds.groups[g][region][0] / ds.groups[g][region][2]);
  const f = 1 - shares.reduce((a, x) => a + x * x, 0);
  const h = -shares.reduce((a, x) => x > 0 ? a + x * Math.log(x) : a, 0);
  return mode === "fractionalisation" ? f
    : mode === "shannon" ? h : Math.exp(h);
}

function testMapPage(rel, lang) {
  const html = readFileSync(join(ROOT, rel), "utf8");
  const blocks = [...html.matchAll(
    /<section class="map-block([^"]*)" id="([^"]+)-block"/g)];
  if (!blocks.length) { fail(`${rel}: no map block`); return; }
  for (const [, cls, uid] of blocks) {
    const ctx = makeMapDoc(html, uid, cls);
    if (!ctx) { fail(`${rel} ${uid}: no embedded JSON`); continue; }
    const {data, byId, block, sels, doc} = ctx;
    doc.documentElement.lang = lang;
    const cellKeys = Object.keys(
      Object.values(Object.values(data.datasets)[0].groups)[0]);
    for (const r of data.regions)
      if (!cellKeys.includes(r))
        fail(`${rel} ${uid}: region key ${r} not in cells`);
    const isMini = cls.includes("mini-map");
    try {
      runScript("map.js", doc, lang); runs++;
      if (!isMini) {
        const change = (key, val) => {
          sels[key].value = val; sels[key].dispatch("change"); runs++;
        };
        for (const [key, ds] of Object.entries(data.datasets)) {
          change("dataset", key);
          if (!byId[uid + "-panel-compare"].getAttribute("href").includes("dataset=" + key))
            fail(rel + ": national comparison lost its dataset");
          for (const group of Object.keys(ds.groups)) {
            change("group", group);
            for (const kind of ["adaptive", "equal", "quantile", "continuous"]) {
              change("classification", kind);
              const legend = byId[uid + "-legend"].innerHTML.replace(/&lt;/g, "<").replace(/,/g, ".");
              if (legend.includes("<<")) fail(rel + ": doubled threshold");
              const bounds = [...legend.matchAll(/([0-9.]+)%–[<≤]([0-9.]+)%/g)];
              if (kind !== "continuous" && (!bounds.length || bounds.some(m => +m[1] >= +m[2])))
                fail([rel, key, group, kind, "collapsed legend"].join(" "));
            }
          }
        }
        change("classification", "adaptive");
        change("dataset", "egov2021"); change("group", "eth_korean");
        change("dataset", "nsc2026");
        if (!byId[uid + "-output"].hidden || byId[uid + "-unavailable"].hidden ||
            sels.group.value !== "eth_korean") fail(rel + ": unavailable group lost");
        byId[uid + "-restore"].dispatch("click"); runs++;
        if (sels.dataset.value !== "egov2021" || sels.group.value !== "eth_korean" ||
            byId[uid + "-output"].hidden) fail(rel + ": restore estimate failed");
        change("group", "eth_uzbek");
      }
      for (const sel of Object.values(sels))
        for (const opt of sel.options) {
          if (opt.disabled) continue;
          sel.value = opt.value; sel.dispatch("change"); runs++;
        }
      const legend = byId[uid + "-legend"].innerHTML;
      if (!legend.includes("n=") && !isMini)
        fail(`${rel} ${uid}: legend lacks class counts`);
      if (!sels.classification)
        fail(`${rel} ${uid}: no classification toggle`);
      else {
        // fixed share legend thresholds; continuous gradient;
        // quantile/equal exact intervals
        if (sels.measure) { sels.measure.value = "share";
                            sels.measure.dispatch("change"); runs++; }
        if (sels.dataset) { sels.dataset.value = "nsc2026";
                            sels.dataset.dispatch("change"); runs++; }
        if (sels.group) { sels.group.value = "eth_uzbek";
                          sels.group.dispatch("change"); runs++; }
        sels.classification.value = "fixed";
        sels.classification.dispatch("change"); runs++;
        const fixedLegend = byId[uid + "-legend"].innerHTML;
        if (!/50[.,]0%/.test(fixedLegend) ||
            /\d+[.,]\d{2,}%/.test(fixedLegend))
          fail(`${rel} ${uid}: fixed legend thresholds missing`);
        sels.classification.value = "continuous";
        sels.classification.dispatch("change"); runs++;
        if (!byId[uid + "-legend"].innerHTML.includes("gradient-bar"))
          fail(`${rel} ${uid}: continuous legend missing`);
        for (const c of ["quantile", "equal", "adaptive"]) {
          sels.classification.value = c;
          sels.classification.dispatch("change"); runs++;
          if (!byId[uid + "-legend"].innerHTML.includes("n="))
            fail(`${rel} ${uid}: ${c} legend lacks class counts`);
          if (!byId[uid + "-class-note"].textContent)
            fail(`${rel} ${uid}: ${c} class note empty`);
        }
        const src = byId[uid + "-source"].innerHTML;
        if (/Denominator: 39|Maxraj: 39|Знаменатель: 39|Bóliwshi: 39/.test(src))
          fail(`${rel} ${uid}: misleading national denominator caption`);
      }
      if (!isMini) {
        // every mode: table values recomputed independently
        for (const mode of ["share", "count", "largest", "second",
                            "fractionalisation", "shannon",
                            "effective", "lq"]) {
          sels.measure.value = mode;
          sels.measure.dispatch("change"); runs++;
          const table = byId[uid + "-table"].innerHTML;
          for (const region of [data.regions[0], data.regions[13]]) {
            const m = table.match(new RegExp(
              `data-region="${region}" data-value="([^"]+)"`));
            if (!m) { fail(`${rel} ${uid} ${mode}: no row ${region}`);
                      continue; }
            const want = expectedValue(data, "nsc2026",
                                       "eth_uzbek", mode, region);
            if (Math.abs(parseFloat(m[1]) - want) > 1e-6)
              fail(`${rel} ${uid} ${mode} ${region}: ` +
                   `${m[1]} != ${want}`);
          }
          if (mode === "count") {
            const circ = block.querySelectorAll(".prop-circle")[0];
            if (!(parseFloat(circ.getAttribute("r")) > 0))
              fail(`${rel} ${uid}: proportional circle radius 0`);
          }
          if ((mode === "largest" || mode === "second") &&
              !byId[uid + "-mode-note"].textContent)
            fail(`${rel} ${uid} ${mode}: residual note missing`);
        }
        sels.measure.value = "share";
        sels.measure.dispatch("change"); runs++;
        // region panel via click, search, close
        const link = block.querySelectorAll(".map-region")
          .find((a) => a.getAttribute("data-region") ===
                       data.regions[13]);
        link.dispatch("click"); runs++;
        const panel = byId[uid + "-panel"];
        if (panel.hidden) fail(`${rel} ${uid}: panel did not open`);
        if (!byId[uid + "-panel-body"].innerHTML.includes("3"))
          fail(`${rel} ${uid}: panel body empty`);
        if (!byId[uid + "-panel-profile"].getAttribute("href")
              .includes("return="))
          fail(`${rel} ${uid}: panel profile lacks return state`);
        if (!byId[uid + "-panel-compare"].getAttribute("href")
              .includes("compare/?dataset=nsc2026&regions="))
          fail(`${rel} ${uid}: panel compare link wrong`);
        byId[uid + "-panel-close"].dispatch("click"); runs++;
        // 3.0: closing a region returns to the national summary;
        // the panel itself stays visible
        if (panel.hidden)
          fail(`${rel} ${uid}: panel hid instead of national summary`);
        if (panel.getAttribute("data-region") !== null)
          fail(`${rel} ${uid}: close did not clear region`);
        if (!byId[uid + "-panel-close"].hidden)
          fail(`${rel} ${uid}: close button visible on national panel`);
        if (!byId[uid + "-panel-title"].textContent)
          fail(`${rel} ${uid}: national panel title empty`);
        // keyboard: arrows move focus, Space opens, Esc returns
        const first = block.querySelectorAll(".map-region")
          .find((a) => a.getAttribute("data-region") ===
                       data.regions[0]);
        first.dispatch("keydown", {key: "ArrowRight"}); runs++;
        const focused = block.querySelectorAll(".map-region")
          .filter((a) => a._focused);
        if (!focused.length ||
            focused[0].getAttribute("data-region") === data.regions[0])
          fail(`${rel} ${uid}: ArrowRight did not move focus`);
        focused[0].dispatch("keydown", {key: " "}); runs++;
        if (!panel.getAttribute("data-region"))
          fail(`${rel} ${uid}: Space did not open region panel`);
        focused[0].dispatch("keydown", {key: "Escape"}); runs++;
        if (panel.hidden || panel.getAttribute("data-region") !== null)
          fail(`${rel} ${uid}: Escape did not return to national`);
        const search = byId[uid + "-region-search"];
        search.value = data.region_labels[data.regions[0]];
        search.dispatch("change"); runs++;
        if (panel.hidden ||
            panel.getAttribute("data-region") !== data.regions[0])
          fail(`${rel} ${uid}: region search did not open panel`);
        // zoom + reset + toggles + CSV download
        const svg = byId[uid + "-svg"];
        const before = svg.getAttribute("viewBox");
        byId[uid + "-zoom-in"].dispatch("click"); runs++;
        if (svg.getAttribute("viewBox") === before)
          fail(`${rel} ${uid}: zoom-in did not change viewBox`);
        byId[uid + "-zoom-reset"].dispatch("click"); runs++;
        if (svg.getAttribute("viewBox") !== "0.0 0.0 960.0 720.0")
          fail(`${rel} ${uid}: zoom reset wrong ` +
               svg.getAttribute("viewBox"));
        const tgl = byId[uid + "-toggle-legend"];
        tgl.checked = false; tgl.dispatch("change"); runs++;
        if (!byId[uid + "-legend"].hidden)
          fail(`${rel} ${uid}: legend toggle failed`);
        tgl.checked = true; tgl.dispatch("change"); runs++;
        const tv = byId[uid + "-toggle-values"];
        tv.checked = true; tv.dispatch("change"); runs++;
        const val = block.querySelectorAll(".map-value")[0];
        if (val.getAttribute("hidden") !== null)
          fail(`${rel} ${uid}: exact-values toggle failed`);
        byId[uid + "-download-csv"].dispatch("click"); runs++;
      }
    } catch (e) { fail(`${rel} ${uid}: map.js threw: ${e.stack}`); }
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
    for (const q of ["Toshkent", "Toşkent", "Ташкент", "Тошкент",
                     "Самарқанд", "tatar", "1939", "samarqand"]) {
      input.value = q; win.__ethnoSearch.run(); runs++;
      if (!win.__ethnoSearch.results().length)
        fail(`search ${lang}: no results for ${q}`);
    }
    input.value = "zzzzqq"; win.__ethnoSearch.run(); runs++;
    if (win.__ethnoSearch.results().length)
      fail(`search ${lang}: false positives`);
    if (win.__ethnoSearch.norm("Toşkent") !==
        win.__ethnoSearch.norm("Toshkent") ||
        win.__ethnoSearch.norm("uçun") !==
        win.__ethnoSearch.norm("uchun") ||
        win.__ethnoSearch.norm("şuning") !==
        win.__ethnoSearch.norm("shuning") ||
        win.__ethnoSearch.norm("özbek") !==
        win.__ethnoSearch.norm("o'zbek") ||
        win.__ethnoSearch.norm("ğalaba") !==
        win.__ethnoSearch.norm("g'alaba") ||
        win.__ethnoSearch.norm("учун") !==
        win.__ethnoSearch.norm("uçun"))
      fail(`search ${lang}: old/new spelling fold broken`);
    if (win.__ethnoSearch.norm("Тошкент") !==
        win.__ethnoSearch.norm("Toşkent") ||
        win.__ethnoSearch.norm("Ўзбек") !==
        win.__ethnoSearch.norm("Özbek"))
      fail(`search ${lang}: Cyrillic/Latin fold broken`);
    // Phase 2.11: exact before partial, indicators, publications,
    // documented historical labels
    const first = (q) => { input.value = q;
      win.__ethnoSearch.run(); runs++;
      return win.__ethnoSearch.results()[0]; };
    const exact = first("Koreans");
    if (!exact || exact.url !== "communities/korean/")
      fail(`search ${lang}: exact match not first`);
    const hist = first("корейцы");
    if (!hist || hist.url !== "communities/korean/")
      fail(`search ${lang}: historical label alias broken`);
    const ind = first("fractionalisation");
    if (!ind || ind.type !== "indicator")
      fail(`search ${lang}: indicator search broken`);
    const pub = first("Fedorko");
    if (!pub || pub.type !== "publication")
      fail(`search ${lang}: publication search broken`);
    // 3.0 P11: typo tolerance (transposition/deletion), partial,
    // exact still first, years never fuzzy
    if (win.__ethnoSearch.editDistance("koreans", "koreasn", 2) !== 1 ||
        win.__ethnoSearch.editDistance("tashkent", "tashknt", 2) !== 1)
      fail(`search ${lang}: edit distance wrong`);
    const typo = first("Koreasn");
    if (!typo || typo.url !== "communities/korean/")
      fail(`search ${lang}: typo search broken`);
    const typo2 = first("Samarknad");
    if (!typo2 || !/samarkand/.test(typo2.url))
      fail(`search ${lang}: transposition search broken`);
    const partial = first("samar");
    if (!partial || !/samarkand/.test(partial.url))
      fail(`search ${lang}: partial search broken`);
    input.value = "1938"; win.__ethnoSearch.run(); runs++;
    if (win.__ethnoSearch.results().some(
          (e) => e.type === "census" && /1939/.test(e.url + e.t.en)))
      fail(`search ${lang}: year fuzzy-matched 1939`);
  } catch (e) { fail(`search ${lang}: threw ${e.message}`); }
}

function testCompare(rel, lang) {
  const html = readFileSync(join(ROOT, rel), "utf8");
  const jsonM = html.match(
    /<script type="application\/json" id="compare-data">([\s\S]*?)<\/script>/);
  if (!jsonM) { fail(`${rel}: no compare JSON`); return; }
  const data = JSON.parse(jsonM[1]);
  function build(search) {
    const byId = {};
    const dataEl = makeEl("script", {id: "compare-data"});
    dataEl.textContent = jsonM[1]; byId["compare-data"] = dataEl;
    const vals = {"compare-dataset": "nsc2026",
      "compare-r1": data.regions[0], "compare-r2": data.regions[13],
      "compare-r3": "", "compare-r4": ""};
    for (const [id, val] of Object.entries(vals)) {
      const sel = makeEl("select", {id}); sel.value = val;
      byId[id] = sel;
    }
    for (const id of ["compare-summary", "compare-chart",
                      "compare-caption", "compare-table",
                      "compare-indicators", "compare-sexurban",
                      "compare-source", "compare-message",
                      "compare-download", "compare-similarity",
                      "compare-pp", "compare-national",
                      "compare-national-body", "compare-2126",
                      "compare-national-btn"]) {
      const e = makeEl("div", {id}); byId[id] = e;
    }
    const doc = { documentElement: { lang }, body: makeEl("body"),
      getElementById: (id) => byId[id] || null,
      createElement: (t) => makeEl(t) };
    const out = runScript("compare.js", doc, lang, search);
    return {byId, ...out};
  }
  try {
    const {byId, hist} = build(""); runs++;
    if (!byId["compare-table"].innerHTML.includes("<table"))
      fail(`${rel}: compare table not rendered`);
    if (!byId["compare-chart"].innerHTML.includes("<svg"))
      fail(`${rel}: compare grouped bars not rendered`);
    if (!byId["compare-indicators"].innerHTML.includes("<table"))
      fail(`${rel}: compare indicators not rendered`);
    for (const id of ["compare-similarity", "compare-pp",
                      "compare-national-body", "compare-2126"])
      if (!byId[id].innerHTML.includes("<table"))
        fail(`${rel}: ${id} not rendered (M3)`);
    if (!/0[.,]\d{3}/.test(byId["compare-summary"].innerHTML))
      fail(`${rel}: summary similarity missing (M3)`);
    if (byId["compare-national"].hidden !== true)
      fail(`${rel}: national panel must start closed with JS`);
    byId["compare-national-btn"].dispatch("click"); runs++;
    if (byId["compare-national"].hidden !== false ||
        byId["compare-national-btn"]
          .getAttribute("aria-expanded") !== "true" ||
        !hist.replaced.includes("national=1"))
      fail(`${rel}: national button did not open panel (M3)`);
    byId["compare-national-btn"].dispatch("click"); runs++;
    // 4 regions + duplicate prevention
    byId["compare-r3"].value = data.regions[5];
    byId["compare-r3"].dispatch("change"); runs++;
    byId["compare-r4"].value = data.regions[5];
    byId["compare-r4"].dispatch("change"); runs++;
    if (!byId["compare-message"].textContent)
      fail(`${rel}: duplicate region not explained`);
    byId["compare-r4"].value = data.regions[7];
    byId["compare-r4"].dispatch("change"); runs++;
    if (!hist.replaced || !hist.replaced.includes("regions="))
      fail(`${rel}: compare URL state not written`);
    // dataset switch: truncated groups nsp, sex/urban NA note
    byId["compare-dataset"].value = "egov2021";
    byId["compare-dataset"].dispatch("change"); runs++;
    if (!byId["compare-source"].innerHTML.includes("2021"))
      fail(`${rel}: compare source line not updated`);
    if (!byId["compare-sexurban"].innerHTML.includes("2021"))
      fail(`${rel}: compare sex/urban NA note missing`);
    byId["compare-dataset"].value = "nsc2026";
    byId["compare-dataset"].dispatch("change"); runs++;
    if (!byId["compare-table"].innerHTML.includes("missing"))
      fail(`${rel}: truncated groups not marked missing in 2026`);
    byId["compare-download"].dispatch("click"); runs++;
    // URL restore: dataset + regions
    const natRestored = build("?national=1&regions=" +
      data.region_slugs[data.regions[13]]); runs++;
    if (natRestored.byId["compare-national"].hidden !== false)
      fail(`${rel}: national=1 URL state not restored (M3)`);
    const restored = build("?dataset=egov2021&regions=" +
      data.region_slugs[data.regions[2]] + "," +
      data.region_slugs[data.regions[3]]); runs++;
    if (restored.byId["compare-dataset"].value !== "egov2021" ||
        restored.byId["compare-r1"].value !== data.regions[2] ||
        restored.byId["compare-r2"].value !== data.regions[3])
      fail(`${rel}: compare URL state not restored`);
  } catch (e) { fail(`${rel}: compare.js threw: ${e.stack}`); }
}

function testMapUrlState(rel, lang) {
  const html = readFileSync(join(ROOT, rel), "utf8");
  const ctx = makeMapDoc(html, "home-map", "");
  if (!ctx) { fail(`${rel}: no home map JSON for URL test`); return; }
  const {data, byId, sels, doc} = ctx;
  doc.documentElement.lang = lang;
  try {
    const slug13 = data.region_slugs[data.regions[13]];
    const {hist} = runScript("map.js", doc, lang,
      "?dataset=egov2021&group=eth_tatar&mode=lq" +
      "&classification=quantile&region=" + slug13 + "&values=1");
    runs++;
    if (sels.dataset.value !== "egov2021" ||
        sels.group.value !== "eth_tatar" ||
        sels.measure.value !== "lq" ||
        sels.classification.value !== "quantile")
      fail(`${rel}: URL state not restored ` +
           `${sels.dataset.value}/${sels.group.value}/` +
           `${sels.measure.value}/${sels.classification.value}`);
    if (byId["home-map-panel"].hidden)
      fail(`${rel}: URL region panel not restored`);
    if (!byId["home-map-toggle-values"].checked)
      fail(`${rel}: URL values toggle not restored`);
    sels.measure.value = "share"; sels.measure.dispatch("change");
    runs++;
    if (!hist.replaced || !hist.replaced.includes("mode=share"))
      fail(`${rel}: URL state not written on change`);
    // legacy measure param still works
    const ctx2 = makeMapDoc(html, "home-map", "");
    ctx2.doc.documentElement.lang = lang;
    runScript("map.js", ctx2.doc, lang,
      "?dataset=egov2021&group=eth_tatar&measure=count"); runs++;
    if (ctx2.sels.measure.value !== "count")
      fail(`${rel}: legacy measure param broken`);
  } catch (e) { fail(`${rel}: URL state threw: ${e.stack}`); }
}


function testAnalysis(rel, lang) {
  const html = readFileSync(join(ROOT, rel), "utf8");
  const jsonM = html.match(
    /<script type="application\/json" id="analysis-data">([\s\S]*?)<\/script>/);
  if (!jsonM) { fail(`${rel}: no analysis JSON`); return; }
  const data = JSON.parse(jsonM[1]);
  const byId = {};
  const dataEl = makeEl("script", {id: "analysis-data"});
  dataEl.textContent = jsonM[1]; byId["analysis-data"] = dataEl;
  for (const key of ["nsc2026", "egov2021"]) {
    const sel = makeEl("select", {id: "rank-indicator-" + key});
    sel.value = "f"; byId[sel.id] = sel;
    const chart = makeEl("div", {id: "rank-chart-" + key});
    byId[chart.id] = chart;
    const table = makeEl("table", {id: "rank-table-" + key});
    const tbody = makeEl("tbody");
    for (const r of data.regions) {
      const tr = makeEl("tr", {"data-region": r});
      tbody.children.push(tr);
    }
    table.children.push(tbody); byId[table.id] = table;
  }
  const tabEls = (data.tabs || []).map((t) =>
    makeEl("a", {id: "tab-" + t, "data-tab": t,
                 href: "#" + t}));
  const panelEls = (data.tabs || []).map((t) =>
    makeEl("section", {id: t, "data-panel": t}));
  const sortBtns = [];
  for (const key of ["nsc2026", "egov2021"])
    for (let col = 0; col < 9; col++) {
      const btn = makeEl("button",
        {"data-sort-table": "rank-table-" + key,
         "data-sort-col": String(col)}, ["sort-btn"]);
      sortBtns.push(btn);
    }
  const doc = {documentElement: {lang}, body: makeEl("body"),
    getElementById: (id) => byId[id] || null,
    querySelectorAll: (sel) => sel === ".sort-btn" ? sortBtns
      : sel === "[data-tab]" ? tabEls
      : sel === "[data-panel]" ? panelEls : [],
    createElement: (t) => makeEl(t)};
  try {
    const {win, hist} = runScript("analysis.js", doc, lang);
    runs++;
    const api = win.__ethnoAnalysis;
    if (!api) { fail(`${rel}: analysis API missing`); return; }
    // mandatory validation constants from unrounded counts
    const nat = api.regionIndices("nsc2026", null);
    const expected = {f: "0.198868", h: "0.525154",
                      eff: "1.690719", hhi: "0.801132"};
    for (const [k, v] of Object.entries(expected))
      if (nat[k].toFixed(6) !== v)
        fail(`${rel}: validation ${k} ${nat[k].toFixed(6)} != ${v}`);
    if (nat.k !== 8) fail(`${rel}: 2026 k != 8`);
    const nat21 = api.regionIndices("egov2021", null);
    if (nat21.k !== 22) fail(`${rel}: 2021 k != 22`);
    // indicator switch re-ranks chart + table, values recomputed
    for (const indicator of ["simpson", "h", "eff", "hhi",
                             "cr1", "cr3", "cr5", "f"]) {
      byId["rank-indicator-nsc2026"].value = indicator;
      byId["rank-indicator-nsc2026"].dispatch("change"); runs++;
      const chart = byId["rank-chart-nsc2026"];
      if (!chart.innerHTML.includes("<svg"))
        fail(`${rel}: ranking chart not rendered for ${indicator}`);
      const order = chart.getAttribute("data-order").split("|");
      const vals = order.map((r) =>
        api.regionIndices("nsc2026", r)[indicator]);
      for (let i = 1; i < vals.length; i++)
        if (vals[i] > vals[i - 1] + 1e-12)
          fail(`${rel}: ranking not descending for ${indicator}`);
      const tableOrder =
        byId["rank-table-nsc2026"].getAttribute("data-order");
      if (tableOrder !== chart.getAttribute("data-order"))
        fail(`${rel}: table/chart order differ for ${indicator}`);
    }
    // 2021 ranking separately (never mixed with 2026)
    byId["rank-indicator-egov2021"].value = "cr3";
    byId["rank-indicator-egov2021"].dispatch("change"); runs++;
    if (!byId["rank-chart-egov2021"].innerHTML.includes("<svg"))
      fail(`${rel}: 2021 ranking chart not rendered`);
    // sort buttons toggle direction
    const btn = sortBtns.find((b) =>
      b.getAttribute("data-sort-table") === "rank-table-nsc2026" &&
      b.getAttribute("data-sort-col") === "1");
    btn.dispatch("click"); runs++;
    const desc = byId["rank-table-nsc2026"]
      .getAttribute("data-order").split("|");
    btn.dispatch("click"); runs++;
    const asc = byId["rank-table-nsc2026"]
      .getAttribute("data-order").split("|");
    if (desc[0] === asc[0] ||
        desc[0] !== asc[asc.length - 1])
      fail(`${rel}: sort toggle did not reverse order`);
    // P7 tabs: default overview, click + keyboard + hash state,
    // every panel independently shown/hidden, all languages
    const TABS = ["overview", "diversity", "concentration",
      "composition", "similarity", "urbanisation", "gender",
      "historical"];
    if (JSON.stringify(api.tabs) !== JSON.stringify(TABS))
      fail(`${rel}: tab list ${api.tabs}`);
    const panelOf = (t) => panelEls.find((e) =>
      e.getAttribute("data-panel") === t);
    const tabOf = (t) => tabEls.find((e) =>
      e.getAttribute("data-tab") === t);
    if (api.currentTab !== "overview" ||
        panelOf("overview").hidden ||
        !panelOf("diversity").hidden ||
        tabOf("overview").getAttribute("aria-selected") !== "true")
      fail(`${rel}: default tab is not overview`);
    for (const t of TABS) {
      tabOf(t).dispatch("click"); runs++;
      if (api.currentTab !== t || panelOf(t).hidden ||
          TABS.some((o) => o !== t && !panelOf(o).hidden) ||
          tabOf(t).getAttribute("aria-selected") !== "true" ||
          !hist.pushed || !hist.pushed.endsWith("#" + t))
        fail(`${rel}: tab switch to ${t} failed ` +
             `(${api.currentTab}, ${hist.pushed})`);
    }
    tabOf("overview").dispatch("click"); runs++;
    tabOf("overview").dispatch("keydown", {key: "ArrowRight"});
    runs++;
    if (api.currentTab !== "diversity" ||
        !tabOf("diversity")._focused)
      fail(`${rel}: ArrowRight did not move to diversity`);
    tabOf("diversity").dispatch("keydown", {key: "End"}); runs++;
    if (api.currentTab !== "historical")
      fail(`${rel}: End did not move to historical`);
    tabOf("historical").dispatch("keydown",
      {key: "ArrowRight"}); runs++;
    if (api.currentTab !== "overview")
      fail(`${rel}: ArrowRight did not wrap to overview`);
    // hash state on load, incl. legacy anchors
    for (const [hash, want] of [["#similarity", "similarity"],
        ["#matrix", "composition"],
        ["#urban-rural", "urbanisation"],
        ["#nonsense", "overview"]]) {
      const doc2 = {documentElement: {lang},
        body: makeEl("body"),
        getElementById: (id) => byId[id] || null,
        querySelectorAll: doc.querySelectorAll,
        createElement: (t) => makeEl(t)};
      const ctx = runScript("analysis.js", doc2, lang, "", hash);
      runs++;
      if (ctx.win.__ethnoAnalysis.currentTab !== want ||
          panelOf(want).hidden)
        fail(`${rel}: hash ${hash} -> ` +
             `${ctx.win.__ethnoAnalysis.currentTab} != ${want}`);
    }
    // indicators recomputed: Simpson = F identity, similarity,
    // JSD, LQ, dissimilarity, pp change, sex/urban cuts
    if (nat.simpson !== nat.f ||
        api.regionIndices("nsc2026", "Khorezm Region").simpson !==
          api.regionIndices("nsc2026", "Khorezm Region").f)
      fail(`${rel}: Simpson is not identical to F`);
    const simMost = api.pairSimilarity("nsc2026",
      "Bukhara Region", "Khorezm Region");
    const simLeast = api.pairSimilarity("nsc2026",
      "Republic of Karakalpakstan", "Namangan Region");
    if (simMost.toFixed(3) !== "0.987" ||
        simLeast.toFixed(3) !== "0.483")
      fail(`${rel}: similarity extremes ${simMost} ${simLeast}`);
    let best = [-1, "", ""], worst = [2, "", ""];
    for (let i = 0; i < data.regions.length; i++)
      for (let j = i + 1; j < data.regions.length; j++) {
        const v = api.pairSimilarity("nsc2026",
          data.regions[i], data.regions[j]);
        if (v > best[0]) best = [v, data.regions[i],
                                 data.regions[j]];
        if (v < worst[0]) worst = [v, data.regions[i],
                                   data.regions[j]];
      }
    if (best[1] !== "Bukhara Region" ||
        worst[1] !== "Republic of Karakalpakstan")
      fail(`${rel}: most/least similar pairs ${best} ${worst}`);
    const jsdMin = api.pairJsd("nsc2026", "Andijan Region",
                               "Jizzakh Region");
    const jsdMax = api.pairJsd("nsc2026",
      "Republic of Karakalpakstan", "Namangan Region");
    if (jsdMin.toFixed(3) !== "0.002" ||
        jsdMax.toFixed(3) !== "0.238" ||
        !(jsdMax < Math.log(2)))
      fail(`${rel}: JSD extremes ${jsdMin} ${jsdMax}`);
    const lqPeak = api.lq("nsc2026", "eth_karakalpak",
                          "Republic of Karakalpakstan");
    if (lqPeak.toFixed(2) !== "16.67")
      fail(`${rel}: peak LQ ${lqPeak}`);
    const dKar = api.dissimilarity("nsc2026", "eth_karakalpak");
    if (!(dKar > 0.8 && dKar < 1))
      fail(`${rel}: dissimilarity D ${dKar}`);
    if (api.ppChange("eth_uzbek").toFixed(2) !== "17.99" ||
        api.ppChange("eth_russian").toFixed(2) !== "-6.79" ||
        api.ppChange("eth_other") !== null)
      fail(`${rel}: pp changes ${api.ppChange("eth_uzbek")} ` +
           `${api.ppChange("eth_russian")}`);
    const su = data.sex_urban_2026.eth_russian;
    if ((100 * su.women / su.men).toFixed(1) !== "114.5" ||
        (100 * su.urban / su.total).toFixed(1) !== "95.5")
      fail(`${rel}: sex/urban recompute mismatch`);
  } catch (e) { fail(`${rel}: analysis.js threw: ${e.stack}`); }
}

function testExplorer(rel, lang) {
  const html = readFileSync(join(ROOT, rel), "utf8");
  const jsonM = html.match(
    /<script type="application\/json" id="explorer-data">([\s\S]*?)<\/script>/);
  if (!jsonM) { fail(`${rel}: no explorer JSON`); return; }
  const data = JSON.parse(jsonM[1]);
  function build(search) {
    const byId = {};
    const dataEl = makeEl("script", {id: "explorer-data"});
    dataEl.textContent = jsonM[1]; byId["explorer-data"] = dataEl;
    const readout = makeEl("div", {id: "explorer-readout"});
    byId[readout.id] = readout;
    const year = makeEl("select", {id: "explorer-year"});
    year.value = "2026"; byId[year.id] = year;
    const group = makeEl("select", {id: "explorer-group"});
    group.value = "eth_uzbek"; byId[group.id] = group;
    const comparable = makeEl("input",
      {id: "explorer-comparable"});
    comparable.checked = false; byId[comparable.id] = comparable;
    const searchEl = makeEl("input", {id: "explorer-search"});
    searchEl.value = ""; byId[searchEl.id] = searchEl;
    for (const id of ["explorer-prev", "explorer-next",
                      "explorer-status", "explorer-play"]) {
      const e = makeEl("button", {id}); byId[id] = e;
    }
    const compareSel = makeEl("select",
      {id: "explorer-compare-year"});
    compareSel.value = "1989"; byId[compareSel.id] = compareSel;
    byId["explorer-compare"] =
      makeEl("div", {id: "explorer-compare"});
    for (const m of ["share", "count"]) {
      const r = makeEl("input",
        {id: "explorer-measure-" + m});
      r.checked = m === "share"; byId[r.id] = r;
    }
    const timeline = makeEl("ol", {id: "explorer-timeline"});
    for (const y of data.years.map((m) => m.year)) {
      const btn = makeEl("button",
        {"data-year": String(y)}, ["timeline-stop"]);
      timeline.children.push(btn);
    }
    byId[timeline.id] = timeline;
    const radios = {};
    for (const mode of ["original", "harmonised", "geography"]) {
      const r = makeEl("input",
        {id: "explorer-mode-" + mode});
      r.checked = mode === "original";
      r.disabled = mode === "geography";
      radios[mode] = r; byId[r.id] = r;
    }
    const doc = {documentElement: {lang}, body: makeEl("body"),
      getElementById: (id) => byId[id] || null,
      createElement: (t) => makeEl(t)};
    const out = runScript("explorer.js", doc, lang, search);
    return {byId, radios, ...out};
  }
  try {
    const {byId, radios, win, hist} = build(""); runs++;
    const readout = byId["explorer-readout"];
    if (readout.getAttribute("data-mode") !== "original" ||
        readout.getAttribute("data-year") !== "2026" ||
        !readout.innerHTML.includes("<table"))
      fail(`${rel}: explorer default original 2026 not rendered`);
    if (!radios.geography.disabled)
      fail(`${rel}: harmonised geography must stay disabled`);
    // M3: compare panel, measure toggle, timeline, play/pause
    if (!byId["explorer-compare"].innerHTML.includes("<table") ||
        !byId["explorer-compare"].innerHTML.includes("1989"))
      fail(`${rel}: compare observations not rendered (M3)`);
    if (readout.getAttribute("data-measure") !== "share")
      fail(`${rel}: measure default must be share (M3)`);
    byId["explorer-measure-share"].checked = false;
    byId["explorer-measure-count"].checked = true;
    byId["explorer-measure-count"].dispatch("change"); runs++;
    if (readout.getAttribute("data-measure") !== "count" ||
        !hist.replaced.includes("measure=count") ||
        !hist.replaced.includes("compare=1989"))
      fail(`${rel}: count measure / URL state wrong (M3)`);
    byId["explorer-measure-count"].checked = false;
    byId["explorer-measure-share"].checked = true;
    const stop1959 = byId["explorer-timeline"].children
      .find((b) => b.getAttribute("data-year") === "1959");
    stop1959.dispatch("click"); runs++;
    if (readout.getAttribute("data-year") !== "1959" ||
        stop1959.getAttribute("aria-current") !== "true")
      fail(`${rel}: timeline stop click wrong (M3)`);
    byId["explorer-play"].dispatch("click"); runs++;
    if (byId["explorer-play"]
          .getAttribute("aria-pressed") !== "true")
      fail(`${rel}: play did not start (M3)`);
    byId["explorer-play"].dispatch("click"); runs++;
    if (byId["explorer-play"]
          .getAttribute("aria-pressed") !== "false")
      fail(`${rel}: pause did not stop play (M3)`);
    byId["explorer-year"].value = "2026";
    byId["explorer-year"].dispatch("change"); runs++;
    // stepper back through every stop to the 1897 gap
    for (let i = 0; i < 8; i++) {
      byId["explorer-prev"].dispatch("click"); runs++;
    }
    if (readout.getAttribute("data-year") !== "1897")
      fail(`${rel}: stepper did not reach 1897 gap`);
    if (readout.innerHTML.includes("<td"))
      fail(`${rel}: 1897 gap must show no values`);
    byId["explorer-next"].dispatch("click"); runs++;
    if (readout.getAttribute("data-year") !== "1926")
      fail(`${rel}: stepper next from 1897 != 1926`);
    // original search filter
    byId["explorer-search"].value = "казаки";
    byId["explorer-search"].dispatch("input"); runs++;
    if (!readout.innerHTML.includes("Казаки"))
      fail(`${rel}: original label search failed`);
    byId["explorer-search"].value = "";
    byId["explorer-search"].dispatch("input"); runs++;
    // harmonised mode + comparable-only filter
    radios.original.checked = false;
    radios.harmonised.checked = true;
    radios.harmonised.dispatch("change"); runs++;
    if (readout.getAttribute("data-mode") !== "harmonised" ||
        !readout.innerHTML.includes("1926") ||
        !readout.innerHTML.includes("2026"))
      fail(`${rel}: harmonised series not rendered`);
    const fullRows =
      (readout.innerHTML.match(/<tr/g) || []).length;
    byId["explorer-comparable"].checked = true;
    byId["explorer-comparable"].dispatch("change"); runs++;
    const directRows =
      (readout.innerHTML.match(/<tr/g) || []).length;
    if (!(directRows < fullRows))
      fail(`${rel}: comparable-only did not filter ` +
           `${fullRows} -> ${directRows}`);
    // truncated group: 2026 insufficient, never zero
    byId["explorer-comparable"].checked = false;
    byId["explorer-group"].value = "eth_korean";
    byId["explorer-group"].dispatch("change"); runs++;
    if (!readout.innerHTML.includes(
          data.labels.status_insufficient))
      fail(`${rel}: truncated group status not shown`);
    if (!hist.replaced || !hist.replaced.includes("mode="))
      fail(`${rel}: explorer URL state not written`);
    // URL restore, geography never restored
    const restored = build(
      "?mode=harmonised&year=1939&group=eth_tatar&comparable=1");
    runs++;
    if (restored.byId["explorer-readout"]
          .getAttribute("data-mode") !== "harmonised" ||
        restored.byId["explorer-readout"]
          .getAttribute("data-year") !== "1939" ||
        restored.byId["explorer-readout"]
          .getAttribute("data-group") !== "eth_tatar")
      fail(`${rel}: explorer URL state not restored`);
    const m3 = build("?year=2026&group=eth_uzbek" +
      "&measure=count&compare=1959"); runs++;
    if (m3.byId["explorer-readout"]
          .getAttribute("data-measure") !== "count" ||
        !m3.byId["explorer-compare"].innerHTML.includes("1959"))
      fail(`${rel}: measure/compare URL restore wrong (M3)`);
    const geo = build("?mode=geography&year=1939");
    runs++;
    if (geo.byId["explorer-readout"].getAttribute("data-mode")
        === "geography")
      fail(`${rel}: geography mode must never activate`);
  } catch (e) { fail(`${rel}: explorer.js threw: ${e.stack}`); }
}


function testCommunities(rel, lang) {
  const html = readFileSync(join(ROOT, rel), "utf8");
  const cards = [];
  const re = /data-community-card data-name="([^"]*)" data-population="(\d+)" data-latest="(\d+)" data-history="([^"]*)" data-concentration="([^"]*)" data-search="([^"]*)"/g;
  let m;
  while ((m = re.exec(html)) !== null) {
    const card = makeEl("div", {"data-name": m[1],
      "data-population": m[2], "data-latest": m[3],
      "data-history": m[4], "data-concentration": m[5],
      "data-search": m[6]});
    card.textContent = m[1];
    cards.push(card);
  }
  if (cards.length !== 22) {
    fail(`${rel}: expected 22 community cards, got ${cards.length}`);
    return;
  }
  const byId = {};
  const list = makeEl("div", {id: "community-list"});
  list.children = cards.slice(); byId[list.id] = list;
  for (const [id, val] of [["community-search", ""],
      ["community-sort", "alpha"], ["community-history", "all"],
      ["community-concentration", "all"]]) {
    const e = makeEl("input", {id}); e.value = val; byId[id] = e;
  }
  byId["community-status"] =
    makeEl("p", {id: "community-status"});
  const doc = {documentElement: {lang}, body: makeEl("body"),
    getElementById: (id) => byId[id] || null,
    createElement: (t) => makeEl(t)};
  try {
    runScript("communities.js", doc, lang); runs++;
    const visible = () => list.children.filter((c) => !c.hidden);
    if (visible().length !== 22)
      fail(`${rel}: directory must show all 22 by default`);
    byId["community-search"].value = "koreys";
    byId["community-search"].dispatch("input"); runs++;
    if (visible().length !== 1 ||
        visible()[0].getAttribute("data-name") !== "koreans")
      fail(`${rel}: alias search koreys failed (M3)`);
    byId["community-search"].value = "корейцы";
    byId["community-search"].dispatch("input"); runs++;
    if (visible().length !== 1)
      fail(`${rel}: historical alias search failed (M3)`);
    byId["community-search"].value = "";
    byId["community-sort"].value = "population";
    byId["community-sort"].dispatch("change"); runs++;
    if (list.children[0].getAttribute("data-name") !== "uzbeks")
      fail(`${rel}: population sort wrong (M3)`);
    byId["community-history"].value = "2021";
    byId["community-history"].dispatch("change"); runs++;
    if (visible().length !== 14)
      fail(`${rel}: 2021-latest filter != 14 (M3)`);
    byId["community-history"].value = "all";
    byId["community-concentration"].value = "high";
    byId["community-concentration"].dispatch("change"); runs++;
    if (!visible().length || visible().some((c) =>
        c.getAttribute("data-concentration") !== "high"))
      fail(`${rel}: concentration filter wrong (M3)`);
    if (!byId["community-status"].textContent)
      fail(`${rel}: directory status not announced (M3)`);
  } catch (e) { fail(`${rel}: communities.js threw: ${e.stack}`); }
}

function testM4(lang) {
  // language switch carries compatible state, drops unknown params
  const doc = {documentElement: {lang},
    querySelector: () => null, querySelectorAll: () => []};
  try {
    const {win} = runScript("site.js", doc, lang,
      "?dataset=egov2021&group=eth_korean&rank_nsc2026=h&evil=1");
    runs++;
    const href = win.__ethnoLangHref("../uz/");
    if (!href.includes("dataset=egov2021") ||
        !href.includes("group=eth_korean") ||
        !href.includes("rank_nsc2026=h") || href.includes("evil"))
      fail(`site ${lang}: lang-switch state wrong: ${href}`);
    // 3.0 P9/P10: theme toggle + root-only language redirect
    if (!win.__ethnoPrefs ||
        win.__ethnoPrefs.rootRedirectTarget() !== null)
      fail(`site ${lang}: deep-link language redirect not null`);
    win.__ethnoPrefs.applyTheme("dark", false); runs++;
    if (win.__ethnoPrefs.currentTheme() !== "dark")
      fail(`site ${lang}: dark theme not applied`);
    win.__ethnoPrefs.applyTheme("light", false); runs++;
    if (win.__ethnoPrefs.currentTheme() !== "light")
      fail(`site ${lang}: light theme not applied`);
  } catch (e) { fail(`site ${lang}: threw ${e.message}`); }
  // citation generator: APA/BibTeX/RIS, never an invented DOI
  const byId = {};
  for (const [id, val] of [["cite-dataset", "historical"],
      ["cite-format", "apa"], ["cite-accessed", "2026-12-26"]]) {
    const el = makeEl("input", {id}); el.value = val; byId[id] = el;
  }
  const out = makeEl("textarea", {id: "cite-output"});
  byId["cite-output"] = out;
  for (const id of ["cite-copy", "cite-download"])
    byId[id] = makeEl("button", {id});
  const rdoc = {documentElement: {lang}, body: makeEl("body"),
    querySelector: () => ({href: "https://atlas.example/research/"}),
    getElementById: (id) => byId[id] || null,
    createElement: (t) => makeEl(t)};
  try {
    const {win} = runScript("research.js", rdoc, lang); runs++;
    for (const fmt of ["apa", "bibtex", "ris"]) {
      byId["cite-format"].value = fmt;
      const text = win.__ethnoCite.generate(); runs++;
      if (!text.includes("https://atlas.example/research/") || !text.includes("Shukurov") || /10\.\d{4}\//.test(text) ||
          /doi\s*=/i.test(text))
        fail(`cite ${lang} ${fmt}: bad citation ${text.slice(0, 80)}`);
      if (fmt === "ris" && !text.startsWith("TY  - DATA"))
        fail(`cite ${lang}: RIS header wrong`);
      if (fmt === "bibtex" && !text.startsWith("@misc{"))
        fail(`cite ${lang}: BibTeX header wrong`);
    }
    if (!win.__ethnoCite.generate().includes("Demoscope"))
      fail(`cite ${lang}: historical attribution missing`);
  } catch (e) { fail(`research ${lang}: threw ${e.message}`); }
}

for (const [prefix, lang] of [["", "en"], ["uz/", "uz-Latn"],
                              ["uz-cyrl/", "uz-Cyrl"],
                              ["ru/", "ru"], ["kaa/", "kaa"]]) {
  testMapPage(prefix + "index.html", lang);
  testMapPage(prefix + "atlas/index.html", lang);
  testMapPage(prefix + "communities/russian/index.html", lang);
  testMapPage(prefix + "communities/tatar/index.html", lang);
  testTrends(prefix + "trends/index.html", lang);
  testDistricts(prefix + "districts-1939/index.html", lang);
  testSearch(lang);
  testCompare(prefix + "compare/index.html", lang);
  testMapUrlState(prefix + "index.html", lang);
  testAnalysis(prefix + "analysis/index.html", lang);
  testExplorer(prefix + "explorer/index.html", lang);
  testCommunities(prefix + "communities/index.html", lang);
  testM4(lang);
}
console.log(`js_smoke: ${runs} executions, ${failures} failures`);
process.exit(failures ? 1 : 0);
