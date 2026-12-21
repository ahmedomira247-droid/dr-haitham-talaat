#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني صفحات منصة د. هيثم طلعت (نسخة نظام أوكتوكود)."""
import os, json, re

ROOT = os.path.dirname(os.path.abspath(__file__))
_raw = open(os.path.join(ROOT, "assets/js/data.js"), encoding="utf-8").read()
D = json.loads(_raw.split("window.HT_DATA = ", 1)[1].rstrip().rstrip(";"))

UNITS = D["units"]
VIDEOS = D["videos"]
BOOKS = D["books"]

DEBATES = sum(1 for v in VIDEOS if re.search(r"مناظرة|مواجهة|تحدى|تحدي|يتحدى", v["title"]))
SHUBUHAT = sum(1 for v in VIDEOS if re.search(r"شبهة|شبهات", v["title"]))

NAV = [
    ("index.html", "nav.home", "الرئيسية"),
    ("units.html", "nav.units", "الوحدات"),
    ("debates.html", "nav.debates", "المناظرات"),
    ("shubuhat.html", "nav.shuhat", "الرد على الشبهات"),
    ("books.html", "nav.books", "الكتب"),
    ("videos.html", "nav.videos", "كل الفيديوهات"),
]

EARLY_SCRIPT = """<script>
    (function () {
      try {
        var l = localStorage.getItem("ht.lang") || "ar";
        var rtl = l === "ar" || l === "ur" || l === "fa";
        document.documentElement.lang = l;
        document.documentElement.dir = rtl ? "rtl" : "ltr";
        document.documentElement.setAttribute("data-lang", l);
      } catch (e) {}
    })();
  </script>"""

LANGS_HTML = [
    ("ar", "العربية", "rtl"),
    ("en", "English", "ltr"),
    ("zh", "中文", "ltr"),
    ("ja", "日本語", "ltr"),
    ("ko", "한국어", "ltr"),
    ("fr", "Français", "ltr"),
    ("de", "Deutsch", "ltr"),
    ("bn", "বাংলা", "ltr"),
    ("ur", "اردو", "rtl"),
    ("fa", "فارسی", "rtl"),
    ("id", "Bahasa Indonesia", "ltr"),
    ("tr", "Türkçe", "ltr"),
    ("ms", "Bahasa Melayu", "ltr"),
]

STAR = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M12 2.6l2.5 5.2 5.7.8-4.1 4 1 5.6L12 15.5l-5.1 2.7 1-5.6-4.1-4 5.7-.8L12 2.6z"/>'
    '<path d="M12 15.5v5.9"/></svg>'
)

LOGO_SVG = open("assets/img/logo.svg", encoding="utf-8").read()
LOGO_SVG = LOGO_SVG.replace('<svg ', '<svg class="brand-logo" ', 1)

MENU_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
)


def shell(page, title_key, active, main, desc):
    links = "\n".join(
        '          <li><a href="{href}"{cur} data-i18n="{key}">{label}</a></li>'.format(
            href=href,
            cur=' aria-current="page"' if href == active else "",
            key=key,
            label=label,
        )
        for href, key, label in NAV
    )
    mob = "\n".join(
        '        <li><a href="{href}"{cur} data-i18n="{key}">{label}</a></li>'.format(
            href=href,
            cur=' aria-current="page"' if href == active else "",
            key=key,
            label=label,
        )
        for href, key, label in NAV
    )
    lang_items = "\n".join(
        '            <li><button type="button" role="option" data-set-lang="{code}" lang="{code}" dir="{d}">{name}</button></li>'.format(
            code=c, name=n, d=d) for c, n, d in LANGS_HTML
    )
    extra = ('\n  <script src="assets/vendor/pdfjs/pdf.min.js"></script>'
             '\n  <script src="assets/js/reader.js"></script>') if page == "reader" else ""
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{desc}</title>
  <meta name="description" content="{desc}">
  <link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="assets/img/icon-32.png" sizes="32x32" type="image/png">
  <link rel="icon" href="assets/img/icon-192.png" sizes="192x192" type="image/png">
  <link rel="apple-touch-icon" href="assets/img/icon-180.png">
  <meta name="theme-color" content="#0f0f11">

  {EARLY_SCRIPT}
  <link rel="stylesheet" href="assets/css/fonts.css">
  <link rel="stylesheet" href="assets/css/tokens.css">
  <link rel="stylesheet" href="assets/css/base.css">
  <link rel="stylesheet" href="assets/css/landing.css">
  <link rel="stylesheet" href="assets/css/pages.css">
