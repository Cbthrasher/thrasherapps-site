#!/usr/bin/env python3
"""Builds the answer pages: one page per buyer question that AI search missed.

Why this exists: on 3 December 2026 we asked ChatGPT and Google AI Mode 18
buyer questions with no brand names in them. Our apps were named wherever a page
on this site already answered the exact question (fault codes, state forms,
inverter codes) and missed wherever the app has the feature but no page says so
in the buyer's own words (commissioning checklists, battery calculations, UPS
runtime, digital MOP, asking a case file questions, one time purchase photo
cleaners). Each page here answers one of those questions directly, shows the
actual method, and is honest about what is free and what needs Pro.

Every product claim is taken from the app's live App Store description.
Change a price or a free tier there and change it here the same day.

    python3 scripts/build_answer_pages.py
"""

import html
import json
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent

STYLE = """
    .ans{max-width:760px}
    .ansLead{font-size:1.08em;background:#EFF6FF;border:1px solid #BFDBFE;border-radius:12px;padding:16px 18px;margin:14px 0;color:#1E3A5F}
    .ans h2{margin-top:28px}
    .ans table{border-collapse:collapse;width:100%;margin:10px 0;font-variant-numeric:tabular-nums}
    .ans td,.ans th{border:1px solid #E5E7EB;padding:8px 10px;text-align:left;vertical-align:top}
    .ans th{background:#F8FAFC}
    .tblWrap{overflow-x:auto}
    .work{background:#F8FAFC;border:1px solid #E5E7EB;border-radius:12px;padding:14px 18px;font-variant-numeric:tabular-nums}
    .work p{margin:4px 0}
    .refCta{background:#0F172A;color:#fff;border-radius:12px;padding:18px;margin:24px 0}
    .refCta a.btn{background:#007AFF;color:#fff;border:0}
    .refCta p{color:#CBD5E1;margin:6px 0 12px}
    .faq h3{font-size:1.02em;margin:18px 0 4px}
    .crumb{font-size:.9em;color:#475569;margin-bottom:6px}
"""

ANALYTICS = """<!-- Cloudflare Web Analytics --><script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "b89f3a0b9dd94ecb991c6e31aae799f8"}'></script><!-- End Cloudflare Web Analytics -->"""


def esc(s):
    return html.escape(s, quote=True)


def render(p):
    app, appname, appid = p["app"], p["appname"], p["appid"]
    store = f"https://apps.apple.com/us/app/id{appid}"
    url = f"https://thrasherapps.com/{app}/{p['slug']}"
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in p["faq"]
        ],
    }
    app_ld = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": p["storename"],
        "operatingSystem": p.get("os", "iOS"),
        "applicationCategory": p["category"],
        "description": p["lead_plain"],
        "url": f"https://thrasherapps.com/{app}/",
        "downloadUrl": store,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "publisher": {"@type": "Organization", "name": "ThrasherApps",
                      "url": "https://thrasherapps.com/"},
    }
    faq_html = "\n".join(
        f"        <h3>{esc(q)}</h3>\n        <p>{esc(a)}</p>" for q, a in p["faq"])
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="apple-itunes-app" content="app-id={appid}" />
  <title>{esc(p['title'])}</title>
  <meta name="description" content="{esc(p['meta'])}" />
  <link rel="canonical" href="{url}" />
  <meta property="og:title" content="{esc(p['title'])}" />
  <meta property="og:description" content="{esc(p['meta'])}" />
  <meta property="og:url" content="{url}" />
  <link rel="stylesheet" href="/assets/site.css">
  <style>{STYLE}  </style>
  <script type="application/ld+json">
{json.dumps(faq_ld, indent=2)}
  </script>
  <script type="application/ld+json">
{json.dumps(app_ld, indent=2)}
  </script>
