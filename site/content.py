"""Everything netcloak.app says, in one place.

build.py turns this into HTML. Edit here, never the generated files.

The site is about NetCloak Monitor, an Android app on Google Play, and it keeps the closing
notice and the pages of NetCloak VPN, which closes in early January 2027.

Copy rules for NetCloak Monitor: facts only. Say "Available on Google Play" (AVAILABILITY) and
link the listing (MONITOR_PLAY_URL). Never "antivirus", "cleaner", "booster", "fix battery" or
"remove this app". Do not frame it as a privacy product and do not claim end-to-end
encryption. Name no price and no paid plan. Screens show sample data and are captioned so.

Copy rules carried from the VPN pages: active voice; the number before the adjective; the
limit stated next to the benefit. Never "unlimited", never "anonymous", never "no logs" as an
absolute.
"""

SITE = "https://netcloak.app"
NAME = "NetCloak"
TAGLINE = "See which apps run and use data in the background."
LEGAL_HUB = "https://legal.neuera.app/netcloak/"
PRIVACY_URL = "https://legal.neuera.app/netcloak/privacy/"
TERMS_URL = "https://legal.neuera.app/netcloak/terms/"
# NetCloak Monitor's own policy; canonical on the legal hub, copied to /monitor/privacy/ here.
MONITOR_PRIVACY_URL = "https://legal.neuera.app/netcloak-monitor/privacy/"
MONITOR_PRIVACY_PATH = "/monitor/privacy/"
WIREGUARD_URL = "https://www.wireguard.com/"

ORG = {
    "name": "NeuEra Apps",
    "legalName": "NeuEra Apps LLC",
    "email": "hello@neuera.app",
    # The company's working address. neuera.app itself does not answer over HTTPS.
    "url": "https://legal.neuera.app/",
}

# Public verification token for https://netcloak.app/ from the Site Verification API.
# Not a secret: it only proves to Google that whoever holds the domain put it there.
SEARCH_CONSOLE_META_CONTENT = "QdiSCBEV68PdCPjb2iDeEWH348pYsWWqdlfs9gpHWXM"

# ---------------------------------------------------------------------------------------
# NetCloak VPN closing date, and the switch for the day it has closed
# ---------------------------------------------------------------------------------------

VPN_CLOSES = "early January 2027"
# The day it closes, as it should read. Must match ServiceClosure.CLOSING_DATE in the VPN app,
# which stops connecting at the start of that day. None shows a marked "to be announced" box.
VPN_CLOSE_DATE = "Friday, January 8, 2027"
# The last day it works: the day before VPN_CLOSE_DATE.
VPN_LAST_DAY = "Thursday, January 7, 2027"
# VPN_CLOSE_DATE without the weekday, for the past-tense sentences.
VPN_CLOSED_ON = "January 8, 2027"

# False while NetCloak VPN still runs. On or just after VPN_CLOSE_DATE, set it to True, build
# and push: every sentence that says the VPN "closes in early January 2027", the /vpn/ share
# card included, then reads in the past tense. README, "Flipping the VPN switch", has the steps.
#
# The past-tense wording (the second text of every vpn_text() call here and in build.py) was
# approved on 2026-12-16. The same switch retires four VPN pages: see VPN_RETIRED.
VPN_CLOSED = False

# A preview build of the closed state (build.py --preview-closed=DIR) sets this variable. It
# never applies to a build of the repository itself; build.py refuses that.
import os as _os  # noqa: E402
if _os.environ.get("NETCLOAK_PREVIEW_VPN_CLOSED") == "1":
    VPN_CLOSED = True


def vpn_text(open_text, closed_text):
    """open_text while NetCloak VPN runs; closed_text once VPN_CLOSED is True.
    Works for strings, tuples and lists of blocks alike."""
    return closed_text if VPN_CLOSED else open_text


# ---------------------------------------------------------------------------------------
# NetCloak Monitor
# ---------------------------------------------------------------------------------------

MONITOR = "NetCloak Monitor"
MONITOR_PLAY_TITLE = "NetCloak: App & Data Monitor"
MONITOR_SHORT = ("See which apps run and use data in the background. "
                 "Nothing leaves your phone.")
# The live Google Play listing. Every surface that says where to get the app says AVAILABILITY
# and, where it can hold a link, links here.
MONITOR_PACKAGE = "app.netcloak.monitor"
MONITOR_PLAY_URL = f"https://play.google.com/store/apps/details?id={MONITOR_PACKAGE}"
AVAILABILITY = "Available on Google Play"
# The same, for the middle of a sentence, with "Google Play" linked to the listing.
PLAY_LINK = f"<a href=\"{MONITOR_PLAY_URL}\">Google Play</a>"
AVAILABLE_LINKED = f"available on {PLAY_LINK}"

HOME_TITLE = "NetCloak: App & Data Monitor for Android"
HOME_DESC = (
    "See which apps run and use data in the background while you are not using your phone. "
    "NetCloak Monitor for Android is available on Google Play."
)

HOME = {
    "eyebrow": AVAILABILITY,
    "h1": "What your phone did while you weren’t using it.",
    "sub": MONITOR_SHORT,
    "body": (
        "NetCloak Monitor keeps the record of app activity and per-app data that Android "
        "deletes after about 10 and 90 days. Each morning it shows what ran and used data "
        "overnight, set against your usual night."
    ),
    "status": "For Android 10 or later.",
}

# The VPN notice at the top of the home page, for people who arrive from the VPN app.
VPN_NOTICE = vpn_text(
    ("Looking for NetCloak VPN? It closes in early January 2027.", "Read the notice"),
    (f"Looking for NetCloak VPN? It closed on {VPN_CLOSED_ON}.", "Read the notice"))

HOW = {
    "eyebrow": "How it works",
    "h2": "A longer memory than Android’s, read back to you each morning.",
    "steps": [
        ("It keeps what Android deletes",
         "Android records what every app does in the background: each run, each wake-up, "
         "and the data each app sends and receives. It keeps app activity for about 10 days "
         "and per-app data for about 90, then deletes it. Once a day, NetCloak Monitor copies "
         "both into its own record on your phone, so the history outlasts Android’s."),
        ("Each morning, last night",
         "The night report shows what ran and used data while you weren’t using the phone: "
         "how much moved with the screen off, which apps moved it, the notifications that "
         "arrived and how far the battery dropped. Every number sits next to your usual "
         "night, the middle of your recent nights, so you can see what was different."),
        ("Cases close on the next night’s data",
         "When an app does something you would likely want to know about, such as working "
         "overnight when you haven’t opened it in weeks, it becomes a case. A tap opens "
         "Android’s own settings page for that app, and you decide what to do there, or mark "
         "it as one you use. The case closes only when the next night’s data shows a change."),
    ],
}

SCREENS = {
    "eyebrow": "Screens",
    "h2": "What it looks like.",
    "note": ("Illustrations. The apps, names and numbers in these screens are sample data, not "
             "measurements from anyone’s phone."),
    # file stem in assets/img/monitor/, caption, alt text
    "items": [
        ("today", "Today: last night’s report, against your usual night.",
         "The Today screen with a night report: 210 MB sent and received with the screen off, "
         "22% above the usual night, and three apps worth a look. Sample data."),
        ("night", "The night report, two hours at a time.",
         "A night report page: with the screen off the phone sent and received 210 MB, shown "
         "as a bar for each two hours of the night. Sample data."),
        ("cases", "Cases: apps that acted in a way you’d likely want to know about.",
         "The Cases screen with counts for to check, watching, closed and trusted, and two "
         "apps to check. Sample data."),
        ("watching", "A case stays open until the next night’s data shows a change.",
         "An open case for a sample app that used more data overnight than it usually does, "
         "with a bar for each night and a note that it was still active last night. Sample data."),
        ("progress", "Progress: calm nights, and how much of each night the app could see.",
         "The Progress screen with a calendar of calm nights and a coverage level. Sample data."),
    ],
}

READS = {
    "eyebrow": "What it reads",
    "h2": "Android’s own record, and one switch to allow it.",
    "items": [
        ("Usage access",
         "The one permission it needs. You turn it on in Android’s settings, and you can turn "
         "it off there at any time. The optional morning note also asks to send notifications."),
        ("About 10 days of app activity",
         "Every background run and wake-up, and when the screen was on and off. Android keeps "
         "this for about 10 days; the app keeps its copy after that."),
        ("90 days of data per app",
         "Wi-Fi and mobile, in two-hour slices, split into what moved while the app was open "
         "and what moved in the background."),
        ("Battery readings",
         "Level, temperature, charging state and the other battery and heat readings the phone "
         "reports, taken whenever Android lets the app run. "
         "The app shows how many hours of the last day it could check in."),
    ],
}

NOT_DO = {
    "eyebrow": "What it doesn’t do",
    "h2": "Facts, not verdicts.",
    "items": [
        "<strong>It doesn’t judge apps.</strong> A backup app that moves 2 GB at night may be "
        "doing exactly what you asked. The app states what happened and leaves the call to you.",
        "<strong>It doesn’t change apps itself.</strong> It never stops, restricts or uninstalls "
        "anything. A tap opens Android’s own settings page for the app, and you decide there.",
        "<strong>No battery use per app.</strong> Android keeps that figure to itself, so the "
        "app shows what it can read: background runs, data and the overnight battery drop.",
        "<strong>No battery-health percentage.</strong> Android doesn’t let apps read it.",
        "<strong>No watching every second.</strong> Android decides how often background apps "
        "run. When it didn’t let the app check in, the app says so instead of guessing.",
    ],
}

KEEPS = {
    "eyebrow": "Where the record lives",
    "h2": "Nothing leaves your phone unless you send it.",
    "items": [
        "The record is kept in the app’s own storage on your phone.",
        "The app has no internet permission, so Android does not let it send anything.",
        "Android backups are off for the app.",
        "You can send the record yourself: as a file locked with your own passphrase, or as a "
        "summary you copy into an AI app. Each happens only when you tap it.",
        "“Delete all history” in settings removes everything it has recorded. Android’s own "
        "short record is not affected.",
    ],
}

