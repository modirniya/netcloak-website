# netcloak.app

The site for NetCloak Monitor ("NetCloak: App & Data Monitor"), an Android app by NeuEra Apps
that is coming soon to Google Play, and the closing notice for NetCloak VPN, the free WireGuard®
VPN that closes in early January 2027.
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
assets/img/          app icon at every size, Open Graph cards, the Google Play badge (unused
                     until Monitor is on Google Play)
assets/img/monitor/  the Monitor screens on the home page (WebP, sample data)
index.html           NetCloak Monitor
vpn/                 the VPN closing notice, and the VPN's own pages under it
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
`site/content.py` gets a page with an instant meta refresh, a canonical link to the new address
and `noindex`, which search engines treat as a permanent redirect. Redirect pages are not in the
sitemap.

## NetCloak Monitor copy

Facts only, and "Coming soon to Google Play" until the listing is live: no Play badge or Play
link for Monitor before then. The rules are at the top of `site/content.py`. The screens show
sample data and say so.

## NetCloak VPN closing date

`VPN_CLOSE_DATE` in `site/content.py` is the day the VPN closes, Friday, January 8, 2027. It must
match `ServiceClosure.CLOSING_DATE` in the VPN app, which stops connecting at the start of that
day. `VPN_LAST_DAY` is the day before. `VPN_CLOSE_DATE = None` shows a marked "to be announced"
box instead.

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
`/vpn/faq/` is driven by `FAQ_ITEMS` and the home page questions by `MONITOR_FAQ`; each one's
visible text and FAQPage schema come from the same list, so they cannot drift apart.

## Adding an article

Add an entry to `ARTICLES` in `site/content.py` keyed by its `/blog/…/` path, with a title,
description, eyebrow, h1, lede, `published` date (ISO), an `og` tuple, and a body made of
the same blocks `PAGES` uses. Paragraph text is raw HTML so a source can be linked inline.
The build renders the article with an `Article` schema (whose `dateModified` is the same
value the sitemap uses), a Home › Blog › title breadcrumb, a contents list once there are
four or more headings, its own Open Graph card, and lists it on `/blog/` newest first. The
three launch articles cite wireguard.com, the Play VpnService policy and two published
"are free VPNs safe" pieces; every external link is checked before a deploy.

## CI

`.github/workflows/lighthouse.yml` runs `site/build.py --check`, `site/check_links.py`, and
Lighthouse CI against `/`, `/vpn/` and `/vpn/faq/` on every push and pull request, asserting 0.95 or better
on performance, accessibility, best practices and SEO.