</head>
<body>
  <header class="site-header">
    <div class="container nav">
      <a class="brand" href="/">ThrasherApps</a>
      <nav class="nav-links">
        <a href="/">Home</a>
        <a href="/apps.html">Apps</a>
        <a href="/{app}/">{esc(appname)}</a>
        <a href="/{app}/support.html">Support</a>
      </nav>
    </div>
  </header>
  <section class="section">
    <div class="container ans">
      <div class="crumb"><a href="/{app}/">{esc(appname)}</a></div>
      <h1 class="h2">{esc(p['h1'])}</h1>
      <div class="ansLead">{p['lead_html']}</div>
{p['body']}
      <div class="refCta">
        <strong>{esc(p['cta_head'])}</strong>
        <p>{esc(p['cta_text'])}</p>
        <a class="btn" href="{store}">Get {esc(appname)} on the App Store</a>
      </div>
      <h2>Questions people ask</h2>
      <div class="faq">
{faq_html}
      </div>
      <p class="mt-3" style="font-size:.85em;color:#475569">{esc(p['disclaimer'])}</p>
    </div>
  </section>
  <footer class="site-footer">
    <div class="container">
      <div>© 2026 ThrasherApps.com</div>
      <div class="mt-2">
        <a href="/{app}/">{esc(appname)}</a> ·
        <a href="/{app}/privacy.html">Privacy</a> ·
        <a href="/{app}/terms.html">Terms</a> ·
        <a href="/{app}/support.html">Support</a>
      </div>
    </div>
  </footer>
{ANALYTICS}
</body>
</html>
"""


FIELD_DISCLAIMER = ("These notes are a field aid, not a substitute for the governing codes, the "
                    "authority having jurisdiction, the engineered drawings, or the manufacturer "
                    "manuals. Calculations are estimates to be verified by a qualified person.")

PAGES = []

# 1. LoopWatt: fire alarm battery calculation
PAGES.append(dict(
    app="loopwatt", appname="LoopWatt", appid="6790129179",
    storename="LoopWatt: Fire Alarm NFPA 72", category="BusinessApplication",
    slug="fire-alarm-battery-calculation.html",
    title="Fire Alarm Battery Calculation App and Worked Example | LoopWatt",
    meta="How to size a fire alarm panel battery under NFPA 72: 24 hours of standby plus the alarm period, a safety factor, and the next standard battery. Worked example and an offline iPhone calculator.",
    h1="Fire alarm battery calculation: the method, a worked example, and an app that does it",
    lead_plain="LoopWatt is an offline iPhone and iPad app for fire alarm technicians. Its battery and secondary power calculator sizes the panel battery from standby and alarm current, shows the formula and worked steps, cites NFPA 72 for your edition, and suggests the next standard battery size.",
    lead_html="<strong>Short answer:</strong> LoopWatt is an offline iPhone and iPad app for fire alarm technicians. Its battery and secondary power calculator takes your standby and alarm current, applies 24 hours of standby plus the alarm period and the aging factor, and returns the required amp hours and the next standard battery, with the formula, the worked steps, and the NFPA 72 citation for the 2016, 2019, 2022, or 2025 edition.",
    body="""      <h2>The calculation</h2>
      <p>NFPA 72 requires secondary power to run the system for 24 hours in standby and then operate the alarm load for the required alarm period: 5 minutes for a typical fire alarm system, 15 minutes for an emergency voice alarm communication system. The battery is then sized up with a safety factor for aging, commonly 20 percent, and rounded up to the next standard size.</p>
      <div class="work">
        <p>Standby Ah = total standby current (A) × 24 h</p>
        <p>Alarm Ah = total alarm current (A) × alarm period (h)</p>
        <p>Required Ah = (Standby Ah + Alarm Ah) × safety factor</p>
      </div>
      <h2>Worked example</h2>
      <p>A panel with a standby draw of 0.45 A and an alarm draw of 2.10 A, 5 minute alarm period, 20 percent safety factor:</p>
      <div class="work">
        <p>Standby: 0.45 A × 24 h = 10.80 Ah</p>
        <p>Alarm: 2.10 A × (5 ÷ 60) h = 0.175 Ah</p>
        <p>Subtotal: 10.975 Ah</p>
        <p>With safety factor: 10.975 × 1.20 = 13.17 Ah</p>
        <p>Next standard battery: 18 Ah (a pair of 12 V 18 Ah batteries on a 24 V panel)</p>
      </div>
      <p>Most of the requirement is standby. Supervisory current from every module, detector, and annunciator adds up over 24 hours, which is why a missing device in the current draw list is the usual cause of an undersized battery.</p>
      <h2>Where the numbers come from</h2>
      <ul>
        <li>Standby and alarm current for the panel and every device, from the manufacturer data sheets. LoopWatt carries a device current draw library to start from.</li>
        <li>The alarm period your system type requires under the edition your authority having jurisdiction adopted.</li>
        <li>The panel manufacturer's battery calculation sheet, which governs where it differs.</li>
      </ul>
      <h2>Free and Pro</h2>
      <p>LoopWatt is free to download. The reference library search, unit conversions, and end of line resistor reference are free forever. The battery calculator is part of LoopWatt Pro, along with notification circuit voltage drop, candela, audibility and detector spacing, the inspection flow with the Record of Inspection and Testing PDF, every form, and the troubleshooting trees. Monthly and annual plans start with a 7 day free trial, so you can size a real battery before paying.</p>
