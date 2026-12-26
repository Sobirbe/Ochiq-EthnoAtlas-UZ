// EthnoAtlas UZ — progressive enhancement only.
// The site is fully usable with JavaScript disabled; this file only
// adds a client-side filter to index pages that opt in via [data-filter].
(function () {
  "use strict";
  var input = document.querySelector("[data-filter-input]");
  if (!input) return;
  var list = document.querySelector("[data-filter-list]");
  var status = document.querySelector("[data-filter-status]");
  if (!list) return;
  var items = Array.prototype.slice.call(list.children);
  input.addEventListener("input", function () {
    var q = input.value.trim().toLowerCase();
    var shown = 0;
    items.forEach(function (item) {
      var match = !q || item.textContent.toLowerCase().indexOf(q) !== -1;
      item.hidden = !match;
      if (match) shown += 1;
    });
    if (status) {
      status.textContent = q
        ? shown + " of " + items.length + " shown"
        : "";
    }
  });
})();
