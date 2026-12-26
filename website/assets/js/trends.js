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

  function fmt(n) { return n.toLocaleString("en-US"); }
  function share(v) { return v >= 0.1 ? v.toFixed(2) : v.toFixed(3); }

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
          "</th><td class=\"num\"><span class=\"missing\">not " +
          "separately published</span></td><td class=\"num\">" +
          "<span class=\"missing\">not separately published" +
          "</span></td></tr>";
      }
      return "<tr><th scope=\"row\">" + data.labels[gid] +
        "</th><td class=\"num\">" + share(cell[1]) + "%</td>" +
        "<td class=\"num\">" + fmt(cell[0]) + "</td></tr>";
    }).join("");
    readout.innerHTML =
      "<h3>" + (stop.kind === "estimate" ? "□ " : "● ") +
      stop.label + "</h3>" +
      "<p>Reference date: " + stop.reference_date +
      ". Territory: " + stop.territory + ". Denominator: " +
      fmt(stop.denominator) + " persons.</p>" +
      "<p class=\"stepper-warning\">" + stop.warning + "</p>" +
      "<div class=\"table-scroll\" tabindex=\"0\" role=\"region\" " +
      "aria-label=\"Scrollable table: seven groups, " + stop.label +
      "\"><table><caption>Seven groups named in the 2026 census, " +
      stop.label + "</caption><thead><tr>" +
      "<th scope=\"col\">Ethnic group</th>" +
      "<th scope=\"col\" class=\"num\">Share (%)</th>" +
      "<th scope=\"col\" class=\"num\">Count (persons)</th>" +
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
    play.textContent = "▶ Play";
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
    play.title = "Play is disabled because reduced motion is preferred; use Previous/Next or the slider.";
  } else {
    play.addEventListener("click", function () {
      if (timer) { stopPlay(); return; }
      if (Number(range.value) >= stops.length - 1) apply(0);
      play.textContent = "⏸ Pause";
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