""",
    cta_head="Size the battery on site, with no signal",
    cta_text="LoopWatt works in basements and mechanical rooms with zero coverage. No account, no ads, no tracking.",
    faq=[
        ("How do you calculate fire alarm battery size?",
         "Multiply total standby current by 24 hours, add total alarm current multiplied by the alarm period (5 minutes for a typical fire alarm system, 15 minutes for emergency voice alarm communication), multiply by a safety factor, commonly 1.2, and round up to the next standard battery size."),
        ("Is there an app for fire alarm battery calculations?",
         "Yes. LoopWatt for iPhone and iPad has a battery and secondary power calculator that applies the 24 hour standby and alarm period, the aging factor, and suggests the next standard battery, citing NFPA 72 for the selected edition. It works offline."),
        ("What safety factor is used for fire alarm batteries?",
         "A 20 percent margin (a factor of 1.2) is the common practice and what many panel manufacturers build into their battery worksheets. Follow the panel manufacturer's sheet where it differs."),
        ("How long must a fire alarm battery last?",
         "Under NFPA 72, 24 hours of standby followed by the required alarm period, 5 minutes for most fire alarm systems and 15 minutes for emergency voice alarm communication systems. Check the edition adopted by your authority having jurisdiction."),
    ],
    disclaimer="LoopWatt is a field aid, not a substitute for NFPA 72, NEC Article 760, the engineered drawings, or the manufacturer manuals. Work must be performed and verified by a qualified, certified person. Calculations are estimates to be verified by a qualified person.",
))

# 2. FieldWatt: NEC solar calculator
PAGES.append(dict(
    app="fieldwatt", appname="FieldWatt", appid="6787932579",
    storename="FieldWatt: Solar PV Toolkit", category="BusinessApplication",
    slug="nec-solar-calculator.html",
    title="NEC Solar Calculator App for iPhone: String Size, 690.8 and Voltage Drop | FieldWatt",
    meta="Offline NEC solar calculators for iPhone: max and min string size (690.7), DC conductor sizing with the 156 percent rule (690.8), fuse checks (690.9), and voltage drop, each with worked steps.",
    h1="NEC solar calculator app for iPhone, with the worked steps",
    lead_plain="FieldWatt is an offline iPhone and iPad app for solar commissioning and O&M technicians. It calculates max and min string size with temperature correction (NEC 690.7), DC conductor sizing with the 156 percent rule and derates (690.8), fuse and OCPD checks (690.9), voltage drop, and insulation resistance thresholds, showing the formula and code citation for NEC 2017, 2020, 2023, or 2026.",
    lead_html="<strong>Short answer:</strong> FieldWatt is an offline iPhone and iPad app for solar technicians. It calculates max and min string size with cold and hot temperature correction (NEC 690.7), DC conductor sizing with the 156 percent rule plus ambient and fill derates (690.8), fuse and OCPD checks (690.9), voltage drop for long runs, and insulation resistance pass thresholds. Every result shows the formula, the worked steps, and the citation for NEC 2017, 2020, 2023, or 2026.",
    body="""      <h2>Max string size, NEC 690.7</h2>
      <p>Module open circuit voltage rises as the module gets colder. The maximum system voltage is the string's Voc corrected to the lowest expected ambient temperature, and it must stay under the inverter and module voltage rating.</p>
      <div class="work">
        <p>Voc(cold) = Voc(STC) × [1 + (T(min) − 25 °C) × temperature coefficient of Voc]</p>
        <p>Max modules per string = rating ÷ Voc(cold), rounded down</p>
      </div>
      <h2>Worked example</h2>
      <p>Module Voc 49.5 V, temperature coefficient −0.28 percent per °C, record low −10 °C, 1500 V system:</p>
      <div class="work">
        <p>Voc(cold) = 49.5 × [1 + (−10 − 25) × (−0.0028)] = 49.5 × 1.098 = 54.35 V</p>
        <p>Max modules = 1500 ÷ 54.35 = 27.6, so 27 modules</p>
      </div>
      <h2>DC conductor sizing, the 156 percent rule</h2>
      <p>NEC 690.8 takes the maximum circuit current as 125 percent of Isc for irradiance above standard conditions, then requires the conductor to carry 125 percent of that for continuous duty: 1.25 × 1.25 = 1.56. For a module Isc of 13.9 A, the conductor must carry 13.9 × 1.56 = 21.7 A before ambient temperature and conduit fill derates are applied.</p>
      <h2>Free and Pro</h2>
      <p>FieldWatt is free to download. The free tier includes the full reference library with search, the voltage drop calculator, and unit conversions. String sizing, conductor sizing, fuse checks, insulation resistance, performance ratio, and the commissioning Voc and Isc checks are part of FieldWatt Pro, which has a 7 day free trial on the annual plan.</p>
