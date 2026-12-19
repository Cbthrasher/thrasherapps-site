#!/usr/bin/env python3
"""Adds a "Crew plans" section to each industry app's page.

Rerunnable: the block sits between crew-seats markers and is replaced in place.
DropTube is left out until its crew update is live: pass --droptube then.
"""
import re, sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
BEGIN, END = "<!-- crew-seats:begin -->", "<!-- crew-seats:end -->"

APPS = {
    # folder: (app name, plan word, who, price line)
    "usttester": ("UST Tester", "Pro", "tester", "Apple shows the price per seat and the total for your seat count before you pay."),
    "fieldwatt": ("FieldWatt", "Pro", "tech", "Each seat is one FieldWatt Pro Annual. Apple shows the total for your seat count before you pay."),
    "storewatt": ("StoreWatt", "Pro", "tech", "Each seat is one StoreWatt Pro Annual. Apple shows the total for your seat count before you pay."),
    "plugwatt": ("PlugWatt", "Pro", "tech", "Each seat is one PlugWatt Pro Annual. Apple shows the total for your seat count before you pay."),
    "rackwatt": ("RackWatt", "Pro", "tech", "Each seat is one RackWatt Pro Annual. Apple shows the total for your seat count before you pay."),
    "loopwatt": ("LoopWatt", "Pro", "tech", "Each seat is one LoopWatt Pro Annual. Apple shows the total for your seat count before you pay."),
    "droptubebuilder": ("DropTube", "Pro", "tech", "Crew seats have their own lower price per tech. Apple shows the total for your seat count before you pay."),
}

def block(name, plan, who, price):
    return f"""{BEGIN}
  <section class="section section--tight" id="crew-plans">
    <div class="container">
      <h2 class="h2">Crew plans: one purchase covers the whole crew</h2>
      <p class="lead">Buy {name} {plan} for every {who} on your team in one purchase, right inside the app, then invite each {who} from the app. No Apple Business account, no license keys, no spreadsheet of logins.</p>
      <div class="grid grid-3 mt-3">
        <div class="card">
          <h3>How to buy</h3>
          <p class="mt-1">Open the {plan} screen, pick how many {who}s (2 to 50) and pay once with your Apple Account. {price}</p>
        </div>
        <div class="card">
          <h3>Invite your {who}s</h3>
          <p class="mt-1">Invite a {who} to a seat, or move a seat to someone else when your crew changes. Each {who} joins with their own Apple Account and keeps their own records on their own iPhone.</p>
        </div>
        <div class="card">
          <h3>What you need</h3>
          <p class="mt-1">Buying and managing seats needs iOS 27.3 or later on the buyer's iPhone. Seats renew yearly, like any subscription, and you manage them in your Apple Account settings.</p>
        </div>
      </div>
    </div>
  </section>
{END}
"""

def anchor(html):
    # Before "More field toolkits" (Watt apps and DropTube) or "For fuel system service techs" (UST Tester).
    for heading in ("More field toolkits", "For fuel system service techs"):
        i = html.find(heading)
        if i != -1:
            return html.rfind('<section class="section section--tight">', 0, i)
    return -1

def main():
    folders = [f for f in APPS if f != "droptubebuilder" or "--droptube" in sys.argv]
    for f in folders:
        p = SITE / f / "index.html"
        html = p.read_text()
        new = block(*APPS[f])
        if BEGIN in html:
            out = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n", lambda m: new, html, flags=re.S)
        else:
            i = anchor(html)
            if i < 0:
                print("no anchor", f); continue
            out = html[:i] + new + "\n  " + html[i:].lstrip()
        print(("same " if out == html else "wrote ") + f)
        if out != html:
            p.write_text(out)

if __name__ == "__main__":
    main()
