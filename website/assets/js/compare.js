// EthnoAtlas UZ — comparison workspace (Phase 2.6, progressive
// enhancement). Two to four regions within ONE dataset at a time:
// a single dataset selector governs every panel, so the 2026
// census and 2021 administrative estimate are never compared as
// change, and groups truncated in 2026 read "not separately
// published", never zero. Urban/sex are national-only in the
// published tables and shown as national context. Default pair
// is server-rendered; this file re-renders from embedded data.
(function () {
  "use strict";
  var dataEl = document.getElementById("compare-data");
  if (!dataEl) return;
  var data = JSON.parse(dataEl.textContent);
  var selDs = document.getElementById("compare-dataset");
  var sels = [1, 2, 3, 4].map(function (i) {
    return document.getElementById("compare-r" + i); });
  var summary = document.getElementById("compare-summary");
  var chartBox = document.getElementById("compare-chart");
  var caption = document.getElementById("compare-caption");
  var box = document.getElementById("compare-table");
  var indBox = document.getElementById("compare-indicators");
  var suBox = document.getElementById("compare-sexurban");
  var sourceBox = document.getElementById("compare-source");
  var message = document.getElementById("compare-message");
  var LANG = (document.documentElement.lang || "en").toLowerCase().replace("uz-latn", "uz");
  var SEQ = ["#102A43", "#006D77", "#159E9C", "#8A5A24"];
  var STR = {
    en: {group: "Ethnic group (as published)", count: "count",
      nsp: "not separately published", scroll: "Scrollable table: ",
      source: {nsc2026: "Source: NSC Census 2026 (final)",
        egov2021: "Source: data.egov.uz 2021 administrative estimate (not a census)"},
      denom: "Denominator", about: "About",
      population: "Population", largest: "Largest published group",
      categories: "categories", indicator: "Indicator",
      fractionalisation: "Fractionalisation F",
      shannon: "Shannon diversity H",
      effective: "Effective number of groups",
      lq: "Location quotient", aggregated: "Other ethnic groups (aggregated)",
      caption: "Ethnic composition of the compared regions",
      indCaption: "Diversity and location quotients for the compared regions",
      lqNote: "LQ above 1 means the group is more concentrated in the region than nationally.",
      duplicate: "Each region can appear only once; duplicates were removed. Choose two to four different regions in one dataset — datasets are never mixed.",
      suCaption: "Sex ratio and urban share by ethnic group, 2026 census (final results), national only — no regional split is published, so these are not regional values",
      womenPer100: "Women per 100 men", urbanShare: "Urban share of group (%)",
      suNA: "The 2021 administrative estimate file has no urban/rural or sex split; national 2026 values are shown when the 2026 census is selected."},
    uz: {group: "Etnik guruh (eʼlon qilinganidek)", count: "son",
      nsp: "alohida eʼlon qilinmagan", scroll: "Aylantiriladigan jadval: ",
      source: {nsc2026: "Manba: Davlat statistika qömitasi, 2026-yilgi aholi röyxati (yakuniy)",
        egov2021: "Manba: data.egov.uz, 2021-yilgi maʼmuriy baho (aholi röyxati emas)"},
      denom: "Maxraj", about: "Loyiha haqida",
      population: "Aholi", largest: "Eng katta eʼlon qilingan guruh",
      categories: "kategoriya", indicator: "Körsatkiç",
      fractionalisation: "Fraksionallaşuv F",
      shannon: "Şennon xilma-xilligi H",
      effective: "Guruhlarning effektiv soni",
      lq: "Joylaşuv kvotsienti", aggregated: "Boşqa etnik guruhlar (jami)",
      caption: "Taqqoslanayotgan hududlarning etnik tarkibi",
      indCaption: "Taqqoslanayotgan hududlar uçun xilma-xillik va joylaşuv kvotsientlari",
      lqNote: "LQ 1 dan yuqori bölsa, guruh hududda mamlakatga nisbatan köproq jamlangan.",
      duplicate: "Har bir hudud faqat bir marta qatnasişi mumkin; takrorlar olib taşlandi. Bitta maʼlumotlar töplamida ikkitadan törtgacha turli hududni tanlang — töplamlar heç qaçan aralaştirilmaydi.",
      suCaption: "Etnik guruhlar böyiça jins nisbati va şahar uluşi, 2026-yilgi aholi röyxati (yakuniy), faqat milliy — hududiy bölinma eʼlon qilinmagan, shuning uçun bular hududiy qiymatlar emas",
      womenPer100: "100 erkakka ayollar", urbanShare: "Guruhning şahar uluşi (%)",
      suNA: "2021-yilgi maʼmuriy baho faylida şahar/qişloq yoki jins bölinmasi yöq; 2026-yilgi aholi röyxati tanlanganda milliy 2026 qiymatlari körsatiladi."},
    "uz-cyrl": {group: "Этник гуруҳ (эълон қилинганидек)", count: "сон",
      nsp: "алоҳида эълон қилинмаган", scroll: "Айлантириладиган жадвал: ",
      source: {nsc2026: "Манба: Давлат статистика қўмитаси, 2026-йилги аҳоли рўйхати (якуний)",
        egov2021: "Манба: data.egov.uz, 2021-йилги маъмурий баҳо (аҳоли рўйхати эмас)"},
      denom: "Махраж", about: "Лойиҳа ҳақида",
      population: "Аҳоли", largest: "Энг катта эълон қилинган гуруҳ",
      categories: "категория", indicator: "Кўрсаткич",
      fractionalisation: "Фраксионаллашув Ф",
      shannon: "Шеннон хилма-хиллиги Ҳ",
      effective: "Гуруҳларнинг эффектив сони",
      lq: "Жойлашув квоциэнти", aggregated: "Бошқа этник гуруҳлар (жами)",
      caption: "Таққосланаётган ҳудудларнинг этник таркиби",
      indCaption: "Таққосланаётган ҳудудлар учун хилма-хиллик ва жойлашув квоциэнтлари",
      lqNote: "LQ 1 дан юқори бўлса, гуруҳ ҳудудда мамлакатга нисбатан кўпроқ жамланган.",
      duplicate: "Ҳар бир ҳудуд фақат бир марта қатнасиши мумкин; такрорлар олиб ташланди. Битта маълумотлар тўпламида иккитадан тўртгача турли ҳудудни танланг — тўпламлар ҳеч қачан аралаштирилмайди.",
      suCaption: "Этник гуруҳлар бўйича жинс нисбати ва шаҳар улуши, 2026-йилги аҳоли рўйхати (якуний), фақат миллий — ҳудудий бўлинма эълон қилинмаган, шунинг учун булар ҳудудий қийматлар эмас",
      womenPer100: "100 эркакка аёллар", urbanShare: "Гуруҳнинг шаҳар улуши (%)",
      suNA: "2021-йилги маъмурий баҳо файлида шаҳар/қишлоқ ёки жинс бўлинмаси йўқ; 2026-йилги аҳоли рўйхати танланганда миллий 2026 қийматлари кўрсатилади."},
    ru: {group: "Этническая группа (как опубликовано)",
      count: "численность", nsp: "отдельно не опубликовано",
      scroll: "Прокручиваемая таблица: ",
      source: {nsc2026: "Источник: Госкомстат, перепись населения 2026 года (окончательные итоги)",
        egov2021: "Источник: data.egov.uz, административная оценка 2021 года (не перепись)"},
      denom: "Знаменатель", about: "О проекте",
      population: "Население", largest: "Крупнейшая опубликованная группа",
      categories: "категорий", indicator: "Показатель",
      fractionalisation: "Фракционализация F",
      shannon: "Разнообразие Шеннона H",
      effective: "Эффективное число групп",
      lq: "Коэффициент локализации",
      aggregated: "Другие этнические группы (агрегировано)",
      caption: "Этнический состав сравниваемых регионов",
      indCaption: "Разнообразие и коэффициенты локализации для сравниваемых регионов",
      lqNote: "LQ выше 1 означает, что группа сконцентрирована в регионе сильнее, чем по стране.",
      duplicate: "Каждый регион может встречаться только один раз; дубли удалены. Выберите от двух до четырёх разных регионов в одном наборе данных — наборы никогда не смешиваются.",
      suCaption: "Соотношение полов и доля городского населения по этническим группам, перепись 2026 года (окончательные итоги), только по стране — региональное деление не опубликовано, поэтому это не региональные значения",
      womenPer100: "Женщин на 100 мужчин",
      urbanShare: "Доля городского населения группы (%)",
      suNA: "В файле административной оценки 2021 года нет деления по городу/полу; национальные значения 2026 года показаны при выборе переписи 2026 года."},
    kaa: {group: "Etnikalıq topar (járiyalanǵanınday)", count: "san",
      nsp: "ayrım járiyalanbaǵan", scroll: "Aylantırılatuǵın keste: ",
      source: {nsc2026: "Derek: Mámleketlik statistika komiteti, 2026-jılǵı xalıq sanawı (juwmaqlawshı)",
        egov2021: "Derek: data.egov.uz, 2021-jılǵı administrativ bahalaw (xalıq sanawı emes)"},
      denom: "Bóliwshi", about: "Joybar haqqında",
      population: "Xalıq", largest: "Eń úlken járiyalanǵan topar",
      categories: "kategoriya", indicator: "Kórsetkish",
      fractionalisation: "Frakcionallasıw F",
      shannon: "Shennon hár túrliligi H",
      effective: "Toparlardıń effektiv sanı",
      lq: "Jaylasıw kvocienti", aggregated: "Basqa etnikalıq toparlar (jámi)",
      caption: "Salıstırılıp atırǵan aymaqlardıń etnikalıq quramı",
      indCaption: "Salıstırılıp atırǵan aymaqlar ushın hár túrlilik hám jaylasıw kvocientleri",
      lqNote: "LQ 1 den joqarı bolsa, topar aymaqta mámleketke qaraǵanda kóbirek jıynalǵan.",
      duplicate: "Hár bir aymaq tek bir márte qatnasıwı múmkin; tákirarlar alıp taslandı. Bir maǵlıwmatlar toplamında ekiden tórtke shekem túrli aymaqtı tańlań — toplamlar hesh qashan aralastırılmaydı.",
      suCaption: "Etnikalıq toparlar boyınsha jınıs qatnası hám qala úlesi, 2026-jılǵı xalıq sanawı (juwmaqlawshı), tek milliy — aymaqlıq bólinme járiyalanbaǵan, sonlıqtan bular aymaqlıq mánisler emes",
      womenPer100: "100 erkekke hayallar",
      urbanShare: "Topardıń qala úlesi (%)",
      suNA: "2021-jılǵı administrativ bahalaw faylında qala/jınıs bólinmesi joq; 2026-jılǵı xalıq sanawı tańlanǵanda milliy 2026 mánisleri kórsetiledi."}
  };
  var T = STR[LANG] || STR.en;
  var DENOM = {nsc2026: "39,047,321", egov2021: "34,558,891"};
  var REFDATE = {nsc2026: "15 January 2026",
                 egov2021: "1 January 2021 (inferred; see notes)"};
  function fmt(n) {
    return LANG === "en" ? n.toLocaleString("en-US")
                         : n.toLocaleString("ru-RU");
  }
  function share(v) {
    var t = v >= 0.1 ? v.toFixed(2) : v.toFixed(3);
    return LANG === "en" ? t : t.replace(".", ",");
  }
  function dec(v, d) {
    var t = v.toFixed(d);
    return LANG === "en" ? t : t.replace(".", ",");
  }
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/"/g, "&quot;");
  }
  function label(r) { return data.region_labels[r] || r; }
  function slugOf(r) { return data.region_slugs[r]; }
  function groupLabel(gid) {
    return gid === "eth_other" ? T.aggregated : data.labels[gid];
  }
  function diversity(ds, region) {
    var shares = Object.keys(ds.groups).map(function (gid) {
      return ds.groups[gid][region][0] / ds.groups[gid][region][2];
    });
    var f = 1 - shares.reduce(function (a, x) { return a + x * x; }, 0);
    var h = -shares.reduce(function (a, x) {
      return x > 0 ? a + x * Math.log(x) : a; }, 0);
    return {f: f, h: h, eff: Math.exp(h), k: shares.length};
  }
  function selectedRegions() {
    var seen = {}, out = [], dup = false;
    sels.forEach(function (sel) {
      if (!sel || !sel.value) return;
      if (seen[sel.value]) { dup = true; return; }
      seen[sel.value] = 1; out.push(sel.value);
    });
    if (message) message.textContent = dup ? T.duplicate : "";
    return out;
  }
  function render() {
    var key = selDs.value, ds = data.datasets[key];
    var regions = selectedRegions();
    if (regions.length < 2) regions = data.regions.slice(0, 2);
    // summary cards
    summary.innerHTML = regions.map(function (r) {
      var ranked = Object.keys(ds.groups).map(function (gid) {
        return {gid: gid, count: ds.groups[gid][r][0],
                share: ds.groups[gid][r][1]};
      }).sort(function (a, b) { return b.count - a.count; });
      var d = diversity(ds, r);
      var denom = ds.groups[ranked[0].gid][r][2];
      return "<div class=\"card compare-card\"><h2><a href=\"../regions/" +
        slugOf(r) + "/\">" + esc(label(r)) + "</a></h2><p>" +
        T.population + ": " + fmt(denom) + "<br>" + T.largest + ": " +
        esc(groupLabel(ranked[0].gid)) + ", " + share(ranked[0].share) +
        "%<br>F: " + dec(d.f, 3) + " · H: " + dec(d.h, 3) + " · " +
        dec(d.eff, 2) + " (" + d.k + " " + T.categories + ")</p></div>";
    }).join("");
    // grouped bars (share %)
    var gids = Object.keys(ds.groups);
    var maxv = 0;
    regions.forEach(function (r) {
      gids.forEach(function (gid) {
        maxv = Math.max(maxv, ds.groups[gid][r][1]); });
    });
    var labelW = 170, barW = 400, barH = 13;
    var groupH = barH * regions.length + 12;
    var legendRows = Math.ceil(regions.length / 2);
    var height = groupH * gids.length + 12 + legendRows * 20;
    var svg = "<div class=\"chart-scroll\" tabindex=\"0\" role=\"region\" " +
      "aria-label=\"" + T.scroll + esc(T.caption) + "\">" +
      "<svg viewBox=\"0 0 720 " + height + "\" role=\"img\" " +
      "focusable=\"false\" aria-label=\"" + esc(T.caption) + ", " +
      esc(ds.kind_label) + "\">";
    regions.forEach(function (r, i) {
      var x = labelW + (i % 2) * 270;
      var y = 2 + Math.floor(i / 2) * 20;
      svg += "<rect x=\"" + x + "\" y=\"" + y + "\" width=\"14\" height=\"14\" " +
        "fill=\"" + SEQ[i] + "\"></rect><text x=\"" + (x + 19) +
        "\" y=\"" + (y + 12) + "\" font-size=\"13\" fill=\"currentColor\">" +
        esc(label(r)) + "</text>";
    });
    gids.forEach(function (gid, gi) {
      var y0 = 12 + legendRows * 20 + gi * groupH;
      svg += "<text x=\"" + (labelW - 8) + "\" y=\"" + (y0 + 14) +
        "\" text-anchor=\"end\" font-size=\"13\" font-weight=\"bold\" " +
        "fill=\"currentColor\">" + esc(data.labels[gid]) + "</text>";
      regions.forEach(function (r, i) {
        var v = ds.groups[gid][r][1];
        var w = Math.max(1.5, barW * v / maxv);
        var y = y0 + i * (barH + 2);
        svg += "<rect x=\"" + labelW + "\" y=\"" + y + "\" width=\"" +
          w.toFixed(1) + "\" height=\"" + barH + "\" fill=\"" + SEQ[i] +
          "\"></rect><text x=\"" + (labelW + w + 6).toFixed(1) +
          "\" y=\"" + (y + 11) + "\" font-size=\"12\" " +
          "fill=\"currentColor\">" + share(v) + "%</text>";
      });
    });
    chartBox.innerHTML = svg + "</svg></div>";
    if (caption) caption.textContent = T.caption + ", " + ds.kind_label;
    // composition table (all published groups; truncated = nsp)
    var rows = Object.keys(data.labels).map(function (gid) {
      function cell(r, idx) {
        var v = ds.groups[gid] && ds.groups[gid][r];
        return v ? (idx === 1 ? share(v[1]) : fmt(v[0]))
                 : "<span class=\"missing\">" + T.nsp + "</span>";
      }
      return "<tr data-group=\"" + gid + "\"><th scope=\"row\">" +
        esc(groupLabel(gid)) + "</th>" +
        regions.map(function (r) {
          return "<td class=\"num\">" + cell(r, 1) + "</td>"; }).join("") +
        regions.map(function (r) {
          return "<td class=\"num\">" + cell(r, 0) + "</td>"; }).join("") +
        "</tr>";
    }).join("");
    var cap = regions.map(label).join(" · ") + ", " + ds.kind_label;
    box.innerHTML =
      "<div class=\"table-scroll\" tabindex=\"0\" role=\"region\" " +
      "aria-label=\"" + T.scroll + esc(cap) + "\"><table>" +
      "<caption>" + esc(cap) + "</caption><thead><tr>" +
      "<th scope=\"col\">" + T.group + "</th>" +
      regions.map(function (r) {
        return "<th scope=\"col\" class=\"num\">" + esc(label(r)) +
          " (%)</th>"; }).join("") +
      regions.map(function (r) {
        return "<th scope=\"col\" class=\"num\">" + esc(label(r)) +
          " " + T.count + "</th>"; }).join("") +
      "</tr></thead><tbody>" + rows + "</tbody></table></div>";
    // diversity + LQ indicators
    function indRow(name, fn) {
      return "<tr><th scope=\"row\">" + esc(name) + "</th>" +
        regions.map(function (r) {
          return "<td class=\"num\">" + fn(r) + "</td>"; }).join("") +
        "</tr>";
    }
    var indRows = indRow(T.population, function (r) {
      return fmt(ds.groups[Object.keys(ds.groups)[0]][r][2]); }) +
      indRow(T.fractionalisation, function (r) {
        return dec(diversity(ds, r).f, 3); }) +
      indRow(T.shannon, function (r) {
        return dec(diversity(ds, r).h, 3); }) +
      indRow(T.effective, function (r) {
        return dec(diversity(ds, r).eff, 2); }) +
      gids.map(function (gid) {
        var nat = 100 * ds.national[gid] / ds.denominator;
        return indRow(T.lq + ", " + groupLabel(gid), function (r) {
          return dec(ds.groups[gid][r][1] / nat, 2); });
      }).join("");
    indBox.innerHTML =
      "<div class=\"table-scroll\" tabindex=\"0\" role=\"region\" " +
      "aria-label=\"" + T.scroll + esc(T.indCaption) + "\"><table>" +
      "<caption>" + esc(T.indCaption) + ", " + esc(ds.kind_label) +
      ". " + T.lqNote + "</caption><thead><tr><th scope=\"col\">" +
      T.indicator + "</th>" +
      regions.map(function (r) {
        return "<th scope=\"col\" class=\"num\">" + esc(label(r)) +
          "</th>"; }).join("") +
      "</tr></thead><tbody>" + indRows + "</tbody></table></div>";
    // urban / sex: national context only
    if (key === "nsc2026" && ds.sex_urban) {
      var suRows = Object.keys(ds.sex_urban).sort(function (a, b) {
        return ds.sex_urban[b][3] - ds.sex_urban[a][3];
      }).map(function (gid) {
        var v = ds.sex_urban[gid];
        return "<tr><th scope=\"row\">" + esc(groupLabel(gid)) +
          "</th><td class=\"num\">" + dec(100 * v[1] / v[0], 1) +
          "</td><td class=\"num\">" + share(100 * v[2] / v[3]) +
          "</td></tr>";
      }).join("");
      suBox.innerHTML =
        "<div class=\"table-scroll\" tabindex=\"0\" role=\"region\" " +
        "aria-label=\"" + T.scroll + esc(T.suCaption) + "\"><table>" +
        "<caption>" + esc(T.suCaption) + "</caption><thead><tr>" +
        "<th scope=\"col\">" + T.group + "</th>" +
        "<th scope=\"col\" class=\"num\">" + T.womenPer100 + "</th>" +
        "<th scope=\"col\" class=\"num\">" + T.urbanShare + "</th>" +
        "</tr></thead><tbody>" + suRows + "</tbody></table></div>";
    } else {
      suBox.innerHTML = "<p class=\"map-note\">" + T.suNA + "</p>";
    }
    sourceBox.innerHTML = "<p class=\"source\">" + T.source[key] +
      " · " + T.denom + ": " + DENOM[key] + " · " + REFDATE[key] +
      " · <a href=\"../about/#sources\">" + T.about + "</a></p>";
    try {
      var params = new URLSearchParams();
      params.set("dataset", key);
      params.set("regions", regions.map(slugOf).join(","));
      history.replaceState(null, "",
        location.pathname + "?" + params.toString() + location.hash);
    } catch (e) { /* sharing optional */ }
    return regions;
  }
  function downloadCsv() {
    var key = selDs.value, ds = data.datasets[key];
    var regions = selectedRegions();
    var lines = ["# EthnoAtlas UZ — region comparison export",
      "# Dataset: " + ds.kind_label + " · " + ds.reference_date,
      "# One dataset only; datasets are never mixed or compared as change",
      "# Full source and licence: About (#sources) on the site",
      "group," + regions.map(function (r) {
        return "\"" + r + " share_pct\",\"" + r + " count\"";
      }).join(",")];
    Object.keys(data.labels).forEach(function (gid) {
      var cells = regions.map(function (r) {
        var v = ds.groups[gid] && ds.groups[gid][r];
        return v ? v[1] + "," + v[0] : ","; // missing stays empty
      });
      lines.push(gid + "," + cells.join(","));
    });
    if (typeof URL === "undefined" || !URL.createObjectURL) return;
    var a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([lines.join("\n") + "\n"], {type: "text/csv"}));
    a.download = "ethnoatlas-compare.csv";
    document.body.appendChild(a);
    a.click();
    a.remove();
  }
  var dl = document.getElementById("compare-download");
  if (dl) dl.addEventListener("click", downloadCsv);
  // restore URL state
  try {
    var q = new URLSearchParams(location.search);
    if (data.datasets[q.get("dataset")]) selDs.value = q.get("dataset");
    if (q.get("regions")) {
      var wanted = q.get("regions").split(",").map(function (s) {
        return data.regions.filter(function (r) {
          return slugOf(r) === s; })[0];
      }).filter(Boolean).slice(0, 4);
      wanted.forEach(function (r, i) { if (sels[i]) sels[i].value = r; });
      for (var i = wanted.length; i < 4; i++)
        if (sels[i]) sels[i].value = i < 2 ? data.regions[i] : "";
    }
  } catch (e) { /* no query string */ }
  sels.concat([selDs]).filter(Boolean).forEach(function (sel) {
    sel.addEventListener("change", render);
  });
  render();
})();
