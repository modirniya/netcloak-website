#!/usr/bin/env python3
"""Generate netcloak.app.

    python3 site/build.py               # write every page and asset
    python3 site/build.py --check       # report what would change, write nothing (exit 1 if stale)
    python3 site/build.py --sync-legal  # refresh the mirrored legal documents, then build
    python3 site/build.py --ping        # after a deploy: tell IndexNow the sitemap changed
    python3 site/build.py --screens=DIR # import the Monitor screenshots from DIR, then build
    python3 site/build.py --out=DIR [--vpn-closed]
                                        # build into DIR instead of the repository, for review;
                                        # --vpn-closed previews the site once NetCloak VPN has
                                        # closed (content.VPN_CLOSED = True)

Articles come from content.ARTICLES and land under /blog/. Output lands in the repository root,
which is what GitHub Pages serves. Source is this file plus site/content.py. Standard library
only; PIL is used if present to draw the Open Graph images and icons. It is not required for an
ordinary build.
"""

from __future__ import annotations

import datetime
import html
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# --out=DIR writes the site into DIR instead of the repository root (the repository is not
# touched). --vpn-closed, allowed only with --out, previews the closed-VPN wording.
_OUT_ARG = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--out=")), "")
OUT = Path(_OUT_ARG).expanduser().resolve() if _OUT_ARG else ROOT
if "--vpn-closed" in sys.argv:
    if OUT == ROOT:
        raise SystemExit("--vpn-closed is a preview: give --out=DIR. To publish the closed "
                         "wording, set VPN_CLOSED = True in site/content.py.")
    os.environ["NETCLOAK_PREVIEW_VPN_CLOSED"] = "1"
elif OUT == ROOT and os.environ.get("NETCLOAK_PREVIEW_VPN_CLOSED") == "1":
    raise SystemExit("NETCLOAK_PREVIEW_VPN_CLOSED is set: unset it, or build with --out=DIR.")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import content as C  # noqa: E402

CHECK = "--check" in sys.argv
_changed: list[str] = []
PAGES: list[dict] = []   # every indexable page, in the order it was built


def write(rel: str, text: str) -> None:
    path = OUT / rel
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return
    _changed.append(rel)
    if not CHECK:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def write_bytes(rel: str, data: bytes) -> None:
    path = OUT / rel
    if path.exists() and path.read_bytes() == data:
        return
    _changed.append(rel)
    if not CHECK:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def e(s: str) -> str:
    return html.escape(s, quote=True)


# ==================================================================================================
# Layout
# ==================================================================================================

def ld_org() -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": f"{C.SITE}/#organization",
        "name": C.ORG["name"],
        "legalName": C.ORG["legalName"],
        "email": C.ORG["email"],
        "url": C.ORG["url"],
        "logo": f"{C.SITE}/assets/img/icon-512.png",
    }


def ld_website() -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": f"{C.SITE}/#website",
        "url": C.SITE + "/",
        "name": C.NAME,
        "publisher": {"@id": f"{C.SITE}/#organization"},
    }


def ld_app() -> dict:
    # Free to install; no price or paid plan is named (copy rules in content.py).
    return {
        "@context": "https://schema.org",
        "@type": "MobileApplication",
        "@id": f"{C.SITE}/#app",
        "name": C.MONITOR_PLAY_TITLE,
        "alternateName": C.MONITOR,
        "description": C.MONITOR_SHORT,
        "url": C.SITE + "/",
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "Android 10 or later",
        "installUrl": C.MONITOR_PLAY_URL,
        "sameAs": [C.MONITOR_PLAY_URL],
        "image": f"{C.SITE}/assets/img/icon-512.png",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "publisher": {"@id": f"{C.SITE}/#organization"},
    }


def ld_breadcrumb(path: str, label: str, parent: tuple[str, str] | None = None) -> dict:
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": C.SITE + "/"}]
    if parent:
        items.append({"@type": "ListItem", "position": 2, "name": parent[1], "item": C.SITE + parent[0]})
    items.append({"@type": "ListItem", "position": len(items) + 1, "name": label, "item": C.SITE + path})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def ld_article(path: str, A: dict, modified: str) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": A["h1"],
        "description": A["desc"],
        "datePublished": A["published"],
        "dateModified": modified,
        "author": {"@id": f"{C.SITE}/#organization"},
        "publisher": {"@type": "Organization", "name": C.ORG["name"],
                      "logo": {"@type": "ImageObject", "url": f"{C.SITE}/assets/img/icon-512.png"}},
        "mainEntityOfPage": {"@type": "WebPage", "@id": C.SITE + path},
        "image": f"{C.SITE}/assets/img/og-{path.strip('/').replace('/', '-')}.png",
        "inLanguage": "en",
    }


def ld_faq(items: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in items],
    }


def layout(*, path: str, title: str, description: str, body: str,
           ld: list[dict] | None = None, og: str = "og-home.png",
           canonical: str | None = None, nav_current: str = "",
           in_sitemap: bool = True, extra_head: str = "", crumb: str = "",
           crumb_parent: tuple[str, str] | None = None, og_type: str = "website",
           noindex: bool = False) -> str:
    """noindex: a page search engines should not keep (the 404): robots noindex, no canonical."""
    url = C.SITE + path
    canon = canonical or url
    canon_tag = "" if noindex else f'<link rel="canonical" href="{e(canon)}">\n'
    robots = "noindex" if noindex else "index,follow,max-image-preview:large"
    blocks = [ld_org(), ld_website()] + list(ld or [])
    if crumb:
        blocks.append(ld_breadcrumb(path, crumb, crumb_parent))
        mid = (f'<a href="{e(crumb_parent[0])}">{e(crumb_parent[1])}</a><span aria-hidden="true">/</span>'
               if crumb_parent else "")
        body = (f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a>'
                f'<span aria-hidden="true">/</span>{mid}<span aria-current="page">{e(crumb)}</span></nav>'
                + body)
    ld_tags = "".join(
        f'<script type="application/ld+json">{json.dumps(b, ensure_ascii=False)}</script>'
        for b in blocks)
    nav_links = "".join(
        '<a href="{}"{}>{}</a>'.format(
            e(u), ' aria-current="page"' if u == nav_current else "", e(t))
        for u, t in C.NAV)
    verify = (f'<meta name="google-site-verification" content="{e(C.SEARCH_CONSOLE_META_CONTENT)}">\n'
              if C.SEARCH_CONSOLE_META_CONTENT else "")
    if in_sitemap:
        PAGES.append({"path": path})
    year = datetime.date.today().year

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
{canon_tag}<meta name="robots" content="{robots}">
{verify}<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0B1210">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#F4F7F4">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/assets/img/favicon-16.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{e(C.NAME)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:image" content="{C.SITE}/assets/img/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(C.NAME)}: {e(C.TAGLINE)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(description)}">
<meta name="twitter:image" content="{C.SITE}/assets/img/{og}">
<link rel="preload" href="/assets/fonts/IBMPlexSans-Variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/IBMPlexMono-500.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
{extra_head}{ld_tags}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="bar">
    <a class="brand" href="/" aria-label="{e(C.NAME)} home">
      <img src="/assets/img/icon-64.png" alt="" width="32" height="32">
      <span>{e(C.NAME)}</span>
    </a>
    <nav class="site-nav" aria-label="Main">{nav_links}</nav>
    <a class="btn btn-ghost btn-sm" href="{C.MONITOR_PLAY_URL}">Get the app</a>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-foot">
  <div class="foot-grid">
    <div>
      <p class="foot-brand">{e(C.MONITOR)}</p>
      <p class="foot-note">{e(C.MONITOR_SHORT)} For Android. Available on {C.PLAY_LINK}.</p>
    </div>
    <div>
      <p class="foot-h">NetCloak Monitor</p>
      <a href="/">Home</a>
      <a href="/#how">How it works</a>
      <a href="/#screens">Screens</a>
      <a href="/#questions">Questions</a>
      <a href="/blog/">Blog</a>
      <a href="{C.MONITOR_PRIVACY_PATH}">Privacy Policy</a>
    </div>
    <div>
      <p class="foot-h">NetCloak VPN</p>
      <a href="{C.VPN_PATH}">Closing notice</a>
      <a href="/vpn/transparency/">What the server keeps</a>
      <a href="/privacy/">VPN Privacy Policy</a>
      <a href="/terms/">VPN Terms of Use</a>
      <a href="{C.LEGAL_HUB}">Version history</a>
    </div>
    <div>
      <p class="foot-h">Company</p>
      <a href="/about/">About</a>
      <a href="/support/">Support</a>
      <a href="mailto:{C.ORG['email']}">{C.ORG['email']}</a>
    </div>
  </div>
  <p class="fineprint">© {year} {e(C.ORG['legalName'])} · {e(C.NAME)} is a product of {e(C.ORG['name'])}.
  {e(C.WIREGUARD_ATTRIBUTION)} {e(C.PLAY_ATTRIBUTION)}</p>
