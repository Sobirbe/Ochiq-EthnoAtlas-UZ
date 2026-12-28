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
    "values", "year", "comparable", "indicator", "rank_nsc2026",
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
    ? document.querySelectorAll(".lang a[hreflang]") : [];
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
