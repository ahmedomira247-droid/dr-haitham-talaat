/* ==========================================================================
   site.js — سلوك الموقع المشترك: قائمة الموبايل، السنة، وإغلاق القائمة
   بدون أي مكتبات خارجية.
   ========================================================================== */
(function () {
  "use strict";

  var toggle = document.getElementById("nav-toggle");
  var menu = document.getElementById("mobile-menu");
  var t = function (key, fallback) {
    return window.HT_I18n ? window.HT_I18n.t(key) : fallback;
  };

  if (toggle && menu) {
    var syncAria = function () {
      var open = menu.classList.contains("is-open");
      toggle.setAttribute("aria-label", open ? t("nav.closeMenu", "إغلاق القائمة") : t("nav.openMenu", "فتح القائمة"));
      toggle.setAttribute("aria-expanded", String(open));
    };

    var setOpen = function (open) {
      menu.classList.toggle("is-open", open);
      menu.toggleAttribute("inert", !open);
      syncAria();
    };

    setOpen(false);

    toggle.addEventListener("click", function () {
      setOpen(!menu.classList.contains("is-open"));
    });

    menu.addEventListener("click", function (event) {
      if (event.target.closest("a")) setOpen(false);
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && menu.classList.contains("is-open")) {
        setOpen(false);
        toggle.focus();
      }
    });

    var mq = window.matchMedia("(min-width: 1121px)");
    if (mq.addEventListener) {
      mq.addEventListener("change", function (e) {
        if (e.matches) setOpen(false);
      });
    }

    window.addEventListener("ht:langchange", syncAria);
  }

  /* ---------- ميل خفيف لكارت البروفايل يتبع الماوس/اللمس ---------- */
  var tiltCard = document.querySelector(".profile-window");
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  if (tiltCard && !reduceMotion.matches) {
    var MAX_TILT = 8;
    var tilting = false;

    var setTilt = function (ratioX, ratioY) {
      if (!tilting) {
        tilting = true;
        tiltCard.classList.add("is-tilting");
      }
      tiltCard.style.setProperty("--tilt-y", (ratioX * MAX_TILT).toFixed(2) + "deg");
      tiltCard.style.setProperty("--tilt-x", (-ratioY * MAX_TILT).toFixed(2) + "deg");
    };

    var resetTilt = function () {
      if (!tilting) return;
      tilting = false;
      tiltCard.classList.remove("is-tilting");
      tiltCard.style.setProperty("--tilt-y", "0deg");
      tiltCard.style.setProperty("--tilt-x", "0deg");
    };

    var ratios = function (clientX, clientY) {
      var r = tiltCard.getBoundingClientRect();
      return [
        Math.max(-1, Math.min(1, (clientX - r.left) / r.width - 0.5)) * 2,
        Math.max(-1, Math.min(1, (clientY - r.top) / r.height - 0.5)) * 2
      ];
    };

    tiltCard.addEventListener("mousemove", function (e) {
      var p = ratios(e.clientX, e.clientY);
      setTilt(p[0], p[1]);
    });

    tiltCard.addEventListener("mouseleave", resetTilt);
    tiltCard.addEventListener("blur", resetTilt);

    /* اللمس: ميل بسيط أثناء السحب فقط، والاستماع passive عشان السكرول ما يتأثرش */
    tiltCard.addEventListener(
      "touchstart",
      function (e) {
        var t0 = e.touches[0];
        if (!t0) return;
        var p = ratios(t0.clientX, t0.clientY);
        setTilt(p[0], p[1]);
      },
      { passive: true }
    );

    tiltCard.addEventListener(
      "touchmove",
      function (e) {
        var t0 = e.touches[0];
        if (!t0) return;
        var p = ratios(t0.clientX, t0.clientY);
        setTilt(p[0], p[1]);
      },
      { passive: true }
    );

    tiltCard.addEventListener("touchend", resetTilt, { passive: true });
    tiltCard.addEventListener("touchcancel", resetTilt, { passive: true });

    /* ما تسيبش الكارت مايل لو الصفحة اتسكرولت أو النافذة اتغيّرت */
    window.addEventListener("scroll", resetTilt, { passive: true });
    window.addEventListener("resize", resetTilt);

    if (reduceMotion.addEventListener) {
      reduceMotion.addEventListener("change", function (e) {
        if (e.matches) resetTilt();
      });
    }
  }

  var year = document.getElementById("year");
  if (year) year.textContent = String(new Date().getFullYear());
})();