</head>
<body data-page="{page}" data-page-title="{title_key}">
  <a class="skip-link" href="#main" data-i18n="skip">تجاوز إلى المحتوى</a>

  <header class="site-header">
    <div class="container nav">
      <a class="brand" href="index.html" data-i18n-aria="nav.brandAria">
        <span class="brand__mark" aria-hidden="true">{LOGO_SVG}</span>
        <span class="brand__text">
          <span class="brand__ar" data-i18n="hero.title">د. هيثم طلعت</span>
          <span class="brand__en" aria-hidden="true">Dr. Haitham Talaat</span>
        </span>
      </a>

      <nav aria-label="التنقل الرئيسي" data-i18n-aria="nav.aria">
        <ul class="nav-links">
{links}
        </ul>
      </nav>

      <div class="nav-actions">
        <div class="lang-picker">
          <button class="lang-picker__btn" type="button" id="lang-toggle"
                  aria-haspopup="listbox" aria-expanded="false" aria-controls="lang-menu" data-i18n-aria="nav.langAria">
            <span class="lang-picker__label" id="lang-current">العربية</span>
            <span class="lang-picker__code" id="lang-code" aria-hidden="true">AR</span>
            <svg class="lang-picker__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>
          </button>
          <ul class="lang-menu" id="lang-menu" role="listbox" hidden>
{lang_items}
          </ul>
        </div>
        <a class="btn btn--primary btn--sm" href="units.html" data-i18n="nav.cta">ابدأ بالدروس</a>
        <button class="btn btn--ghost btn--icon btn--sm nav-toggle" id="nav-toggle" type="button"
                aria-controls="mobile-menu" aria-expanded="false" aria-label="فتح القائمة" data-i18n-aria="nav.openMenu">
          {MENU_ICON}
        </button>
      </div>
    </div>
  </header>

  <div class="mobile-menu" id="mobile-menu">
    <ul>
{mob}
    </ul>
    <a class="btn btn--primary" href="units.html" data-i18n="nav.cta">ابدأ بالدروس</a>
    <a class="btn btn--outline" href="books.html" data-i18n="nav.books">الكتب</a>
  </div>

  <main id="main">
{main}
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-social">
        <span class="footer-social__label" data-i18n="footer.follow">تابع الدكتور</span>
        <div class="social-row">
          <a class="social-btn" href="https://www.youtube.com/@dr.haitham_talaat" target="_blank" rel="noopener" aria-label="YouTube" title="YouTube">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="4.5"/><path d="M10 9.2l5 2.8-5 2.8z" fill="currentColor" stroke="none"/></svg>
          </a>
          <a class="social-btn" href="https://www.facebook.com/drhaithamofficial/" target="_blank" rel="noopener" aria-label="Facebook" title="Facebook">
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-7.2h2.5l.4-2.9h-2.9V9.05c0-.84.24-1.42 1.45-1.42h1.55V5.04c-.27-.04-1.2-.11-2.28-.11-2.26 0-3.8 1.38-3.8 3.9v2.06H8v2.9h2.42V21z"/></svg>
          </a>
          <a class="social-btn" href="https://instagram.com/ht90hh" target="_blank" rel="noopener" aria-label="Instagram" title="Instagram">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17" cy="7" r="1.1" fill="currentColor" stroke="none"/></svg>
          </a>
          <a class="social-btn" href="https://www.tiktok.com/@haitham.talaat01" target="_blank" rel="noopener" aria-label="TikTok" title="TikTok">
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.5 3h-2.6v11.2a2.4 2.4 0 1 1-2.4-2.4c.2 0 .4 0 .6.06V9.2a5 5 0 1 0 4.4 4.96V8.3a5.3 5.3 0 0 0 3 1v-2.5a2.9 2.9 0 0 1-3-2.9z"/></svg>
          </a>
          <a class="social-btn" href="https://t.me/ht90hh" target="_blank" rel="noopener" aria-label="Telegram" title="Telegram">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 4.5L2.8 11.2l5.4 1.7 1.6 5.4 2.7-3.3 4.2 3c.5.35 1.2.06 1.3-.55L21.6 5.5c.13-.62-.5-1.13-1.1-.9z"/><path d="M8.2 12.9l9.3-5.6-6.9 7.4"/></svg>
          </a>
          <a class="social-btn" href="https://twitter.com/ibn_badys" target="_blank" rel="noopener" aria-label="X" title="X">
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.6 3h3.1l-6.8 7.8L22 21h-6.2l-4.9-6.4L5.3 21H2.2l7.3-8.3L2 3h6.3l4.4 5.8zm-1.1 16.1h1.7L7.6 4.8H5.8z"/></svg>
          </a>
          <a class="social-btn" href="https://whatsapp.com/channel/0029VaYw9Tw3rZZjFQxGVJ21" target="_blank" rel="noopener" aria-label="WhatsApp" title="WhatsApp">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 11.6a8.5 8.5 0 0 1-12.6 7.4L3.5 20.5l1.5-4.4a8.5 8.5 0 1 1 15.5-4.5z"/><path d="M9 8.6c.2-.4.4-.4.7-.4h.5c.2 0 .4 0 .5.4l.7 1.6c.1.2 0 .4-.1.5l-.4.5c-.1.1-.2.3-.1.5.3.6.9 1.3 1.6 1.7.2.1.4.1.5 0l.5-.5c.1-.2.3-.2.5-.1l1.5.7c.2.1.3.2.3.4 0 .8-.6 1.4-1.3 1.5-1.6.2-3.5-1-4.6-2.4-.9-1.1-1.4-2.4-1.2-3.4z" fill="currentColor" stroke="none"/></svg>
          </a>
          <a class="social-btn" href="https://on.soundcloud.com/pyUC7FpWBvMwBR3x8" target="_blank" rel="noopener" aria-label="SoundCloud" title="SoundCloud">
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="2" y="12" width="1.8" height="5" rx="0.9"/><rect x="5.2" y="9.5" width="1.8" height="7.5" rx="0.9"/><rect x="8.4" y="7" width="1.8" height="10" rx="0.9"/><path d="M12.2 7.6a4.3 4.3 0 0 1 3.5-1.9 4.4 4.4 0 0 1 4.3 4.4c1.1 0 2 .9 2 2v1.4a2 2 0 0 1-2 2h-7.8z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>
          </a>
          <a class="social-btn" href="https://youtube.com/@ht90hh" target="_blank" rel="noopener" aria-label="YouTube Shorts" title="YouTube Shorts">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.2 2.6L8.9 9.4h4.1l-3 12 9-11.2h-4.6z"/></svg>
          </a>
        </div>
      </div>
      <div class="footer-grid">
        <div class="footer-about">
          <a class="brand" href="index.html">
            <span class="brand__mark" aria-hidden="true">{LOGO_SVG}</span>
            <span data-i18n="hero.title">د. هيثم طلعت</span>
          </a>
          <p data-i18n="footer.about">منصة تجمع دروس د. هيثم طلعت ووحداته كاملة، ومناظراته وردوده على الشبهات، وكتبه للتحميل المباشر.</p>
        </div>

        <div>
          <h2 data-i18n="footer.sections">الأقسام</h2>
          <ul>
            <li><a href="units.html" data-i18n="nav.units">الوحدات</a></li>
            <li><a href="debates.html" data-i18n="nav.debates">المناظرات</a></li>
            <li><a href="shubuhat.html" data-i18n="nav.shuhat">الرد على الشبهات</a></li>
            <li><a href="books.html" data-i18n="nav.books">الكتب</a></li>
            <li><a href="videos.html" data-i18n="nav.videos">كل الفيديوهات</a></li>
          </ul>
        </div>

        <div>
          <h2 data-i18n="footer.follow">تابع الدكتور</h2>
          <ul>
            <li><a href="https://www.youtube.com/@Dr.Haitham_Talaat" target="_blank" rel="noopener" data-i18n="footer.yt">قناة يوتيوب</a></li>
            <li><a href="mailto:haithamsrour41@gmail.com" data-i18n="footer.contact">للتواصل</a></li>
            <li><a href="https://islamhouse.com/ar/author/2827797/books/ar/1" target="_blank" rel="noopener" data-i18n="footer.ih">الكتب على الإسلام هاوس</a></li>
          </ul>
        </div>

        <div>
          <h2 data-i18n="footer.more">روابط</h2>
          <ul>
            <li><a href="unit.html?id=auto-debates" data-i18n="sections.debates">المناظرات</a></li>
            <li><a href="unit.html?id=auto-shubuhat" data-i18n="sections.shuhat">الرد على الشبهات</a></li>
            <li><a href="index.html#faq" data-i18n="home.faqTitle">أسئلة شائعة</a></li>
          </ul>
        </div>
      </div>

      <div class="footer-bottom">
        <span>&copy; <span id="year">2026</span> <span data-i18n="label.rights">د. هيثم طلعت — جميع الحقوق محفوظة.</span></span>
      </div>
    </div>
  </footer>

  <script src="assets/js/data.js"></script>
  <script src="assets/js/search-index.js"></script>
  <script src="assets/js/i18n-data.js"></script>
  <script src="assets/js/i18n.js"></script>
  <script src="assets/js/site.js"></script>
  <script src="assets/js/app.js"></script>{extra}