MONITOR_FAQ = [
    ("How can I see which apps use data in the background on Android?",
     "Android records data use per app, in two-hour slices, and keeps it for about 90 days. "
     "NetCloak Monitor copies that record every day and shows each night’s background data per "
     "app, next to what that app usually does."),
    ("Why is my battery lower in the morning than when I went to sleep?",
     "Something ran overnight. The night report lists which apps ran and used data while you "
     "weren’t using the phone, the notifications that arrived, and how far the battery dropped "
     "compared with your usual night. It does not show battery use per app, because Android does "
     "not give apps that number."),
    ("What does the app need from me?",
     "One switch: usage access, in Android’s settings. The app explains what it reads before it "
     "opens that page. After that it records on its own, and you open it when you want to know "
     "something."),
    ("Does it send my data anywhere?",
     "No. The app has no internet permission and Android backups are off for it, so the record "
     "stays on your phone unless you send it yourself, as a file locked with your passphrase or "
     "a summary for an AI app. One button in settings deletes everything it has recorded."),
    ("Which phones will it run on?",
     "Android phones running Android 10 or later."),
    ("Where can I get it?",
     "On Google Play, where it is listed as “NetCloak: App & Data Monitor”. The button on this "
     "page opens the listing."),
    ("Is this the NetCloak VPN?",
     vpn_text("No. NetCloak Monitor is a separate app. NetCloak VPN closes in early January "
              "2027; the closing notice has the details.",
              "No. NetCloak Monitor is a separate app. NetCloak VPN closed on "
              f"{VPN_CLOSED_ON}; the closing notice has the details.")),
]

# ---------------------------------------------------------------------------------------
# NetCloak VPN — the closing notice and the pages kept for its users
# ---------------------------------------------------------------------------------------

VPN_PATH = "/vpn/"
# The closing date and VPN_CLOSED are near the top of this file.

# Verbatim on every page that talks about the VPN's data. The same paragraph the store listing
# and the privacy policy use, so no surface can promise more than another.
TRANSPARENCY = (
    "We do not log the sites you visit, your DNS queries, or anything else inside the "
    "tunnel. We cannot read it. We keep a small record while a session is running, "
    "deleted when the session ends. Operational logs that include your IP address are "
    "kept for no more than two days, then deleted. A VPN is not invisibility: it changes "
    "where your traffic joins the public internet, not what you do once it gets there."
)

# Required by the WireGuard trademark policy and by the Google Play brand guidelines.
WIREGUARD_ATTRIBUTION = (
    "“WireGuard” and the “WireGuard” logo are registered trademarks "
    "of Jason A. Donenfeld."
)
PLAY_ATTRIBUTION = "Google Play and the Google Play logo are trademarks of Google LLC."

MODES = [
    # key, name, minutes, speed multiplier, one-line use
    ("marathon", "Marathon", 80, "1×", "Standard speed for the longest stretch."),
    ("balanced", "Balanced", 40, "2×", "Twice the speed. The default."),
    ("sprint", "Sprint", 20, "4×", "Four times the speed for a quick job."),
]

VPN_TITLE = vpn_text("NetCloak VPN Is Closing in Early January 2027 · NetCloak",
                     f"NetCloak VPN Closed on {VPN_CLOSED_ON} · NetCloak")
VPN_DESC = vpn_text(
    "NetCloak VPN closes in early January 2027. What happens until then and to your data, "
    "where the privacy policy and terms stay, and how to reach support.",
    f"NetCloak VPN closed on {VPN_CLOSED_ON}. What happened to your data, where the privacy "
    "policy and terms stay, and how to reach support.")
VPN = {
    "eyebrow": "NetCloak VPN",
    "h1": vpn_text("NetCloak VPN is closing.", "NetCloak VPN has closed."),
    "lede": vpn_text(
        "NetCloak VPN stops working in early January 2027. Thank you to everyone who used "
        "it, wrote to us, and told us what to fix.",
        f"NetCloak VPN stopped working on {VPN_CLOSED_ON}. Thank you to everyone who used "
        "it, wrote to us, and told us what to fix."),
    "body": vpn_text([
        ("h2", "What happens until then"),
        ("p", "The app keeps working through the last day, with the same sessions and the same "
              "server. You need its final update, version 2026.12.0: older versions ask you to "
              "get it from Google Play before you can connect. After the last day the app can no "
              "longer connect, and you can uninstall it from Android’s settings whenever you "
              "like."),
    ], [
        ("h2", "The app"),
        ("p", f"The app’s last day was {VPN_LAST_DAY}. It can no longer connect, and you can "
              "uninstall it from Android’s settings whenever you like."),
    ]) + [
        ("h2", "Your data"),
        ("p", "NetCloak VPN never had accounts, so there is nothing to close, export or delete. "
              + vpn_text("What the service keeps is unchanged until the end:",
                         "What the service kept was unchanged until the end:")),
        ("keep",),
        ("p", vpn_text(
            "When the service stops, no new session records or operational logs are created, "
            "and the last operational logs are deleted within two days, as they always are.",
            "Since the service stopped, no new session records or operational logs are "
            "created, and the last operational logs are deleted within two days of the "
            "closing, as they always were.")),
        ("h2", "Nothing to cancel"),
        ("p", "NetCloak VPN was free and had no paid tier, so there is no subscription to cancel "
              "and nothing to refund."),
        ("h2", "Privacy policy and terms"),
        ("p", "The NetCloak VPN <a href=\"https://legal.neuera.app/netcloak/privacy/\">privacy "
              "policy</a> and <a href=\"https://legal.neuera.app/netcloak/terms/\">terms of "
              "use</a> stay published at <a href=\"https://legal.neuera.app/netcloak/\">"
              "legal.neuera.app/netcloak/</a>, with every past version, "
              + vpn_text("after the service closes.", "now that the service has closed.")),
        ("h2", "Support"),
        ("p", "Questions about the VPN or the closing go to "
              "<a href=\"mailto:hello@neuera.app\">hello@neuera.app</a>"
              + vpn_text(", before and after the last day.", ".")
              + " It is read by the people who built the app."),
        ("h2", "What’s next for NetCloak"),
        ("p", "The NetCloak name " + vpn_text("moves", "has moved")
              + " to <a href=\"/\">NetCloak Monitor</a>, a different Android "
              "app that shows which apps run and use data in the background. It is not an update "
              "to the VPN, and you don’t need it for anything above. It is "
              + AVAILABLE_LINKED + "."),
        ("h2", vpn_text("The VPN’s own pages", "The VPN’s own page")),
    ] + vpn_text([
        ("p", "Until the last day, these pages still describe how NetCloak VPN works:"),
        ("ul", [
            "<a href=\"/vpn/how-it-works/\">How sessions work</a>",
            "<a href=\"/vpn/transparency/\">What the server keeps</a>",
            "<a href=\"/vpn/faq/\">Questions and answers</a>",
            "<a href=\"/vpn/no-account/\">No account</a>",
            "<a href=\"/vpn/wireguard/\">WireGuard on Android</a>",
        ]),
    ], [
        ("link", "One page describes NetCloak VPN as it was before it closed: ",
         "/vpn/transparency/", "What the server kept", "."),
    ]),
}

# ---------------------------------------------------------------------------------------
# Redirects. GitHub Pages serves static files only and cannot answer with an HTTP 301, so
# each old address gets a page with an instant meta refresh and a canonical link to the new
# one, which search engines treat as a permanent redirect.
# ---------------------------------------------------------------------------------------

REDIRECTS = {
    "/download/": "/vpn/",
    "/no-account/": "/vpn/no-account/",
    "/how-it-works/": "/vpn/how-it-works/",
    "/wireguard/": "/vpn/wireguard/",
    "/transparency/": "/vpn/transparency/",
    "/faq/": "/vpn/faq/",
}

# The VPN's own pages that end with it. While the VPN runs they are ordinary pages in PAGES. With
# VPN_CLOSED = True they leave the site: each becomes a redirect to the closing notice, and the old
# addresses above that led to them go straight there. /vpn/ and /vpn/transparency/ stay.
VPN_RETIRED = ["/vpn/how-it-works/", "/vpn/no-account/", "/vpn/faq/", "/vpn/wireguard/"]
if VPN_CLOSED:
    REDIRECTS = {old: VPN_PATH if new in VPN_RETIRED else new for old, new in REDIRECTS.items()}
    REDIRECTS.update({path: VPN_PATH for path in VPN_RETIRED})

# ---------------------------------------------------------------------------------------
# 404
# ---------------------------------------------------------------------------------------

NOT_FOUND_TITLE = "Page not found · NetCloak"
NOT_FOUND = {
    "h1": "That page is not here.",
    "p": "It may have moved, or the address may have a typo. These are the pages that exist.",
}

# ---------------------------------------------------------------------------------------
# Header navigation, in order.
# ---------------------------------------------------------------------------------------

NAV = [
    ("/#how", "How it works"),
    ("/#screens", "Screens"),
    ("/blog/", "Blog"),
    ("/vpn/", "NetCloak VPN"),
]

# ---------------------------------------------------------------------------------------
# Content pages. Each entry: title, description, eyebrow, h1, lede, og card lines, an optional
# parent crumb, and a body as a list of blocks. Block shapes:
#   ("h2", text)              ("p", text)               ("qa", question, answer)
#   ("ul", [items])           ("dl", [(term, def)])     ("keep",)  the VPN transparency paragraph
#   ("link", text, href, tail)   ("vpn_closing",)       ("faq",)   the VPN questions
#   ("modes",)                the VPN session modes
# Text may contain <a> and <strong>; everything else is escaped by build.py.
# Pages under /vpn/ carry the closing banner and the "NetCloak VPN" crumb.
# ---------------------------------------------------------------------------------------

PAGES = {}

