#!/usr/bin/env python3
"""Builds one UST tester forms page per state (23 Dec 2026): usttester/<state>-ust-forms.html

Why: Google suggests "georgia epd ust forms", "tn ust forms", "adem ust forms", "ust forms nc",
"scdes ust forms", "va deq ust forms", "swrcb ust forms", "spill bucket testing report form". The site
answered all of them with one collapsed list on /usttester/. A page that answers one state exactly is
what ranks (the same lesson as the fault code and alarm pages).

Text comes from UST Tester's own content (Content.json, read from each agency's forms) and from the state
list on /usttester/ (which form the app fills for each test). Line by line form help stays in the app;
these pages give the form names, links to the agency, the state's rules and the pass or fail numbers.

States with nothing of their own to say (AK HI IN KS NE NV NH WY) get no page on purpose: a page that
only repeats the federal rule is thin and drags the others down.

    python3 scripts/build_ust_state_pages.py
    python3 scripts/build_sitemap.py
"""
import html
import json
import os
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
HUB = SITE / "usttester" / "index.html"
CONTENT = Path(os.path.expanduser("~/Desktop/SiteTesterApp/USTTester/Resources/Content.json"))
BASE = "https://thrasherapps.com/usttester/"
APP_URL = "https://apps.apple.com/us/app/id6834855611"
CHECKED = "23 December 2026"
SKIP = {"Alaska", "Hawaii", "Indiana", "Kansas", "Nebraska", "Nevada", "New Hampshire", "Wyoming"}

# Who runs the program, as people search for it.
AGENCY = {
    "Alabama": "ADEM", "Arizona": "ADEQ", "Arkansas": "DEQ",
    "California": "SWRCB", "Colorado": "OPS",
    "Connecticut": "DEEP", "Delaware": "DNREC",
    "District of Columbia": "DOEE", "Florida": "FDEP", "Georgia": "GA EPD",
    "Idaho": "DEQ", "Illinois": "OSFM",
    "Iowa": "DNR", "Kentucky": "DWM",
    "Louisiana": "LDEQ", "Maine": "DEP", "Maryland": "MDE",
    "Massachusetts": "MassDEP", "Michigan": "LARA",
    "Minnesota": "MPCA", "Mississippi": "MDEQ",
    "Missouri": "the State", "Montana": "DEQ", "New Jersey": "NJDEP",
    "New Mexico": "NMED", "New York": "DEC",
    "North Carolina": "NC DEQ", "North Dakota": "DEQ", "Ohio": "BUSTR",
    "Oklahoma": "OCC PSTD", "Oregon": "DEQ",
    "Pennsylvania": "PA DEP", "Rhode Island": "DEM",
    "South Carolina": "SCDES", "South Dakota": "DANR",
    "Tennessee": "TDEC", "Texas": "TCEQ",
    "Utah": "DERR", "Vermont": "DEC", "Virginia": "VA DEQ",
    "Washington": "Ecology", "West Virginia": "WVDEP",
    "Wisconsin": "DATCP",
}