</body>
</html>
"""


def page_head(crumb_key, crumb_label, title_key, title, sub_key, sub, h1_key=None):
    return f"""
    <section class="page-head">
      <div class="container page-head__inner">
        <nav class="crumbs" aria-label="مسار التنقل" data-i18n-aria="aria.breadcrumb" data-i18n-aria="aria.breadcrumb">
          <a href="index.html" data-i18n="nav.home">الرئيسية</a>
          <span aria-hidden="true">/</span>
          <span data-i18n="{crumb_key}">{crumb_label}</span>
        </nav>
        <h1 data-i18n="{h1_key or crumb_key}">{title}</h1>
        <p class="page-head__sub" data-i18n="{sub_key}">{sub}</p>
      </div>
    </section>
"""


# ------------------------------------------------------------------ الرئيسية
hero = f"""
    <section class="hero">
      <div class="hero-backdrop" aria-hidden="true"></div>
      <div class="hero-fade" aria-hidden="true"></div>
      <div class="container hero-grid">
        <div>
          <span class="hero-badge">
            <b data-i18n="hero.badge">المنصة الرسمية</b>
            <span class="hero-badge__counts"><b>{len(UNITS)}</b> <span data-i18n="label.units">وحدة</span> ·
              <b>{len(VIDEOS)}</b> <span data-i18n="label.videos">فيديو</span> ·
              <b>{len(BOOKS)}</b> <span data-i18n="label.books">كتاب</span></span>
          </span>

          <h1>د. <span class="grad-text">هيثم طلعت</span></h1>
          <p class="hero-en">Dr. Haitham Talaat</p>

          <p class="hero-lead" data-i18n="hero.lead">باحث في نقد الإلحاد والرد على شبهات المشككين. هنا كل دروسه ووحداته مرتبة درسًا بعد درس، ومناظراته وردوده، وكتبه للتحميل — تشاهد وتقرأ داخل المنصة نفسها.</p>

          <div class="hero-ctas">
            <a class="btn btn--primary btn--lg" href="units.html">
              <span data-i18n="hero.cta1">ابدأ بالوحدات</span>
            </a>
            <a class="btn btn--outline btn--lg" href="books.html" data-i18n="hero.cta2">كتبه للتحميل</a>
            <a class="btn btn--ghost btn--lg" id="continue-btn" href="units.html" hidden>
              <span data-i18n="label.continue">أكمل من حيث توقفت</span>
            </a>
          </div>

          <div class="hero-search-wrap">
          <form class="hero-search" id="hero-search" role="search" autocomplete="off">
            <span class="hero-search__icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.2-3.2"/></svg>
            </span>
            <input id="hero-search-input" type="search" name="q" placeholder="اكتب سؤالك" data-i18n-ph="search.placeholder" aria-label="اكتب سؤالك" data-i18n-aria="search.placeholder">
            <button class="btn btn--primary" type="submit" data-i18n="search.btn">بحث</button>
          </form>
          <div class="search-results" id="hero-search-results" hidden></div>
          </div>

          <div class="hero-meta">
            <span data-i18n="hero.meta1">الفيديو يشتغل داخل الصفحة</span>
            <span class="dot" aria-hidden="true"></span>
            <span data-i18n="hero.meta2">وحدات ودروس مرتبة</span>
            <span class="dot" aria-hidden="true"></span>
            <span data-i18n="hero.meta3">كتب PDF مباشرة</span>
          </div>
        </div>

        <div class="hero-media">
          <div class="profile-window">
            <div class="window-bar">
              <i></i><i></i><i></i>
              <span class="window-tab">youtu.be/@Dr.Haitham_Talaat</span>
            </div>
            <div class="profile-window__body">
              <img class="profile-window__photo" src="assets/img/doctor.jpg" alt="د. هيثم طلعت" width="1080" height="1080" fetchpriority="high" decoding="async">
              <div>
                <h2 class="profile-window__name">د. هيثم طلعت</h2>
                <p class="profile-window__role" data-i18n="hero.role">باحث في نقد الإلحاد والرد على الشبهات — مؤلف مشروع «بصائر»</p>
              </div>
              <div class="profile-window__stats">
                <div class="profile-window__stat"><b>{len(VIDEOS)}</b><span data-i18n="label.video">فيديو</span></div>
                <div class="profile-window__stat"><b>{len(UNITS)}</b><span data-i18n="label.unit">وحدة</span></div>
                <div class="profile-window__stat"><b>{len(BOOKS)}</b><span data-i18n="label.book">كتاب</span></div>
              </div>
            </div>
          </div>
          <span class="floating-chip floating-chip--a">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6L9 17l-5-5"/></svg>
            <span data-i18n="hero.meta2">وحدات ودروس مرتبة</span>
          </span>
          <span class="floating-chip floating-chip--b">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
            <span><b>{len(BOOKS)}</b> <span data-i18n="label.books">كتاب</span></span>
          </span>
        </div>
      </div>
    </section>
