#!/usr/bin/env python3
"""Gasboy pages for the DropTubeBuilder reference (7 Dec 2026).

Doug Brickner, a service manager at a fuel contractor, asked for Gasboy in DropTube's code library. DropTube 1.4.1
carries it, and these pages publish the same checklists, because fault code pages are the site's one compounding
search channel. Written by hand around the app's data rather than by build_reference_pages.py, which must not be
run (it would strip the refTop, refSiblings and refCross blocks).

Reads the Gasboy block of DropTube's ErrorCodes.json and writes:
    droptubebuilder/reference/gasboy-error-codes.html          overview: which page, most seen codes
    droptubebuilder/reference/gasboy-atlas-9800-commercial.html
    droptubebuilder/reference/gasboy-atlas-8800-retail.html
    droptubebuilder/reference/gasboy-islander-prime.html
Then run, in this order (all idempotent):
    python3 scripts/build_reference_search.py
    python3 scripts/build_reference_faq.py
    python3 scripts/add_analytics.py
    python3 scripts/add_app_banner.py
    python3 scripts/build_sitemap.py
Facts outside the app data come from Gasboy MDE-4334K (Atlas Start-up and Service Manual, October 2021) and
MDE-5411B (Islander PRIME Installation Manual, February 2020). Nothing here is from general knowledge.
"""
import html
import json
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
REF = SITE / "droptubebuilder" / "reference"
CODES = Path.home() / "Documents" / "DropTubeBuilder" / "ErrorCodes.json"
TEMPLATE = REF / "wayne-ovation.html"
APP = "https://apps.apple.com/us/app/id6740597739"
YEAR = "2026"

def esc(t):
    return html.escape(str(t), quote=False).replace('"', "&quot;")


def natural(k):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", k)]


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def split_entry(text):
    """(summary, [steps]) the same way the app's ErrorCodeParser splits it."""
    if "Action:" in text:
        summary, action = text.split("Action:", 1)
    else:
        summary, action = text, ""
    steps = [s.strip() for s in action.split(";") if s.strip()]
    steps = [s[0].upper() + s[1:] for s in steps]
    return summary.strip(), steps


# ------------------------------------------------------------------ shared page parts, taken from a live page
tpl = TEMPLATE.read_text()
STYLE = tpl[tpl.index("<style>"): tpl.index("</style>") + len("</style>")]
STYLE = STYLE.replace("  </style>", "    .refStep{margin:4px 0 4px 0}\n"
                      "    .refFacts{background:#fff;border:1px solid #E5E7EB;border-radius:12px;padding:14px 18px;margin:16px 0}\n"
                      "    .refFacts h2{font-size:1.05em;margin:0 0 6px 0}\n"
                      "    .refFacts table{border-collapse:collapse;width:100%;font-size:.92em}\n"
                      "    .refFacts td,.refFacts th{border-top:1px solid #E5E7EB;padding:6px 8px;text-align:left;vertical-align:top}\n"
                      "    .refFacts .wrap{overflow-x:auto}\n"
                      "  </style>")
SIB_START = tpl.index('<div class="refToc mt-4"><strong>More reference</strong>')
CROSS = tpl[tpl.index('<div class="refCross">'): tpl.index('<div class="refCta">', tpl.index('<div class="refCross">'))]
CTA = tpl[tpl.index('<div class="refCta">'): tpl.index("</div>", tpl.index('<div class="refCta">') + 300) + 6]
FOOT = tpl[tpl.index('      <p class="mt-3" style="font-size:.85em'):]
FOOT = re.sub(r"<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->\n?", "", FOOT, flags=re.S)

PAGES = {
    "gasboy-atlas-9800-commercial": "Gasboy Atlas 9800 Commercial Error Codes",
    "gasboy-atlas-8800-retail": "Gasboy Atlas 8800 Retail Error Codes",
    "gasboy-islander-prime": "Gasboy Islander PRIME Fault Codes",
    "gasboy-cfn-site-controller-iii": "Gasboy CFN Site Controller III Problems",
    "gasboy-cfn-diagnostic-codes": "Gasboy CFN Diagnostic Error Codes: CRC, DIE, NOR and NB Codes",
    "gasboy-cfn-card-reader-pump-control": "Gasboy CFN Island Card Reader and Pump Control Unit Problems",
    "gasboy-cfn-islander": "Gasboy CFN Islander Problems",
    "gasboy-error-codes": "Gasboy Error Codes: Atlas, CFN and Islander PRIME",
    "fuelmaster-fmu-messages": "FuelMaster FMU Error Messages",
    "fuelmaster-fmlive-unit-messages": "FuelMaster FMLive Unit Message Codes",
    "fuelmaster-pulser-count-problems": "FuelMaster Pulser and Count Problems",
    "fuelmaster-error-codes": "FuelMaster Error Messages and Troubleshooting",
}

def top(text):
    return f"""      <div class="refTop">
        <div class="refTopText">
          <strong>Offline in the app</strong>
          <p>{text}</p>
        </div>
        <a class="btn" href="{APP}">Get DropTubeBuilder on the App Store</a>
      </div>
"""


# Set True once DropTube 1.4.2 (CFN and FuelMaster in the app) is live on the App Store, then rerun.
IN_APP_142 = False
if IN_APP_142:
    TOP = top("The same Gasboy checklists are in DropTubeBuilder's Error Codes library, next to Gilbarco, Wayne, "
              "Veeder-Root, Franklin and FuelMaster, and they work with no signal. Searchable by code number or keyword.")
    TOP_CFN = TOP
    TOP_FM = top("The same FuelMaster checklists are in DropTubeBuilder's Error Codes library, next to Gilbarco, "
                 "Wayne, Gasboy, Veeder-Root and Franklin, and they work with no signal. Searchable by message or keyword.")