# Opening answer for each page, written by hand from that state's content. Also the search result description.
LEAD = {
    "Alabama": "ADEM has a numbered form for every periodic UST test, from Form 20 for spill buckets to Form 559 for overfill. Each one goes to ADEM within 30 days of the test.",
    "Arizona": "ADEQ has its own water and vacuum forms for spill buckets and separate forms for full height and low level sump tests. Most periodic tests must be done by an ADEQ certified service provider.",
    "Arkansas": "Arkansas DEQ has its own form for the 3 year spill bucket test. A failed spill bucket or sump test is a suspected leak, reported to DEQ within 24 hours.",
    "California": "California testers use the State Water Board's forms: Appendix VI for monitoring systems, VII for secondary containment, VIII for spill containers and IX for overfill. The owner sends them to the local agency within 30 days.",
    "Colorado": "Colorado OPS uses one tightness testing form for spill buckets, sumps and interstices. Routine tests that pass stay in your files; a failed tightness test is reported within 24 hours.",
    "Connecticut": "Connecticut tests overfill equipment every year, more often than the federal rule, and DEEP does not accept Dri-Sump vapor testing or the low liquid level sump test.",
    "Delaware": "DNREC has one report for spill buckets and one for tank top and dispenser sumps. Every test report has to carry the information on them, even when another procedure is used.",
    "District of Columbia": "DOEE uses one form for spill buckets, sumps and dispenser containment. Suspected contamination is reported to DOEE within 24 hours by the certified person who did the test.",
    "Florida": "Florida has no standard state form for UST integrity tests. The equipment maker's instructions come first, then PEI RP1200, and single walled spill buckets are tested every year.",
    "Georgia": "Georgia EPD has its own form for spill buckets, sumps, overfill, line leak detectors, tank gauges, sensors and cathodic protection. Here is which form covers each test, its revision and the numbers that pass.",
    "Idaho": "Idaho DEQ puts overfill, spill bucket and sump tests on one form, release detection equipment on a second, and leak detectors and line tightness on a third. The equipment maker's own forms may be used instead.",
    "Illinois": "Illinois UST testing is done by OSFM licensed contractors, and the reports go in through OSFM's contractor portal rather than on a paper form.",
    "Iowa": "Iowa DNR has its own forms for secondary containment (542-0153), line tightness (542-0178) and cathodic protection (542-0068). Periodic sump tests must be recorded on DNR's form.",
    "Kentucky": "Kentucky testers use the 2019 DWM forms: 4222 for spill buckets and sumps, 4221 for line leak detectors, 4232 for overfill, 4223 for tank gauges and sensors, and 4229 for line tightness.",
    "Louisiana": "Louisiana DEQ has its own forms for the low level sump test and for sumps tested by high tank hold water. A failed sump is repaired or replaced within 30 days.",
    "Maine": "Maine DEP uses form UST-53 for spill bucket and sump tightness tests and UST-01 for the annual inspection. A certified installer or inspector does or supervises the work, and reports are due within 30 days.",
    "Maryland": "MDE uses one test report for spill catchment basins and containment sumps. Basins are tested every year, sumps every 5 years, and a failure is reported to MDE within 2 hours.",
    "Massachusetts": "Massachusetts has no separate spill or sump test form. Test dates and results feed the Third-Party Inspection Report, which certified inspectors file with MassDEP.",
    "Michigan": "Michigan does not publish its own spill, sump or overfill test form. Record results on the equipment maker's form or the PEI RP1200 sheets, and keep them for 3 years.",
    "Minnesota": "The MPCA has its own forms for spill bucket tests (t-u5-11) and containment sump tests (t-u5-12). Testing is done by an MPCA approved tester, and results are kept five years.",
    "Mississippi": "MDEQ has its own forms for spill buckets, sumps, overfill, line leak detectors and tank gauges. Spill buckets and overfill devices are checked every 12 months, not every 3 years.",
    "Missouri": "Missouri has no state UST test form. Results are recorded on the maker's form or PEI RP1200 sheets and go to the owner and the PSTIF insurance fund.",
    "Montana": "Montana DEQ uses data sheets C-1 to C-11, one for each kind of UST test. Three year testing is done by a DEQ licensed person, and the completed sheets go to DEQ.",
    "New Jersey": "NJDEP has its own two page form for the low level containment sump test. Tests are done by a New Jersey certified contractor, and a failed sump is retested within 30 days of its repair.",
    "New Mexico": "NMED has its own work sheets for line leak detectors, sump sensors, tank gauges and cathodic protection, and points to PEI RP1200 sheets for spill buckets, sumps and overfill.",
    "New York": "New York has no state UST test form. Record results on the maker's or PEI RP1200 sheets, and call a failed test in to the DEC Spill Hotline within two hours.",
    "North Carolina": "NC DEQ covers each test with its own form: UST-23A for spill buckets, UST-23B for sumps, UST-22A for overfill and UST-22B for leak detection equipment. A failed periodic test is reported on UST-17A.",
    "North Dakota": "North Dakota DEQ has its own forms for spill buckets, sumps, overfill and tank gauges (SFN 62217 to 62224), and wants a separate result for every piece of equipment tested.",
    "Ohio": "BUSTR publishes sample record forms for each UST test in its Operational Compliance Guide. Name the test method on the form, because pass or fail depends on it.",
    "Oklahoma": "Oklahoma's PSTD has its own forms for spill buckets, sumps, overfill, leak detectors, line tightness and sensors. Every test is scheduled with PSTD first, and you need a confirmation number.",
    "Oregon": "Oregon DEQ has testers record spill bucket results on the PEI RP1200 sheet. Its own release detection form is optional, though inspectors recommend it.",
    "Pennsylvania": "Pennsylvania DEP has a numbered form for each test: 0016 for spill buckets and sumps, 0018 for overfill, 0021 for line leak detectors. A failed test is reported within 48 hours.",
    "Rhode Island": "Rhode Island DEM has standard forms for hydrostatic, vacuum and Dri-Sump tests, plus one annual form for tank gauges, leak detectors, shear valves, overfill and sensors.",
    "South Carolina": "SCDES (formerly SCDHEC) has its own form for each test: D-2562 for spill buckets, D-3183 for sumps, D-3187 for overfill and D-3316 for line leak detectors. Test before you repair.",
    "South Dakota": "South Dakota's DANR has its own form for containment sump tests. Each sump has to pass the visual inspection and hold for the full test.",
    "Tennessee": "TDEC has a CN numbered form for every UST test: CN-1366 for spill buckets, CN-2664 for sumps, CN-2584 for overfill and CN-1341 for line tightness and leak detectors.",
    "Texas": "Texas has no state form for spill bucket, sump or overfill tests. TCEQ accepts the equipment maker's form or the PEI RP1200 sheets, and expects the records to be kept.",
    "Utah": "Utah DERR has its own hydrostatic form for containment sumps and publishes PEI RP1200 sheets for spill buckets, overfill, tank gauges, sensors and leak detectors.",
    "Vermont": "Vermont DEC has its own forms for spill buckets, sumps, overfill, leak detectors, shear valves and piping. Results go in within 15 days with DEC's cover page.",
    "Virginia": "Virginia DEQ has its own forms for spill buckets, sumps, overfill and leak detection equipment. They are not mandatory, but DEQ strongly encourages them.",
    "Washington": "Washington uses one form for every UST test, Ecology's Leak Testing Checklist (ECY 070-69). The owner submits it with the test data within 30 days.",
    "West Virginia": "WVDEP has its own forms for spill, overfill, tank gauge, sensor and cathodic protection tests. A WVDEP certified worker must be on site, and any pressure or vacuum loss fails.",
    "Wisconsin": "Wisconsin DATCP uses TR-WM-139 for the annual functionality check and TR-WM-123 for line leak detectors. One does not stand in for the other.",
}

