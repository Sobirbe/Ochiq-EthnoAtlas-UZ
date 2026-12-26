// EthnoAtlas UZ — interactive territorial map (progressive enhancement).
// The server-rendered default view (2026 census, Uzbeks, share) is
// complete without JavaScript; this file re-shades the regions,
// updates legend/caption/source line and re-ranks the table when the
// visitor changes dataset, group or measure. Data are embedded in the
// page as JSON (published aggregates only). Shading is a single-hue
// sequential palette; it encodes value only, never group identity.
(function () {
  "use strict";
  var PALETTE = ["#eff3ff", "#bdd7e7", "#6baed6", "#3182bd", "#08519c"];
  var STROKE = ["#b9c9dd", "#8fb0cf", "#4a86b8", "#1f639e", "#063a63"];
  var SOURCES = {
    nsc2026: "<p class=\"source\"><strong>Source:</strong> National " +
      "Statistics Committee of the Republic of Uzbekistan, Population " +
      "Census 2026 final results, tables 2.1, 2.3, 2.4 and 2.10 — " +
      "<a href=\"https://www.stat.uz/\">www.stat.uz</a>. " +
      "<strong>Licence:</strong> <a href=\"https://creativecommons.org/" +
      "licenses/by/4.0/\">CC BY 4.0</a>; reuse with attribution to the " +
      "National Statistics Committee of the Republic of Uzbekistan and " +
      "a link to www.stat.uz. <strong>Dataset type:</strong> 2026 " +
      "census (final results). <strong>Denominator:</strong> " +
      "39,047,321. <strong>Reference date:</strong> 15 January 2026.</p>",
    egov2021: "<p class=\"source\"><strong>Source:</strong> " +
      "data.egov.uz open data portal, dataset 2-001-1779 (permanent " +
      "population by ethnic composition) — <a href=\"https://data." +
      "egov.uz/\">data.egov.uz</a>. <strong>Licence:</strong> " +
      "<a href=\"https://creativecommons.org/licenses/by-sa/4.0/\">" +
      "CC BY-SA 4.0</a>; reuse with attribution and a link to " +
      "data.egov.uz, share-alike for adaptations. <strong>Dataset " +
      "type:</strong> 2021 administrative estimate (not a census). " +
      "<strong>Denominator:</strong> 34,558,891. <strong>Reference " +
      "date:</strong> 1 January 2021 (inferred; see notes).</p>"
  };

  function fmt(n) { return n.toLocaleString("en-US"); }
  function share(v) { return v >= 0.1 ? v.toFixed(2) : v.toFixed(3); }
  function slug(name) {
    return name.toLowerCase().replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "");
  }

  document.querySelectorAll(".map-block").forEach(function (block) {
    var uid = block.id.replace(/-block$/, "");
    var dataEl = document.getElementById(uid + "-data");
    if (!dataEl) return;
    var data = JSON.parse(dataEl.textContent);
    var dsSel = document.getElementById(uid + "-dataset");
    var grpSel = document.getElementById(uid + "-group");
    var measSel = document.getElementById(uid + "-measure");
    var caption = document.getElementById(uid + "-caption");
    var legend = document.getElementById(uid + "-legend");
    var tableBox = document.getElementById(uid + "-table");
    var sourceBox = document.getElementById(uid + "-source");
    var tooltip = document.getElementById(uid + "-tooltip");
    var prefix = block.getAttribute("data-prefix") ||
      (location.pathname.indexOf("/atlas/") !== -1 ? "../" : "");
    var isMini = block.classList.contains("mini-map");
    var current = {}; // region -> tooltip text

    function syncGroupOptions() {
      if (!grpSel) return;
      var available = data.datasets[dsSel.value].groups;
      var firstAvailable = null;
      Array.prototype.forEach.call(grpSel.options, function (opt) {
        var ok = Object.prototype.hasOwnProperty.call(available, opt.value);
        opt.disabled = !ok;
        opt.textContent = data.labels[opt.value] +
          (ok ? "" : " (not separately published in 2026)");
        if (ok && !firstAvailable) firstAvailable = opt.value;
      });
      if (!available[grpSel.value]) grpSel.value = firstAvailable;
    }

    function render() {
      var dsKey = dsSel ? dsSel.value : data.default_dataset;
      var gid = grpSel ? grpSel.value : data.fixed_group;
      var measure = measSel.value;
      var ds = data.datasets[dsKey];
      var cells = ds.groups[gid];
      var values = data.regions.map(function (r) {
        return measure === "share" ? cells[r][1] : cells[r][0];
      });
      var sorted = values.slice().sort(function (a, b) { return a - b; });
      var breaks = [];
      [0.2, 0.4, 0.6, 0.8].forEach(function (q) {
        var b = sorted[Math.min(sorted.length - 1,
                                 Math.floor(q * sorted.length))];
        if (!breaks.length || b > breaks[breaks.length - 1]) breaks.push(b);
      });
      function cls(v) {
        return breaks.filter(function (b) { return v > b; }).length;
      }
      var label = data.labels[gid];
      data.regions.forEach(function (region) {
        var cell = cells[region];
        var value = measure === "share" ? cell[1] : cell[0];
        var text = region + ": " + label + " " + share(cell[1]) + "% (" +
          fmt(cell[0]) + " of " + fmt(cell[2]) + ") — " + ds.kind_label +
          ". Open region profile.";
        current[region] = text;
        block.querySelectorAll(
          '.map-region[data-region="' + region + '"]'
        ).forEach(function (link) {
          link.setAttribute("aria-label", text);
          var t = link.querySelector("title");
          if (t) t.textContent = text;
          var shape = link.querySelector("path, .dot");
          if (shape) { shape.setAttribute("fill", PALETTE[cls(value)]); shape.setAttribute("stroke", STROKE[cls(value)]); }
        });
      });
      caption.textContent = isMini
        ? "Where " + label + " live — " + (measure === "share"
          ? "share of each territorial unit's population (%)"
          : "count of persons in each territorial unit") + ", " +
          ds.kind_label
        : label + ", " + (measure === "share"
          ? "share of each territorial unit's population (%)"
          : "count of persons in each territorial unit") + ", " +
          ds.kind_label;
      var edges = [sorted[0]].concat(breaks, [sorted[sorted.length - 1]]);
      var items = "";
      for (var i = 0; i < edges.length - 1; i++) {
        items += "<li><span class=\"swatch\" style=\"background:" +
          PALETTE[i] + "\"></span>" + (measure === "share"
            ? share(edges[i]) + "–" + share(edges[i + 1]) + "%"
            : fmt(edges[i]) + "–" + fmt(edges[i + 1])) + "</li>";
      }
      items += "<li class=\"legend-aral\"><span class=\"swatch " +
        "aral-water-swatch\"></span>Aral Sea water</li>" +
        "<li class=\"legend-aral\"><span class=\"swatch " +
        "aral-bed-swatch\"></span>Exposed Aral bed</li>";
      legend.innerHTML = items;
      var ranked = data.regions.slice().sort(function (a, b) {
        var va = measure === "share" ? cells[a][1] : cells[a][0];
        var vb = measure === "share" ? cells[b][1] : cells[b][0];
        return vb - va;
      });
      if (isMini) {
        tableBox.innerHTML = "<ol class=\"top-list\">" +
          ranked.slice(0, 5).map(function (region) {
            var cell = cells[region];
            return "<li><a href=\"" + prefix + "regions/" +
              slug(region) + "/\">" + region + "</a> — " +
              (measure === "share"
                ? share(cell[1]) + "% (" + fmt(cell[0]) + ")"
                : fmt(cell[0]) + " (" + share(cell[1]) + "%)") +
              "</li>";
          }).join("") + "</ol>";
        sourceBox.innerHTML = SOURCES[dsKey];
        return;
      }
      var rows = ranked.map(function (region) {
        var cell = cells[region];
        return "<tr><th scope=\"row\"><a href=\"" + prefix + "regions/" +
          slug(region) + "/\">" + region + "</a></th>" +
          "<td class=\"num\">" + share(cell[1]) + "</td>" +
          "<td class=\"num\">" + fmt(cell[0]) + "</td>" +
          "<td class=\"num\">" + fmt(cell[2]) + "</td></tr>";
      }).join("");
      tableBox.innerHTML =
        "<div class=\"table-scroll\" tabindex=\"0\" role=\"region\" " +
        "aria-label=\"Scrollable table: " + label + " by territorial " +
        "unit, " + ds.kind_label + "\"><table><caption>" + label +
        " by territorial unit, " + ds.kind_label + ", ranked by " +
        (measure === "share" ? "share of the unit's population"
                             : "count") +
        "</caption><thead><tr><th scope=\"col\">Territorial unit</th>" +
        "<th scope=\"col\" class=\"num\">Share (%)</th>" +
        "<th scope=\"col\" class=\"num\">Count (persons)</th>" +
        "<th scope=\"col\" class=\"num\">Denominator (persons)</th>" +
        "</tr></thead><tbody>" + rows + "</tbody></table></div>";
      sourceBox.innerHTML = SOURCES[dsKey];
    }

    function showTooltip(link, x, y) {
      var region = link.getAttribute("data-region");
      if (!current[region]) return;
      tooltip.textContent = current[region].replace(
        ". Open region profile.", "");
      tooltip.hidden = false;
      var wrap = block.querySelector(".map-wrap").getBoundingClientRect();
      tooltip.style.left = Math.min(x - wrap.left + 14,
                                    wrap.width - 250) + "px";
      tooltip.style.top = (y - wrap.top + 14) + "px";
    }
    block.querySelectorAll(".map-region").forEach(function (link) {
      link.addEventListener("pointermove", function (e) {
        showTooltip(link, e.clientX, e.clientY);
      });
      link.addEventListener("pointerleave", function () {
        tooltip.hidden = true;
      });
      link.addEventListener("focus", function () {
        var r = link.getBoundingClientRect();
        showTooltip(link, r.left + r.width / 2, r.top);
      });
      link.addEventListener("blur", function () { tooltip.hidden = true; });
    });

    [dsSel, grpSel, measSel].filter(Boolean).forEach(function (sel) {
      sel.addEventListener("change", function () {
        syncGroupOptions();
        render();
      });
    });
    syncGroupOptions();
    render();
  });
})();
