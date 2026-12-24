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


  /* ---- entry agreement ------------------------------------------------ */
  var KEY = "dk-portfolio-confidentiality-v1";

  function gate() {
    try { if (window.localStorage.getItem(KEY)) return; } catch (err) {}

    root.classList.add("gated");

    var wrap = document.createElement("div");
    wrap.className = "confgate";
    wrap.setAttribute("role", "dialog");
    wrap.setAttribute("aria-modal", "true");
    wrap.setAttribute("aria-labelledby", "confgate-title");
    wrap.innerHTML =
      '<div class="confgate__box">' +
        '<p class="confgate__eyebrow">Confidential</p>' +
        '<h2 id="confgate-title">Please read this before you continue</h2>' +
        '<p>This portfolio sets out unpublished work in detail. It includes circuit diagrams and ' +
        'hardware designs, source code, measured results and the step-by-step record of projects ' +
        'still in progress.</p>' +
        '<p>Some of it is the intellectual property of Arbiter, a company registered in the Republic ' +
        'of Korea. Some is being prepared for competitions and for papers not yet submitted. None of ' +
        'it may be copied, forked, republished, entered elsewhere or presented as anyone else’s ' +
        'work. It is shared in confidence, for review by the person or programme it was sent to.</p>' +
        '<label class="confgate__agree" for="confgate-ok">' +
          '<input type="checkbox" id="confgate-ok">' +
          '<span>I have read the above and agree not to copy, fork, redistribute, publish or ' +
          'reproduce any part of this portfolio, and not to use it as the basis of my own work.</span>' +
        '</label>' +
        '<button type="button" class="confgate__btn" id="confgate-go" disabled>Enter the portfolio</button>' +
        '<p class="confgate__fine">© 2026 Dayeon Kang. All rights reserved. ' +
        'Questions about reuse: dayeon603@gmail.com</p>' +
      '</div>';
    document.body.appendChild(wrap);

    var box = wrap.querySelector(".confgate__box");
    var ok = wrap.querySelector("#confgate-ok");
    var go = wrap.querySelector("#confgate-go");

    ok.addEventListener("change", function () { go.disabled = !ok.checked; });
    go.addEventListener("click", function () {
      if (!ok.checked) return;
      try { window.localStorage.setItem(KEY, new Date().toISOString()); } catch (err) {}
      root.classList.remove("gated");
      wrap.parentNode.removeChild(wrap);
    });

    /* keep the keyboard inside the dialog */
    wrap.addEventListener("keydown", function (e) {
      if (e.key !== "Tab") return;
      var f = [ok, go].filter(function (el) { return !el.disabled; });
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });

    box.setAttribute("tabindex", "-1");
    ok.focus();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { gate(); fitCaptions(); });
  } else {
    gate();
    fitCaptions();
  }
  window.addEventListener("load", fitCaptions);
  window.addEventListener("resize", fitCaptions);
})();