# The content's own form table is missing or shorter than the list of forms the app fills: use the app's list.
ROUTING_TABLE = set()

# Pass and fail numbers: (content id, section heading, regex the item must match or None, title on the page)
PICKS = {
    "Georgia": [("ga_spill", "Each column", r"^(Hydrostatic|Vacuum)", "Spill bucket"),
                ("ga_sump", "Full height form (04/2020)", r"^Measured", "Containment sump, full height"),
                ("ga_sump", "Low level form (6/2020)", r"^(Liquid|Sensor|Starting|Start and)", "Containment sump, low level"),
                ("ga_cp", "Georgia rules on the form", None, "Galvanic cathodic protection")],
    "Alabama": [("al_items", "Form 559 overfill", r"^Auto shutoff", "Overfill, auto shutoff (Form 559)")],
    "South Carolina": [("sc_sump", "Procedure", None, "Containment sump (D-3183)")],
    "Kentucky": [("ky_alld", "Mechanical procedure (from the form)", r"^(Pass|Repeat)", "Mechanical line leak detector (DWM 4221)"),
                 ("ky_alld", "Table 1: catch volume equal to 3 gph at 10 psi", None, "Catch volume equal to 3 gph at 10 psi"),
                 ("ky_overfill", "When", None, "When the overfill test is due (DWM 4232)"),
                 ("ky_overfill", "Pass rule", None, "Overfill pass rule")],
    "Arizona": [("az_lowlevel", "Procedure", r"^(Add water|Wait|Leave|Record the end|Pass)", "Containment sump, low level"),
                ("az_highlevel", "Per sump", r"^(Water at|Depth at end|Integrity)", "Containment sump, full height"),
                ("az_spill", "Hydrostatic form", None, "Spill bucket, water test")],
    "Colorado": [("co_lowlevel", "Procedure", None, "Containment sump, low level")],
    "Idaho": [("id_overfill_spill_sump", "Spill bucket", None, "Spill bucket"),
              ("id_overfill_spill_sump", "Containment sump", r"^Pick", "Containment sump"),
              ("id_overfill_spill_sump", "Overfill", None, "Overfill"),
              ("id_release_detection", "Leak detector form", r"^A 3", "Line leak detector"),
              ("id_release_detection", "Line tightness", r"^Test 1", "Line tightness")],
    "Iowa": [("ia_cp_mlld", "Unattended sites with MLLDs (542-0277)", r"^Slow", "Unattended sites with mechanical leak detectors (542-0277)")],
    "Maryland": [("md_protocol", "Spill catchment basin, single wall", r"^(A damaged|Lid on)", "Spill catchment basin"),
                 ("md_protocol", "Containment sump, single wall", r"^(Water|Lid|Piping)", "Containment sump"),
                 ("md_protocol", "Failures", None, "When a test fails")],
    "Maine": [("me_ust53", "Pass numbers printed on every page", None, "Spill buckets and sumps (UST-53)"),
              ("me_ust01", "Leak detectors (21 to 24)", r"^Mechanical", "Line leak detectors (UST-01)")],
    "Montana": [("mt_c_sheets", "C-3 spill bucket and C-4 sump", None, "Spill bucket and sump (C-3, C-4)"),
                ("mt_c_sheets", "C-5 shutoff and ball float", None, "Overfill shutoff and ball float (C-5)"),
                ("mt_c_sheets", "C-6 alarm and C-7 ATG", None, "Overfill alarm and tank gauge (C-6, C-7)"),
                ("mt_c_sheets", "C-1 tank secondary, dry method", None, "Tank secondary, dry method (C-1)")],
    "North Carolina": [("nc_spill", "Pass numbers on NC's form", None, "Spill bucket (UST-23A)"),
                       ("nc_sump", "Full height (page 1)", r"^(Water|Vacuum)", "Containment sump or UDC, full height (UST-23B)"),
                       ("nc_sump", "Low level (page 2)", r"^(Sensor must|Any no)", "Containment sump, low level (UST-23B page 2)"),
                       ("nc_cp", "Structure to soil", r"^Both", "Galvanic cathodic protection (UST-7A)")],
    "New Jersey": [("nj_lowlevel_form", "Procedure", r"^(Wait|Do not|Record the drop)", "Low level sump test"),
                   ("nj_lowlevel_form", "Repairs", r"^Failed", "When a sump fails")],
    "New Mexico": [("nm_alld", "Rules printed on the sheet", r"^E", "Line leak detectors and sump sensors"),
                   ("nm_cp", "Sections I to VI", r"^Tester", "Cathodic protection")],
    "Oklahoma": [("ok_items", "Spill and sump form", None, "Spill bucket and containment sump"),
                 ("ok_items", "Leak detector form", r"^(Electronic|Annual)", "Line leak detector")],
    "Pennsylvania": [("pa_0021", "Per line", r"^Mechanical must", "Mechanical line leak detector (0021)"),
                     ("pa_0021", "Rules", r"^Piping", "Pump shutdown (0021)"),
                     ("pa_0018", "Pass rule", None, "Overfill (0018)"),
                     ("pa_0028", "Failures", None, "When a test fails (0028)")],
    "Rhode Island": [("ri_sump_tests", "Hydrostatic form", r"^A loss", "Spill buckets, sumps and UDCs, water test"),
                     ("ri_annual", "ATG (page 2, RP1200 8.2)", r"^(Distance|Any No)", "Tank gauge"),
                     ("ri_annual", "Sensors (page 6)", r"^Sump", "Sensors")],
    "Tennessee": [("tn_spill_sump", "Spill bucket, CN-1366", r"^(A difference|Repair)", "Spill bucket (CN-1366)"),
                  ("tn_spill_sump", "Sump forms, lines 1 to 12", r"^Line (2|3|12) =", "Containment sump (CN-2664, CN-2644)"),
                  ("tn_line_ld", "Mechanical leak detector (V)", r"^Leak =", "Line leak detector (CN-1341)"),
                  ("tn_line_ld", "Line tester pages", None, "Line tightness, by test method (CN-1341)")],
    "Utah": [("ut_hydro", "Pass rule printed on the form", None, "Containment sump hydrostatic test")],
    "Virginia": [("va_spill", "Numbers on the form", None, "Spill bucket"),
                 ("va_sump", "Full height pass rules", None, "Containment sump or UDC, full height"),
                 ("va_overfill", "Pass limits on the form", None, "Overfill"),
                 ("va_ld_check", "Page 3: line leak detectors (all pressures in psig)", r"^MLLD must", "Mechanical line leak detector")],
    "Vermont": [("vt_tests", "Cover page and submittal", r"^(Send|Report)", "When and where to send results"),
                ("vt_tests", "Sumps (tank top, dispenser, transition) and spill buckets", r"^Test period", "Sumps and spill buckets"),
                ("vt_tests", "Line leak detectors and shear valves", r"^Fails", "Line leak detectors")],
    "Wisconsin": [("wi_139_items", "TR-WM-123 leak detector record", r"^Functionality", "Line leak detector (TR-WM-123)")],
    "Minnesota": [("mn_spill_sump", "Spill bucket (t-u5-11)", None, "Spill bucket (t-u5-11)"),
                  ("mn_spill_sump", "Sump (t-u5-12)", None, "Containment sump (t-u5-12)")],
    "Mississippi": [("ms_tests", "Spill bucket", None, "Spill bucket"), ("ms_tests", "Sump", None, "Containment sump"),
                    ("ms_tests", "Leak detector procedure", r"^Or regulate", "Line leak detector")],
    "California": [("ca_items", "Spill Container (App VIII)", r"^The container", "Spill container size (Appendix VIII)"),
                   ("ca_items", "Monitoring System Certification (App VI)", r"^Line leak", "Line leak detectors (Appendix VI)")],
}

