#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني فهرس البحث (assets/js/search-index.js) من data.js + ترجمات العناوين."""
import json, os, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(ROOT, "assets/js/data.js"), encoding="utf-8").read()
data = json.loads(src[src.index("{"):src.rindex("}") + 1])

# ترجمات عناوين الوحدات والكتب في كل اللغات، للبحث بها في أي لغة.
# المصدر مجلد الترجمات لو موجود؛ وإلا بنحافظ على الترجمات المخزّنة في الفهرس الحالي
# (مهم عشان التشغيل الآلي على GitHub Actions ميعملش فهرس من غير ترجمات).
tr = {}
for path in glob.glob("/workspace/i18n/content/*.json"):
    lang = os.path.basename(path)[:-5]
    tr[lang] = json.load(open(path, encoding="utf-8"))

old_x = {}
if not tr:
    try:
        _old = open(os.path.join(ROOT, "assets/js/search-index.js"), encoding="utf-8").read()
        for _it in json.loads(_old[_old.index("["):_old.rindex("]") + 1]):
            if _it.get("x"):
                old_x[_it["id"]] = _it["x"]
    except Exception:
        old_x = {}


def alt(prefix, item_id):
    out = []
    for lang, d in tr.items():
        v = d.get(prefix + item_id)
        if v and v not in out:
            out.append(v)
    return " | ".join(out)


items = []
for u in data["units"]:
    items.append({"k": "unit", "id": u["id"], "t": u["title"],
                  "s": u.get("desc", ""), "x": alt("u.", u["id"]) or old_x.get(u["id"], "")})
    for i, l in enumerate(u.get("lessons", [])):
        items.append({"k": "video", "id": l["id"], "u": u["id"], "i": i,
                      "t": l["title"], "s": u["title"]})
for b in data["books"]:
    items.append({"k": "book", "id": b["id"], "t": b["title"], "c": b.get("category", ""),
                  "s": b.get("desc", "")[:400], "x": alt("b.", b["id"]) or old_x.get(b["id"], "")})

out = "window.HT_SEARCH_INDEX = " + json.dumps(items, ensure_ascii=False, separators=(",", ":")) + ";\n"
open(os.path.join(ROOT, "assets/js/search-index.js"), "w", encoding="utf-8").write(out)
print("search index:", len(items), "items", round(len(out) / 1024), "KB")
