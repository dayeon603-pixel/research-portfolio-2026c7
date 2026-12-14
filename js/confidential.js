/* Confidentiality layer for the research portfolio.
   Deters casual copying. It cannot stop a screenshot, a reader with the
   developer tools, or anyone reading the page source. */
(function () {
  "use strict";

  var NOTICE = "Confidential information. Please do not copy, save or redistribute any part of this portfolio.";
  var root = document.documentElement;
  root.className += (root.className ? " " : "") + "conf";

  /* ---- standing watermark ------------------------------------------- */
  function watermark() {
    var line = "Dayeon Kang · Confidential · Do not copy";
    var svg =
      '<svg xmlns="http://www.w3.org/2000/svg" width="420" height="260">' +
      '<text x="0" y="150" transform="rotate(-28 0 150)" ' +
      'font-family="Inter, Helvetica, Arial, sans-serif" font-size="15" ' +
      'letter-spacing="1.6" fill="#ffffff">' + line + "</text></svg>";
    var el = document.createElement("div");
    el.className = "confmark";
    el.setAttribute("aria-hidden", "true");
    el.style.backgroundImage =
      'url("data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg) + '")';
    document.body.appendChild(el);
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

  /* ---- blocks -------------------------------------------------------- */
  function block(e) { e.preventDefault(); notice(); }

  document.addEventListener("contextmenu", block);
  document.addEventListener("dragstart", block);
  document.addEventListener("selectstart", function (e) {
    var t = e.target;
    if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA")) return;
    e.preventDefault();
  });

  ["copy", "cut"].forEach(function (type) {
    document.addEventListener(type, function (e) {
      e.preventDefault();
      if (e.clipboardData) e.clipboardData.setData("text/plain", NOTICE);
      notice();
    });
  });

  document.addEventListener("keydown", function (e) {
    var k = (e.key || "").toLowerCase();
    var mod = e.ctrlKey || e.metaKey;

    if (mod && !e.shiftKey && !e.altKey && (k === "s" || k === "u" || k === "p" || k === "c")) {
      e.preventDefault();
      notice();
      return;
    }
    /* developer tools and view-source: deterred, not prevented */
    if ((mod && e.shiftKey && (k === "i" || k === "j" || k === "c")) || k === "f12") {
      notice();
    }
    /* PrintScreen reaches the page on some platforms only */
    if (k === "printscreen") {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(NOTICE).catch(function () {});
      }
      notice();
    }
  });

  window.addEventListener("beforeprint", notice);

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", watermark);
  } else {
    watermark();
  }
})();
