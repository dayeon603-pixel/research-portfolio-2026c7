/* Confidentiality layer for the research portfolio.
   Watermarks the figures and warns on image copying and printing.
   Text is deliberately left selectable and copyable.
   It cannot stop a screenshot, the developer tools, or reading the page source. */
(function () {
  "use strict";

  var NOTICE = "Confidential. The figures in this portfolio are unpublished; please do not copy or redistribute them.";
  var root = document.documentElement;
  root.className += (root.className ? " " : "") + "conf";

  /* ---- watermark pattern, applied by the stylesheet over each figure ---- */
  var line = "Dayeon Kang · Confidential · Do not copy";
  var svg =
    '<svg xmlns="http://www.w3.org/2000/svg" width="360" height="190">' +
    '<text x="0" y="110" transform="rotate(-26 0 110)" ' +
    'font-family="Inter, Helvetica, Arial, sans-serif" font-size="13" ' +
    'letter-spacing="1.4" fill="#ffffff">' + line + "</text></svg>";
  root.style.setProperty(
    "--confmark",
    'url("data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg) + '")'
  );

  /* keep the stamp off the caption strip under each figure */
  function fitCaptions() {
    var figs = document.querySelectorAll("figure");
    for (var i = 0; i < figs.length; i++) {
      var cap = figs[i].querySelector("figcaption");
      if (cap) figs[i].style.setProperty("--confcap", cap.offsetHeight + "px");
    }
  }

  /* ---- notice -------------------------------------------------------- */
  var toast, hideTimer;
  function notice() {
    if (!toast) {
      toast = document.createElement("div");
      toast.className = "conftoast";
      toast.setAttribute("role", "status");
      toast.innerHTML = "<strong>Confidential</strong>" + NOTICE;
      document.body.appendChild(toast);
    }
    void toast.offsetWidth;
    toast.classList.add("on");
    clearTimeout(hideTimer);
    hideTimer = setTimeout(function () { toast.classList.remove("on"); }, 4200);
  }

  /* ---- image-only guards --------------------------------------------- */
  function overImage(t) {
    if (!t || !t.closest) return false;
    return !!(t.closest("figure") || t.tagName === "IMG" || t.tagName === "VIDEO");
  }

  document.addEventListener("contextmenu", function (e) {
    if (!overImage(e.target)) return;
    e.preventDefault();
    notice();
  });

  document.addEventListener("dragstart", function (e) {
    if (!overImage(e.target)) return;
    e.preventDefault();
    notice();
  });

  window.addEventListener("beforeprint", notice);

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", fitCaptions);
  } else {
    fitCaptions();
  }
  window.addEventListener("load", fitCaptions);
  window.addEventListener("resize", fitCaptions);
})();
