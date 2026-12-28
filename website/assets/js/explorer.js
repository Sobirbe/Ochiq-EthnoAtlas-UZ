// EthnoAtlas UZ — historical explorer (Phase 2.9, progressive
// enhancement). Modes: original observations as published, and
// harmonised classification (exact original-label alignment only,
// comparability status on every observation). Harmonised geography
// is disabled in the markup: no verified historical boundary
// geometry exists and historical counts are never drawn on modern
// boundaries. Stepping snaps between published observations only;
// nothing is interpolated, and missing is never zero. The
// server-rendered default (2026 original observations) and the
// static harmonised matrix are complete without JavaScript.
(function () {
  "use strict";
  var dataEl = document.getElementById("explorer-data");
  if (!dataEl) return;
  var data = JSON.parse(dataEl.textContent);
  var L = data.labels;
  var LANG = (document.documentElement.lang || "en").toLowerCase().replace("uz-latn", "uz");
  var readout = document.getElementById("explorer-readout");
  var yearSel = document.getElementById("explorer-year");
  var groupSel = document.getElementById("explorer-group");
  var comparable = document.getElementById("explorer-comparable");
  var search = document.getElementById("explorer-search");
  var prev = document.getElementById("explorer-prev");
  var next = document.getElementById("explorer-next");
  var statusEl = document.getElementById("explorer-status");
  var radios = {
    original: document.getElementById("explorer-mode-original"),
    harmonised: document.getElementById(
      "explorer-mode-harmonised"),
    geography: document.getElementById("explorer-mode-geography")
  };
  var years = data.years.map(function (m) { return m.year; });
  var meta = {};
  data.years.forEach(function (m) { meta[m.year] = m; });

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function fmt(n) {
    return LANG === "en" ? n.toLocaleString("en-US")
                         : n.toLocaleString("ru-RU");
  }
  function share(v) {
    var t = v >= 0.1 ? v.toFixed(2)
      : (v >= 0.01 ? v.toFixed(3) : v.toFixed(4));
    return LANG === "en" ? t : t.replace(".", ",");
  }
  function mode() {
    return radios.harmonised && radios.harmonised.checked
      ? "harmonised" : "original";
  }
  function statusText(status) {
    return L["status_" + status] || status;
  }
  function metaHtml(m) {
    var denom = m.denominator === null ? L.ui_nsp
      : fmt(m.denominator);
    var cats = m.categories === null ? L.ui_nsp : m.categories;
    return "<h3>" + esc(m.label) + "</h3><p>" +
      esc(L.ui_reference_date) + ": " + esc(m.reference_date) +
      ". " + esc(L.ui_territory) + ": " + esc(m.territory) +
      ". " + esc(L.ui_denominator) + ": " + denom + ". " +
      esc(L.ui_categories) + ": " + cats + ".</p>" +
      (m.warning ? '<p class="stepper-warning">' +
        esc(m.warning) + "</p>" : "");
  }
  function renderOriginal(year) {
    var m = meta[year];
    var rows = data.original[String(year)] || [];
    var query = search && search.value
      ? search.value.toLowerCase() : "";
    var onlyDirect = comparable && comparable.checked;
    var shown = rows.filter(function (row) {
      if (query && row[0].toLowerCase().indexOf(query) === -1)
        return false;
      if (onlyDirect) {
        if (!row[1]) return false;
        return data.harmonised[row[1]][String(year)][2] ===
          "direct";
      }
      return true;
    });
    var body = shown.map(function (row) {
      var status = row[1]
        ? data.harmonised[row[1]][String(year)][2] : null;
      return '<tr><th scope="row">' + esc(row[0]) + "</th><td>" +
        (row[1] ? esc(L[row[1]]) : esc(L.ui_nsp)) +
        '</td><td class="num">' + fmt(row[2]) +
        '</td><td class="num">' + share(row[3]) + "</td><td>" +
        (status ? esc(statusText(status)) : esc(L.ui_nsp)) +
        "</td></tr>";
    }).join("");
    var caption = L.ui_caption_original + ", " + m.label;
    return metaHtml(m) +
      (rows.length === 0
        ? "<p>" + esc(L.ui_no_values) + "</p>"
        : '<div class="table-scroll" tabindex="0" role="region" ' +
          'aria-label="' + esc(caption) + '"><table><caption>' +
          esc(caption) + '</caption><thead><tr>' +
          '<th scope="col">' + esc(L.ui_original_label) +
          '</th><th scope="col">' + esc(L.ui_group) +
          '</th><th scope="col" class="num">' + esc(L.ui_count) +
          '</th><th scope="col" class="num">' + esc(L.ui_share) +
          '</th><th scope="col">' + esc(L.ui_status) +
          "</th></tr></thead><tbody>" + body +
          "</tbody></table></div>");
  }
  function renderHarmonised(year, gid) {
    var onlyDirect = comparable && comparable.checked;
    var rows = years.map(function (y) {
      var cell = data.harmonised[gid][String(y)];
      return {year: y, count: cell[0], share: cell[1],
              status: cell[2], orig: cell[3]};
    }).filter(function (row) {
      return !onlyDirect || row.status === "direct";
    });
    var body = rows.map(function (row) {
      var m = meta[row.year];
      return '<tr' + (row.year === year
        ? ' class="is-selected"' : "") +
        '><th scope="row">' + row.year + "</th><td>" +
        (row.orig ? esc(row.orig) : esc(L.ui_nsp)) +
        '</td><td class="num">' +
        (row.count === null ? esc(L.ui_nsp) : fmt(row.count)) +
        '</td><td class="num">' +
        (row.share === null ? esc(L.ui_nsp) : share(row.share)) +
        '</td><td class="num">' +
        (m.denominator === null ? esc(L.ui_nsp)
                                : fmt(m.denominator)) +
        "</td><td>" + esc(statusText(row.status)) +
        "</td></tr>";
    }).join("");
    var caption = L.ui_caption_harmonised + ": " + L[gid];
    return metaHtml(meta[year]) +
      '<div class="table-scroll" tabindex="0" role="region" ' +
      'aria-label="' + esc(caption) + '"><table><caption>' +
      esc(caption) + '</caption><thead><tr>' +
      '<th scope="col">' + esc(L.ui_year) +
      '</th><th scope="col">' + esc(L.ui_original_label) +
      '</th><th scope="col" class="num">' + esc(L.ui_count) +
      '</th><th scope="col" class="num">' + esc(L.ui_share) +
      '</th><th scope="col" class="num">' +
      esc(L.ui_denominator) +
      '</th><th scope="col">' + esc(L.ui_status) +
      "</th></tr></thead><tbody>" + body +
      "</tbody></table></div>";
  }
  function writeUrl(year, gid) {
    try {
      var params = new URLSearchParams();
      params.set("mode", mode());
      params.set("year", String(year));
      params.set("group", gid);
      if (comparable && comparable.checked)
        params.set("comparable", "1");
      history.replaceState(null, "",
        location.pathname + "?" + params.toString() +
        location.hash);
    } catch (e) { /* file:// or stub: sharing is optional */ }
  }
  function render() {
    var year = parseInt(yearSel.value, 10);
    var gid = groupSel.value;
    var idx = years.indexOf(year);
    if (prev) prev.disabled = idx <= 0;
    if (next) next.disabled = idx >= years.length - 1;
    readout.innerHTML = mode() === "harmonised"
      ? renderHarmonised(year, gid) : renderOriginal(year);
    readout.setAttribute("data-mode", mode());
    readout.setAttribute("data-year", String(year));
    readout.setAttribute("data-group", gid);
    if (statusEl) statusEl.textContent = meta[year].label;
    writeUrl(year, gid);
  }
  function step(delta) {
    var idx = years.indexOf(parseInt(yearSel.value, 10)) + delta;
    if (idx < 0 || idx >= years.length) return;
    yearSel.value = String(years[idx]);
    render();
  }
  // restore URL state (mode, year, group, comparable-only);
  // geography is never restored: it is disabled by design
  try {
    var q = new URLSearchParams(location.search);
    if (q.get("mode") === "harmonised" && radios.harmonised) {
      radios.harmonised.checked = true;
      if (radios.original) radios.original.checked = false;
    }
    if (years.indexOf(parseInt(q.get("year"), 10)) !== -1)
      yearSel.value = q.get("year");
    if (data.harmonised[q.get("group")])
      groupSel.value = q.get("group");
    if (comparable && q.get("comparable") === "1")
      comparable.checked = true;
  } catch (e) { /* no query string available */ }
  [yearSel, groupSel, comparable, radios.original,
   radios.harmonised].forEach(function (el) {
    if (el) el.addEventListener("change", render);
  });
  if (search) search.addEventListener("input", render);
  if (prev) prev.addEventListener("click", function () {
    step(-1); });
  if (next) next.addEventListener("click", function () {
    step(1); });
  render();
  if (typeof window !== "undefined") {
    window.__ethnoExplorer = {render: render, step: step,
      data: data, years: years};
  }
})();
