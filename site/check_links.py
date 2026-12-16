#!/usr/bin/env python3
"""Check every link in the generated site.

    python3 site/check_links.py              # internal links and #anchors (fast, offline)
    python3 site/check_links.py --external   # also fetch every external http(s) link
    python3 site/check_links.py --root=DIR   # check a site built with build.py --out=DIR

Internal: each href/src that starts with "/" or "#" must name a file the repository serves
(a directory means its index.html), and a #fragment must match an id on the target page.
Exit 1 on any failure. Standard library only.
"""

from __future__ import annotations

import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urlparse

ROOT = Path(next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--root=")),
                  Path(__file__).resolve().parent.parent)).resolve()
SKIP_DIRS = {".git", "site", "node_modules", ".github"}


class Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        for key in ("href", "src"):
            v = a.get(key)
            if v and not (tag == "link" and a.get("rel") in ("canonical", "preconnect")):
                self.links.append(v)
        if tag == "meta" and a.get("property") in ("og:image", "og:url"):
            self.links.append(a.get("content", ""))


def pages() -> list[Path]:
    return [p for p in ROOT.rglob("*.html")
            if not SKIP_DIRS & set(p.relative_to(ROOT).parts)]


def parse(p: Path) -> Links:
    x = Links()
    x.feed(p.read_text(encoding="utf-8"))
    return x


def target(path: str) -> Path:
    f = ROOT / path.lstrip("/")
    return f / "index.html" if path.endswith("/") or f.is_dir() else f


def main() -> int:
    external = "--external" in sys.argv
    parsed = {p: parse(p) for p in pages()}
    errors, outside = [], {}
    for page, x in parsed.items():
        rel = "/" + str(page.relative_to(ROOT))
        for link in x.links:
            if link.startswith("https://netcloak.app/"):
                link = link[len("https://netcloak.app"):]
            if link.startswith(("mailto:", "tel:", "data:")):
                continue
            if link.startswith(("http://", "https://")):
                outside.setdefault(link, rel)
                continue
            url, frag = urldefrag(link)
            if not url:
                f = page
            elif url.startswith("/"):
                f = target(urlparse(url).path)
            else:
                f = target(str((page.parent / url).relative_to(ROOT)))
            if not f.exists():
                errors.append(f"{rel}: {link} -> missing {f.relative_to(ROOT)}")
            elif frag and f.suffix == ".html":
                ids = (parsed.get(f) or parse(f)).ids
                if frag not in ids:
                    errors.append(f"{rel}: {link} -> no id {frag!r}")
    print(f"{len(parsed)} pages, {sum(len(x.links) for x in parsed.values())} links, "
          f"{len(outside)} external")
    if external:
        for url, rel in sorted(outside.items()):
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    status = r.status
            except urllib.error.HTTPError as ex:
                status = ex.code
            except Exception as ex:  # DNS, TLS, timeout
                status = ex.__class__.__name__
            ok = isinstance(status, int) and status < 400
            print(f"  {'ok ' if ok else 'BAD'} {status} {url}")
            if not ok:
                errors.append(f"{rel}: {url} -> {status}")
    for err in errors:
        print("  " + err)
    print("links ok" if not errors else f"{len(errors)} broken link(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
