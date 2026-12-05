#!/usr/bin/env python3
"""
One page per manufacturer for the fault and trouble codes the Watt apps carry.

Why: DropTube gets found because each console has its own page that answers the
exact thing a technician types ("veeder root tls 450 csld rate increase"). The
Watt apps hold the same kind of content, but on the site it sat inside long
multi brand pages, so no single page answered "notifier trouble codes" or
"sungrow error code 012". Search Console already shows those searches arriving
(inverter codes, Growatt, F45AC style codes) with nothing to land on.

Content comes only from the apps' own reference libraries, which were written
from the manufacturers' manuals. Nothing here is new technical content; it is
the same notes, grouped by brand. Re run after the app libraries change:

    python3 scripts/build_brand_code_pages.py
"""

import json
import os
from build_answer_pages import SITE, render, esc
from build_compare_pages import add_guide_link

DESKTOP = os.path.expanduser("~/Desktop")
LOOP = f"{DESKTOP}/LoopWatt/LoopWatt/Resources/ReferenceLibrary/panelLibrary.json"
FIELD = f"{DESKTOP}/FieldWatt/FieldWatt/Resources/ReferenceLibrary/inverterFaultCodes.json"
PLUG = f"{DESKTOP}/PlugWatt/PlugWatt/Resources/library/brands.json"

APPS = {
    "loopwatt": dict(appname="LoopWatt", appid="6790129179", storename="LoopWatt: Fire Alarm NFPA 72",
                     trade="fire alarm technicians"),
    "fieldwatt": dict(appname="FieldWatt", appid="6787932579", storename="FieldWatt: Solar PV Toolkit",
                      trade="utility scale solar technicians"),
    "plugwatt": dict(appname="PlugWatt", appid="6788584092", storename="PlugWatt: EV Charging Toolkit",
                     trade="EV charger technicians"),
}

SEVERITY = {"safetyCritical": "Safety critical", "caution": "Caution", "info": "Information"}


def first_sentence(s):
    i = s.find(". ")
    return s if i < 0 else s[: i + 1]


def ol(items):
    return "<ol>" + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ol>"


def ul(items):
    return "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul>"


def disclaimer(brand, appname):
    return (f"{appname} is a field aid, not a substitute for the manufacturer's manual, the governing codes, or the "
            f"authority having jurisdiction. Codes, wording and menus change by model and firmware; the manual for the "
            f"installed equipment governs. {brand} is a trademark of its owner. ThrasherApps is not affiliated with, "
            f"endorsed by, or sponsored by {brand}.")


def page(app, brand, slug, title, meta, h1, lead, codes, context_html, faq, link):
    """codes: list of dicts with code, name, meaning, severity (or None), steps, steps_label, note."""
    a = APPS[app]
    rows = "".join(
        f"<tr><td><a href=\"#c{i}\"><strong>{esc(c['code'])}</strong></a></td><td>{esc(c['name'])}</td>"
        f"<td>{esc(c['severity'] or '')}</td></tr>"
        for i, c in enumerate(codes))
    sev_col = any(c["severity"] for c in codes)
    head = "<tr><th>Code</th><th>What it means</th>" + ("<th>Severity</th>" if sev_col else "<th></th>") + "</tr>"
    detail = []
    for i, c in enumerate(codes):
        d = [f'      <h3 id="c{i}">{esc(c["code"])}: {esc(c["title"])}</h3>',
             f"      <p>{esc(c['meaning'])}</p>"]
        if c["steps"]:
            d.append(f"      <p><strong>{esc(c['steps_label'])}</strong></p>")
            d.append("      " + (ol(c["steps"]) if len(c["steps"]) > 1 else f"<p>{esc(c['steps'][0])}</p>"))
        if c.get("note"):
            d.append(f"      <p style=\"font-size:.9em;color:#475569\">{esc(c['note'])}</p>")
        detail.append("\n".join(d))
    body = f"""      <h2>All {esc(brand)} codes on this page</h2>
      <div class="tblWrap"><table>{head}{rows}</table></div>
{context_html}
      <h2>What each code means and what to check</h2>
{chr(10).join(detail)}
      <h2>Free in {a['appname']}, offline</h2>
      <p>These notes come from the reference library inside {a['appname']}, the offline iPhone and iPad toolkit for {a['trade']}. The library is free in the app, with no account, and it works with no signal, which is where most of these codes show up.</p>
"""
    return dict(
        app=app, appname=a["appname"], appid=a["appid"], storename=a["storename"],
        category="BusinessApplication", slug=slug, title=title, meta=meta, h1=h1,
        lead_plain=lead, lead_html=f"<strong>Short answer:</strong> {esc(lead)}",
        body=body,
        cta_head=f"Carry the {brand} codes on site, with no signal",
        cta_text=f"{a['appname']} keeps the codes, the checks in order, and the safety notes on your phone. No account, no ads, no tracking.",
        faq=faq, disclaimer=disclaimer(brand, a["appname"]), link=link,
    )