STYLE = """
    .refEntry{background:#fff;border:1px solid #E5E7EB;border-radius:12px;padding:16px 18px;margin:16px 0}
    .refEntry h2{margin:0 0 6px 0;font-size:1.15em}
    .refEntry h3{margin:14px 0 4px 0;font-size:1em}
    .refEntry ul{margin:6px 0 0 0;padding-left:1.3em}
    .refEntry li{margin:6px 0;line-height:1.5}
    .tblWrap{overflow-x:auto}
    .refEntry table{border-collapse:collapse;width:100%;margin:6px 0 0 0;font-size:.95em}
    .refEntry td,.refEntry th{border-bottom:1px solid #E5E7EB;padding:8px 10px 8px 0;text-align:left;vertical-align:top;line-height:1.45}
    .refEntry td:first-child{width:36%;font-weight:600}
    .refEntry tr:last-child td{border-bottom:0}
    .ansLead{font-size:1.06em;background:#EFF6FF;border:1px solid #BFDBFE;border-radius:12px;padding:16px 18px;margin:14px 0;color:#1E3A5F}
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


def e(s):
    return html.escape(s, quote=True)


def slug(state):
    return state.lower().replace(" ", "-") + "-ust-forms.html"


def hub_states():
    """state -> [(test, form)] from the hub page; empty list where the state has no form of its own."""
    out = {}
    pat = r'<details class="card mt-1" id="\w+"><summary><strong>(.*?)</strong>.*?</summary>(.*?)</details>'
    for name, body in re.findall(pat, HUB.read_text(encoding="utf-8"), re.S):
        rows = re.findall(r"<li><strong>(.*?):</strong> (.*?)</li>", body)
        out[html.unescape(name)] = [(html.unescape(a), html.unescape(b)) for a, b in rows]
    return out


MT = '<a href="/usttester/montana-ust-forms.html">Montana page</a>'


def prose(s, state):
    """Escape, and turn the app's cross references into links that make sense on the web."""
    s = e(s)
    if state != "Montana":
        s = re.sub(r"\(see the Montana pages(?: for what (?:each|each sheet) asks)?\)", f"(the {MT} lists what each sheet asks)", s)
        s = re.sub(r"[Ss]ee the Montana pages(?: for what each sheet asks)?", f"The {MT} lists what each sheet asks", s)
        s = s.replace("Montana&#x27;s C sheets; The", "Montana&#x27;s C sheets. The")
    return re.sub(r"; the Calculators tab gives any pressure", "", s)


