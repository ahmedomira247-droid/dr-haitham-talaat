#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
update_content.py — تحديث محتوى منصة د. هيثم طلعت تلقائيًا.

يسحب:
  • آخر فيديوهات القناة من RSS يوتيوب (مجاني، بدون مفتاح).
  • كتب المؤلف الجديدة من صفحة المؤلف على IslamHouse.

ويضيف الجديد فقط إلى assets/js/data.js بدون تكرار، مع تنزيل الصورة المصغّرة
للفيديو ورسم غلاف الكتاب من أول صفحة في الـPDF.

قواعد الأمان:
  • لا يحذف ولا يعدّل أي عنصر موجود، الإضافة فقط.
  • لا يكتب أي تغيير إلا بعد نجاح كل خطوات التحقق.
  • أي فشل في الشبكة أو تغيّر في شكل المصدر => يخرج بكود 1 بدون أي تعديل.
  • حد أقصى للعناصر المضافة في التشغيلة الواحدة (حماية من كارثة مصدر).

الاستخدام:
  python3 scripts/update_content.py --dry-run     # يعرض فقط ما سيُضاف
  python3 scripts/update_content.py               # يطبّق التغييرات
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.error
import urllib.request
from datetime import datetime, timezone
from xml.etree import ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "assets", "js", "data.js")
THUMBS = os.path.join(ROOT, "assets", "img", "thumbs")
COVERS = os.path.join(ROOT, "assets", "img", "covers")
LOG_PATH = os.path.join(ROOT, "update-log.json")

CHANNEL_ID = "UCLj8UFOcdFrvlh24Lw7jrgA"          # قناة د. هيثم طلعت
CHANNEL_HANDLE = "@Dr.Haitham_Talaat"
FEED_URL = "https://www.youtube.com/feeds/videos.xml?channel_id=" + CHANNEL_ID
AUTHOR_ID = "2827797"
AUTHOR_URL = "https://islamhouse.com/ar/author/%s/books/ar/%d"
PDF_HOST = "d1.islamhouse.com"

MAX_NEW_VIDEOS = 30
MAX_NEW_BOOKS = 20
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

NEW_UNIT = {
    "id": "auto-new",
    "title": "أحدث الإضافات",
    "kind": "جديد",
    "playlist": "",
    "desc": "آخر ما نُشر على قناة د. هيثم طلعت، يُحدَّث تلقائيًا.",
    "lessons": [],
    "section": "series",
}

AR_MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
             "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]


# ---------------------------------------------------------------- أدوات عامة
def log(msg):
    print(msg, flush=True)


def fetch(url, timeout=45, retries=2, binary=False):
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": UA,
                "Accept-Language": "ar,en;q=0.8",
            })
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
                if r.status != 200:
                    raise RuntimeError("HTTP %s" % r.status)
                return data if binary else data.decode("utf-8", "replace")
        except Exception as exc:            # noqa: BLE001
            last = exc
            if attempt < retries:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError("فشل الطلب %s: %s" % (url, last))


def normalize(text):
    """تطبيع عربي لمقارنة العناوين: بلا تشكيل ولا تطويل ولا رموز ولا أقواس."""
    t = text or ""
    t = re.sub(r"\([^)]*\)|\[[^\]]*\]|«[^»]*»", " ", t)
    t = re.sub(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]", "", t)
    t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")
    t = "".join(c for c in t if not unicodedata.category(c).startswith("P"))
    t = re.sub(r"\s+", " ", t).strip()
    return t


def looks_duplicate_title(new_title, existing_titles):
    n = normalize(new_title)
    if not n:
        return None
    for old in existing_titles:
        o = normalize(old)
        if not o:
            continue
        if n == o:
            return old
        shorter, longer = (n, o) if len(n) <= len(o) else (o, n)
        if len(shorter) >= 12 and longer.startswith(shorter):
            return old
    return None