</footer>
</body>
</html>
"""


# ==================================================================================================
# Stylesheet — dark-first, every colour through a token
# ==================================================================================================

CSS = """/* Generated by site/build.py — do not edit. */
@font-face{font-family:"IBM Plex Sans";font-style:normal;font-weight:100 700;font-display:swap;
  src:url(/assets/fonts/IBMPlexSans-Variable.woff2) format("woff2")}
@font-face{font-family:"IBM Plex Mono";font-style:normal;font-weight:400;font-display:swap;
  src:url(/assets/fonts/IBMPlexMono-400.woff2) format("woff2")}
@font-face{font-family:"IBM Plex Mono";font-style:normal;font-weight:500;font-display:swap;
  src:url(/assets/fonts/IBMPlexMono-500.woff2) format("woff2")}

:root{
  --ground:#0B1210; --raised:#111A16; --sunken:#0F1613;
  --ink:#EAF2EC; --ink-2:#B7C4BC; --ink-3:#8A9890;
  --line:rgba(234,242,236,.12); --line-strong:rgba(234,242,236,.24);
  --accent:#1EC860; --accent-ink:#5FE08F; --accent-soft:rgba(30,200,96,.14);
  --on-accent:#06140B;
  --marathon:#4A90E2; --balanced:#B07CD6; --sprint:#F39C12;
  --sans:"IBM Plex Sans",-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  --mono:"IBM Plex Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  --measure:68ch; --wrap:1080px; --pad:clamp(16px,4vw,28px);
  --ease:cubic-bezier(.2,0,0,1);
  color-scheme:dark;
}
@media (prefers-color-scheme:light){
  :root:not([data-theme="dark"]){
    --ground:#F4F7F4; --raised:#FFFFFF; --sunken:#E9EFEA;
    --ink:#0E1512; --ink-2:#3E4944; --ink-3:#5E6A63;
    --line:rgba(14,21,18,.12); --line-strong:rgba(14,21,18,.22);
    --accent:#117F40; --accent-ink:#0E6E37; --accent-soft:#DDF3E5;
    --on-accent:#FFFFFF;
    --marathon:#2F6FC4; --balanced:#7E43A8; --sprint:#C77A0C;
    color-scheme:light;
  }
}
:root[data-theme="light"]{
  --ground:#F4F7F4; --raised:#FFFFFF; --sunken:#E9EFEA;
  --ink:#0E1512; --ink-2:#3E4944; --ink-3:#5E6A63;
  --line:rgba(14,21,18,.12); --line-strong:rgba(14,21,18,.22);
  --accent:#117F40; --accent-ink:#0E6E37; --accent-soft:#DDF3E5;
  --on-accent:#FFFFFF;
  --marathon:#2F6FC4; --balanced:#7E43A8; --sprint:#C77A0C;
  color-scheme:light;
}

*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:84px}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{animation:none!important;transition:none!important}}
body{margin:0;background:var(--ground);color:var(--ink);font:16px/1.6 var(--sans);
  padding-inline:var(--pad);-webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums}
a{color:var(--accent-ink);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px}
a:hover{text-decoration-thickness:2px}
:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:3px}
img{max-width:100%;height:auto}
h1,h2,h3{text-wrap:balance;line-height:1.12;margin:0;letter-spacing:-.02em;font-weight:600;overflow-wrap:break-word}
h1{font-size:clamp(32px,5vw,50px)}
h2{font-size:clamp(24px,3.2vw,32px)}
h3{font-size:18px;letter-spacing:-.01em}
p{margin:0}
.wrap{max-width:var(--wrap);margin-inline:auto}
.prose{max-width:var(--measure);overflow-wrap:break-word}
.eyebrow{font:500 12px/1 var(--mono);letter-spacing:.12em;text-transform:uppercase;color:var(--accent-ink);margin:0 0 12px}
.lede{font-size:18px;color:var(--ink-2);max-width:var(--measure)}
.skip{position:absolute;left:-9999px;top:0;background:var(--accent);color:var(--on-accent);padding:10px 16px;z-index:20;text-decoration:none}
.skip:focus{left:8px;top:8px}

/* header */
.site-head{position:sticky;top:0;z-index:10;background:color-mix(in srgb,var(--ground) 86%,transparent);
  backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--line);margin-inline:calc(-1 * var(--pad));padding-inline:var(--pad)}
.bar{max-width:var(--wrap);margin-inline:auto;min-height:64px;display:flex;flex-wrap:wrap;align-items:center;gap:0 20px;
  reading-flow:flex-visual} /* on a phone the nav wraps below "Get the app"; Tab follows what is seen */
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font-weight:600;font-size:17px;letter-spacing:-.01em}
.brand img{border-radius:8px}
.site-nav{display:flex;gap:18px;margin-left:auto;font-size:15px}
.site-nav a{color:var(--ink-2);text-decoration:none;padding-block:6px;transition:color .18s var(--ease)}
.site-nav a:hover,.site-nav a[aria-current]{color:var(--ink)}

/* buttons */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:12px 18px;border-radius:9px;font-weight:600;text-decoration:none;font-size:15px;transition:transform .18s var(--ease),background .18s var(--ease)}
.btn-primary{background:var(--accent);color:var(--on-accent)}
.btn-primary:hover{transform:translateY(-1px)}
.btn-ghost{border:1px solid var(--line-strong);color:var(--ink)}
.btn-ghost:hover{border-color:var(--accent);transform:translateY(-1px)}
.btn-sm{padding:8px 13px;min-height:40px;font-size:14px;flex-shrink:0}
.badge-link{display:inline-block;line-height:0;margin-inline:-12px} /* the official artwork's clear space: the badge's edges line up with the text and the next button */
.badge-link img{max-width:none}