else:
    TOP = top("The same Gasboy Atlas and Islander PRIME checklists are in DropTubeBuilder's Error Codes library, next "
              "to Gilbarco, Wayne, Veeder-Root and Franklin, and they work with no signal. CFN and FuelMaster arrive "
              "in the next app update.")
    TOP_CFN = top("These CFN checklists arrive in DropTubeBuilder's Error Codes library in the next app update. Gasboy "
                  "Atlas and Islander PRIME, Gilbarco, Wayne, Veeder-Root and Franklin are in the app today, and they "
                  "work with no signal.")
    TOP_FM = top("These FuelMaster checklists arrive in DropTubeBuilder's Error Codes library in the next app update. "
                 "Gilbarco, Wayne, Gasboy, Veeder-Root and Franklin are in the app today, and they work with no signal.")
CRUMB_GASBOY = '<a href="/droptubebuilder/reference/gasboy-error-codes.html">Gasboy</a>'
CRUMB_FM = '<a href="/droptubebuilder/reference/fuelmaster-error-codes.html">FuelMaster</a>'


def head(title, desc, stem, crumb=CRUMB_GASBOY):
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="apple-itunes-app" content="app-id=6740597739" />
  <title>{esc(title)} | DropTubeBuilder field reference</title>
  <meta name="description" content="{esc(desc)}" />
  <link rel="canonical" href="https://thrasherapps.com/droptubebuilder/reference/{stem}.html" />
  <link rel="stylesheet" href="/assets/site.css">
  {STYLE}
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
    <div class="container">
      <div class="crumb"><a href="/droptubebuilder/reference/">DropTubeBuilder reference</a> · {crumb}</div>
