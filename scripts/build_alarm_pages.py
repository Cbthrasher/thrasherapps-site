#!/usr/bin/env python3
"""Builds one page per high demand Veeder-Root alarm (19 Dec 2026).

Why: Search Console, 90 days to 17 Dec 2026, shows the TLS-450 page shown 1,180 times for
alarm searches at positions 7 to 10 ("csld rate increase warning", "csld increase rate
warning", "no csld idle time", "auto dial failure veeder root", "veeder root probe out
alarm") but clicked 4 times. The answer sits as one paragraph among 51 alarms on a 110 KB
page. A page that answers exactly one alarm, with the checks as a numbered list, is what
ranks on page one for a question like that, and it is how the fault code pages already win.

The text comes word for word from DropTubeBuilder's ErrorCodes.json (the app's vetted
Veeder-Root data, checked against the manufacturer's manuals), so the site and the app say
the same thing. Change the app data, then run:

    python3 scripts/build_alarm_pages.py
    python3 scripts/build_sitemap.py

It also inserts a marked "Most searched alarms" block after the lead paragraph of the
Veeder-Root code pages and the how to clear guide; safe to run again after any rebuild.
"""

import html
import json
import os
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
REF = SITE / "droptubebuilder" / "reference"
DATA = Path(os.path.expanduser("~/Documents/DropTubeBuilder/ErrorCodes.json"))
APP_URL = "https://apps.apple.com/us/app/id6740597739"
BASE = "https://thrasherapps.com/droptubebuilder/reference/"

CSLD_ABOUT = (
    "CSLD is Continuous Statistical Leak Detection, the console's always on in tank leak test. "
    "Instead of shutting the tank down for a static test, it collects level and temperature readings "
    "during the quiet periods between dispenses and deliveries, and reports a pass or fail against the "
    "0.2 gph monthly standard. Anything that moves the level while the tank should be still, or that "
    "keeps the tank from ever being still, shows up as a CSLD warning."
)

