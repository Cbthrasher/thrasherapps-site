#!/usr/bin/env python3
"""Builds the comparison pages: "X vs Y" and "alternative to Y" questions.

Why this exists: in the 3 December 2026 AI search baseline, the apps that won the
questions we lost were named in comparison and roundup pages. People ask AI
assistants "alternative to Clever Cleaner" or "TrialPad vs ...", and the answers
come from pages that compare the two directly.

Rules for every page here:
  * Competitor facts come only from the competitor's own App Store listing, read on
    4 December 2026. Nothing about them is guessed, including prices they do not list.
  * Say plainly where the other app is the better pick. An honest page gets cited;
    a sales page does not.
  * Our own claims come from our live App Store descriptions, as in
    build_answer_pages.py. Change a price there and here the same day.

    python3 scripts/build_compare_pages.py
"""

from build_answer_pages import SITE, render

CHECKED = "4 December 2026"


def note(other, owner):
    return (f"{other} is a product of {owner}. ThrasherApps is not affiliated with {owner}. "
            f"Details about {other} are taken from its App Store listing as of {CHECKED}; "
            f"check the listing for current features and prices.")


PAGES = []

# 1. Winnow vs Clever Cleaner
PAGES.append(dict(
    app="winnow", appname="Winnow", appid="6787541045",
    storename="Winnow Photo Cleaner", category="UtilitiesApplication",
    slug="clever-cleaner-alternative.html",
    link="Winnow vs Clever Cleaner",
    title="Clever Cleaner Alternative Without a Weekly Plan: Winnow vs Clever Cleaner",
    meta="Winnow and Clever Cleaner both find duplicate and similar photos on iPhone, on device. Clever Cleaner is free with daily limits and a weekly plan or lifetime purchase; Winnow Pro is a one time $9.99. Honest comparison.",
    h1="Winnow vs Clever Cleaner: which iPhone photo cleaner fits you",
    lead_plain="Winnow and Clever Cleaner both find duplicate and similar photos on iPhone and process everything on the device. Clever Cleaner is free within daily limits, with a weekly plan or a lifetime purchase to remove them, and it also compresses media. Winnow has no daily limits on its free tools, a one time $9.99 Pro unlock, and more video categories, but no compression.",
    lead_html="<strong>Short answer:</strong> Both apps find duplicate and similar photos and keep your library on the device. Pick <strong>Clever Cleaner</strong> if you want media compression and Live Photo conversion and are happy within its free daily limits. Pick <strong>Winnow</strong> if you want a single $9.99 purchase, no weekly plan anywhere in the app, and deeper video cleanup: slow motion clips, screen recordings, edited copies, and duplicate videos.",
    body="""      <h2>Side by side</h2>
      <div class="tblWrap"><table>
        <tr><th></th><th>Winnow</th><th>Clever Cleaner</th></tr>
        <tr><td>Free tier</td><td>Scan everything, full storage breakdown, delete exact duplicate photos and screenshots, no daily limit</td><td>Main tools free within daily limits; Swipe has no daily limit</td></tr>
        <tr><td>Paid options</td><td>Pro Lifetime $9.99 one time, or Pro Annual $4.99 a year. No weekly plan</td><td>Weekly plan with a 3 day free trial, or a one time lifetime purchase</td></tr>
        <tr><td>Duplicate and similar photos</td><td>Yes, best shot suggested</td><td>Yes, best shot marked</td></tr>
        <tr><td>Blurry photos and bursts</td><td>Yes</td><td>Not listed</td></tr>
        <tr><td>Video cleanup</td><td>Duplicate videos, screen recordings, videos over five minutes, slow motion, edited copies, largest videos</td><td>Large videos sorted by size, with compression</td></tr>
        <tr><td>Compress photos and videos</td><td>No</td><td>Yes</td></tr>
        <tr><td>Live Photos to stills</td><td>No</td><td>Yes</td></tr>
        <tr><td>Ads</td><td>None</td><td>None</td></tr>
        <tr><td>Processing</td><td>On device, no analytics or third party code</td><td>On device</td></tr>
        <tr><td>Undo</td><td>Recently Deleted in Photos, 30 days</td><td>Recently Deleted in Photos</td></tr>
      </table></div>
      <h2>Where Clever Cleaner is the better pick</h2>
      <p>If your phone is full of videos you want to keep, compression frees space without deleting anything, and Winnow does not compress. Clever Cleaner also converts Live Photos to stills and has a very large user base with a long rating history.</p>
      <h2>Where Winnow is the better pick</h2>
      <p>If you dislike subscriptions, Winnow's whole app is unlocked by one $9.99 purchase and there is no weekly plan to cancel. Its free tools have no daily limit. It also goes further on video: slow motion clips hold several times the frames of a normal video, and iOS keeps edited videos alongside the original, so both are common hidden space users that Winnow lists on their own.</p>
      <h2>Before either app</h2>
      <p>The Photos app finds exact duplicates for free: open Photos, scroll to Utilities, and tap Duplicates. Start there, then use an app for similar shots, blurry photos, and video.</p>
""",
    cta_head="Try the free tier first",
    cta_text="Scan your whole library and clear exact duplicates and screenshots at no cost. Pro is $9.99 once.",
    faq=[
        ("What is a good alternative to Clever Cleaner without a weekly subscription?",
         "Winnow is an iPhone photo cleaner whose Pro unlock is a one time $9.99 purchase, with no weekly plan. It finds duplicate, similar, blurry and burst photos and several kinds of large or duplicate video, all on device."),
        ("Is Clever Cleaner free?",
         "According to its App Store listing, Clever Cleaner is free to use within daily limits, and its Premium options are a weekly plan with a 3 day free trial or a one time lifetime purchase."),
        ("Which app compresses videos to save space?",
         "Clever Cleaner compresses videos, photos, screenshots and Live Photos. Winnow does not compress; it helps you find and remove what you no longer need."),
        ("Do either of these apps upload my photos?",
         "Both process photos on the device according to their listings. Winnow also has no analytics and no third party code."),
    ],
    disclaimer=note("Clever Cleaner", "CleverFiles Inc."),
))

