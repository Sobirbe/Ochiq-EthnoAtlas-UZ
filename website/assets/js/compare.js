// EthnoAtlas UZ — compare two regions (progressive enhancement).
// Side-by-side composition within ONE dataset at a time; the 2026
// census and 2021 estimate are never compared as change. Default
// pair is server-rendered; this file re-renders on control changes
// from the embedded published aggregates.
(function () {
  "use strict";
  var dataEl = document.getElementById("compare-data");
  if (!dataEl) return;
  var data = JSON.parse(dataEl.textContent);
  var selA = document.getElementById("compare-a");
  var selB = document.getElementById("compare-b");
  var selDs = document.getElementById("compare-dataset");
  var box = document.getElementById("compare-table");
  var sourceBox = document.getElementById("compare-source");
  var LANG = (document.documentElement.lang || "en").split("-")[0];
  var STR = {
    en: {group: "Ethnic group (as published)", diff: "Difference (pp)",
      count: "count", nsp: "not separately published",
      compared: " compared with ", scroll: "Scrollable table: ",
      source: {nsc2026: "Source: NSC Census 2026 (final)",
        egov2021: "Source: data.egov.uz 2021 administrative estimate (not a census)"},
      denom: "Denominator", about: "About"},
    uz: {group: "Etnik guruh (eʼlon qilinganidek)",
      diff: "Farq (foiz bandi)", count: "son",
      nsp: "alohida eʼlon qilinmagan", compared: " va ",
      scroll: "Aylantiriladigan jadval: ",
      source: {nsc2026: "Manba: Davlat statistika qömitasi, 2026-yilgi aholi röyxati (yakuniy)",
        egov2021: "Manba: data.egov.uz, 2021-yilgi maʼmuriy baho (aholi röyxati emas)"},
      denom: "Maxraj", about: "Loyiha haqida"},
    ru: {group: "Этническая группа (как опубликовано)",
      diff: "Разница (п.п.)", count: "численность",
      nsp: "отдельно не опубликовано", compared: " и ",
      scroll: "Прокручиваемая таблица: ",
      source: {nsc2026: "Источник: Госкомстат, перепись населения 2026 года (окончательные итоги)",
        egov2021: "Источник: data.egov.uz, административная оценка 2021 года (не перепись)"},
      denom: "Знаменатель", about: "О проекте"},
    kaa: {group: "Etnikalıq topar (járiyalanǵanınday)",
      diff: "Ayırmashılıq (procent punkti)", count: "san",
      nsp: "ayrım járiyalanbaǵan", compared: " hám ",
      scroll: "Aylantırılatuǵın keste: ",
      source: {nsc2026: "Derek: Mámleketlik statistika komiteti, 2026-jılǵı xalıq sanawı (juwmaqlawshı)",
        egov2021: "Derek: data.egov.uz, 2021-jılǵı administrativ bahalaw (xalıq sanawı emes)"},
      denom: "Bóliwshi", about: "Joybar haqqında"}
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
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  }
  function render() {
    var a = selA.value, b = selB.value, key = selDs.value;
    var ds = data.datasets[key];
    var la = data.region_labels[a], lb = data.region_labels[b];
    var rows = Object.keys(data.labels).map(function (gid) {
      var va = ds.groups[gid] && ds.groups[gid][a];
      var vb = ds.groups[gid] && ds.groups[gid][b];
      function cell(v, i) {
        return v ? (i === 1 ? share(v[1]) : fmt(v[0]))
                 : "<span class=\"missing\">" + T.nsp + "</span>";
      }
      var diff = (va && vb)
        ? (va[1] - vb[1] >= 0 ? "+" : "") +
          (LANG === "en" ? (va[1] - vb[1]).toFixed(2)
                         : (va[1] - vb[1]).toFixed(2).replace(".", ","))
        : "<span class=\"missing\">" + T.nsp + "</span>";
      return "<tr><th scope=\"row\">" + esc(data.labels[gid]) +
        "</th><td class=\"num\">" + cell(va, 1) +
        "</td><td class=\"num\">" + cell(vb, 1) +
        "</td><td class=\"num\">" + diff +
        "</td><td class=\"num\">" + cell(va, 0) +
        "</td><td class=\"num\">" + cell(vb, 0) + "</td></tr>";
    }).join("");
    var caption = la + T.compared + lb + ", " + ds.kind_label;
    box.innerHTML =
      "<div class=\"table-scroll\" tabindex=\"0\" role=\"region\" " +
      "aria-label=\"" + T.scroll + esc(caption) + "\"><table>" +
      "<caption>" + esc(caption) + "</caption><thead><tr>" +
      "<th scope=\"col\">" + T.group + "</th>" +
      "<th scope=\"col\" class=\"num\">" + esc(la) + " (%)</th>" +
      "<th scope=\"col\" class=\"num\">" + esc(lb) + " (%)</th>" +
      "<th scope=\"col\" class=\"num\">" + T.diff + "</th>" +
      "<th scope=\"col\" class=\"num\">" + esc(la) + " " + T.count +
      "</th><th scope=\"col\" class=\"num\">" + esc(lb) + " " +
      T.count + "</th></tr></thead><tbody>" + rows +
      "</tbody></table></div>";
    sourceBox.innerHTML = "<p class=\"source\">" + T.source[key] +
      " · " + T.denom + ": " + DENOM[key] + " · " + REFDATE[key] +
      " · <a href=\"../about/#sources\">" + T.about + "</a></p>";
  }
  [selA, selB, selDs].forEach(function (sel) {
    sel.addEventListener("change", render);
  });
  render();
})();
