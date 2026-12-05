#!/usr/bin/env python3
"""Build what GitHub Pages serves now: a redirect for every old URL.

The lookup moved to https://shohel.bro.bd/routing-number, with a page per bank
under the same slug. Pages cannot send a 301, so each old page becomes a stub
that redirects at once and names the new page as canonical, which search
engines read as a permanent move. `site/` itself is unchanged and still runs
locally.

usage: python3 scripts/build_redirects.py <out-dir>
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEW = "https://shohel.bro.bd/routing-number"

# The old search kept its state in the hash (#/r/<routing>); the new one reads ?q=.
DEEP = (
    r"var m=location.hash.match(/^#\/r\/(\d{9})$/);"
    f'location.replace("{NEW}"+(m?"?q="+m[1]+"#search":""));'
)


def stub(url: str, script: str = "") -> str:
    refresh = f'<meta http-equiv="refresh" content="0; url={url}">'
    if script:
        # A meta refresh would race the script and drop the ?q=, so it is
        # only the fallback when scripts are off.
        refresh = f"<script>{script}</script><noscript>{refresh}</noscript>"
    return (
        '<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n'
        "<title>Moved to shohel.bro.bd</title>\n"
        f'<link rel="canonical" href="{url}">\n{refresh}\n'
        f'<p>This page moved to <a href="{url}">{url}</a>.</p>\n'
    )


def main(out: Path) -> None:
    slugs = sorted(p.parent.name for p in (ROOT / "site" / "banks").glob("*/index.html"))
    assert slugs, "no bank pages under site/banks"
    out.mkdir(parents=True, exist_ok=True)
    for name in ("index.html", "404.html"):
        (out / name).write_text(stub(NEW, DEEP), encoding="utf-8")
    for slug in slugs:
        page = out / "banks" / slug / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(stub(f"{NEW}/{slug}"), encoding="utf-8")
    print(f"{len(slugs)} bank redirects + index + 404 -> {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