/* sections */
section{max-width:var(--wrap);margin-inline:auto;padding-block:56px;border-bottom:1px solid var(--line)}
section:last-of-type{border-bottom:0}
.hero{display:grid;grid-template-columns:1.15fr 1fr;gap:40px;align-items:center;padding-block:56px 64px}
.hero>*{min-width:0}
.hero .sub{margin-top:16px}
.hero .actions{margin-top:22px;display:flex;flex-wrap:wrap;gap:12px;align-items:center}
.small{font-size:13px;color:var(--ink-3);margin-top:14px}

/* the session card, as the app draws it */
.card{background:var(--raised);border:1px solid var(--line);border-radius:16px;padding:22px;display:grid;gap:14px;font-family:var(--mono);box-shadow:0 20px 60px -30px rgba(0,0,0,.5)}
.card .st{display:flex;justify-content:space-between;align-items:center;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-3)}
.card .st b{color:var(--accent-ink);font-weight:500}
.card .time{font-size:clamp(48px,8vw,64px);line-height:1;font-weight:500;letter-spacing:-.03em}
.card .bar{height:8px;border-radius:999px;background:var(--line);overflow:hidden}
.card .bar i{display:block;height:100%;width:100%;background:var(--balanced);border-radius:999px;transition:width 1s linear}
.modes{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.mode{border:1px solid var(--line);border-radius:10px;padding:10px 11px;display:grid;gap:3px;font-size:12px;color:var(--ink-2)}
.mode b{font-weight:500;color:var(--ink)}
.mode.on{box-shadow:inset 0 0 0 2px var(--balanced)}
.mode.marathon b{color:var(--marathon)} .mode.balanced b{color:var(--balanced)} .mode.sprint b{color:var(--sprint)}

/* content blocks */
.grid{display:grid;gap:16px;margin-top:24px}
.grid.three{grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr))}
.panel{background:var(--raised);border:1px solid var(--line);border-radius:12px;padding:18px 20px;display:grid;gap:8px;align-content:start}
.panel h3{font-size:16px}
.panel p{color:var(--ink-2);font-size:15px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(220px,100%),1fr));gap:14px;margin-top:24px}
.tile{border:1px solid var(--line);border-radius:12px;padding:18px;display:grid;gap:6px;background:var(--raised)}
.tile .n{font:500 32px/1 var(--mono);letter-spacing:-.02em}
.tile .n small{font-size:14px;color:var(--ink-3);margin-left:6px;letter-spacing:0}
.tile .x{font:500 12px/1 var(--mono);letter-spacing:.08em;text-transform:uppercase}
.tile.marathon .x,.tile.marathon .n{color:var(--marathon)}
.tile.balanced .x,.tile.balanced .n{color:var(--balanced)}
.tile.sprint .x,.tile.sprint .n{color:var(--sprint)}
.tile p{color:var(--ink-2);font-size:14px}
.stack{display:grid;gap:14px;margin-top:20px;max-width:var(--measure)}
.stack p{color:var(--ink-2)}
.keep{margin-top:22px;max-width:var(--measure);border-left:3px solid var(--accent);background:var(--accent-soft);padding:16px 20px;border-radius:0 10px 10px 0;font-size:17px;line-height:1.65}
.after{margin-top:14px;color:var(--ink-2);max-width:var(--measure)}

/* faq */
.faq{display:grid;gap:0;margin-top:20px;max-width:var(--measure);border-top:1px solid var(--line)}
.faq details{border-bottom:1px solid var(--line)}
.faq summary{cursor:pointer;padding:16px 0;font-weight:500;list-style:none;display:flex;justify-content:space-between;gap:16px;align-items:center}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";font:500 20px/1 var(--mono);color:var(--ink-3);flex-shrink:0}
.faq details[open] summary::after{content:"–"}
.faq details p{color:var(--ink-2);padding:0 0 18px;max-width:var(--measure)}

/* install */
.install{display:flex;flex-wrap:wrap;gap:24px;align-items:center;margin-top:20px}
.install p{color:var(--ink-2)}

/* download page */
.facts{display:grid;grid-template-columns:max-content 1fr;gap:10px 22px;margin:22px 0 0;font-size:15px;max-width:var(--measure)}
.facts dt{color:var(--ink-3);font:500 13px/1.6 var(--mono)}
.facts dd{margin:0;overflow-wrap:anywhere}

/* legal mirror */
.legal{max-width:var(--measure)}
.legal .notice{background:var(--raised);border:1px solid var(--line);border-radius:10px;padding:12px 16px;font-size:14px;color:var(--ink-2);margin-bottom:28px}
.legal h1,.legal h2,.legal h3{margin-top:1.4em;margin-bottom:.5em}
.legal p,.legal li{color:var(--ink-2)}
.legal ul,.legal ol{padding-left:22px}
.legal .version-banner,.legal .document-header,.legal .doc-actions{display:none}
.legal table{border-collapse:collapse;width:100%;font-size:14px}
.legal td,.legal th{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
.legal a,.legal code,.legal td{overflow-wrap:anywhere}

/* content pages */
.crumbs{max-width:var(--wrap);margin:15px auto -37px;font:400 13px/1.4 var(--mono);color:var(--ink-3);display:flex;flex-wrap:wrap;align-items:center;gap:0 10px}
.crumbs a{color:var(--ink-3);text-decoration:none;padding-block:3px}
.crumbs a:hover{color:var(--ink);text-decoration:underline}
.page-hero{padding-block:48px 8px;border-bottom:0}
.page-hero .lede{margin-top:14px}
.prose h2{margin-top:44px}
.prose h2:first-child{margin-top:0}
.prose p{color:var(--ink-2);margin-top:14px}
.prose ul{margin:14px 0 0;padding-left:22px;color:var(--ink-2);display:grid;gap:8px}
.prose ul strong{color:var(--ink);font-weight:600}
.prose .qa{margin-top:44px;border-left:3px solid var(--accent);padding:4px 0 4px 18px}
.prose .qa h2{margin-top:0;font-size:clamp(20px,2.6vw,26px)}
.prose .qa p{color:var(--ink);font-size:17px}
.prose .keep{margin-top:8px}
.prose dl.spec{margin:14px 0 0;display:grid;grid-template-columns:max-content 1fr;gap:10px 22px;max-width:var(--measure)}
.prose dl.spec dt{font:500 13px/1.6 var(--mono);color:var(--ink)}
.prose dl.spec dd{margin:0;color:var(--ink-2);font-size:15px}
.prose .tiles{margin-top:18px}
.prose .install{margin-top:36px}
.faq-page .faq{max-width:var(--measure)}

/* articles */
.byline{font:400 13px/1.6 var(--mono);color:var(--ink-3);margin-top:14px;display:flex;flex-wrap:wrap;gap:6px 18px}
.toc{margin-top:28px;max-width:var(--measure);border:1px solid var(--line);border-radius:12px;padding:16px 20px;background:var(--raised)}
.toc p{font:500 12px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--ink-3);margin:0 0 10px}
.toc ol{margin:0;padding-left:20px;display:grid;gap:6px;font-size:15px}
.toc a{color:var(--ink-2);text-decoration:none}
.toc a:hover{color:var(--ink);text-decoration:underline}
.prose ol{margin:14px 0 0;padding-left:22px;color:var(--ink-2);display:grid;gap:8px}
.posts{display:grid;gap:14px;margin-top:24px;max-width:var(--measure)}
.post{display:grid;gap:8px;border:1px solid var(--line);border-radius:12px;padding:20px 22px;background:var(--raised)}
.post h2{font-size:clamp(20px,2.6vw,24px);margin:0}
.post h2 a{color:var(--ink);text-decoration:none}
.post h2 a:hover{text-decoration:underline}
.post p{color:var(--ink-2);font-size:15px}
.post .byline{margin-top:0}

