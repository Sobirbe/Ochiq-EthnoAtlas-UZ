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


  var SOURCES_I18N = {
    uz: {
      nsc2026: "<p class=\"source\"><strong>Manba:</strong> Özbekiston Respublikasi Milliy statistika qömitasi, 2026-yilgi aholi röyxati yakuniy natijalari, 2.1, 2.3, 2.4 va 2.10-jadvallar — <a href=\"https://www.stat.uz/\">www.stat.uz</a>. <strong>Litsenziya:</strong> <a href=\"https://creativecommons.org/licenses/by/4.0/\">CC BY 4.0</a>; Özbekiston Respublikasi Milliy statistika qömitasiga havola va www.stat.uz ga işora bilan qayta foydalaniş. <strong>Maʼlumotlar turi:</strong> 2026-yilgi aholi röyxati (yakuniy natijalar). <strong>Maxraj:</strong> 39 047 321. <strong>Hisob sanasi:</strong> 2026-yil 15-yanvar.</p>",
      egov2021: "<p class=\"source\"><strong>Manba:</strong> data.egov.uz oçiq maʼlumotlar portali, 2-001-1779-maʼlumotlar töplami (etnik tarkib böyiça doimiy aholi) — <a href=\"https://data.egov.uz/\">data.egov.uz</a>. <strong>Litsenziya:</strong> <a href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; havola va data.egov.uz ga işora bilan qayta foydalaniş, hosila işlar uçun xuddi şu şartlarda tarqatiş. <strong>Maʼlumotlar turi:</strong> 2021-yilgi maʼmuriy baho (aholi röyxati emas). <strong>Maxraj:</strong> 34 558 891. <strong>Hisob sanasi:</strong> 2021-yil 1-yanvar (taxminiy; izohlarga qarang).</p>"},
    ru: {
      nsc2026: "<p class=\"source\"><strong>Источник:</strong> Национальный комитет по статистике Республики Узбекистан, окончательные результаты переписи населения 2026 года, таблицы 2.1, 2.3, 2.4 и 2.10 — <a href=\"https://www.stat.uz/\">www.stat.uz</a>. <strong>Лицензия:</strong> <a href=\"https://creativecommons.org/licenses/by/4.0/\">CC BY 4.0</a>; повторное использование с указанием Национального комитета по статистике Республики Узбекистан и ссылкой на www.stat.uz. <strong>Тип данных:</strong> перепись 2026 года (окончательные результаты). <strong>Знаменатель:</strong> 39 047 321. <strong>Дата учёта:</strong> 15 января 2026 года.</p>",
      egov2021: "<p class=\"source\"><strong>Источник:</strong> портал открытых данных data.egov.uz, набор данных 2-001-1779 (постоянное население по этническому составу) — <a href=\"https://data.egov.uz/\">data.egov.uz</a>. <strong>Лицензия:</strong> <a href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; повторное использование с указанием источника и ссылкой на data.egov.uz, распространение производных работ на тех же условиях. <strong>Тип данных:</strong> административная оценка 2021 года (не перепись). <strong>Знаменатель:</strong> 34 558 891. <strong>Дата учёта:</strong> 1 января 2021 года (предположительно; см. примечания).</p>"},
    kaa: {
      nsc2026: "<p class=\"source\"><strong>Derek:</strong> Ózbekstan Respublikası Milliy statistika komiteti, 2026-jılǵı xalıq sanawınıń juwmaqlawshı nátiyjeleri, 2.1, 2.3, 2.4 hám 2.10-kesteler — <a href=\"https://www.stat.uz/\">www.stat.uz</a>. <strong>Licenziya:</strong> <a href=\"https://creativecommons.org/licenses/by/4.0/\">CC BY 4.0</a>; Ózbekstan Respublikası Milliy statistika komitetine silteme hám www.stat.uz ǵa kórsetiw menen qayta paydalanıw. <strong>Maǵlıwmatlar túri:</strong> 2026-jılǵı xalıq sanawı (juwmaqlawshı nátiyjeler). <strong>Bóliwshi:</strong> 39 047 321. <strong>Esap sánesi:</strong> 2026-jıl 15-yanvar.</p>",
      egov2021: "<p class=\"source\"><strong>Derek:</strong> data.egov.uz ashıq maǵlıwmatlar portalı, 2-001-1779-maǵlıwmatlar toplamı (etnikalıq quram boyınsha turaqlı xalıq) — <a href=\"https://data.egov.uz/\">data.egov.uz</a>. <strong>Licenziya:</strong> <a href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>; silteme hám data.egov.uz ǵa kórsetiw menen qayta paydalanıw, tuwındı jumıslar ushın sol shártlerde tarqatıw. <strong>Maǵlıwmatlar túri:</strong> 2021-jılǵı administrativ bahalaw (xalıq sanawı emes). <strong>Bóliwshi:</strong> 34 558 891. <strong>Esap sánesi:</strong> 2021-jıl 1-yanvar (shamalaw; eskertpelerge qarań).</p>"}
  };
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
        sourceBox.innerHTML = (SOURCES_I18N[LANG] || SOURCES)[dsKey];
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
      sourceBox.innerHTML = (SOURCES_I18N[LANG] || SOURCES)[dsKey];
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