PAGES["/vpn/no-account/"] = {
    "title": "Free VPN with No Account, No Sign-Up · NetCloak VPN",
    "desc": ("How NetCloak VPN works with no account at all: no email, no password, no login, "
             "and what identifies a session instead. "
             + vpn_text("The VPN closes in early January 2027.",
                        f"The VPN closed on {VPN_CLOSED_ON}.")),

    "eyebrow": "No account",
    "h1": "A free VPN with no account. Not even an email.",
    "lede": ("Most “no sign-up” VPNs still make one somewhere: an email, a numbered account, a "
             "device licence. NetCloak has nothing to make."),
    "og": ("No account", "A free VPN with\nno account.", "Not even an email. Nothing to register,\nnothing to remember, nothing to leak."),
    "body": [
        ("qa", "Is there a free VPN without making an account?",
         "Yes: NetCloak has no account of any kind, so there is no email, no password, no "
         "sign-up screen, and nothing to recover if you lose your phone."),
        ("p", "When you install NetCloak there is no first screen asking who you are. The app "
              "asks Android for permission to run a VPN, shows you the three session modes, and "
              "waits for a tap. That is the whole onboarding."),
        ("h2", "What “no account” means here, and what it means elsewhere"),
        ("p", "The phrase is used loosely across the category, so it is worth being exact. "
              "Windscribe lets you skip the email but still creates an account with a username "
              "and password. Mullvad replaces the email with a random account number that you "
              "have to keep. hide.me advertises no registration on the web, and users report the "
              "Android app asking for an email anyway. None of that is dishonest; it is just a "
              "different thing from having no account."),
        ("p", "NetCloak has no username, no password, no account number and no email field. "
              "There is no server-side profile that could be looked up, exported, breached or "
              "subpoenaed, because one is never created."),
        ("h2", "What identifies a session instead"),
        ("p", "Two things, both temporary. When you tap connect, the app generates a fresh "
              "WireGuard® key pair for that session and sends the public half to our server. "
              "The server hands back a short-lived access token whose subject is an anonymous "
              "identifier. Those two values let the server route your packets for the length of "
              "the session, and both are deleted with it."),
        ("p", "On the phone itself, the token is held in Android’s hardware-backed encrypted "
              "storage, next to preferences such as your chosen mode and theme. Uninstalling "
              "removes all of it. There is nothing on our side to delete, because nothing about "
              "you was kept."),
        ("h2", "Why this is possible"),
        ("p", "Accounts exist to tie a person to a payment, to sync settings between devices, or "
              "to sell to. NetCloak does none of those. Nothing is sold, nothing is synced, and "
              "the ads that pay for the server are shown by Google AdMob against an advertising "
              "identifier you can reset in Android settings, not against a profile of you."),
        ("qa", "Which VPN does not require login?",
         "NetCloak never shows a login screen, because there is nothing to log in to: a random "
         "key and a short-lived anonymous token identify each session, and both are deleted "
         "when it ends."),
        ("link", "Everything the server does keep, for how long, is listed on the ",
         "/vpn/transparency/", "transparency page", "."),
        ("vpn_closing",),
    ],
}

PAGES["/vpn/how-it-works/"] = {
    "title": "How Sessions Work · NetCloak VPN",
    "desc": ("How NetCloak VPN sessions work: 80, 40 or 20 minutes at rising speed, extended by "
             "ads up to three hours, and why one can end early. "
             + vpn_text("Closing early January 2027.", f"Closed {VPN_CLOSED_ON}.")),

    # Not "How it works": the header's "How it works" is NetCloak Monitor's (/#how).
    "eyebrow": "How sessions work",
    "h1": "Timed sessions, three speeds, one tap.",
    "lede": ("Free time arrives in blocks. You choose the block before you connect, the app shows "
             "the countdown the whole way, and a short ad buys another block when you need it."),
    "og": ("How it works", "Timed sessions,\nthree speeds.", "80, 40 or 20 minutes at rising speed.\nExtend with a short ad, up to three hours."),
    "body": [
        ("h2", "Pick a mode"),
        ("p", "Each mode trades time for speed. Marathon gives 80 minutes at the base speed. "
              "Balanced, the default, gives 40 minutes at twice that. Sprint gives 20 minutes at "
              "four times the base speed, for a download you want done now. The choice is made "
              "before you connect and stays fixed for the session; to change it, end the session "
              "and start another."),
        ("modes",),
        ("h2", "Time remaining, and the warnings"),
        ("p", "The app shows the time left in the status line, in the progress bar, and in the "
              "ongoing notification, all driven by the same one-second countdown against the "
              "expiry the server set. Our server marks a session “low” when 15% of its window "
              "remains and “critical” at 5%. Those levels change the colour of the bar and show "
              "a prompt to extend. They never end the session; the clock does that."),
        ("h2", "Extending with an ad"),
        ("p", "When time is running low, watching a short rewarded video adds another block of "
              "your mode’s length: 80, 40 or 20 minutes. Remaining time is capped at three hours "
              "in one stretch, so an extension can add less than a full block, or nothing at all. "
              "When that happens the app tells you exactly how much was added instead of "
              "pretending."),
        ("p", "How often an ad is required is a setting we control remotely, and it can be "
              "zero. When it is zero, extensions are granted without one. When it is one, every "
              "extension asks for one."),
        ("h2", "Why a session can end early"),
        ("p", "The server, not the app, owns expiry, and it ends a session before its time in "
              "six situations. Each one frees the server for someone else:"),
        ("ul", [
            "<strong>Time ran out.</strong> The ordinary end. The app disconnects about thirty "
            "seconds before the server does, so you are never cut off mid-transfer.",
            "<strong>The tunnel went idle.</strong> No WireGuard® handshake for five minutes, "
            "which usually means the phone lost its network or went to sleep.",
            "<strong>It never connected.</strong> A session was created but no handshake arrived "
            "within three minutes.",
            "<strong>A newer session replaced it.</strong> One session per user is active at a "
            "time; starting another ends the previous one.",
            "<strong>The server is under capacity pressure.</strong> Idle sessions are reclaimed "
            "first when the server is full.",
            "<strong>A peer was left behind.</strong> A failure on our side left a tunnel with no "
            "live session attached; it is cleaned up.",
        ]),
        ("p", "Reconnecting after any of these starts a fresh session with a fresh key."),
        ("h2", "When the tunnel dies"),
        ("p", "If your phone loses its network for longer than the idle limit, the server "
              "reclaims the session. When the network returns, the tunnel on the phone is still "
              "up but carries nothing. NetCloak watches for exactly this: it reads how long ago "
              "the tunnel last completed a handshake, checks that the phone has a working network "
              "outside the VPN, and confirms that its own status checks are failing. When all "
              "three hold, it ends the session and shows a notice saying the connection was lost, "
              "rather than leaving a screen that says “Protected” over a dead tunnel. It does not "
              "reconnect by itself, because that would spend a new session, and possibly an ad, "
              "without asking you."),
        ("link", "What the server keeps while a session runs is on the ",
         "/vpn/transparency/", "transparency page", ". The exact rules are in the "
         "<a href=\"/terms/\">terms of use</a>."),
        ("vpn_closing",),
    ],
}

PAGES["/vpn/wireguard/"] = {
    "title": "WireGuard VPN for Android, No Config File · NetCloak VPN",
    "desc": ("How NetCloak VPN uses WireGuard on Android without a configuration file, why the "
             "protocol suits a phone, and its limits. "
             + vpn_text("The VPN closes in early January 2027.",
                        f"The VPN closed on {VPN_CLOSED_ON}.")),

    "eyebrow": "WireGuard",
    "h1": "WireGuard® on Android, without the configuration file.",
    "lede": ("Search for WireGuard on Android and you find setup guides, tunnel files and QR "
             "codes. NetCloak ships the protocol with all of that already done."),
    "og": ("WireGuard on Android", "WireGuard, without\nthe config file.", "The protocol the fast VPNs use,\narranged for you on every connect."),
    "body": [
        ("qa", "Is there a free VPN that uses WireGuard?",
         "Yes: every NetCloak connection is a WireGuard tunnel, built with the official Android "
         "tunnel library from wireguard.com, and the app arranges the key, the address and the "
         "server for you on every connect."),
        ("h2", "What WireGuard is"),
        ("p", "WireGuard is a VPN protocol and the reference software that implements it, "
              "published at <a href=\"https://www.wireguard.com/\">wireguard.com</a>. It is "
              "deliberately small: a few thousand lines where older protocols run to hundreds of "
              "thousands, which makes it easier to audit and harder to misconfigure. It is part "
              "of the Linux kernel, and its Android implementation is the library NetCloak ships."),
        ("h2", "Why it suits a phone"),
        ("p", "A phone changes networks constantly, from wifi to mobile data and back, and "
              "sleeps between uses. WireGuard handles both well. A connection completes in a "
              "single round trip, so reconnecting after a network change takes a fraction of a "
              "second. The tunnel is keyed to the device rather than to a network address, so "
              "moving between wifi and cellular does not drop it. And because the protocol does "
              "little work per packet, it costs the battery less than the alternatives while it "
              "runs."),
        ("h2", "No config file, no QR code"),
        ("p", "The official WireGuard app expects you to bring your own server and import a "
              "configuration file or scan a QR code that describes it. That is the right design "
              "for people who run their own servers, and the wrong one for everyone else. "
              "NetCloak includes the server, generates a fresh key pair on the phone for each "
              "session, and exchanges the public halves with the server when you tap connect. "
              "You never see a configuration, because there is nothing for you to get wrong."),
        ("h2", "The encryption, in one paragraph"),
        ("p", "WireGuard encrypts every packet with ChaCha20 and authenticates it with Poly1305, "
              "a combination chosen for speed on processors without dedicated encryption "
              "hardware, which describes most phones. Keys are exchanged with Curve25519 and "
              "rotated regularly, so a key captured today cannot decrypt yesterday’s traffic. "
              "The network you are on, the hotspot, the cafe, the carrier, sees only encrypted "
              "packets addressed to our server in New York."),
        ("h2", "Where it has limits"),
        ("p", "WireGuard’s own <a href=\"https://www.wireguard.com/known-limitations/\">known "
              "limitations page</a> is honest and short, and so is this. The protocol is not "
              "post-quantum secure by default; NetCloak does not add a pre-shared key on top, so "
              "neither is NetCloak. WireGuard traffic has a recognisable shape on the wire, which "
              "means a network that wants to know you are using a VPN can tell; it cannot read "
              "what is inside. And a VPN protects the path between your phone and our server, not "
              "what you do once your traffic leaves it."),
        ("h2", "WireGuard versus OpenVPN"),
        ("p", "OpenVPN is older, larger, and more configurable; it can run over TCP, wear more "
              "cipher suites, and hide inside ordinary HTTPS traffic in ways WireGuard cannot. "
              "WireGuard is faster, connects quicker, uses less battery, and has far less code to "
              "audit. For a phone that roams between networks, those are the properties that "
              "matter, which is why NetCloak uses WireGuard and nothing else."),
        ("qa", "Can I use WireGuard on Android?",
         "Yes: Android 8.0 and later support it through the VPN service API, and NetCloak "
         "includes the server side too, so it works on its own without a configuration."),
        ("qa", "Is WireGuard free or paid?",
         "The protocol and its software are free and open source; NetCloak, which is built on "
         "them, is free as well, paid for by rewarded ads rather than by you."),
        ("p", "Two longer articles go further: <a href=\"/blog/what-is-wireguard/\">what "
              "WireGuard is and what it means for your phone</a>, and "
              "<a href=\"/blog/is-wireguard-safe/\">whether WireGuard is safe</a>."),
        ("vpn_closing",),
    ],
}