/* NetCloak Monitor */
.notice-bar{max-width:var(--wrap);margin:18px auto 0;padding:10px 16px;border:1px solid var(--line-strong);border-radius:10px;background:var(--raised);font-size:14px;color:var(--ink-2)}
.notice-bar.inline{margin:0 0 22px;display:inline-block}
.soon{display:inline-flex;align-items:center;gap:8px;margin:0 0 16px;padding:8px 14px;border-radius:999px;background:var(--accent-soft);color:var(--ink);font:500 12px/1 var(--mono);letter-spacing:.08em;text-transform:uppercase}
.soon::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--accent)}
.hero .body{margin-top:14px;color:var(--ink-2);max-width:var(--measure)}
.fig{margin:0;display:grid;gap:10px;justify-items:center;text-align:center;align-content:start}
.fig figcaption{font-size:13px;color:var(--ink-3);max-width:30ch}
.shot{display:block;width:100%;max-width:300px;height:auto;border-radius:20px;border:1px solid var(--line-strong);box-shadow:0 24px 60px -30px rgba(0,0,0,.6);background:#fbf8ff}
.steps{list-style:none;margin:28px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr));gap:16px}
.step{background:var(--raised);border:1px solid var(--line);border-radius:12px;padding:20px;display:grid;gap:10px;align-content:start}
.step .n{font:500 13px/1 var(--mono);color:var(--accent-ink);letter-spacing:.08em}
.step p{color:var(--ink-2);font-size:15px}
.shots{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:18px;margin-top:28px}
.shots-note{margin-top:14px;font-size:14px;color:var(--ink-3);max-width:var(--measure)}
.two-col{display:grid;grid-template-columns:1fr 1fr;gap:40px}
.ticks{list-style:none;margin:20px 0 0;padding:0;display:grid;gap:12px;color:var(--ink-2);max-width:var(--measure)}
.ticks li{padding-left:22px;position:relative}
.ticks li::before{content:"";position:absolute;left:0;top:.62em;width:8px;height:8px;border-radius:2px;background:var(--accent)}
.ticks strong{color:var(--ink);font-weight:600}
.closing{margin-top:32px;max-width:var(--measure);border:1px solid var(--line-strong);border-radius:12px;padding:16px 20px;background:var(--raised)}
.closing p,.prose .closing p{color:var(--ink-2);margin:0}
.closing .eyebrow,.prose .closing .eyebrow{margin:0 0 8px;color:var(--accent-ink)}
.closing strong{color:var(--ink)}
.tbd{display:inline-block;border:1px dashed var(--sprint);color:var(--ink);padding:1px 8px;border-radius:6px;font:500 13px/1.6 var(--mono)}

/* footer */
.site-foot{max-width:var(--wrap);margin:24px auto 0;padding-block:40px 32px;border-top:1px solid var(--line)}
.foot-grid{display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr;gap:28px}
.foot-grid a{display:block;color:var(--ink-2);text-decoration:none;font-size:15px;margin-top:6px;padding-block:3px;transition:color .18s var(--ease)}
.foot-grid a:hover{color:var(--ink);text-decoration:underline}
.foot-brand{font-weight:600;font-size:17px}
.foot-note{color:var(--ink-2);font-size:14px;margin:8px 0 14px;max-width:38ch}
.foot-h{font:500 12px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--ink-3)}
.fineprint{margin-top:32px;font-size:12px;color:var(--ink-3);max-width:80ch;line-height:1.6}

@media (max-width:1000px){
  .shots{grid-template-columns:repeat(3,minmax(0,1fr))}
}
@media (max-width:820px){
  .hero{grid-template-columns:1fr;gap:28px}
  .two-col{grid-template-columns:1fr}
  .shots{grid-template-columns:repeat(2,minmax(0,1fr))}
  .crumbs{margin-bottom:-29px}
  .foot-grid{grid-template-columns:1fr 1fr}
  html{scroll-padding-top:116px}
  .site-nav{order:3;width:100%;margin:0 0 8px;gap:20px;overflow-x:auto;font-size:14px;white-space:nowrap}
  .brand{margin-right:auto}
}
@media (max-width:480px){
  .foot-grid{grid-template-columns:1fr}
  .facts,.prose dl.spec{grid-template-columns:1fr;gap:2px}
  .prose dl.spec dt{margin-top:10px}
  .facts dt{margin-top:10px}
  .modes{grid-template-columns:1fr}
}
"""

def shot(stem: str, alt: str, eager: bool = False) -> str:
    load = ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
    return (f'<img class="shot" src="/assets/img/monitor/{stem}.webp" alt="{e(alt)}" '
            f'width="{SHOT_W}" height="{SHOT_H}"{load}>')


def play_badge() -> str:
    """The official Google Play badge, unmodified, linking to the Monitor listing."""
    return (f'<a class="badge-link" href="{C.MONITOR_PLAY_URL}"><img '
            f'src="/assets/img/google-play-badge.png" alt="Get it on Google Play" width="194" '
            f'height="75"></a>')


def build_home() -> None:
    H = C.HOME
    S = C.SCREENS
    hero_stem, _, hero_alt = S["items"][0]
    steps = "".join(
        f'<li class="step"><span class="n">{i:02d}</span><h3>{e(h)}</h3><p>{e(p)}</p></li>'
        for i, (h, p) in enumerate(C.HOW["steps"], 1))
    shots = "".join(
        f'<figure class="fig">{shot(stem, alt)}<figcaption>{e(cap)}</figcaption></figure>'
        for stem, cap, alt in S["items"])
    reads = "".join(
        f'<div class="panel"><h3>{e(h)}</h3><p>{e(p)}</p></div>' for h, p in C.READS["items"])
    not_do = "".join(f"<li>{i}</li>" for i in C.NOT_DO["items"])
    keeps = "".join(f"<li>{e(i)}</li>" for i in C.KEEPS["items"])
    faq = "".join(
        f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in C.MONITOR_FAQ)
    home_closing = C.vpn_text(
        f'<p>Using NetCloak VPN? It closes in {e(C.VPN_CLOSES)}. The\n'
        f'  <a href="{C.VPN_PATH}">closing notice</a> covers what happens until then, your data, '
        f'and support.</p>',
        f'<p>Used NetCloak VPN? It closed on {e(C.VPN_CLOSED_ON)}. The '
        f'<a href="{C.VPN_PATH}">closing notice</a> covers your data and support.</p>')
    body = f"""
