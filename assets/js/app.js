/* ==========================================================================
   app.js — يرسم محتوى المنصة من data.js
   كل الأقسام مستقلة: لو حذفت صفحة، الباقي يشتغل عادي.
   ========================================================================== */
(function () {
  "use strict";

  var D = window.HT_DATA || { units: [], videos: [], books: [], doctor: {} };
  var EMBED = "https://www.youtube-nocookie.com/embed/";
  var SHORT = "https://youtu.be/";
  var t = function (key, vars) {
    return window.HT_I18n ? window.HT_I18n.t(key, vars) : key;
  };

  function tk(key, fallback) {
    var v = t(key);
    return (v && v !== key) ? v : (fallback === undefined ? "" : fallback);
  }

  function tf(key, vars, fallback) {
    var s = tk(key, fallback || "");
    if (vars) {
      Object.keys(vars).forEach(function (k) {
        s = s.split("{" + k + "}").join(vars[k]);
      });
    }
    return s;
  }

  // صيغة الجمع حسب قواعد اللغة (Intl.PluralRules) مع رجوع إلى .other
  function plural(baseKey, n, fallback) {
    var lang = currentLang();
    var dict = (window.HT_I18N_DATA || {})[lang] || {};
    var form = "other";
    try {
      form = new Intl.PluralRules(lang).select(n);
    } catch (e) {
      form = n === 1 ? "one" : "other";
    }
    var v = dict[baseKey + "." + form];
    if (v === undefined) v = dict[baseKey + ".other"];
    if (v === undefined) v = dict[baseKey];
    if (v === undefined) v = fallback || "";
    return String(v).split("{n}").join(num(n));
  }

  function currentLang() {
    return (window.HT_I18n && window.HT_I18n.getLang) ? window.HT_I18n.getLang() : "ar";
  }

  // نسخة مترجمة من البيانات: عناوين الوحدات والأقسام وأسماء الكتب بلغة الواجهة،
  // مع الاحتفاظ بالعربي للبحث. عناوين الفيديوهات تفضل عربي دايمًا.
  var RAW = window.HT_DATA || { units: [], videos: [], books: [], doctor: {} };

  function localizeData() {
    D.units = (RAW.units || []).map(function (u) {
      var c = {};
      for (var k in u) if (Object.prototype.hasOwnProperty.call(u, k)) c[k] = u[k];
      c._arTitle = u.title;
      c._arDesc = u.desc || "";
      c._arKind = u.kind || "";
      c.title = tk("u." + u.id, u.title);
      c.desc = u.desc ? tk("ud." + u.id, u.desc) : "";
      c.kind = tk("k." + (u.kind || ""), u.kind || "");
      return c;
    });
    D.books = (RAW.books || []).map(function (b) {
      var c = {};
      for (var k in b) if (Object.prototype.hasOwnProperty.call(b, k)) c[k] = b[k];
      c._arTitle = b.title;
      c._arCat = b.category || "";
      c.title = tk("b." + b.id, b.title);
      c.category = tk("c." + (b.category || ""), b.category || "");
      return c;
    });
    D.videos = RAW.videos || [];
  }

  // «776 ألف» => «776K views» حسب لغة الواجهة
  function viewsText(value) {
    var s = String(value || "").trim();
    if (!s) return "";
    if (currentLang() === "ar") return s + " مشاهدة";
    var ascii = s.replace(/[\u0660-\u0669]/g, function (d) {
      return String("٠١٢٣٤٥٦٧٨٩".indexOf(d));
    });
    var m = ascii.match(/([\d.]+)\s*(ألف|الف|مليون|مليار)?/);
    if (!m) return s;
    var n = parseFloat(m[1]);
    if (isNaN(n)) return s;
    if (m[2] === "ألف" || m[2] === "الف") n *= 1e3;
    else if (m[2] === "مليون") n *= 1e6;
    else if (m[2] === "مليار") n *= 1e9;
    var txt;
    try {
      txt = new Intl.NumberFormat(currentLang(), { notation: "compact", maximumFractionDigits: 1 }).format(n);
    } catch (e) {
      txt = String(n);
    }
    return plural("count.views", Math.round(n), txt);
  }

  // «قبل 3 أشهر» => نص نسبي بلغة الواجهة
  function whenText(value) {
    var s = String(value || "").trim();
    if (!s) return "";
    var lang = currentLang();
    if (lang === "ar") return s;
    var ascii = s.replace(/[\u0660-\u0669]/g, function (d) {
      return String("٠١٢٣٤٥٦٧٨٩".indexOf(d));
    });
    var n = 1;
    var m = ascii.match(/([\d.]+)/);
    if (m) n = parseFloat(m[1]) || 1;
    var days;
    if (/اليوم/.test(s)) days = 0;
    else if (/سنتين/.test(s)) days = 730;
    else if (/شهرين/.test(s)) days = 60;
    else if (/أسبوعين|اسبوعين/.test(s)) days = 14;
    else if (/يومين/.test(s)) days = 2;
    else if (/سنة|سنوات|عام/.test(s)) days = Math.round(n * 365);
    else if (/شهر|أشهر/.test(s)) days = Math.round(n * 30);
    else if (/أسبوع|أسابيع/.test(s)) days = Math.round(n * 7);
    else if (/يوم|أيام/.test(s)) days = Math.round(n);
    else return s;
    try {
      var rtf = new Intl.RelativeTimeFormat(lang, { numeric: "auto" });
      if (days < 14) return rtf.format(-days, "day");
      if (days < 60) return rtf.format(-Math.round(days / 7), "week");
      if (days < 365) return rtf.format(-Math.round(days / 30), "month");
      return rtf.format(-Math.round(days / 365), "year");
    } catch (e) {
      return s;
    }
  }

  /* ------------------------------ أدوات ------------------------------ */
  function $(sel, ctx) {
    return (ctx || document).querySelector(sel);
  }

  function el(tag, cls, html) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (html !== undefined) node.innerHTML = html;
    return node;
  }

  function esc(value) {
    return String(value === undefined || value === null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function num(n) {
    var lang = (document.documentElement.getAttribute("lang") || "ar").toLowerCase();
    var locale = lang === "ar" ? "ar-EG" : lang;
    try {
      return new Intl.NumberFormat(locale).format(n);
    } catch (e) {
      return new Intl.NumberFormat("ar-EG").format(n);
    }
  }

  function unitById(id) {
    for (var i = 0; i < D.units.length; i++) if (D.units[i].id === id) return D.units[i];
    return null;
  }

  function videoById(id) {
    for (var i = 0; i < D.videos.length; i++) if (D.videos[i].id === id) return D.videos[i];
    return null;
  }

  function durSeconds(text) {
    if (!text) return 0;
    var parts = String(text).split(":").map(Number);
    var s = 0;
    for (var i = 0; i < parts.length; i++) s = s * 60 + (parts[i] || 0);
    return s;
  }

  function totalDuration(unit) {
    var s = 0;
    (unit.lessons || []).forEach(function (l) {
      s += durSeconds(l.duration);
    });
    if (!s) return "";
    var h = Math.floor(s / 3600);
    var m = Math.round((s % 3600) / 60);
    if (h) return m ? tf("dur.hm", { h: num(h), m: num(m) }, num(h) + " س " + num(m) + " د") : tf("dur.h", { h: num(h) }, num(h) + " س");
    return tf("dur.m", { m: num(m) }, num(m) + " دقيقة");
  }

  var ICONS = {
    play: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>',
    arrow: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>',
    search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
    download: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3"/></svg>',
    youtube: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="4"/><path d="M10 9l5 3-5 3z" fill="currentColor" stroke="none"/></svg>',
    external: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><path d="M15 3h6v6M10 14L21 3"/></svg>'
  };

  /* ------------------------- بطاقة الفيديو ------------------------- */
  function videoCard(video) {
    var unit = video.unit ? unitById(video.unit) : null;
    var card = el("article", "video-card");
    var shortUrl = SHORT + video.id;
    var unitHref = unit
      ? "unit.html?id=" + encodeURIComponent(unit.id) + "&l=" + encodeURIComponent(video.id)
      : shortUrl;

    var media = el("button", "video-card__media");
    media.type = "button";
    media.setAttribute("aria-label", t("label.play") + ": " + video.title);
    media.className = "video-card__media has-thumb";
    media.innerHTML =
      '<img class="video-card__thumb" src="assets/img/thumbs/' + esc(video.id) + '.jpg" alt="" loading="lazy" decoding="async">' +
      '<span class="video-card__scrim"></span>' +
      '<span class="video-card__play">' + ICONS.play + "</span>" +
      (video.duration ? '<span class="video-card__dur">' + esc(video.duration) + "</span>" : "") +
      '<span class="video-card__short" dir="ltr">youtu.be/' + esc(video.id) + "</span>";
    var thumbImg = media.querySelector(".video-card__thumb");
    thumbImg.addEventListener("error", function () {
      thumbImg.remove();
      media.classList.remove("has-thumb");
    });
    media.addEventListener("click", function () {
      window.location.href = unitHref;
    });

    var body = el("div", "video-card__body");
    body.innerHTML =
      (unit ? '<span class="chip chip--neutral">' + esc(unit.title) + "</span>" : "") +
      '<h3 class="video-card__title">' + esc(video.title) + "</h3>" +
      '<div class="video-card__meta">' +
      (video.views ? "<span>" + esc(viewsText(video.views)) + "</span>" : "") +
      (video.when ? "<span>" + esc(whenText(video.when)) + "</span>" : "") +
      "</div>" +
      '<div class="video-card__actions">' +
      '<a class="btn btn--sm btn--primary" href="video.html?id=' + encodeURIComponent(video.id) + '">' + t("label.watch") + "</a>" +
      '<a class="btn btn--sm btn--ghost" href="' + shortUrl + '" target="_blank" rel="noopener">' +
      ICONS.youtube + " " + t("label.youtube") + "</a>" +
      "</div>";

    card.appendChild(media);
    card.appendChild(body);
    return card;
  }

  /* ------------------------- بطاقة الوحدة ------------------------- */
  function unitCard(unit, index) {
    var card = el("a", "card track-card");
    card.href = "unit.html?id=" + encodeURIComponent(unit.id);
    var lessons = (unit.lessons || []).length;
    var dur = totalDuration(unit);
    card.innerHTML =
      '<div class="track-card__top">' +
      '<span class="chip">' + esc(unit.kind || "سلسلة") + "</span>" +
      '<span class="track-card__num">' + String((index || 0) + 1).padStart(2, "0") + "</span>" +
      "</div>" +
      "<h3>" + esc(unit.title) + "</h3>" +
      (unit.desc ? "<p>" + esc(unit.desc) + "</p>" : "") +
      '<div class="track-card__foot">' +
      "<span>" + plural("count.lessons", lessons, num(lessons) + " درس") + (dur ? " • " + dur : "") + "</span>" +
      '<span class="track-card__go">' + t("label.openUnit") + " " + ICONS.arrow + "</span>" +
      "</div>";
    return card;
  }

  /* ------------------------- بطاقة الكتاب ------------------------- */
  var COVER_CLASSES = ["c1", "c2", "c3", "c4", "c5", "c6"];

  function coverClass(book) {
    var cats = [];
    D.books.forEach(function (b) {
      if (cats.indexOf(b.category) === -1) cats.push(b.category);
    });
    var i = cats.indexOf(book.category);
    return "book-cover book-cover--" + COVER_CLASSES[(i < 0 ? 0 : i) % COVER_CLASSES.length];
  }

  function bookCard(book) {
    var card = el("article", "book-card");
    card.innerHTML =
      '<div class="' + coverClass(book) + ' has-cover">' +
      '<span class="book-cover__kicker">HAITHAM TALAAT</span>' +
      '<span class="book-cover__title">' + esc(book.title) + "</span>" +
      '<span class="book-cover__author">' + esc(tk("hero.title", "د. هيثم طلعت")) + "</span>" +
      '<img class="book-cover__img' + (book.light ? " book-cover__img--light" : "") + '" src="assets/img/covers/' + esc(book.id) + '.jpg" alt="' + esc(tf("cover.alt", { t: book.title }, "غلاف " + book.title)) + '" loading="lazy" decoding="async" onerror="this.remove()">' +
      "</div>" +
      '<h3 class="book-card__title">' + esc(book.title) + "</h3>" +
      '<span class="book-card__cat">' + esc(book.category || tk("label.book", "كتاب")) + "</span>" +
      '<div class="book-card__actions">' +
      '<a class="btn btn--sm btn--primary" href="' + esc(book.pdf) + '" target="_blank" rel="noopener">' +
      ICONS.download + " " + t("label.download") + "</a>" +
      (book.source
        ? '<a class="btn btn--sm btn--ghost" href="reader.html?id=' + encodeURIComponent(book.id) + '">' +
          '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>' + t("reader.read") + "</a>"
        : "") +
      "</div>";
    return card;
  }

  /* ------------------------- المشغّل ------------------------- */
  function playerWindow(lesson, unit, autoplay) {
    var wrap = el("div", "player-window");
    var bar = el("div", "window-bar");
    bar.innerHTML =
      "<i></i><i></i><i></i>" +
      '<span class="window-tab" dir="ltr">youtu.be/' + esc(lesson.id) + "</span>" +
      '<a class="window-run" href="' + SHORT + esc(lesson.id) + '" target="_blank" rel="noopener">' +
      t("label.youtube") + "</a>";

    var screen = el("div", "player-window__screen");

    if (autoplay) {
      var iframe = document.createElement("iframe");
      iframe.src = EMBED + lesson.id + "?autoplay=1&rel=0&modestbranding=1";
      iframe.title = lesson.title;
      iframe.allow =
        "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
      iframe.allowFullscreen = true;
      screen.appendChild(iframe);
    } else {
      var poster = el("button", "player-poster");
      poster.type = "button";
      poster.setAttribute("aria-label", t("label.play") + ": " + lesson.title);
      poster.innerHTML =
        '<span class="player-poster__play">' + ICONS.play + "</span>" +
        '<span class="player-poster__title">' + esc(lesson.title) + "</span>" +
        '<span class="player-poster__hint" dir="ltr">youtu.be/' + esc(lesson.id) + " · " +
        esc(lesson.duration || "") + "</span>";
      poster.addEventListener("click", function () {
        var next = playerWindow(lesson, unit, true);
        wrap.parentNode.replaceChild(next, wrap);
      });
      screen.appendChild(poster);
    }

    wrap.appendChild(bar);
    wrap.appendChild(screen);
    return wrap;
  }

  /* --------------- بطاقة الفيديو داخل الوحدة (نفس شكل أوكتوكود) --------------- */
  function stageCard(lesson, unit, index, autoplay) {
    var card = el("article", "video-embed-card");

    var head = el("div", "video-embed-card__head");
    head.innerHTML =
      "<h2>" + esc(lesson.title) + "</h2>" +
      '<span class="chip">' + t("label.lessonChip") + " " +
      String(index + 1).padStart(2, "0") + "</span>";

    var frame = el("div", "video-embed-card__frame");
    var iframe = document.createElement("iframe");
    iframe.src = EMBED + lesson.id + "?rel=0&modestbranding=1" + (autoplay ? "&autoplay=1" : "");
    iframe.title = lesson.title;
    iframe.allow =
      "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
    iframe.allowFullscreen = true;
    iframe.loading = "lazy";
    frame.appendChild(iframe);

    var link = el("a", "video-embed-card__link");
    link.href = SHORT + lesson.id;
    link.target = "_blank";
    link.rel = "noopener";
    link.innerHTML = ICONS.external + "<span>" + t("label.watchOnYt") + "</span>";

    card.appendChild(head);
    card.appendChild(frame);
    card.appendChild(link);
    return card;
  }

  /* ------------------------- صفحة الوحدة ------------------------- */
  var unitState = { unit: null, lessons: [], current: 0, sync: null };

  function initUnitPage() {
    var root = $("#unit-root");
    if (!root) return;

    var params = new URLSearchParams(window.location.search);
    var unit = unitById(params.get("id")) || D.units[0];
    if (!unit) {
      root.innerHTML = '<div class="empty">' + t("label.empty") + "</div>";
      return;
    }

    unitState.unit = unit;
    unitState.lessons = unit.lessons || [];

    var startId = params.get("l");
    unitState.current = 0;
    if (startId) {
      unitState.lessons.forEach(function (lesson, i) {
        if (lesson.id === startId) unitState.current = i;
      });
    }

    var titleEl = $("#unit-title");
    if (titleEl) titleEl.textContent = unit.title;
    var crumb = $("#unit-crumb");
    if (crumb) crumb.textContent = unit.title;
    var kind = $("#unit-kind");
    if (kind) kind.textContent = unit.kind || "سلسلة";
    var sub = $("#unit-sub");
    if (sub) {
      sub.textContent = unit.desc || t("page.unitsSub");
    }
    var count = $("#unit-count");
    if (count) {
      count.textContent = plural("count.lessons", unitState.lessons.length, num(unitState.lessons.length) + " درس") + (totalDuration(unit) ? " • " + totalDuration(unit) : "");
    }

    var playerBox = $("#unit-player");
    var listBox = $("#unit-lessons");
    var panelCount = $("#unit-panel-count");
    if (panelCount) panelCount.textContent = plural("count.lessons", unitState.lessons.length, num(unitState.lessons.length) + " " + t("label.lessons"));

    unitState.sync = function () {
      var prev = $("#unit-prev");
      var next = $("#unit-next");
      var now = $("#unit-now");
      var nowTitle = $("#unit-now-title");
      if (prev) prev.disabled = unitState.current <= 0;
      if (next) next.disabled = unitState.current >= unitState.lessons.length - 1;
      if (now) now.textContent = t("label.lessonOf", { a: num(unitState.current + 1), b: num(unitState.lessons.length) });
      if (nowTitle) nowTitle.textContent = unitState.lessons[unitState.current].title;
    };

    function select(index, autoplay) {
      unitState.current = index;
      var lesson = unitState.lessons[index];
      playerBox.innerHTML = "";
      playerBox.appendChild(stageCard(lesson, unit, index, autoplay));

      Array.prototype.forEach.call(listBox.children, function (node, i) {
        node.classList.toggle("is-active", i === index);
      });

      try {
        window.localStorage.setItem(
          "ht:lastLesson",
          JSON.stringify({
            unit: unit.id,
            lesson: lesson.id,
            unitTitle: unit.title,
            lessonTitle: lesson.title,
            index: index,
            at: Date.now()
          })
        );
      } catch (e) {}

      try {
        window.history.replaceState(
          null,
          "",
          "unit.html?id=" + encodeURIComponent(unit.id) + "&l=" + encodeURIComponent(lesson.id)
        );
      } catch (e) {}

      if (unitState.sync) unitState.sync();
    }

    listBox.innerHTML = "";
    unitState.lessons.forEach(function (lesson, index) {
      var item = el("button", "lesson");
      item.type = "button";
      item.innerHTML =
        '<span class="lesson__num">' + num(index + 1) + "</span>" +
        '<span class="lesson__title">' + esc(lesson.title) + "</span>" +
        '<span class="lesson__dur">' + esc(lesson.duration || "") + "</span>";
      item.addEventListener("click", function () {
        select(index, true);
        if (window.innerWidth < 1080) {
          var top = playerBox.getBoundingClientRect().top + window.scrollY - 90;
          window.scrollTo({ top: top, behavior: "smooth" });
        }
      });
      listBox.appendChild(item);
    });

    select(unitState.current, false);

    var prev = $("#unit-prev");
    var next = $("#unit-next");
    if (prev) {
      prev.addEventListener("click", function () {
        if (unitState.current > 0) select(unitState.current - 1, true);
      });
    }
    if (next) {
      next.addEventListener("click", function () {
        if (unitState.current < unitState.lessons.length - 1) select(unitState.current + 1, true);
      });
    }
  }

  /* ------------------------- الوحدات ------------------------- */
  /* ---------- زر «أكمل من حيث توقفت» ---------- */
  function initContinue() {
    var btn = document.getElementById("continue-btn");
    if (!btn) return;
    var saved = null;
    try {
      saved = JSON.parse(window.localStorage.getItem("ht:lastLesson") || "null");
    } catch (e) {
      saved = null;
    }
    if (!saved || !saved.unit) return;
    btn.href =
      "unit.html?id=" + encodeURIComponent(saved.unit) +
      (saved.lesson ? "&l=" + encodeURIComponent(saved.lesson) : "");
    btn.title = saved.lessonTitle || "";
    btn.hidden = false;
  }

  /* ---------- بحث ذكي بالكلمات المفتاحية (أوفلاين) ---------- */
  var SEARCH_STOP = ("في من عن هل إيه ايه ليه كيف ما لماذا ال التي الذي التي هذا هذه ذلك تلك " +
    "أن ان إن او أو ثم قد كان كانت يكون تكون هو هي هم انا أنا انت أنت نحن مع على إلى الى " +
    "و يا اي أي كل بعض عند لدي لدى بين حتى لكن بل لم لن لا نعم ليس غير سوى منذ خلال بعد قبل " +
    "اذا إذا ماذا متى اين أين مَن منْ the a an of to in on for and or is are was were what why how").split(" ");

  function normAr(str) {
    return String(str || "")
      .replace(/[\u064B-\u0652\u0670\u0640]/g, "")
      .replace(/[أإآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ؤ/g, "و").replace(/ئ/g, "ي")
      .replace(/ة/g, "ه")
      .toLowerCase();
  }

  function stem(word) {
    var w = normAr(word);
    if (w.length > 4 && /^(ال|وال|بال|كال|فال|لل)/.test(w)) w = w.replace(/^(وال|بال|كال|فال|ال|لل)/, "");
    if (w.length > 4 && /^(و|ف|ب|ك|ل|ي|ت|ن|ا)/.test(w)) w = w.slice(1);
    w = w.replace(/(ات|ون|ين|ان|ها|هم|نا|ية|يه|ه|ي|ت)$/, "");
    return w;
  }

  function keywords(query) {
    var words = normAr(query).split(/[^\u0621-\u064Aa-z0-9]+/).filter(Boolean);
    var out = [];
    words.forEach(function (w) {
      if (w.length < 2) return;
      if (SEARCH_STOP.indexOf(w) !== -1) return;
      var st = stem(w);
      if (st.length < 2 || SEARCH_STOP.indexOf(st) !== -1) return;
      if (out.indexOf(st) === -1) out.push(st);
    });
    return out;
  }

  // ---------- بحث ذكي: BM25 على حقلين + تغطية + مطابقة عبارة ----------
  function tokenize(str) {
    return normAr(str).split(/[^\u0621-\u064Aa-z0-9]+/).filter(function (w) {
      return w.length >= 2 && SEARCH_STOP.indexOf(w) === -1;
    }).map(stem).filter(function (w) { return w.length >= 2 && SEARCH_STOP.indexOf(w) === -1; });
  }

  function countMap(arr) {
    var m = Object.create(null);
    arr.forEach(function (w) { m[w] = (m[w] || 0) + 1; });
    return m;
  }

  function buildRanker(index) {
    var docs = index.map(function (it) {
      var ttl = tokenize(it.t || "");
      var body = tokenize((it.s || "") + " " + (it.t || "") + " " + (it.x || ""));
      return { it: it, tt: countMap(ttl), bt: countMap(body), tl: ttl.length, bl: body.length,
               nt: normAr(it.t || "").replace(/\s+/g, " "), nb: normAr((it.s || "") + " " + (it.t || "") + " " + (it.x || "")).replace(/\s+/g, " ") };
    });
    var N = docs.length, sumT = 0, sumB = 0, df = Object.create(null);
    docs.forEach(function (d) {
      sumT += d.tl; sumB += d.bl;
      var seen = Object.create(null);
      for (var w in d.tt) seen[w] = 1;
      for (var w2 in d.bt) seen[w2] = 1;
      for (var w3 in seen) df[w3] = (df[w3] || 0) + 1;
    });
    var avgT = sumT / N || 1, avgB = sumB / N || 1;

    function idf(w) {
      var d = df[w] || 0;
      return Math.log(1 + (N - d + 0.5) / (d + 0.5));
    }
    function bm25(tf, len, avg, w, k1, b) {
      var f = tf[w] || 0;
      if (!f) return 0;
      return idf(w) * (f * (k1 + 1)) / (f + k1 * (1 - b + b * len / avg));
    }
    return {
      search: function (query) {
        var qNorm = normAr(query).replace(/\s+/g, " ").trim();
        var kws = tokenize(query);
        if (!kws.length) return [];
        var out = [];
        docs.forEach(function (d) {
          var score = 0, hit = 0;
          kws.forEach(function (w) {
            var s = 3.4 * bm25(d.tt, d.tl, avgT, w, 1.3, 0.5) + 1.0 * bm25(d.bt, d.bl, avgB, w, 1.2, 0.75);
            if (s > 0) hit++;
            score += s;
          });
          if (!hit) return;
          var cov = hit / kws.length;
          var phraseT = qNorm.length > 4 && d.nt.indexOf(qNorm) !== -1;
          var phraseB = qNorm.length > 4 && d.nb.indexOf(qNorm) !== -1;
          if (phraseT) score += 9;
          else if (phraseB) score += 3;
          if (kws.length > 1 && cov < 0.5 && !phraseT && !phraseB) return;
          score *= 0.55 + 0.45 * cov;
          if (d.it.k === "unit") score += 1.2;
          if (d.it.k === "book") score += 0.6;
          out.push({ it: d.it, score: score, cov: cov });
        });
        out.sort(function (a, b) { return b.score - a.score || b.cov - a.cov; });
        return out;
      },
      nearest: function (query, limit) {
        var kws = tokenize(query);
        if (!kws.length) return [];
        var out = [];
        docs.forEach(function (d) {
          var hit = 0;
          kws.forEach(function (w) {
            var found = false;
            for (var dw in d.bt) { if (dw.indexOf(w) === 0 || w.indexOf(dw) === 0) { found = true; break; } }
            if (!found) for (var tw in d.tt) { if (tw.indexOf(w) === 0 || w.indexOf(tw) === 0) { found = true; break; } }
            if (found) hit++;
          });
          if (hit) out.push({ it: d.it, score: hit / kws.length });
        });
        out.sort(function (a, b) { return b.score - a.score; });
        return out.slice(0, limit || 4);
      }
    };
  }

  function highlight(title, words) {
    var safe = esc(title);
    var norm = normAr(title);
    if (!words.length || norm.length !== title.length) return safe;
    var marks = [];
    words.forEach(function (w) {
      var i = 0;
      while (w && (i = norm.indexOf(w, i)) !== -1) {
        var before = i === 0 ? " " : norm.charAt(i - 1);
        var after = norm.charAt(i + w.length) || " ";
        if (!/[\u0621-\u064Aa-z0-9]/.test(before) && !/[\u0621-\u064Aa-z0-9]/.test(after)) {
          marks.push([i, i + w.length]);
        }
        i += w.length;
      }
    });
    if (!marks.length) return safe;
    marks.sort(function (a, b) { return a[0] - b[0]; });
    var merged = [], cur = marks[0].slice();
    for (var i = 1; i < marks.length; i++) {
      if (marks[i][0] <= cur[1]) cur[1] = Math.max(cur[1], marks[i][1]);
      else { merged.push(cur); cur = marks[i].slice(); }
    }
    merged.push(cur);
    var outStr = "", pos = 0;
    merged.forEach(function (m) {
      outStr += esc(title.slice(pos, m[0])) + "<mark>" + esc(title.slice(m[0], m[1])) + "</mark>";
      pos = m[1];
    });
    return outStr + esc(title.slice(pos));
  }

  function initHeroSearch() {
    var form = document.getElementById("hero-search");
    var input = document.getElementById("hero-search-input");
    var box = document.getElementById("hero-search-results");
    if (!form || !input || !box) return;
    var ranker = null;
    var active = -1;

    function typeLabel(k) {
      if (k === "faq") return t("search.typeFaq");
      return k === "video" ? t("search.typeVideo") : k === "book" ? t("search.typeBook") : t("search.typeUnit");
    }
    function faqItems() {
      var lang = document.documentElement.lang || "ar";
      var dict = (window.HT_I18N_DATA || {})[lang] || (window.HT_I18N_DATA || {}).ar || {};
      var out = [];
      for (var i = 1; i <= 8; i++) {
        var q = dict["home.faq" + i + "q"];
        var a = dict["home.faq" + i + "a"];
        if (q) out.push({ k: "faq", id: "faq" + i, t: q, s: a || "" });
      }
      return out;
    }
    var faqRanker = null, faqRankerLang = "";
    function getRanker() {
      var lang = document.documentElement.lang || "ar";
      if (!faqRanker || faqRankerLang !== lang) {
        faqRanker = buildRanker((window.HT_SEARCH_INDEX || []).concat(faqItems()));
        faqRankerLang = lang;
      }
      return faqRanker;
    }
    function href(it) {
      if (it.k === "faq") return "index.html#faq";
      if (it.k === "book") return "books.html";
      if (it.k === "video") return "unit.html?id=" + encodeURIComponent(it.u) + "&l=" + encodeURIComponent(it.id);
      return "unit.html?id=" + encodeURIComponent(it.id);
    }
    function row(it, kws) {
      var title = it.t;
      var sub = it.s || "";
      if (it.k === "book") {
        title = tk("b." + it.id, it.t);
        sub = it.c ? tk("c." + it.c, it.c) : "";
      } else if (it.k === "unit") {
        title = tk("u." + it.id, it.t);
        sub = it.s ? tk("ud." + it.id, it.s) : "";
      }
      return '<a class="search-item" href="' + href(it) + '">' +
        '<span class="search-item__type">' + typeLabel(it.k) + "</span>" +
        '<span class="search-item__body"><span class="search-item__title">' + highlight(title, kws) + "</span>" +
        (sub ? '<span class="search-item__sub">' + esc(String(sub).slice(0, 90)) + "</span>" : "") +
        "</span></a>";
    }
    function close() {
      box.hidden = true;
      box.innerHTML = "";
      active = -1;
      document.body.classList.remove("search-open");
    }

    function rawWords(q) {
      return normAr(q).split(/[^\u0621-\u064Aa-z0-9]+/).filter(function (w) {
        return w.length >= 2 && SEARCH_STOP.indexOf(w) === -1;
      });
    }

    function run(q) {
      var kws = tokenize(q);
      var hlWords = rawWords(q);
      box.hidden = false;
      if (!kws.length) {
        box.innerHTML = '<p class="search-empty">' + t("search.typeMore") + "</p>";
        return;
      }
      var ranker2 = getRanker();
      var res = ranker2.search(q);
      if (!res.length) {
        var near = ranker2.nearest(q, 4);
        box.innerHTML = '<div class="search-results__head"><h2 class="search-results__title">' + t("search.heading") + "</h2></div>" +
          '<p class="search-empty">' + t("search.noResults") + "</p>" +
          (near.length ? '<p class="search-hint">' + t("search.tryThese") + "</p>" +
            '<div class="search-list">' + near.map(function (r) { return row(r.it, []); }).join("") + "</div>" : "");
        return;
      }
      var total = res.length;
      var shown = Math.min(total, 5);
      var countTxt = total > 5
        ? t("search.nearestOf").replace("{n}", num(shown)).replace("{total}", num(total))
        : num(total) + " " + t("search.results");
      box.innerHTML = '<div class="search-results__head">' +
          '<h2 class="search-results__title">' + t("search.heading") + "</h2>" +
          '<span class="result-count">' + countTxt + "</span></div>" +
        '<div class="search-list">' + res.slice(0, 5).map(function (r) { return row(r.it, hlWords); }).join("") + "</div>";
      active = -1;
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var items = box.querySelectorAll(".search-item");
      if (active >= 0 && items[active]) { window.location.href = items[active].getAttribute("href"); return; }
      run(input.value);
      if (!box.hidden) {
        var top = form.getBoundingClientRect().top + window.pageYOffset - 84;
        window.scrollTo({ top: top, behavior: "smooth" });
        box.setAttribute("tabindex", "-1");
        box.focus({ preventScroll: true });
      }
    });
    input.addEventListener("input", function () {
      if (input.value.trim().length >= 2) run(input.value);
      else close();
    });
    input.addEventListener("keydown", function (e) {
      var items = box.querySelectorAll(".search-item");
      if (!items.length) return;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        active += e.key === "ArrowDown" ? 1 : -1;
        if (active < 0) active = items.length - 1;
        if (active >= items.length) active = 0;
        for (var i = 0; i < items.length; i++) items[i].classList.toggle("is-active", i === active);
        items[active].scrollIntoView({ block: "nearest" });
      } else if (e.key === "Escape") {
        close();
      }
    });
    document.addEventListener("click", function (e) {
      if (!form.contains(e.target) && !box.contains(e.target)) close();
    });
  }

  function initUnitsPage() {
    var grid = $("#units-grid");
    if (!grid) return;

    var chips = $("#units-chips");
    var search = $("#units-search");
    var count = $("#units-count");
    var kinds = [];
    D.units.forEach(function (u) {
      var k = u.kind || "سلسلة";
      if (kinds.indexOf(k) === -1) kinds.push(k);
    });

    var state = { kind: "all", q: "" };

    var SECTIONS = [
      { id: "debates", key: "sections.debates" },
      { id: "podcast", key: "sections.podcast" },
      { id: "series", key: "sections.series" }
    ];

    function matches(u) {
      if (state.kind !== "all" && (u.kind || "سلسلة") !== state.kind) return false;
      if (state.q && (u.title + " " + (u._arTitle || "") + " " + (u.desc || "") + " " + (u._arDesc || "")).indexOf(state.q) === -1) return false;
      return true;
    }

    function render() {
      var list = D.units.filter(matches);
      grid.innerHTML = "";
      if (!list.length) grid.appendChild(el("div", "empty", t("label.empty")));

      SECTIONS.forEach(function (section) {
        var inSection = list.filter(function (u) {
          return (u.section || "series") === section.id;
        });
        if (!inSection.length) return;

        var block = el("section", "section-block");
        var head = el("div", "section-block__head");
        head.innerHTML =
          "<h2>" + t(section.key) + "</h2>" +
          '<span class="section-block__count">' + plural("count.units", inSection.length, num(inSection.length) + " " + t("label.units")) + "</span>";
        var inner = el("div", "grid grid-3");
        inSection.forEach(function (u) {
          var idx = D.units.indexOf(u);
          inner.appendChild(unitCard(u, idx));
        });
        block.appendChild(head);
        block.appendChild(inner);
        grid.appendChild(block);
      });

      if (count) count.textContent = plural("count.units", list.length, num(list.length) + " وحدة");
    }

    if (chips) {
      chips.innerHTML = "";
      var all = el("button", "filter-chip is-active", t("label.all"));
      all.type = "button";
      all.addEventListener("click", function () {
        state.kind = "all";
        Array.prototype.forEach.call(chips.children, function (c) {
          c.classList.toggle("is-active", c === all);
        });
        render();
      });
      chips.appendChild(all);
      kinds.forEach(function (k) {
        var chip = el("button", "filter-chip", k);
        chip.type = "button";
        chip.addEventListener("click", function () {
          state.kind = k;
          Array.prototype.forEach.call(chips.children, function (c) {
            c.classList.toggle("is-active", c === chip);
          });
          render();
        });
        chips.appendChild(chip);
      });
    }

    if (search) {
      search.addEventListener("input", function () {
        state.q = search.value.trim();
        render();
      });
    }
    render();
  }

  /* ------------------------- كل الفيديوهات ------------------------- */
  function initVideosPage() {
    var grid = $("#videos-grid");
    if (!grid) return;

    var search = $("#videos-search");
    var select = $("#videos-unit");
    var count = $("#videos-count");
    var moreWrap = $("#videos-more");
    var PAGE = 48;
    var shown = PAGE;
    var state = { unit: "all", q: "" };

    function filtered() {
      return D.videos.filter(function (v) {
        if (state.unit !== "all" && v.unit !== state.unit) return false;
        if (state.q && v.title.indexOf(state.q) === -1) return false;
        return true;
      });
    }

    function render() {
      var list = filtered();
      grid.innerHTML = "";
      if (!list.length) grid.appendChild(el("div", "empty", t("label.empty")));
      list.slice(0, shown).forEach(function (v) {
        grid.appendChild(videoCard(v));
      });
      if (count) count.textContent = plural("count.videos", list.length, num(list.length) + " فيديو");
      if (moreWrap) {
        moreWrap.innerHTML = "";
        if (list.length > shown) {
          var btn = el("button", "btn btn--outline", t("label.showMore") + " (" + num(list.length - shown) + ")");
          btn.type = "button";
          btn.addEventListener("click", function () {
            shown += PAGE;
            render();
          });
          moreWrap.appendChild(btn);
        }
      }
    }

    if (select) {
      select.innerHTML = "";
      var allOpt = document.createElement("option");
      allOpt.value = "all";
      allOpt.textContent = t("label.allUnits");
      select.appendChild(allOpt);
      D.units.forEach(function (u) {
        var opt = document.createElement("option");
        opt.value = u.id;
        opt.textContent = u.title + " (" + (u.lessons || []).length + ")";
        select.appendChild(opt);
      });
      select.addEventListener("change", function () {
        state.unit = select.value;
        shown = PAGE;
        render();
      });
    }

    if (search) {
      search.addEventListener("input", function () {
        state.q = search.value.trim();
        shown = PAGE;
        render();
      });
    }
    render();
  }

  /* ------------------------- الكتب ------------------------- */
  function initBooksPage() {
    var grid = $("#books-grid");
    if (!grid) return;

    var chips = $("#books-chips");
    var search = $("#books-search");
    var count = $("#books-count");
    var cats = [];
    D.books.forEach(function (b) {
      if (cats.indexOf(b.category) === -1) cats.push(b.category);
    });
    var state = { cat: "all", q: "" };

    function render() {
      var list = D.books.filter(function (b) {
        if (state.cat !== "all" && b.category !== state.cat) return false;
        if (state.q && (b.title + " " + (b._arTitle || "") + " " + (b.desc || "") + " " + (b.category || "") + " " + (b._arCat || "")).indexOf(state.q) === -1) return false;
        return true;
      });
      grid.innerHTML = "";
      if (!list.length) grid.appendChild(el("div", "empty", t("label.empty")));
      list.forEach(function (b) {
        grid.appendChild(bookCard(b));
      });
      if (count) count.textContent = plural("count.books", list.length, num(list.length) + " كتاب");
    }

    if (chips) {
      chips.innerHTML = "";
      var all = el("button", "filter-chip is-active", t("label.all"));
      all.type = "button";
      all.addEventListener("click", function () {
        state.cat = "all";
        Array.prototype.forEach.call(chips.children, function (c) {
          c.classList.toggle("is-active", c === all);
        });
        render();
      });
      chips.appendChild(all);
      cats.forEach(function (c) {
        var chip = el("button", "filter-chip", c);
        chip.type = "button";
        chip.addEventListener("click", function () {
          state.cat = c;
          Array.prototype.forEach.call(chips.children, function (node) {
            node.classList.toggle("is-active", node === chip);
          });
          render();
        });
        chips.appendChild(chip);
      });
    }

    if (search) {
      search.addEventListener("input", function () {
        state.q = search.value.trim();
        render();
      });
    }
    render();
  }

  /* ------------------------- صفحات الأقسام ------------------------- */
  function fillTopic(config) {
    var grid = $(config.grid);
    if (!grid) return;
    var list = D.videos.filter(function (v) {
      return config.re.test(v.title);
    });
    var count = $(config.count);
    if (count) count.textContent = plural(config.pluralKey || "count.videos", list.length, num(list.length) + " " + config.label);
    grid.innerHTML = "";
    if (!list.length) grid.appendChild(el("div", "empty", t("label.empty")));
    list.forEach(function (v) {
      grid.appendChild(videoCard(v));
    });
  }

  function fillSectionUnits(selector, kinds) {
    var box = $(selector);
    if (!box) return;
    box.innerHTML = "";
    var list = D.units.filter(function (u) {
      return kinds.indexOf(u.kind) !== -1;
    });
    list.forEach(function (u, i) {
      box.appendChild(unitCard(u, i));
    });
  }

  /* ------------------------- الرئيسية ------------------------- */
  function initHome() {
    var unitsGrid = $("#home-units");
    if (unitsGrid) {
      unitsGrid.innerHTML = "";
      D.units
        .slice()
        .sort(function (a, b) {
          return (b.lessons || []).length - (a.lessons || []).length;
        })
        .slice(0, 6)
        .forEach(function (u, i) {
          unitsGrid.appendChild(unitCard(u, i));
        });
    }

    var videosGrid = $("#home-videos");
    if (videosGrid) {
      videosGrid.innerHTML = "";
      D.videos.slice(0, 6).forEach(function (v) {
        videosGrid.appendChild(videoCard(v));
      });
    }

    var booksGrid = $("#home-books");
    if (booksGrid) {
      booksGrid.innerHTML = "";
      D.books.slice(0, 4).forEach(function (b) {
        booksGrid.appendChild(bookCard(b));
      });
    }
  }


  /* ------------------------- صفحة الفيديو ------------------------- */
  function normAr(str) {
    return String(str || "")
      .replace(/[\u064B-\u0652\u0670\u06D6-\u06ED]/g, "")
      .replace(/[\u0622\u0623\u0625\u0671]/g, "\u0627")
      .replace(/\u0649/g, "\u064A")
      .replace(/\u0629/g, "\u0647")
      .replace(/\u0624/g, "\u0648")
      .replace(/\u0626/g, "\u064A")
      .replace(/[^\u0621-\u064A0-9a-zA-Z ]+/g, " ")
      .replace(/\s+/g, " ")
      .trim();
  }
  var BOOK_STOP = { "من":1,"في":1,"على":1,"عن":1,"الى":1,"إلى":1,"ال":1,"هل":1,"ما":1,"هو":1,"هي":1,"مع":1,"او":1,"أو":1,"و":1,"the":1,"and":1,"of":1,"a":1 };

  function relatedBook(video, unit) {
    var src = normAr((video.title || "") + " " + (unit ? unit.title : ""));
    var tokens = src.split(" ").filter(function (w) {
      return w.length > 3 && !BOOK_STOP[w];
    });
    if (!tokens.length) return D.books[0] || null;
    var best = null, bestScore = 0;
    D.books.forEach(function (b) {
      var hay = normAr(b.title + " " + (b.desc || ""));
      var score = 0;
      tokens.forEach(function (w) {
        if (hay.indexOf(w) !== -1) score += w.length >= 6 ? 2 : 1;
      });
      if (score > bestScore) { bestScore = score; best = b; }
    });
    return best || D.books[0] || null;
  }

  function initVideoPage() {
    var root = $("#video-root");
    if (!root) return;

    var params = new URLSearchParams(window.location.search);
    var id = params.get("id") || "";
    var video = null;
    D.videos.forEach(function (v) { if (v.id === id) video = v; });
    if (!video) video = D.videos[0];
    if (!video) return;

    var unit = video.unit ? unitById(video.unit) : null;
    var lessons = unit ? unit.lessons || [] : [];
    var idx = -1;
    lessons.forEach(function (l, i) { if (l.id === video.id) idx = i; });

    document.title = video.title + " — د. هيثم طلعت";

    // المشغّل
    var stage = $("#video-stage");
    stage.innerHTML = "";
    stage.appendChild(stageCard(video, unit, idx < 0 ? 0 : idx, false));

    // العنوان والمعلومات
    $("#video-title").textContent = video.title;

    var meta = $("#video-meta");
    var metaBits = [];
    if (unit) {
      metaBits.push('<a class="chip" href="unit.html?id=' + encodeURIComponent(unit.id) + '">' + esc(unit.title) + "</a>");
      if (idx >= 0) metaBits.push('<span class="video-page__num" dir="ltr">' + String(idx + 1).padStart(2, "0") + " / " + lessons.length + "</span>");
    }
    if (video.duration) metaBits.push("<span>" + esc(video.duration) + "</span>");
    if (video.views) metaBits.push("<span>" + esc(viewsText(video.views)) + "</span>");
    if (video.when) metaBits.push("<span>" + esc(whenText(video.when)) + "</span>");
    meta.innerHTML = metaBits.join('<span class="dot" aria-hidden="true">·</span>');

    // أزرار التنقل
    var crumb = $("#video-crumb-unit");
    if (crumb) {
      if (unit) {
        crumb.textContent = unit.title;
        crumb.href = "unit.html?id=" + encodeURIComponent(unit.id);
      } else {
        crumb.textContent = t("nav.videos");
        crumb.href = "videos.html";
      }
    }

    var actions = $("#video-actions");
    actions.innerHTML = "";
    if (idx > 0) {
      var prev = el("a", "btn btn--ghost btn--sm");
      prev.href = "video.html?id=" + encodeURIComponent(lessons[idx - 1].id);
      prev.innerHTML = ICONS.arrow + "<span>" + t("label.prev") + "</span>";
      actions.appendChild(prev);
    }
    if (idx >= 0 && idx < lessons.length - 1) {
      var next = el("a", "btn btn--primary btn--sm");
      next.href = "video.html?id=" + encodeURIComponent(lessons[idx + 1].id);
      next.innerHTML = "<span>" + t("label.next") + "</span>" + ICONS.arrow;
      actions.appendChild(next);
    }
    if (unit) {
      var openUnit = el("a", "btn btn--ghost btn--sm");
      openUnit.href = "unit.html?id=" + encodeURIComponent(unit.id) + "&l=" + encodeURIComponent(video.id);
      openUnit.innerHTML = "<span>" + t("label.openUnit") + "</span>";
      actions.appendChild(openUnit);
    }

    // المزيد من الوحدة نفسها
    var relBox = $("#video-related");
    relBox.innerHTML = "";
    var pool = lessons.filter(function (l) { return l.id !== video.id; });
    if (!pool.length) {
      pool = D.videos.filter(function (v) { return v.id !== video.id; }).slice(0, 6);
    }
    pool.slice(0, 8).forEach(function (l) {
      var row = el("a", "side-item");
      row.href = "video.html?id=" + encodeURIComponent(l.id);
      row.innerHTML =
        '<span class="side-item__thumb"><img src="assets/img/thumbs/' + esc(l.id) + '.jpg" alt="" loading="lazy" decoding="async"></span>' +
        '<span class="side-item__body"><span class="side-item__title">' + esc(l.title) + "</span>" +
        (l.duration ? '<span class="side-item__meta">' + esc(l.duration) + "</span>" : "") +
        "</span>";
      relBox.appendChild(row);
    });

    // فصل قريب الصلة
    var bookBox = $("#video-book");
    bookBox.innerHTML = "";
    var book = relatedBook(video, unit);
    if (book) {
      var bcard = el("a", "side-book__card");
      bcard.href = "books.html?q=" + encodeURIComponent(book.title);
      bcard.innerHTML =
        '<span class="side-book__cover"><img class="' + (book.light ? "is-light" : "") + '" src="assets/img/covers/' + esc(book.id) + '.jpg" alt="" loading="lazy" decoding="async" onerror="this.remove()"></span>' +
        '<span class="side-book__body"><span class="side-book__title">' + esc(book.title) + "</span>" +
        (book.desc ? '<span class="side-book__desc">' + esc(book.desc.slice(0, 110)) + "…</span>" : "") +
        '<span class="side-book__go">' + t("nav.books") + " " + ICONS.arrow + "</span></span>";
      bookBox.appendChild(bcard);
    }
  }

  /* ------------------------- التشغيل ------------------------- */
  // عدادات الأقسام في الرئيسية («35 وحدة»، «27 كتاب»...) بلغة الواجهة
  function fillCounts() {
    document.querySelectorAll("[data-count]").forEach(function (node) {
      var n = parseInt(node.getAttribute("data-count"), 10) || 0;
      var key = node.getAttribute("data-count-key") || "";
      var fallback = node.textContent || num(n);
      if (key && /^count\./.test(key)) node.textContent = plural(key, n, fallback);
      else node.textContent = key ? tf(key, { n: num(n) }, fallback) : num(n);
    });
  }

  function boot() {
    localizeData();
    fillCounts();
    initHome();
    initUnitPage();
    initContinue();
    initHeroSearch();
    initUnitsPage();
    initVideosPage();
    initBooksPage();
    initVideoPage();

    var page = document.body.getAttribute("data-page");
    if (page === "debates") {
      fillTopic({ grid: "#debates-grid", count: "#debates-count", label: t("label.video"), re: /مناظرة|مواجهة|تحدى|تحدي|يتحدى/ });
    }
    if (page === "shubuhat") {
      fillTopic({ grid: "#shubuhat-grid", count: "#shubuhat-count", label: t("label.lesson"), re: /شبهة|شبهات/ });
      fillSectionUnits("#shubuhat-units", ["رد وشبهات"]);
    }
  }

  // إعادة رسم المحتوى عند تغيير اللغة — مرة واحدة لكل تغيير فعلي
  var renderedLang = window.HT_I18n ? window.HT_I18n.getLang() : "ar";
  window.addEventListener("ht:langchange", function () {
    var lang = window.HT_I18n ? window.HT_I18n.getLang() : "ar";
    if (lang === renderedLang) return;
    renderedLang = lang;
    localizeData();
    boot();
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