PAGES["/vpn/transparency/"] = {
    "title": "Transparency: What NetCloak VPN Keeps · NetCloak VPN",
    "desc": ("Every field the NetCloak VPN server stores during a session, how long logs are "
             "kept, who else touches data, and what we cannot see. "
             + vpn_text("Closing early January 2027.", f"Closed {VPN_CLOSED_ON}.")),

    "eyebrow": "Transparency",
    "h1": "What we keep, for how long, and who else sees it.",
    "lede": ("This page is the privacy policy with the lawyers’ sentences taken out. Nothing here "
             "says less than the policy, and nothing here says more."),
    "og": ("Transparency", "What we keep,\nand for how long.", "Every field, every log, every third party,\nand what we cannot see."),
    "body": vpn_text([], [
        ("p", f"NetCloak VPN closed on {VPN_CLOSED_ON}. This page stays as it read while the VPN "
              "ran: it lists everything the server kept."),
    ]) + [
        ("keep",),
        ("qa", "Are there any free no log VPNs?",
         "We do not use the phrase, because every VPN keeps something while you are connected; "
         "instead, here is the complete list of what NetCloak keeps, which is short, and how "
         "long each item lives."),
        ("h2", "The session record, field by field"),
        ("p", "While a session is running, our server holds one row for it. These are its "
              "fields, in full:"),
        ("dl", [
            ("WireGuard® public key", "Generated on your phone for this session. Identifies the "
             "tunnel, not you."),
            ("Tunnel address", "A private address in the 10.8.x.x range assigned inside the "
             "tunnel. It is not your public address."),
            ("Created, expires, last active", "Three timestamps. They are how the server knows "
             "when to end the session and whether the tunnel has gone idle."),
            ("Extension count", "How many times the session was extended."),
            ("Anonymous identifier", "The subject of your access token: a random value with no "
             "link to a person, account, or email."),
            ("Bytes transferred", "Measured against a fair-use ceiling of 10 GB per session, "
             "which exists so that one session cannot exhaust a shared server. It is not a "
             "quota and the app does not show it."),
            ("Mode", "Marathon, Balanced or Sprint."),
        ]),
        ("p", "The row is deleted when the session ends"
              + vpn_text(", for any of the reasons on the "
                         "<a href=\"/vpn/how-it-works/\">how it works</a> page.", ".")),
        ("h2", "Logs, and the two-day rule"),
        ("p", "Our server writes operational logs: which requests arrived, which were refused by "
              "the rate limiter, which sessions were created and reclaimed. Those logs contain "
              "your public IP address, because that is what a request arrives from. They are "
              "kept for no more than two days and then deleted. Rate limits are five requests a "
              "minute per address for creating or extending a session and thirty for checking "
              "its status."),
        ("p", "There are no browsing logs, no DNS query logs, and no record of traffic content. "
              "This is not a policy choice we could quietly reverse; the traffic is encrypted "
              "with a key we do not hold, so there is nothing to record."),
        ("h2", "The server"),
        ("p", "One, in New York, United States, rented from Contabo GmbH, a hosting company "
              "based in Germany. We say this plainly because “servers in 90 countries” is the "
              "kind of sentence that usually hides rented capacity and virtual locations. Ours "
              "is one machine, we know exactly where it is, and everyone connects to it."),
        ("h2", "Who else touches data, and what each receives"),
        ("dl", [
            ("Google AdMob and User Messaging Platform", "Serve the rewarded video ads and "
             "collect your consent choice. AdMob receives your device’s advertising identifier, "
             "which you can reset or delete in Android settings. When an ad reward is verified, "
             "the app attaches a random single-use number and the anonymous identifier from your "
             "token, and Google calls our server to confirm the reward. Nothing about your "
             "browsing reaches AdMob, because it does not pass through the app."),
            ("Cloudflare", "Runs the DNS-over-HTTPS resolver at 1.1.1.1 the app uses to find "
             "its server list and settings. Like any DNS query, that tells Cloudflare which "
             "record was asked for, from which network address."),
            ("Google Play", "Distributes the app under its own terms and sees the install."),
            ("Contabo GmbH", "Hosts the server. Sees the machine, not the contents of the "
             "tunnel."),
        ]),
        ("p", "There is no analytics provider, no crash-reporting service, and no payment "
              "processor, because the app sends no analytics, reports no crashes to a third "
              "party, and sells nothing."),
        ("h2", "What we cannot see"),
        ("p", "The sites you visit, the apps you use, the content of anything you send or "
              "receive, your DNS queries, and your location beyond the coarse fact of which "
              "network address you connected from. The tunnel is encrypted between "
              "your phone and our server with a key your phone generated. We can see that a "
              "tunnel exists and how many bytes have crossed it. That is all."),
        ("h2", "Legal requests"),
        ("p", "Legal requests received to date: 0 (as of 2026-09-20). This line is updated "
              "whenever that changes. What could be produced in response is limited by what "
              "exists: a session row that lives for the length of a session, and operational "
              "logs that live for two days."),
        ("h2", "How the app uses Android’s VPN service"),
        ("p", "NetCloak uses Android’s VpnService to route the device’s traffic through an "
              "encrypted tunnel to our server. It does not redirect, inspect or manipulate the "
              "traffic of other apps for advertising or any other purpose, and it does not "
              "inject anything into it. This is the same statement we make to Google Play in the "
              "VPN declaration every VPN app must file."),
        ("link", "The full privacy policy, with every past version, is at ",
         PRIVACY_URL, "legal.neuera.app", ", and a copy is kept at "
         "<a href=\"/privacy/\">/privacy/</a>."),
    ],
}

FAQ_ITEMS = [
    # Verbatim questions people ask Google, answered first: they are the proposition.
    ("Is there a free VPN without making an account?",
     "Yes. NetCloak has no account at all: no email, no password, no sign-up screen. The only "
     "things that identify a session are a random key and a short-lived anonymous token, both "
     "deleted when it ends."),
    ("Which VPN does not require login?",
     "NetCloak never asks you to log in, because there is nothing to log in to. Other free "
     "VPNs that advertise no sign-up usually still create an account behind the scenes, with "
     "an email, a username, or an account number. NetCloak creates none."),
    ("Is there a free VPN that uses WireGuard?",
     "NetCloak is one. Every connection is a WireGuard® tunnel built with the official Android "
     "tunnel library, and the app arranges the key, the address and the server for you, so you "
     "never touch a configuration file or a QR code."),
    ("Can I use WireGuard on Android?",
     "Yes, on Android 8.0 or later. The official WireGuard app needs a configuration from a "
     "server you already have. NetCloak includes the server and the configuration, so it works "
     "on its own."),
    ("Is WireGuard free or paid?",
     "The WireGuard protocol and its software are free and open source. NetCloak, which is "
     "built on them, is free as well and is paid for by rewarded video ads, not by you."),
    ("Are there any free no log VPNs?",
     "We do not use the phrase, because every VPN keeps something while you are connected. "
     "What NetCloak keeps is short: a session record deleted when the session ends, and "
     "operational logs with your IP address for up to two days. We cannot read what goes "
     "through the tunnel and we do not log the sites you visit. The full list is on the "
     "transparency page."),
    # The objections, answered honestly.
    ("Is there a 100% free VPN?",
     "NetCloak costs nothing to install or use. It is paid for by rewarded video ads, which "
     "you watch to extend a session, and the limit is time: 80, 40 or 20 minutes per block "
     "depending on the mode, up to three hours in one stretch. There is no paid tier."),
    ("Can I trust a free VPN?",
     "Trust what a VPN keeps, not what it promises. Read the list of what NetCloak stores, "
     "how long each item lives, and who else touches data, on the transparency page. If a "
     "free VPN will not give you that list, that is your answer."),
    ("What are the risks of using a free VPN?",
     "The usual ones are hidden logging, traffic sold to advertisers, and apps that inject "
     "ads or trackers into your browsing. NetCloak keeps no browsing logs, cannot read the "
     "tunnel, and shows ads only inside the app through Google AdMob, never inside your "
     "traffic. The remaining risk is the one every VPN has: you are trusting the operator "
     "instead of your network. We try to earn that by saying exactly what we keep."),
    ("What are the downsides of using WireGuard VPN?",
     "WireGuard is not post-quantum secure by default, its traffic has a recognisable shape "
     "so a network can tell a VPN is in use, and it runs only over UDP, which some networks "
     "block. Against that, it is faster, connects in a fraction of a second, uses less "
     "battery, and has far less code to audit than older protocols."),
    ("Do Androids have a built-in VPN?",
     "Android has a built-in VPN client for a few enterprise protocols, and a VPN service "
     "API that apps use. It does not include a VPN server, so there is nothing to connect to "
     "without an app and a provider. NetCloak supplies both."),
    ("Is using a VPN illegal in the US?",
     "No. Using a VPN is legal in the United States, Canada, the European Union and most "
     "countries. A few countries restrict or ban them, so check the rules where you are. "
     "What you do through a VPN is subject to the same laws as what you do without one."),
    # Ours.
    ("Why is there only one server?",
     "Because one is what the service needs today, and saying so is better than inventing "
     "“locations”. It is in New York, and users in the Americas and Europe reach it with "
     "reasonable latency."),
    ("What happens when my time runs out?",
     "The app warns you when 15% of the session remains and again at 5%, and offers an "
     "extension. If you let the clock run out, the app disconnects about thirty seconds before "
     "the server ends the session, so you are not cut off mid-transfer. Reconnecting starts a "
     "fresh session."),
    ("Why does the app need the VPN permission?",
     "Android will not let any app route the device’s traffic without your explicit "
     "permission, which is the dialog you see on first connect. NetCloak uses it to send "
     "traffic through the encrypted tunnel and for nothing else. The permission can be "
     "revoked at any time in Android’s VPN settings."),
    ("Why is it 18+?",
     "Because we want to be able to say plainly who the service is for. NetCloak is an "
     "ad-supported product with a rewarded-video model, and we chose not to design it for "
     "children. The terms of use state the requirement, and the app confirms it on first "
     "launch."),
]