# 2. TrialMate vs TrialPad
PAGES.append(dict(
    app="trialmate", appname="TrialMate", appid="6748589882",
    storename="TrialMate: Attorney Case Prep", category="BusinessApplication",
    os="iOS, iPadOS, macOS",
    slug="trialpad-alternative.html",
    link="TrialMate vs TrialPad",
    title="TrialMate vs TrialPad: Trial Preparation or Trial Presentation",
    meta="TrialPad presents exhibits in the courtroom; TrialMate prepares the case: chronology, witness outlines, and AI answers drawn only from your own documents with page citations. How they differ and when to use both.",
    h1="TrialMate vs TrialPad: preparing the case or presenting it",
    lead_plain="TrialPad is a trial presentation app: it shows exhibits, video and callouts to the jury in the courtroom, as part of a LIT SUITE subscription. TrialMate is a trial preparation app: it builds the chronology and witness outlines and answers questions from your own case documents with page citations. Many trial lawyers would use both.",
    lead_html="<strong>Short answer:</strong> They do different jobs. <strong>TrialPad</strong> presents your evidence in the courtroom: callouts, side by side documents, video clips, exhibit stickers, sent to a screen by HDMI or Apple TV. <strong>TrialMate</strong> prepares the case before you get there: a fact chronology tied to witnesses and exhibits, direct and cross outlines, and Ask This Case, which answers questions from your own documents with the page it rests on. If you need to show exhibits to a jury, TrialMate does not do that.",
    body="""      <h2>Side by side</h2>
      <div class="tblWrap"><table>
        <tr><th></th><th>TrialMate</th><th>TrialPad</th></tr>
        <tr><td>Main job</td><td>Trial preparation</td><td>Trial presentation</td></tr>
        <tr><td>Present exhibits to a screen in court</td><td>No</td><td>Yes, HDMI or Apple TV, with callouts, highlights, redaction, split view</td></tr>
        <tr><td>Exhibit stickers and admitted marking</td><td>No</td><td>Yes</td></tr>
        <tr><td>Video clips</td><td>No</td><td>Play, loop and edit clips, capture still frames</td></tr>
        <tr><td>Case chronology tied to witnesses and exhibits</td><td>Yes, with disputed facts filter</td><td>Not listed</td></tr>
        <tr><td>Direct and cross outlines</td><td>Yes, with page and line behind each question</td><td>Presenter notes</td></tr>
        <tr><td>Ask questions of your case file</td><td>Yes, answers only from your documents, each quotation checked against the page it cites</td><td>Full text search</td></tr>
        <tr><td>Federal Rules of Evidence offline</td><td>Yes</td><td>Not listed</td></tr>
        <tr><td>Devices</td><td>iPhone, iPad, Mac with Apple silicon</td><td>iPhone, iPad, Mac</td></tr>
        <tr><td>Price</td><td>Free for two active cases. Pro $19.99 a month or $149.99 a year, one week free trial</td><td>LIT SUITE subscription covering all LIT SUITE apps, 7 day free trial</td></tr>
      </table></div>
      <h2>Where TrialPad is the better pick</h2>
      <p>For courtroom presentation, TrialPad is the established tool, with a long record among trial lawyers and a full feature set for showing documents and video to a jury. TrialMate does not present exhibits.</p>
      <h2>Where TrialMate is the better pick</h2>
      <p>For the weeks before trial: building the chronology, preparing each witness, and finding what the record actually says. Ask This Case answers in plain words from your own documents only, cites depositions by page and line, and says so when the file does not answer. Your cases stay on your device and in your own iCloud.</p>
      <h2>Using both</h2>
      <p>Prepare in TrialMate, export the Trial Preparation Report PDF for your file, and load your exhibits into a presentation app for trial.</p>
""",
    cta_head="Free for two active cases",
    cta_text="The whole app works inside two cases at no cost. Pro removes the limit and adds the AI features.",
    faq=[
        ("What is the difference between TrialMate and TrialPad?",
         "TrialPad presents evidence in the courtroom. TrialMate prepares the case: chronology, witness outlines, and answers drawn from your own documents with page citations. They can be used together."),
        ("Can TrialMate present exhibits to a jury?",
         "No. TrialMate is a preparation app. Use a presentation app such as TrialPad to show exhibits in court."),
        ("How is TrialPad priced?",
         "According to its App Store listing, TrialPad is part of a LIT SUITE subscription that covers all LIT SUITE apps, with a 7 day free trial. Check the listing for current prices."),
        ("Is there a trial prep app that answers questions from my own case documents?",
         "Yes. TrialMate's Ask This Case answers plain language questions using only the documents in your case, quotes the page each statement rests on, and confirms each quotation is on that page before showing it."),
    ],
    disclaimer="TrialMate is a preparation aid, not legal advice. " + note("TrialPad", "LIT SOFTWARE, LLC"),
))