"""

sections = f"""
    <section class="section">
      <div class="container">
        <div class="section-head section-head--center">
          <span class="eyebrow" data-i18n="sections.eyebrow">الأقسام</span>
          <h2 class="section-title" data-i18n="sections.title">من أين تبدأ؟</h2>
          <p class="section-lead" data-i18n="sections.lead">أربعة أبواب: الوحدات المرتبة، المناظرات، الرد على الشبهات، والكتب.</p>
        </div>

        <div class="grid-4">
          <a class="card why-card" href="units.html">
            <span class="card-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M8 7h8M8 11h6"/></svg>
            </span>
            <h3 data-i18n="sections.units">الوحدات والدروس</h3>
            <p data-i18n="sections.unitsDesc">كل سلسلة في وحدة مستقلة، تفتحها فتظهر بطاقة الفيديو وتعمل من داخل الصفحة، ثم تنتقل من درس إلى الدرس الذي يليه.</p>
            <p class="muted" style="margin-top:12px;font-family:var(--font-mono);font-size:var(--fs-xs)" data-count="{len(UNITS)}" data-count-key="count.units">{len(UNITS)} وحدة</p>
          </a>

          <a class="card why-card" href="debates.html">
            <span class="card-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v18M5 7h14M7 7l-3 7h6zM17 7l-3 7h6z"/></svg>
            </span>
            <h3 data-i18n="sections.debates">المناظرات</h3>
            <p data-i18n="sections.debatesDesc">جولات المناظرة والمواجهات مع الملاحدة وأصحاب الفكر المخالف.</p>
            <p class="muted" style="margin-top:12px;font-family:var(--font-mono);font-size:var(--fs-xs)" data-count="{DEBATES}" data-count-key="debates.callout">{DEBATES} مناظرة</p>
          </a>

          <a class="card why-card" href="shubuhat.html">
            <span class="card-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg>
            </span>
            <h3 data-i18n="sections.shuhat">الرد على الشبهات</h3>
            <p data-i18n="sections.shuhatDesc">ردود مباشرة على أشهر الشبهات، مع الوحدات الكاملة المخصصة لها.</p>
            <p class="muted" style="margin-top:12px;font-family:var(--font-mono);font-size:var(--fs-xs)" data-count="{SHUBUHAT}" data-count-key="count.lessons">{SHUBUHAT} درس</p>
          </a>

          <a class="card why-card" href="books.html">
            <span class="card-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
            </span>
            <h3 data-i18n="sections.books">الكتب</h3>
            <p data-i18n="sections.booksDesc">كل كتب د. هيثم طلعت في بطاقات واحدة، ولكل كتاب زر تحميل PDF مباشر.</p>
            <p class="muted" style="margin-top:12px;font-family:var(--font-mono);font-size:var(--fs-xs)" data-count="{len(BOOKS)}" data-count-key="count.books">{len(BOOKS)} كتاب</p>
          </a>
        </div>
      </div>
    </section>