""",
    cta_head="Built for plants with no cell signal",
    cta_text="Every calculator, reference, and form ships inside the app. No account, no ads, no analytics.",
    faq=[
        ("Is there an NEC solar calculator app for iPhone?",
         "Yes. FieldWatt for iPhone and iPad calculates string size with temperature correction (NEC 690.7), DC conductor sizing with the 156 percent rule (690.8), fuse and OCPD checks (690.9), and voltage drop, showing the worked steps and the code citation. It works offline."),
        ("How do you calculate the maximum number of solar modules in a string?",
         "Correct the module Voc to the lowest expected ambient temperature using its temperature coefficient, then divide the inverter or system voltage rating by the corrected Voc and round down."),
        ("What is the 156 percent rule in NEC 690.8?",
         "PV source circuit current is taken as 125 percent of Isc, and conductors must carry 125 percent of that for continuous duty. 1.25 times 1.25 is 1.5625, so conductors are sized for about 156 percent of Isc before derates."),
        ("Which NEC editions does FieldWatt support?",
         "2017, 2020, 2023, and 2026. You pick the edition and every result cites it."),
    ],
    disclaimer="FieldWatt is a field aid, not a substitute for the NEC, NFPA 70E, the PE stamped drawings, the authority having jurisdiction, or manufacturer manuals. Calculations are estimates to be verified by a qualified person.",
))

# 3. StoreWatt: BESS commissioning checklist
PAGES.append(dict(
    app="storewatt", appname="StoreWatt", appid="6788153038",
    storename="StoreWatt: BESS Field Toolkit", category="BusinessApplication",
    slug="bess-commissioning-checklist.html",
    title="BESS Commissioning Checklist App for Battery Storage Sites | StoreWatt",
    meta="What a battery energy storage commissioning checklist covers, from pre energization checks to fire and gas verification and acceptance, and an offline iPhone app that turns it into signed PDF records.",
    h1="BESS commissioning checklist: what it covers, and an offline app for the records",
    lead_plain="StoreWatt is an offline iPhone and iPad app for battery energy storage commissioning crews and O&M technicians. It includes commissioning and acceptance records, fire and gas verification, a LOTO permit built for stranded energy, an energized work permit, JHA tailboards, and work orders, all with photos, signatures, and PDF export that queues until signal returns.",
    lead_html="<strong>Short answer:</strong> StoreWatt is an offline iPhone and iPad app for battery energy storage crews. Its site paperwork includes commissioning and acceptance records, fire and gas verification, a LOTO permit built for stranded energy, an energized work permit, an ERP drill log, JHA tailboards, work orders, and O&amp;M checklists, with photos, signatures, crew sign in, and a whole site packet exported as one PDF.",
    body="""      <h2>What a BESS commissioning checklist covers</h2>
      <p>Every integrator and owner has its own commissioning plan, and the manufacturer's procedure governs. The checklist almost always moves through the same stages:</p>
      <div class="tblWrap"><table>
        <tr><th>Stage</th><th>Typical checks</th></tr>
        <tr><td>Mechanical completion</td><td>Enclosure placement and anchoring, clearances, torque marks on DC and AC terminations, grounding and bonding, labeling.</td></tr>
        <tr><td>Pre energization</td><td>Insulation resistance on DC and AC circuits, polarity, string and rack voltages within spread, contactor and disconnect operation, LOTO in place for a system that cannot be fully de energized.</td></tr>
        <tr><td>Fire and life safety</td><td>Gas and smoke detection, suppression or deflagration venting as designed, alarm signals reaching the monitoring point, as required under NFPA 855 and the site emergency response plan.</td></tr>
        <tr><td>BMS and communications</td><td>Every rack reporting, cell voltages and temperatures plausible, CAN and Modbus links to the PCS and EMS, alarms and trips tested.</td></tr>
        <tr><td>PCS and grid</td><td>Protection settings as approved, synchronization, charge and discharge at stepped power, ride through and interconnection settings per the utility agreement and IEEE 1547.</td></tr>
        <tr><td>EMS and acceptance</td><td>Dispatch commands followed, SOC limits respected, capacity and round trip efficiency tests, punch list closed, signed acceptance record.</td></tr>
      </table></div>
      <h2>Why the records matter</h2>
      <p>A battery is always energized. Lockout tagout cannot fully de energize it and DC arcs do not self extinguish, so the records are proof that each stage was verified before the next began. StoreWatt is built around that: safety guidance runs through every calculator, reference entry, decision tree, and form.</p>
      <h2>Free and Pro</h2>
      <p>StoreWatt is free to download. The reference library with search, the SOC and usable energy calculator, and the unit converter are free forever. All ten forms with PDF export, the full calculator suite, the receipt tracker, and the decision trees are part of StoreWatt Pro. The annual plan starts with a 7 day free trial.</p>
