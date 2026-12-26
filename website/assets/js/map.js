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
      adaptiveNote: "Adaptive breaks for this group — colours are not comparable across groups or datasets; choose Fixed to compare.", fixedNote: "Fixed breaks — colours are comparable across groups and datasets.", shareRegion: "Share of each region's population", countRegion: "Count in each region", nationalTotal: "National total", of: function (a, b) { return a + " of " + b; }},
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
      adaptiveNote: "Uşbu guruh uçun moslaşuvçan chegaralar — ranglar guruhlar va maʼlumotlar töplamlari orasida taqqoslanmaydi; taqqoslaş uçun Belgilangan rejimini tanlang.", fixedNote: "Belgilangan chegaralar — ranglar guruhlar va maʼlumotlar töplamlari orasida taqqoslanadi.", shareRegion: "Har bir hudud aholisidagi uluş", countRegion: "Har bir hududdagi son", nationalTotal: "Mamlakat böyiça jami", of: function (a, b) { return b + " dan " + a; }},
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
      adaptiveNote: "Адаптивные границы для этой группы — цвета несопоставимы между группами и наборами данных; для сравнения выберите «Фиксированная».", fixedNote: "Фиксированные границы — цвета сопоставимы между группами и наборами данных.", shareRegion: "Доля в населении каждого региона", countRegion: "Численность в каждом регионе", nationalTotal: "Итого по стране", of: function (a, b) { return a + " из " + b; }},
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
      adaptiveNote: "Bul topar ushın beyimlesiwshi shegaralar — reńler toparlar hám maǵlıwmatlar toplamları arasında salıstırılmaydı; salıstırıw ushın Belgilengen rejimin tańlań.", fixedNote: "Belgilengen shegaralar — reńler toparlar hám maǵlıwmatlar toplamları arasında salıstırıladı.", shareRegion: "Hár bir aymaq xalqındaǵı úles", countRegion: "Hár bir aymaqtaǵı san", nationalTotal: "Mámleket boyınsha jámi", of: function (a, b) { return b + " den " + a; }}
  };
  var T = STR[LANG] || STR.en;
  // Short in-place label only (dataset, denominator, reference
  // date); full source/licence/attribution in About (#sources),
  // linked from every page footer.
  var SOURCES = {
    nsc2026: "Source: NSC Census 2026 (final) · Share of each region's population · National total: " +
      "39,047,321 · 15 January 2026",
    egov2021: "Source: data.egov.uz 2021 administrative estimate " +
      "(not a census) · Share of each region's population · National total: 34,558,891 · " +
      "1 January 2021 (inferred; see notes)"
  };
  var SOURCES_I18N = {
    uz: {
      nsc2026: "Manba: Davlat statistika qömitasi, 2026-yilgi aholi röyxati (yakuniy) · Har bir hudud aholisidagi uluş · Mamlakat böyiça jami: 39 047 321 · 2026-yil 15-yanvar",
      egov2021: "Manba: data.egov.uz, 2021-yilgi maʼmuriy baho (aholi röyxati emas) · Har bir hudud aholisidagi uluş · Mamlakat böyiça jami: 34 558 891 · 2021-yil 1-yanvar (taxmin qilingan; izohlarni qarang)"},
    ru: {
      nsc2026: "Источник: Госкомстат, перепись населения 2026 года (окончательные итоги) · Доля в населении каждого региона · Итого по стране: 39 047 321 · 15 января 2026 года",
      egov2021: "Источник: data.egov.uz, административная оценка 2021 года (не перепись) · Доля в населении каждого региона · Итого по стране: 34 558 891 · 1 января 2021 года (выведено; см. примечания)"},
    kaa: {
      nsc2026: "Derek: Mámleketlik statistika komiteti, 2026-jılǵı xalıq sanawı (juwmaqlawshı) · Hár bir aymaq xalqındaǵı úles · Mámleket boyınsha jámi: 39 047 321 · 2026-jıl 15-yanvar",
      egov2021: "Derek: data.egov.uz, 2021-jılǵı administrativ bahalaw (xalıq sanawı emes) · Hár bir aymaq xalqındaǵı úles · Mámleket boyınsha jámi: 34 558 891 · 2021-jıl 1-yanvar (boljanǵan; eskertpelerdi qarań)"}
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
    var classSel = document.getElementById(uid + "-classification");
    var classNote = document.getElementById(uid + "-class-note");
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


    function sourceHtml(dsKey, measure, prefix) {
      var base = (SOURCES_I18N[LANG] || SOURCES)[dsKey];
      if (measure === "count") {
        base = base.replace(T.shareRegion, T.countRegion);
      }
      return "<p class=\"source\">" + base +
        " · <a href=\"" + prefix + "about/#sources\">" +
        (ABOUT[LANG] || ABOUT.en) + "</a></p>";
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
      var mode = classSel ? classSel.value : "adaptive";
      var breaks;
      if (mode === "fixed") {
        breaks = measure === "share" ? [0.5, 2, 10, 50]
          : [1000, 10000, 100000, 1000000];
      } else {
        // Adaptive: Fisher-Jenks optimal 5-class breaks for
        // this selection (log scale for counts). Colours are
        // not comparable across selections in this mode.
        var vals = values.map(function (v) {
          return measure === "count" ? Math.log(Math.max(v, 1)) : v;
        }).sort(function (a, b) { return a - b; });
        var n = vals.length;
        var uniq = vals.filter(function (v, i) {
          return i === 0 || v !== vals[i - 1]; }).length;
        var k = Math.min(5, uniq);
        if (k < 2) {
          breaks = [values[0], values[0], values[0], values[0]];
        } else {
          var cost = function (i, j) {
            var m = 0, c = 0;
            for (var t = i; t <= j; t++) m += vals[t];
            m /= (j - i + 1);
            for (var t2 = i; t2 <= j; t2++)
              c += (vals[t2] - m) * (vals[t2] - m);
            return c;
          };
          var dp = [], cut = [];
          for (var a = 0; a <= k; a++) {
            dp.push(new Array(n).fill(Infinity));
            cut.push(new Array(n).fill(0));
          }
          for (var j = 0; j < n; j++) dp[1][j] = cost(0, j);
          for (var kk = 2; kk <= k; kk++)
            for (var j2 = kk - 1; j2 < n; j2++)
              for (var i = kk - 2; i < j2; i++) {
                var v = dp[kk - 1][i] + cost(i + 1, j2);
                if (v < dp[kk][j2]) { dp[kk][j2] = v; cut[kk][j2] = i; }
              }
          breaks = [];
          var jj = n - 1;
          for (var kk2 = k; kk2 > 1; kk2--) {
            var ii = cut[kk2][jj];
            breaks.push((vals[ii] + vals[ii + 1]) / 2);
            jj = ii;
          }
          breaks.sort(function (a, b) { return a - b; });
          while (breaks.length < 4) breaks.push(breaks[breaks.length - 1]);
          if (measure === "count")
            breaks = breaks.map(function (b) {
              return Math.round(Math.exp(b)); });
        }
      }
      if (classNote) classNote.textContent =
        mode === "fixed" ? T.fixedNote : T.adaptiveNote;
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
      var classLabels;
      if (mode === "fixed") {
        classLabels = measure === "share"
          ? ["<0.5%", "0.5–<2%", "2–<10%", "10–<50%", "≥50%"]
          : ["<1,000", "1,000–<10,000", "10,000–<100,000",
             "100,000–<1,000,000", "≥1,000,000"];
      } else {
        var edges = [Math.min.apply(null, values)].concat(breaks,
          [Math.max.apply(null, values)]);
        var bl = function (v) {
          return measure === "share"
            ? share(v) + "%" : fmt(Math.round(v)); };
        classLabels = [0, 1, 2, 3, 4].map(function (i) {
          return bl(edges[i]) + "–" + (i === 4 ? "≤" : "<") +
            bl(edges[i + 1]); });
      }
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
        sourceBox.innerHTML = sourceHtml(dsKey, measure, prefix);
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
      sourceBox.innerHTML = sourceHtml(dsKey, measure, prefix);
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
        if (classSel) params.set("classification", classSel.value);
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
      if (classSel && (q.get("classification") === "adaptive" ||
                       q.get("classification") === "fixed"))
        classSel.value = q.get("classification");
    } catch (e) { /* no query string available */ }
    [dsSel, grpSel, measSel, classSel].filter(Boolean).forEach(function (sel) {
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
