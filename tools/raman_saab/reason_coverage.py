"""How many of Raman's stated reasons does each instrument show? (coverage, not accuracy)

Input: the 31 October 2026 reason coding (``docs/raman_saab/reason_coding/``): every factor
Raman states for a scored conclusion, with its type and direction, and the mark the scored
judge got for it then (covered / opposed / absent).

This tool adds a second mark per factor: whether the procedure reader
(``app.raman_saab.procedure``) shows the same factor for the same matter. The matching rule
was fixed before any number was produced, and is deliberately mechanical:

- A coded factor names planets (the nine names found in its text).
- Its type selects the reader's items that could express it (``_CANDIDATES``): occupants and
  aspects of the house, the lord's position, dignity and associations, the karaka's items,
  the view from the Moon, hemming, the Navamsa notes, node items, and 6th/8th/12th lords.
- An item matches when it is a candidate AND names one of the factor's planets (any candidate
  when the factor names none). A "reading from the Moon" factor must itself name the Moon.
- Mark: ``same`` when a matching item carries the factor's sign; else ``opposite`` when one
  carries the other sign; else ``named`` (shown with weight 0); else ``absent``.
- Types the reader has no step for (named yogas, "other" planet readings, maxims, maraka,
  dasa timing, life facts) are left ``absent`` here.

This is looser than the hand matching behind the judge's marks (it does not check that the
item says the same thing, only the same step, planet and sign), so the two columns are
reported side by side and the combined figure is labelled an upper estimate. Nothing here
scores a verdict, and no hold-out is read.

EXTENSION (2026-12-19, fixed and committed BEFORE the display items it marks were written): the
cited reading's extra reasons (``app.raman_saab.cited.reasons``) are a third column, ``shown``.
Each carries a kind, the planets it names, a sign and, for a yoga, its name.

- ``named_yoga``: matches when the factor's text names the same yoga (``_YOGA``; a factor naming
  no yoga in that table is absent). Same sign = ``same``, other sign = ``opposite``.
- Every other type: the rule above, unchanged. An extra reason is a candidate when its kind IS
  the factor's type, and it matches when it names one of the factor's planets (any candidate
  when the factor names none).
- ``s.both``: a ``same`` mark where the matching extra reasons ALSO carry the other sign. Such a
  match says little, so it is counted apart; a display that shows both signs cannot hide here.

WRONG-CHART CONTROL (2026-12-21, fixed and committed before its first run). What another person's
chart also "matches" is looseness of the rule, not a reason shown. So every matter is also read,
same house and same matter, on ``N_OTHER`` charts drawn from the scored pool with a fixed seed
(never the same birth moment), and each factor is marked against those lines too:

- ``right``: matched (``same``) by the page's machine-matched lines (the order of checks or the
  extra reasons) on the person's own chart;
- ``wrong``: the average number matched when the lines come from the other charts;
- ``gain`` = right - wrong. THIS is the headline figure; the raw one is quoted beside it.

The judge's column was matched by hand on the right chart only, so it has no control and is not
in ``gain``. ``shown`` / ``s.wrong`` / ``s.gain`` give the same three for the extra reasons alone.
This replaces the first control (one neighbouring chart).

Usage:
    python -m tools.raman_saab.reason_coverage            # prints the table, writes the JSON
"""
from __future__ import annotations

import collections
import json
import random
import re
import sys
from pathlib import Path

DIR = Path("docs/raman_saab/reason_coding")
OUT = DIR / "procedure_reader_coverage.json"
PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")
N_OTHER, SEED = 25, 20261221
NOT_CHART = ("dasa_timing", "life_fact")
_DUSTHANA = re.compile(r"lord of the [^)]*\b(6th|8th|12th)\b")

#: type -> (steps, substeps or None for any)
_CANDIDATES: dict[str, tuple[tuple[str, ...], tuple[str, ...] | None]] = {
    "occupants": (("house",), ("occupants",)),
    "house_aspects": (("house",), ("aspecters",)),
    "hemming": (("house", "moon"), ("kartari",)),
    "lord_house": (("lord",), ("position",)),
    "lord_dignity": (("lord",), ("dignity",)),
    "lord_association": (("lord",), ("associates", "aspecters")),
    "karaka": (("karaka",), None),
    "other_frame": (("moon",), None),
    "nodes": (("house", "lord", "karaka", "moon"), None),
    "dusthana_lords": (("house", "lord", "karaka", "moon"), None),
}