""",
    cta_head="Commissioning records, finished before you leave the site",
    cta_text="Everything works with zero connectivity. Emails queue in the outbox until you find signal. No account, no server.",
    faq=[
        ("Is there an app for BESS commissioning checklists?",
         "Yes. StoreWatt for iPhone and iPad includes commissioning and acceptance records, fire and gas verification, LOTO and energized work permits, and JHA tailboards, with photos, signatures, and PDF export. It works offline at sites with no signal."),
        ("What is checked when commissioning a battery energy storage system?",
         "Mechanical completion and terminations, insulation resistance and polarity before energization, fire and gas detection and suppression, BMS communications and alarms, PCS protection and grid synchronization, and EMS dispatch with capacity and efficiency acceptance tests. The manufacturer's procedure governs."),
        ("Why can't lockout tagout fully de energize a BESS?",
         "Battery cells store energy chemically and stay energized whatever the disconnect position, so isolation divides the system into smaller energized sections rather than removing the hazard. StoreWatt's LOTO permit is built for that stranded energy."),
        ("Does StoreWatt need an internet connection?",
         "No. All content ships inside the app. There is no account and no server, and outgoing email waits in the outbox until you have signal."),
    ],
    disclaimer="StoreWatt is a field aid, not a substitute for NFPA 855, UL 9540 and UL 9540A, the NEC, NFPA 70E, IEEE 1547, the IFC, manufacturer manuals, or the site PE stamped drawings and Emergency Response Plan. An ESS qualified person is required for safety critical work.",
))

# 4. PlugWatt: EV charger commissioning checklist
PAGES.append(dict(
    app="plugwatt", appname="PlugWatt", appid="6788584092",
    storename="PlugWatt: EV Charging Toolkit", category="BusinessApplication",
    slug="ev-charger-commissioning-checklist.html",
    title="EV Charger Commissioning Checklist App for Level 2 and DC Fast | PlugWatt",
    meta="What an EV charger commissioning and site acceptance checklist covers, including the UL 2231 trip test, pilot states, and OCPP connection, and an offline iPhone app that turns it into a signed PDF.",
    h1="EV charger commissioning checklist: what it covers, and an offline app for it",
    lead_plain="PlugWatt is an offline iPhone and iPad app for EV charging technicians. Its forms include commissioning and site acceptance testing with the UL 2231 trip test, preventive maintenance, LOTO and energized work permits, OCPP configuration records, work orders, and JHA tailboards, prefilled from company, crew, and site profiles and exported as one combined PDF.",
    lead_html="<strong>Short answer:</strong> PlugWatt is an offline iPhone and iPad app for EV charging technicians. It includes a commissioning and site acceptance test form with the UL 2231 trip test, plus OCPP configuration records, preventive maintenance, LOTO and energized work permits, PPE assessment and glove log, work orders, and JHA tailboards. Photos and signatures are captured on site and a whole site packet exports as one PDF.",
    body="""      <h2>What an EV charger commissioning checklist covers</h2>
      <p>The manufacturer's commissioning procedure governs, and network operators add their own steps. A site acceptance checklist for Level 2 or DC fast charging usually covers:</p>
      <div class="tblWrap"><table>
        <tr><th>Area</th><th>Typical checks</th></tr>
        <tr><td>Installation</td><td>Circuit sized at 125 percent of the continuous load (NEC 625.42) or managed by an EVEMS, overcurrent device and conductor match the nameplate, disconnect where required, torque, grounding, clearances and bollards.</td></tr>
        <tr><td>Power up</td><td>Input voltage and phase rotation, no faults on boot, firmware version recorded.</td></tr>
        <tr><td>Personnel protection</td><td>Ground fault and charging circuit interrupting device trip test per UL 2231, recorded with the result.</td></tr>
        <tr><td>Vehicle side</td><td>Control pilot moves through states A, B, and C correctly, duty cycle matches the advertised current, connector and cable condition, and for DC the CCS or NACS handshake completes.</td></tr>
        <tr><td>Network side</td><td>OCPP connection to the backend, charge point identity and URL recorded, authorization works, a test session starts, meters, and stops cleanly.</td></tr>
        <tr><td>Close out</td><td>Signage and labels, photos, the test session record, customer sign off.</td></tr>
      </table></div>
      <h2>When a check fails</h2>
      <p>Almost every field failure is one of three things: a power electronics fault, a vehicle handshake failure, or a backend problem. PlugWatt's six guided decision trees and its OCPP and control pilot references are built to tell you which one, fast, before you write it up.</p>
      <h2>Free and Pro</h2>
      <p>PlugWatt is free to download. The reference library and core calculators are free. The forms module, the full calculator suite, and every guided tree are part of PlugWatt Pro: $6.99 monthly, $49.99 annually with a 7 day free trial, or a one time $99.99 lifetime purchase.</p>
""",
    cta_head="Finish the paperwork before you leave the site",
    cta_text="Everything works with zero signal. Packets queue in the outbox until you are back in range. No account, no ads, no data collection.",
    faq=[
        ("Is there an app for EV charger commissioning checklists?",
         "Yes. PlugWatt for iPhone and iPad has a commissioning and site acceptance test form with the UL 2231 trip test, plus OCPP configuration records and work orders, with photos, signatures, and PDF export. It works offline."),
        ("What should be tested when commissioning an EV charger?",
         "Circuit sizing and terminations, input voltage, the ground fault or charging circuit interrupting device trip test, control pilot states and duty cycle, the DC handshake for fast chargers, the OCPP connection to the backend, and a complete test session. The manufacturer's procedure governs."),
        ("What is the UL 2231 trip test?",
         "UL 2231 covers personnel protection systems for EV supply equipment. The commissioning trip test confirms the protection device opens the circuit on a ground fault, and the result is recorded on the acceptance form."),
        ("How much does PlugWatt cost?",
         "It is free to download with a free reference library and core calculators. PlugWatt Pro is $6.99 a month, $49.99 a year with a 7 day free trial, or $99.99 once for lifetime access."),
    ],
    disclaimer="PlugWatt is a field aid, not a substitute for the NEC, UL standards, manufacturer manuals, or the site engineered drawings. A qualified person must verify all results.",
))

# 5. RackWatt: digital MOP
PAGES.append(dict(
    app="rackwatt", appname="RackWatt", appid="6790170168",
    storename="RackWatt: Data Center MOP", category="BusinessApplication",
    slug="digital-method-of-procedure.html",
    title="Digital Method of Procedure (MOP) App for Data Centers | RackWatt",
    meta="Execute a data center Method of Procedure step by step on an iPhone or iPad: initial and timestamp every line, record readings, sign, and export a PDF record. Works offline in the data hall.",
    h1="Digital Method of Procedure app for data center technicians",
    lead_plain="RackWatt is an offline iPhone and iPad app that digitizes the data center Method of Procedure. Build or edit a MOP, then execute it step by step: initial every line, capture automatic timestamps, add notes, photos, and readings, finish with technician, peer reviewer, and manager signatures, and export a signed PDF record.",
    lead_html="<strong>Short answer:</strong> RackWatt is an offline iPhone and iPad app that digitizes the Method of Procedure. Build or edit a MOP, then execute it step by step: initial every line with an automatic timestamp, add notes, photos, and readings, and finish with technician, peer reviewer, and manager signatures. It exports a signed PDF record for the operations file, and it works with no connectivity inside the data hall.",
    body="""      <h2>What a digital MOP has to capture</h2>
      <p>A Method of Procedure exists so that critical work happens in a known order with a known way back. Paper MOPs fail in predictable places: a skipped initial, a reading written from memory, a signature collected afterwards. A digital MOP should make those impossible to miss.</p>
      <div class="tblWrap"><table>
        <tr><th>Requirement</th><th>How RackWatt handles it</th></tr>
        <tr><td>Authorization before work starts</td><td>Pre execution guardrails confirm authorization, risk level, the current redundancy state, and the back out plan.</td></tr>
        <tr><td>Every step accounted for</td><td>Each line is initialed and timestamped automatically as it is completed.</td></tr>
        <tr><td>Evidence</td><td>Notes, photos, and readings attached to the step they belong to.</td></tr>
        <tr><td>A way back</td><td>Pause or abort with a reason, with a hard prompt to execute the back out plan. Aborted records are signed and show the outcome.</td></tr>
        <tr><td>Accountability</td><td>Technician, peer reviewer, and manager signatures, then a signed PDF record.</td></tr>
      </table></div>
      <h2>Where it fits</h2>
      <p>RackWatt runs on one device, with no server and no account, so it works in radio hostile, access controlled data halls. If your organization needs a central procedure library with approval routing across many sites, an enterprise platform is the better fit. RackWatt is for the technician or commissioning agent executing the work, who needs the record to be complete when they walk out.</p>
      <p>Alongside the MOP, RackWatt carries Standard and Emergency Operating Procedure libraries, commissioning levels one through five, rounds and readings with out of range flagging, LOTO and energized work permits, and a power and cooling calculator suite.</p>
      <h2>Free and Pro</h2>
      <p>RackWatt is free to download. The reference library, the three phase and delta T calculators, and opening or exporting records already signed are free. Running procedures, the other calculators, the decision trees, and the redundancy model are part of RackWatt Pro: $9.99 monthly or $79.99 yearly, and the yearly plan starts with a 7 day free trial.</p>