PAGES["/vpn/faq/"] = {
    "title": "Questions and Answers · NetCloak VPN",
    "desc": ("Plain answers to the questions people ask about NetCloak VPN: accounts, WireGuard, "
             "logging and limits. "
             + vpn_text("NetCloak VPN closes in early January 2027.",
                        f"NetCloak VPN closed on {VPN_CLOSED_ON}.")),

    "eyebrow": "FAQ",
    "h1": "Asked plainly, answered plainly.",
    "lede": ("These are the questions people actually type into a search box, in their own "
             "words, followed by four of ours. Every answer is the same one the privacy policy "
             "would give."),
    "og": ("FAQ", "Asked plainly,\nanswered plainly.", "Sixteen questions about free VPNs, WireGuard,\naccounts and what we keep."),
    "body": [("faq",), ("vpn_closing",)],
}

PAGES["/about/"] = {
    "title": "About NeuEra Apps, the Small Studio Behind NetCloak",
    "desc": ("NetCloak is made by NeuEra Apps LLC, a small studio that also makes Kalum, "
             "Odometer, Play Lounge and RPS Mafia. Who we are, and how NetCloak changed."),
    "eyebrow": "About",
    "h1": "Made by NeuEra Apps.",
    "lede": ("NetCloak is one of a handful of apps from a small studio that would rather say "
             "exactly what a product does than say it loudly."),
    "og": ("About", "Made by\nNeuEra Apps.", "A small studio. A handful of apps.\nPlain statements of what each one does."),
    "body": [
        ("h2", "Who we are"),
        ("p", "NetCloak is published by NeuEra Apps LLC. You can reach us at "
              "<a href=\"mailto:hello@neuera.app\">hello@neuera.app</a>; that address is read "
              "by the people who build the app, not by a ticketing system. Our legal documents "
              "for every app, with every past version kept readable, live at "
              "<a href=\"https://legal.neuera.app/\">legal.neuera.app</a>."),
        ("h2", "From a VPN to NetCloak Monitor"),
        ("p", "NetCloak started as a free WireGuard® VPN for Android. "
              "<a href=\"/vpn/\">"
              + vpn_text("NetCloak VPN closes in early January 2027",
                         f"NetCloak VPN closed on {VPN_CLOSED_ON}")
              + "</a>. The name now "
              "belongs to <a href=\"/\">NetCloak Monitor</a>, an Android app that keeps the "
              "record of what your apps do in the background after Android deletes it, and shows "
              "you each morning what ran and used data overnight. It is "
              + AVAILABLE_LINKED + "."),
        ("h2", "The other apps"),
        ("dl", [
            ("Kalum", "International calling. <a href=\"https://kalum.app/\">kalum.app</a>"),
            ("Odometer", "Mileage and expense tracking. "
             "<a href=\"https://odometer.pro/\">odometer.pro</a>"),
            ("Play Lounge", "A board game bundle. "
             "<a href=\"https://playlounge.live/\">playlounge.live</a>"),
            ("RPS Mafia", "A social deduction game with live voice. "
             "<a href=\"https://rpsociety.app/\">rpsociety.app</a>"),
        ]),
        ("link", "Questions about NetCloak go to the ",
         "/support/", "support page", "."),
    ],
}

PAGES["/support/"] = {
    "title": "Support: How to Reach the People Who Make NetCloak",
    "desc": vpn_text(
        "How to reach the people who make NetCloak, and help for NetCloak VPN until it "
        "closes in early January 2027: known limits and how to report a problem.",
        "How to reach the people who make NetCloak, and where to find what NetCloak VPN "
        f"users need to know now that it closed on {VPN_CLOSED_ON}."),
    "eyebrow": "Support",
    "h1": "How to reach us.",
    "lede": ("One address for everything: hello@neuera.app, read by the people who build the "
             "apps. " + vpn_text("Help for NetCloak VPN, until it closes, is below.",
                                 "What NetCloak VPN users need to know is below.")),
    "og": ("Support", "How to\nreach us.",
           vpn_text("NetCloak Monitor, and NetCloak VPN\nuntil it closes.",
                    "NetCloak Monitor, and NetCloak VPN\nnow that it has closed.")),
    "body": [
        ("h2", "NetCloak Monitor"),
        ("p", "NetCloak Monitor is " + AVAILABLE_LINKED + ". Questions about it are welcome at "
              "<a href=\"mailto:hello@neuera.app\">hello@neuera.app</a>."),
        ("h2", "NetCloak VPN"),
    ] + vpn_text([
        ("p", "NetCloak VPN closes in early January 2027. The <a href=\"/vpn/\">closing "
              "notice</a> says what happens until then and what happens to your data. Until the "
              "last day, this is how to get help with it."),
        ("h2", "Known limits of the VPN"),
        ("ul", [
            "<strong>One server, in New York.</strong> Latency from far away is real, and "
            "there is no region to switch to.",
            "<strong>Android only.</strong> There is no iOS, desktop, router or TV version.",
            "<strong>Timed sessions.</strong> 80, 40 or 20 minutes per block depending on the "
            "mode, up to three hours in one stretch. Extending may require a short ad.",
            "<strong>18 or older.</strong> The terms require it and the app confirms it.",
            "<strong>UDP only.</strong> WireGuard® runs over UDP; a network that blocks it "
            "blocks NetCloak VPN too.",
        ]),
        ("h2", "Reporting a VPN problem"),
        ("p", "Email <a href=\"mailto:hello@neuera.app\">hello@neuera.app</a> with as much of "
              "the following as you can. Each item shortens the time to a fix:"),
        ("ul", [
            "Your Android version, and the phone model.",
            "The NetCloak VPN version, from Android’s app info page or the Play Store listing.",
            "The mode you were in: Marathon, Balanced or Sprint.",
            "What the screen said, word for word, and what you expected instead.",
            "Roughly when it happened, in your local time, so we can find the two days of "
            "operational logs that might still exist.",
        ]),
        ("p", "Please do not send screenshots of anything you would not want in an email. We "
              "never need your browsing history, and we cannot see it anyway."),
        ("h2", "Before you write"),
        ("ul", [
            "If the app says the connection was lost, that is the app working as designed after "
            "a long network outage. Tap connect again.",
            "If a session ended sooner than you expected, the "
            "<a href=\"/vpn/how-it-works/\">how it works</a> page lists every reason that can "
            "happen.",
            "If you want to know what the server stores, the "
            "<a href=\"/vpn/transparency/\">transparency page</a> lists every field.",
            "The <a href=\"/vpn/faq/\">VPN questions page</a> answers the sixteen questions we "
            "hear most.",
        ]),
    ], [
        # Once it has closed, the help for a running app (limits, problem reports, "tap connect
        # again") no longer applies.
        ("p", f"NetCloak VPN closed on {VPN_CLOSED_ON}. The <a href=\"/vpn/\">closing "
              "notice</a> says what happened to your data and where the privacy policy and terms "
              "stay. Questions about it still go to "
              "<a href=\"mailto:hello@neuera.app\">hello@neuera.app</a>."),
    ]),
}

if VPN_CLOSED:
    for _path in VPN_RETIRED:
        del PAGES[_path]

# ==================================================================================================
# Blog. Three articles about WireGuard and free VPNs, and two about NetCloak Monitor's subject,
# marked "about": "monitor" so they end with a note about that app and not about the VPN. Each answers a question the search results pose and links to the
# product page it supports. Blocks are the same kinds PAGES uses; "p" text is raw HTML so a source
# can be linked inline where a fact is not ours.
# ==================================================================================================

WG_KNOWN_LIMITS = "https://www.wireguard.com/known-limitations/"
WG_PROTOCOL = "https://www.wireguard.com/protocol/"
WG_PAPER = "https://www.wireguard.com/papers/wireguard.pdf"
WG_FORMAL = "https://www.wireguard.com/formal-verification/"
WG_PERF = "https://www.wireguard.com/performance/"
NOISE_URL = "https://noiseprotocol.org/"
PLAY_VPN_POLICY = "https://support.google.com/googleplay/android-developer/answer/12564964"
PLAY_AD_ID_HELP = "https://support.google.com/googleplay/answer/3405269"
PROTON_FREE_MONEY = "https://protonvpn.com/blog/how-do-free-vpns-make-money"
PIXEL_DATA_USAGE = "https://support.google.com/pixelphone/answer/2819524?hl=en"
PIXEL_DATA_SAVER = "https://support.google.com/pixelphone/answer/7055392?hl=en"
PIXEL_ADAPTIVE = "https://support.google.com/pixelphone/answer/7015477?hl=en"
PIXEL_BATTERY_APPS = "https://support.google.com/pixelphone/answer/6090599?hl=en"
PIXEL_BATTERY_LIFE = "https://support.google.com/pixelphone/answer/6090612?hl=en"
GALAXY_DATA_USAGE = "https://www.samsung.com/us/support/answer/ANS10002914/"
ANDROID_DOZE = "https://developer.android.com/training/monitoring-device-state/doze-standby"
ANDROID_STANDBY = "https://developer.android.com/topic/performance/appstandby"
ANDROID_USAGE_EVENTS = ("https://developer.android.com/reference/android/app/usage/"
                        "UsageStatsManager")