def section_items(s):
    rows = s.get("rows")
    if not rows:
        return s["items"]
    # A row that starts with a bare line number reads as nothing without the word.
    return [[("Line " + r[0]) if re.fullmatch(r"[\d ,to]+", r[0]) else r[0], *r[1:]] for r in rows]


def block(items, state):
    if isinstance(items[0], list):
        rows = "".join("<tr>" + "".join(f"<td>{prose(c, state)}</td>" for c in r) + "</tr>" for r in items)
        return f'<div class="tblWrap"><table>{rows}</table></div>'
    if len(items) == 1:
        return f"<p>{prose(items[0], state)}</p>"
    return "<ul>" + "".join(f"<li>{prose(i, state)}</li>" for i in items) + "</ul>"


def pick(content, state):
    out = []
    for cid, heading, rx, title in PICKS.get(state, []):
        sec = [s for s in content[cid]["sections"] if s["heading"] == heading]
        if not sec:
            raise SystemExit(f"{state}: no section {cid} / {heading}")
        items = [i for i in section_items(sec[0])
                 if not rx or re.search(rx, " = ".join(i) if isinstance(i, list) else i)]
        if not items:
            raise SystemExit(f"{state}: nothing matched {cid} / {heading} / {rx}")
        out.append((title, items))
    return out


