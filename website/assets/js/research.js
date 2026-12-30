// EthnoAtlas UZ — citation generator (Phase 2.12, client-side only).
// Builds APA / BibTeX / RIS citations for the atlas or one dataset
// from stable dataset ids. No DOI is invented: none has been
// registered for this project, so no DOI field is emitted.
(function () {
  "use strict";
  var dsSel = document.getElementById("cite-dataset");
  var fmtSel = document.getElementById("cite-format");
  var dateIn = document.getElementById("cite-accessed");
  var out = document.getElementById("cite-output");
  if (!dsSel || !fmtSel || !out) return;
  var LANG = (document.documentElement.lang || "en").toLowerCase().replace("uz-latn", "uz");
  var home = document.querySelector('link[hreflang="x-default"]');
  var BASE = home ? home.href.replace(/research\/$/, "") : "";
  var SETS = {
    atlas: {title: "EthnoAtlas UZ: Historical Ethnodemographic " +
      "Atlas of Uzbekistan", key: "shukurov2026ethnoatlas",
      url: BASE, note: "Independent research project"},
    nsc2026: {title: "EthnoAtlas UZ — 2026 census ethnic " +
      "composition (NSC final results, tables 2.1, 2.3, 2.4, 2.10)",
      key: "shukurov2026ethnoatlas_nsc2026",
      url: BASE + "research/#downloads",
      note: "Figures: National Statistics Committee of the " +
        "Republic of Uzbekistan, CC BY 4.0, www.stat.uz"},
    egov2021: {title: "EthnoAtlas UZ — 2021 ethnic composition " +
      "(administrative estimate, data.egov.uz 2-001-1779)",
      key: "shukurov2026ethnoatlas_egov2021",
      url: BASE + "research/#downloads",
      note: "Administrative estimate, not a census; figures " +
        "data.egov.uz, CC BY-SA 4.0"},
    historical: {title: "EthnoAtlas UZ — historical national " +
      "ethnic-composition tables, censuses 1926-1989 (derived)",
      key: "shukurov2026ethnoatlas_historical",
      url: BASE + "research/#downloads",
      note: "Derived from Demoscope Weekly historical census " +
        "archive (demoscope.ru/weekly/ssp/); attribution and " +
        "source links required, not CC BY; open licence " +
        "(editor's confirmation, 28 December 2026)"},
    districts1939: {title: "EthnoAtlas UZ — 1939 district and " +
      "city ethnic-composition table (derived, disclosure-reviewed)",
      key: "shukurov2026ethnoatlas_districts1939",
      url: BASE + "research/#downloads",
      note: "Derived from Demoscope Weekly " +
        "(demoscope.ru/weekly/ssp/ussr_nac_39_ra.xls; RGAE fond " +
        "1562, opis 336); attribution and source link required, " +
        "not CC BY; open licence (editor's confirmation, " +
        "28 December 2026)"}
  };
  function accessed() {
    if (dateIn && dateIn.value) return dateIn.value;
    return new Date().toISOString().slice(0, 10);
  }
  function generate() {
    var s = SETS[dsSel.value] || SETS.atlas;
    var date = accessed();
    if (fmtSel.value === "bibtex") {
      return "@misc{" + s.key + ",\n" +
        "  author  = {Shukurov, Sobir},\n" +
        "  title   = {" + s.title + "},\n" +
        "  year    = {2026},\n" +
        "  version = {0.7.0},\n" +
        "  url     = {" + s.url + "},\n" +
        "  urldate = {" + date + "},\n" +
        "  note    = {" + s.note +
        "; ORCID 0000-0002-2561-3589}\n}";
    }
    if (fmtSel.value === "ris") {
      return "TY  - DATA\n" +
        "AU  - Shukurov, Sobir\n" +
        "TI  - " + s.title + "\n" +
        "PY  - 2026\n" +
        "ET  - 0.7.0\n" +
        "UR  - " + s.url + "\n" +
        "Y2  - " + date + "\n" +
        "N1  - " + s.note + "; ORCID 0000-0002-2561-3589\n" +
        "ER  - ";
    }
    return "Shukurov, S. (2026). " + s.title +
      " (Version 0.7.0) [Data set]. EthnoAtlas UZ. " + s.url +
      " (accessed " + date + "). " + s.note + ".";
  }
  function render() { out.value = generate(); }
  [dsSel, fmtSel, dateIn].forEach(function (el) {
    if (el) el.addEventListener("change", render);
    if (el) el.addEventListener("input", render);
  });
  var copyBtn = document.getElementById("cite-copy");
  if (copyBtn) copyBtn.addEventListener("click", function () {
    out.select();
    if (navigator.clipboard && navigator.clipboard.writeText)
      navigator.clipboard.writeText(out.value);
    else if (document.execCommand) document.execCommand("copy");
  });
  var dlBtn = document.getElementById("cite-download");
  if (dlBtn) dlBtn.addEventListener("click", function () {
    if (typeof URL === "undefined" || !URL.createObjectURL) return;
    var ext = fmtSel.value === "bibtex" ? "bib"
      : fmtSel.value === "ris" ? "ris" : "txt";
    var a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([out.value + "\n"],
      {type: "text/plain;charset=utf-8"}));
    a.download = "ethnoatlas-citation." + ext;
    document.body.appendChild(a);
    a.click();
    a.remove();
  });
  if (dateIn && !dateIn.value)
    dateIn.value = new Date().toISOString().slice(0, 10);
  render();
  if (typeof window !== "undefined") {
    window.__ethnoCite = {generate: generate, sets: SETS, lang: LANG};
  }
})();
