/* ==========================================================================
   i18n.js — تبديل لغة الواجهة (13 لغة) بدون مكتبات
   النصوص في i18n-data.js، والمنطق هنا: lang/dir + الحفظ + قائمة اللغات.
   المحتوى نفسه (عناوين الدروس والكتب) عربي دايمًا في كل اللغات.
   ========================================================================== */
(function () {
  "use strict";

  var STORAGE_KEY = "ht.lang";
  var LANGS = window.HT_LANGS || [{ code: "ar", native: "العربية", dir: "rtl" }];
  var DICT = window.HT_I18N_DATA || { ar: {} };
  var CODES = LANGS.map(function (l) { return l.code; });

  function meta(code) {
    for (var i = 0; i < LANGS.length; i++) if (LANGS[i].code === code) return LANGS[i];
    return LANGS[0];
  }

  var currentLang = "ar";
  try {
    var saved = localStorage.getItem(STORAGE_KEY);
    if (saved && CODES.indexOf(saved) !== -1) currentLang = saved;
    else if (!saved && navigator.language) {
      var guess = String(navigator.language).slice(0, 2).toLowerCase();
      if (CODES.indexOf(guess) !== -1) currentLang = guess;
    }
  } catch (e) {}

  function t(key, vars) {
    var dict = DICT[currentLang] || DICT.ar || {};
    var out;
    if (dict[key] !== undefined) out = dict[key];
    else if (DICT.en && DICT.en[key] !== undefined) out = DICT.en[key];
    else out = (DICT.ar && DICT.ar[key]) || key;
    if (vars && typeof out === "string") {
      Object.keys(vars).forEach(function (k) {
        out = out.split("{" + k + "}").join(vars[k]);
      });
    }
    return out;
  }

  function apply() {
    var m = meta(currentLang);
    var root = document.documentElement;
    root.lang = m.code;
    root.dir = m.dir;
    root.setAttribute("data-lang", m.code);

    var body = document.body;
    var pageKey = body && body.dataset ? body.dataset.pageTitle : "";
    if (pageKey) document.title = t(pageKey);

    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      el.textContent = t(el.getAttribute("data-i18n"));
    });
    document.querySelectorAll("[data-i18n-aria]").forEach(function (el) {
      el.setAttribute("aria-label", t(el.getAttribute("data-i18n-aria")));
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach(function (el) {
      el.setAttribute("placeholder", t(el.getAttribute("data-i18n-placeholder")));
    });
    document.querySelectorAll("[data-i18n-ph]").forEach(function (el) {
      el.setAttribute("placeholder", t(el.getAttribute("data-i18n-ph")));
    });

    var label = document.getElementById("lang-current");
    if (label) label.textContent = m.native;
    var codeEl = document.getElementById("lang-code");
    if (codeEl) codeEl.textContent = m.code.toUpperCase();
    document.querySelectorAll("[data-set-lang]").forEach(function (btn) {
      var active = btn.getAttribute("data-set-lang") === currentLang;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", String(active));
    });

    window.dispatchEvent(new CustomEvent("ht:langchange", { detail: { lang: currentLang } }));
  }

  function setLang(next) {
    if (CODES.indexOf(next) === -1) next = "ar";
    currentLang = next;
    try { localStorage.setItem(STORAGE_KEY, currentLang); } catch (e) {}
    apply();
    closeMenu();
  }

  // ---- قائمة اللغات ----
  var toggle = null, menu = null;

  function closeMenu() {
    if (!menu) return;
    menu.hidden = true;
    if (toggle) toggle.setAttribute("aria-expanded", "false");
  }

  function openMenu() {
    if (!menu) return;
    menu.hidden = false;
    if (toggle) toggle.setAttribute("aria-expanded", "true");
    var active = menu.querySelector(".is-active");
    if (active) active.focus();
  }

  function initPicker() {
    toggle = document.getElementById("lang-toggle");
    menu = document.getElementById("lang-menu");
    if (!toggle || !menu) return;

    toggle.addEventListener("click", function (e) {
      e.stopPropagation();
      if (menu.hidden) openMenu(); else closeMenu();
    });

    menu.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-set-lang]");
      if (btn) setLang(btn.getAttribute("data-set-lang"));
    });

    document.addEventListener("click", function (e) {
      if (!menu.hidden && !menu.contains(e.target) && e.target !== toggle) closeMenu();
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") closeMenu();
      if (menu.hidden) return;
      if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
      e.preventDefault();
      var items = Array.prototype.slice.call(menu.querySelectorAll("[data-set-lang]"));
      var i = items.indexOf(document.activeElement);
      i = e.key === "ArrowDown" ? (i + 1) % items.length : (i - 1 + items.length) % items.length;
      items[i].focus();
    });
  }

  window.HT_I18n = {
    t: t,
    langs: LANGS,
    getLang: function () { return currentLang; },
    dir: function () { return meta(currentLang).dir; },
    setLang: setLang,
    apply: apply
  };

  function boot() {
    initPicker();
    apply();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot, { once: true });
  } else {
    boot();
  }
})();
