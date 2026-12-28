// EthnoAtlas UZ — analytical workspace (Phase 2.7, progressive
// enhancement). Regional rankings re-render from the embedded
// published counts: F, Shannon H, effective number, HHI and
// CR1/CR3/CR5 are recomputed in the browser from unrounded counts,
// each dataset separately (2026 k = 8 is a truncation lower bound,
// never compared with 2021 k = 22). The server-rendered chart and
// tables are complete without JavaScript.
(function () {
  "use strict";
  var dataEl = document.getElementById("analysis-data");
  if (!dataEl) return;
  var data = JSON.parse(dataEl.textContent);
  var LANG = (document.documentElement.lang || "en").toLowerCase().replace("uz-latn", "uz");
  var SEQ = ["#102A43", "#006D77", "#159E9C"];
  var COLS = ["region", "f", "h", "eff", "hhi", "cr1", "cr3", "cr5"];

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function num(v, digits) {
    var t = v.toFixed(digits);
    return LANG === "en" ? t : t.replace(".", ",");
  }
  function indices(counts) {
    var total = counts.reduce(function (a, b) { return a + b; }, 0);
    var shares = counts.map(function (c) { return c / total; })
      .sort(function (a, b) { return b - a; });
    var hhi = shares.reduce(function (a, x) { return a + x * x; }, 0);
    var h = -shares.reduce(function (a, x) {
      return x > 0 ? a + x * Math.log(x) : a; }, 0);
    function cr(n) {
      return shares.slice(0, n).reduce(function (a, x) {
        return a + x; }, 0) * 100;
    }
    return {f: 1 - hhi, h: h, eff: Math.exp(h), hhi: hhi,
            cr1: cr(1), cr3: cr(3), cr5: cr(5),
            k: shares.length};
  }
  function regionIndices(dsKey, region) {
    var ds = data.datasets[dsKey];
    var counts = region === null
      ? Object.keys(ds.national).map(function (g) {
          return ds.national[g]; })
      : Object.keys(ds.regional[region]).map(function (g) {
          return ds.regional[region][g]; });
    return indices(counts);
  }
  function valueText(indicator, v) {
    if (indicator === "eff") return num(v, 2);
    if (indicator.indexOf("cr") === 0) return num(v, 2) + "%";
    return num(v, 3);
  }
  function renderChart(dsKey, indicator) {
    var box = document.getElementById("rank-chart-" + dsKey);
    if (!box) return;
    var rows = data.regions.map(function (r) {
      return {region: r, value: regionIndices(dsKey, r)[indicator]};
    }).sort(function (a, b) { return b.value - a.value; });
    var maxv = indicator === "f" || indicator === "hhi" ? 1
      : Math.max.apply(null, rows.map(function (r) {
          return r.value; }));
    if (indicator.indexOf("cr") === 0) maxv = 100;
    var labelW = 205, barW = 400, rowH = 30;
    var height = rowH * rows.length + 8;
    var out = ['<div class="chart-scroll" tabindex="0" role="region" ' +
      'aria-label="' + esc(data.labels[indicator]) + '"><svg ' +
      'viewBox="0 0 720 ' + height + '" role="img" ' +
      'focusable="false" aria-label="' +
      esc(data.labels[indicator]) + '">'];
    rows.forEach(function (row, i) {
      var y = i * rowH + 4;
      var w = Math.max(1.5, barW * row.value / maxv);
      var fill = SEQ[Math.min(SEQ.length - 1,
        Math.floor((1 - row.value / maxv) * SEQ.length))];
      out.push('<text x="' + (labelW - 8) + '" y="' + (y + 16) +
        '" text-anchor="end" font-size="13" fill="currentColor">' +
        esc(data.region_labels[row.region]) + "</text>" +
        '<rect x="' + labelW + '" y="' + y + '" width="' +
        w.toFixed(1) + '" height="20" fill="' + fill + '"></rect>' +
        '<text x="' + (labelW + w + 8) + '" y="' + (y + 16) +
        '" font-size="13" fill="currentColor">' +
        esc(valueText(indicator, row.value)) + "</text>");
    });
    out.push("</svg></div>");
    box.innerHTML = out.join("");
    box.setAttribute("data-indicator", indicator);
    box.setAttribute("data-order",
      rows.map(function (r) { return r.region; }).join("|"));
  }
  function sortTable(tableId, col, dir) {
    var table = document.getElementById(tableId);
    if (!table) return;
    var dsKey = tableId.replace("rank-table-", "");
    var indicator = COLS[col];
    // dir 1: indicators descending (largest first), region
    // names ascending; dir -1 reverses either.
    var rows = data.regions.slice().sort(function (a, b) {
      if (indicator === "region")
        return dir * data.region_labels[a]
          .localeCompare(data.region_labels[b]);
      return dir * (regionIndices(dsKey, b)[indicator] -
                    regionIndices(dsKey, a)[indicator]);
    });
    var tbody = table.querySelector ? table.querySelector("tbody")
                                    : null;
    if (tbody && tbody.children) {
      var byRegion = {};
      Array.prototype.forEach.call(tbody.children, function (tr) {
        byRegion[tr.getAttribute("data-region")] = tr;
      });
      rows.forEach(function (r) {
        if (byRegion[r]) tbody.appendChild(byRegion[r]);
      });
    }
    table.setAttribute("data-order", rows.join("|"));
    table.setAttribute("data-sort-col", String(col));
  }
  // URL state (Phase 2.10/2.11): ?rank_nsc2026=f&rank_egov2021=h
  // (stable indicator ids, never translated labels), restored on
  // load and carried across the language switch by site.js.
  function writeUrl() {
    try {
      var params = new URLSearchParams(location.search);
      ["nsc2026", "egov2021"].forEach(function (dsKey) {
        var sel = document.getElementById("rank-indicator-" + dsKey);
        if (sel) params.set("rank_" + dsKey, sel.value);
      });
      history.replaceState(null, "",
        location.pathname + "?" + params.toString() + location.hash);
    } catch (e) { /* sharing optional */ }
  }
  try {
    var q = new URLSearchParams(location.search);
    ["nsc2026", "egov2021"].forEach(function (dsKey) {
      var sel = document.getElementById("rank-indicator-" + dsKey);
      var want = q.get("rank_" + dsKey) || q.get("indicator");
      if (sel && want && COLS.indexOf(want) > 0 &&
          sel.value !== want) {
        sel.value = want;
        renderChart(dsKey, want);
        sortTable("rank-table-" + dsKey, COLS.indexOf(want), 1);
      }
    });
  } catch (e) { /* no query string */ }
  ["nsc2026", "egov2021"].forEach(function (dsKey) {
    var sel = document.getElementById("rank-indicator-" + dsKey);
    if (!sel) return;
    sel.addEventListener("change", function () {
      renderChart(dsKey, sel.value);
      sortTable("rank-table-" + dsKey, COLS.indexOf(sel.value), 1);
      writeUrl();
    });
  });
  var buttons = document.querySelectorAll
    ? document.querySelectorAll(".sort-btn") : [];
  Array.prototype.forEach.call(buttons, function (btn) {
    btn.addEventListener("click", function () {
      var col = parseInt(btn.getAttribute("data-sort-col"), 10);
      var dir = btn.getAttribute("data-dir") === "1" ? -1 : 1;
      btn.setAttribute("data-dir", String(dir));
      sortTable(btn.getAttribute("data-sort-table"), col, dir);
    });
  });
  if (typeof window !== "undefined") {
    window.__ethnoAnalysis = {indices: indices,
      regionIndices: regionIndices, renderChart: renderChart,
      sortTable: sortTable, data: data};
  }
})();
