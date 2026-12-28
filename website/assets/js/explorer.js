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
  var play = document.getElementById("explorer-play");
  var compareSel = document.getElementById(
    "explorer-compare-year");
  var compareBox = document.getElementById("explorer-compare");
  var timeline = document.getElementById("explorer-timeline");
  var measureShare = document.getElementById(
    "explorer-measure-share");
  var measureCount = document.getElementById(
    "explorer-measure-count");
  var timer = null;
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
    // Displayed percentages: one decimal; nonzero <0.05 reads
    // "<0.1", 0.0 is a true zero (owner instruction 2026-12-28).
    var t = v === 0 ? "0.0" : (v > 0 && v < 0.05 ? "<0.1"
      : v.toFixed(1));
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
  function measure() {
    return measureCount && measureCount.checked
      ? "count" : "share";
  }
  function selectedHtml(year, gid) {
    var cell = data.harmonised[gid][String(year)];
    if (!cell || cell[0] === null) return "";
    var value = measure() === "count"
      ? fmt(cell[0]) : share(cell[1]) + "%";
    return '<p class="explorer-selected"><span>' +
      esc(L.ui_selected_value) + "</span>: <strong>" +
      esc(L[gid]) + "</strong> — <strong>" + value +
      "</strong> (" + esc(statusText(cell[2])) + ")</p>";
  }
  function renderCompare(year, gid) {
    if (!compareBox) return;
    if (!compareSel || !compareSel.value) {
      compareBox.innerHTML = "";
      return;
    }
    var other = parseInt(compareSel.value, 10);
    var rows = [year, other].map(function (y) {
      var cell = data.harmonised[gid][String(y)];
      var m = meta[y];
      return "<tr><th scope=\"row\">" + esc(m.label) +
        "</th><td>" + (cell[3] ? esc(cell[3]) : esc(L.ui_nsp)) +
        '</td><td class="num">' +
        (cell[0] === null ? esc(L.ui_nsp) : fmt(cell[0])) +
        '</td><td class="num">' +
        (cell[1] === null ? esc(L.ui_nsp) : share(cell[1])) +
        '</td><td class="num">' +
        (m.denominator === null ? esc(L.ui_nsp)
                                : fmt(m.denominator)) +
        "</td><td>" + esc(statusText(cell[2])) + "</td></tr>";
    }).join("");
    var a = data.harmonised[gid][String(year)];
    var b = data.harmonised[gid][String(other)];
    var diff;
    if (a[0] === null || b[0] === null ||
        a[2] === "incompatible" || b[2] === "incompatible" ||
        a[2] === "insufficient" || b[2] === "insufficient") {
      diff = "<p><span>" + esc(L.ui_no_difference) +
        "</span></p>";
    } else {
      var pp = a[1] - b[1];
      var persons = a[0] - b[0];
      diff = "<p><span>" + esc(L.ui_difference) +
        "</span>: <strong>" +
        (pp >= 0 ? "+" : "") +
        (LANG === "en" ? pp.toFixed(1)
          : pp.toFixed(1).replace(".", ",")) +
        "</strong> <span>" + esc(L.ui_pp) +
        "</span> · <strong>" +
        (persons >= 0 ? "+" : "-") +
        fmt(Math.abs(persons)) + "</strong> <span>" +
        esc(L.ui_count) + "</span>. <span>" +
        esc(a[2] === "direct" && b[2] === "direct"
          ? L.ui_difference_direct
          : L.ui_difference_partial) + "</span></p>";
    }
    compareBox.innerHTML =
      "<p><span>" + esc(L.ui_group) + "</span>: <strong>" +
      esc(L[gid]) + "</strong></p>" +
      '<div class="table-scroll" tabindex="0" role="region" ' +
      'aria-label="' + esc(L.ui_compare_caption) + '">' +
      "<table><caption>" + esc(L.ui_compare_caption) +
      "</caption><thead><tr><th scope=\"col\">" +
      esc(L.ui_observation) + "</th><th scope=\"col\">" +
      esc(L.ui_original_label) +
      '</th><th scope="col" class="num">' + esc(L.ui_count) +
      '</th><th scope="col" class="num">' + esc(L.ui_share) +
      '</th><th scope="col" class="num">' +
      esc(L.ui_denominator) + "</th><th scope=\"col\">" +
      esc(L.ui_status) + "</th></tr></thead><tbody>" + rows +
      "</tbody></table></div>" + diff;
  }
  function syncTimeline(year) {
    if (!timeline || !timeline.querySelectorAll) return;
    timeline.querySelectorAll(".timeline-stop").forEach(
      function (btn) {
        var on = Number(btn.getAttribute("data-year")) === year;
        btn.classList.toggle("is-selected", on);
        if (on) btn.setAttribute("aria-current", "true");
        else btn.removeAttribute("aria-current");
      });
  }
  function writeUrl(year, gid) {
    try {
      var params = new URLSearchParams();
      params.set("mode", mode());
      params.set("year", String(year));
      params.set("group", gid);
      if (comparable && comparable.checked)
        params.set("comparable", "1");
      params.set("measure", measure());
      if (compareSel && compareSel.value)
        params.set("compare", compareSel.value);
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
    readout.innerHTML = selectedHtml(year, gid) +
      (mode() === "harmonised"
        ? renderHarmonised(year, gid) : renderOriginal(year));
    readout.setAttribute("data-measure", measure());
    syncTimeline(year);
    renderCompare(year, gid);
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
    if (q.get("measure") === "count" && measureCount) {
      measureCount.checked = true;
      if (measureShare) measureShare.checked = false;
    }
    if (compareSel &&
        years.indexOf(parseInt(q.get("compare"), 10)) !== -1)
      compareSel.value = q.get("compare");
  } catch (e) { /* no query string available */ }
  function stopPlay() {
    if (timer) { clearInterval(timer); timer = null; }
    if (play) {
      play.textContent = L.ui_play;
      play.setAttribute("aria-pressed", "false");
    }
  }
  [yearSel, groupSel, comparable, radios.original,
   radios.harmonised, compareSel, measureShare,
   measureCount].forEach(function (el) {
    if (el) el.addEventListener("change", function () {
      stopPlay(); render();
    });
  });
  if (timeline && timeline.querySelectorAll) {
    timeline.querySelectorAll(".timeline-stop").forEach(
      function (btn) {
        btn.addEventListener("click", function () {
          stopPlay();
          yearSel.value = btn.getAttribute("data-year");
          render();
        });
      });
  }
  if (play) {
    if (typeof window !== "undefined" && window.matchMedia &&
        window.matchMedia(
          "(prefers-reduced-motion: reduce)").matches) {
      play.disabled = true;
      play.title = L.ui_reduced_motion;
    } else {
      play.addEventListener("click", function () {
        if (timer) { stopPlay(); return; }
        var idx = years.indexOf(
          parseInt(yearSel.value, 10));
        if (idx >= years.length - 1) {
          yearSel.value = String(years[0]);
          render();
        }
        play.textContent = L.ui_pause;
        play.setAttribute("aria-pressed", "true");
        // Discrete steps between published observations only:
        // each tick lands exactly on the next observation,
        // nothing is interpolated between them.
        timer = setInterval(function () {
          var i = years.indexOf(parseInt(yearSel.value, 10));
          if (i >= years.length - 1) { stopPlay(); return; }
          yearSel.value = String(years[i + 1]);
          render();
          if (i + 1 >= years.length - 1) stopPlay();
        }, 1600);
      });
    }
  }
  if (search) search.addEventListener("input", render);
  if (prev) prev.addEventListener("click", function () {
    stopPlay(); step(-1); });
  if (next) next.addEventListener("click", function () {
    stopPlay(); step(1); });
  render();
  if (typeof window !== "undefined") {
    window.__ethnoExplorer = {render: render, step: step,
      stopPlay: stopPlay, data: data, years: years};
  }
})();
