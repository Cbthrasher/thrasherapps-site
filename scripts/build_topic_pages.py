#!/usr/bin/env python3
"""
Pages for searches that Search Console shows landing on the wrong page (19 Dec 2026).

  "grid code inverter" 22 impressions at position 16.5 -> FieldWatt grid fault page
  "nplfp" 36 at 19.9 and "nec 760" 7 at 16.6          -> LoopWatt fire alarm cable page

The grid page comes only from FieldWatt's reference library. The cable page decodes the
NEC 760 cable markings LoopWatt carries. Re run after the libraries change:

    python3 scripts/build_topic_pages.py
"""
import json
from build_brand_code_pages import page, FIELD, SEVERITY, first_sentence, esc
from build_answer_pages import SITE, render
from build_compare_pages import add_guide_link


def grid_page():
    entries = json.load(open(FIELD))["entries"]
    fam = next(e for e in entries if e["id"] == "family.grid")
    order = ["sungrow.002", "sungrow.004", "sungrow.014", "sungrow.015", "ingeteam.0002", "ingeteam.0001"]
    rows = [next(e for e in entries if e["id"] == i) for i in order]
    short = {"Ingeteam Ingecon Sun": "Ingeteam"}
    codes = [dict(code=f"{short.get(e['brand'], e['brand'])} {e['code']}", name=e["title"], title=e["title"],
                  meaning=e["body"], severity=SEVERITY.get(e["severity"], ""), steps=[e["safeResponse"]],
                  steps_label="Safe response", note=e.get("verifyNote")) for e in rows]
    lead = ("A grid fault means the inverter measured AC voltage or frequency outside the window its grid code "
            "settings allow, and disconnected as IEEE 1547 and the interconnection agreement require. If every unit "
            "tripped at the same timestamp, it was the grid, not the inverters.")
    ctx = f"""      <h2>Grid or inverter? Check the timestamps first</h2>
      <p>{esc(fam['body'])}</p>
      <p><strong>Safe response:</strong> {esc(fam['safeResponse'])}</p>
      <p style="font-size:.9em;color:#475569">{esc(fam['verifyNote'])}</p>
      <h2>What "grid code" means on an inverter</h2>
      <p>The grid code is the set of protection settings the utility requires at the point of interconnection: the voltage and frequency limits, how long the inverter must ride through a sag or swell before it trips, and how it responds to frequency changes. The inverter enforces those settings. A trip that looks too sensitive is a settings question for the interconnection agreement, not a reason to widen limits on site.</p>"""
    faq = [
        ("What is a grid fault on a solar inverter?",
         "The inverter measured grid voltage or frequency outside its permitted window and disconnected, as IEEE 1547 "
         "and the interconnection agreement require. It is usually a utility event rather than an inverter failure."),
        ("Why did every inverter on the plant trip at once?",
         "A plant wide burst of grid faults at the same timestamp usually means a real utility event, a substation "
         "switching operation, or a plant controller setpoint excursion. Check with the control room and the utility "
         "before restarting units."),
        ("Why did only one inverter trip on a grid fault?",
         "A single unit tripping alone points at its own AC connection, breaker, terminations or voltage measurement, "
         "not the grid. Check that unit's AC run and compare its measured voltage against the point of connection."),
        ("What does Sungrow code 002 mean?",
         f"Grid overvoltage. {first_sentence(rows[0]['body'])}"),
        ("Is there an app with inverter grid fault codes that works offline?",
         "Yes. FieldWatt for iPhone and iPad carries grid, insulation, DC voltage, temperature and communications "
         "fault families for central inverter brands in its free reference library, and it works with no signal."),
    ]
    return page("fieldwatt", "grid fault", "inverter-grid-fault-codes.html",
                "Inverter Grid Fault Codes: Overvoltage, Undervoltage, Frequency Trips | FieldWatt",
                "Solar inverter grid faults explained: grid overvoltage, undervoltage, overfrequency and underfrequency "
                "trips, what grid code settings are, and how to tell a utility event from an inverter problem.",
                "Inverter grid faults: voltage and frequency trips", lead, codes, ctx, faq,
                "Inverter grid fault codes")


