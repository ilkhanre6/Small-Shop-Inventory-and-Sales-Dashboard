// Selinay - small helpers we use across our pages: menus, theme toggle, messages, table search, badges, and delete confirm
// plain JavaScript with no extra libraries, so our pages still work even if this file does not load

// wrap everything in an IIFE so our helper variables and functions stay out of the global scope
(function () {
  "use strict";

  // status words we show in our tables and the badge color class each one gets
  var STATUS_BADGES = {
    ok: "success",
    low: "warning",
    out: "danger",
    pending: "warning",
    shipped: "info",
    received: "success",
    cancelled: "neutral"
  };

  // if a flash message matches these words, we style it as a warning instead of good news
  var WARNING_WORDS = /\b(not saved|cannot|only \d+)\b/i;

  // ---------- sidebar ----------
  function setupSidebar() {
    var root = document.documentElement;

    // let us collapse/expand the sidebar and remember the choice in localStorage
    document.querySelectorAll("[data-sidebar-toggle]").forEach(function (button) {
      button.addEventListener("click", function () {
        root.classList.toggle("sidebar-collapsed");
        try {
          localStorage.setItem("sidebar", root.classList.contains("sidebar-collapsed") ? "collapsed" : "open");
        } catch (e) {} // ignore errors if storage is blocked
      });
    });

    // on small screens, open and close the sliding menu via buttons, backdrop, or Escape
    document.querySelectorAll("[data-menu-open]").forEach(function (button) {
      button.addEventListener("click", function () {
        document.body.classList.add("menu-open");
      });
    });
    document.querySelectorAll("[data-menu-close]").forEach(function (layer) {
      layer.addEventListener("click", function () {
        document.body.classList.remove("menu-open");
      });
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        document.body.classList.remove("menu-open");
      }
    });
  }

  // ---------- flash messages and the low stock alert ----------
  function setupMessages() {
    document.querySelectorAll(".flash").forEach(function (flash) {
      // pick warning or success styling and icon based on the message text
      var icon = flash.querySelector(".flash-icon");
      if (WARNING_WORDS.test(flash.textContent)) {
        flash.classList.add("is-warning");
        if (icon) icon.setAttribute("data-lucide", "triangle-alert");
      } else {
        flash.classList.add("is-success");
        if (icon) icon.setAttribute("data-lucide", "circle-check");
      }

      // wire up the close button; wait 200ms so the hide transition finishes before removing it
      var close = flash.querySelector(".flash-close");
      if (close) {
        close.addEventListener("click", function () {
          flash.classList.add("is-hiding");
          setTimeout(function () { flash.remove(); }, 200);
        });
      }
    });

    // upgrade the older .alert box with a warning icon and a .alert-body wrapper
    document.querySelectorAll(".alert").forEach(function (alert) {
      if (alert.querySelector(".alert-body")) return;
      var body = document.createElement("div");
      body.className = "alert-body";
      while (alert.firstChild) body.appendChild(alert.firstChild);
      var icon = document.createElement("i");
      icon.setAttribute("data-lucide", "triangle-alert");
      alert.appendChild(icon);
      alert.appendChild(body);
    });
  }

  // ---------- tables ----------
  // grab header cell texts in lowercase so we can detect columns like "category"
  function headerTexts(table) {
    var first = table.rows[0];
    if (!first || !first.querySelector("th")) return [];
    return Array.prototype.map.call(first.cells, function (cell) {
      return cell.textContent.trim().toLowerCase();
    });
  }

  // pick a repeatable tag number (1 to 6) so the same category name keeps the same soft color
  function tagNumber(text) {
    var sum = 0;
    for (var i = 0; i < text.length; i++) sum += text.charCodeAt(i);
    return (sum % 6) + 1;
  }

  function addBadges(table) {
    var headers = headerTexts(table);
    var categoryColumn = headers.indexOf("category");

    Array.prototype.forEach.call(table.rows, function (row, rowIndex) {
      // skip the header row when there is one
      if (rowIndex === 0 && headers.length) return;
      Array.prototype.forEach.call(row.cells, function (cell, columnIndex) {
        // leave cells that hold a form or another element alone so we don't break controls
        if (cell.children.length) return;
        var text = cell.textContent.trim();
        if (!text) return;

        // wrap status words in badges and category names in matching color tags
        var variant = STATUS_BADGES[text.toLowerCase()];
        if (variant) {
          cell.innerHTML = "";
          var badge = document.createElement("span");
          badge.className = "badge badge-" + variant;
          badge.textContent = text;
          cell.appendChild(badge);
        } else if (columnIndex === categoryColumn) {
          cell.innerHTML = "";
          var tag = document.createElement("span");
          tag.className = "tag tag-" + tagNumber(text);
          tag.textContent = text;
          cell.appendChild(tag);
        }
      });
    });
  }

  // collect searchable text for a row; for <select> cells we only count the chosen option, not every option
  function rowText(row) {
    return Array.prototype.map.call(row.cells, function (cell) {
      var select = cell.querySelector("select");
      return select ? select.options[select.selectedIndex].text : cell.textContent;
    }).join(" ").toLowerCase();
  }

  function addSearch(table, toolbar, count) {
    var dataRows = Array.prototype.slice.call(table.rows).filter(function (row) {
      return !row.querySelector("th");
    });

    // build the search input inside the table toolbar
    var label = document.createElement("label");
    label.className = "search";
    label.innerHTML = '<i data-lucide="search"></i>';
    var input = document.createElement("input");
    input.type = "search";
    input.placeholder = "Search this table";
    input.setAttribute("aria-label", "Search this table");
    label.appendChild(input);
    toolbar.insertBefore(label, count);

    // hidden fallback row shown when nothing matches the search query
    var empty = document.createElement("tr");
    empty.className = "empty-row";
    empty.hidden = true;
    var emptyCell = document.createElement("td");
    emptyCell.colSpan = table.rows[0] ? table.rows[0].cells.length : 1;
    emptyCell.textContent = "No rows match your search.";
    empty.appendChild(emptyCell);
    (table.tBodies[0] || table).appendChild(empty);

    // filter rows live as we type and update the visible row count
    input.addEventListener("input", function () {
      var words = input.value.trim().toLowerCase();
      var shown = 0;
      dataRows.forEach(function (row) {
        var match = rowText(row).indexOf(words) !== -1;
        row.hidden = !match;
        if (match) shown++;
      });
      empty.hidden = shown !== 0;
      count.textContent = shown + " of " + dataRows.length + " rows";
    });
  }

  function enhanceTable(table) {
    // avoid wrapping the same table more than once
    if (table.closest(".table-card")) return;
    var dataRowCount = Array.prototype.filter.call(table.rows, function (row) {
      return !row.querySelector("th");
    }).length;

    // wrap the table in .table-card and .table-scroll so wide tables scroll nicely on small screens
    var card = document.createElement("div");
    card.className = "table-card";
    var scroll = document.createElement("div");
    scroll.className = "table-scroll";
    table.parentNode.insertBefore(card, table);

    // only longer tables (more than 6 rows) get a toolbar and search box
    if (dataRowCount > 6) {
      var toolbar = document.createElement("div");
      toolbar.className = "table-toolbar";
      var count = document.createElement("span");
      count.className = "table-count";
      count.textContent = dataRowCount + " rows";
      toolbar.appendChild(count);
      card.appendChild(toolbar);
      addSearch(table, toolbar, count);
    }

    card.appendChild(scroll);
    scroll.appendChild(table);
    addBadges(table);
  }


  // ---------- light and dark theme ----------
  function setupTheme() {
    var root = document.documentElement;
    // flip data-theme between light and dark and save the choice for our next visit
    document.querySelectorAll("[data-theme-toggle]").forEach(function (button) {
      button.addEventListener("click", function () {
        var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
        root.setAttribute("data-theme", next);
        try {
          localStorage.setItem("theme", next);
        } catch (e) {} // ignore errors if storage is blocked
      });
    });
  }

  // ---------- small touches on the dashboard ----------
  // fill any [data-today] element with today's readable date
  function fillToday() {
    var today = new Date().toLocaleDateString("en-GB", {
      weekday: "long", day: "numeric", month: "long", year: "numeric"
    });
    document.querySelectorAll("[data-today]").forEach(function (element) {
      element.textContent = today;
    });
  }

  // animate KPI numbers from zero when the page opens, e.g. "72,164 TL"
  function countUp() {
    // skip the animation if the user prefers reduced motion
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    document.querySelectorAll("[data-count]").forEach(function (element) {
      var text = element.textContent.trim();
      var match = text.match(/^([\d,]+)(.*)$/);
      if (!match) return;
      var target = parseInt(match[1].replace(/,/g, ""), 10);
      var suffix = match[2];
      var start = null;
      // step over 700ms with a cubic ease-out so it slows down smoothly near the target
      function step(time) {
        if (start === null) start = time;
        var progress = Math.min((time - start) / 700, 1);
        var eased = 1 - Math.pow(1 - progress, 3);
        element.textContent = Math.round(target * eased).toLocaleString("en-US") + suffix;
        if (progress < 1) requestAnimationFrame(step);
      }
      requestAnimationFrame(step);
    });
  }

  // ---------- delete confirmation ----------
  function setupConfirm() {
    // ask before submitting any form attached to a danger button
    document.querySelectorAll("button.danger, .btn-danger").forEach(function (button) {
      var form = button.closest("form");
      if (!form) return;
      form.addEventListener("submit", function (event) {
        var question = button.getAttribute("data-confirm") || "Are you sure? This cannot be undone.";
        if (!window.confirm(question)) event.preventDefault();
      });
    });
  }

  // set up all our helpers once the DOM is ready, then replace data-lucide tags with SVG icons
  document.addEventListener("DOMContentLoaded", function () {
    setupSidebar();
    setupTheme();
    setupMessages();
    fillToday();
    countUp();
    document.querySelectorAll(".content table").forEach(enhanceTable);
    setupConfirm();
    if (window.lucide) window.lucide.createIcons();
  });
})();