ANDROID_NETWORK_STATS = ("https://developer.android.com/reference/android/app/usage/"
                         "NetworkStatsManager")
NORTON_FREE_SAFE = "https://us.norton.com/blog/vpn/are-free-vpns-safe"

BLOG_TITLE = "Blog: Android in the Background, WireGuard, VPNs · NetCloak"
BLOG_DESC = ("Plain answers about what Android phones do in the background, WireGuard, and how a "
             "free VPN pays for itself. By the people who make NetCloak, and dated.")

ARTICLES = {}

ARTICLES["/blog/what-is-wireguard/"] = {
    "title": "What is WireGuard, and what does it mean for your phone? · NetCloak",
    "desc": ("WireGuard is a VPN protocol and its software. What that means on an Android phone: "
             "battery, moving between wifi and mobile, and what an app must watch."),
    "eyebrow": "WireGuard, explained",
    "h1": "What is WireGuard, and what does it mean for your phone?",
    "lede": ("Most explanations of WireGuard® were written for people running servers. This one is "
             "for the person holding a phone."),
    "published": "2026-09-19",
    "og": ("WireGuard, explained", "What is WireGuard,\nand what does it\nmean for your phone?",
           "The protocol, the cryptography by name, and the\nmobile consequences nobody writes about."),
    "body": [
        ("p", f'WireGuard® is a VPN protocol and the software that implements it, created by Jason A. '
              f'Donenfeld and included in the Linux kernel since version 5.6. A protocol is the set of '
              f'rules two computers follow to build an encrypted tunnel between them; the software is '
              f'the code that follows those rules. WireGuard is unusual in that the '
              f'<a href="{WG_PAPER}">rules fit in a short paper</a> and the reference code is small '
              f'enough to read in an afternoon, which is the property everything else here follows from.'),
        ("h2", "A protocol is not an app"),
        ("p", "When an app such as NetCloak VPN says it uses WireGuard, it means the tunnel between your "
              "phone and the server speaks WireGuard. The app around that tunnel, with its buttons, "
              "its session clock and its ads, is the app maker's own work. Two apps can both use "
              "WireGuard and behave nothing alike, and the protocol says nothing about what the "
              "operator keeps on the server at the far end. Those are separate questions, and this "
              "article is only about the first one."),
        ("h2", "Why the size of the code matters"),
        ("p", f'The Linux implementation of WireGuard is a few thousand lines of code. The protocols '
              f'it replaced run to hundreds of thousands. That is not a boast about elegance; it is a '
              f'statement about who can check it. A security researcher can read the whole of '
              f'WireGuard and hold it in their head, which is why it was reviewed thoroughly enough to '
              f'be accepted into the kernel that runs most of the internet. The project lists the '
              f'<a href="{WG_FORMAL}">formal verification work</a> done on the protocol itself.'),
        ("h2", "The cryptography, by name"),
        ("p", f'WireGuard does not negotiate ciphers. It uses one fixed set, chosen for being fast on '
              f'ordinary processors without special hardware, which is exactly the processor in a '
              f'phone. The <a href="{WG_PROTOCOL}">protocol page</a> lists them; here is what each does.'),
        ("ul", [
            f'<strong>Noise framework.</strong> The <a href="{NOISE_URL}">Noise</a> handshake pattern '
            f'that lets two parties who know each other\'s public keys agree on a shared secret in one '
            f'round trip.',
            '<strong>Curve25519.</strong> The elliptic curve used for that key agreement. Your phone '
            'and the server each generate a private key, exchange public keys, and arrive at the '
            'same secret without ever sending it.',
            '<strong>ChaCha20-Poly1305.</strong> ChaCha20 scrambles every packet with that secret; '
            'Poly1305 stamps each packet with a check so a tampered packet is thrown away rather '
            'than decrypted. On a phone this runs faster than AES without a hardware helper.',
            '<strong>BLAKE2s.</strong> The hash function used inside the handshake to mix keys and '
            'derive new ones.',
        ]),
        ("h2", "What a handshake every two minutes means for your battery"),
        ("p", "WireGuard rotates its session keys by performing a fresh handshake roughly every two "
              "minutes while traffic flows, and only when traffic flows. If your phone is idle, so is "
              "the tunnel: no keepalive chatter, no timers waking the radio. That is why a WireGuard "
              "tunnel left connected overnight costs noticeably less battery than the older designs "
              "that held a session open with constant heartbeats. The project's own "
              f'<a href="{WG_PERF}">performance page</a> covers throughput; the battery effect on a '
              'phone comes from the silence.'),
        ("h2", "Roaming: wifi to mobile without dropping"),
        ("p", "Older VPN protocols bind a tunnel to your IP address, so when your phone leaves the "
              "wifi and picks up mobile data the tunnel breaks and has to be rebuilt. WireGuard "
              "identifies you by your public key, not your address. When the phone moves networks, the "
              "next encrypted packet simply arrives from a new address and the server updates its "
              "notion of where you are. From the phone's side, the tunnel never went away."),
        ("h2", "The silent tunnel: the one thing an app has to watch"),
        ("p", "That same design has a consequence that most VPN apps handle badly. WireGuard has no "
              "concept of a connection being \"up\" or \"down\"; there is only the last time a "
              "handshake succeeded. If the server removes your key, or the network quietly stops "
              "delivering packets, the tunnel on your phone stays configured and keeps reporting "
              "itself as connected while carrying nothing. The protocol will never tell the app. The "
              "app has to watch the handshake age itself and decide when silence has gone on too "
              "long. NetCloak VPN does exactly that: when a tunnel has not handshaked for three minutes on "
              "a network that is otherwise working, it ends the session and tells you, rather than "
              "showing a green shield over a dead connection."),
        ("qa", "What's the difference between VPN and WireGuard?",
         "A VPN is the thing you want: an encrypted tunnel that carries your traffic to another "
         "computer before it reaches the internet. WireGuard is one way of building that tunnel, "
         "alongside OpenVPN and IKEv2. Every WireGuard app is a VPN; not every VPN uses WireGuard."),
        ("h2", "What WireGuard does not do"),
        ("p", f'It is worth being as exact about the limits as about the strengths, and the project '
              f'is, on its <a href="{WG_KNOWN_LIMITS}">Known Limitations page</a>.'),
        ("ul", [
            "<strong>It does not make you anonymous.</strong> The server at the far end sees your "
            "real address, because it has to send packets back to you. What that server keeps is "
            "the operator's decision, not the protocol's.",
            "<strong>It does not hide that you are using a VPN.</strong> WireGuard packets have a "
            "recognisable shape on the wire. Anyone watching your connection can tell a tunnel is "
            "there, even though they cannot see inside it.",
            "<strong>It is not post-quantum by default.</strong> Curve25519 would not survive a "
            "large quantum computer. The protocol has an optional pre-shared key to add a "
            "quantum-resistant layer, which most consumer apps, NetCloak VPN included, do not use today.",
        ]),
        ("link", "For what has been proved about the protocol, and where the real risk sits, "
         "read ", "/blog/is-wireguard-safe/", "Is WireGuard safe?", ""),
        ("h2", "How NetCloak VPN uses it"),
        ("p", "NetCloak VPN ships the official WireGuard tunnel library for Android and nothing else: no "
              "config files to import, no QR codes, no second protocol to fall back to. When you tap "
              "connect, the app generates a fresh key for that session, the server hands back the "
              "tunnel settings, and the tunnel is up. When the session ends the key is thrown away. "
              + vpn_text(
                  "The rest of what the app does around the tunnel, the timed sessions and the "
                  "clock, is described on the <a href=\"/vpn/wireguard/\">WireGuard page</a> and "
                  "<a href=\"/vpn/how-it-works/\">how it works</a>.",
                  "What the server kept is on the <a href=\"/vpn/transparency/\">transparency "
                  "page</a>.")),
    ],
}