def loop_pages():
    data = {e["name"]: e for e in json.load(open(LOOP))["entries"]}
    out = []
    spec = {
        "Notifier": dict(
            slug="notifier-trouble-codes.html",
            title="Notifier Trouble Codes: NO ANS, INVREP, DIRTY, GNDFLT and What to Check | LoopWatt",
            meta="Notifier NFS and NFW fire alarm panel trouble messages explained: NO ANS, INVREP, DIRTY 1 and 2, OPEN, SHORT, GNDFLT, ADRFLT, LO BAT, AC FAIL and more, each with what to check first.",
            h1="Notifier fire alarm trouble codes and what to check",
            link="Notifier trouble codes"),
        "Simplex": dict(
            slug="simplex-trouble-messages.html",
            title="Simplex Trouble Messages: No Answer, Earth Fault, Dirty, IDNAC and What to Check | LoopWatt",
            meta="Simplex 4007ES, 4010ES and 4100ES trouble messages explained: No answer, Duplicate device, Wrong device, Earth fault, Channel Overcurrent, IDNAC, Smoke Detector Dirty and more, with checks in order.",
            h1="Simplex fire alarm trouble messages and what to check",
            link="Simplex trouble messages"),
    }
    for brand, s in spec.items():
        e = data[brand]
        codes = [dict(code=c["display"], name=first_sentence(c["meaning"]), title=f"{c['scope']} trouble",
                      meaning=c["meaning"], severity=None, steps=c["checks"], steps_label="What to check, in order")
                 for c in e["troubleCodes"]]
        names = ", ".join(c["display"] for c in e["troubleCodes"][:8])
        lead = (f"This page lists {len(codes)} {brand} trouble messages ({names} and more), what each one means, and "
                f"what to check, in the order a technician would check it. {brand} covers {e['families']} "
                f"The same notes are free and offline in LoopWatt for iPhone and iPad.")
        ctx = (f"      <h2>How {esc(brand)} panels report trouble</h2>\n      {ul(e['troubleNotes'])}\n"
               f"      <h2>Panel menu basics</h2>\n      {ul(e['menuConcepts'])}")
        tc = e["troubleCodes"]
        faq = [(f"What does {tc[i]['display']} mean on a {brand} panel?",
                tc[i]["meaning"] + " First check: " + tc[i]["checks"][0].rstrip(".") + ".")
               for i in range(min(3, len(tc)))]
        faq.append((f"Is there an app with {brand} trouble codes that works offline?",
                    f"Yes. LoopWatt for iPhone and iPad carries the {brand} trouble messages with the checks in order in its "
                    f"free reference library, and it works with no signal."))
        out.append(page("loopwatt", brand, s["slug"], s["title"], s["meta"], s["h1"], lead, codes, ctx, faq, s["link"]))
    return out