PAGES = [
    {
        "file": "veeder-root-csld-rate-increase-warning.html",
        "code": "CSLD Rate Increase Warning (Tank)",
        "short": "CSLD Rate Increase Warning",
        "title": "CSLD Rate Increase Warning on a Veeder-Root TLS-450: Causes and Fix",
        "h1": "CSLD Rate Increase Warning (Veeder-Root TLS-450 and TLS-450PLUS)",
        "desc": ("What a Veeder-Root CSLD Rate Increase Warning (also searched as CSLD increase rate warning) "
                 "means and the 7 things to check, in order: temperature coefficient, siphon, pump leak back, "
                 "check valve, thermal expansion, Stage II vapour, water. From a fuel tech with 25 years in the field."),
        "consoles": ["TLS-450", "TLS-450 PLUS"],
        "about": CSLD_ABOUT,
        "faq": [
            ("What does CSLD Rate Increase Warning mean on a Veeder-Root console?",
             "Fluid is entering the tank during the continuous statistical leak test at a higher positive rate "
             "than CSLD accepts. Something is putting product back into the tank while it should be idle."),
            ("What is the most common cause of a CSLD Rate Increase Warning?",
             "Start with the temperature coefficient programmed for the product, since a wrong coefficient "
             "produces false rate increases. Then check the siphon on manifolded tanks, the submersible pump "
             "for leak back, and the line check valve."),
        ],
        "related": ["veeder-root-no-csld-idle-time-warning.html", "veeder-root-probe-out-alarm.html"],
    },
    {
        "file": "veeder-root-no-csld-idle-time-warning.html",
        "code": "No CSLD Idle Time Warning (Tank)",
        "short": "No CSLD Idle Time Warning",
        "title": "No CSLD Idle Time Warning (Veeder-Root TLS-450): What to Check",
        "h1": "No CSLD Idle Time Warning (Veeder-Root TLS-450 and TLS-450PLUS)",
        "desc": ("Why a Veeder-Root console posts No CSLD Idle Time, when it clears by itself, and the 6 checks "
                 "in order when it keeps coming back: a large leak, a pump that never stops, line leak tests, "
                 "vapour recovery, the probe and site throughput."),
        "consoles": ["TLS-450", "TLS-450 PLUS"],
        "about": CSLD_ABOUT,
        "faq": [
            ("What does No CSLD Idle Time mean?",
             "The console has not found an idle period on this tank in the last 24 hours, so the continuous "
             "statistical leak test cannot run. It clears by itself once one idle period occurs."),
            ("Why does No CSLD Idle Time keep coming back?",
             "Frequent or constant postings point to a problem. Rule out a very large leak first by stopping "
             "all activity and running a static leak test, then look for a pump that runs continuously from a "
             "defective dispenser or a stuck pump relay."),
        ],
        "related": ["veeder-root-csld-rate-increase-warning.html", "veeder-root-probe-out-alarm.html"],
    },
    {
        "file": "veeder-root-autodial-failed-alarm.html",
        "code": "Autodial Failed Alarm (Contact)",
        "short": "Autodial Failed Alarm",
        "title": "Veeder-Root Autodial Failed Alarm (TLS-450): What to Check",
        "h1": "Autodial Failed Alarm (Veeder-Root TLS-450 and TLS-450PLUS)",
        "desc": ("What a Veeder-Root Autodial Failed alarm (auto dial failure) means and the checks in order: "
                 "the contact's address book settings, the receiver at the far end, the phone line or network, "
                 "and a phone service change at the site."),
        "consoles": ["TLS-450", "TLS-450 PLUS"],
        "about": None,
        "faq": [
            ("What does Autodial Failed mean on a Veeder-Root TLS-450?",
             "The console tried to connect to a remote receiver and could not after the programmed number of "
             "tries. Alarms may not be reaching whoever monitors this site."),
            ("What is the first thing to check for an autodial failure?",
             "The address book settings for that contact, including the modem device number and the phone "
             "number being dialled. Then confirm the receiver at the far end is working and the console has a "
             "dial tone or network path."),
        ],
        "related": ["veeder-root-probe-out-alarm.html", "how-to-clear-veeder-root-alarm.html"],
    },
    {
        "file": "veeder-root-probe-out-alarm.html",
        "code": "Probe Out Alarm (Tank)",
        "short": "Probe Out Alarm",
        "title": "Veeder-Root Probe Out Alarm: Causes and Fix (TLS-350, TLS-450, TLS4)",
        "h1": "Veeder-Root Probe Out Alarm",
        "desc": ("What a Veeder-Root Probe Out alarm means and what to check, in order: sump junction box and "
                 "splices, the probe cable, the console module, probe setup, then swap tests, plus the "
                 "TLS-450PLUS limits for cable length, ground and polarity."),
        "consoles": ["TLS-300", "TLS-350", "TLS-450", "TLS-450 PLUS", "TLS4 / TLS-4i"],
        "about": None,
        "faq": [
            ("What causes a Probe Out alarm on a Veeder-Root console?",
             "The console has lost a probe, a hardware failure in the probe or in the wiring between the probe "
             "and the console. The most common cause is water intrusion, corrosion or loose terminations at the "
             "console or at the junction box in the sump."),
            ("Is the tank monitored while a probe is out?",
             "No. The tank has no automatic release detection until the probe is back. Stick the tank manually "
             "while it is out and record the gap in monitoring."),
        ],
        "related": ["veeder-root-csld-rate-increase-warning.html", "how-to-clear-veeder-root-alarm.html"],
    },
]

CONSOLE_PAGES = {
    "TLS-300": "veeder-root-tls-300.html",
    "TLS-350": "veeder-root-tls-350.html",
    "TLS-450": "veeder-root-tls-450.html",
    "TLS-450 PLUS": "veeder-root-tls-450-plus.html",
    "TLS4 / TLS-4i": "veeder-root-tls4.html",
}

STYLE = """
    .refEntry{background:#fff;border:1px solid #E5E7EB;border-radius:12px;padding:16px 18px;margin:16px 0}
    .refEntry h2{margin:0 0 6px 0;font-size:1.15em}
    .ansLead{font-size:1.06em;background:#EFF6FF;border:1px solid #BFDBFE;border-radius:12px;padding:16px 18px;margin:14px 0;color:#1E3A5F}
    .steps{margin:8px 0 0 0;padding-left:1.4em}
    .steps li{margin:8px 0;line-height:1.5}
    .refCta{background:#0F172A;color:#fff;border-radius:12px;padding:18px;margin:24px 0}
    .refCta a.btn{background:#007AFF;color:#fff;border:0}
    .refCta p{color:#CBD5E1;margin:6px 0 12px}
    .refSiblings{background:#fff;border:1px solid #E5E7EB;border-radius:12px;padding:14px 18px;margin:16px 0}
    .refSiblings strong{display:block;font-size:.78em;font-weight:800;letter-spacing:.05em;text-transform:uppercase;color:#475569;margin-bottom:6px}
    .refSiblings a{display:inline-block;margin:3px 14px 3px 0;font-size:.92em}
    .crumb{font-size:.9em;color:#475569;margin-bottom:6px}
"""

ANALYTICS = ("<!-- Cloudflare Web Analytics --><script defer src='https://static.cloudflareinsights.com/beacon.min.js' "
             "data-cf-beacon='{\"token\": \"b89f3a0b9dd94ecb991c6e31aae799f8\"}'></script><!-- End Cloudflare Web Analytics -->")

