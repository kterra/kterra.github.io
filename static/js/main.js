(function () {
  var html = document.documentElement;
  var themeBtn = document.getElementById("theme-toggle-btn");
  var menuBtn = document.getElementById("nav-toggle-btn");
  var navMenu = document.getElementById("nav-menu");

  // Restore saved theme (dark by default, matching hallpaz.github.io)
  var savedTheme = localStorage.getItem("kt-theme");
  if (savedTheme === "light" || savedTheme === "dark") {
    html.setAttribute("data-theme", savedTheme);
  }

  function updateThemeButton() {
    if (!themeBtn) return;
    var current = html.getAttribute("data-theme") || "dark";
    themeBtn.setAttribute(
      "aria-label",
      current === "dark" ? "Switch to light mode" : "Switch to dark mode"
    );
    themeBtn.setAttribute(
      "title",
      current === "dark" ? "Switch to light mode" : "Switch to dark mode"
    );
  }

  updateThemeButton();

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var current = html.getAttribute("data-theme") || "dark";
      var next = current === "dark" ? "light" : "dark";
      html.setAttribute("data-theme", next);
      localStorage.setItem("kt-theme", next);
      updateThemeButton();
    });
  }

  if (menuBtn && navMenu) {
    menuBtn.addEventListener("click", function () {
      var expanded = menuBtn.getAttribute("aria-expanded") === "true";
      menuBtn.setAttribute("aria-expanded", String(!expanded));
      navMenu.classList.toggle("is-open", !expanded);
    });
  }

  // BibTeX drawers on Publications page
  var bibButtons = document.querySelectorAll("[data-bibtex-toggle]");
  bibButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var targetId = btn.getAttribute("data-bibtex-toggle");
      var drawer = document.getElementById(targetId);
      if (!drawer) return;
      var isOpen = drawer.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", String(isOpen));
    });
  });

  var copyButtons = document.querySelectorAll("[data-copy-target]");
  copyButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var targetId = btn.getAttribute("data-copy-target");
      var el = document.getElementById(targetId);
      if (!el) return;
      var text = el.textContent || "";
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () {
          var orig = btn.textContent;
          btn.textContent = "Copied!";
          setTimeout(function () {
            btn.textContent = orig;
          }, 1600);
        });
      }
    });
  });
})();
