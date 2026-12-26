// EthnoAtlas UZ — static site search (progressive enhancement).
// Index (assets/search-index.json) is lazy-loaded on first focus or
// input. Queries match regions, communities, 1939 districts, pages
// and census years across old/new Uzbek spellings, Russian labels
// and transliterations (normalisation folds diacritics and common
// digraphs). Keyboard: arrows move, Enter opens, Escape closes.
(function () {
  "use strict";
  var box = document.querySelector("[data-site-search]");
  if (!box) return;
  var input = box.querySelector("input");
  var results = box.querySelector(".search-results");
  var LANG = (document.documentElement.lang || "en").split("-")[0];
  var STR = {
    en: {page: "Pages", region: "Regions", community: "Communities",
      district1939: "1939 districts and cities", census: "Census years",
      none: "No matches. Try a region, group, district or year."},
    uz: {page: "Sahifalar", region: "Hududlar", community: "Jamoalar",
      district1939: "1939-yil tuman va şaharlari",
      census: "Aholi röyxati yillari",
      none: "Heç narsa topilmadi. Hudud, guruh, tuman yoki yil yozing."},
    ru: {page: "Страницы", region: "Регионы",
      community: "Сообщества",
      district1939: "Районы и города 1939 года",
      census: "Годы переписей",
      none: "Ничего не найдено. Попробуйте регион, группу, район или год."},
    kaa: {page: "Betler", region: "Aymaqlar", community: "Jámiyetler",
      district1939: "1939-jıl rayonları hám qalaları",
      census: "Xalıq sanawı jılları",
      none: "Hesh nárse tabılmadı. Aymaq, topar, rayon yamasa jıl jazıń."}
  };
  var T = STR[LANG] || STR.en;
  var script = document.currentScript;
  var root = "";
  if (script && script.getAttribute("src")) {
    root = script.getAttribute("src")
      .replace(/assets\/js\/search\.js.*$/, "");
  }
  var langPrefix = LANG === "en" ? "" : LANG + "/";
  var entries = null, loading = false, active = -1, flat = [];

  var CYR = {а:"a",б:"b",в:"v",г:"g",д:"d",е:"e",ё:"e",ж:"j",з:"z",
    и:"i",й:"y",к:"k",л:"l",м:"m",н:"n",о:"o",п:"p",р:"r",с:"s",
    т:"t",у:"u",ф:"f",х:"x",ц:"s",ч:"c",ш:"s",щ:"s",ъ:"",ы:"i",
    ь:"",э:"e",ю:"u",я:"a",қ:"q",ғ:"g",ҳ:"h",ў:"o"};
  function norm(s) {
    s = String(s || "").toLowerCase()
      .replace(/[а-яёқғҳў]/g, function (c) { return CYR[c] || c; })
      .normalize("NFD").replace(/[̀-ͯ]/g, "")
      .replace(/['‘’`ʼ]/g, "")
      .replace(/sh/g, "s").replace(/ch/g, "c").replace(/zh/g, "j")
      .replace(/kh/g, "x").replace(/ts/g, "s").replace(/yu/g, "u")
      .replace(/ya/g, "a").replace(/[^a-z0-9]+/g, " ").trim();
    return s;
  }
  function load() {
    if (entries || loading) return;
    loading = true;
    fetch(root + "assets/search-index.json")
      .then(function (r) { return r.json(); })
      .then(function (data) {
        entries = data.entries.map(function (e) {
          e._hay = norm([e.t.en, e.t.uz, e.t.ru, e.t.kaa]
            .concat(e.a || []).join(" "));
          return e;
        });
        if (input.value.trim()) run();
      })
      .catch(function () { loading = false; });
  }
  function run() {
    var q = norm(input.value);
    flat = []; active = -1;
    if (!q || !entries) { close(); return; }
    var terms = q.split(" ");
    var hits = entries.filter(function (e) {
      return terms.every(function (t) {
        return e._hay.indexOf(t) !== -1;
      });
    }).slice(0, 30);
    if (!hits.length) {
      results.innerHTML = "<p class=\"search-none\">" + T.none + "</p>";
      open(); return;
    }
    var order = ["region", "community", "district1939", "census",
                 "page"];
    var html = "";
    order.forEach(function (type) {
      var group = hits.filter(function (e) { return e.type === type; });
      if (!group.length) return;
      html += "<p class=\"search-group\">" + T[type] + "</p>";
      group.forEach(function (e) {
        var idx = flat.length; flat.push(e);
        html += "<a role=\"option\" id=\"search-opt-" + idx +
          "\" aria-selected=\"false\" href=\"" + root + langPrefix +
          e.url + "\">" + (e.t[LANG] || e.t.en) + "</a>";
      });
    });
    results.innerHTML = html;
    open();
  }
  function open() {
    results.hidden = false;
    input.setAttribute("aria-expanded", "true");
  }
  function close() {
    results.hidden = true;
    input.setAttribute("aria-expanded", "false");
    input.removeAttribute("aria-activedescendant");
    active = -1;
  }
  function setActive(i) {
    var opts = results.querySelectorAll("[role=option]");
    if (!opts.length) return;
    active = (i + opts.length) % opts.length;
    opts.forEach(function (o, j) {
      o.setAttribute("aria-selected", j === active ? "true" : "false");
      o.classList.toggle("is-active", j === active);
    });
    input.setAttribute("aria-activedescendant",
                       "search-opt-" + active);
    opts[active].scrollIntoView({block: "nearest"});
  }
  input.addEventListener("focus", load);
  input.addEventListener("input", function () { load(); run(); });
  input.addEventListener("keydown", function (e) {
    if (e.key === "ArrowDown") { e.preventDefault(); setActive(active + 1); }
    else if (e.key === "ArrowUp") { e.preventDefault(); setActive(active - 1); }
    else if (e.key === "Enter" && active >= 0 && flat[active]) {
      e.preventDefault();
      location.href = root + langPrefix + flat[active].url;
    } else if (e.key === "Escape") { close(); }
  });
  document.addEventListener("click", function (e) {
    if (!box.contains(e.target)) close();
  });
  // Exposed for the JS smoke test.
  window.__ethnoSearch = {norm: norm,
    setEntries: function (list) {
      entries = list.map(function (e) {
        e._hay = norm([e.t.en, e.t.uz, e.t.ru, e.t.kaa]
          .concat(e.a || []).join(" "));
        return e;
      });
    },
    run: run, results: function () { return flat; }};
})();