def form_name(f):
    """Form names for the table: without the notes about how the app handles them."""
    return re.sub(r", with the full readings (?:behind it|report)|\s*\([A-Za-z]+ publishes it in Word; the app draws it\)", "", f)


def render(state, forms, start, picks, sources, others):
    short = AGENCY[state]
    label = "DC" if state == "District of Columbia" else state
    lead = desc = LEAD[state]
    if forms or state in ("Montana", "New Mexico"):
        title = f"{label} UST Testing Forms ({short}): Which Form for Each Test"
    else:
        title = f"{label} UST Testing Forms: What {short} Accepts for Each Test"
    url = BASE + slug(state)

    parts = []
    secs = list(start["sections"])
    has_table = any(s["kind"] == "table" for s in secs) and state not in ROUTING_TABLE
    if state in ROUTING_TABLE:
        secs = [s for s in secs if s["kind"] != "table"]
    form_heads = ("form", "sheet")
    content_form_table = has_table and any(s["kind"] == "table" and any(w in s["heading"].lower() for w in form_heads) for s in secs)
    if forms and not content_form_table:
        rows = "".join(f"<tr><td>{e(t)}</td><td>{e(form_name(f))}</td></tr>" for t, f in forms)
        parts.append(f'      <div class="refEntry"><h2>{e(label)} form for each test</h2><div class="tblWrap"><table>{rows}</table></div></div>')
    for s in secs:
        parts.append(f'      <div class="refEntry"><h2>{e(s["heading"])}</h2>{block(section_items(s), state)}</div>')
    if picks:
        inner = "".join(f"<h3>{e(t)}</h3>{block(items, state)}" for t, items in picks)
        parts.append(f'      <div class="refEntry"><h2>What passes and what fails</h2>{inner}</div>')
    links = "".join(f'<li><a href="{e(u)}" rel="noopener">{e(t)}</a></li>' for t, u in sources)
    parts.append(f'      <div class="refEntry"><h2>Get the forms and rules from the source</h2><ul>{links}</ul>'
                 f'<p style="margin-top:8px">Links checked {CHECKED}. Agencies revise their forms, so use the newest revision on their site.</p></div>')

    if forms:
        fills = "".join(f"<li><strong>{e(t)}:</strong> {e(f)}</li>" for t, f in forms) if content_form_table else ""
        listing = f'<ul style="color:#CBD5E1;margin:6px 0 12px;padding-left:1.3em">{fills}</ul>' if fills else ""
        cta = (f'<strong>Fill these {e(label)} forms on your phone</strong>'
               f'<p>UST Tester puts your readings on the form itself, shows pass or fail, and makes a signed PDF before you leave the site. '
               f'Any other test gets a full report.{" The " + e(label) + " forms it fills:" if fills else ""}</p>{listing}')
    else:
        cta = (f'<strong>A finished report for every {e(label)} test</strong>'
               '<p>UST Tester makes a complete report from your readings: site, owner, tester and certification, equipment, '
               'every reading, pass or fail with the rule it comes from, and your signature.</p>')
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "UST Tester", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": f"{label} UST testing forms", "item": url}]}
    sib = " ".join(f'<a href="/usttester/{slug(o)}">{e("DC" if o == "District of Columbia" else o)}</a>' for o in others)
    body = "\n".join(parts)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="apple-itunes-app" content="app-id=6834855611" />
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}" />
  <link rel="canonical" href="{url}" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(desc)}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="{url}" />
  <link rel="stylesheet" href="/assets/site.css">
  <style>{STYLE}  </style>
