// EthnoAtlas UZ — census-year stepper (progressive enhancement).
// Stops are ONLY the published datasets (censuses 1926-1989, the
// 2021 administrative estimate as a distinct square stop, 2026
// census final). Stepping snaps between stops: nothing is
// interpolated and no values exist between censuses. Play advances
// one discrete stop at a time and is off by default; it is disabled
// when the visitor prefers reduced motion.
(function () {
  "use strict";
  var dataEl = document.getElementById("stepper-data");
  var range = document.getElementById("stepper-range");
  if (!dataEl || !range) return;
  var data = JSON.parse(dataEl.textContent);
  var stops = data.stops;
  var readout = document.getElementById("stepper-readout");
  var prev = document.getElementById("stepper-prev");
  var next = document.getElementById("stepper-next");
  var play = document.getElementById("stepper-play");
  var timer = null;


  var LANG = (document.documentElement.lang || "en").toLowerCase().replace("uz-latn", "uz");
  var STR = {
    en: {nsp: "not separately published", ref: "Reference date: ",
      terr: ". Territory: ", denom: ". Denominator: ",
      persons: " persons.", scroll: "Scrollable table: seven groups, ",
      caption: "Seven groups named in the 2026 census, ",
      group: "Ethnic group", shareH: "Share (%)",
      countH: "Count (persons)", play: "▶ Play", pause: "⏸ Pause",
      reduced: "Play is disabled because reduced motion is preferred; use Previous/Next or the slider."},
    uz: {nsp: "alohida eʼlon qilinmagan", ref: "Hisob sanasi: ",
      terr: ". Hudud: ", denom: ". Maxraj: ", persons: " kişi.",
      scroll: "Aylantiriladigan jadval: yetti guruh, ",
      caption: "2026-yilgi aholi röyxatida nomi keltirilgan yetti guruh, ",
      group: "Etnik guruh", shareH: "Uluş (%)", countH: "Son (kişi)",
      play: "▶ Ijro etiş", pause: "⏸ Töxtatiş",
      reduced: "Harakat kamaytirilişi afzal körilgani uçun ijro öçirilgan; Oldingi/Keyingi tugmalaridan yoki slayderdan foydalaning."},
    "uz-cyrl": {nsp: "алоҳида эълон қилинмаган", ref: "Ҳисоб санаси: ",
      terr: ". Ҳудуд: ", denom: ". Махраж: ", persons: " киши.",
      scroll: "Айлантириладиган жадвал: етти гуруҳ, ",
      caption: "2026-йилги аҳоли рўйхатида номи келтирилган етти гуруҳ, ",
      group: "Этник гуруҳ", shareH: "Улуш (%)", countH: "Сон (киши)",
      play: "▶ Ижро этиш", pause: "⏸ Тўхтатиш",
      reduced: "Ҳаракат камайтирилиши афзал кўрилгани учун ижро ўчирилган; Олдинги/Кейинги тугмаларидан ёки слайдердан фойдаланинг."},
    ru: {nsp: "отдельно не опубликовано", ref: "Дата учёта: ",
      terr: ". Территория: ", denom: ". Знаменатель: ",
      persons: " человек.", scroll: "Прокручиваемая таблица: семь групп, ",
      caption: "Семь групп, названных в переписи 2026 года, ",
      group: "Этническая группа", shareH: "Доля (%)",
      countH: "Численность (человек)", play: "▶ Воспроизвести",
      pause: "⏸ Пауза",
      reduced: "Воспроизведение отключено, поскольку предпочитается уменьшенное движение; используйте кнопки «Назад»/«Вперёд» или ползунок."},
    kaa: {nsp: "ayrım járiyalanbaǵan", ref: "Esap sánesi: ",
      terr: ". Aymaq: ", denom: ". Bóliwshi: ", persons: " adam.",
      scroll: "Aylantırılatuǵın keste: jeti topar, ",
      caption: "2026-jılǵı xalıq sanawında atı atalǵan jeti topar, ",
      group: "Etnikalıq topar", shareH: "Úles (%)",
      countH: "San (adam)", play: "▶ Oynatıw", pause: "⏸ Toqtatıw",
      reduced: "Háreket azaytılıwı maqul kórilgeni ushın oynatıw óshirilgen; Aldınǵı/Keyingi túymelerin yamasa slayderdi qollanıń."}
  };
  var T = STR[LANG] || STR.en;
  function fmt(n) { return LANG === "en" ? n.toLocaleString("en-US") : n.toLocaleString("ru-RU"); }
  function share(v) {
    // Displayed percentages: one decimal; nonzero <0.05 reads
    // "<0.1", 0.0 is a true zero (owner instruction 2026-12-28).
    var t = v === 0 ? "0.0" : (v > 0 && v < 0.05 ? "<0.1"
      : v.toFixed(1));
    return LANG === "en" ? t : t.replace(".", ",");
  }

  function apply(index) {
    var stop = stops[index];
    range.value = String(index);
    range.setAttribute("aria-valuetext", stop.label);
    prev.disabled = index === 0;
    next.disabled = index === stops.length - 1;
    var rows = data.order.map(function (gid) {
      var cell = stop.groups[gid];
      if (!cell) {
        return "<tr><th scope=\"row\">" + data.labels[gid] +
          "</th><td class=\"num\"><span class=\"missing\">" + T.nsp +
          "</span></td><td class=\"num\">" +
          "<span class=\"missing\">" + T.nsp +
          "</span></td></tr>";
      }
      return "<tr><th scope=\"row\">" + data.labels[gid] +
        "</th><td class=\"num\">" + share(cell[1]) + "%</td>" +
        "<td class=\"num\">" + fmt(cell[0]) + "</td></tr>";
    }).join("");
    var status = document.getElementById("stepper-status");
    if (status) status.textContent = stop.label;
    readout.innerHTML =
      "<h3>" + (stop.kind === "estimate" ? "□ " : "● ") +
      stop.label + "</h3>" +
      "<p>" + T.ref + stop.reference_date + T.terr + stop.territory +
      T.denom + fmt(stop.denominator) + T.persons + "</p>" +
      "<p class=\"stepper-warning\">" + stop.warning + "</p>" +
      "<div class=\"table-scroll\" tabindex=\"0\" role=\"region\" " +
      "aria-label=\"" + T.scroll + stop.label +
      "\"><table><caption>" + T.caption +
      stop.label + "</caption><thead><tr>" +
      "<th scope=\"col\">" + T.group + "</th>" +
      "<th scope=\"col\" class=\"num\">" + T.shareH + "</th>" +
      "<th scope=\"col\" class=\"num\">" + T.countH + "</th>" +
      "</tr></thead><tbody>" + rows + "</tbody></table></div>";
    document.querySelectorAll(".hist-point").forEach(function (pt) {
      pt.classList.toggle("is-selected",
        Number(pt.getAttribute("data-year")) === stop.year);
    });
    document.querySelectorAll(".hist-panel").forEach(function (panel) {
      var guide = panel.querySelector(".hist-guide");
      var pt = panel.querySelector(
        '.hist-point[data-year="' + stop.year + '"]');
      if (guide && pt) {
        guide.setAttribute("x1", pt.getAttribute("data-cx"));
        guide.setAttribute("x2", pt.getAttribute("data-cx"));
      }
    });
    document.querySelectorAll("tr[data-year]").forEach(function (row) {
      var on = Number(row.getAttribute("data-year")) === stop.year;
      row.classList.toggle("is-selected", on);
      if (on) row.setAttribute("aria-current", "true");
      else row.removeAttribute("aria-current");
    });
  }

  function stopPlay() {
    if (timer) { clearInterval(timer); timer = null; }
    play.textContent = T.play;
    play.setAttribute("aria-pressed", "false");
  }

  range.addEventListener("input", function () {
    stopPlay();
    apply(Number(range.value));
  });
  prev.addEventListener("click", function () {
    stopPlay(); apply(Math.max(0, Number(range.value) - 1));
  });
  next.addEventListener("click", function () {
    stopPlay();
    apply(Math.min(stops.length - 1, Number(range.value) + 1));
  });
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    play.disabled = true;
    play.title = T.reduced;
    var note = document.createElement("p");
    note.className = "map-note"; note.textContent = T.reduced;
    play.parentNode.appendChild(note);
  } else {
    play.addEventListener("click", function () {
      if (timer) { stopPlay(); return; }
      if (Number(range.value) >= stops.length - 1) apply(0);
      play.textContent = T.pause;
      play.setAttribute("aria-pressed", "true");
      timer = setInterval(function () {
        var i = Number(range.value);
        if (i >= stops.length - 1) { stopPlay(); return; }
        apply(i + 1);
        if (i + 1 >= stops.length - 1) stopPlay();
      }, 1600);
    });
  }
  apply(Number(range.value));
})();