# 3. LoopWatt vs StandbyCalc
PAGES.append(dict(
    app="loopwatt", appname="LoopWatt", appid="6790129179",
    storename="LoopWatt: Fire Alarm NFPA 72", category="BusinessApplication",
    slug="standbycalc-alternative.html",
    link="LoopWatt vs StandbyCalc",
    title="StandbyCalc vs LoopWatt: UK BS 5839 or US NFPA 72 Battery Calculation",
    meta="StandbyCalc sizes standby batteries to UK BS 5839-1 and intruder standards, free. LoopWatt sizes them to US NFPA 72 and adds inspection reports and forms. Which one fits your country and your work.",
    h1="StandbyCalc vs LoopWatt: pick by the code you work to",
    lead_plain="StandbyCalc calculates standby batteries for UK fire and intruder alarm systems under BS 5839-1 and BS EN 50131, and every calculation is free. LoopWatt calculates them under US NFPA 72, citing the 2016 to 2025 editions, and adds the inspection flow, reports and forms; its calculators are part of LoopWatt Pro.",
    lead_html="<strong>Short answer:</strong> Choose by country. In the UK, <strong>StandbyCalc</strong> is built for BS 5839-1 and the intruder alarm standards, and every battery calculation in it is free. In the US, <strong>LoopWatt</strong> sizes the battery to NFPA 72 (24 hours of standby plus the alarm period, with the aging factor) and cites the edition your authority adopted, alongside inspection reports, forms and troubleshooting.",
    body="""      <h2>Side by side</h2>
      <div class="tblWrap"><table>
        <tr><th></th><th>LoopWatt</th><th>StandbyCalc</th></tr>
        <tr><td>Standard</td><td>NFPA 72, editions 2016, 2019, 2022, 2025</td><td>BS 5839-1 (fire); BS EN 50131, BS 9263, BS 4737 (intruder)</td></tr>
        <tr><td>Battery calculation</td><td>24 h standby plus alarm period, aging factor, next standard battery, formula and NFPA 72 citation</td><td>Categories L, M and P, 24 h or 6 h with generator, up to 72 h; C = 1.25 x (I1 x T1 + D x I2 x T2); next SLA size</td></tr>
        <tr><td>Other calculators</td><td>NAC voltage drop, candela, audibility, detector spacing</td><td>PSU and SLA sizing for 12 V and 24 V supplies</td></tr>
        <tr><td>Inspection and reports</td><td>Device by device inspection flow and NFPA 72 style Record of Inspection and Testing PDF, plus forms</td><td>Branded PDF calculation reports (Pro)</td></tr>
        <tr><td>Troubleshooting</td><td>Decision trees and panel brand library</td><td>Not listed</td></tr>
        <tr><td>Price</td><td>Reference, conversions and EOL resistor values free; calculators and the rest in Pro: $14.99 a month or $119 a year with a 7 day free trial, or $279.99 once</td><td>Every calculation free; Pro a one off £9.99 for PDF reports and saved sites</td></tr>
        <tr><td>Offline</td><td>Yes</td><td>Not stated</td></tr>
      </table></div>
      <h2>Where StandbyCalc is the better pick</h2>
      <p>If you work to British Standards, use StandbyCalc. It is built for BS 5839-1 categories and the intruder alarm grades, and it costs nothing for the calculation itself. LoopWatt does not cover UK standards.</p>
      <h2>Where LoopWatt is the better pick</h2>
      <p>If you inspect and test to NFPA 72 in the US, the battery calculation is one part of the job. LoopWatt keeps the device inventory year to year, produces the Record of Inspection and Testing, and holds the other calculators and the forms, all offline.</p>
      <p>The NFPA 72 method, with a worked example, is on our <a href="/loopwatt/fire-alarm-battery-calculation.html">fire alarm battery calculation</a> page.</p>
""",
    cta_head="Built for NFPA 72 work in the US",
    cta_text="Try every Pro tool free for 7 days on a real inspection.",
    faq=[
        ("Is there a fire alarm battery calculator for NFPA 72?",
         "Yes. LoopWatt for iPhone and iPad sizes the battery for 24 hours of standby plus the alarm period with the aging factor and cites NFPA 72 for the 2016, 2019, 2022 or 2025 edition. It works offline."),
        ("Is there a fire alarm battery calculator for BS 5839?",
         "StandbyCalc is built for UK systems under BS 5839-1 and the intruder alarm standards, and its calculations are free according to its App Store listing."),
        ("What formula does BS 5839-1 use for standby batteries?",
         "StandbyCalc's listing shows C = 1.25 x (I1 x T1 + D x I2 x T2), where I1 and T1 are standby current and time, I2 and T2 are alarm current and time, and D is a derating factor."),
        ("Does LoopWatt support UK standards?",
         "No. LoopWatt is built for NFPA 72 and NEC Article 760. For UK work, use an app built for BS 5839."),
    ],
    disclaimer="LoopWatt is a field aid, not a substitute for NFPA 72, NEC Article 760, the engineered drawings, or the manufacturer manuals. " + note("StandbyCalc", "D4N LTD"),
))