LINKS_BEGIN, LINKS_END = "<!-- alarm-pages:begin -->", "<!-- alarm-pages:end -->"
LINK_TARGETS = ["veeder-root-tls-450.html", "veeder-root-tls-450-plus.html", "veeder-root-tls-350.html",
                "veeder-root-tls-300.html", "veeder-root-tls4.html", "how-to-clear-veeder-root-alarm.html",
                "index.html"]


def e(s):
    return html.escape(s, quote=True)


def split_entry(text):
    """Meaning sentences, main checks, and any extra checks the 450PLUS guide adds."""
    meaning, _, action = text.partition(" Action: ")
    extra = []
    marker = "the 450PLUS guide adds: "
    if marker in action:
        action, _, more = action.partition(marker)
        extra = [s.strip() for s in more.rstrip(".").split("; ") if s.strip()]
    steps = [s.strip() for s in action.rstrip(".").rstrip(";").split("; ") if s.strip()]
    return meaning.strip(), steps, extra


def cap(s):
    return s[0].upper() + s[1:] if s else s


def faq_jsonld(page, steps):
    items = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
             for q, a in page["faq"]]
    howto = {
        "@context": "https://schema.org", "@type": "HowTo",
        "name": f"How to troubleshoot a Veeder-Root {page['short']}",
        "step": [{"@type": "HowToStep", "position": i + 1, "text": cap(s) + "."} for i, s in enumerate(steps)],
    }
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": items}
    return ('<script type="application/ld+json">\n' + json.dumps(faq, indent=2) + "\n</script>\n"
            '<script type="application/ld+json">\n' + json.dumps(howto, indent=2) + "\n</script>")


def render(page, text, titles):
    meaning, steps, extra = split_entry(text)
    steps_html = "\n".join(f"          <li>{e(cap(s))}.</li>" for s in steps)
    extra_html = ""
    if extra:
        extra_html = ('      <div class="refEntry"><h2>Extra checks from the TLS-450PLUS guide</h2>\n'
                      '        <ol class="steps">\n'
                      + "\n".join(f"          <li>{e(cap(s))}.</li>" for s in extra)
                      + "\n        </ol>\n      </div>\n")
    about_html = ""
    if page["about"]:
        about_html = ('      <div class="refEntry"><h2>What CSLD is</h2>\n'
                      f'        <p>{e(page["about"])}</p>\n      </div>\n')
    consoles = " ".join(f'<a href="/droptubebuilder/reference/{CONSOLE_PAGES[c]}">{e(c)} alarm codes</a>'
                        for c in page["consoles"])
    related = " ".join(f'<a href="/droptubebuilder/reference/{r}">{e(titles[r])}</a>' for r in page["related"])
    faq_html = "\n".join(f'      <div class="refEntry"><h2>{e(q)}</h2><p>{e(a)}</p></div>' for q, a in page["faq"])
    url = BASE + page["file"]
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="apple-itunes-app" content="app-id=6740597739" />
  <title>{e(page["title"])}</title>
  <meta name="description" content="{e(page["desc"])}" />
  <link rel="canonical" href="{url}" />
  <meta property="og:title" content="{e(page["title"])}" />
  <meta property="og:description" content="{e(page["desc"])}" />
  <meta property="og:url" content="{url}" />
  <link rel="stylesheet" href="/assets/site.css">
  <style>{STYLE}  </style>
{faq_jsonld(page, steps)}
</head>
<body>
  <header class="site-header">
    <div class="container nav">
      <a class="brand" href="/">ThrasherApps</a>
      <nav class="nav-links">
        <a href="/">Home</a>
        <a href="/apps.html">Apps</a>
        <a href="/droptubebuilder/">DropTubeBuilder</a>
        <a href="/droptubebuilder/reference/">Reference</a>
        <a href="/droptubebuilder/support.html">Support</a>
      </nav>
    </div>
  </header>
  <section class="section">
    <div class="container" style="max-width:820px">
      <div class="crumb"><a href="/droptubebuilder/reference/">DropTubeBuilder reference</a> &rsaquo; Veeder-Root</div>
      <h1 class="h2">{e(page["h1"])}</h1>
      <p class="ansLead"><strong>What it means:</strong> {e(meaning)}</p>

      <div class="refEntry"><h2>What to check, in order</h2>
        <ol class="steps">
{steps_html}
        </ol>
      </div>
{extra_html}{about_html}
      <div class="refEntry"><h2>Silencing it does not clear it</h2>
        <p>Acknowledging the alarm at the console only stops the beeper. It stays on the active alarm report until the cause is fixed. <a href="/droptubebuilder/reference/how-to-clear-veeder-root-alarm.html">How to acknowledge and clear a Veeder-Root alarm</a>.</p>
      </div>

