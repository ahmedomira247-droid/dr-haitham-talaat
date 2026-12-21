#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني assets/js/i18n-data.js من /workspace/i18n/*.json + content/*.json."""
import json, os, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "i18n")
if not os.path.isdir(SRC):
    SRC = "/workspace/i18n"
CONTENT = os.path.join(SRC, "content")
LANGS = ["ar", "en", "zh", "ja", "ko", "fr", "de", "bn", "ur", "fa", "id", "tr", "ms"]

META = {
    "ar": ("العربية", "rtl"), "en": ("English", "ltr"), "zh": ("中文", "ltr"),
    "ja": ("日本語", "ltr"), "ko": ("한국어", "ltr"), "fr": ("Français", "ltr"),
    "de": ("Deutsch", "ltr"), "bn": ("বাংলা", "ltr"), "ur": ("اردو", "rtl"),
    "fa": ("فارسی", "rtl"), "id": ("Bahasa Indonesia", "ltr"), "tr": ("Türkçe", "ltr"),
    "ms": ("Bahasa Melayu", "ltr"),
}

data = {}
for lang in LANGS:
    base_path = os.path.join(SRC, "%s_full.json" % lang if lang in ("ar", "en") else "%s.json" % lang)
    with open(base_path, encoding="utf-8") as f:
        d = json.load(f)
    with open(os.path.join(CONTENT, "%s.json" % lang), encoding="utf-8") as f:
        d.update(json.load(f))
    data[lang] = d

import re as _re
PLURAL = _re.compile(r"^count\.[a-z]+\.(zero|one|two|few|many|other)$")
keysets = {lang: {k for k in data[lang] if not PLURAL.match(k)} for lang in LANGS}
base = keysets["ar"]
for lang in LANGS:
    missing = base - keysets[lang]
    extra = keysets[lang] - base
    assert not missing, "%s ناقصه: %s" % (lang, sorted(missing)[:5])
    assert not extra, "%s زايد فيه: %s" % (lang, sorted(extra)[:5])
assert all(len(keysets[l]) == len(base) for l in LANGS), "عدد المفاتيح مختلف"
print("مفاتيح لكل لغة:", len(base))

langs_js = [{"code": l, "native": META[l][0], "dir": META[l][1]} for l in LANGS]
out = ("/* i18n-data.js — %d لغة × %d مفتاح. مُولَّد من make_i18n.py؛ عدّل النصوص في i18n/*.json. */\n" % (len(LANGS), len(base)))
out += "window.HT_LANGS = " + json.dumps(langs_js, ensure_ascii=False) + ";\n"
out += "window.HT_I18N_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n"
with open(os.path.join(ROOT, "assets/js/i18n-data.js"), "w", encoding="utf-8") as f:
    f.write(out)
print("i18n-data.js:", round(len(out) / 1024), "KB")