<p class="notice-bar">{e(C.VPN_NOTICE[0])} <a href="{C.VPN_PATH}">{e(C.VPN_NOTICE[1])}</a>.</p>

<section class="hero">
  <div>
    <p class="soon">{e(H['eyebrow'])}</p>
    <h1>{e(H['h1'])}</h1>
    <p class="lede sub">{e(H['sub'])}</p>
    <p class="body">{e(H['body'])}</p>
    <div class="actions">
      {play_badge()}
      <a class="btn btn-ghost" href="#how">How it works</a>
      <a class="btn btn-ghost" href="#screens">See the screens</a>
    </div>
    <p class="small">{e(C.MONITOR_PLAY_TITLE)} · {e(H['status'])}</p>
  </div>
  <figure class="fig">{shot(hero_stem, hero_alt, eager=True)}<figcaption>Illustration with sample data.</figcaption></figure>
</section>

<section id="how">
  <p class="eyebrow">{e(C.HOW['eyebrow'])}</p>
  <h2>{e(C.HOW['h2'])}</h2>
  <ol class="steps">{steps}</ol>
</section>

<section id="screens">
  <p class="eyebrow">{e(S['eyebrow'])}</p>
  <h2>{e(S['h2'])}</h2>
  <p class="shots-note">{e(S['note'])}</p>
  <div class="shots">{shots}</div>
</section>

<section id="reads">
  <p class="eyebrow">{e(C.READS['eyebrow'])}</p>
  <h2>{e(C.READS['h2'])}</h2>
  <div class="grid three">{reads}</div>
</section>

<section id="facts">
  <div class="two-col">
    <div>
      <p class="eyebrow">{e(C.NOT_DO['eyebrow'])}</p>
      <h2>{e(C.NOT_DO['h2'])}</h2>
      <ul class="ticks">{not_do}</ul>
    </div>
    <div>
      <p class="eyebrow">{e(C.KEEPS['eyebrow'])}</p>
      <h2>{e(C.KEEPS['h2'])}</h2>
      <ul class="ticks">{keeps}</ul>
    </div>
  </div>
</section>

<section id="questions">
  <p class="eyebrow">Questions</p>
  <h2>Asked plainly, answered plainly.</h2>
  <div class="faq">{faq}</div>
</section>

<section id="get">
  <p class="eyebrow">Availability</p>
  <h2>{e(C.AVAILABILITY)}.</h2>
  <div class="stack">
    <p>{e(H['status'])}</p>
    <p>{play_badge()}</p>
    <p>Questions: <a href="mailto:{C.ORG['email']}">{C.ORG['email']}</a>.</p>
  </div>
  <div class="closing">{home_closing}</div>
</section>
"""
    write("index.html", layout(
        path="/", title=C.HOME_TITLE, description=C.HOME_DESC, body=body,
        ld=[ld_app(), ld_faq(C.MONITOR_FAQ)], og="og-home.png", nav_current="/"))


def build_vpn() -> None:
    V = C.VPN
    tbd = '<span class="tbd">Exact date to be announced on this page</span>'
    closes, last_day = ((e(C.VPN_CLOSE_DATE), e(C.VPN_LAST_DAY)) if C.VPN_CLOSE_DATE
                        else (e(C.VPN_CLOSES[0].upper() + C.VPN_CLOSES[1:]), tbd))
    until_then = C.vpn_text(
        "      <dt>Until then</dt><dd>The app works as it does today</dd>\n", "")
    body = f"""
<section class="hero page-hero" style="grid-template-columns:1fr">
  <div>
    <p class="eyebrow">{e(V['eyebrow'])}</p>
    <h1>{e(V['h1'])}</h1>
    <p class="lede">{e(V['lede'])}</p>
    <dl class="facts">
      <dt>{C.vpn_text("Closes", "Closed")}</dt><dd>{closes}</dd>
      <dt>Last day</dt><dd>{last_day}</dd>
{until_then}      <dt>Support</dt><dd><a href="mailto:{C.ORG['email']}">{C.ORG['email']}</a></dd>
      <dt>Privacy and terms</dt><dd><a href="{C.LEGAL_HUB}">legal.neuera.app/netcloak/</a></dd>
    </dl>
  </div>
</section>
<section class="prose">
{"".join(render_block(b) for b in V['body'])}
</section>
"""
    write("vpn/index.html", layout(
        path=C.VPN_PATH, title=C.VPN_TITLE, description=C.VPN_DESC, body=body,
        og="og-vpn.png", nav_current=C.VPN_PATH, crumb="NetCloak VPN"))


def build_redirects() -> None:
    """One page per moved address: an instant meta refresh plus a canonical link, the closest a
    static host gets to an HTTP 301. Not listed in the sitemap, and no robots noindex: it would
    contradict the canonical, and could keep the old address from passing on to the new one."""
    for old, new in C.REDIRECTS.items():
        target = C.SITE + new
        write(old.strip("/") + "/index.html", f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved · {e(C.NAME)}</title>
<link rel="canonical" href="{e(target)}">
<meta http-equiv="refresh" content="0; url={e(new)}">
<script>location.replace({json.dumps(new)} + location.hash)</script>
</head>
<body>
<p>This page has moved to <a href="{e(new)}">{e(target)}</a>.</p>
</body>
</html>
""")




# ==================================================================================================
# Content pages — driven entirely by content.PAGES
# ==================================================================================================

def mode_tiles() -> str:
    return "".join(
        f'<div class="tile {k}"><span class="x">{e(n)}</span>'
        f'<span class="n">{m}<small>min</small></span><span class="x">{x} speed</span>'
        f'<p>{e(u)}</p></div>'
        for k, n, m, x, u in C.MODES)


def vpn_closing_block() -> str:
    """Where the VPN pages used to ask for an install: the closing notice instead."""
    return C.vpn_text(
        f'<div class="closing"><p><strong>NetCloak VPN closes in {e(C.VPN_CLOSES)}.</strong> '
        f'The <a href="{C.VPN_PATH}">closing notice</a> covers what happens until then, your '
        f'data, and support. The NetCloak name moves to <a href="/">{e(C.MONITOR)}</a>, a '
        f'different app, {C.AVAILABLE_LINKED}.</p></div>',
        f'<div class="closing"><p><strong>NetCloak VPN closed on {e(C.VPN_CLOSED_ON)}.</strong> '
        f'The <a href="{C.VPN_PATH}">closing notice</a> covers your data and support. The '
        f'NetCloak name has moved to <a href="/">{e(C.MONITOR)}</a>, a different app, '
        f'{C.AVAILABLE_LINKED}.</p></div>')


def vpn_banner() -> str:
    said = C.vpn_text(f"closes in {e(C.VPN_CLOSES)}", f"closed on {e(C.VPN_CLOSED_ON)}")
    return (f'<p class="notice-bar inline">NetCloak VPN {said}. '
            f'<a href="{C.VPN_PATH}">Read the closing notice</a>.</p>')