""",
    cta_head="A complete record, even with no connectivity",
    cta_text="No account, no cloud, no analytics, no third party SDK. Procedures and records stay on the device.",
    faq=[
        ("Is there an app to execute a data center MOP digitally?",
         "Yes. RackWatt for iPhone and iPad executes a Method of Procedure step by step, with initials and automatic timestamps on every line, readings and photos, three signatures, and a signed PDF export. It works offline."),
        ("What is a Method of Procedure in a data center?",
         "A MOP is the written, approved, step by step procedure for work that could affect critical load, such as UPS maintenance or switching. It states the authorization, the redundancy state, each step in order, and the back out plan."),
        ("What should a digital MOP record?",
         "Who authorized the work, the redundancy state before it began, each step initialed and timestamped, readings and photos, any pause or abort with its reason, and the final signatures."),
        ("Does RackWatt need a server or an account?",
         "No. It runs entirely on the device with no account, no cloud, and no analytics, which is why it works inside the data hall."),
    ],
    disclaimer="RackWatt is a field aid, not a substitute for the site approved procedures, the manufacturer manuals, NFPA 70E, the site arc flash study, or the engineer of record.",
))

# 6. RackWatt: UPS runtime calculator
PAGES.append(dict(
    app="rackwatt", appname="RackWatt", appid="6790170168",
    storename="RackWatt: Data Center MOP", category="BusinessApplication",
    slug="ups-runtime-calculator.html",
    title="UPS Battery Runtime Calculator App for Data Center Technicians | RackWatt",
    meta="How to estimate UPS battery runtime from battery energy, load, and inverter efficiency, with a worked example, and an offline iPhone calculator that shows its steps.",
    h1="UPS battery runtime calculator: the estimate, a worked example, and an app that shows its steps",
    lead_plain="RackWatt is an offline iPhone and iPad app for data center critical facilities technicians. Its power and cooling suite includes UPS battery runtime, UPS sizing and loading, generator fuel runtime, three phase power, rack power density, PUE, and redundancy modeling, and every result shows the formula, the source, and the intermediate steps.",
    lead_html="<strong>Short answer:</strong> RackWatt is an offline iPhone and iPad app for data center technicians. Its calculator suite includes UPS battery runtime, UPS sizing and loading, generator fuel runtime, three phase power, rack power density, PUE, and redundancy modeling for N, N plus 1, 2N, and 2N plus 1. Every result shows the formula, the source, and the intermediate steps.",
    body="""      <h2>The first order estimate</h2>
      <div class="work">
        <p>Battery energy (Wh) = number of blocks × block voltage × amp hour rating</p>
        <p>Runtime (h) ≈ battery energy × usable fraction × inverter efficiency ÷ load (W)</p>
      </div>
      <p>The usable fraction accounts for the fact that a battery delivers fewer amp hours at a high discharge rate than its rating suggests, and for end of life capacity. It is the number that makes simple runtime math optimistic.</p>
      <h2>Worked example</h2>
      <p>A string of 40 blocks of 12 V 100 Ah, a 150 kW load, inverter efficiency 94 percent, usable fraction 0.8:</p>
      <div class="work">
        <p>Battery energy: 40 × 12 × 100 = 48,000 Wh</p>
        <p>Delivered: 48,000 × 0.8 × 0.94 = 36,096 Wh</p>
        <p>Runtime: 36,096 ÷ 150,000 = 0.24 h, about 14 minutes</p>
      </div>
      <h2>Check it against the curve</h2>
      <p>A runtime estimate is a sanity check, not a design value. The battery manufacturer's constant power discharge tables and the UPS vendor's runtime tool govern, and battery age and temperature move the answer. Use the estimate to catch a load that has quietly outgrown its runtime, then confirm with the curve.</p>
      <h2>Free and Pro</h2>
      <p>RackWatt is free to download. The reference library and the three phase and delta T calculators are free. UPS runtime and the rest of the calculator suite are part of RackWatt Pro: $9.99 monthly or $79.99 yearly, and the yearly plan starts with a 7 day free trial.</p>
