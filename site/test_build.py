#!/usr/bin/env python3
"""Build the site both ways, as it reads now and as it will read once NetCloak VPN has closed,
and check both.

    python3 site/test_build.py

Each build goes into a temporary folder (build.py --out=DIR), so the repository is not touched.
`python3 site/build.py --check` is still what proves the committed pages are current. Standard
library only.
"""

from __future__ import annotations

import html
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parent
sys.path.insert(0, str(SITE))
import content as C  # noqa: E402

# Sentences that may only appear while the VPN still runs.
OPEN_ONLY = [
    "closes in", "is closing", "Is Closing", "Closing early", "early January",
    "What happens until then", "what happens until then", "<dt>Until then</dt>",
    "until it closes", "Until the last day",
]
# Never on the site, open or closed: invitations to install the closing VPN, or a promised server.
NEVER = ["Install it", "will come when"]
# Descriptions longer than this are cut off in search results.
DESC_MAX = 160
# These two articles' snippets wait on a decision about the articles themselves.
DESC_EXEMPT = {"/blog/what-is-wireguard/", "/blog/is-wireguard-safe/"}


def build(out: Path, closed: bool) -> None:
    args = [sys.executable, str(SITE / "build.py"), f"--out={out}"]
    if closed:
        args.append("--vpn-closed")
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        raise AssertionError(f"build failed ({'closed' if closed else 'open'}):\n{r.stdout}{r.stderr}")


def pages(root: Path) -> dict[str, str]:
    return {"/" + str(p.relative_to(root)): p.read_text(encoding="utf-8")
            for p in root.rglob("*.html")}


class BothStates(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        tmp = Path(cls._tmp.name)
        cls.open_dir, cls.closed_dir = tmp / "open", tmp / "closed"
        build(cls.open_dir, closed=False)
        build(cls.closed_dir, closed=True)
        cls.open, cls.closed = pages(cls.open_dir), pages(cls.closed_dir)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_both_states_build_the_same_pages(self) -> None:
        self.assertGreater(len(self.open), 20)
        self.assertEqual(sorted(self.open), sorted(self.closed))
        for d in (self.open_dir, self.closed_dir):
            self.assertTrue((d / "favicon.ico").is_file())

    def test_links_resolve_in_both_states(self) -> None:
        for d in (self.open_dir, self.closed_dir):
            r = subprocess.run([sys.executable, str(SITE / "check_links.py"), f"--root={d}"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_closed_state_has_no_future_tense(self) -> None:
        for path, text in self.closed.items():
            for phrase in OPEN_ONLY + NEVER:
                self.assertNotIn(phrase, text, f"{path} still says {phrase!r} once closed")
        self.assertIn("NetCloak VPN has closed.", self.closed["/vpn/index.html"])
        self.assertIn(f"closed on {C.VPN_CLOSED_ON}", self.closed["/index.html"])

    def test_open_state_matches_the_switch(self) -> None:
        vpn = self.open["/vpn/index.html"]
        if C.VPN_CLOSED:
            self.assertEqual(self.open, self.closed)
        else:
            self.assertIn("NetCloak VPN is closing.", vpn)
            self.assertIn("closes in early January 2027", self.open["/index.html"])

    def test_no_install_invitation_or_promised_server(self) -> None:
        for path, text in self.open.items():
            for phrase in NEVER:
                self.assertNotIn(phrase, text, f"{path} says {phrase!r}")

    def test_descriptions_fit_a_search_snippet(self) -> None:
        for state in (self.open, self.closed):
            for path, text in state.items():
                m = re.search(r'<meta name="description" content="([^"]*)">', text)
                url = path.removesuffix("index.html")
                if not m or url in DESC_EXEMPT:
                    continue
                self.assertLessEqual(len(html.unescape(m.group(1))), DESC_MAX, url)

    def test_404_is_not_indexed(self) -> None:
        page = self.open["/404.html"]
        self.assertIn('<meta name="robots" content="noindex">', page)
        self.assertNotIn('rel="canonical"', page)


if __name__ == "__main__":
    unittest.main(verbosity=2)