def render_block(b: tuple) -> str:
    kind = b[0]
    if kind == "h2":
        return f"<h2>{b[1]}</h2>"
    if kind == "p":
        return f"<p>{b[1]}</p>"
    if kind == "qa":
        return f'<div class="qa"><h2>{e(b[1])}</h2><p>{b[2]}</p></div>'
    if kind == "ul":
        return "<ul>" + "".join(f"<li>{i}</li>" for i in b[1]) + "</ul>"
    if kind == "dl":
        return ('<dl class="spec">' + "".join(f"<dt>{e(t)}</dt><dd>{d}</dd>" for t, d in b[1])
                + "</dl>")
    if kind == "keep":
        return f'<p class="keep">{e(C.TRANSPARENCY)}</p>'
    if kind == "link":
        return f'<p>{b[1]}<a href="{b[2]}">{e(b[3])}</a>{b[4]}</p>'
    if kind == "modes":
        return f'<div class="tiles">{mode_tiles()}</div>'
    if kind == "vpn_closing":
        return vpn_closing_block()
    if kind == "faq":
        return '<div class="faq">' + "".join(
            f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>"
            for q, a in C.FAQ_ITEMS) + "</div>"
    raise SystemExit(f"unknown block {kind!r}")


def og_name(path: str) -> str:
    return f"og-{path.strip('/').replace('/', '-')}.png"


def build_pages() -> None:
    for path, P in C.PAGES.items():
        is_vpn = path.startswith(C.VPN_PATH)
        body = f"""
<section class="hero page-hero" style="grid-template-columns:1fr">
  <div>
    {vpn_banner() if is_vpn else ""}
    <p class="eyebrow">{e(P['eyebrow'])}</p>
    <h1>{e(P['h1'])}</h1>
    <p class="lede">{e(P['lede'])}</p>
  </div>
</section>
<section class="prose{' faq-page' if path.endswith('/faq/') else ''}">
{"".join(render_block(b) for b in P['body'])}
</section>
"""
        ld = [ld_faq(C.FAQ_ITEMS)] if path.endswith("/faq/") else []
        write(path.strip("/") + "/index.html", layout(
            path=path, title=P["title"], description=P["desc"], body=body, ld=ld,
            og=og_name(path), nav_current=C.VPN_PATH if is_vpn else path, crumb=P["eyebrow"],
            crumb_parent=(C.VPN_PATH, "NetCloak VPN") if is_vpn else None))


# ==================================================================================================
# Blog — driven by content.ARTICLES
# ==================================================================================================

BLOG_PATH = "/blog/"

# Closes the articles about the VPN: it is closing, and the name has moved on.
ARTICLE_NOTE = (
    f'<aside class="closing"><p class="eyebrow">About NetCloak</p><p>NetCloak VPN, which this '
    f'article describes, '
    + C.vpn_text(f"closes in {e(C.VPN_CLOSES)}", f"closed on {e(C.VPN_CLOSED_ON)}")
    + f'; the <a href="{C.VPN_PATH}">closing '
    f'notice</a> has the details. The NetCloak name now belongs to <a href="/">{e(C.MONITOR)}</a>, '
    f'an Android app that shows which apps run and use data in the background, '
    f'{C.AVAILABLE_LINKED}.</p></aside>')


# Closes the articles about NetCloak Monitor's subject ("about": "monitor").
MONITOR_NOTE = (
    f'<aside class="closing"><p class="eyebrow">About NetCloak Monitor</p><p>'
    f'<a href="/">{e(C.MONITOR)}</a> is an Android app that shows which apps run and use data in '
    f'the background. It is {C.AVAILABLE_LINKED}.</p></aside>')


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def render_article_blocks(blocks: list[tuple]) -> tuple[str, list[tuple[str, str]]]:
    """Like render_block, but H2s (including the question boxes) get ids for the contents list."""
    out, heads = [], []
    for b in blocks:
        if b[0] == "h2":
            i = slug(b[1]); heads.append((i, b[1]))
            out.append(f'<h2 id="{i}">{b[1]}</h2>')
        elif b[0] == "qa":
            i = slug(b[1]); heads.append((i, b[1]))
            out.append(f'<div class="qa"><h2 id="{i}">{e(b[1])}</h2><p>{b[2]}</p></div>')
        else:
            out.append(render_block(b))
    return "".join(out), heads


def article_dates(path: str, A: dict) -> tuple[str, str]:
    """(published, modified). Modified is the same value the sitemap uses, so schema and sitemap
    never disagree; it is never earlier than the published date."""
    modified = last_modified(path)
    return A["published"], max(modified, A["published"])


def pretty_date(iso: str) -> str:
    return datetime.date.fromisoformat(iso).strftime("%B %-d, %Y")


def build_blog() -> None:
    for path, A in C.ARTICLES.items():
        published, modified = article_dates(path, A)
        body_html, heads = render_article_blocks(A["body"])
        toc = ""
        if len(heads) >= 4:
            toc = ('<nav class="toc" aria-label="Contents"><p>Contents</p><ol>'
                   + "".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in heads) + "</ol></nav>")
        dates = (f'<span>Published {pretty_date(published)}</span>'
                 + (f'<span>Updated {pretty_date(modified)}</span>' if modified != published else ""))
        body = f"""
<section class="hero page-hero" style="grid-template-columns:1fr">
  <div>
    <p class="eyebrow">{e(A['eyebrow'])}</p>
    <h1>{e(A['h1'])}</h1>
    <p class="lede">{e(A['lede'])}</p>
    <p class="byline"><span>By {e(C.ORG['name'])}</span>{dates}</p>
    {toc}
  </div>
</section>
<article class="prose">
<section style="padding-block:0;border-bottom:0">
{body_html}
{MONITOR_NOTE if A.get("about") == "monitor" else ARTICLE_NOTE}
</section>
</article>
"""
        write(path.strip("/") + "/index.html", layout(
            path=path, title=A["title"], description=A["desc"], body=body,
            ld=[ld_article(path, A, modified)], og=og_name(path),
            crumb=A["h1"], crumb_parent=(BLOG_PATH, "Blog"), og_type="article"))

    posts = "".join(
        f'<div class="post"><h2><a href="{e(p)}">{e(A["h1"])}</a></h2>'
        f'<p class="byline"><span>{pretty_date(A["published"])}</span></p>'
        f'<p>{e(A["desc"])}</p></div>'
        for p, A in sorted(C.ARTICLES.items(), key=lambda kv: kv[1]["published"], reverse=True))
    body = f"""
<section class="hero page-hero" style="grid-template-columns:1fr">
  <div>
    <p class="eyebrow">Blog</p>
    <h1>Plain answers, dated.</h1>
    <p class="lede">{e(C.BLOG_DESC)}</p>
  </div>
</section>
<section class="prose">
  <div class="posts">{posts}</div>
</section>
"""
    write("blog/index.html", layout(
        path=BLOG_PATH, title=C.BLOG_TITLE, description=C.BLOG_DESC, body=body,
        og="og-blog.png", crumb="Blog"))


# ==================================================================================================
# Legal — mirrored from legal.neuera.app, which is the source of truth
# ==================================================================================================