"""


def facts(title, rows=None, paras=None):
    out = [f'      <div class="refFacts">\n        <h2>{esc(title)}</h2>']
    for p in paras or []:
        out.append(f"        <p>{p}</p>")
    if rows:
        out.append('        <div class="wrap"><table>')
        for r in rows:
            cells = "".join(f"<td>{c}</td>" for c in r)
            out.append(f"          <tr>{cells}</tr>")
        out.append("        </table></div>")
    out.append("      </div>")
    return "\n".join(out) + "\n"


def entry(eid, heading, tag, text):
    summary, steps = split_entry(text)
    lines = [f'      <div class="refEntry" id="{eid}">',
             f'        <div class="refTag">{esc(tag)}</div>',
             f'        <h2>{esc(heading)}<a class="refPermalink" href="#{eid}" aria-label="Link to this code" title="Copy a link to this code">#</a></h2>',
             f"        <p>{esc(summary)}</p>"]
    if steps:
        if "Atlas" in tag:
            label = "Checks, most likely cause first"
        elif tag.startswith("FuelMaster"):
            label = "Checks, from Syn-Tech's own documents"
        else:
            label = "Checks, in the order Gasboy's manual gives them"
        lines.append(f'        <div class="refLabel">{label}</div>')
        for i, s in enumerate(steps, 1):
            lines.append(f'        <p class="refStep">{i}. {esc(s)}</p>')
    lines.append("      </div>")
    return "\n".join(lines) + "\n"


def siblings(current):
    """Every DropTube reference page except this one, the Gasboy ones included."""
    links = []
    for f in sorted(REF.glob("*.html")):
        if f.name in ("index.html", f"{current}.html"):
            continue
        stem = f.stem
        if stem in PAGES:
            t = PAGES[stem]
        else:
            m = re.search(r"<h1[^>]*>(.*?)</h1>", f.read_text(), re.S)
            t = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else stem
        links.append((t, f"/droptubebuilder/reference/{f.name}"))
    for stem, t in PAGES.items():
        if stem != current and not (REF / f"{stem}.html").exists():
            links.append((t, f"/droptubebuilder/reference/{stem}.html"))
    links.sort(key=lambda x: x[0].lower())
    body = "\n".join(f'        <a href="{u}">{esc(t)}</a>' for t, u in links)
    return f'      <div class="refSiblings">\n        <strong>More in the DropTubeBuilder reference</strong>\n{body}\n      </div>\n'


def more_reference(current):
    block = siblings(current).replace('<div class="refSiblings">\n        <strong>More in the DropTubeBuilder reference</strong>',
                                      '<div class="refToc mt-4"><strong>More reference</strong><br>')
    return block


SOURCE_ATLAS = ("Source: Gasboy MDE-4334K, Atlas Start-up and Service Manual, Commercial and Retail Series "
                "(October 2021): the error code lists on pages 4-28 and 4-44, and Table 4 on pages 7-7 and 7-8, "
                "which ranks the causes of each code from A, most likely, to D. Board test points, LEDs, fuses and "
                "switch settings come from sections 4 and 5 of the same manual.")
SOURCE_PRIME = ("Source: Gasboy MDE-5411B, Islander PRIME Installation Manual (February 2020, software 6.4.410.XX), "
                "section 8, Troubleshooting, Tables 23 to 29. Each fault lists the manual's probable causes and checks "
                "in the order the manual gives them.")


def page(stem, title, desc, lead, intro, body_entries, source, faq=None, top_block=None, crumb=CRUMB_GASBOY):
    hd = head(title, desc, stem, crumb)
    if faq:
        ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
            indent=2, ensure_ascii=False)
        hd = hd.replace("</head>", "<!-- gasboy-faq (scripts/build_gasboy_pages.py) -->\n"
                        f'<script type="application/ld+json">\n{ld}\n</script>\n</head>')
    out = [hd,
           f'      <h1 class="h2">{esc(title)}</h1>\n',
           f'      <p class="lead">{lead}</p>\n',
           top_block or TOP, intro,
           f'      <p style="font-size:.85em;color:#475569">{esc(source)}</p>\n']
    if body_entries:
        toc = "\n".join(f'        <a href="#{e[0]}">{esc(e[1])}</a>' for e in body_entries)
        out.append(f'      <div class="refToc mt-3"><strong>On this page</strong><br>\n{toc}\n      </div>\n')
        out.append("      " + CTA.strip() + "\n")
        for eid, heading, tag, text in body_entries:
            out.append(entry(eid, heading, tag, text))
    out.append(more_reference(stem))
    out.append(siblings(stem))
    out.append("      " + CROSS.strip() + "\n")
    out.append("      " + CTA.strip() + "\n")
    out.append(FOOT)
    (REF / f"{stem}.html").write_text("".join(out))
    return len(body_entries)


data = json.load(open(CODES))["Gasboy"]

# ------------------------------------------------------------------ Atlas 9800 commercial
c9800 = data["Atlas 9800 commercial"]
ents = [(slug(k), k, "Gasboy · Atlas 9800 commercial", c9800[k]) for k in sorted(c9800, key=natural)]
intro = facts("How the 9800 shows a code", paras=[
    "Atlas 9800 series commercial pumps and dispensers (9820, 9840, 9850, 9852, 9853, the K models, and the DEF "
    "and E85 versions) show a two or three digit code at the left of the LCD when a sale ends any way other than "
    "the handle being turned off. The code shows for 2 seconds, alternating with 5 seconds of the last sale "
    "amount, until the next sale starts.",
    "Online to a CFN or TopKAT system, the code is also sent back with the completed transaction, so the site "
    "controller's transaction record shows it too. Codes 554 to 994 come from DEF and E85 units with electronic "
    "calibration. After a 993, no new sale starts until the code is cleared.",
    "Before any reset: a Master Reset (cold start) erases programming, configuration and totals. Gasboy says not "
    "to reset first, because it hides what the LEDs and voltages would show. Record everything, read the LEDs, "
    "measure, then reset if the checklist says so.",
]) + facts("9800 CPU jumpers and switches (M06333 CPU, earlier CPU in brackets)", rows=[
    ["<strong>Setting</strong>", "<strong>Jumper or switch</strong>", "<strong>Positions</strong>"],
    ["Baud rate", "JP1 (SW1-1)", "Open is 9600, used by Atlas PRIME, CFN PLUS and TopKAT PLUS; jumpered is 1200"],
    ["Mode", "JP2 (SW1-2)", "Jumpered is standalone, including pulse output; open is online through RS-485"],
    ["Leak detector delay", "JP3, JP4 (SW1-3, SW1-4)", "Both jumpered 0 seconds (suction pumps must be 0); JP3 only 4 s; JP4 only 5 s; both open 6 s"],
    ["Hose pressurization", "JP5 (SW1-5)", "Jumpered enabled; ignored for US gallons, which always pressurize"],
    ["Authorization", "JP6 (SW1-6)", "Jumpered needs 115/230 VAC on the control feed to run (Series 1000, TopKAT mechanical, non Gasboy systems); open ignores it"],
    ["Electronic totals", "JP7 (SW1-7)", "Open for normal operation; jumpered lets the totals be reset"],
    ["Pump disable detection", "JP8 (SW1-8)", "Open enables it, for CFN only; jumpered disables it, required for Atlas PRIME, TopKAT PLUS, Fleet Plus and standalone"],
    ["Address or pulse rate", "SW2-1 to SW2-4", "Online: the RS-485 address. Standalone: pulse output rate, and SW2-4 is the 4 minute 15 second no pulse timeout"],
], paras=["Change switches with power off. The CPU reads them only at power up."]) + facts(
    "9800 power supply at a glance (M15579A001)", rows=[
    ["<strong>LED</strong>", "<strong>Lit means</strong>", "<strong>Fuse</strong>"],
    ["D8", "24 VDC into the 5 and 7.5 volt regulators", "FB1, 4 A"],
    ["D6", "5 VDC at P1, CPU power", "F1, 2 A"],
    ["D5", "7.5 VDC at P2, backlights and electro mechanical totalizers", "F2, 2 A"],
    ["D3", "24 VDC at P5, DEF meter interface or E85 valve interface", "FB1, 4 A"],
    ["D4", "24 VDC at P6, Atlas PRIME panel side A", "FB1, 4 A"],
    ["D7", "24 VDC at P4, HIP2 or OrCU", "FB1, 4 A"],
], paras=["Test points on the DC to DC converter (M15321A001), all to TP3: TP1 24 VDC in, TP2 5 VDC control, "
          "TP4 24 VDC regulator input, TP5 5 VDC to the CPU, TP6 7.5 VDC. Below 22 VDC in, the power fail signal "
          "drops and every output shuts off 150 milliseconds later."])
n1 = page("gasboy-atlas-9800-commercial", PAGES["gasboy-atlas-9800-commercial"],
          f"Gasboy Atlas 9800 commercial error codes 01 to 994, {len(ents)} entries: power failure 55, pulser error "
          "56, timed out 57, limit cutoff 58, DEF calibration 993. Each with Gasboy's ranked causes, test points and fixes.",
          f"Every error code the Gasboy Atlas 9800 commercial series shows, {len(ents)} entries, each written as a "
          "repair checklist in the order Gasboy's own troubleshooting table ranks the causes.",
          intro, ents, SOURCE_ATLAS)

# ------------------------------------------------------------------ Atlas 8800 retail
c8800 = data["Atlas 8800 retail"]
ents = [(slug(k), k, "Gasboy · Atlas 8800 retail", c8800[k]) for k in sorted(c8800, key=natural)]
intro = facts("Reading an 8800", paras=[
    "Atlas 8800 series retail electronic pumps and dispensers talk to the POS over Gasboy's two-wire loop. Side A "
    "is the J-box opening side; side B is opposite. Codes 23 to 42 mostly report that programming changed and "
    "clear with a power cycle; the rest point at hardware.",
    "Programming: with both sides idle and the nozzles in their boots, press F1 on the Manager Keypad. There are "
    "three levels, each with its own PIN, and programming takes the unit off line from the POS until you leave it. "
    "Command Code 8 shows the software version.",
]) + facts("Command codes the checklists refer to", rows=[
    ["<strong>Code</strong>", "<strong>What it sets</strong>"],
    ["CC1", "PPU (prices)"],
    ["CC2", "Two-wire, standalone or pulse output mode (1 is two-wire, 2 is pulse output)"],
    ["CC6", "Memory Clear, only for error codes 31 and 35 (6, Enter, 1, Enter)"],
    ["CC7", "Totals input, after a Master Reset or Memory Clear"],
    ["CC10", "System configuration: FC1 unit type, FC11 pre select timeout, FC12 pump timeout (0 none, 1 is 5 s up to 8 is 120 s), FC13 slowdown, FC16 beeper timeout, FC19 lamp (leak detector) test"],
    ["CC11", "Grade assignment, done at the console"],
    ["CC12", "Pump program: FC1 two-wire pump ID, FC2 cash or credit, FC3 side exists, FC4 PPU options"],
    ["CC13", "PIN code change"],
    ["CC17", "FC1 conversion factor (1 US gallons, 2 Imperial gallons, 3 liters), FC2 Master Reset"],
    ["CC18", "Pulse output options"],
]) + facts("Board LEDs and supplies", rows=[
    ["<strong>Where</strong>", "<strong>What it tells you</strong>"],
    ["Pump controller T20092, CR-1", "On: two-wire feed wires reversed"],
    ["Pump controller T20092, CR-2", "Blinking: transmitting to the POS"],
    ["Pump controller T20092, CR-4", "Blinking: receiving from the POS"],
    ["Pump controller T20092, CR-3", "On: CPU running"],
    ["Pump interface T18994", "Takes 24 VAC in, makes 14 VDC for the handle switches and 150 VDC for the pulsers, switches 120 VAC to the valves and STP signals, and gets 5 VDC from the pump controller"],
], paras=["Master Reset: record totals and programming, isolate the unit at the D-Box, power off, jump JP-1B on the "
          "side A main display, power up and wait for code 40, remove the jump jack, reprogram, and bring it back on "
          "line at the D-Box."])
n2 = page("gasboy-atlas-8800-retail", PAGES["gasboy-atlas-8800-retail"],
          f"Gasboy Atlas 8800 retail error codes 10 to 44, {len(ents)} entries: pulser fail 20 and 21, totals data "
          "31, configuration 35, master reset 40, handle up 44. Ranked causes, command codes and board LEDs.",
          f"Every error code the Gasboy Atlas 8800 retail series shows, {len(ents)} entries, each written as a "
          "repair checklist in the order Gasboy's own troubleshooting table ranks the causes.",
          intro, ents, SOURCE_ATLAS)

# ------------------------------------------------------------------ Islander PRIME
QUESTION = {
    "System down": "Why is the Islander PRIME screen blank with no input?",
    "Pump does not fuel": "Why won't the pump fuel on an Islander PRIME?",
    "Nozzle lift not seen": "Why doesn't SiteOmat see the nozzle lift?",
    "Motor runs, no fuel": "Why does the pump motor run but no fuel comes out?",
    "Volume stays zero": "Why does the volume stay at zero while fueling?",
    "Fuels without control": "Why does the pump fuel without authorization?",
    "Card, key or tag refused": "Why is a card, key or tag refused?",
    "OrPAY1000 display blank": "Why is the OrPAY1000 display blank?",
    "OrPAY1000 no communication": "What does No Communication on the OrPAY1000 mean?",
    "No host communication": "What does No Host Communication on the OrPAY1000 mean?",
    "Card not read": "Why won't the OrPAY1000 read cards?",
    "RFID tag not read": "Why won't the OrPAY1000 read RFID tags?",
    "Keypad does not respond": "Why doesn't the OrPAY1000 keypad respond?",
    "All pumps show warning": "Why does every pump show a warning in SiteOmat?",
    "All tanks show warning": "Why does every tank show a warning in SiteOmat?",
    "FHO cannot reach station": "Why can't Fleet Head Office reach the station?",
    "Vehicles not read": "Why aren't vehicles read at the nozzle?",
    "Printer does not print": "Why won't the Islander PRIME receipt printer print?",
    "FuelPoint does not power up": "Why won't the FuelPoint terminal power up?",
}
prime = data["Islander PRIME fleet"]
ORDER = list(QUESTION)
ents = [(slug(k), QUESTION.get(k, k), "Gasboy · Islander PRIME", prime[k])
        for k in sorted(prime, key=lambda k: ORDER.index(k) if k in ORDER else 99)]
intro = facts("How Islander PRIME reports a fault", paras=[
    "Islander PRIME is Gasboy's fleet fuel management terminal, built on Orpak's ForeHB controller. It does not "
    "show numbered error codes; faults show as symptoms at the terminal, in the SiteOmat Status screens, or in "
    "Fleet Head Office (FHO). Find the symptom below and work the checks in order.",
    "The parts the checklists name: SiteOmat (site controller software), FHO (the head office web system), "
    "OrPAY1000 (outdoor payment terminal with card, RFID and EMV readers), nOrCU (controller unit), MPI-C "
    "(mechanical pump interface board with Control, In Use and Call LEDs), the LAN to 3x 485 CommVerter (pump "
    "communication board), the 5 port LAN switch, and the bypass switch that lets a pump run without the system.",
    "Bypass on means the pump runs uncontrolled, so turn it off again after any test that uses it.",
])
n3 = page("gasboy-islander-prime", PAGES["gasboy-islander-prime"],
          f"Gasboy Islander PRIME fleet terminal troubleshooting, {len(ents)} faults: system down, pump will not "
          "fuel, card or tag refused, OrPAY1000 no communication, volume stays zero. Gasboy's causes and checks in order.",
          f"Islander PRIME faults show as symptoms rather than numbers. {len(ents)} of them, each with the checks "
          "from Gasboy's own troubleshooting tables, in the order the manual gives them.",
          intro, ents, SOURCE_PRIME)

# ------------------------------------------------------------------ CFN Series
SOURCE_CFN = ("Source: Gasboy C01759, CFN Diagnostic Manual for Site Controller I, II and III, Islander and "
              "Islander II (Rev. 03/19/04): the problems tables in sections 4 (Island Card Reader), 6 (Pump Control "
              "Unit), 12 (Site Controller III) and 13 (CFN Islander), and Gasboy MDE-4479, CFN III Quick Reference "
              "v3.4 (August 2005), pages 19 to 22. Checks follow the order the manual's tables give them.")
CFN_ABOUT = ("CFN is Gasboy's fleet and commercial fuel control system: a site controller (SC I, SC II, or the "
             "PC based Site Controller III running CFN3) on RS-485 loops to Island Card Readers, pump control "
             "units, consoles and tank monitors. The Islander combines the site controller and the reader in "
             "one island post.")


def cfn_page(stem, key, title, desc, lead, intro, keyorder=None):
    c = data[key]
    keys = keyorder(c) if keyorder else list(c)
    ents = [(slug(k), k, f"Gasboy · {key}", c[k]) for k in keys]
    return page(stem, title, desc, lead, intro, ents, SOURCE_CFN, top_block=TOP_CFN), c


n_sc3, sc3 = cfn_page(
    "gasboy-cfn-site-controller-iii", "CFN Site Controller III", PAGES["gasboy-cfn-site-controller-iii"],
    "Gasboy CFN Site Controller III troubleshooting: SCIII Dual RAM is not working, Read timeout inctl outctl, "
    "island and console loop down, battery LED DL2, Comm CPU LED count. Switches, jumpers and part numbers.",
    "Site Controller III problems from Gasboy's CFN Diagnostic Manual, each with the checks in the order the "
    "manual gives them, plus the Comm CPU board LED count that shows where a power up stopped.",
    facts("About Site Controller III", paras=[CFN_ABOUT,
        "On the Site Controller III the controller is a board set (C07077, memory and comm) inside a PC. The "
        "PC address switch S2 on the SC Comm CPU defaults to D0000 (1 and 4 closed, 2 and 3 open) and must match "
        "SC3.INI. Loop 1 and loop 2 are island loops, loop 3 is the console (POS) loop."]) +
    facts("SC III switches and jumpers the checklists use", rows=[
        ["<strong>Where</strong>", "<strong>Setting</strong>"],
        ["SC Comm CPU, S2", "PC address of the Dual RAM, default D0000"],
        ["SC Comm CPU, K6", "Loop 1 wiring, default 4 wire (pins 2 and 3)"],
        ["SC Comm CPU, K7", "Loop 2 wiring, default 2 wire (pins 1 and 2), only for Tokheim DPTs"],
        ["SC Comm CPU, K3", "Power fail jumper, 3 positions"],
        ["SC Comm CPU, S3-4", "Up (open) is the default sign on"],
        ["SC Memory I/O, S1", "All closed for normal running: 1 boot to OS, 2 normal (not debug), 3 monitor to PC, 4 no monitor to port 1"],
        ["SC Memory I/O, S2", "1 battery B1 enabled (default), 2 battery B2 external, at least one closed"],
    ]))
n_diag, diagc = cfn_page(
    "gasboy-cfn-diagnostic-codes", "CFN diagnostic codes", PAGES["gasboy-cfn-diagnostic-codes"],
    "Gasboy CFN PRINT DIAGNOSTICS error codes: CRC, DIE, NOR, PIN, RDE and NB0 to NBE for consoles, card "
    "readers, pump control units and tank monitors. What each means and what to check.",
    "The device error codes a CFN site controller prints with PRINT DIAGNOSTICS;A, what each one means for "
    "the console, card reader, pump control unit or tank monitor, and what to check.",
    facts("Reading PRINT DIAGNOSTICS;A", paras=[CFN_ABOUT,
        "PRINT DIAGNOSTICS;A lists error counts for each device on the loops. CRC, DIE, NOR, PIN and RDE are "
        "errors in messages from a device to the site controller. NB codes are negative acknowledgements: NB3 "
        "to NBA from consoles and readers, NB0 to NBE from pump control units. The same NB number can mean "
        "different things on different devices, so each entry gives the meaning per device. Run the command "
        "twice a few minutes apart: a count that is climbing matters more than an old total."]),
    keyorder=lambda c: ["CRC", "DIE", "NOR", "PIN", "RDE"] + sorted(k for k in c if k.startswith("NB")))
n_icr, icrc = cfn_page(
    "gasboy-cfn-card-reader-pump-control", "CFN card reader and pump control",
    PAGES["gasboy-cfn-card-reader-pump-control"],
    "Gasboy CFN Island Card Reader and pump control unit problems: ICR dead, OUT OF SERVICE, BAD CARD, READ "
    "ERROR, constant beeping, pump will not reset, wrong quantity. Voltages, LEDs, self tests.",
    "Island Card Reader and pedestal pump control unit problems from Gasboy's CFN Diagnostic Manual, with "
    "the voltages, LEDs, self tests and settings to check, in the manual's order.",
    facts("Island Card Reader and pump control unit", paras=[CFN_ABOUT,
        "ICR self tests the checklists use: 6 keypad, 7 card reader, 8 address. L1 and L2 on the reader terminal "
        "CPU board flash with loop traffic. The pedestal pump control unit (PPC) switches the pump through SUB, "
        "SLOW and FAST relays and reads the pulser on TBP of the PPC I/O board; the override switch has MAN and "
        "ON positions, and the PPC cannot count more than 30,000 pulses a minute."]))
n_isl, islc = cfn_page(
    "gasboy-cfn-islander", "CFN Islander", PAGES["gasboy-cfn-islander"],
    "Gasboy CFN Islander and Islander II problems: system dead, OUT OF SERVICE, MODULE ERROR 14, sign on "
    "refused, battery failure, files reconstructed, remote polling, keys not read.",
    "CFN Islander and Islander II problems from Gasboy's CFN Diagnostic Manual, with the checks in the order "
    "the manual gives them.",
    facts("About the CFN Islander", paras=[CFN_ABOUT,
        "Islander I and Islander II put a site controller CPU and memory board in the island post. The CPU board "
        "DC input is P8 on Islander I and P9 on Islander II. Islander II boots from a PCMCIA card in the E: slot "
        "(the right hand slot). Poll and back up all data before replacing a memory board or batteries."]))

# ------------------------------------------------------------------ FuelMaster
fm = json.load(open(CODES))["FuelMaster"]
SOURCE_FM = ("Source: Syn-Tech Systems, FuelMaster FM-011 Site Operations Manual, Section VIII, Error Messages "
             "and Troubleshooting; FMLive Unit Messages v10.12; Product Bulletin PB-174, Pulse Characteristics and "
             "Troubleshooting (June 2023). FuelMaster is a Syn-Tech Systems product, not a Gasboy one.")
FM_ABOUT = ("FuelMaster is Syn-Tech Systems' fleet fuel management system: the FMU (fuel management unit, such as "
            "the FMU 2500 Classic and Plus, 3000 and 3500) at the island, ProKee and AIM2 vehicle ID, and the "
            "FuelMaster or FMLive software at the office. Syn-Tech's Customer Satisfaction Center is 1 800 888 9136 "
            "extension 2.")


def fm_page(stem, key, title, desc, lead, intro, keyorder=None):
    c = fm[key]
    keys = keyorder(c) if keyorder else list(c)
    ents = [(slug(k), k, f"FuelMaster · {key}", c[k]) for k in keys]
    return page(stem, title, desc, lead, intro, ents, SOURCE_FM, top_block=TOP_FM, crumb=CRUMB_FM), c


n_fmu, fmu = fm_page(
    "fuelmaster-fmu-messages", "FMU 2500 display messages", PAGES["fuelmaster-fmu-messages"],
    "FuelMaster FMU error messages: UNABLE TO CORRECTLY READ KEY, UNAUTHORIZED KEY, ODOMETER TOO HIGH, HOSE HAS "
    "BEEN SHUT DOWN, CONFIGURATION ERROR SYSTEM SHUTDOWN, memory full. Causes and fixes.",
    "The messages a FuelMaster FMU shows on its display, from Syn-Tech's Site Operations Manual, with the "
    "causes Syn-Tech lists and what to do about each.",
    facts("How the FMU reports a problem", paras=[FM_ABOUT,
        "The FMU shows its messages on the LCD between asterisks and logs errors on the site printer. "
        "SYSTEM &gt; REPORTS &gt; ERR LOG prints the last 64 errors in the System Error category. CONFIGURATION ERROR at power up asks for code 3A3; "
        "always answer NO at RESET CONFIGURATION DATA so it keeps the site setup."]))
n_live, live = fm_page(
    "fuelmaster-fmlive-unit-messages", "FMLive unit messages", PAGES["fuelmaster-fmlive-unit-messages"],
    "FuelMaster FMLive unit message codes: POSITION_ZERO_QUANTITY_SHUTDOWN, DISPENSER_ERROR, SUPERCAP_BAD, "
    "PRINTER_FAIL, AUTH_UNAUTHORIZED codes. Severity and Syn-Tech's troubleshooting steps.",
    "The message codes a FuelMaster unit sends to FMLive, with Syn-Tech's severity and troubleshooting steps. "
    "Messages Syn-Tech marks informational only are left out.",
    facts("Reading FMLive messages", paras=[FM_ABOUT,
        "Each message has a code, a severity (most, moderate or least) and the unit or fueling position it came "
        "from. Positions can be disabled and reenabled only from FMLive. Front panel shortcuts the steps use: D "
        "for Diagnostics, then K for the ProKee reader, R for a test receipt, or T for Management Access."]))
n_pulse, pulse = fm_page(
    "fuelmaster-pulser-count-problems", "Pulser and count problems", PAGES["fuelmaster-pulser-count-problems"],
    "FuelMaster pulser troubleshooting: no counts, counts during reset, false pulses and pulse filtering, divide "
    "rate, quantity limit overrun, pullup resistor. Counts Test steps and the numbers to judge by.",
    "Pulse problems on FuelMaster FMUs, from Syn-Tech's PB-174 bulletin: how to prove the FMU, the pulser and "
    "the wiring with a Counts Test, and the numbers that matter.",
    facts("Pulser inputs at a glance", rows=[
        ["<strong>Item</strong>", "<strong>Value</strong>"],
        ["Pulser connectors, Pedestal I/O Board", "J4 positions 1 and 2, J6 positions 3 and 4, J5 positions 5 and 6, J7 positions 7 and 8"],
        ["Pins per connector", "Two +12V, two P (pulse in), two OK (DC pump handle detect), one 0V"],
        ["Pulse detect", "6 to 14 VDC, at least 6 mA, dropping below 6 mA between pulses"],
        ["+12V supply", "1 amp maximum, live whenever the FMU is on"],
        ["Pulse filtering on", "9,000 pulses a minute maximum, 4 ms minimum pulse width"],
        ["Pulse filtering off", "120,000 or more pulses a minute, 0.5 ms minimum pulse width"],
        ["Pullup resistor", "330 ohm 1 watt standard, 220 or 470 ohm where the maker says"],
        ["Largest transaction", "65,000 units"],
    ], paras=[FM_ABOUT]))

# ------------------------------------------------------------------ overview
def line(stem, code, d):
    s, _ = split_entry(d)
    return f'<a href="/droptubebuilder/reference/{stem}.html#{slug(code)}"><strong>{esc(code)}</strong></a> {esc(s)}'


rows9 = [[line("gasboy-atlas-9800-commercial", k, c9800[k])] for k in ("55", "56", "57", "58", "993")]
rows8 = [[line("gasboy-atlas-8800-retail", k, c8800[k])] for k in ("11", "20", "21", "31", "35", "40", "44")]
rowsP = [[f'<a href="/droptubebuilder/reference/gasboy-islander-prime.html#{slug(k)}"><strong>{esc(QUESTION[k])}</strong></a>']
         for k in ("System down", "Pump does not fuel", "Card, key or tag refused", "Volume stays zero", "All pumps show warning")]
intro = facts("Which page is yours", rows=[
    ["<strong>On the equipment</strong>", "<strong>Page</strong>"],
    ["Atlas 9800 series commercial pump or dispenser (9820, 9840, 9850, 9852, 9853, K models, DEF, E85): two or three digit code on the LCD after a sale ends",
     f'<a href="/droptubebuilder/reference/gasboy-atlas-9800-commercial.html">Atlas 9800 commercial, {n1} codes</a>'],
    ["Atlas 8800 series retail electronic pump or dispenser on a two-wire POS: code on the display",
     f'<a href="/droptubebuilder/reference/gasboy-atlas-8800-retail.html">Atlas 8800 retail, {n2} codes</a>'],
    ["Islander PRIME fleet terminal, SiteOmat or Fleet Head Office: a symptom, not a number",
     f'<a href="/droptubebuilder/reference/gasboy-islander-prime.html">Islander PRIME, {n3} faults</a>'],
    ["CFN Site Controller III (PC with CFN3): error at CFN3 start up, loops down, battery LED, Comm CPU LEDs",
     f'<a href="/droptubebuilder/reference/gasboy-cfn-site-controller-iii.html">CFN Site Controller III, {n_sc3} problems</a>'],
    ["CFN PRINT DIAGNOSTICS;A printout: CRC, DIE, NOR, PIN, RDE or an NB code against a device",
     f'<a href="/droptubebuilder/reference/gasboy-cfn-diagnostic-codes.html">CFN diagnostic codes, {n_diag} codes</a>'],
    ["CFN Island Card Reader or pedestal pump control unit: OUT OF SERVICE, BAD CARD, pump will not reset, wrong quantity",
     f'<a href="/droptubebuilder/reference/gasboy-cfn-card-reader-pump-control.html">CFN card reader and pump control, {n_icr} problems</a>'],
    ["CFN Islander or Islander II island post",
     f'<a href="/droptubebuilder/reference/gasboy-cfn-islander.html">CFN Islander, {n_isl} problems</a>'],
], paras=["Atlas checklists put the most likely cause first, the order Gasboy's own troubleshooting tables rank "
          "them. Islander PRIME and CFN checklists follow the order Gasboy's manuals give. All of them give the "
          "numbers to judge by: test point voltages, LED meanings, fuse sizes, switch and jumper settings, menu "
          "codes and part numbers.",
          'FuelMaster is a Syn-Tech Systems product, not Gasboy: see <a href="/droptubebuilder/reference/fuelmaster-error-codes.html">FuelMaster error messages</a>.'])
intro += facts("Atlas 9800 codes seen most", rows=rows9)
intro += facts("Atlas 8800 codes seen most", rows=rows8)
intro += facts("Islander PRIME faults seen most", rows=rowsP)
rowsC = [[line("gasboy-cfn-diagnostic-codes", k, diagc[k])] for k in ("CRC", "DIE", "NOR", "RDE", "NBD")]
rowsC += [[line("gasboy-cfn-card-reader-pump-control", k, icrc[k])] for k in ("OUT OF SERVICE on the ICR", "BAD CARD or READ ERROR")]
rowsC += [[line("gasboy-cfn-site-controller-iii", k, sc3[k])] for k in ("SCIII Dual RAM is not working", "Read timeout, inctl outctl")]
intro += facts("CFN codes and problems seen most", rows=rowsC)
intro += facts("Before you reset anything", paras=[
    "A Master Reset on an Atlas erases programming, configuration and totals. Gasboy warns against resetting as a "
    "first step because it hides what the LEDs and voltages would have shown, and says repeated resets mean a "
    "hardware or software fault. Record totals and settings, read the LEDs, take the measurements, then reset only "
    "where the checklist calls for it.",
])
page("gasboy-error-codes", PAGES["gasboy-error-codes"],
     "Gasboy error codes for Atlas 9800 and 8800 dispensers, CFN Site Controller III, Island Card Readers, pump "
     "control units and Islanders, and Islander PRIME. What each means and what to check, from Gasboy's manuals.",
     f"Gasboy Atlas dispenser codes, CFN site controller and island problems and Islander PRIME faults, "
     f"{n1 + n2 + n3 + n_sc3 + n_diag + n_icr + n_isl} in all, written for the technician on site: what it means "
     "and the checks in order, from Gasboy's own manuals.",
     intro, [], SOURCE_ATLAS + " " + SOURCE_PRIME + " " + SOURCE_CFN, faq=[
    ("Where does a Gasboy Atlas show its error code?",
     "An Atlas 9800 commercial unit shows a two or three digit code at the left of the LCD for 2 seconds, "
     "alternating with 5 seconds of the last sale amount, until the next sale starts. Online to a CFN or TopKAT "
     "system the code is also sent back with the transaction. An Atlas 8800 retail unit shows its code on the display."),
    ("What is Gasboy Atlas error 55?", split_entry(c9800["55"])[0] + " Check the power supply first: the DC to DC "
     "converter drops the power fail signal when its 24 volt input falls to 22 VDC or below."),
    ("What is Gasboy Atlas error 56?", split_entry(c9800["56"])[0] + " The pulser is the most likely cause; test it "
     "by substitution with power off, then its cable to the CPU. On DEF units air in the meter causes it."),
    ("What is Gasboy Atlas error 57?", "Timed out. With the timeout switch enabled, a standalone unit turns off a "
     "hose that sees no pulses for 4 minutes 15 seconds."),
    ("How do I master reset a Gasboy Atlas 8800?", "Record totals and programming, isolate the unit at the D-Box, "
     "power off, put a jump jack on JP-1B on the side A main display, power up and wait for error code 40, remove "
     "the jump jack, reprogram the unit and bring it back on line at the D-Box. A Master Reset erases programming "
     "and totals, so Gasboy advises against it as a first step."),
    ("What does CRC, DIE or NOR mean on a Gasboy CFN PRINT DIAGNOSTICS printout?",
     "They are device error counts. CRC is a message that arrived corrupted, DIE means the device went down "
     "(for a tank monitor, the number of communication losses), and NOR means the device did not respond. "
     "Climbing counts point at the RS-485 loop wiring, junction box, loop jumpers or the device itself."),
    ("What does SCIII Dual RAM is not working mean?", split_entry(sc3["SCIII Dual RAM is not working"])[0] +
     " Check the board set is seated, shadow ROM is disabled in the PC BIOS, and switch S2 on the SC Comm CPU "
     "matches SC3.INI, default D0000."),
    ("Does the Gasboy Islander PRIME show error codes?", "No. Islander PRIME faults show as symptoms at the "
     "terminal, in SiteOmat or in Fleet Head Office, such as a blank screen, a pump that will not fuel, or a card "
     "that is refused. Gasboy's troubleshooting tables list the causes and checks for each."),
])


# ------------------------------------------------------------------ FuelMaster overview
rowsF = [[f'<a href="/droptubebuilder/reference/fuelmaster-fmu-messages.html#{slug(k)}"><strong>{esc(k)}</strong></a> {esc(split_entry(fmu[k])[0])}']
         for k in ("UNABLE TO CORRECTLY READ KEY", "ODOMETER TOO HIGH or TOO LOW", "HOSE HAS BEEN SHUT DOWN",
                   "CONFIGURATION ERROR, SYSTEM SHUTDOWN", "FMU TRANSACTION MEMORY FULL")]
rowsL = [[f'<a href="/droptubebuilder/reference/fuelmaster-fmlive-unit-messages.html#{slug(k)}"><strong>{esc(k)}</strong></a> {esc(split_entry(live[k])[0])}']
         for k in ("POSITION_ZERO_QUANTITY_SHUTDOWN", "DISPENSER_ERROR", "SUPERCAP_BAD", "PRINTER_FAIL")]
fintro = facts("Which page is yours", rows=[
    ["<strong>What you see</strong>", "<strong>Page</strong>"],
    ["A message on the FMU display, such as UNABLE TO CORRECTLY READ KEY or HOSE HAS BEEN SHUT DOWN",
     f'<a href="/droptubebuilder/reference/fuelmaster-fmu-messages.html">FMU display messages, {n_fmu} messages</a>'],
    ["A message code in FMLive, such as DISPENSER_ERROR or SUPERCAP_BAD",
     f'<a href="/droptubebuilder/reference/fuelmaster-fmlive-unit-messages.html">FMLive unit messages, {n_live} codes</a>'],
    ["Wrong, missing or extra gallons, or a hose shut down on zero quantity",
     f'<a href="/droptubebuilder/reference/fuelmaster-pulser-count-problems.html">Pulser and count problems, {n_pulse} problems</a>'],
], paras=[FM_ABOUT])
fintro += facts("FMU messages seen most", rows=rowsF)
fintro += facts("FMLive codes seen most", rows=rowsL)
fintro += facts("Before you reinitialize anything", paras=[
    "At CONFIGURATION ERROR, Syn-Tech says always answer NO to RESET CONFIGURATION DATA, so the FMU keeps the "
    "site setup stored in EEPROM. YES loads the factory default and erases it. If the error comes back, call "
    "Syn-Tech's Customer Satisfaction Center."])
page("fuelmaster-error-codes", PAGES["fuelmaster-error-codes"],
     "FuelMaster error messages and troubleshooting: FMU display messages, FMLive unit message codes and pulser "
     "count problems, with Syn-Tech's causes and fixes. ProKee, odometer, hose shutdown, config error.",
     f"FuelMaster fleet fuel system messages and problems, {n_fmu + n_live + n_pulse} in all, from Syn-Tech's own "
     "manuals and bulletins: what each means and what to check.",
     fintro, [], SOURCE_FM, top_block=TOP_FM, crumb=CRUMB_FM, faq=[
    ("What does UNABLE TO CORRECTLY READ KEY mean on a FuelMaster?", split_entry(fmu["UNABLE TO CORRECTLY READ KEY"])[0] +
     " Reinsert the ProKee and hold it in for about a second, check for a pin stuck in the reader guides, and "
     "reseat the reader ribbon cable."),
    ("Why did a FuelMaster hose shut down?", "HOSE HAS BEEN SHUT DOWN means a supervisor disabled the hose or it "
     "hit the zero quantity limit, activated that many times in a row with no fuel counted, which usually points "
     "at the pulser. Run a Counts Test to prove the FMU, the pulser and the wiring."),
    ("What do I do at FuelMaster CONFIGURATION ERROR SYSTEM SHUTDOWN?", "Enter 3A3, then answer NO at RESET "
     "CONFIGURATION DATA so the FMU uses the configuration stored in EEPROM. YES erases it. If the error returns, "
     "call Syn-Tech's Customer Satisfaction Center at 1 800 888 9136 extension 2."),
    ("Is FuelMaster made by Gasboy?", "No. FuelMaster is made by Syn-Tech Systems. Gasboy's own fleet systems are "
     "CFN, Islander and Islander PRIME."),
])

# ------------------------------------------------------------------ links on the other reference pages
GEN = list(PAGES)
for f in sorted(REF.glob("*.html")):
    if f.stem in GEN or f.name == "index.html":
        continue
    t = f.read_text()
    for start_tag, sort in (('<div class="refToc mt-4"><strong>More reference</strong><br>', False),
                            ('<div class="refSiblings">\n        <strong>More in the DropTubeBuilder reference</strong>', True)):
        i = t.find(start_tag)
        if i < 0:
            continue
        j = t.index("</div>", i)
        block = t[i + len(start_tag):j]
        links = re.findall(r'<a href="([^"]+)">(.*?)</a>', block)
        links = [(u, x) for u, x in links if not any(u.endswith(f"/{g}.html") for g in GEN)]
        links += [(f"/droptubebuilder/reference/{g}.html", esc(PAGES[g])) for g in GEN]
        if sort:
            links.sort(key=lambda l: re.sub("<[^>]+>", "", l[1]).lower())
        body = "\n" + "\n".join(f'        <a href="{u}">{x}</a>' for u, x in links) + "\n      "
        t = t[:i + len(start_tag)] + body + t[j:]
    f.write_text(t)

print(f"Gasboy pages: 9800 {n1}, 8800 {n2}, Islander PRIME {n3}, CFN SC III {n_sc3}, CFN codes {n_diag}, "
      f"CFN ICR and PCU {n_icr}, CFN Islander {n_isl}, plus overview")
print(f"FuelMaster pages: FMU {n_fmu}, FMLive {n_live}, pulse {n_pulse}, plus overview")
