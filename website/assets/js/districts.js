// EthnoAtlas UZ — 1939 districts page filter (progressive
// enhancement; the full table is usable with JavaScript disabled).
// Oblast select + district search over original Russian labels and
// transliterations (data-search). Search accepts variants: case,
// the "г." city prefix and district suffixes are ignored.
(function () {
  "use strict";
  var select = document.querySelector("[data-district-oblast]");
  var input = document.querySelector("[data-district-search]");
  if (!select || !input) return;
  var status = document.querySelector("[data-district-status]");
  var sections = Array.prototype.slice.call(
    document.querySelectorAll("[data-oblast-section]"));

  function norm(s) {
    return (s || "").toLowerCase()
      .replace(/ё/g, "е")
      .replace(/^(г\.|город)\s+/, "")
      .replace(/(ский|ская|ское|skiy|skaya)$/, "")
      .replace(/[^a-zа-я0-9]+/g, " ")
      .trim();
  }

  function apply() {
    var oblast = select.value;
    var q = norm(input.value);
    var shown = 0, total = 0;
    sections.forEach(function (section) {
      var inOblast = !oblast ||
        section.getAttribute("data-oblast-section") === oblast;
      var visibleRows = 0;
      var rows = section.querySelectorAll("tbody tr[data-search]");
      Array.prototype.forEach.call(rows, function (row) {
        total += 1;
        var match = inOblast &&
          (!q || norm(row.getAttribute("data-search"))
            .indexOf(q) !== -1);
        row.hidden = !match;
        if (match) { shown += 1; visibleRows += 1; }
      });
      section.hidden = visibleRows === 0;
    });
    if (status) {
      var lang = (document.documentElement.lang || "en").toLowerCase().replace("uz-latn", "uz");
      status.textContent = (!oblast && !q) ? ""
        : lang === "uz" ? total + " tadan " + shown +
            " tasi körsatildi"
        : lang === "uz-cyrl" ? total + " тадан " + shown +
            " таси кўрсатилди"
        : lang === "ru" ? "Показано " + shown + " из " + total
        : lang === "kaa" ? total + " den " + shown +
            " i kórsetildi"
        : shown + " of " + total + " shown";
    }
  }
  select.addEventListener("change", apply);
  input.addEventListener("input", apply);
})();
