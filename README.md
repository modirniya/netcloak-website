# netcloak.app

The site for NetCloak Monitor ("NetCloak: App & Data Monitor"), an Android app by NeuEra Apps
on Google Play (`app.netcloak.monitor`), and the closing notice for NetCloak VPN, the free WireGuard®
VPN that closed on January 8, 2027.
Static HTML on GitHub Pages, served from `main` at the repository root, custom domain
`netcloak.app` (see `CNAME`). No framework, no analytics, no third-party requests.

## Layout

```
site/build.py        the generator (Python 3.10+, standard library)
site/content.py      every word the site says, and the constants the build needs
site/legal_cache/    the mirrored VPN Privacy Policy and Terms of Use, and Monitor's Privacy
                     Policy, committed
assets/site.css      generated stylesheet
assets/fonts/        IBM Plex Sans (variable) and IBM Plex Mono, latin subsets, OFL
assets/img/          app icon at every size, Open Graph cards, the Google Play badge
assets/img/monitor/  the Monitor screens on the home page (WebP, sample data)
index.html           NetCloak Monitor
vpn/                 the VPN closing notice, what its server kept, and redirects from its old pages
about/, support/, blog/, privacy/, terms/, 404.html  generated pages
monitor/privacy/     NetCloak Monitor's privacy policy, mirrored like the VPN's
download/, faq/, how-it-works/, no-account/, transparency/, wireguard/
                     redirects to their new homes under /vpn/
robots.txt, sitemap.xml, site.webmanifest            generated
```

Edit `site/content.py` or `site/build.py`. Never edit the generated files; the build
overwrites them and `--check` will flag the drift.

## Build

```
python3 site/build.py               # write every page and asset
python3 site/build.py --check       # exit 1 and list what would change; nothing is written
python3 site/build.py --sync-legal  # refresh the legal mirrors from legal.neuera.app, then build
python3 site/build.py --ping        # after a deploy, tell IndexNow the sitemap changed
python3 site/build.py --screens=DIR # re-import the Monitor screens from DIR, then build
python3 site/check_links.py         # every internal link and #anchor resolves
python3 site/check_links.py --external  # and every external link answers
python3 site/build.py --out=DIR     # build into DIR for review; the repository is not touched
python3 site/build.py --out=DIR --vpn-closed  # the same site: NetCloak VPN has closed
python3 site/check_links.py --root=DIR  # check links in a site built with --out=DIR
python3 site/test_build.py          # build both VPN states into temporary folders and check them
```

The build runs on the Python 3.9 that ships with macOS.

`PLEX_TTF_DIR` (optional) is a folder holding `IBMPlexSans-Regular.ttf`,
`IBMPlexSans-SemiBold.ttf` and `IBMPlexMono-Medium.ttf` for drawing the Open Graph images with
PIL. Without it the site's own web fonts in `assets/fonts/` are used; without PIL the existing
images are kept.

## Deploy

A push to `main` is a deploy. GitHub Pages serves the committed output; there is no
build server. Run `--check` before committing so the tree and the source agree.

## Redirects

GitHub Pages cannot answer with an HTTP 301. Every moved address in `REDIRECTS` in
`site/content.py` gets a page with an instant meta refresh and a canonical link to the new
address, which search engines treat as a permanent redirect. They carry no `noindex`, which would
contradict the canonical. Redirect pages are not in the sitemap.

## NetCloak Monitor copy

Facts only. The app is on Google Play: `MONITOR_PLAY_URL` in `site/content.py` is the listing,
and every surface that says where to get the app says `AVAILABILITY` and links there. The home
page and the header link to it, the home page with the unmodified Play badge. The rules are at
the top of `site/content.py`. The screens show sample data and say so.

## NetCloak VPN closing date

`VPN_CLOSE_DATE` in `site/content.py` is the day the VPN closes, Friday, January 8, 2027. It must
match `ServiceClosure.CLOSING_DATE` in the VPN app, which stops connecting at the start of that
day. `VPN_LAST_DAY` is the day before. `VPN_CLOSE_DATE = None` shows a marked "to be announced"
box instead.

`VPN_CLOSED` beside it is `True` since the VPN closed. Every sentence about the closing is written
as `vpn_text(open, closed)` in `site/content.py` (or `C.vpn_text` in `site/build.py`), and the
second text is what the site says now.

The switch also retires the four pages in `VPN_RETIRED` (how it works, no account, questions,
WireGuard): each becomes a redirect to `/vpn/`, and the old addresses that led to them go straight
there. The closing notice and `/vpn/transparency/` stay.

The past-tense wording and the list of retired pages were approved on 2026-12-16.

## Legal documents

`/privacy/` and `/terms/` are NetCloak VPN's privacy policy and terms, copies of the documents published at
https://legal.neuera.app/netcloak/, which is their canonical home and keeps every past
version. The copies carry `rel=canonical` pointing there and are excluded from the
sitemap. Run `--sync-legal` whenever a policy is republished.

## Trademarks

"WireGuard" and the "WireGuard" logo are registered trademarks of Jason A. Donenfeld.
The site uses the name descriptively and never shows the logo. Google Play and the
Google Play logo are trademarks of Google LLC; the badge in `assets/img/` is the
official artwork and must stay unmodified.

## Adding a page

Add an entry to `PAGES` in `site/content.py` (title, description, eyebrow, h1, lede, an
`og` tuple for the share card, and a list of blocks). The build renders it, adds a breadcrumb
and BreadcrumbList schema, draws its Open Graph card, and lists it in the sitemap. Pages under
`/vpn/` also get the closing banner and a NetCloak VPN crumb. The header nav is `NAV`.
The home page questions are driven by `MONITOR_FAQ`; the visible text and the FAQPage schema come
from the same list, so they cannot drift apart.

## Adding an article

Add an entry to `ARTICLES` in `site/content.py` keyed by its `/blog/…/` path, with a title,
description, eyebrow, h1, lede, `published` date (ISO), an `og` tuple, and a body made of
the same blocks `PAGES` uses. Paragraph text is raw HTML so a source can be linked inline.
The build renders the article with an `Article` schema (whose `dateModified` is the same
value the sitemap uses), a Home › Blog › title breadcrumb, a contents list once there are
four or more headings, its own Open Graph card, and lists it on `/blog/` newest first. The
articles cite wireguard.com, Google's and Samsung's help pages, the Android developer
documentation and two published "are free VPNs safe" pieces; every external link is checked before
a deploy. An article about NetCloak Monitor's subject sets `"about": "monitor"`, so it ends with a
note about that app instead of the VPN's closing.

## Favicon

`/favicon.ico` is written by the build from `assets/img/favicon-16.png` and `favicon-32.png`
(PNG images in an ICO container), for clients that ask for it without reading the page's icon
links.

## CI

`.github/workflows/lighthouse.yml` runs `site/build.py --check`, `site/check_links.py`,
`site/test_build.py`, and
Lighthouse CI against `/`, `/vpn/` and `/vpn/transparency/` on every push and pull request, asserting 0.95 or better
on performance, accessibility, best practices and SEO.