ARTICLES["/blog/is-wireguard-safe/"] = {
    "title": "Is WireGuard safe? · NetCloak",
    "desc": ("Yes, for what it is designed to do. What safe means for a VPN protocol, what has been "
             "proved about WireGuard, and the limits it publishes."),
    "eyebrow": "WireGuard, examined",
    "h1": "Is WireGuard safe?",
    "lede": ("Yes, for what it is designed to do, and with specific limits. Here is what has been "
             "proved, what has not, and where the real risk sits."),
    "published": "2026-09-19",
    "og": ("WireGuard, examined", "Is WireGuard\nsafe?",
           "What has been proved, what has not,\nand where the real risk actually sits."),
    "body": [
        ("p", "Yes: WireGuard® is safe for what it is designed to do, which is to carry your traffic "
              "to a server you have chosen so that nobody in between can read or alter it. The limits "
              "below are real, published by the project itself, and none of them is a hole in that "
              "promise. The risk that matters most is not in the protocol at all."),
        ("h2", "What \"safe\" means for a VPN protocol"),
        ("p", "Three things. Confidentiality: nobody between your phone and the server can read the "
              "traffic. Integrity: nobody can change it in transit without the change being detected "
              "and the packet discarded. Authentication: your phone is talking to the server it "
              "thinks it is, and the server knows which key it is talking to. A protocol that delivers "
              "all three is doing its job. Whether the server at the far end is trustworthy is a "
              "different question, covered at the end."),
        ("h2", "What has been proved"),
        ("p", f'WireGuard\'s handshake is built on the <a href="{NOISE_URL}">Noise protocol '
              f'framework</a>, and the project publishes '
              f'<a href="{WG_FORMAL}">formal verification</a> of the protocol: machine-checked proofs '
              f'that the handshake provides the properties above, including forward secrecy, so that '
              f'a key stolen tomorrow does not decrypt traffic captured today. Very few VPN protocols '
              f'have that. The <a href="{WG_PAPER}">original paper</a> describes the design and the '
              f'reasoning behind each choice.'),
        ("h2", "Forward secrecy, in one paragraph"),
        ("p", "The property people most often mean by \"safe\" without naming it is this: if "
              "someone records your encrypted traffic today and steals a key tomorrow, can they go "
              "back and read what they recorded? With WireGuard, no. Each session's traffic keys are "
              "derived during the handshake from fresh, short-lived values, and the handshake repeats "
              "about every two minutes, so a compromised long-term key unlocks nothing that was "
              "captured before. Recorded ciphertext stays ciphertext. That is forward secrecy, and it "
              "is one of the properties the published proofs cover."),
        ("link", "For how the handshake, the keys and roaming work on a phone, read ",
         "/blog/what-is-wireguard/", "What is WireGuard, and what does it mean for your phone?",
         ""),
        ("h2", "Why a small codebase is a safety feature"),
        ("p", "Proofs cover the design. Code review covers the implementation, and the implementation "
              "is small enough that it has actually been reviewed: a few thousand lines, accepted "
              "into the Linux kernel after scrutiny from the people who maintain it. Bugs in "
              "cryptographic software historically live in the parts nobody read. WireGuard has very "
              "few parts nobody read."),
        ("p", "Size also changes what a bug can be. A protocol that negotiates between dozens of "
              "cipher suites can be tricked into choosing a weak one; several well-known attacks on "
              "older VPN and TLS stacks worked exactly that way. WireGuard has one suite and no "
              "negotiation, so that whole class of attack has nothing to attack. If one of its "
              "primitives is ever broken, the fix is a new protocol version, not a configuration "
              "flag that some servers forget to set."),
        ("h2", "What \"safe\" does not cover"),
        ("p", "A tunnel protects the path, not the endpoints. WireGuard does nothing about a "
              "malicious app on your phone, a phishing page you log in to, or a website that already "
              "knows who you are because you signed in. It also does not hide your traffic from the "
              "VPN server, which decrypts it in order to send it onward. Anyone who tells you a VPN "
              "protocol makes you safe online, full stop, is selling something. It makes one specific "
              "thing safe: the wire between you and a server you chose."),
        ("qa", "What are the downsides of using WireGuard VPN?",
         "Five, and the project lists them itself. It does not disguise its traffic, so an observer "
         "can tell you are using a VPN. Its cryptography is fixed rather than negotiated, which is "
         "safer but means an upgrade needs a new version, not a setting. It needs keys managed for "
         "it, which is why a consumer app has to do that for you. It is not post-quantum by default. "
         "And while you are connected, the server holds your current address in memory, because it "
         "must send packets back."),
        ("p", f'Each of these is on the <a href="{WG_KNOWN_LIMITS}">Known Limitations page</a>. The '
              f'last one deserves a plain sentence: any VPN server knows where to send your packets '
              f'while you are connected. WireGuard neither adds to that nor removes it; the question '
              f'is only whether the operator writes it down, and for how long.'),
        ("qa", "Is WireGuard compromised?",
         "No. There is no known break of the protocol, and the design has published proofs behind "
         "it. When a VPN using WireGuard is compromised, the failure is at the operator: a server "
         "that logs more than it says, a company that sells traffic, a key that was handled badly. "
         "The protocol cannot protect you from the people running it."),
        ("qa", "Which is safer, WireGuard or OpenVPN?",
         "Both are sound when configured well, and neither has a known break. WireGuard is smaller "
         "to audit, fixes its cryptography to modern choices, and has formal proofs; OpenVPN is older, "
         "far larger, more configurable, and can be made to look like ordinary HTTPS traffic, which "
         "WireGuard cannot. For a phone, where battery and reconnecting on the move matter, "
         "WireGuard is the better fit. For hiding that a VPN is in use at all, OpenVPN has a tool "
         "WireGuard lacks."),
        ("h2", "The risk that matters: the operator"),
        ("p", "Everything above is about the tunnel. The tunnel ends at a server, and the server "
              "decrypts your traffic, because that is what sending it onward requires. So the safety "
              "question you can actually act on is not \"is WireGuard safe\" but \"what does this "
              "operator keep\". A protocol with proofs behind it carries traffic to a company you "
              "still have to judge."),
        ("p", "NetCloak VPN's answer is short enough to quote in full, and it is the same paragraph on "
              "every page and in the privacy policy:"),
        ("keep",),
        ("p", "The field-by-field version, including what the server holds while a session runs and "
              "who else touches data, is on the <a href=\"/vpn/transparency/\">transparency page</a>. "
              "Read that before you trust any VPN, this one included."),
    ],
}

ARTICLES["/blog/how-netcloak-stays-free/"] = {
    "title": "How a free VPN stays free, and what that costs you · NetCloak",
    "desc": ("Free VPNs are paid for in one of three ways. Which one NetCloak VPN uses, what the ad "
             "company gets, why sessions are timed, not capped, and what you give up."),
    "eyebrow": "Free, explained",
    "h1": "How a free VPN stays free, and what that costs you",
    "lede": ("Servers cost money. When a VPN charges nothing, someone is paying, and you deserve to "
             "know who. Here is the arithmetic for NetCloak VPN, ad company and all."),
    "published": "2026-09-19",
    "og": ("Free, explained", "How a free VPN\nstays free, and\nwhat it costs you.",
           "Three ways free VPNs are paid for. Which one\nwe use, and exactly what the ad company gets."),
    "body": [
        ("p", "Every free VPN is paid for in one of three ways: by selling what it learns about you, "
              "by using the free tier to sell you a paid one, or by showing you ads. NetCloak VPN is paid "
              "for by ads, specifically rewarded video ads you watch to extend a timed session. What "
              "follows is what that means in practice, what the ad company can and cannot see, and "
              "what it costs you in minutes, speed and choice."),
        ("h2", "The three ways, and what each means for you"),
        ("ul", [
            "<strong>Selling data or traffic.</strong> The VPN logs what you do, or rents out your "
            "connection as an exit for other people's traffic, and sells the result. You pay with "
            "the very thing you installed a VPN to protect. This is the model the warnings about "
            "free VPNs are really about.",
            "<strong>Upselling a paid tier.</strong> The free version is deliberately limited, by "
            "data cap, by speed, by server choice, so that the paid version looks better. Honest, "
            "and common, and it means the free tier is designed to disappoint you eventually.",
            "<strong>Ads.</strong> An advertising network pays the operator to show you ads, and the "
            "service is the same for everyone. You pay in attention. What the ad network learns "
            "about you depends entirely on what the app hands it, which is the part worth reading "
            "closely.",
        ]),
        ("h2", "What the warnings get right, and what they leave out"),
        ("p", f'The pages that rank for "are free VPNs safe" say, roughly, that ads mean data '
              f'sharing. <a href="{PROTON_FREE_MONEY}">Proton\'s piece</a> lists targeting you with '
              f'ads first among the ways free VPNs make money; <a href="{NORTON_FREE_SAFE}">Norton\'s'
              f'</a> cites a study of free Android VPN apps as the reason to be careful. They are '
              f'right that an ad-funded app hands something to an ad company. They leave out what, '
              f'and that is the whole difference.'),
        ("p", f'NetCloak VPN uses Google AdMob. When an ad is requested, AdMob receives the device\'s '
              f'advertising ID, which Android lets you '
              f'<a href="{PLAY_AD_ID_HELP}">reset or delete at any time</a>, along with the ordinary '
              f'facts any app request carries, such as the device model and your public address at '
              f'that moment. What AdMob does not receive is anything from inside the VPN tunnel. The '
              f'ad library runs beside the tunnel, not in it; it has no view of the sites you visit '
              f'through NetCloak VPN, and neither do we, because the traffic is encrypted between '
              f'your phone and the server with a key the phone generated. An ad company that gets your advertising ID is an '
              f'ordinary ad-funded app. An ad company that gets your browsing would be the first '
              f'model above wearing the third\'s clothes, and it is not what happens here.'),
        ("h2", "Time, not data: why the unit matters"),
        ("p", "Most free VPNs meter data: two gigabytes a month, ten, whatever the tier allows. You "
              "cannot see a data cap coming. A page loads, a video buffers, and somewhere a counter "
              "you never look at runs out. NetCloak VPN meters time instead. You pick a mode before you "
              "connect, and the app shows a clock:"),
        ("modes",),
        ("p", "A clock is honest in a way a cap is not. You know what forty minutes is. You can plan "
              "around it, and when it runs low the app warns you at fifteen percent and again at "
              "five. Watching a rewarded video adds another block of your mode's length, up to a "
              "ceiling of three hours remaining, and if the ceiling means an extension adds less than "
              "a full block, or nothing, the app says so instead of playing the ad and shrugging. How "
              "often an ad is required is a setting we control remotely, and it can be zero; there "
              "have been stretches where no ad was required at all."),
        ("h2", "What it costs you"),
        ("ul", [
            "<strong>Minutes.</strong> A rewarded video is short, but it is your attention, and you "
            "will watch one every time you extend.",
            "<strong>One server.</strong> Ads pay for one server, in New York. If you are far from "
            "it, your traffic travels far. There is no region picker because there is nothing to "
            "pick.",
            "<strong>Speed on the longest mode.</strong> Marathon buys eighty minutes by running at "
            "the base speed. Sprint runs at four times that and lasts twenty. That is the trade, "
            "stated on the tile before you choose it.",
        ]),
        ("h2", "What it does not cost you"),
        ("ul", [
            "<strong>An account.</strong> There is none. No email, no password, nothing to leak.",
            "<strong>Your browsing.</strong> Not logged, not readable, not sold.",
            "<strong>A surprise.</strong> The clock is on the screen the whole time.",
        ]),
        ("h2", "What Google Play requires of a VPN, in plain words"),
        ("p", f'Google\'s <a href="{PLAY_VPN_POLICY}">policy for VPN apps</a> requires an app that '
              f'uses Android\'s VpnService to say so in its listing, to encrypt traffic from the '
              f'device to the tunnel endpoint, and never to make money by redirecting or manipulating '
              f'other apps\' traffic. NetCloak VPN does the first two and does not do the third. The ads '
              f'are ads on a screen, not something done to your traffic.'),
        ("qa", "Can I trust a free VPN?",
         "Trust the one that tells you what it keeps, for how long, and who else is paid, and then "
         "check that the app matches the words. Distrust any free VPN, this one included, that "
         "answers with adjectives instead."),
        ("qa", "Is there a 100% free VPN?",
         "Yes, in the sense that NetCloak VPN never asks for money and has no paid tier. It is paid for "
         "by ads, and the limit is a clock you can see, not a cap you cannot."),
        ("h2", "What we keep"),
        ("keep",),
        ("p", "The field-by-field version is on the <a href=\"/vpn/transparency/\">transparency page</a>"
              + vpn_text(
                  ", and the session mechanics, including every reason a session can end early, are "
                  "on <a href=\"/vpn/how-it-works/\">how it works</a>.", ".")),
    ],
}