#: yoga name shown by the cited reading -> how a coded factor may spell it
_YOGA: dict[str, str] = {
    "Adhi": r"\b(?:Shubh|Subh|Pap)?[Aa]dhi\b", "Amala": r"\bAmala\b",
    "Anapha": r"\bAnapha\b", "Sunapha": r"\bSunapha\b", "Durudhara": r"\bD[uh]+r[a-z]*dh[uw]?[a-z]*\b",
    "Bandhana": r"\bBandhana\b", "Bhadra": r"\bBhadra\b",
    "Budha-Aditya": r"\bBudha?[- ]?[Aa]ditya\b",
    "Chandra-Mangala": r"\b(?:Chandra|Sasi)[- ]?[Mm]angala\b",
    "Chatussagara": r"\bChatus[a-z]*\b", "Damini": r"\bDam(?:a|i?ni)\b",
    "Dhana": r"\bDhana\b", "Gajakesari": r"\b(?:Gaja)?[Kk]esari\b", "Hamsa": r"\bHamsa\b",
    "Kahala": r"\bKahala\b", "Kemadruma": r"\bKemadruma\b", "Lakshmi": r"\bLakshmi\b",
    "Mahabhagya": r"\bMahabhagya\b", "Malavya": r"\bMalavya\b", "Marutha": r"\bMarutha?\b",
    "Neechabhanga Raja": r"\b[Nn]eecha-?bhanga [Rr]aja", "Obhayachari": r"\b[OU]bh?ayachari\b",
    "Parijatha": r"\bParijath?a\b", "Parivraja": r"\b(?:Parivraja|San[n]?yasa)\b",
    "Parvata": r"\bParvath?a\b", "Raja": r"\b(?<!bhanga )(?:R|r)aja ?[Yy]ogas?\b",
    "Ruchaka": r"\bRuchaka\b", "Sakata": r"\bSakata\b", "Sankha": r"\bS[h]?ankha\b",
    "Saraswathi": r"\bSaraswath?i\b", "Sasa": r"\bSasa\b",
    "Subhavesi": r"\b(?:Subha)?[Vv]esi\b", "Vipareeta Raja": r"\bVipareeta\b",
}


def _planets(text: str) -> set[str]:
    return {p for p in PLANETS if re.search(rf"\b{p}\b", text)}


def mark(factor: dict, reading) -> str:
    """The procedure reader's mark for one coded factor (see the module docstring)."""
    ftype, want = factor["type"], (1 if factor["direction"] == "+" else -1)
    named = _planets(factor["detail"])
    signs: list[int] = []
    if ftype == "navamsa":
        for f in reading.factors:
            if not named or named & _planets(f.subject + " " + f.navamsa_note):
                signs.append(f.navamsa_shift)
    elif ftype in _CANDIDATES:
        if ftype == "other_frame" and "Moon" not in named:
            return "absent"
        steps, subs = _CANDIDATES[ftype]
        need = named - {"Moon"} if ftype == "other_frame" else named
        if ftype == "nodes":
            need = named & {"Rahu", "Ketu"} or {"Rahu", "Ketu"}
        for f in reading.factors:
            if f.step not in steps:
                continue
            for it in f.items:
                if subs is not None and it.substep not in subs:
                    continue
                if ftype == "dusthana_lords" and not _DUSTHANA.search(it.text):
                    continue
                if need and not need & _planets(it.text + " " + f.subject):
                    continue
                signs.append(it.weight)
    else:
        return "absent"
    if not signs:
        return "absent"
    if want in signs:
        return "same"
    return "opposite" if -want in signs else "named"


def mark_shown(factor: dict, reasons) -> tuple[str, bool]:
    """(mark, both signs shown) for one coded factor against the cited reading's extra reasons."""
    want, text = (1 if factor["direction"] == "+" else -1), factor["detail"]
    if factor["type"] == "named_yoga":
        names = {n for n, rx in _YOGA.items() if re.search(rx, text)}
        signs = {r.weight for r in reasons if r.kind == "named_yoga" and r.name in names}
    else:
        named = _planets(text)
        signs = {r.weight for r in reasons if r.kind == factor["type"]
                 and (not named or named & _planets(r.text))}
    if not signs:
        return "absent", False
    if want in signs:
        return "same", -want in signs
    return ("opposite" if -want in signs else "named"), False