LEGAL = {
    "privacy": {
        "source": C.PRIVACY_URL, "label": "Privacy Policy", "out": "privacy",
        "title": "Privacy Policy · NetCloak VPN",
        "desc": "What NetCloak keeps and what it does not: no browsing or DNS logs, a session "
                "record deleted when the session ends, operational logs kept two days.",
    },
    "terms": {
        "source": C.TERMS_URL, "label": "Terms of Use", "out": "terms",
        "title": "Terms of Use · NetCloak VPN",
        "desc": "The rules for using NetCloak: who may use it, how timed sessions and "
                "extensions work, acceptable use, and when a session can end early.",
    },
    "monitor-privacy": {
        "source": C.MONITOR_PRIVACY_URL, "label": "NetCloak Monitor Privacy Policy",
        "out": C.MONITOR_PRIVACY_PATH.strip("/"),
        "title": "Privacy Policy · NetCloak Monitor",
        "desc": "NetCloak Monitor has no internet permission, no account and no analytics, "
                "advertising or crash reporting. Your record stays on your phone.",
    },
}
CACHE = Path(__file__).resolve().parent / "legal_cache"
# The hub marks the privacy article with one class and the terms article with another.
ARTICLE_RE = re.compile(
    r'<article\s+class="(?:legal-document current-document|policy-content)"[\s\S]*?</article>',
    re.I)


def sync_legal() -> None:
    """Re-fetch both documents into the committed cache. The build itself never fetches."""
    import urllib.request

    CACHE.mkdir(parents=True, exist_ok=True)
    for kind, meta in LEGAL.items():
        req = urllib.request.Request(meta["source"], headers={"User-Agent": "netcloak.app build"})
        with urllib.request.urlopen(req, timeout=30) as r:
            if r.status != 200:
                raise SystemExit(f"sync_legal: {meta['source']} returned {r.status}")
            text = r.read().decode("utf-8")
        m = ARTICLE_RE.search(text)
        if not m:
            raise SystemExit(f"sync_legal: no document article at {meta['source']}")
        body = m.group(0)
        body = re.sub(r"<script[\s\S]*?</script>", "", body, flags=re.I)
        body = re.sub(r'\son\w+="[^"]*"', "", body, flags=re.I)
        body = body.replace(C.PRIVACY_URL, "/privacy/").replace(C.TERMS_URL, "/terms/")
        body = body.replace('href="/netcloak/privacy/"', 'href="/privacy/"')
        body = body.replace('href="/netcloak/terms/"', 'href="/terms/"')
        body = body.replace(C.MONITOR_PRIVACY_URL, C.MONITOR_PRIVACY_PATH)
        body = body.replace('href="./archive.html"', f'href="{meta["source"]}archive.html"')
        # Any other root-relative link points into the legal hub, not into this site.
        body = re.sub(r'href="/(?!privacy/"|terms/"|monitor/privacy/")',
                      'href="https://legal.neuera.app/', body)
        (CACHE / f"{kind}.html").write_text(body, encoding="utf-8")
        print(f"  synced {kind} from {meta['source']} ({len(body):,} bytes)")


def build_legal() -> None:
    for kind, meta in LEGAL.items():
        cached = CACHE / f"{kind}.html"
        if not cached.exists():
            raise SystemExit(f"missing {cached.relative_to(ROOT)} — run: python3 site/build.py --sync-legal")
        body = cached.read_text(encoding="utf-8")
        page = f"""
<section class="legal">
  <p class="eyebrow">Legal</p>
  <p class="notice">This is a copy of the {e(meta['label'])} published at
  <a href="{meta['source']}">{meta['source'].removeprefix('https://')}</a>, which is the canonical
  version and keeps every past version readable.</p>
  {body}
</section>
"""
        write(f"{meta['out']}/index.html", layout(
            path=f"/{meta['out']}/", title=meta["title"], description=meta["desc"], body=page,
            og="og-home.png", canonical=meta["source"], in_sitemap=False))


def build_404() -> None:
    body = f"""
<section class="hero" style="grid-template-columns:1fr">
  <div>
    <p class="eyebrow">404</p>
    <h1>{e(C.NOT_FOUND['h1'])}</h1>
    <p class="lede">{e(C.NOT_FOUND['p'])}</p>
    <div class="actions">
      <a class="btn btn-primary" href="/">Home</a>
      <a class="btn btn-ghost" href="{C.VPN_PATH}">NetCloak VPN notice</a>
      <a class="btn btn-ghost" href="{C.MONITOR_PRIVACY_PATH}">Privacy Policy</a>
      <a class="btn btn-ghost" href="/terms/">VPN Terms of Use</a>
      <a class="btn btn-ghost" href="{C.LEGAL_HUB}">Legal hub</a>
    </div>
  </div>
</section>
"""
    write("404.html", layout(
        path="/404.html", title=C.NOT_FOUND_TITLE,
        description="That page does not exist on netcloak.app.", body=body,
        og="og-home.png", in_sitemap=False, noindex=True))


# ==================================================================================================
# Sitemap, robots, manifest, IndexNow
# ==================================================================================================

def last_modified(path: str) -> str:
    rel = "index.html" if path == "/" else path.strip("/") + "/index.html"
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel], cwd=ROOT,
                             capture_output=True, text=True, timeout=10).stdout.strip()
        if out:
            return out
    except Exception:
        pass
    return datetime.date.today().isoformat()


INDEXNOW_KEY = "6f1c2b8e4d9a4b7c9e3f1a2d5c8b7e64"


def build_indexnow_key() -> None:
    write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY + "\n")


