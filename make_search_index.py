#!/usr/bin/env python3
"""يبني فهرس البحث الذكي (assets/js/search-index.js) من data.js — يشتغل أوفلاين."""
import json, re, os

ROOT = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(ROOT, "assets/js/data.js"), encoding="utf-8").read()
data = json.loads(src[src.index("{"):src.rindex("}") + 1])

items = []
for u in data["units"]:
    items.append({"k": "unit", "id": u["id"], "t": u["title"], "s": u.get("desc", "")})
    for i, l in enumerate(u.get("lessons", [])):
        items.append({
            "k": "video", "id": l["id"], "u": u["id"], "i": i,
            "t": l["title"], "s": u["title"],
        })
for b in data["books"]:
    items.append({"k": "book", "id": b["id"], "t": b["title"], "s": b.get("desc", "")[:400]})

out = "window.HT_SEARCH_INDEX = " + json.dumps(items, ensure_ascii=False, separators=(",", ":")) + ";\n"
open(os.path.join(ROOT, "assets/js/search-index.js"), "w", encoding="utf-8").write(out)
print("search index:", len(items), "items", round(len(out) / 1024), "KB")