"""

home_units = f"""
    <section class="section section--alt">
      <div class="container">
        <div class="section-head">
          <span class="eyebrow" data-i18n="home.unitsEyebrow">الوحدات</span>
          <h2 class="section-title" data-i18n="home.unitsTitle">أكبر الوحدات</h2>
          <p class="section-lead" data-i18n="home.unitsLead">سلاسل كاملة تبدأ من أول درس وتنتهي بآخره.</p>
        </div>
        <div class="grid-3" id="home-units"></div>
        <div class="more-wrap">
          <a class="btn btn--outline btn--lg" href="units.html" data-i18n="label.allUnits">جميع الوحدات</a>
        </div>
      </div>
    </section>
"""

home_videos = """
    <section class="section">
      <div class="container">
        <div class="section-head">
          <span class="eyebrow" data-i18n="home.videosEyebrow">جديد</span>
          <h2 class="section-title" data-i18n="home.videosTitle">أحدث ما نُشر</h2>
          <p class="section-lead" data-i18n="home.videosLead">آخر الدروس والفيديوهات المضافة إلى المنصة.</p>
        </div>
        <div class="video-grid" id="home-videos"></div>
        <div class="more-wrap">
          <a class="btn btn--outline btn--lg" href="videos.html" data-i18n="nav.videos">كل الفيديوهات</a>
        </div>
      </div>
    </section>
"""

how = """
    <section class="section section--alt">
      <div class="container">
        <div class="section-head">
          <span class="eyebrow" data-i18n="home.howEyebrow">طريقة الاستخدام</span>
          <h2 class="section-title" data-i18n="home.howTitle">ثلاث خطوات وتشاهد</h2>
        </div>
        <ol class="steps">
          <li class="step">
            <h3 data-i18n="home.how1t">اختر الوحدة</h3>
            <p data-i18n="home.how1p">كل سلسلة في وحدة مستقلة، والدروس مرتبة من الدرس الأول إلى الأخير.</p>
          </li>
          <li class="step">
            <h3 data-i18n="home.how2t">اضغط على تشغيل</h3>
            <p data-i18n="home.how2p">تظهر بطاقة الفيديو داخل الصفحة، ويعمل الفيديو دون مغادرة المنصة.</p>
          </li>
          <li class="step">
            <h3 data-i18n="home.how3t">أكمل الدرس التالي</h3>
            <p data-i18n="home.how3p">زر «التالي» ينقلك إلى الدرس الذي يليه مباشرة، ويبقى التقدم في الصفحة نفسها.</p>
          </li>
        </ol>
      </div>
    </section>
"""

home_books = f"""
    <section class="section">
      <div class="container">
        <div class="section-head">
          <span class="eyebrow" data-i18n="home.booksEyebrow">الكتب</span>
          <h2 class="section-title" data-i18n="home.booksTitle">من كتبه</h2>
          <p class="section-lead" data-i18n="home.booksLead">مختارات من كتبه، وكل كتاب له زر تحميل مباشر.</p>
        </div>
        <div class="book-grid" id="home-books"></div>
        <div class="more-wrap">
          <a class="btn btn--primary btn--lg" href="books.html"><span data-i18n="home.allBooks">جميع الكتب</span> ({len(BOOKS)})</a>
        </div>
      </div>
    </section>