ARTICLES["/blog/which-apps-use-background-data-android/"] = {
    "about": "monitor",
    "title": "How to see which apps use background data on Android · NetCloak",
    "desc": ("Where Android shows the data each app uses, on a Pixel and on a Galaxy, what those "
             "screens leave out, and how to limit background data."),
    "eyebrow": "Background data, explained",
    "h1": "How to see which apps use data in the background on Android",
    "lede": ("Android already counts every app’s data. Here is where to find the count, what it "
             "doesn’t tell you, and what you can change."),
    "published": "2026-12-16",
    "og": ("Background data, explained", "Which apps use data\nin the background?",
           "Where Android shows it, what it leaves out,\nand what you can change."),
    "body": [
        ("p", "Open Android’s settings and look for data usage: there is a screen that lists your "
              "apps by how much data each one used. The names of the menus depend on who made the "
              "phone. That screen gives you totals. It is less help with the question most people "
              "start from, which is what happened while the phone was lying on a table."),
        ("h2", "On a Pixel"),
        ("p", f'Google’s <a href="{PIXEL_DATA_USAGE}">steps for a Pixel</a> are: open Settings, tap '
              f'Network &amp; internet, then SIMs, then App data usage. Pick the period at the top. '
              f'The list below the graph shows how much each app used.'),
        ("h2", "On a Samsung Galaxy"),
        ("p", f'Samsung’s <a href="{GALAXY_DATA_USAGE}">steps for a Galaxy</a> are: open Settings, '
              f'tap Connections, then Data usage, then Mobile data usage or Wi-Fi data usage. Look at '
              f'both. A phone at home moves most of its background data over Wi-Fi, so the mobile '
              f'figure alone can miss it.'),
        ("h2", "What background data is"),
        ("p", "Foreground data is what an app moves while you are using it. Background data is the "
              "rest: mail arriving, photos backing up, a podcast downloading, an app refreshing "
              "itself so that it is ready when you open it. Most of it is work you asked for. A large "
              "number is a reason to look, not proof that something is wrong."),
        ("h2", "What the settings screens leave out"),
        ("ul", [
            "<strong>When it happened.</strong> You get a total for a period. You can’t tell a "
            "steady trickle from one large transfer at 3 am.",
            "<strong>What is usual.</strong> 200 MB means little until you know whether that app "
            "moves 20 or 400 on an ordinary night.",
            "<strong>Last season.</strong> Android deletes its per-app data record after about 90 "
            "days, so there is nothing older to compare with.",
        ]),
        ("p", f'The detail exists underneath. Android <a href="{ANDROID_NETWORK_STATS}">records '
              f'network use in blocks of time</a> and can tell foreground from background. On the '
              f'phones we have tested the blocks are two hours long.'),
        ("h2", "How to limit it"),
        ("ul", [
            f'<strong>Data Saver.</strong> On a Pixel it is under Network &amp; internet. It lets '
            f'<a href="{PIXEL_DATA_SAVER}">most apps get background data only over Wi-Fi</a>, and you '
            f'can exempt an app that needs mobile data.',
            f'<strong>Samsung’s version.</strong> Data saver sits on the Data usage page, next to '
            f'“Allowed networks for apps”, which sets whether an app may use Wi-Fi, mobile data or '
            f'whichever is available.',
            f'<strong>Background use, per app.</strong> On a Pixel, an app’s App battery usage page '
            f'has an <a href="{PIXEL_ADAPTIVE}">“Allow background usage”</a> setting. Google '
            f'recommends keeping it on Optimized.',
        ]),
        ("p", "Every limit has a cost. An app that can’t use data in the background can’t tell you "
              "about a message until you open it. Change one app at a time, and give it a few days."),
        ("qa", "Why does an app use data when I’m not using it?",
         "To sync, back up, download updates and receive notifications. Android batches much of "
         "that work while the phone is idle and lets it through in short windows."),
        ("qa", "Does background data count towards my plan?",
         "Yes, when it goes over mobile data. Over Wi-Fi it doesn’t. Your carrier may also count "
         f'differently from the phone, so <a href="{PIXEL_DATA_USAGE}">Google suggests checking with '
         "the carrier</a> for the figure that matters to your plan."),
        ("h2", "How NetCloak Monitor shows it"),
        ("p", "We make an app for the part the settings leave out. NetCloak Monitor copies Android’s "
              "own record once a day and shows, each morning, which apps used data with the screen "
              "off, in two-hour blocks, next to your usual night. It needs one permission, usage "
              "access, and it has no internet permission. It doesn’t limit or stop any app: a tap "
              "opens Android’s own page for it, and you decide there."),
        ("link", "If the battery is what made you look, read ", "/blog/battery-lower-in-the-morning/",
         "Why is my phone’s battery lower in the morning?", ""),
    ],
}

ARTICLES["/blog/battery-lower-in-the-morning/"] = {
    "about": "monitor",
    "title": "Why is my phone’s battery lower in the morning? · NetCloak",
    "desc": ("What an Android phone does while you sleep: how it saves power, what still runs, how "
             "to find the apps behind a big overnight drop, and what to change."),
    "eyebrow": "Overnight, explained",
    "h1": "Why is my phone’s battery lower in the morning?",
    "lede": ("Because a sleeping phone isn’t off. Some drop is normal. Here is what Android does "
             "overnight, and how to tell an ordinary night from an odd one."),
    "published": "2026-12-16",
    "og": ("Overnight, explained", "Why is my battery\nlower in the morning?",
           "What Android does while you sleep, and how to\ntell an ordinary night from an odd one."),
    "body": [
        ("p", "A phone left unplugged overnight keeps its radios on, checks for messages and lets "
              "apps catch up now and then. All of that uses some battery. What matters is whether "
              "last night’s drop was bigger than your phone’s usual one, and if so, what was "
              "running."),
        ("h2", "What Android does while you sleep"),
        ("p", f'When a phone is unplugged, lying still and has had its screen off for a while, '
              f'Android enters a state called <a href="{ANDROID_DOZE}">Doze</a>. Apps lose network '
              f'access, and their syncs, jobs and ordinary alarms wait. Every so often Android opens '
              f'a short maintenance window, lets the waiting work run, and goes back to sleep. The '
              f'longer the phone lies still, the further apart those windows get.'),
        ("p", f'Apps you rarely open are held back further. Android sorts apps into '
              f'<a href="{ANDROID_STANDBY}">groups by how recently and how often you use them</a>, '
              f'and the less you use one, the less it may run. Phone makers can set their own rules '
              f'for this, so two phones with the same apps can have different nights.'),
        ("h2", "What still runs"),
        ("ul", [
            "<strong>Messages.</strong> An urgent message can wake an app briefly, even in Doze.",
            "<strong>Your alarm clock.</strong> Android leaves Doze shortly before it rings.",
            "<strong>Anything that moves or lights the phone.</strong> Picking it up or turning on "
            "the screen ends Doze, and apps go back to normal until it settles again.",
            "<strong>Apps you have exempted.</strong> If you turned off battery optimization for an "
            f'app, <a href="{PIXEL_ADAPTIVE}">it can run more while you’re not using it</a>.',
        ]),
        ("p", "Charging changes the picture. These limits are for a phone on battery; once it is "
              "plugged in, waiting apps are free to work. A busy night on the charger is often just "
              "the backlog being cleared."),
        ("h2", "How to see what used the battery"),
        ("p", f'Android keeps its own battery figures per app. On a Pixel, '
              f'<a href="{PIXEL_BATTERY_APPS}">open Settings, tap Battery, then Battery usage, then '
              f'View by apps</a>. Look in the morning, before a day’s use is mixed in. Other phones '
              f'have a similar page under Battery, with other names.'),
        ("h2", "Ordinary reasons for a bigger drop"),
        ("ul", [
            f'<strong>A recent update.</strong> Google says a Pixel can '
            f'<a href="{PIXEL_BATTERY_APPS}">use a little more than usual after a software '
            f'update</a>, while it finishes setting up. Give it a few days.',
            f'<strong>A new or reset phone.</strong> The same page says it can take a few weeks for '
            f'the battery to adapt to how you use the phone.',
            f'<strong>The always-on display.</strong> Google lists '
            f'<a href="{PIXEL_BATTERY_LIFE}">turning it off</a> among the ways to make a charge last.',
            "<strong>One app with a lot to do.</strong> A photo backup after a day out, or a large "
            "download, can fill one night and be gone the next.",
        ]),
        ("h2", "What to change, if anything"),
        ("p", "Compare a few nights before you change a setting. One bad night usually has a one-off "
              "cause. If the same app is busy night after night and you rarely open it, open its "
              "page in Android’s settings and check that its battery use is set to Optimized, which "
              "is what Google recommends for all apps. Then watch the next few nights to see whether "
              "it made a difference."),
        ("qa", "How much battery should a phone lose overnight?",
         "There is no single figure. It depends on the phone, the age of the battery, the signal and "
         "your apps. Your own usual night is the better yardstick: a drop well above it is worth a "
         "look, whatever the number."),
        ("h2", "How NetCloak Monitor helps"),
        ("p", "We make an app that keeps that comparison for you. Each morning NetCloak Monitor shows "
              "how far the battery dropped overnight, which apps ran and used data, and the "
              "notifications that arrived, next to your usual night. It doesn’t show battery use per "
              "app, because Android doesn’t give apps that number; the Battery usage page above "
              "does. Android keeps its record of app activity for about 10 days (its documentation "
              f'promises <a href="{ANDROID_USAGE_EVENTS}">only a few</a>); the app copies it once a '
              "day, so last night is still there when you look. It has no internet permission."),
        ("link", "To follow the data instead of the battery, read ",
         "/blog/which-apps-use-background-data-android/",
         "How to see which apps use data in the background on Android", ""),
    ],
}