{faq_html}

      <div class="refSiblings">
        <strong>Every alarm on these consoles, with the checks in order</strong>
        {consoles}
      </div>
      <div class="refSiblings">
        <strong>Related alarms</strong>
        {related}
      </div>
      <div class="refCta">
        <strong>These notes come from DropTubeBuilder</strong>
        <p>Every Veeder-Root, Gilbarco, Wayne and Franklin code in the app, with the checks in order, plus tank charts and drop tube cuts. It works with no cell signal, because the sites do not have any.</p>
        <a class="btn" href="{APP_URL}">Get DropTubeBuilder on the App Store</a>
      </div>
      <p style="font-size:.85em;color:#475569">Written by a fuel systems technician with 25 years in the field, from Veeder-Root's warnings and alarms troubleshooting guides. ThrasherApps is not affiliated with Veeder-Root; Veeder-Root and TLS are its trademarks. These notes are a field aid, not a substitute for the manufacturer's manuals or your state's rules.</p>
    </div>
  </section>
  <footer class="site-footer">
    <div class="container">
      <div>© 2026 ThrasherApps.com</div>
      <div class="mt-2">
        <a href="/droptubebuilder/">DropTubeBuilder</a> ·
        <a href="/droptubebuilder/privacy.html">Privacy</a> ·
        <a href="/droptubebuilder/terms.html">Terms</a> ·
        <a href="/droptubebuilder/support.html">Support</a>
      </div>
    </div>
  </footer>
{ANALYTICS}
</body>
</html>
"""


def link_block():
    links = "".join(f'<a href="/droptubebuilder/reference/{p["file"]}">{e(p["short"])}</a>' for p in PAGES)
    return (LINKS_BEGIN + '\n      <div class="refSiblings"><strong>Most searched Veeder-Root alarms</strong>'
            + links + '</div>\n      ' + LINKS_END)


def insert_links():
    block = link_block()
    for name in LINK_TARGETS:
        p = REF / name
        if not p.exists():
            print("missing ", name)
            continue
        s = p.read_text(encoding="utf-8")
        s2 = re.sub(r"\n\s*" + re.escape(LINKS_BEGIN) + r".*?" + re.escape(LINKS_END), "", s, flags=re.S)
        s2 = re.sub(r'(<p class="lead">.*?</p>)', lambda m: m.group(1) + "\n      " + block, s2, count=1, flags=re.S)
        if s2 != s:
            p.write_text(s2, encoding="utf-8")
        print(("updated " if s2 != s else "same    ") + name, s2.count(LINKS_BEGIN))


MORE_BEGIN, MORE_END = "<!-- alarm-more:begin -->", "<!-- alarm-more:end -->"
CODE_PAGES = ["veeder-root-tls-450.html", "veeder-root-tls-450-plus.html", "veeder-root-tls-350.html",
              "veeder-root-tls-300.html", "veeder-root-tls4.html"]


def insert_entry_links():
    """Point each matching alarm entry on the code pages at its own page, so Google knows which page leads."""
    for name in CODE_PAGES:
        p = REF / name
        s = p.read_text(encoding="utf-8")
        s2 = re.sub(re.escape(MORE_BEGIN) + r".*?" + re.escape(MORE_END), "", s, flags=re.S)
        n = 0
        for page in PAGES:
            pat = re.compile(r'(<h2[^>]*>' + re.escape(page["short"]) + r'[^<]*(?:<[^>]+>[^<]*)*?</h2>.*?)(</p>)', re.S)
            link = (MORE_BEGIN + f' <a href="/droptubebuilder/reference/{page["file"]}">Full troubleshooting page '
                    f'for the {e(page["short"])}</a>' + MORE_END)
            s2, k = pat.subn(lambda m: m.group(1) + link + m.group(2), s2, count=1)
            n += k
        if s2 != s:
            p.write_text(s2, encoding="utf-8")
        print(("updated " if s2 != s else "same    ") + name, n, "entry links")


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))["Veeder-Root"]
    titles = {p["file"]: p["short"] for p in PAGES}
    titles["how-to-clear-veeder-root-alarm.html"] = "How to clear a Veeder-Root alarm"
    for page in PAGES:
        text = data["TLS-450"][page["code"]]
        out = render(page, text, titles)
        (REF / page["file"]).write_text(out, encoding="utf-8")
        _, steps, extra = split_entry(text)
        print(f"wrote {page['file']}  {len(steps)} checks  {len(extra)} extra")
    insert_links()
    insert_entry_links()


if __name__ == "__main__":
    main()