<script type="application/ld+json">
{json.dumps(crumbs, indent=2)}
</script>
</head>
<body>
  <header class="site-header">
    <div class="container nav">
      <a class="brand" href="/">ThrasherApps</a>
      <nav class="nav-links">
        <a href="/">Home</a>
        <a href="/apps.html">Apps</a>
        <a href="/usttester/">UST Tester</a>
        <a href="/usttester/#states">Forms by state</a>
        <a href="/usttester/support.html">Support</a>
      </nav>
    </div>
  </header>
  <section class="section">
    <div class="container" style="max-width:820px">
      <div class="crumb"><a href="/usttester/">UST Tester</a> &rsaquo; <a href="/usttester/#states">Forms by state</a></div>
      <h1 class="h2">{e(label)} UST testing forms</h1>
      <p class="ansLead">{prose(lead, state)}</p>

{body}

      <div class="refCta">
        {cta}
        <a class="btn" href="{APP_URL}">Get UST Tester on the App Store</a>
      </div>
      <div class="refSiblings">
        <strong>UST testing forms in other states</strong>
        {sib}
      </div>
      <p style="font-size:.85em;color:#475569">Written by a fuel systems technician with 25 years in the field, from the forms and rules linked above. A field aid, not the authority: the state's current form and rules, 40 CFR 280 and the manufacturer's manual govern. ThrasherApps is not affiliated with any state agency, EPA or PEI.</p>
    </div>
  </section>
  <footer class="site-footer">
    <div class="container">
      <div>© 2026 ThrasherApps.com</div>
      <div class="mt-2">
        <a href="/usttester/">UST Tester</a> ·
        <a href="/usttester/privacy.html">Privacy</a> ·
        <a href="/usttester/terms.html">Terms</a> ·
        <a href="/usttester/support.html">Support</a>
      </div>
    </div>
  </footer>
{ANALYTICS}
</body>
</html>
"""


def link_hub(states):
    """Put a link to each state's page inside its entry on the hub. Safe to run again."""
    s = HUB.read_text(encoding="utf-8")
    s = re.sub(r'<p class="mt-1 state-page">.*?</p>', "", s)
    for st in states:
        label = "DC" if st == "District of Columbia" else st
        link = f'<p class="mt-1 state-page"><a href="/usttester/{slug(st)}">{e(label)} UST testing forms: rules, links and pass or fail numbers</a></p>'
        pat = re.compile(r'(<summary><strong>' + re.escape(e(st)) + r'</strong>.*?)(</details>)', re.S)
        s, n = pat.subn(lambda m: m.group(1) + link + m.group(2), s, count=1)
        if n != 1:
            raise SystemExit(f"hub: could not place the link for {st}")
    HUB.write_text(s, encoding="utf-8")


def main():
    data = json.loads(CONTENT.read_text(encoding="utf-8"))
    byid = {f["id"]: f for f in data["forms"]}
    hub = hub_states()
    states = [s for s in sorted(hub) if s not in SKIP]
    missing = [s for s in states if s not in AGENCY]
    if missing:
        raise SystemExit(f"no agency for {missing}")
    for st in states:
        mine = [f for f in data["forms"] if f["make"] == st]
        start = next(f for f in mine if f["category"] == "Start here")
        srcs, seen = [], set()
        for f in [start] + [f for f in mine if f is not start]:
            for k in f["sources"]:
                v = data["sources"][k]
                if v["url"] and v["url"] not in seen and not v["url"].endswith("ustForms.cnt"):
                    seen.add(v["url"])
                    t = v["title"] if v["detail"] in v["title"] else f"{v['title']}: {v['detail']}"
                    srcs.append((t, v["url"]))
        page = render(st, hub[st], start, pick(byid, st), srcs, [o for o in states if o != st])
        (SITE / "usttester" / slug(st)).write_text(page, encoding="utf-8")
        words = len(re.sub(r"<[^>]+>", " ", page.split("<h1")[1].split("refSiblings")[0]).split())
        print(f"{slug(st):42} {words:5} words  {len(srcs)} sources")
    link_hub(states)
    print(len(states), "pages")


if __name__ == "__main__":
    main()