"""

faq = """
    <section class="section section--alt" id="faq">
      <div class="container">
        <div class="section-head section-head--center">
          <span class="eyebrow" data-i18n="home.faqEyebrow">الأسئلة</span>
          <h2 class="section-title" data-i18n="home.faqTitle">أسئلة شائعة</h2>
        </div>
        <div class="faq">
          <details>
            <summary data-i18n="home.faq1q">الفيديو لا يعمل، ماذا أفعل؟</summary>
            <p data-i18n="home.faq1a">تأكد من اتصالك بالإنترنت ثم أعد تحميل الصفحة.</p>
          </details>
          <details>
            <summary data-i18n="home.faq2q">كيف أتابع سلسلة كاملة بالترتيب؟</summary>
            <p data-i18n="home.faq2a">افتح السلسلة من صفحة الوحدات وسيبدأ المشغّل بالدرس الأول.</p>
          </details>
          <details>
            <summary data-i18n="home.faq3q">من أين أنزّل الكتب؟</summary>
            <p data-i18n="home.faq3a">من صفحة الكتب اضغط زر تحميل PDF أمام الكتاب الذي تريده.</p>
          </details>
          <details>
            <summary data-i18n="home.faq4q">هل الموقع مجاني؟ وهل أحتاج إلى حساب؟</summary>
            <p data-i18n="home.faq4a">الموقع مجاني بالكامل، ولا يحتاج إلى تسجيل ولا إلى إنشاء حساب.</p>
          </details>
          <details>
            <summary data-i18n="home.faq5q">هل المحتوى متاح بلغات أخرى؟</summary>
            <p data-i18n="home.faq5a">واجهة الموقع متاحة بثلاث عشرة لغة من القائمة أعلى الصفحة.</p>
          </details>
          <details>
            <summary data-i18n="home.faq6q">كيف أجد درسًا أو كتابًا معينًا؟</summary>
            <p data-i18n="home.faq6a">من خانة البحث في أعلى الصفحة الرئيسية اكتب كلمة من عنوان الدرس.</p>
          </details>
        </div>
      </div>
    </section>
"""

final_cta = """
    <section class="section">
      <div class="container">
        <div class="final-cta">
          <h2 data-i18n="home.ctaTitle">ابدأ من أول وحدة</h2>
          <p data-i18n="home.ctaText">الوحدات مرتبة، والفيديو يشتغل داخل الصفحة، وتنتقل للدرس التالي بضغطة.</p>
          <div class="hero-ctas">
            <a class="btn btn--primary btn--lg" href="units.html" data-i18n="home.ctaBtn">افتح الوحدات</a>
            <a class="btn btn--outline btn--lg" href="https://www.youtube.com/@Dr.Haitham_Talaat" target="_blank" rel="noopener" data-i18n="home.ctaYt">القناة على يوتيوب</a>
          </div>
        </div>
      </div>
    </section>
"""

index_main = hero + sections + home_units + home_videos + how + home_books + faq + final_cta

# ------------------------------------------------------------------ الوحدات
units_main = (
    page_head("nav.units", "الوحدات", "page.units", "الوحدات والدروس",
              "page.unitsSub", f"{len(UNITS)} وحدة كاملة من دروس د. هيثم طلعت.",
              h1_key="sections.units")
    + f"""
    <section class="section">
      <div class="container">
        <div class="toolbar">
          <div class="search-field">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
            <input id="units-search" type="search" placeholder="ابحث باسم الوحدة…" data-i18n-placeholder="label.searchUnits" aria-label="ابحث في الوحدات" data-i18n-aria="label.searchUnits">
          </div>
          <div class="chips" id="units-chips"></div>
        </div>
        <p class="result-count" id="units-count"></p>
        <div class="grid-3" id="units-grid" style="margin-top:var(--s-5)"></div>
      </div>
    </section>
"""
)

# ------------------------------------------------------------------ صفحة الوحدة
unit_main = """
    <section class="page-head">
      <div class="container page-head__inner">
        <nav class="crumbs" aria-label="مسار التنقل" data-i18n-aria="aria.breadcrumb">
          <a href="index.html" data-i18n="nav.home">الرئيسية</a>
          <span aria-hidden="true">/</span>
          <a href="units.html" data-i18n="nav.units">الوحدات</a>
          <span aria-hidden="true">/</span>
          <span id="unit-crumb">الوحدة</span>
        </nav>
        <span class="chip" id="unit-kind">سلسلة</span>
        <h1 id="unit-title">الوحدة</h1>
        <p class="page-head__sub" id="unit-sub"></p>
        <p class="result-count" id="unit-count"></p>
      </div>
    </section>

    <section class="section">
      <div class="container" id="unit-root">
        <div class="unit-layout">
          <div>
            <div id="unit-player"></div>

            <div class="unit-nav">
              <button class="btn btn--ghost btn--sm" type="button" id="unit-prev" data-i18n="label.prev">السابق</button>
              <div class="unit-nav__now">
                <span id="unit-now">الدرس ١</span>
                <span id="unit-now-title"></span>
              </div>
              <button class="btn btn--primary btn--sm" type="button" id="unit-next" data-i18n="label.next">التالي</button>
            </div>

            <p class="unit-note" data-i18n="unit.note">
              الفيديو يُشاهد داخل الصفحة. إن لم يظهر المشغّل، استخدم زر المشاهدة على يوتيوب أسفل الدرس.
            </p>
          </div>

          <aside class="lesson-panel">
            <div class="lesson-panel__head">
              <h2 data-i18n="label.lessonsInUnit">دروس الوحدة</h2>
              <span id="unit-panel-count"></span>
            </div>
            <div class="lesson-list" id="unit-lessons"></div>
          </aside>
        </div>
      </div>
    </section>