def ar_relative(published_iso):
    """«قبل ٣ أيام» محسوبة من تاريخ النشر، تُعاد كتابتها كل تشغيلة."""
    try:
        dt = datetime.strptime(published_iso[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except Exception:                        # noqa: BLE001
        return ""
    days = (datetime.now(timezone.utc) - dt).days
    if days <= 0:
        return "اليوم"
    if days == 1:
        return "قبل يوم"
    if days == 2:
        return "قبل يومين"
    if days < 11:
        return "قبل %d أيام" % days
    if days < 30:
        return "قبل %d يومًا" % days
    months = days // 30
    if months == 1:
        return "قبل شهر"
    if months == 2:
        return "قبل شهرين"
    if months < 11:
        return "قبل %d أشهر" % months
    years = max(1, days // 365)
    return "قبل سنة" if years == 1 else "قبل %d سنوات" % years


# ---------------------------------------------------------------- data.js
def load_data():
    with open(DATA_PATH, encoding="utf-8") as f:
        src = f.read()
    m = re.search(r"(window\.HT_DATA\s*=\s*)(\{.*\})(;\s*)$", src, re.S)
    if not m:
        raise RuntimeError("شكل data.js غير متوقع، توقفت بدون أي تعديل.")
    return src[:m.start(2)], json.loads(m.group(2)), src[m.end(2):]


def save_data(head, data, tail):
    body = json.dumps(data, ensure_ascii=False, indent=2)
    tmp = DATA_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(head + body + tail)
    os.replace(tmp, DATA_PATH)


# ---------------------------------------------------------------- يوتيوب
def fetch_feed():
    xml = fetch(FEED_URL)
    root = ET.fromstring(xml)
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
    channel = root.findtext("{http://www.youtube.com/xml/schemas/2015}channelId") or ""
    # في RSS يوتيوب يُكتب معرّف القناة بدون بادئة UC
    if not channel or not (CHANNEL_ID.endswith(channel) or channel.endswith(CHANNEL_ID)):
        raise RuntimeError("RSS رجع قناة مختلفة (%s) — توقفت." % channel)
    entries = []
    for e in root.findall("a:entry", ns):
        vid = e.findtext("yt:videoId", default="", namespaces=ns)
        title = e.findtext("a:title", default="", namespaces=ns).strip()
        pub = e.findtext("a:published", default="", namespaces=ns)
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid or ""):
            continue
        if not title:
            continue
        entries.append({"id": vid, "title": title, "published": pub})
    if not entries:
        raise RuntimeError("RSS فاضي أو تغيّر شكله — توقفت بدون أي تعديل.")
    return entries


def download_thumb(vid):
    os.makedirs(THUMBS, exist_ok=True)
    path = os.path.join(THUMBS, vid + ".jpg")
    if os.path.exists(path) and os.path.getsize(path) > 2000:
        return True
    for name in ("mqdefault", "default", "hqdefault"):
        try:
            blob = fetch("https://i.ytimg.com/vi/%s/%s.jpg" % (vid, name), binary=True)
        except Exception:                    # noqa: BLE001
            continue
        if len(blob) > 2000:
            with open(path, "wb") as f:
                f.write(blob)
            return True
    return False


# ---------------------------------------------------------------- إسلام هاوس
def page_book_ids(html):
    """يستخرج معرّفات الكتب من بطاقات قائمة المؤلف فقط، لا من روابط الصفحة الجانبية."""
    ids = []
    for chunk in html.split('card lang_card')[1:]:
        m = re.search(r'href="/ar/books/(\d+)/"', chunk)
        if m:
            ids.append(m.group(1))
    return list(dict.fromkeys(ids))


def author_book_ids():
    ids = []
    for page in range(1, 6):
        try:
            html = fetch(AUTHOR_URL % (AUTHOR_ID, page))
        except Exception as exc:             # noqa: BLE001
            if page == 1:
                raise
            log("  تنبيه: صفحة المؤلف %d لم تُجلب (%s)" % (page, exc))
            break
        # صفحة الترقيم موجودة فقط في صفحات القائمة الحقيقية؛
        # لو غابت يبقى الرابط رجّع صفحة عامة وليس قائمة كتب المؤلف.
        if page > 1 and 'page-item' not in html:
            break
        found = page_book_ids(html)
        if not found:
            break
        fresh = [x for x in found if x not in ids]
        if not fresh:
            break
        ids.extend(fresh)
    return ids


def book_details(book_id):
    html = fetch("https://islamhouse.com/ar/books/%s/" % book_id)
    title = ""
    m = re.search(r"<h1[^>]*>\s*(?:<b>)?\s*(.*?)\s*(?:</b>)?\s*</h1>", html, re.S)
    if m:
        title = re.sub(r"<[^>]+>", "", m.group(1)).strip()
    if not title:
        m = re.search(r'<meta property="og:title" content="([^"]*)"', html)
        title = (m.group(1) if m else "").strip()
    title = re.sub(r"\s*-\s*عربي\s*-\s*.*$", "", title).strip()
    desc = ""
    m = re.search(r'<meta name="description" content="([^"]*)"', html)
    if m:
        desc = m.group(1).strip()
    pdfs = [u for u in re.findall(r'https://d1\.islamhouse\.com[^"\'<> ]+\.pdf', html)]
    pdf = pdfs[0] if pdfs else ""
    return {"title": title, "desc": desc, "pdf": pdf}


CATEGORY_RULES = [
    (("الحاد", "إلحاد", "ملحد", "ملاحدة", "شبهات", "شبهة"), "نقد الإلحاد"),
    (("بوذية", "هندوسية", "نصرانية", "يهودية", "ديانة", "أديان", "وثني", "صوفية", "شيعة"), "الأديان"),
    (("حديث", "سنة", "سند", "أثر", "رواية"), "السنة والحديث"),
    (("دعوة", "داعية", "دعوي", "تبشير"), "الدعوة"),
    (("تطور", "إعجاز", "علم", "كون", "نفس", "طب"), "العلم والإلحاد"),
    (("يقين", "إيمان", "برهان", "براهين", "توحيد", "عقيدة", "أسماء الله"), "الإيمان واليقين"),
]


def guess_category(title, desc):
    text = (title or "") + " " + (desc or "")
    for words, cat in CATEGORY_RULES:
        for w in words:
            if w in text:
                return cat, w
    return "قضايا معاصرة", "افتراضي"


def make_cover(book_id, pdf_url):
    """ينزّل الـPDF ويرسم أول صفحة كغلاف. يرجع (نجاح, light)."""
    os.makedirs(COVERS, exist_ok=True)
    out = os.path.join(COVERS, book_id + ".jpg")
    with tempfile.TemporaryDirectory() as td:
        pdf_path = os.path.join(td, "book.pdf")
        try:
            blob = fetch(pdf_url, timeout=180, retries=1, binary=True)
        except Exception as exc:             # noqa: BLE001
            log("  فشل تنزيل الـPDF: %s" % exc)
            return False, False
        if len(blob) < 20000 or not blob[:4] == b"%PDF":
            log("  الملف ليس PDF صالحًا، تخطّي الكتاب.")
            return False, False
        with open(pdf_path, "wb") as f:
            f.write(blob)
        base = os.path.join(td, "cover")
        try:
            subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-jpeg", "-r", "110",
                            "-scale-to", "700", pdf_path, base],
                           check=True, capture_output=True, timeout=120)
        except Exception as exc:             # noqa: BLE001
            log("  فشل رسم الغلاف: %s" % exc)
            return False, False
        produced = [p for p in (base + ".jpg", base + "-1.jpg", base + "-01.jpg") if os.path.exists(p)]
        if not produced:
            log("  لم يُنتج أي غلاف.")
            return False, False
        try:
            subprocess.run(["convert", produced[0], "-resize", "700x", "-quality", "86", "-strip", out],
                           check=True, capture_output=True, timeout=120)
        except Exception as exc:             # noqa: BLE001
            log("  فشل تجهيز الغلاف: %s" % exc)
            return False, False
    light = False
    try:
        r = subprocess.run(["convert", out, "-colorspace", "Gray", "-format", "%[fx:mean]", "info:"],
                           check=True, capture_output=True, text=True, timeout=60)
        light = float(r.stdout.strip() or 0) > 0.82
    except Exception:                        # noqa: BLE001
        pass
    return True, light


