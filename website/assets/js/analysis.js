// EthnoAtlas UZ — Analysis tab workspace (3.0 P7, progressive
// enhancement). Eight server-rendered panels (Overview, Diversity,
// Concentration, Composition, Similarity, Urbanisation, Gender,
// Historical): with JavaScript one panel shows at a time and the
// tab lives in the URL hash (#diversity, #similarity, ...; legacy
// #matrix -> Composition, #urban-rural -> Urbanisation); without
// JavaScript every panel stays visible and the tab links are
// ordinary anchors. Regional rankings re-render from the embedded
// published counts: F, Simpson diversity (= F, an identity, never
// independent), Shannon H, effective number, HHI and CR1/CR3/CR5
// are recomputed in the browser from unrounded counts, each
// dataset separately (2026 k = 8 is a truncation lower bound,
// never compared with 2021 k = 22). Similarity, Jensen-Shannon
// divergence, LQ, dissimilarity D and percentage-point change
// are likewise recomputed from the embedded aggregates.
(function () {
  "use strict";
  var dataEl = document.getElementById("analysis-data");
  if (!dataEl) return;
  var data = JSON.parse(dataEl.textContent);
  var LANG = (document.documentElement.lang || "en").toLowerCase().replace("uz-latn", "uz");
  var SEQ = ["#102A43", "#006D77", "#159E9C"];
  var COLS = ["region", "f", "simpson", "h", "eff", "hhi",
              "cr1", "cr3", "cr5"];
  var TABS = data.tabs || ["overview", "diversity", "concentration",
    "composition", "similarity", "urbanisation", "gender",
    "historical"];
  var LEGACY = {matrix: "composition", "urban-rural": "urbanisation"};
  var currentTab = "overview";

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function num(v, digits) {
    var t = v.toFixed(digits);
    return LANG === "en" ? t : t.replace(".", ",");
  }
  function sharesOf(counts) {
    var total = counts.reduce(function (a, b) { return a + b; }, 0);
    return counts.map(function (c) { return c / total; });
  }
  function indices(counts) {
    var shares = sharesOf(counts)
      .sort(function (a, b) { return b - a; });
    var hhi = shares.reduce(function (a, x) { return a + x * x; }, 0);
    var h = -shares.reduce(function (a, x) {
      return x > 0 ? a + x * Math.log(x) : a; }, 0);
    function cr(n) {
      return shares.slice(0, n).reduce(function (a, x) {
        return a + x; }, 0) * 100;
    }
    // Simpson diversity 1 - sum(s_i^2) IS fractionalization F.
    return {f: 1 - hhi, simpson: 1 - hhi, h: h, eff: Math.exp(h),
            hhi: hhi, cr1: cr(1), cr3: cr(3), cr5: cr(5),
            k: shares.length};
  }
  function countsFor(dsKey, region) {
    var ds = data.datasets[dsKey];
    var src = region === null ? ds.national : ds.regional[region];
    return Object.keys(ds.national).map(function (g) {
      return src[g]; });
  }
  function regionIndices(dsKey, region) {
    return indices(countsFor(dsKey, region));
  }
  function similarityCounts(a, b) {
    var p = sharesOf(a), q = sharesOf(b), s = 0;
    for (var i = 0; i < p.length; i++) s += Math.abs(p[i] - q[i]);
    return 1 - 0.5 * s;
  }
  function jsdCounts(a, b) {
    var p = sharesOf(a), q = sharesOf(b), jsd = 0;
    for (var i = 0; i < p.length; i++) {
      var m = (p[i] + q[i]) / 2;
      if (p[i] > 0) jsd += 0.5 * p[i] * Math.log(p[i] / m);
      if (q[i] > 0) jsd += 0.5 * q[i] * Math.log(q[i] / m);
    }
    return jsd;
  }
  function pairSimilarity(dsKey, regionA, regionB) {
    return similarityCounts(countsFor(dsKey, regionA),
                            countsFor(dsKey, regionB));
  }
  function pairJsd(dsKey, regionA, regionB) {
    return jsdCounts(countsFor(dsKey, regionA),
                     countsFor(dsKey, regionB));
  }
  function lq(dsKey, gid, region) {
    var ds = data.datasets[dsKey];
    var regTotal = countsFor(dsKey, region)
      .reduce(function (a, b) { return a + b; }, 0);
    return (ds.regional[region][gid] / regTotal) /
           (ds.national[gid] / ds.denominator);
  }
  function dissimilarity(dsKey, gid) {
    var ds = data.datasets[dsKey];
    var total = ds.national[gid];
    var rest = ds.denominator - total, d = 0;
    data.regions.forEach(function (r) {
      var regTotal = countsFor(dsKey, r)
        .reduce(function (a, b) { return a + b; }, 0);
      d += Math.abs(ds.regional[r][gid] / total -
                    (regTotal - ds.regional[r][gid]) / rest);
    });
    return 0.5 * d;
  }
  function ppChange(gid) {
    var row = (data.pp_1989_2026 || {})[gid];
    return row ? row.share_2026 - row.share_1989 : null;
  }
  function valueText(indicator, v) {
    if (indicator === "eff") return num(v, 2);
    if (indicator.indexOf("cr") === 0)
      // CR shares are displayed percentages: 1dp, floor rule.
      return (v === 0 ? num(0, 1)
        : (v > 0 && v < 0.05
          ? (LANG === "en" ? "<0.1" : "<0,1")
          : num(v, 1))) + "%";
    return num(v, 3);
  }
  function renderChart(dsKey, indicator) {
    var box = document.getElementById("rank-chart-" + dsKey);
    if (!box) return;
    var rows = data.regions.map(function (r) {
      return {region: r, value: regionIndices(dsKey, r)[indicator]};
    }).sort(function (a, b) { return b.value - a.value; });
    var maxv = indicator === "f" || indicator === "simpson" ||
        indicator === "hhi" ? 1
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

  // ---- tabs: hash state, roving tabindex, arrow keys ----
  function tabEls() {
    return document.querySelectorAll
      ? Array.prototype.slice.call(
          document.querySelectorAll("[data-tab]")) : [];
  }
  function panelEls() {
    return document.querySelectorAll
      ? Array.prototype.slice.call(
          document.querySelectorAll("[data-panel]")) : [];
  }
  function activateTab(id, opts) {
    opts = opts || {};
    if (LEGACY[id]) id = LEGACY[id];
    if (TABS.indexOf(id) < 0) id = "overview";
    currentTab = id;
    tabEls().forEach(function (el) {
      var on = el.getAttribute("data-tab") === id;
      el.setAttribute("aria-selected", on ? "true" : "false");
      el.setAttribute("tabindex", on ? "0" : "-1");
      if (on && opts.focus && el.focus) el.focus();
    });
    panelEls().forEach(function (el) {
      el.hidden = el.getAttribute("data-panel") !== id;
    });
    if (opts.hash) {
      try {
        var url = location.pathname + location.search + "#" + id;
        if (opts.push && history.pushState)
          history.pushState(null, "", url);
        else
          history.replaceState(null, "", url);
      } catch (e) { /* sharing optional */ }
    }
    return id;
  }
  function tabFromHash() {
    var h = (location.hash || "").replace(/^#/, "");
    return LEGACY[h] || (TABS.indexOf(h) >= 0 ? h : "overview");
  }
  tabEls().forEach(function (el) {
    el.addEventListener("click", function (ev) {
      if (ev && ev.preventDefault) ev.preventDefault();
      activateTab(el.getAttribute("data-tab"),
                  {hash: true, push: true});
    });
    el.addEventListener("keydown", function (ev) {
      var key = ev && ev.key;
      var i = TABS.indexOf(el.getAttribute("data-tab"));
      var next = null;
      if (key === "ArrowRight") next = TABS[(i + 1) % TABS.length];
      else if (key === "ArrowLeft")
        next = TABS[(i - 1 + TABS.length) % TABS.length];
      else if (key === "Home") next = TABS[0];
      else if (key === "End") next = TABS[TABS.length - 1];
      if (next) {
        if (ev.preventDefault) ev.preventDefault();
        activateTab(next, {hash: true, push: true, focus: true});
      }
    });
  });
  // in-page links to a tab (guide table, legacy anchors)
  if (document.querySelectorAll) {
    Array.prototype.forEach.call(
      document.querySelectorAll('a[href^="#"]'), function (el) {
        var target = (el.getAttribute("href") || "").slice(1);
        if (TABS.indexOf(target) < 0 && !LEGACY[target]) return;
        if (el.getAttribute("data-tab")) return;
        el.addEventListener("click", function (ev) {
          if (ev && ev.preventDefault) ev.preventDefault();
          activateTab(target, {hash: true, push: true});
        });
      });
  }
  if (typeof window !== "undefined" && window.addEventListener)
    window.addEventListener("hashchange", function () {
      activateTab(tabFromHash(), {});
    });
  activateTab(tabFromHash(), {});

  // URL state: ?rank_nsc2026=f&rank_egov2021=h (stable indicator
  // ids), restored on load, carried across the language switch
  // by site.js; the tab hash is preserved.
  function writeUrl() {
    try {
      var params = new URLSearchParams(location.search);
      ["nsc2026", "egov2021"].forEach(function (dsKey) {
        var sel = document.getElementById("rank-indicator-" + dsKey);
        if (sel) params.set("rank_" + dsKey, sel.value);
      });
      history.replaceState(null, "",
        location.pathname + "?" + params.toString() +
        "#" + currentTab);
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
      sortTable: sortTable, activateTab: activateTab,
      pairSimilarity: pairSimilarity, pairJsd: pairJsd,
      lq: lq, dissimilarity: dissimilarity, ppChange: ppChange,
      tabs: TABS,
      get currentTab() { return currentTab; },
      data: data};
  }
})();