def submit_indexnow() -> None:
    """Run with --ping after a deploy. Not part of an ordinary build: it reaches a third party."""
    import urllib.request

    urls = [C.SITE + p["path"] for p in PAGES]
    payload = json.dumps({"host": "netcloak.app", "key": INDEXNOW_KEY,
                          "keyLocation": f"{C.SITE}/{INDEXNOW_KEY}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=payload,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"  IndexNow: HTTP {r.status} for {len(urls)} URLs")


def build_sitemap_and_robots() -> None:
    seen, urls = set(), []
    for p in PAGES:
        if p["path"] in seen:
            continue
        seen.add(p["path"])
        urls.append(f"  <url><loc>{C.SITE}{p['path']}</loc><lastmod>{last_modified(p['path'])}</lastmod></url>")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "\n".join(urls) + "\n</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {C.SITE}/sitemap.xml\n")


def build_manifest() -> None:
    write("site.webmanifest", json.dumps({
        "name": C.NAME, "short_name": C.NAME,
        "icons": [{"src": "/assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"}],
        "theme_color": "#0B1210", "background_color": "#0B1210", "display": "browser",
        "start_url": "/",
    }, indent=1) + "\n")


# ==================================================================================================
# Images — icons from the app's PNG, Open Graph cards drawn with PIL
# ==================================================================================================

SRC_ICON = ROOT / "assets/img/netcloak-icon-512.png"
TTF_CACHE = Path(os.environ.get("PLEX_TTF_DIR", str(ROOT.parent / "plex-ttf")))
# When the static TTFs are not at hand, the site's own web fonts draw the same letters.
WOFF2 = {
    "IBMPlexSans-SemiBold.ttf": ("assets/fonts/IBMPlexSans-Variable.woff2", 600),
    "IBMPlexSans-Regular.ttf": ("assets/fonts/IBMPlexSans-Variable.woff2", 400),
    "IBMPlexMono-Medium.ttf": ("assets/fonts/IBMPlexMono-500.woff2", None),
}

# Monitor screens shown on the home page. They come from the app's own screenshots (sample
# data), live outside this repository, and are imported once with --screens=DIR, which writes
# the WebP copies the page uses. The build itself never needs the originals.
SCREEN_SOURCES = {
    "today": "01-today.png",
    "night": "13-night-1.png",
    "cases": "03-cases.png",
    "watching": "05-case-watching.png",
    "progress": "10-progress.png",
}
SHOT_W, SHOT_H = 540, 960


def png_bytes(img) -> bytes:
    import io
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def build_icons() -> None:
    try:
        from PIL import Image
    except ImportError:
        print("  icons: PIL not installed, keeping existing files")
        return
    src = Image.open(SRC_ICON).convert("RGBA")
    for name, size in (("favicon-16.png", 16), ("favicon-32.png", 32), ("icon-64.png", 64),
                       ("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)):
        write_bytes(f"assets/img/{name}", png_bytes(src.resize((size, size), Image.LANCZOS)))
    # The old path keeps working for anything that cached it.
    write_bytes("favicon.png", png_bytes(src.resize((64, 64), Image.LANCZOS)))


def build_favicon_ico() -> None:
    """/favicon.ico for clients that ask for it without reading the page's icon links: the 16
    and 32 px PNG icons wrapped in an ICO container (PNG entries, standard library only)."""
    import struct
    images = []
    for name in ("favicon-16.png", "favicon-32.png"):
        data = (OUT / "assets/img" / name).read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            raise SystemExit(f"favicon.ico: assets/img/{name} is not a PNG")
        width, height = struct.unpack(">II", data[16:24])
        images.append((width, height, data))
    header = struct.pack("<HHH", 0, 1, len(images))
    offset = len(header) + 16 * len(images)
    entries, blobs = b"", b""
    for width, height, data in images:
        entries += struct.pack("<BBBBHHII", width % 256, height % 256, 0, 0, 1, 32, len(data),
                               offset + len(blobs))
        blobs += data
    write_bytes("favicon.ico", header + entries + blobs)


def font(name: str, size: int):
    from PIL import ImageFont
    p = TTF_CACHE / name
    if p.exists():
        return ImageFont.truetype(str(p), size)
    if name in WOFF2:
        src, weight = WOFF2[name]
        f = ImageFont.truetype(str(ROOT / src), size)
        if weight:
            f.set_variation_by_axes([weight])
        return f
    print(f"  og: {p} missing, falling back to PIL's default font")
    return ImageFont.load_default(size=size)


def import_screens(src_dir: str) -> None:
    """Write assets/img/monitor/<stem>.webp from the app's full-size screenshots."""
    from PIL import Image
    import io
    for stem, name in SCREEN_SOURCES.items():
        im = Image.open(Path(src_dir).expanduser() / name).convert("RGB")
        im = im.resize((SHOT_W, SHOT_H), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="WEBP", quality=82, method=6)
        write_bytes(f"assets/img/monitor/{stem}.webp", buf.getvalue())


def og_card(eyebrow: str, headline: str, sub: str) -> bytes:
    from PIL import Image, ImageDraw
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), "#0B1210")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 14, H], fill="#1EC860")
    icon = Image.open(SRC_ICON).convert("RGBA").resize((96, 96), Image.LANCZOS)
    im.paste(icon, (72, 64), icon)
    d.text((192, 74), "NetCloak", font=font("IBMPlexSans-SemiBold.ttf", 40), fill="#EAF2EC")
    d.text((192, 122), eyebrow.upper(), font=font("IBMPlexMono-Medium.ttf", 22), fill="#5FE08F")
    lines = headline.split("\n")
    # Three-line headlines start higher and sit tighter, so the sub-line clears the URL.
    y, step = (230, 88) if len(lines) <= 2 else (196, 82)
    for line in lines:
        d.text((72, y), line, font=font("IBMPlexSans-SemiBold.ttf", 76), fill="#EAF2EC")
        y += step
    y += 18
    for line in sub.split("\n"):
        d.text((72, y), line, font=font("IBMPlexSans-Regular.ttf", 30), fill="#B7C4BC")
        y += 42
    d.text((72, 560), "netcloak.app", font=font("IBMPlexMono-Medium.ttf", 24), fill="#8A9890")
    return png_bytes(im)


def build_og() -> None:
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("  og: PIL not installed, keeping existing images")
        return
    write_bytes("assets/img/og-home.png", og_card(
        C.AVAILABILITY,
        "What your phone did\nwhile you weren’t\nusing it.",
        "See which apps run and use data in the\nbackground. Nothing leaves your phone."))
    # The /vpn/ share card follows VPN_CLOSED like the page.
    write_bytes("assets/img/og-vpn.png", og_card(*C.vpn_text(
        ("NetCloak VPN",
         "NetCloak VPN\nis closing.",
         f"It stops working in {C.VPN_CLOSES}.\nSupport, privacy policy and terms stay."),
        ("NetCloak VPN",
         "NetCloak VPN\nhas closed.",
         f"It stopped working on {C.VPN_CLOSED_ON}.\nSupport, privacy policy and terms stay."))))
    for path, P in C.PAGES.items():
        eyebrow, headline, sub = P["og"]
        write_bytes(f"assets/img/{og_name(path)}", og_card(eyebrow, headline, sub))
    write_bytes("assets/img/og-blog.png", og_card(
        "Blog", "Plain answers,\ndated.", "What your phone does overnight, WireGuard\nexplained, and how a free VPN pays for itself."))
    for path, A in C.ARTICLES.items():
        eyebrow, headline, sub = A["og"]
        write_bytes(f"assets/img/{og_name(path)}", og_card(eyebrow, headline, sub))


# ==================================================================================================
# Main
# ==================================================================================================

def check_css(css: str) -> None:
    if css.count("/*") != css.count("*/"):
        raise SystemExit("site.css: unbalanced comment")


def main() -> int:
    if "--sync-legal" in sys.argv:
        sync_legal()
    for arg in sys.argv:
        if arg.startswith("--screens="):
            import_screens(arg.split("=", 1)[1])
    if OUT != ROOT and not CHECK:
        # A review build gets the committed images and fonts, so its pages render.
        import shutil
        shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    check_css(CSS)
    write("assets/site.css", CSS)
    write(".nojekyll", "")
    build_icons()
    build_favicon_ico()
    build_og()
    build_home()
    build_vpn()
    build_pages()
    build_blog()
    build_legal()
    build_404()
    build_redirects()
    build_manifest()
    build_indexnow_key()
    build_sitemap_and_robots()
    if "--ping" in sys.argv:
        submit_indexnow()

    print(f"{len(PAGES)} indexable page(s)")
    if not _changed:
        print("everything already up to date")
        return 0
    print(f"{'would change' if CHECK else 'wrote'} {len(_changed)} file(s)")
    for f in sorted(_changed):
        print(f"  {f}")
    return 1 if CHECK else 0


if __name__ == "__main__":
    raise SystemExit(main())