"""

# ------------------------------------------------------------------ الفيديوهات
videos_main = (
    page_head("nav.videos", "كل الفيديوهات", "page.videos", "كل الفيديوهات",
              "page.videosSub", f"كل فيديوهات القناة ({len(VIDEOS)}) داخل المنصة.")
    + """
    <section class="section">
      <div class="container">
        <div class="toolbar">
          <div class="search-field">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
            <input id="videos-search" type="search" placeholder="ابحث في عناوين الفيديوهات…" data-i18n-placeholder="label.searchVideos" aria-label="ابحث في الفيديوهات" data-i18n-aria="label.searchVideos">
          </div>
          <div class="select-field">
            <label class="sr-only" for="videos-unit" data-i18n="label.unit">الوحدة</label>
            <select id="videos-unit"></select>
          </div>
          <p class="result-count" id="videos-count"></p>
        </div>
        <div class="video-grid" id="videos-grid"></div>
        <div class="more-wrap" id="videos-more"></div>
      </div>
    </section>
"""
)

# ------------------------------------------------------------------ المناظرات
debates_main = (
    page_head("nav.debates", "المناظرات", "page.debates", "المناظرات",
              "page.debatesSub", "جولات المناظرة والمواجهات التي خاضها د. هيثم طلعت.")
    + f"""
    <section class="section">
      <div class="container">
        <div class="callout">
          <div>
            <h2 data-i18n="sections.debates">المناظرات</h2>
            <p data-i18n="debates.callout" data-count="{DEBATES}" data-count-key="count.debates">وحدة كاملة بالترتيب — {DEBATES} مناظرة ومواجهة.</p>
          </div>
          <a class="btn btn--primary" href="unit.html?id=auto-debates" data-i18n="label.openUnit">ابدأ الوحدة</a>
        </div>
        <p class="result-count" id="debates-count"></p>
        <div class="video-grid" id="debates-grid" style="margin-top:var(--s-5)"></div>
      </div>
    </section>
"""
)

# ------------------------------------------------------------------ الشبهات
shubuhat_main = (
    page_head("nav.shuhat", "الرد على الشبهات", "page.shuhat", "الرد على الشبهات",
              "page.shuhatSub", "ردود مباشرة على أشهر الشبهات، ووحدات كاملة مخصصة للرد.")
    + """
    <section class="section">
      <div class="container">
        <div class="section-head">
          <span class="eyebrow" data-i18n="sections.shuhat">الرد على الشبهات</span>
          <h2 class="section-title" data-i18n="shuhat.unitsTitle">وحدات كاملة في الرد</h2>
        </div>
        <div class="grid-3" id="shubuhat-units"></div>
      </div>
    </section>

    <section class="section section--alt">
      <div class="container">
        <div class="section-head">
          <span class="eyebrow" data-i18n="shuhat.eyebrow">دروس فردية</span>
          <h2 class="section-title" data-i18n="shuhat.title">دروس في الشبهات</h2>
        </div>
        <p class="result-count" id="shubuhat-count"></p>
        <div class="video-grid" id="shubuhat-grid" style="margin-top:var(--s-5)"></div>
      </div>
    </section>
"""
)

# ------------------------------------------------------------------ الكتب
books_main = (
    page_head("nav.books", "الكتب", "page.books", "الكتب",
              "page.booksSub", f"كل كتب د. هيثم طلعت ({len(BOOKS)}) في مكان واحد.")
    + """
    <section class="section">
      <div class="container">
        <div class="toolbar">
          <div class="search-field">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
            <input id="books-search" type="search" placeholder="ابحث باسم الكتاب…" data-i18n-placeholder="label.searchBooks" aria-label="ابحث في الكتب" data-i18n-aria="label.searchBooks">
          </div>
          <div class="chips" id="books-chips"></div>
        </div>
        <p class="result-count" id="books-count"></p>
        <div class="book-grid" id="books-grid" style="margin-top:var(--s-5)"></div>
      </div>
    </section>