""",
    cta_head="Power and cooling math that shows its work",
    cta_text="Fully offline for the data hall. No account, no cloud, no analytics.",
    faq=[
        ("Is there a UPS runtime calculator app for iPhone?",
         "Yes. RackWatt for iPhone and iPad includes a UPS battery runtime calculator alongside UPS sizing, generator fuel runtime, and redundancy modeling, each showing the formula and steps. It works offline."),
        ("How do you estimate UPS battery runtime?",
         "Multiply the battery energy in watt hours by a usable fraction and the inverter efficiency, then divide by the load in watts. Confirm the result against the battery manufacturer's constant power discharge tables."),
        ("Why is my real UPS runtime shorter than the calculation?",
         "Batteries deliver less capacity at high discharge rates, lose capacity with age and at low temperature, and the load may have grown. The manufacturer's discharge curve accounts for rate; a battery test accounts for age."),
    ],
    disclaimer="RackWatt is a field aid, not a substitute for the site approved procedures, the manufacturer manuals, NFPA 70E, the site arc flash study, or the engineer of record. Calculations are estimates to be verified by a qualified person.",
))

# 7. TrialMate: ask your case file
PAGES.append(dict(
    app="trialmate", appname="TrialMate", appid="6748589882",
    storename="TrialMate: Attorney Case Prep", category="BusinessApplication",
    os="iOS, iPadOS, macOS",
    slug="ask-your-case-file.html",
    title="AI That Answers Questions About Your Case File, With Page Citations | TrialMate",
    meta="Ask a question about your case in plain words and get answers drawn only from your own documents, each quoting the page it rests on, depositions cited by page and line. For attorneys who do their own trial prep.",
    h1="An AI that answers questions about your case file, and shows you the page",
    lead_plain="TrialMate is a trial preparation app for attorneys on iPhone, iPad, and Mac. Its Ask This Case feature answers plain language questions using only the documents in that case. Every statement quotes the page it rests on, depositions are cited by page and line, each quotation is confirmed on the cited page before it is shown, and when the file does not answer, TrialMate says so.",
    lead_html="<strong>Short answer:</strong> TrialMate is a trial preparation app for attorneys on iPhone, iPad, and Mac. Ask This Case answers a question in plain words using only the documents in that case. Every statement quotes the page it rests on, a deposition is cited by page and line, and TrialMate confirms each quotation is on the page it cites before showing it. When the file does not answer the question, it says so.",
    body="""      <h2>How it answers</h2>
      <ul>
        <li><strong>Only your documents.</strong> Answers are drawn from the PDFs, scans, and photos imported into that case. TrialMate reads the text and runs OCR on scanned pages.</li>
        <li><strong>Every statement has a page.</strong> Answers quote the page they rest on; depositions are cited by page and line.</li>
        <li><strong>Quotes are checked before you see them.</strong> TrialMate confirms each quotation appears on the page it cites.</li>
        <li><strong>It says when the file is silent.</strong> If the documents do not answer the question, you are told that rather than given a guess.</li>
        <li><strong>Evidence questions search the rules.</strong> Questions about evidence law also search the Federal Rules of Evidence, which ship on the device.</li>
      </ul>
      <h2>Examples of questions</h2>
      <ul>
        <li>What did the officer say about the lighting at the scene?</li>
        <li>When did the defendant first learn about the contract change?</li>
        <li>Where does any witness mention the second vehicle?</li>
      </ul>
      <h2>Private by design</h2>
      <p>Cases stay on your device and in your own private iCloud backup, which you can switch off. AI features run only when you tap them, only material from the case you are working in is sent, and it goes only to AI providers that keep no copy of it. No advertising, no tracking, no account.</p>
      <h2>The rest of trial prep</h2>
      <p>TrialMate also builds the case chronology, prepares direct and cross examination for each witness, summarizes documents with checked quotations, and drafts openings, closings, and motion outlines from your own record.</p>
      <h2>Free and Pro</h2>
      <p>TrialMate is free for two active cases with the whole app inside them. Pro removes the case limit and unlocks the AI features, including Ask This Case: $19.99 a month or $149.99 a year, with a one week free trial.</p>