def cable_page():
    types = [
        ("NPLFP", "Non power limited fire alarm, plenum", "Rated for plenums and other spaces used for environmental air. The highest NPLF rating; it can go anywhere NPLFR or NPLF can."),
        ("NPLFR", "Non power limited fire alarm, riser", "Rated for vertical runs in shafts and runs that pass from floor to floor. It can also go where NPLF is allowed."),
        ("NPLF", "Non power limited fire alarm, general use", "General use. Not for risers or plenums."),
        ("FPLP", "Power limited fire alarm, plenum", "Rated for plenums and other spaces used for environmental air. The highest FPL rating; it can go anywhere FPLR or FPL can."),
        ("FPLR", "Power limited fire alarm, riser", "Rated for risers and floor to floor runs. It can also go where FPL is allowed."),
        ("FPL", "Power limited fire alarm, general use", "General use. Not for risers or plenums."),
    ]
    codes = [dict(code=c, name=n, title=n, meaning=m, severity="", steps=[], steps_label="", note=None)
             for c, n, m in types]
    lead = ("NPLFP is non power limited fire alarm cable rated for plenum spaces. The letters decode as NPLF (non power "
            "limited fire alarm) plus P (plenum). Its power limited cousin is FPLP. Which family you need depends on the "
            "circuit's power source, and the last letter depends on where the cable runs.")
    ctx = """      <h2>How to read the marking</h2>
      <p><strong>FPL</strong> means power limited fire alarm (PLFA) cable. <strong>NPLF</strong> means non power limited fire alarm (NPLFA) cable. A trailing <strong>P</strong> means plenum rated, a trailing <strong>R</strong> means riser rated, and no letter means general use.</p>
      <h2>Power limited or non power limited?</h2>
      <p>A power limited fire alarm circuit is supplied by a listed PLFA power source limited to 100 volt amperes. Most modern addressable panels are power limited, so most new fire alarm wiring is FPL, FPLR or FPLP (NEC 760.121). Non power limited circuits run up to 600 volts, follow Chapter 3 wiring methods as modified by Article 760 Part II, and use NPLF, NPLFR or NPLFP cable (NEC 760.35 to 760.53). They show up on some legacy and higher power circuits.</p>
      <h2>Higher ratings substitute for lower ones</h2>
      <p>Within each family, a plenum cable can be used where a riser or general use cable is called for, and a riser cable can be used where general use cable is called for. The reverse is never allowed: general use cable cannot go in a riser or a plenum. Check the substitution table in the NEC edition your authority having jurisdiction enforces before swapping across families.</p>
      <h2>Other Article 760 rules techs get asked about</h2>
      <ul>
        <li>Conductors are solid or stranded copper; 18 and 16 AWG are permitted for PLFA under conditions. Size notification circuits for voltage drop, not just ampacity (NEC 760.49).</li>
        <li>Keep PLFA conductors separated from electric light and power conductors, except as permitted (NEC 760.136).</li>
        <li>Identify fire alarm circuits at terminal and junction locations (NEC 760.30). Red is customary, but the marking is what the code requires.</li>
        <li>Where the design calls for survivability, use 2 hour circuit integrity (CI) cable, a listed electrical circuit protective system, or 2 hour rated construction (NFPA 72 12.4, NEC 760.24).</li>
        <li>Remove the accessible portions of abandoned fire alarm cable unless it is tagged for future use (NEC 760.25).</li>
      </ul>"""
    faq = [
        ("What does NPLFP mean on fire alarm cable?",
         "Non power limited fire alarm cable, plenum rated. NPLF is the non power limited family and the P means it is "
         "listed for plenums and other spaces used for environmental air."),
        ("What is the difference between NPLFP and FPLP?",
         "Both are plenum rated. FPLP is for power limited fire alarm circuits, supplied by a listed PLFA source limited "
         "to 100 volt amperes, which covers most modern addressable panels. NPLFP is for non power limited circuits, "
         "which can run up to 600 volts."),
        ("Can I use FPLP where FPL is called for?",
         "Yes. A plenum rated cable can go wherever the riser or general use cable of the same family is allowed. "
         "General use FPL cannot go in a riser or a plenum."),
        ("Which NEC article covers fire alarm cable?",
         "NEC Article 760, Fire Alarm Systems. Part II covers non power limited circuits and Part III covers power "
         "limited circuits."),
        ("Is there an app with NEC 760 fire alarm wiring notes that works offline?",
         "Yes. LoopWatt for iPhone and iPad carries NEC 760 notes, fire alarm battery calculations and NAC voltage drop "
         "in its free reference library, and it works with no signal."),
    ]
    p = page("loopwatt", "NEC 760", "nplfp-fire-alarm-cable.html",
             "NPLFP, FPLP, FPLR, FPL Fire Alarm Cable Types Explained (NEC 760) | LoopWatt",
             "What NPLFP, NPLFR, NPLF, FPLP, FPLR and FPL mean on fire alarm cable, power limited versus non power "
             "limited circuits, and which cable can substitute for which under NEC Article 760.",
             "NPLFP, FPLP and the other fire alarm cable types", lead, codes, ctx, faq,
             "NPLFP and FPL fire alarm cable types")
    p["disclaimer"] = ("LoopWatt is a field aid, not a substitute for the NEC edition your jurisdiction has adopted, NFPA 72, "
                       "the cable manufacturer's listing, or the authority having jurisdiction, whose decision governs.")
    p["cta_head"] = "Carry the NEC 760 notes on site, with no signal"
    return p


