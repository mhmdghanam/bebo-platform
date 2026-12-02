#!/usr/bin/env python3
"""Runs on Netlify after build.py.

Copies the app pages (login, account, admin) and shared app assets from
app-shell/ into dist/, vendors the supabase-js browser bundle, and appends the
app's security headers (CSP) to dist/_headers.

Python port of the original tools/assemble.js, so the build command stays:
    python3 build.py && python3 tools/assemble.py
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SHELL = ROOT / "app-shell"
VENDOR = ROOT / "node_modules/@supabase/supabase-js/dist/umd/supabase.js"
PAGES = ("login", "account", "admin")
MARK = "# BEBO-APP-HEADERS"


def fail(msg: str) -> None:
    print(msg, file=sys.stderr)
    sys.exit(1)


def copy_dir(name: str) -> None:
    src = SHELL / name
    if not src.is_dir():
        fail(f"app-shell/{name}/ not found")
    shutil.copytree(src, DIST / name, dirs_exist_ok=True)


def main() -> None:
    if not DIST.is_dir():
        fail("dist/ not found: build.py must run first")

    # Until the phase-3 overlay is uploaded, keep the site deployable.
    if not SHELL.is_dir():
        print("warning: app-shell/ not found; skipping app assembly")
        return

    for page in PAGES:
        copy_dir(page)
    copy_dir("app-assets")

    if not VENDOR.is_file():
        fail("supabase-js missing: run npm install")
    vendor_dir = DIST / "app-assets/vendor"
    vendor_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(VENDOR, vendor_dir / "supabase.js")

    headers_app = SHELL / "_headers.app"
    if not headers_app.is_file():
        fail("app-shell/_headers.app not found")
    hp = DIST / "_headers"
    old = hp.read_text(encoding="utf-8") if hp.exists() else ""
    if MARK not in old:
        hp.write_text(
            old.rstrip("\n") + "\n\n" + headers_app.read_text(encoding="utf-8"),
            encoding="utf-8",
        )

    print("app assembled into dist/")


if __name__ == "__main__":
    main()