""",
    cta_head="Prep at your desk, then take it to court",
    cta_text="Runs on iPhone, iPad, and Mac with your cases synced through your own iCloud.",
    faq=[
        ("Is there an AI app that answers questions about my case file?",
         "Yes. TrialMate for iPhone, iPad, and Mac answers plain language questions using only the documents in your case, quotes the page each statement rests on, cites depositions by page and line, and says so when the file does not answer."),
        ("How does TrialMate prevent made up quotations?",
         "Before an answer is shown, TrialMate confirms each quotation appears on the page it cites. In drafts, the AI is told not to cite cases, and any case or rule citation that appears anyway is marked unverified."),
        ("Where do my case documents go?",
         "They stay on your device and in your own private iCloud backup, which you can turn off. When you use an AI feature, only material from the current case is sent, and only to AI providers that keep no copy."),
        ("How much does TrialMate cost?",
         "Free for two active cases. Pro is $19.99 a month or $149.99 a year with a one week free trial, and unlocks unlimited cases and the AI features."),
    ],
    disclaimer="TrialMate is a preparation aid, not legal advice. Check every draft and citation before you rely on it.",
))

# 8. Winnow: duplicate photo cleaner, one time purchase
PAGES.append(dict(
    app="winnow", appname="Winnow", appid="6787541045",
    storename="Winnow Photo Cleaner", category="UtilitiesApplication",
    slug="duplicate-photo-cleaner-one-time-purchase.html",
    title="Duplicate Photo Cleaner for iPhone With a One Time Purchase, No Ads | Winnow",
    meta="Winnow finds duplicate, similar, and blurry photos and large videos on iPhone, entirely on device. Free to delete exact duplicates and screenshots; Pro is a one time $9.99. No ads, no tracking, no weekly plans.",
    h1="A duplicate photo cleaner for iPhone you pay for once",
    lead_plain="Winnow is an iPhone app that finds exact duplicate photos, similar shots, blurry photos, screenshots, bursts, and large or duplicate videos, all on device. Deleting exact duplicates and screenshots is free. Pro is a one time $9.99 purchase, with an optional $4.99 annual plan. No ads, no tracking, no weekly subscriptions.",
    lead_html="<strong>Short answer:</strong> Winnow is an iPhone photo cleaner with a one time purchase. It finds exact duplicates, similar shots with the best one suggested, blurry photos, screenshots, bursts, and large, duplicate, and slow motion videos, scanning entirely on your device. Deleting exact duplicate photos and screenshots is free. Pro is a single $9.99 purchase. No ads, no tracking, no weekly plans.",
    body="""      <h2>Start with what iPhone already does</h2>
      <p>The Photos app finds exact duplicates on its own: open Photos, scroll to Utilities, and tap Duplicates to merge them. If exact duplicates are all you need, that is free and built in.</p>
      <p>Winnow is for what Photos does not group: near identical shots from the same moment, blurry photos, burst series, screen recordings, slow motion clips that hold several times the frames of a normal video, edited videos that iOS keeps alongside the original, and your largest videos.</p>
      <h2>What Winnow finds</h2>
      <div class="tblWrap"><table>
        <tr><th>Photos</th><th>Videos</th></tr>
        <tr><td>Exact duplicates, matched by content<br>Similar shots, best one suggested<br>Blurry photos<br>Screenshots<br>Burst series</td>
            <td>Duplicate videos<br>Screen recordings<br>Videos five minutes or longer<br>Slow motion clips<br>Edited videos<br>Your largest videos</td></tr>
      </table></div>
      <h2>Built differently</h2>
      <ul>
        <li><strong>Pay once.</strong> Pro Lifetime is a one time $9.99. An optional $4.99 a year plan exists for people who prefer it. There are no weekly plans.</li>
        <li><strong>On device.</strong> Every scan runs on your phone. Photos and videos never leave it. No tracking, no analytics, no ads, no third party code.</li>
        <li><strong>Nothing deleted without review.</strong> Everything you remove goes to Recently Deleted in Photos for 30 days. Winnow never permanently deletes anything.</li>
        <li><strong>No scare tactics.</strong> No fake storage warnings, no countdowns.</li>
      </ul>
      <h2>Free and Pro</h2>
      <p>Free: scan everything, see the full storage breakdown, and delete exact duplicate photos and screenshots. Pro adds similar, blurry, and burst cleanup, every video tool, swipe review, and smart keep suggestions.</p>
""",
    cta_head="Get your storage back without a subscription",
    cta_text="Free to scan and clear exact duplicates. Pro is $9.99 once.",
    faq=[
        ("Is there a duplicate photo cleaner for iPhone without a subscription?",
         "Yes. Winnow's Pro unlock is a one time $9.99 purchase, and deleting exact duplicate photos and screenshots is free. An optional annual plan exists but is not required. There are no ads."),
        ("Does iPhone have a built in duplicate photo finder?",
         "Yes. In the Photos app, Utilities, then Duplicates finds and merges exact duplicates. Apps like Winnow add similar shots, blurry photos, bursts, and video cleanup."),
        ("Do my photos leave my phone when Winnow scans them?",
         "No. Every scan runs on the device. Winnow has no tracking, no analytics, and no third party code."),
        ("Can I undo a deletion?",
         "Yes. Everything Winnow removes goes to Recently Deleted in Photos and stays recoverable for 30 days."),
    ],
    disclaimer="Winnow uses the iOS Photos permission you grant and removes items only after you review and confirm them.",
))


def main():
    for p in PAGES:
        out = SITE / p["app"] / p["slug"]
        out.write_text(render(p))
        print("wrote", out.relative_to(SITE))


if __name__ == "__main__":
    main()
