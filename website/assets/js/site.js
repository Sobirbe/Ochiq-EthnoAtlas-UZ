// EthnoAtlas UZ — progressive enhancement only.
// The site is fully usable with JavaScript disabled; this file adds
// language-switch state preservation and a client-side filter to
// index pages that opt in via [data-filter].
(function () {
  "use strict";
  // Language switch (Phase 2.10): the static switcher links point at
  // the same route in the other language; carry the compatible URL
  // state (map/compare/explorer/analysis selection) and the fragment
  // across, computed at click time because those tools update the
  // query string with replaceState after load. Unknown parameters
  // are dropped rather than forwarded blindly.
  var COMPAT = ["dataset", "group", "mode", "measure",
    "classification", "region", "regions", "legend", "labels",
    "values", "year", "comparable", "compare", "national",
    "indicator", "rank_nsc2026",
    "rank_egov2021", "return"];
  function langHref(base) {
    try {
      var cur = new URLSearchParams(location.search);
      var keep = new URLSearchParams();
      COMPAT.forEach(function (k) {
        if (cur.get(k) !== null) keep.set(k, cur.get(k));
      });
      var qs = keep.toString();
      return base + (qs ? "?" + qs : "") + (location.hash || "");
    } catch (e) { return base; }
  }
  var langLinks = document.querySelectorAll
    ? document.querySelectorAll(".lang-menu a[hreflang]") : [];
  Array.prototype.forEach.call(langLinks, function (a) {
    var base = a.getAttribute("href");
    a.href = langHref(base);
    a.addEventListener("click", function () {
      a.href = langHref(base);
    });
  });
  if (typeof window !== "undefined") {
    window.__ethnoLangHref = langHref;
  }
  // Return-to-map link (Phase 2.5): region profile opened from a
  // map panel carries ?return=<relative map URL with state>.
  try {
    var ret = new URLSearchParams(location.search).get("return");
    if (ret && /^(\.\/|\.\.\/)/.test(ret)) {
      var lang = (document.documentElement.lang || "en").toLowerCase().replace("uz-latn", "uz");
      var text = {en: "Back to the map", uz: "Xaritaga qaytiş", "uz-cyrl": "Харитага қайтиш",
        ru: "Назад к карте", kaa: "Kartaǵa qaytıw"}[lang] ||
        "Back to the map";
      var wrap = document.querySelector("main .wrap");
      if (wrap) {
        var p = document.createElement("p");
        p.className = "back-to-map";
        var a = document.createElement("a");
        a.href = ret; a.textContent = "← " + text;
        p.appendChild(a);
        wrap.insertBefore(p, wrap.firstChild);
      }
    }
  } catch (e) { /* no return state */ }

  // --- 3.0 M4: theme + remembered language (P9/P10) ---
  var LANGC = (document.documentElement.lang || "en")
    .toLowerCase().replace("uz-latn", "uz")
    .replace("uz-cyrl", "uz-cyrl");
  var THEME_STR = {
    en: {dark: "Dark mode", light: "Light mode"},
    uz: {dark: "Tungi rejim", light: "Kunduzgi rejim"},
    "uz-cyrl": {dark: "Тунги режим", light: "Кундузги режим"},
    ru: {dark: "Тёмная тема", light: "Светлая тема"},
    kaa: {dark: "Qarańǵı rejim", light: "Jarıq rejim"}};
  function store(k, v) {
    try { localStorage.setItem(k, v); } catch (e) {}
  }
  function read(k) {
    try { return localStorage.getItem(k); } catch (e) { return null; }
  }
  function currentTheme() {
    var t = (document.documentElement.dataset || {}).theme;
    if (t === "dark" || t === "light") return t;
    return (window.matchMedia &&
      window.matchMedia("(prefers-color-scheme: dark)").matches)
      ? "dark" : "light";
  }
  function applyTheme(t, save) {
    (document.documentElement.dataset ||
      (document.documentElement.dataset = {})).theme = t;
    if (save) store("ethno-theme", t);
    var btn = document.querySelector("[data-theme-toggle]");
    if (btn) {
      var str = THEME_STR[LANGC] || THEME_STR.en;
      btn.textContent = t === "dark" ? str.light : str.dark;
      btn.setAttribute("aria-pressed", t === "dark" ? "true" : "false");
    }
    return t;
  }
  var themeBtn = document.querySelector("[data-theme-toggle]");
  if (themeBtn) {
    applyTheme(currentTheme(), false);
    themeBtn.addEventListener("click", function () {
      applyTheme(currentTheme() === "dark" ? "light" : "dark", true);
    });
  }
  // Remembered language: stored only on an explicit switcher
  // click; redirect happens only on the English root home page,
  // never on a deep link (data-root-home is set only there, and
  // only the English tree redirects).
  Array.prototype.forEach.call(
    document.querySelectorAll(".lang-menu a[data-lang]"),
    function (a) {
      a.addEventListener("click", function () {
        store("ethno-lang", a.getAttribute("data-lang"));
      });
    });
  function rootRedirectTarget() {
    if (!document.documentElement.hasAttribute ||
        !document.documentElement.hasAttribute("data-root-home"))
      return null;
    if (LANGC !== "en") return null;
    var want = read("ethno-lang");
    if (!want || want === "en" ||
        ["uz", "uz-cyrl", "ru", "kaa"].indexOf(want) === -1)
      return null;
    return want + "/" + (location.search || "") +
      (location.hash || "");
  }
  var redirect = rootRedirectTarget();
  if (redirect) location.replace(redirect);
  // About accordion: open the section a fragment link points to.
  function openFragment() {
    if (!location.hash) return;
    var el = document.getElementById(
      decodeURIComponent(location.hash.slice(1)));
    if (!el) return;
    var d = el.closest ? el.closest("details") : null;
    if (d) d.open = true;
    if (el.tagName === "DETAILS") el.open = true;
  }
  openFragment();
  window.addEventListener("hashchange", openFragment);
  if (typeof window !== "undefined") {
    window.__ethnoPrefs = {applyTheme: applyTheme,
      currentTheme: currentTheme,
      rootRedirectTarget: rootRedirectTarget, lang: LANGC};
  }
  var input = document.querySelector("[data-filter-input]");
  if (!input) return;
  var list = document.querySelector("[data-filter-list]");
  var status = document.querySelector("[data-filter-status]");
  if (!list) return;
  var items = Array.prototype.slice.call(list.children);
  input.addEventListener("input", function () {
    var q = input.value.trim().toLowerCase();
    var shown = 0;
    items.forEach(function (item) {
      var match = !q || item.textContent.toLowerCase().indexOf(q) !== -1;
      item.hidden = !match;
      if (match) shown += 1;
    });
    if (status) {
      var lang = (document.documentElement.lang || "en").toLowerCase().replace("uz-latn", "uz");
      status.textContent = !q ? ""
        : lang === "uz" ? items.length + " tadan " + shown + " tasi körsatildi"
        : lang === "uz-cyrl" ? items.length + " тадан " + shown + " таси кўрсатилди"
        : lang === "ru" ? "Показано " + shown + " из " + items.length
        : lang === "kaa" ? items.length + " den " + shown + " i kórsetildi"
        : shown + " of " + items.length + " shown";
    }
  });
})();