def field_pages():
    entries = json.load(open(FIELD))["entries"]
    spec = {
        "Ingeteam Ingecon Sun": dict(
            short="Ingeteam", slug="ingeteam-ingecon-sun-fault-codes.html",
            title="Ingeteam Ingecon Sun Fault Codes 0001H to 8000H Explained | FieldWatt",
            meta="Ingeteam Ingecon Sun central inverter alarm codes 0001H to 8000H: grid frequency and voltage, current loop, over temperature, AC and DC protection, insulation, branch fault, high and low DC input.",
            h1="Ingeteam Ingecon Sun fault codes, 0001H to 8000H",
            intro="Ingecon Sun alarm words are hexadecimal bit flags, so a display showing more than one fault adds the codes together: 0420H is 0400H plus 0020H, an insulation fault and an over temperature at the same time. Read the word as a sum before you chase one fault.",
            link="Ingeteam Ingecon Sun fault codes"),
        "Sungrow": dict(
            short="Sungrow", slug="sungrow-inverter-fault-codes.html",
            title="Sungrow Inverter Fault Codes 002, 004, 012, 039, 041, 056 Explained | FieldWatt",
            meta="Sungrow inverter fault codes explained: 012 low insulation resistance, 039 leakage current, 041 insulation monitoring, 056 ground fault, and grid codes 002, 004, 014, 015, with the safe response for each.",
            h1="Sungrow inverter fault codes and the safe response",
            intro="Sungrow numbers its faults by family. The insulation and leakage family (012, 039, 041, 056) is the one that matters for safety, because the DC field may be energized and faulted to ground. The grid family (002, 004, 014, 015) is usually the utility, not the inverter.",
            link="Sungrow inverter fault codes"),
        "SMA Sunny Central": dict(
            short="SMA", slug="sma-sunny-central-error-codes.html",
            title="SMA Sunny Central Error Codes 3510, 3511, 3512, 3403, 3404 | FieldWatt",
            meta="SMA Sunny Central central inverter error codes explained: 3510 insulation error, 3511 temporary and 3512 permanent ground fault, 3403 PV generator voltage too high, 3404 open circuit voltage too high.",
            h1="SMA Sunny Central error codes and the safe response",
            intro="The 351x codes are the Sunny Central insulation and ground fault family and are safety critical: the array and racking may be energized. The 340x codes are DC voltage limits, most often a cold clear morning pushing string open circuit voltage past the inverter maximum.",
            link="SMA Sunny Central error codes"),
    }
    out = []
    for brand, s in spec.items():
        rows = [e for e in entries if e["brand"] == brand and e.get("code")]
        codes = [dict(code=e["code"], name=e["title"], title=e["title"], meaning=e["body"],
                      severity=SEVERITY.get(e["severity"], ""), steps=[e["safeResponse"]],
                      steps_label="Safe response", note=e.get("verifyNote")) for e in rows]
        names = ", ".join(e["code"] for e in rows)
        lead = (f"This page explains {len(rows)} {s['short']} inverter codes ({names}): what each one means, how "
                f"serious it is, and the safe response. The same notes are free and offline in FieldWatt for iPhone and iPad.")
        ctx = f"      <h2>Reading {esc(s['short'])} codes</h2>\n      <p>{esc(s['intro'])}</p>"
        faq = [(f"What does {s['short']} code {e['code']} mean?",
                f"{e['title']}. {first_sentence(e['body'])} {e['safeResponse'].split('. ')[0]}.")
               for e in rows[:3]]
        faq.append((f"Is there an app with {s['short']} inverter fault codes that works offline?",
                    f"Yes. FieldWatt for iPhone and iPad carries {s['short']} codes alongside the other central inverter "
                    f"brands in its free reference library, and it works with no signal."))
        out.append(page("fieldwatt", s["short"] if s["short"] != "SMA" else "SMA", s["slug"], s["title"], s["meta"],
                        s["h1"], lead, codes, ctx, faq, s["link"]))
    return out


def plug_pages():
    b = next(x for x in json.load(open(PLUG)) if x["id"] == "abb")
    fc = b["faultCodes"]
    codes = [dict(code=c["code"], name=c["title"], title=c["title"], meaning=c["meaning"],
                  severity="Safety critical" if c.get("safetyCritical") else "", steps=c["checks"],
                  steps_label="What to check, in order") for c in fc]
    names = ", ".join(c["code"] for c in fc[:7])
    lead = (f"This page lists {len(fc)} ABB Terra AC wallbox error codes ({names} and more), what each one means, and what "
            f"to check, in order. The same notes, plus service notes for the Terra DC fast chargers, are free and offline "
            f"in PlugWatt for iPhone and iPad.")
    models = "".join(f"<tr><td>{esc(m['name'])}</td><td>{esc(m['powerRange'])}</td><td>{esc(m['notes'])}</td></tr>"
                     for m in b["models"])
    ctx = (f"      <h2>ABB Terra service notes</h2>\n      <p>{esc(b['posture'])}</p>\n      {ul(b['notes'])}\n"
           f"      <h2>Terra DC fast charger models</h2>\n      <div class=\"tblWrap\"><table><tr><th>Model</th><th>Power</th>"
           f"<th>Notes</th></tr>{models}</table></div>")
    faq = [(f"What does ABB Terra error {c['code']} mean?", c["meaning"] + " First check: " + c["checks"][0].rstrip(".") + ".")
           for c in fc[:3]]
    faq.append(("Is there an app with ABB Terra error codes that works offline?",
                "Yes. PlugWatt for iPhone and iPad carries the ABB Terra codes with the checks in order in its free "
                "reference library, along with fault families for other charger brands, and it works with no signal."))
    return [page("plugwatt", "ABB", "abb-terra-error-codes.html",
                 "ABB Terra AC Wallbox Error Codes 0x0102, 0x0108, 0x0112 Explained | PlugWatt",
                 "ABB Terra AC wallbox error codes explained: 0x0102 DC residual current, 0x0104 AC residual current, 0x0108 relay stuck, 0x0112 missing earth, 0x0114 L and N reversed, overcurrent, overheat, over and undervoltage.",
                 "ABB Terra error codes and what to check", lead, codes, ctx, faq, "ABB Terra error codes")]


def main():
    pages = loop_pages() + field_pages() + plug_pages()
    for p in pages:
        out = SITE / p["app"] / p["slug"]
        out.write_text(render(p))
        add_guide_link(p)
        print("wrote", out.relative_to(SITE), len(p["faq"]), "faq")


if __name__ == "__main__":
    main()
