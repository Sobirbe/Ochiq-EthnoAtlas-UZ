// EthnoAtlas UZ — community directory (3.0 P5, progressive
// enhancement). Search matches names and documented aliases
// (data-search, built from source labels as published and aligned
// historical labels only); sort alphabetical or by latest
// separately published population (2026 census for the seven
// named groups, 2021 estimate for the rest — the page states the
// mix); filters for historical availability and peak relative
// concentration band. Without JavaScript every card is visible.
(function () {
  "use strict";
  var list = document.getElementById("community-list");
  if (!list) return;
  var search = document.getElementById("community-search");
  var sort = document.getElementById("community-sort");
  var historySel = document.getElementById("community-history");
  var concSel = document.getElementById("community-concentration");
  var status = document.getElementById("community-status");
  var cards = Array.prototype.slice.call(list.children);
  var LANG = (document.documentElement.lang || "en").toLowerCase()
    .replace("uz-latn", "uz");
  var SHOWN = {
    en: function (a, b) { return a + " of " + b + " shown"; },
    uz: function (a, b) { return b + " tadan " + a + " tasi körsatildi"; },
    "uz-cyrl": function (a, b) {
      return b + " тадан " + a + " таси кўрсатилди"; },
    ru: function (a, b) { return "Показано " + a + " из " + b; },
    kaa: function (a, b) { return b + " den " + a + " i kórsetildi"; }
  };
  function apply() {
    var q = search && search.value
      ? search.value.trim().toLowerCase() : "";
    var hist = historySel ? historySel.value : "all";
    var conc = concSel ? concSel.value : "all";
    var ordered = cards.slice();
    if (sort && sort.value === "population") {
      ordered.sort(function (a, b) {
        return Number(b.getAttribute("data-population")) -
          Number(a.getAttribute("data-population"));
      });
    } else {
      ordered.sort(function (a, b) {
        return a.getAttribute("data-name") <
          b.getAttribute("data-name") ? -1 : 1;
      });
    }
    var shown = 0;
    ordered.forEach(function (card) {
      var match = true;
      if (q && (card.getAttribute("data-search") || "")
          .indexOf(q) === -1 &&
          card.textContent.toLowerCase().indexOf(q) === -1)
        match = false;
      if (hist === "series" || hist === "none") {
        if (card.getAttribute("data-history") !== hist)
          match = false;
      } else if (hist === "2026" || hist === "2021") {
        if (card.getAttribute("data-latest") !== hist)
          match = false;
      }
      if (conc !== "all" &&
          card.getAttribute("data-concentration") !== conc)
        match = false;
      card.hidden = !match;
      if (match) shown += 1;
      list.appendChild(card);
    });
    if (status)
      status.textContent = (SHOWN[LANG] || SHOWN.en)(
        shown, cards.length);
    return shown;
  }
  [search, sort, historySel, concSel].forEach(function (el) {
    if (!el) return;
    el.addEventListener("input", apply);
    el.addEventListener("change", apply);
  });
  apply();
  if (typeof window !== "undefined")
    window.__ethnoCommunities = {apply: apply, cards: cards};
})();
