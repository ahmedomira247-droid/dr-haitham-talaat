#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يولّد assets/css/tokens.css للون معيّن — نفس بنية أوكتوكود بالحرف، واللون بس هو اللي يتغيّر."""
import sys, os

ROOT = os.path.dirname(os.path.abspath(__file__))

VARIANTS = {
    "emerald": {
        "name": "زمردي",
        "accent": "#10b981",
        "accent2": "#059669",
        "accent3": "#3b6fd4",
        "rgb": "16, 185, 129",
        "rgb2": "5, 150, 105",
        "rgb3": "59, 111, 212",
        "soft": "rgba(16, 185, 129, 0.14)",
        "border": "rgba(16, 185, 129, 0.38)",
        "text": "#34d399",
        "grad": "linear-gradient(135deg, #0d8a68 0%, #06604a 100%)",
        "grad_hover": "linear-gradient(135deg, #10b981 0%, #059669 100%)",
        "shadow": "0 10px 30px rgba(16, 185, 129, 0.35)",
    },
    "violet": {
        "name": "بنفسجي",
        "accent": "#8b5cf6",
        "accent2": "#6d28d9",
        "accent3": "#d946a8",
        "rgb": "139, 92, 246",
        "rgb2": "109, 40, 217",
        "rgb3": "217, 70, 168",
        "soft": "rgba(139, 92, 246, 0.14)",
        "border": "rgba(139, 92, 246, 0.38)",
        "text": "#b39dff",
        "grad": "linear-gradient(135deg, #7c3aed 0%, #5b21b6 100%)",
        "grad_hover": "linear-gradient(135deg, #8b5cf6 0%, #6d28d9 100%)",
        "shadow": "0 10px 30px rgba(139, 92, 246, 0.35)",
    },
}

TEMPLATE = """/* ==========================================================================
   tokens.css — قيم الهوية كلها في مكان واحد
   نفس بنية أوكتوكود بالحرف: نفس درجات الأسطح والحدود والنص، ونفس الإضاءات
   ونفس تدرّج الأزرار. اللي بيتغيّر هو لون التمييز بس: {name}
   ========================================================================== */
:root {{
  color-scheme: dark;

  /* ---------- الأسطح ---------- */
  --bg: #0f0f11;
  --bg-2: #141416;
  --surface: #1c1c1f;
  --surface-2: #232327;
  --surface-3: #2a2a2f;
  --border: rgba(255, 255, 255, 0.08);
  --border-strong: rgba(255, 255, 255, 0.14);

  /* ---------- النص ---------- */
  --text: #f5f5f7;
  --text-2: #c4c4cc;
  --text-3: #9a9aa5;

  /* ---------- لون التمييز ({name}) ---------- */
  --accent: {accent};
  --accent-2: {accent2};
  --accent-3: {accent3};
  --accent-rgb: {rgb};
  --accent2-rgb: {rgb2};
  --accent3-rgb: {rgb3};
  --accent-soft: {soft};
  --accent-border: {border};
  --accent-text: {text};
  /* تدرّج الأزرار مضبوط ليبقى النص الأبيض عليه مقروءًا (WCAG AA) */
  --grad-accent: {grad};
  --grad-accent-hover: {grad_hover};
  --green: #4ade80;
  --green-soft: rgba(74, 222, 128, 0.14);
  --red: #ff6b6b;
  --yellow: #fbbf24;

  /* ---------- لوحة الكود (تُستخدم في المشغّل) ---------- */
  --code-bg: #121214;
  --code-gutter: #6b6b76;

  /* ---------- الحواف ---------- */
  --r-sm: 8px;
  --r-md: 14px;
  --r-lg: 20px;
  --r-xl: 28px;
  --r-pill: 999px;

  /* ---------- مقياس المسافات ---------- */
  --s-1: 4px;
  --s-2: 8px;
  --s-3: 12px;
  --s-4: 16px;
  --s-5: 24px;
  --s-6: 32px;
  --s-7: 48px;
  --s-8: 64px;
  --s-9: 96px;

  /* ---------- الخطوط ---------- */
  --font-ar: "IBM Plex Sans Arabic", "Cairo", "Tajawal", system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-mono: "JetBrains Mono", "IBM Plex Sans Arabic", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  --fs-xs: 0.8125rem;
  --fs-sm: 0.9375rem;
  --fs-md: 1.0625rem;
  --fs-lg: 1.25rem;
  --fs-xl: clamp(1.5rem, 1.1rem + 1.4vw, 2rem);
  --fs-2xl: clamp(1.875rem, 1.2rem + 2.4vw, 2.75rem);
  --fs-hero: clamp(2.25rem, 1.2rem + 4.2vw, 4.25rem);
  --lh: 1.75;

  /* ---------- الظلال ---------- */
  --shadow-1: 0 1px 2px rgba(0, 0, 0, 0.4);
  --shadow-2: 0 12px 32px rgba(0, 0, 0, 0.45);
  --shadow-accent: {shadow};

  /* ---------- التخطيط ---------- */
  --container: 1200px;
  --header-h: 72px;
  --ease: cubic-bezier(0.2, 0.8, 0.2, 1);
}}
"""

if __name__ == "__main__":
    variant = sys.argv[1] if len(sys.argv) > 1 else "emerald"
    target = sys.argv[2] if len(sys.argv) > 2 else ROOT
    spec = VARIANTS[variant]
    css = TEMPLATE.format(**spec)
    with open(os.path.join(target, "assets/css/tokens.css"), "w", encoding="utf-8") as f:
        f.write(css)
    print("tokens:", variant, "->", target)
