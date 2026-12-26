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

  var LANG = (document.documentElement.lang || "en").split("-")[0];
  var STR = {
    en: {nsp: " (not separately published in 2026)",
      openProfile: ". Open region profile.",
      where: function (l) { return l + " as a share of each region’s population"; },
      shareM: "share of each territorial unit's population (%)",
      countM: "count of persons in each territorial unit",
      aralWater: "Aral Sea water", aralBed: "Exposed Aral bed",
      scrollTable: "Scrollable table: ", byUnit: " by territorial unit, ",
      rankedBy: ", ranked by ", rankShare: "share of the unit's population",
      rankCount: "count", unit: "Territorial unit", shareH: "Share (%)",
      countH: "Count (persons)", denomH: "Denominator (persons)",
      of: function (a, b) { return a + " of " + b; }},
    uz: {nsp: " (2026-yilda alohida eʼlon qilinmagan)",
      openProfile: ". Hudud profilini oçiş.",
      where: function (l) { return l + " har bir hudud aholisidagi uluşi"; },
      shareM: "har bir hududiy birlik aholisidagi uluş (%)",
      countM: "har bir hududiy birlikdagi aholi soni",
      aralWater: "Orol dengizi suvi", aralBed: "Oçilgan Orol tubi",
      scrollTable: "Aylantiriladigan jadval: ",
      byUnit: " hududiy birliklar böyiça, ",
      rankedBy: ", tartiblangan: ", rankShare: "birlik aholisidagi uluş",
      rankCount: "son", unit: "Hududiy birlik", shareH: "Uluş (%)",
      countH: "Son (kişi)", denomH: "Maxraj (kişi)",
      of: function (a, b) { return b + " dan " + a; }},
    ru: {nsp: " (отдельно не опубликовано в 2026 году)",
      openProfile: ". Открыть профиль региона.",
      where: function (l) { return l + ": доля в населении каждого региона"; },
      shareM: "доля в населении каждой территориальной единицы (%)",
      countM: "численность населения в каждой территориальной единице",
      aralWater: "Вода Аральского моря",
      aralBed: "Обнажившееся дно Арала",
      scrollTable: "Прокручиваемая таблица: ",
      byUnit: " по территориальным единицам, ",
      rankedBy: ", ранжировано по: ",
      rankShare: "доле в населении единицы",
      rankCount: "численности", unit: "Территориальная единица",
      shareH: "Доля (%)", countH: "Численность (человек)",
      denomH: "Знаменатель (человек)",
      of: function (a, b) { return a + " из " + b; }},
    kaa: {nsp: " (2026-jılı ayrım járiyalanbaǵan)",
      openProfile: ". Aymaq profilin ashıw.",
      where: function (l) { return l + " hár bir aymaq xalqındaǵı úlesi"; },
      shareM: "hár bir aymaqlıq birlik xalqındaǵı úles (%)",
      countM: "hár bir aymaqlıq birliktegı xalıq sanı",
      aralWater: "Aral teńizi suwı", aralBed: "Ashılǵan Aral túbi",
      scrollTable: "Aylantırılatuǵın keste: ",
      byUnit: " aymaqlıq birlikler boyınsha, ",
      rankedBy: ", tártip: ", rankShare: "birlik xalqındaǵı úles",
      rankCount: "san", unit: "Aymaqlıq birlik", shareH: "Úles (%)",
      countH: "San (adam)", denomH: "Bóliwshi (adam)",
      of: function (a, b) { return b + " den " + a; }}
  };
  var T = STR[LANG] || STR.en;
  // Short in-place label only (dataset, denominator, reference
  // date); full source/licence/attribution in About (#sources),
  // linked from every page footer.
  var SOURCES = {
    nsc2026: "Source: NSC Census 2026 (final) · Denominator: " +
      "39,047,321 · 15 January 2026",
    egov2021: "Source: data.egov.uz 2021 administrative estimate " +
      "(not a census) · Denominator: 34,558,891 · " +
      "1 January 2021 (inferred; see notes)"
  };
  var SOURCES_I18N = {
    uz: {
      nsc2026: "Manba: Davlat statistika qömitasi, 2026-yilgi aholi röyxati (yakuniy) · Maxraj: 39 047 321 · 2026-yil 15-yanvar",
      egov2021: "Manba: data.egov.uz, 2021-yilgi maʼmuriy baho (aholi röyxati emas) · Maxraj: 34 558 891 · 2021-yil 1-yanvar (taxmin qilingan; izohlarni qarang)"},
    ru: {
      nsc2026: "Источник: Госкомстат, перепись населения 2026 года (окончательные итоги) · Знаменатель: 39 047 321 · 15 января 2026 года",
      egov2021: "Источник: data.egov.uz, административная оценка 2021 года (не перепись) · Знаменатель: 34 558 891 · 1 января 2021 года (выведено; см. примечания)"},
    kaa: {
      nsc2026: "Derek: Mámleketlik statistika komiteti, 2026-jılǵı xalıq sanawı (juwmaqlawshı) · Bóliwshi: 39 047 321 · 2026-jıl 15-yanvar",
      egov2021: "Derek: data.egov.uz, 2021-jılǵı administrativ bahalaw (xalıq sanawı emes) · Bóliwshi: 34 558 891 · 2021-jıl 1-yanvar (boljanǵan; eskertpelerdi qarań)"}
  };
  var ABOUT = {en: "About", uz: "Loyiha haqida", ru: "О проекте",
               kaa: "Joybar haqqında"};
  function fmt(n) { return LANG === "en" ? n.toLocaleString("en-US") : n.toLocaleString("ru-RU"); }
  function share(v) { var t = v >= 0.1 ? v.toFixed(2) : v.toFixed(3); return LANG === "en" ? t : t.replace(".", ","); }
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
          (ok ? "" : T.nsp);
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
      var breaks = measure === "share" ? [0.5, 2, 10, 50]
        : [1000, 10000, 100000, 1000000];
      function cls(v) {
        return breaks.filter(function (b) { return v >= b; }).length;
      }
      var label = data.labels[gid];
      data.regions.forEach(function (region) {
        var cell = cells[region];
        var value = measure === "share" ? cell[1] : cell[0];
        var text = (data.region_labels ? data.region_labels[region] : region) + ": " + label + " " + share(cell[1]) + "% (" +
          T.of(fmt(cell[0]), fmt(cell[2])) + ") — " + ds.kind_label +
          T.openProfile;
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
      caption.textContent = (isMini ? T.where(label) + " — " : label + ", ") +
        (measure === "share" ? T.shareM : T.countM) + ", " + ds.kind_label;
      var status = document.getElementById(uid + "-status");
      if (status) status.textContent = caption.textContent;
      var classLabels = measure === "share"
        ? ["<0.5%", "0.5–<2%", "2–<10%", "10–<50%", "≥50%"]
        : ["<1,000", "1,000–<10,000", "10,000–<100,000",
           "100,000–<1,000,000", "≥1,000,000"];
      if (LANG !== "en") classLabels = classLabels.map(function (t) {
        return t.replace(/,/g, " ").replace(".", ","); });
      var classCounts = [0, 0, 0, 0, 0];
      values.forEach(function (v) { classCounts[cls(v)] += 1; });
      var items = "";
      for (var i = 0; i < 5; i++) {
        items += "<li><span class=\"swatch\" style=\"background:" +
          PALETTE[i] + "\"></span>" + classLabels[i] +
          " (n=" + classCounts[i] + ")</li>";
      }
      items += "<li class=\"legend-aral\"><span class=\"swatch " +
        "aral-water-swatch\"></span>" + T.aralWater + "</li>" +
        "<li class=\"legend-aral\"><span class=\"swatch " +
        "aral-bed-swatch\"></span>" + T.aralBed + "</li>";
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
              (data.region_slugs ? data.region_slugs[region] : slug(region)) + "/\">" + (data.region_labels ? data.region_labels[region] : region) + "</a> — " +
              (measure === "share"
                ? share(cell[1]) + "% (" + fmt(cell[0]) + ")"
                : fmt(cell[0]) + " (" + share(cell[1]) + "%)") +
              "</li>";
          }).join("") + "</ol>";
        sourceBox.innerHTML = "<p class=\"source\">" +
          (SOURCES_I18N[LANG] || SOURCES)[dsKey] +
          " · <a href=\"" + prefix + "about/#sources\">" +
          (ABOUT[LANG] || ABOUT.en) + "</a></p>";
        return;
      }
      var rows = ranked.map(function (region) {
        var cell = cells[region];
        return "<tr><th scope=\"row\"><a href=\"" + prefix + "regions/" +
          (data.region_slugs ? data.region_slugs[region] : slug(region)) + "/\">" + (data.region_labels ? data.region_labels[region] : region) + "</a></th>" +
          "<td class=\"num\">" + share(cell[1]) + "</td>" +
          "<td class=\"num\">" + fmt(cell[0]) + "</td>" +
          "<td class=\"num\">" + fmt(cell[2]) + "</td></tr>";
      }).join("");
      tableBox.innerHTML =
        "<div class=\"table-scroll\" tabindex=\"0\" role=\"region\" " +
        "aria-label=\"" + T.scrollTable + label + T.byUnit +
        ds.kind_label + "\"><table><caption>" + label + T.byUnit +
        ds.kind_label + T.rankedBy +
        (measure === "share" ? T.rankShare : T.rankCount) +
        "</caption><thead><tr><th scope=\"col\">" + T.unit + "</th>" +
        "<th scope=\"col\" class=\"num\">" + T.shareH + "</th>" +
        "<th scope=\"col\" class=\"num\">" + T.countH + "</th>" +
        "<th scope=\"col\" class=\"num\">" + T.denomH + "</th>" +
        "</tr></thead><tbody>" + rows + "</tbody></table></div>";
      sourceBox.innerHTML = "<p class=\"source\">" +
          (SOURCES_I18N[LANG] || SOURCES)[dsKey] +
          " · <a href=\"" + prefix + "about/#sources\">" +
          (ABOUT[LANG] || ABOUT.en) + "</a></p>";
    }

    function showTooltip(link, x, y) {
      var region = link.getAttribute("data-region");
      if (!current[region]) return;
      tooltip.textContent = current[region].replace(T.openProfile, "");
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

    function writeUrl() {
      try {
        var params = new URLSearchParams(location.search);
        if (dsSel) params.set("dataset", dsSel.value);
        if (grpSel) params.set("group", grpSel.value);
        if (measSel) params.set("measure", measSel.value);
        history.replaceState(null, "",
          location.pathname + "?" + params.toString() +
          location.hash);
      } catch (e) { /* file:// or stub: sharing is optional */ }
    }
    try {
      var q = new URLSearchParams(location.search);
      if (dsSel && data.datasets[q.get("dataset")])
        dsSel.value = q.get("dataset");
      if (grpSel && data.labels[q.get("group")])
        grpSel.value = q.get("group");
      if (measSel && (q.get("measure") === "share" ||
                      q.get("measure") === "count"))
        measSel.value = q.get("measure");
    } catch (e) { /* no query string available */ }
    [dsSel, grpSel, measSel].filter(Boolean).forEach(function (sel) {
      sel.addEventListener("change", function () {
        syncGroupOptions();
        render();
        writeUrl();
      });
    });
    syncGroupOptions();
    render();
  });
})();
