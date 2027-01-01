#!/usr/bin/env python3
"""Adds App Store campaign tokens to every App Store button and Smart App Banner (31 Dec 2026).

Question it answers: do people who land on the free information pages go on to download the app?
Before this, none of the store links carried a token, so App Analytics could only say "Web Referrer".

Two labels only, because Apple shows a campaign only after 5 first time downloads from different people:
    site-info  code libraries, state form pages, rule pages, how to guides, the tank chart
    site-app   home page, app lists, product, comparison, support and legal pages
Results: App Store Connect > the app > Analytics > Acquisition > Campaigns.

The provider token came from the Campaign Link generator there; it is the same for every app and is not a secret.
Idempotent, and it corrects a label if a page changes group. Run it after any page builder and add_app_banner.py:
    python3 scripts/add_campaign_links.py          # write
    python3 scripts/add_campaign_links.py --check  # report only, exit 1 if anything is missing
"""
import os
import re
import sys

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PT = "127494176"
APP_PAGES = {"index.html", "support.html", "privacy.html", "terms.html", "crewdashboard.html", "sitelogguide.html"}
HREF = re.compile(r'href="(https://apps\.apple\.com/[^"?#]*/id\d+)(?:\?[^"#]*)?"')
BANNER = re.compile(r'(<meta name="apple-itunes-app" content="app-id=\d+)(?:, affiliate-data=[^"]*)?("[^>]*>)')


def label(rel):
    parts = rel.split(os.sep)
    if len(parts) == 1:
        return "site-app"
    if len(parts) == 2 and (parts[1] in APP_PAGES or parts[1].endswith("-alternative.html")):
        return "site-app"
    return "site-info"


def main():
    check = "--check" in sys.argv
    changed = links = banners = 0
    count = {"site-info": 0, "site-app": 0}
    for root, dirs, files in os.walk(SITE):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("scripts", "node_modules")]
        for f in files:
            if not f.endswith(".html"):
                continue
            p = os.path.join(root, f)
            with open(p, encoding="utf-8", newline="") as fh:
                s = fh.read()
            ct = label(os.path.relpath(p, SITE))
            new, a = HREF.subn(lambda m: f'href="{m[1]}?pt={PT}&amp;ct={ct}&amp;mt=8"', s)
            new, b = BANNER.subn(lambda m: f"{m[1]}, affiliate-data=pt={PT}&amp;ct={ct}&amp;mt=8{m[2]}", new)
            links += a
            banners += b
            if a or b:
                count[ct] += 1
            if new != s:
                changed += 1
                if not check:
                    with open(p, "w", encoding="utf-8", newline="") as fh:
                        fh.write(new)
    print(f"{links} links, {banners} banners; pages: {count}; {'need a change' if check else 'changed'}: {changed}")
    return 1 if check and changed else 0


if __name__ == "__main__":
    sys.exit(main())
