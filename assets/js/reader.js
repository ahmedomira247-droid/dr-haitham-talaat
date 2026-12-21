/* ==========================================================================
   reader.js — قارئ الكتب داخل المنصة (pdf.js محلي، بلا أي طلب خارجي للمكتبة)
   الصفحات متصلة في عمود واحد: تمرير واحد متواصل بلا snap ولا انتقالات.
   ========================================================================== */
(function () {
  "use strict";

  var root = document.getElementById("reader-root");
  if (!root) return;

  var DATA = window.HT_DATA || { books: [] };
  var BOOKS = DATA.books || [];

  var params = new URLSearchParams(window.location.search);
  var bookId = params.get("id") || "";
  var book = null;
  BOOKS.forEach(function (b) { if (String(b.id) === String(bookId)) book = b; });
  if (!book) book = BOOKS[0];
  if (!book) return;

  var stage = document.getElementById("reader-stage");
  var pagesEl = document.getElementById("reader-pages");
  var status = document.getElementById("reader-status");
  var pageInput = document.getElementById("reader-page");
  var totalEl = document.getElementById("reader-total");
  var btnPrev = document.getElementById("reader-prev");
  var btnNext = document.getElementById("reader-next");
  var btnIn = document.getElementById("reader-zoom-in");
  var btnOut = document.getElementById("reader-zoom-out");
  var btnFit = document.getElementById("reader-fit");
  var dl = document.getElementById("reader-download");

  document.title = book.title + " — د. هيثم طلعت";
  document.getElementById("reader-title").textContent = book.title;
  if (book.pdf) dl.href = book.pdf;

  if (!window.pdfjsLib) {
    status.textContent = "تعذّر تحميل القارئ.";
    return;
  }
  window.pdfjsLib.GlobalWorkerOptions.workerSrc = "assets/vendor/pdfjs/pdf.worker.min.js";

  var pdf = null;
  var numPages = 0;
  var zoom = 1;
  var baseWidth = 0;
  var current = 1;
  var ratios = [];      // height / width لكل صفحة
  var pages = [];       // { el, canvas, rendered, rendering, zoom, w, h }
  var tasks = {};       // مهام الرسم الجارية لكل صفحة
  var RENDER_AHEAD = 3; // صفحات تُرسم قبل/بعد الصفحة الحالية
  var KEEP = 8;         // صفحات محفوظة في الذاكرة قبل الإفراج

  function fail() {
    status.hidden = false;
    status.setAttribute("data-i18n", "reader.error");
    status.textContent = (window.HT_I18n && window.HT_I18n.t)
      ? window.HT_I18n.t("reader.error")
      : "تعذّر تحميل الكتاب الآن. يمكنك تنزيل نسخة PDF وقراءتها.";
    pagesEl.hidden = true;
  }

  function measureBase() {
    var w = pagesEl.clientWidth || stage.clientWidth - 24;
    baseWidth = Math.max(160, w - 2);
  }

  function ratioOf(i) { return ratios[i] || ratios[0] || 1.4142; }

  function layoutPage(i) {
    var p = pages[i];
    if (!p) return;
    var w = Math.max(1, Math.floor(baseWidth * zoom));
    var h = Math.max(1, Math.round(w * ratioOf(i)));
    p.w = w;
    p.h = h;
    p.el.style.width = w + "px";
    p.el.style.height = h + "px";
    p.canvas.style.width = w + "px";
    p.canvas.style.height = h + "px";
  }

  function layoutAll() { for (var i = 0; i < pages.length; i++) layoutPage(i); }

  // تعويض فرق ارتفاع صفحة فوق الشاشة حتى لا يقفز المحتوى تحت المستخدم
  function nudge(delta) {
    if (!delta) return;
    if (stageIsScroller()) stage.scrollTop += delta;
    else window.scrollBy(0, delta);
  }

  function buildPages() {
    pagesEl.innerHTML = "";
    pages = [];
    for (var i = 0; i < numPages; i++) {
      var el = document.createElement("div");
      el.className = "reader__page";
      var cv = document.createElement("canvas");
      cv.setAttribute("aria-label", (i + 1));
      el.appendChild(cv);
      pagesEl.appendChild(el);
      pages.push({ el: el, canvas: cv, rendered: false, rendering: false, zoom: 0, w: 0, h: 0 });
    }
    layoutAll();
    measureAll();
  }

  // أبعاد الصفحات كلها في الخلفية: يخلّي ارتفاعات الصفحات مضبوطة، فالانتقال لأي صفحة دقيق
  function measureAll() {
    var i = 0;
    function step() {
      if (!pdf || i >= numPages) return;
      for (var n = 0; n < 6 && i < numPages; n++) measurePage(i++);
      setTimeout(step, 24);
    }
    step();
  }

  function measurePage(i) {
    if (ratios[i]) return;
    pdf.getPage(i + 1).then(function (page) {
      if (ratios[i]) return;
      var vp1 = page.getViewport({ scale: 1 });
      var r = vp1.height / vp1.width;
      ratios[i] = r;
      var p = pages[i];
      if (!p || !p.w) return;
      var newH = Math.round(p.w * r);
      if (Math.abs(newH - p.h) > 1) {
        var delta = newH - p.h;
        layoutPage(i);
        if (p.el.offsetTop + p.h < viewWindow().top) nudge(delta);
      }
    }, function () {});
  }

  function release(i) {
    var p = pages[i];
    if (!p || (!p.rendered && !p.rendering)) return;
    if (tasks[i]) { try { tasks[i].cancel(); } catch (e) {} tasks[i] = null; }
    p.rendered = false;
    p.rendering = false;
    p.zoom = 0;
    p.canvas.width = 0;
    p.canvas.height = 0;
    p.canvas.style.width = p.w + "px";
    p.canvas.style.height = p.h + "px";
  }

  function renderPage(i) {
    var p = pages[i];
    if (!p) return;
    if (p.rendering) return;
    if (p.rendered && p.zoom === zoom) return;

    p.rendering = true;
    var zoomAt = zoom;

    pdf.getPage(i + 1).then(function (page) {
      var vp1 = page.getViewport({ scale: 1 });
      var r = vp1.height / vp1.width;
      if (!ratios[i] || Math.abs(ratios[i] - r) > 0.0005) {
        ratios[i] = r;
        var newH = Math.round(p.w * r);
        if (p.h && Math.abs(newH - p.h) > 1) {
          var delta = newH - p.h;
          layoutPage(i);
          if (p.el.offsetTop + p.h < viewWindow().top) nudge(delta);
        }
      }

      var fit = (baseWidth * zoomAt) / vp1.width;
      var vp = page.getViewport({ scale: fit });
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      var cv = p.canvas;
      cv.width = Math.floor(vp.width * dpr);
      cv.height = Math.floor(vp.height * dpr);
      cv.style.width = Math.floor(vp.width) + "px";
      cv.style.height = Math.floor(vp.height) + "px";

      var ctx = cv.getContext("2d");
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(0, 0, vp.width, vp.height);

      var task = page.render({ canvasContext: ctx, viewport: vp });
      tasks[i] = task;
      return task.promise.then(function () {
        tasks[i] = null;
        p.rendered = true;
        p.rendering = false;
        p.zoom = zoomAt;
        status.hidden = true;
      }, function () {
        tasks[i] = null;
        p.rendering = false;
      });
    }, function () {
      p.rendering = false;
    });
  }

  // هل القارئ نفسه هو الحاوية اللي بتتمرر، ولا الصفحة كلها (الموبايل)؟
  function stageIsScroller() { return stage.scrollHeight > stage.clientHeight + 8; }

  function viewWindow() {
    if (stageIsScroller()) {
      return { top: stage.scrollTop, height: stage.clientHeight };
    }
    var r = stage.getBoundingClientRect();
    var bt = parseFloat(getComputedStyle(stage).borderTopWidth) || 0;
    return { top: -(r.top + bt), height: window.innerHeight || 800 };
  }

  function update() {
    if (!pdf || !pages.length) return;

    var win = viewWindow();
    var top = win.top;
    var vh = win.height;
    var anchor = top + Math.min(vh * 0.35, 320);

    var cur = 0;
    for (var i = 0; i < pages.length; i++) {
      if (pages[i].el.offsetTop <= anchor) cur = i;
      else break;
    }

    current = cur + 1;
    if (document.activeElement !== pageInput) pageInput.value = current;
    btnPrev.disabled = current <= 1;
    btnNext.disabled = current >= numPages;

    var keepFrom = Math.max(0, cur - KEEP);
    var keepTo = Math.min(pages.length - 1, cur + KEEP);
    for (var j = 0; j < pages.length; j++) {
      if (j < keepFrom || j > keepTo) release(j);
    }

    var from = Math.max(0, cur - RENDER_AHEAD);
    var to = Math.min(pages.length - 1, cur + RENDER_AHEAD + 1);
    for (var k = from; k <= to; k++) renderPage(k);
  }

  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(function () { ticking = false; update(); });
  }
  stage.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("scroll", onScroll, { passive: true });
  ["wheel", "touchstart", "touchmove", "mousedown"].forEach(function (ev) {
    stage.addEventListener(ev, markUserScroll, { passive: true });
  });
  window.addEventListener("wheel", markUserScroll, { passive: true });
  window.addEventListener("touchmove", markUserScroll, { passive: true });

  function alignTo(target) {
    var p = pages[target - 1];
    if (!p) return;
    if (stageIsScroller()) {
      stage.scrollTop = Math.max(0, p.el.offsetTop - 6);
    } else {
      var r = stage.getBoundingClientRect();
      var bt = parseFloat(getComputedStyle(stage).borderTopWidth) || 0;
      window.scrollBy(0, p.el.getBoundingClientRect().top - (r.top + bt) - 6);
    }
  }

  var lastUserScroll = 0;
  function markUserScroll() { lastUserScroll = Date.now(); }

  function go(n) {
    if (!pdf || !pages.length) return;
    var target = Math.min(Math.max(1, n), numPages);
    alignTo(target);
    update();
    // محاذاة ثانية بعد ما تُقاس أبعاد الصفحات القريبة، ما دام المستخدم ما مرّرش
    var t0 = Date.now();
    setTimeout(function () {
      if (lastUserScroll > t0) return;
      alignTo(target);
      update();
    }, 420);
  }

  function setZoom(z) {
    var next = Math.min(Math.max(0.5, z), 3);
    if (next === zoom) return;
    var anchorIdx = Math.max(0, current - 1);
    var ap = pages[anchorIdx];
    var win = viewWindow();
    var frac = 0;
    if (ap && ap.h) frac = (win.top - ap.el.offsetTop) / ap.h;

    zoom = next;
    for (var i = 0; i < pages.length; i++) release(i);
    layoutAll();
    if (ap) {
      if (stageIsScroller()) stage.scrollTop = Math.max(0, ap.el.offsetTop + frac * ap.h);
      else go(anchorIdx + 1);
    }
    update();
  }

  function openFrom(sources, i) {
    if (i >= sources.length) { fail(); return; }
    window.pdfjsLib.getDocument({
      url: sources[i],
      withCredentials: false,
      disableFontFace: true,
      useSystemFonts: false,
      cMapUrl: "assets/vendor/pdfjs/cmaps/",
      cMapPacked: true,
      standardFontDataUrl: "assets/vendor/pdfjs/standard_fonts/"
    }).promise.then(function (doc) {
      pdf = doc;
      numPages = doc.numPages;
      totalEl.textContent = numPages;
      pageInput.max = numPages;
      measureBase();
      buildPages();
      status.hidden = true;
      update();
    }, function () { openFrom(sources, i + 1); });
  }

  var LOCAL = (window.HT_BOOK_SOURCES || {})[String(book.id)] || "";
  var SOURCES = [];
  if (LOCAL) SOURCES.push(LOCAL);
  if (book.pdf && book.pdf !== LOCAL) SOURCES.push(book.pdf);
  if (!SOURCES.length) SOURCES.push(book.pdf || "");

  openFrom(SOURCES, 0);

  btnPrev.addEventListener("click", function () { go(current - 1); });
  btnNext.addEventListener("click", function () { go(current + 1); });
  btnIn.addEventListener("click", function () { setZoom(zoom + 0.25); });
  btnOut.addEventListener("click", function () { setZoom(zoom - 0.25); });
  btnFit.addEventListener("click", function () { setZoom(1); });
  pageInput.addEventListener("change", function () { go(parseInt(pageInput.value, 10) || 1); });
  pageInput.addEventListener("keydown", function (e) {
    if (e.key === "Enter") { e.preventDefault(); go(parseInt(pageInput.value, 10) || 1); pageInput.blur(); }
  });

  document.addEventListener("keydown", function (e) {
    if (document.activeElement === pageInput) return;
    var rtl = document.documentElement.getAttribute("dir") === "rtl";
    if (e.key === "ArrowRight") { e.preventDefault(); go(rtl ? current - 1 : current + 1); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); go(rtl ? current + 1 : current - 1); }
    else if (e.key === "+" || e.key === "=") setZoom(zoom + 0.25);
    else if (e.key === "-") setZoom(zoom - 0.25);
  });

  var rt;
  window.addEventListener("resize", function () {
    clearTimeout(rt);
    rt = setTimeout(function () {
      if (!pdf || !pages.length) return;
      var idx = Math.max(0, current - 1);
      var p = pages[idx];
      var win = viewWindow();
      var frac = (p && p.h) ? (win.top - p.el.offsetTop) / p.h : 0;
      measureBase();
      for (var i = 0; i < pages.length; i++) release(i);
      layoutAll();
      if (p) {
        if (stageIsScroller()) stage.scrollTop = Math.max(0, p.el.offsetTop + frac * p.h);
        else go(idx + 1);
      }
      update();
    }, 180);
  });
})();