"""
)

video_main = """
    <section class="page-head page-head--video">
      <div class="container page-head__inner">
        <nav class="crumbs" aria-label="مسار التنقل" data-i18n-aria="aria.breadcrumb">
          <a href="index.html" data-i18n="nav.home">الرئيسية</a>
          <span aria-hidden="true">/</span>
          <a href="units.html" data-i18n="nav.units">الوحدات</a>
          <span aria-hidden="true">/</span>
          <a href="#" id="video-crumb-unit">الوحدة</a>
        </nav>
      </div>
    </section>

    <section class="section section--tight">
      <div class="container">
        <div class="video-page" id="video-root">
          <div class="video-page__main">
            <div id="video-stage"></div>
            <h1 class="video-page__title" id="video-title"></h1>
            <div class="video-page__meta" id="video-meta"></div>
            <div class="video-page__actions" id="video-actions"></div>
          </div>
          <aside class="video-page__side">
            <h2 class="side-title" data-i18n="video.related">المزيد من الوحدة نفسها</h2>
            <div class="side-list" id="video-related"></div>
            <h2 class="side-title" data-i18n="video.relatedBook">فصل قريب الصلة من كتبه</h2>
            <div class="side-book" id="video-book"></div>
          </aside>
        </div>
      </div>
    </section>
"""

reader_main = """
    <section class="section section--tight">
      <div class="container">
        <div class="reader" id="reader-root">
          <div class="reader__bar">
            <a class="btn btn--ghost btn--sm reader__back" href="books.html">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5"/><path d="M12 19l-7-7 7-7"/></svg>
              <span data-i18n="reader.back">رجوع إلى الكتب</span>
            </a>
            <div class="reader__head">
              <h1 class="reader__title" id="reader-title">الكتاب</h1>
              <p class="reader__author" data-i18n="hero.title">د. هيثم طلعت</p>
            </div>
            <a class="btn btn--primary btn--sm reader__dl" id="reader-download" href="#" target="_blank" rel="noopener">
              <span data-i18n="label.download">تحميل PDF</span>
            </a>
          </div>

          <div class="reader__tools">
            <button class="btn btn--ghost btn--sm" type="button" id="reader-prev" aria-label="السابق">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18l6-6-6-6"/></svg>
            </button>
            <label class="reader__pager">
              <span data-i18n="reader.page">صفحة</span>
              <input id="reader-page" type="number" min="1" value="1" inputmode="numeric" aria-label="صفحة">
              <span aria-hidden="true">/</span>
              <span id="reader-total">–</span>
            </label>
            <button class="btn btn--ghost btn--sm" type="button" id="reader-next" aria-label="التالي">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg>
            </button>
            <span class="reader__zoom">
              <button class="btn btn--ghost btn--sm" type="button" id="reader-zoom-out" data-i18n-aria="reader.zoomOut" aria-label="تصغير">−</button>
              <button class="btn btn--ghost btn--sm" type="button" id="reader-zoom-in" data-i18n-aria="reader.zoomIn" aria-label="تكبير">+</button>
              <button class="btn btn--ghost btn--sm" type="button" id="reader-fit" data-i18n="reader.fit">ملاءمة العرض</button>
            </span>
          </div>

          <div class="reader__stage" id="reader-stage">
            <p class="reader__status" id="reader-status" data-i18n="reader.loading">جارٍ تحميل الكتاب…</p>
            <div class="reader__pages" id="reader-pages"></div>
          </div>
        </div>
      </div>
    </section>
"""

PAGES = {
    "index.html": ("home", "page.home", "index.html", index_main,
                   "منصة د. هيثم طلعت: وحدات ودروس الفيديو تعمل داخل الصفحة، المناظرات، الرد على الشبهات، وكل كتبه للتحميل."),
    "units.html": ("units", "page.units", "units.html", units_main,
                   "كل وحدات د. هيثم طلعت: سلاسل ودورات وبرامج، كل وحدة بدروسها مرتبة."),
    "unit.html": ("unit", "page.unit", "units.html", unit_main,
                  "صفحة الوحدة: قائمة الدروس والمشغّل داخل الصفحة."),
    "videos.html": ("videos", "page.videos", "videos.html", videos_main,
                    "كل فيديوهات قناة د. هيثم طلعت داخل المنصة."),
    "debates.html": ("debates", "page.debates", "debates.html", debates_main,
                     "مناظرات ومواجهات د. هيثم طلعت."),
    "shubuhat.html": ("shubuhat", "page.shuhat", "shubuhat.html", shubuhat_main,
                      "ردود د. هيثم طلعت على شبهات المشككين."),
    "books.html": ("books", "page.books", "books.html", books_main,
                   "كل كتب د. هيثم طلعت مع روابط تحميل PDF."),
    "reader.html": ("reader", "page.books", "", reader_main,
                    "قارئ الكتب داخل المنصة: اقرأ كتب د. هيثم طلعت صفحة بعد صفحة."),
    "video.html": ("video", "page.videos", "", video_main,
                   "صفحة الفيديو: المشاهدة داخل الصفحة، دروس الوحدة نفسها، وفصل قريب الصلة من كتبه."),
}

for name, (page, title_key, active, main, desc) in PAGES.items():
    html = shell(page, title_key, active, main, desc)
    with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", name, len(html))
