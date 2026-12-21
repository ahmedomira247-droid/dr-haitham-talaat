#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_site.py — فحص سلامة الموقع قبل النشر.

يتأكد أن:
  • data.js سليم ويُقرأ، وبلا معرّفات مكرّرة.
  • كل فيديو له صورة مصغّرة، وكل كتاب له غلاف، وكل ملف PDF على المصدر الصحيح.
  • كل درس مرتبط بوحدة موجودة، وكل فيديو مرتبط بوحدة موجودة.
  • كل الصفحات موجودة، وكل ملف محلي مذكور فيها موجود على القرص.
  • مفيش عنصر اتضاف بمعرّف أو عنوان مكرر.

أي خطأ => كود خروج 1 ورسالة واضحة (يمنع النشر).
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "assets", "js", "data.js")
PAGES = ["index.html", "units.html", "unit.html", "videos.html", "video.html",
         "debates.html", "shubuhat.html", "books.html", "reader.html"]

errors = []
warnings = []


def fail(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def load():
    with open(DATA_PATH, encoding="utf-8") as f:
        src = f.read()
    m = re.search(r"(window\.HT_DATA\s*=\s*)(\{.*\})(;\s*)$", src, re.S)
    if not m:
        fail("data.js: الشكل غير متوقع (window.HT_DATA = {...};)")
        return None
    try:
        return json.loads(m.group(2))
    except json.JSONDecodeError as exc:
        fail("data.js: JSON غير صالح (%s)" % exc)
        return None


def main():
    data = load()
    if data is None:
        return report()

    videos = data.get("videos") or []
    units = data.get("units") or []
    books = data.get("books") or []

    # ---- معرّفات مكررة
    vids = [v.get("id") for v in videos]
    if len(vids) != len(set(vids)):
        dup = sorted({x for x in vids if vids.count(x) > 1})
        fail("فيديوهات مكرّرة: %s" % ", ".join(dup[:10]))
    bids = [b.get("id") for b in books]
    if len(bids) != len(set(bids)):
        fail("كتب مكرّرة: %s" % ", ".join(sorted({x for x in bids if bids.count(x) > 1})[:10]))
    unit_ids = [u.get("id") for u in units]
    if len(unit_ids) != len(set(unit_ids)):
        fail("وحدات مكرّرة: %s" % ", ".join(sorted({x for x in unit_ids if unit_ids.count(x) > 1})[:10]))

    # ---- تكرار العناوين
    def norm(t):
        t = re.sub(r"\([^)]*\)|\[[^\]]*\]|«[^»]*»", " ", t or "")
        t = re.sub(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]", "", t)
        t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")
        t = "".join(c for c in t if not (c.isascii() and not c.isalnum()))
        return re.sub(r"\s+", " ", t).strip()

    seen = {}
    for v in videos:
        n = norm(v.get("title"))
        if not n:
            fail("فيديو بلا عنوان: %s" % v.get("id"))
            continue
        if n in seen:
            warn("عنوان فيديو مكرر: %s == %s" % (v.get("id"), seen[n]))
        else:
            seen[n] = v.get("id")

    seenb = {}
    for b in books:
        n = norm(b.get("title"))
        if not n:
            fail("كتاب بلا عنوان: %s" % b.get("id"))
            continue
        if n in seenb:
            fail("عنوان كتاب مكرر: %s == %s" % (b.get("id"), seenb[n]))
        else:
            seenb[n] = b.get("id")

    # ---- صور الفيديوهات وأغلفة الكتب
    thumbs_dir = os.path.join(ROOT, "assets", "img", "thumbs")
    covers_dir = os.path.join(ROOT, "assets", "img", "covers")
    missing_thumbs = [v["id"] for v in videos
                      if not os.path.exists(os.path.join(thumbs_dir, str(v.get("id")) + ".jpg"))]
    if missing_thumbs:
        fail("فيديوهات بلا صورة مصغّرة (%d): %s" % (len(missing_thumbs), ", ".join(missing_thumbs[:8])))
    missing_covers = [b["id"] for b in books
                      if not os.path.exists(os.path.join(covers_dir, str(b.get("id")) + ".jpg"))]
    if missing_covers:
        fail("كتب بلا غلاف (%d): %s" % (len(missing_covers), ", ".join(missing_covers[:8])))

    # ---- ملفات PDF
    bad_pdf = [b.get("id") for b in books if not str(b.get("pdf", "")).startswith("https://d1.islamhouse.com/")]
    if bad_pdf:
        fail("كتب بمصدر PDF غير متوقع: %s" % ", ".join(bad_pdf[:8]))

    # ---- ربط الدروس بالوحدات وبالفيديوهات
    video_ids = set(vids)
    for u in units:
        for lesson in (u.get("lessons") or []):
            if lesson.get("id") not in video_ids:
                fail("درس في الوحدة %s غير موجود في قائمة الفيديوهات: %s" % (u.get("id"), lesson.get("id")))
    for v in videos:
        if v.get("unit") and v["unit"] not in set(unit_ids):
            fail("فيديو %s مرتبط بوحدة غير موجودة: %s" % (v.get("id"), v["unit"]))

    # ---- الصفحات والملفات المحلية
    for page in PAGES:
        path = os.path.join(ROOT, page)
        if not os.path.exists(path):
            fail("صفحة مفقودة: %s" % page)
            continue
        with open(path, encoding="utf-8") as f:
            html = f.read()
        for ref in set(re.findall(r'(?:src|href)="(assets/[^"]+)"', html)):
            if not os.path.exists(os.path.join(ROOT, ref)):
                fail("%s: ملف محلي مفقود %s" % (page, ref))

    # ---- الأرقام النهائية
    print("وحدات: %d | فيديوهات: %d | كتب: %d" % (len(units), len(videos), len(books)))
    auto = [u for u in units if str(u.get("id", "")).startswith("auto-new")]
    if auto:
        print("وحدة التحديث الآلي: %d درس" % len(auto[0].get("lessons") or []))

    return report()


def report():
    for w in warnings[:10]:
        print("تنبيه: " + w)
    if errors:
        print("")
        for e in errors[:20]:
            print("خطأ: " + e)
        print("\nالفحص فشل: %d خطأ. لن يتم النشر." % len(errors))
        return 1
    print("\nالفحص ناجح: كل الصفحات والملفات والروابط سليمة.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