def fix_cable_headings(html):
    return (html.replace("<h2>All NEC 760 codes on this page</h2>", "<h2>Fire alarm cable types at a glance</h2>")
                .replace("<h2>What each code means and what to check</h2>", "<h2>Where each cable type can go</h2>"))


def main():
    for p in (grid_page(), cable_page()):
        out = SITE / p["app"] / p["slug"]
        html = render(p)
        out.write_text(fix_cable_headings(html) if p["app"] == "loopwatt" else html)
        add_guide_link(p)
        print("wrote", out.relative_to(SITE), len(p["faq"]), "faq")
    add_topic_links()


# Links from the pages Google shows for these searches today. Those pages come from other
# builders (build_reference_pages.py, build_brand_code_pages.py), so rerun this after them.
TOPIC_LINKS = {
    "loopwatt/reference/necArticle760.html": ("/loopwatt/nplfp-fire-alarm-cable.html", "NPLFP, FPLP and the other fire alarm cable types explained"),
    "fieldwatt/reference/inverterFaultCodes.html": ("/fieldwatt/inverter-grid-fault-codes.html", "Inverter grid faults: voltage and frequency trips explained"),
    "fieldwatt/sungrow-inverter-fault-codes.html": ("/fieldwatt/inverter-grid-fault-codes.html", "Inverter grid faults: voltage and frequency trips explained"),
    "fieldwatt/ingeteam-ingecon-sun-fault-codes.html": ("/fieldwatt/inverter-grid-fault-codes.html", "Inverter grid faults: voltage and frequency trips explained"),
}


def add_topic_links():
    import re
    for f, (href, text) in TOPIC_LINKS.items():
        p = SITE / f
        h = p.read_text()
        blk = (f'<!-- topic-link:begin --><p class="crumb" style="margin:10px 0"><strong>Full page:</strong> '
               f'<a href="{href}">{text}</a></p><!-- topic-link:end -->')
        if "<!-- topic-link:begin -->" in h:
            new = re.sub(r"<!-- topic-link:begin -->.*?<!-- topic-link:end -->", lambda m: blk, h, flags=re.S)
        else:
            i = h.index("</h1>") + 5
            new = h[:i] + "\n      " + blk + h[i:]
        if new != h:
            p.write_text(new)


if __name__ == "__main__":
    main()