# 4. FieldWatt vs NEC Solar & EV Calculator
PAGES.append(dict(
    app="fieldwatt", appname="FieldWatt", appid="6787932579",
    storename="FieldWatt: Solar PV Toolkit", category="BusinessApplication",
    slug="nec-solar-ev-calculator-alternative.html",
    link="FieldWatt vs NEC Solar & EV Calculator",
    title="NEC Solar & EV Calculator vs FieldWatt: Which NEC Solar App Fits Your Work",
    meta="NEC Solar & EV Calculator covers string sizing, rapid shutdown, the 120 percent rule and EV circuits under NEC 2023. FieldWatt covers utility scale solar: string sizing, 156 percent conductor sizing, fuses, commissioning, fault codes and site forms.",
    h1="NEC Solar & EV Calculator vs FieldWatt: residential checks or utility scale field work",
    lead_plain="NEC Solar & EV Calculator is built around four NEC 2023 checks: PV string sizing, rapid shutdown, the 120 percent busbar rule, and EV charger circuits, with a one time Pro purchase. FieldWatt is an offline toolkit for utility scale solar crews: string sizing, conductor and fuse sizing, commissioning checks, inverter fault codes, troubleshooting trees and site forms, with NEC 2017 to 2026 citations.",
    lead_html="<strong>Short answer:</strong> For residential and commercial installs, <strong>NEC Solar &amp; EV Calculator</strong> covers the checks FieldWatt does not: rapid shutdown (690.12), the 120 percent busbar rule (705.12), and EV charger circuits (Article 625). For utility scale plants, <strong>FieldWatt</strong> covers string sizing (690.7), DC conductors with the 156 percent rule (690.8), fuse checks (690.9), commissioning against expected Voc and Isc, inverter fault codes, and LOTO and switching paperwork, all offline.",
    body="""      <h2>Side by side</h2>
      <div class="tblWrap"><table>
        <tr><th></th><th>FieldWatt</th><th>NEC Solar &amp; EV Calculator</th></tr>
        <tr><td>Built for</td><td>Utility scale solar commissioning and O&amp;M, 1500 V DC plants</td><td>Installers, electricians and inspectors on solar and EV jobs</td></tr>
        <tr><td>NEC editions</td><td>2017, 2020, 2023, 2026</td><td>2023</td></tr>
        <tr><td>String sizing (690.7)</td><td>Yes, cold and hot corrections</td><td>Yes</td></tr>
        <tr><td>Conductor sizing, 156 percent rule (690.8)</td><td>Yes, with ambient and fill derates</td><td>Not listed</td></tr>
        <tr><td>Fuse and OCPD checks (690.9)</td><td>Yes</td><td>Not listed</td></tr>
        <tr><td>Rapid shutdown (690.12)</td><td>No</td><td>Yes</td></tr>
        <tr><td>120 percent busbar rule (705.12)</td><td>No</td><td>Yes</td></tr>
        <tr><td>EV charger circuits (Article 625)</td><td>No</td><td>Yes</td></tr>
        <tr><td>Commissioning, fault codes, troubleshooting</td><td>Measured vs expected Voc and Isc, inverter fault codes across brands, decision trees</td><td>Not listed</td></tr>
        <tr><td>Site forms</td><td>LOTO, energized work permits, switching orders, JHA, commissioning records to PDF</td><td>PDF export of calculations</td></tr>
        <tr><td>Price</td><td>Reference library and voltage drop free; Pro $14.99 a month, $119.99 a year with a 7 day free trial, or $279.99 once</td><td>String sizing and rapid shutdown free; one time purchase unlocks all four modules</td></tr>
      </table></div>
      <h2>Where NEC Solar &amp; EV Calculator is the better pick</h2>
      <p>If your work is rooftop solar and EV chargers, its four modules match the checks you run, two of them are free, and Pro is a single purchase. FieldWatt has no rapid shutdown, 120 percent rule or EV circuit calculator.</p>
      <h2>Where FieldWatt is the better pick</h2>
      <p>If you commission or maintain a utility scale plant, you need more than code math: fault codes for central inverters, combiner and tracker procedures, SCADA and Modbus troubleshooting, and the permits and switching orders the site requires. FieldWatt keeps all of it on the phone with no signal.</p>
      <p>The 690.7 method with a worked example is on our <a href="/fieldwatt/nec-solar-calculator.html">NEC solar calculator</a> page.</p>
""",
    cta_head="Built by a working field technician",
    cta_text="The full reference library and the voltage drop calculator are free. Pro starts with a 7 day free trial.",
    faq=[
        ("Is there an app for the NEC 120 percent rule and rapid shutdown?",
         "NEC Solar & EV Calculator covers both, plus PV string sizing and EV charger circuits, under NEC 2023, according to its App Store listing."),
        ("Is there an NEC solar app for utility scale plants?",
         "FieldWatt is built for utility scale commissioning and O&M crews: string sizing, the 156 percent rule, fuse checks, commissioning checks, inverter fault codes and site forms, offline, citing NEC 2017 to 2026."),
        ("Which NEC editions does FieldWatt cite?",
         "2017, 2020, 2023 and 2026. Each calculation shows the formula, the worked steps and the code section for the selected year."),
        ("Does FieldWatt size EV charger circuits?",
         "No. For EV work, PlugWatt is our EV charger toolkit, and NEC Solar & EV Calculator includes an Article 625 circuit module."),
    ],
    disclaimer="FieldWatt is a field aid, not a substitute for the NEC, NFPA 70E, the PE stamped drawings, the AHJ, or manufacturer manuals. " + note("NEC Solar & EV Calculator", "its developer, V PUGAZHENTHI"),
))


def add_guide_link(p):
    """Adds the page to the app's Guides list built by build_answer_pages.py."""
    index = SITE / p["app"] / "index.html"
    t = index.read_text()
    href = f"/{p['app']}/{p['slug']}"
    if href in t:
        return
    end = t.index("<!-- answer-guides:end -->")
    ul_end = t.rindex("      </ul>", 0, end)
    line = f'        <li><a href="{href}">{p["link"]}</a></li>\n'
    index.write_text(t[:ul_end] + line + t[ul_end:])


def main():
    for p in PAGES:
        out = SITE / p["app"] / p["slug"]
        out.write_text(render(p))
        add_guide_link(p)
        print("wrote", out.relative_to(SITE))


if __name__ == "__main__":
    main()
