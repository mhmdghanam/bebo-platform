#!/usr/bin/env python3
"""Fallback site builder for bebo-platform.

This is a stand-in until the original bebo-site build.py is uploaded
(uploading the original file simply replaces this one).

It produces dist/ so the rest of the pipeline (tools/assemble.py) can run:
  * If a static source folder exists (public/, static/, site/ or src/),
    its contents are copied into dist/.
  * Otherwise a placeholder index.html is generated.
"""
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
CONFIG = ROOT / "site.config.json"
SOURCE_DIRS = ("public", "static", "site", "src")


def load_config() -> dict:
    if CONFIG.is_file():
        try:
            return json.loads(CONFIG.read_text(encoding="utf-8"))
        except json.JSONDecodeError as err:
            print(f"[build] warning: site.config.json is not valid JSON ({err}); using defaults.")
    return {}


def placeholder(cfg: dict) -> str:
    title = html.escape(str(cfg.get("name") or cfg.get("title") or "Bebo"))
    app_link = '<p><a href="/login/">تسجيل الدخول</a></p>' if (ROOT / "app-shell").is_dir() else ""
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
  body {{ margin:0; min-height:100vh; display:grid; place-items:center;
         font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;
         background:#0f172a; color:#e2e8f0; text-align:center; padding:2rem; }}
  h1 {{ font-size:2.5rem; margin:0 0 .5rem; }}
  p {{ color:#94a3b8; max-width:32rem; line-height:1.7; }}
  a {{ color:#38bdf8; }}
</style>
</head>
<body>
  <main>
    <h1>{title}</h1>
    <p>الموقع قيد الإعداد. سيظهر المحتوى هنا قريبًا.</p>
    {app_link}
  </main>
</body>
</html>
"""


def main() -> None:
    cfg = load_config()
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    for name in SOURCE_DIRS:
        src = ROOT / name
        if src.is_dir():
            shutil.copytree(src, DIST, dirs_exist_ok=True)
            print(f"[build] copied {name}/ into dist/")
            break
    else:
        print("[build] no site source folder found; generating placeholder page.")

    index = DIST / "index.html"
    if not index.exists():
        index.write_text(placeholder(cfg), encoding="utf-8")
        print("[build] wrote dist/index.html")


if __name__ == "__main__":
    main()