def main() -> None:
    sys.path.insert(0, ".")
    from app.raman_saab.cited.reasons import display_reasons
    from app.raman_saab.procedure import read_matter
    from app.raman_saab.procedure.matters import matter_for
    from tests.raman_saab import test_goldens as tg

    coded = json.load(open(DIR / "raman_reasons_coded.json", encoding="utf-8"))
    judge = json.load(open(DIR / "engine_coverage.json", encoding="utf-8"))
    key = json.load(open(DIR / "matter_key.json", encoding="utf-8"))
    recs = {r["id"]: r for r in tg._TRACK_B_RATCHET}
    charts: dict[str, object] = {}
    table: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    out: dict[str, list[str]] = {}
    skipped = 0
    shown_out: dict[str, list[str]] = {}
    n_shown: list[int] = []
    pool = sorted({m["chart"] for m in key.values() if m["chart"] in recs})
    rng = random.Random(SEED)

    def chart_of(cid: str):
        return charts.get(cid) or charts.setdefault(cid, tg.build_chart(recs[cid]))

    def extra(cid: str, house: int, sig: str):
        return display_reasons(chart_of(cid), house, matter_for(house, sig).key)

    for k, v in coded.items():
        facts = v.get("factors") or []
        if not facts:
            continue
        m = key[k]
        if m["chart"] not in recs:
            skipped += 1
            continue
        ch = chart_of(m["chart"])
        reading = read_matter(ch, int(m["house"]), m["sig"], with_timing=False)
        jm = judge.get(k, [])
        house = int(m["house"])
        mine = extra(m["chart"], house, m["sig"])
        others = rng.sample([c for c in pool if chart_of(c).jd_ut != ch.jd_ut], N_OTHER)
        wrong = [(read_matter(chart_of(c), house, m["sig"], with_timing=False),
                  extra(c, house, m["sig"])) for c in others]
        n_shown.append(len(mine))
        marks, shown = [], []
        for i, f in enumerate(facts):
            j = jm[i]["match"] if i < len(jm) else "absent"
            p = mark(f, reading)
            marks.append(p)
            t = table[f["type"]]
            t["n"] += 1
            t["judge"] += j == "covered"
            t["reader"] += p == "same"
            t["either"] += j == "covered" or p == "same"
            t["reader_opposite"] += p == "opposite"
            t["reader_named"] += p == "named"
            s, both = mark_shown(f, mine)
            shown.append(s)
            t["shown"] += s == "same"
            t["shown_both"] += both
            t["shown_opposite"] += s == "opposite"
            t["right"] += p == "same" or s == "same"
            for w_reading, w_extra in wrong:
                w_s = mark_shown(f, w_extra)[0] == "same"
                t["shown_wrong"] += w_s / N_OTHER
                t["wrong"] += (w_s or mark(f, w_reading) == "same") / N_OTHER
            t["any"] += j == "covered" or p == "same" or s == "same"
        out[k], shown_out[k] = marks, shown
    tot = collections.Counter()
    cols = (("n", "n"), ("judge", "judge"), ("reader", "reader"), ("either", "either"),
            ("r.opp", "reader_opposite"), ("r.named", "reader_named"), ("shown", "shown"),
            ("s.both", "shown_both"), ("s.opp", "shown_opposite"), ("any", "any"),
            ("right", "right"), ("wrong", "wrong"), ("gain", "gain"),
            ("s.wrong", "shown_wrong"), ("s.gain", "shown_gain"))
    print(f"{'type':18}" + "".join(f"{h:>8}" for h, _ in cols))
    for t, c in sorted(table.items(), key=lambda kv: -kv[1]["n"]):
        c["gain"], c["shown_gain"] = c["right"] - c["wrong"], c["shown"] - c["shown_wrong"]
        tot.update(c)
        print(f"{t:18}" + "".join(f"{c[x]:8.0f}" for _, x in cols))
    print(f"{'ALL':18}" + "".join(f"{tot[x]:8.0f}" for _, x in cols))
    print(f"HEADLINE: right {tot['right']}, wrong chart {tot['wrong']:.0f}, "
          f"difference {tot['gain']:.0f} of {tot['n']} (control: {N_OTHER} other charts per matter)")
    print(f"extra reasons shown per matter: mean {sum(n_shown) / len(n_shown):.1f}, "
          f"most {max(n_shown)}")
    chart_n = tot["n"] - sum(table[t]["n"] for t in NOT_CHART)
    print(f"factors that a chart can carry: {chart_n}; matters skipped (not in pool now): {skipped}")
    json.dump({"by_type": {t: dict(c) for t, c in table.items()}, "total": dict(tot),
               "chart_factors": chart_n, "skipped_matters": skipped, "marks": out, "shown_marks": shown_out},
              open(OUT, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