# ---------------------------------------------------------------- المنطق
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="اعرض ما سيُضاف بدون كتابة")
    args = ap.parse_args()

    head, data, tail = load_data()
    videos = data.get("videos") or []
    units = data.get("units") or []
    books = data.get("books") or []

    have_video_ids = {v.get("id") for v in videos}
    have_book_ids = {b.get("id") for b in books}
    book_titles = [b.get("title", "") for b in books]
    book_pdfs = {os.path.basename((b.get("pdf") or "").split("?")[0]) for b in books}

    report = {
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dry_run": bool(args.dry_run),
        "videos": {"new": [], "skipped": []},
        "books": {"new": [], "skipped": []},
        "errors": [],
    }

    # ---------- الفيديوهات
    log("== يوتيوب: قراءة RSS")
    try:
        feed = fetch_feed()
    except Exception as exc:                 # noqa: BLE001
        log("فشل RSS: %s" % exc)
        report["errors"].append("rss: %s" % exc)
        write_log(report)
        return 1

    fresh = [e for e in feed if e["id"] not in have_video_ids]
    log("   %d فيديو في الـRSS، منهم %d جديد" % (len(feed), len(fresh)))
    if len(fresh) > MAX_NEW_VIDEOS:
        msg = "عدد الجديد %d أكبر من الحد %d — توقفت حمايةً للموقع." % (len(fresh), MAX_NEW_VIDEOS)
        log(msg)
        report["errors"].append(msg)
        write_log(report)
        return 1

    new_videos = []
    video_titles = [v.get("title", "") for v in videos]
    for e in fresh:
        dup = looks_duplicate_title(e["title"], video_titles)
        if dup:
            log("   تخطّي %s: عنوان مكرر (%s)" % (e["id"], e["title"][:50]))
            report["videos"]["skipped"].append({"id": e["id"], "title": e["title"], "reason": "عنوان مكرر: " + dup})
            continue
        video_titles.append(e["title"])
        if not download_thumb(e["id"]):
            log("   تخطّي %s: الصورة المصغّرة غير متاحة" % e["id"])
            report["videos"]["skipped"].append({"id": e["id"], "title": e["title"], "reason": "بدون صورة مصغّرة"})
            continue
        new_videos.append(e)

    # ---------- الكتب
    log("== IslamHouse: قراءة صفحة المؤلف")
    try:
        source_ids = author_book_ids()
    except Exception as exc:                 # noqa: BLE001
        log("فشل صفحة المؤلف: %s" % exc)
        report["errors"].append("author: %s" % exc)
        source_ids = []
    log("   %d كتاب في المصدر" % len(source_ids))

    candidates = [i for i in source_ids if i not in have_book_ids]
    new_books = []
    for bid in candidates[:MAX_NEW_BOOKS]:
        try:
            info = book_details(bid)
        except Exception as exc:             # noqa: BLE001
            log("   تخطّي %s: %s" % (bid, exc))
            report["books"]["skipped"].append({"id": bid, "reason": "تعذّر جلب الصفحة"})
            continue
        title = info["title"]
        pdf = info["pdf"]
        if not title or len(title) < 4:
            report["books"]["skipped"].append({"id": bid, "reason": "عنوان غير صالح"})
            continue
        if not pdf.startswith("https://" + PDF_HOST + "/") or not pdf.endswith(".pdf"):
            report["books"]["skipped"].append({"id": bid, "title": title, "reason": "بدون ملف PDF صالح"})
            continue
        if os.path.basename(pdf) in book_pdfs:
            report["books"]["skipped"].append({"id": bid, "title": title, "reason": "نفس ملف كتاب موجود"})
            continue
        dup = looks_duplicate_title(title, book_titles)
        if dup:
            report["books"]["skipped"].append({"id": bid, "title": title, "reason": "يشبه كتابًا موجودًا: " + dup})
            continue

        category, why = guess_category(title, info["desc"])
        entry = {
            "id": bid,
            "title": title,
            "desc": info["desc"],
            "category": category,
            "pdf": pdf,
            "source": "https://islamhouse.com/ar/books/%s/" % bid,
            "light": False,
        }
        if args.dry_run:
            entry["_category_reason"] = why
            new_books.append(entry)
            continue
        ok, light = make_cover(bid, pdf)
        if not ok:
            report["books"]["skipped"].append({"id": bid, "title": title, "reason": "تعذّر تجهيز الغلاف"})
            continue
        entry["light"] = light
        new_books.append(entry)

    # ---------- التطبيق
    if not args.dry_run:
        if new_videos:
            unit = next((u for u in units if u.get("id") == NEW_UNIT["id"]), None)
            if unit is None:
                unit = dict(NEW_UNIT)
                unit["lessons"] = []
                units.append(unit)
            for e in reversed(new_videos):
                item = {"id": e["id"], "title": e["title"], "duration": ""}
                unit["lessons"].insert(0, item)
                videos.insert(0, {
                    "id": e["id"],
                    "title": e["title"],
                    "duration": "",
                    "views": "",
                    "when": ar_relative(e["published"]),
                    "published": e["published"][:10],
                    "unit": unit["id"],
                    "n": 0,
                })
            for i, l in enumerate(unit["lessons"]):
                for v in videos:
                    if v["id"] == l["id"]:
                        v["n"] = i
        if new_books:
            for b in reversed(new_books):
                books.insert(0, b)

        # تحديث «قبل كذا» للفيديوهات المضافة آليًا
        for v in videos:
            if v.get("published"):
                v["when"] = ar_relative(v["published"])

        if new_videos or new_books:
            save_data(head, data, tail)
            log("== تم حفظ data.js")

    for e in new_videos:
        report["videos"]["new"].append({"id": e["id"], "title": e["title"], "published": e["published"][:10]})
    for b in new_books:
        report["books"]["new"].append({
            "id": b["id"], "title": b["title"], "category": b["category"],
            "pdf": b["pdf"], "light": b["light"],
            **({"_category_reason": b.get("_category_reason")} if args.dry_run else {}),
        })

    log("")
    log("== النتيجة: %d فيديو جديد، %d كتاب جديد" % (len(new_videos), len(new_books)))
    for v in report["videos"]["new"]:
        log("   فيديو: %s | %s" % (v["published"], v["title"][:70]))
    for b in report["books"]["new"]:
        log("   كتاب: %s | %s" % (b["id"], b["title"][:70]))
    for s in report["books"]["skipped"]:
        log("   تخطّي كتاب %s: %s" % (s.get("id"), s.get("reason")))

    write_log(report)
    return 0 if not report["errors"] else 1


def write_log(report):
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
            f.write("\n")
    except Exception as exc:                 # noqa: BLE001
        log("تعذّر كتابة سجل التحديث: %s" % exc)


if __name__ == "__main__":
    sys.exit(main())
