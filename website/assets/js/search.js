// EthnoAtlas UZ — static site search (progressive enhancement).
// Index (assets/search-index.json) is lazy-loaded on first focus or
// input. Queries match regions, communities (including documented
// historical/alternative published labels), indicators, 1939
// districts, census years, publications and pages across old/new
// Uzbek spellings, Russian labels and transliterations
// (normalisation folds diacritics and common digraphs). Ranking is
// exact title/alias first, then title prefix, word prefix, title
// substring, alias substring; results are grouped by type.
// Keyboard: arrows move, Enter opens, Escape closes.
(function () {
  "use strict";
  var box = document.querySelector("[data-site-search]");
  if (!box) return;
  var input = box.querySelector("input");
  var results = box.querySelector(".search-results");
  var LANG = (document.documentElement.lang || "en").toLowerCase().replace("uz-latn", "uz");
  var STR = {
    en: {page: "Pages", region: "Regions", community: "Communities",
      indicator: "Indicators", publication: "Publications",
      district1939: "1939 districts and cities", census: "Census years",
      none: "No matches. Try a region, group, district or year."},
    uz: {page: "Sahifalar", region: "Hududlar", community: "Jamoalar",
      indicator: "Körsatkiçlar", publication: "Naşrlar",
      district1939: "1939-yil tuman va şaharlari",
      census: "Aholi röyxati yillari",
      none: "Heç narsa topilmadi. Hudud, guruh, tuman yoki yil yozing."},
    "uz-cyrl": {page: "Саҳифалар", region: "Ҳудудлар", community: "Жамоалар",
      indicator: "Кўрсаткичлар", publication: "Нашрлар",
      district1939: "1939-йил туман ва шаҳарлари",
      census: "Аҳоли рўйхати йиллари",
      none: "Ҳеч нарса топилмади. Ҳудуд, гуруҳ, туман ёки йил ёзинг."},
    ru: {page: "Страницы", region: "Регионы",
      community: "Сообщества", indicator: "Показатели",
      publication: "Публикации",
      district1939: "Районы и города 1939 года",
      census: "Годы переписей",
      none: "Ничего не найдено. Попробуйте регион, группу, район или год."},
    kaa: {page: "Betler", region: "Aymaqlar", community: "Jámiyetler",
      indicator: "Kórsetkishler", publication: "Basıp shıǵarılǵanlar",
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
      .replace(/ı/g, "i").replace(/['‘’`ʼ]/g, "")
      .replace(/sh/g, "s").replace(/ch/g, "c").replace(/zh/g, "j")
      .replace(/kh/g, "x").replace(/ts/g, "s").replace(/yu/g, "u")
      .replace(/ya/g, "a").replace(/[^a-z0-9]+/g, " ").trim();
    return s;
  }
  function prepare(e) {
    e._titles = [e.t.en, e.t.uz, e.t["uz-cyrl"], e.t.ru,
      e.t.kaa].map(norm);
    e._aliases = (e.a || []).map(norm);
    e._hay = e._titles.concat(e._aliases).join(" ");
    return e;
  }
  // Lower is better: 0 exact title/alias, 1 title prefix,
  // 2 word prefix in title, 3 title substring, 4 alias substring,
  // 5 multi-term match spread across fields.
  function score(e, q, terms) {
    var i, t;
    for (i = 0; i < e._titles.length; i++)
      if (e._titles[i] === q) return 0;
    for (i = 0; i < e._aliases.length; i++)
      if (e._aliases[i] === q) return 0;
    for (i = 0; i < e._titles.length; i++)
      if (e._titles[i].indexOf(q) === 0) return 1;
    for (i = 0; i < e._titles.length; i++) {
      t = e._titles[i].split(" ");
      for (var j = 0; j < t.length; j++)
        if (t[j].indexOf(q) === 0) return 2;
    }
    for (i = 0; i < e._titles.length; i++)
      if (e._titles[i].indexOf(q) !== -1) return 3;
    for (i = 0; i < e._aliases.length; i++)
      if (e._aliases[i].indexOf(q) !== -1) return 4;
    if (terms.every(function (t) {
          return e._hay.indexOf(t) !== -1 || termFuzzy(e, t);
        })) return 6;
    return terms.length > 1 ? 5 : 9;
  }

  // Typo tolerance (3.0 P11): bounded Damerau-Levenshtein
  // (adjacent transposition costs 1). Threshold by term length:
  // 1 edit for 4-6 letters, 2 for 7+; short terms and numbers
  // (years) stay exact/substring only, so 1939 never fuzzy-matches
  // 1926. Fuzzy hits rank after every exact/substring hit.
  function editDistance(a, b, cap) {
    if (Math.abs(a.length - b.length) > cap) return cap + 1;
    var prev2 = null, prev = [], cur = [], i, j;
    for (j = 0; j <= b.length; j++) prev[j] = j;
    for (i = 1; i <= a.length; i++) {
      cur[0] = i;
      var best = cur[0];
      for (j = 1; j <= b.length; j++) {
        var cost = a[i - 1] === b[j - 1] ? 0 : 1;
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1,
                          prev[j - 1] + cost);
        if (prev2 && i > 1 && j > 1 &&
            a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1])
          cur[j] = Math.min(cur[j], prev2[j - 2] + 1);
        if (cur[j] < best) best = cur[j];
      }
      if (best > cap) return cap + 1;
      prev2 = prev; prev = cur; cur = [];
    }
    return prev[b.length];
  }
  function fuzzyCap(term) {
    if (/^[0-9]+$/.test(term) || term.length < 4) return 0;
    return term.length >= 7 ? 2 : 1;
  }
  function termFuzzy(e, term) {
    var cap = fuzzyCap(term);
    if (!cap) return false;
    var words = e._hay.split(" ");
    for (var i = 0; i < words.length; i++)
      if (editDistance(term, words[i], cap) <= cap) return true;
    return false;
  }
  function load() {
    if (entries || loading) return;
    loading = true;
    fetch(root + "assets/search-index.json")
      .then(function (r) { return r.json(); })
      .then(function (data) {
        entries = data.entries.map(prepare);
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
        return e._hay.indexOf(t) !== -1 || termFuzzy(e, t);
      });
    }).map(function (e) { return {e: e, s: score(e, q, terms)}; })
      .sort(function (a, b) {
        return a.s - b.s ||
          (a.e.t[LANG] || a.e.t.en)
            .localeCompare(b.e.t[LANG] || b.e.t.en);
      }).slice(0, 30).map(function (x) { return x.e; });
    if (!hits.length) {
      results.innerHTML = "<p class=\"search-none\">" + T.none + "</p>";
      open(); return;
    }
    var order = ["region", "community", "indicator",
                 "district1939", "census", "publication", "page"];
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
  window.__ethnoSearch = {norm: norm, score: score,
    editDistance: editDistance, termFuzzy: termFuzzy,
    setEntries: function (list) { entries = list.map(prepare); },
    run: run, results: function () { return flat; }};
})();
