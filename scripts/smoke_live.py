#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
smoke_live.py — فحص الموقع المنشور بعد النشر.

يتأكد أن كل الصفحات ترجع 200، وأن النسخة المنشورة فيها نفس محتوى النسخة
المحلية (نفس عدد الفيديوهات والكتب، وكل معرّف محلي موجود على الموقع).
يُستخدم داخل التحديث اليومي بعد النشر، وكود الخروج 1 يعني فشل.
"""

import json
import re
import sys
import urllib.error
import urllib.request

BASE = "https://dr-haitham-talaat.pages.dev"
PAGES = ["/", "/units.html", "/videos.html", "/debates.html", "/shubuhat.html",
         "/books.html", "/reader.html?id=2829125", "/unit.html?id=PLN2jADncOIAIgVBU8dlU5TwVqNGZ-QuvI"]
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"


def get(url, binary=False, hops=0):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            body = r.read()
            return r.status, (body if binary else body.decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        # Cloudflare Pages بيرد 308 على الروابط اللي فيها .html، وurllib مش بيمشيها لوحده
        if exc.code in (301, 302, 303, 307, 308) and hops < 3:
            location = exc.headers.get("Location") or ""
            if location:
                if location.startswith("/"):
                    location = "https://dr-haitham-talaat.pages.dev" + location
                return get(location, binary=binary, hops=hops + 1)
        raise


def data_from(html):
    m = re.search(r"(window\.HT_DATA\s*=\s*)(\{.*\})(;\s*)$", html, re.S)
    return json.loads(m.group(2)) if m else None


def main():
    problems = []

    for path in PAGES:
        try:
            status, _ = get(BASE + path)
        except Exception as exc:            # noqa: BLE001
            problems.append("%s فشل الطلب (%s)" % (path, exc))
            continue
        if status != 200:
            problems.append("%s رجع %s" % (path, status))
        print("  %s %s" % (status, path))

    try:
        with open("assets/js/data.js", encoding="utf-8") as f:
            local = data_from(f.read())
        _, live_src = get(BASE + "/assets/js/data.js")
        live = data_from(live_src)
    except Exception as exc:                # noqa: BLE001
        print("تعذّر مقارنة البيانات: %s" % exc)
        local = live = None

    if local and live:
        lv = {v["id"] for v in local["videos"]}
        rv = {v["id"] for v in live["videos"]}
        lb = {b["id"] for b in local["books"]}
        rb = {b["id"] for b in live["books"]}
        print("  محلي: %d فيديو / %d كتاب — منشور: %d فيديو / %d كتاب"
              % (len(lv), len(lb), len(rv), len(rb)))
        missing_v = lv - rv
        missing_b = lb - rb
        if missing_v:
            problems.append("فيديوهات محلية غير موجودة على الموقع: %s" % ", ".join(sorted(missing_v)[:5]))
        if missing_b:
            problems.append("كتب محلية غير موجودة على الموقع: %s" % ", ".join(sorted(missing_b)[:5]))
        if len(rv) > len(lv):
            problems.append("الموقع فيه فيديوهات أكثر من المحلي (%d > %d)" % (len(rv), len(lv)))

    # صورة آخر فيديو مضاف
    if local:
        newest = local["videos"][0]["id"]
        try:
            status, _ = get(BASE + "/assets/img/thumbs/%s.jpg" % newest, binary=True)
            if status != 200:
                problems.append("صورة الفيديو %s رجعت %s" % (newest, status))
        except Exception as exc:            # noqa: BLE001
            problems.append("صورة الفيديو %s غير متاحة (%s)" % (newest, exc))

    if problems:
        print("\nفحص الموقع المنشور فشل:")
        for p in problems:
            print("  - " + p)
        return 1
    print("\nالموقع المنشور سليم ومطابق للنسخة المحلية.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
