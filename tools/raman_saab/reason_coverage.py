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

Usage:
    python -m tools.raman_saab.reason_coverage            # prints the table, writes the JSON
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

DIR = Path("docs/raman_saab/reason_coding")
OUT = DIR / "procedure_reader_coverage.json"
PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")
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


def main() -> None:
    sys.path.insert(0, ".")
    from app.raman_saab.procedure import read_matter
    from tests.raman_saab import test_goldens as tg

    coded = json.load(open(DIR / "raman_reasons_coded.json", encoding="utf-8"))
    judge = json.load(open(DIR / "engine_coverage.json", encoding="utf-8"))
    key = json.load(open(DIR / "matter_key.json", encoding="utf-8"))
    recs = {r["id"]: r for r in tg._TRACK_B_RATCHET}
    charts: dict[str, object] = {}
    table: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    out: dict[str, list[str]] = {}
    skipped = 0
    for k, v in coded.items():
        facts = v.get("factors") or []
        if not facts:
            continue
        m = key[k]
        if m["chart"] not in recs:
            skipped += 1
            continue
        ch = charts.get(m["chart"]) or charts.setdefault(m["chart"], tg.build_chart(recs[m["chart"]]))
        reading = read_matter(ch, int(m["house"]), m["sig"], with_timing=False)
        jm = judge.get(k, [])
        marks = []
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
        out[k] = marks
    tot = collections.Counter()
    print(f"{'type':18}{'n':>5}{'judge':>7}{'reader':>8}{'either':>8}{'r.opp':>7}{'r.named':>9}")
    for t, c in sorted(table.items(), key=lambda kv: -kv[1]["n"]):
        tot.update(c)
        print(f"{t:18}{c['n']:5}{c['judge']:7}{c['reader']:8}{c['either']:8}"
              f"{c['reader_opposite']:7}{c['reader_named']:9}")
    print(f"{'ALL':18}{tot['n']:5}{tot['judge']:7}{tot['reader']:8}{tot['either']:8}"
          f"{tot['reader_opposite']:7}{tot['reader_named']:9}")
    chart_n = tot["n"] - sum(table[t]["n"] for t in NOT_CHART)
    print(f"factors that a chart can carry: {chart_n}; matters skipped (not in pool now): {skipped}")
    json.dump({"by_type": {t: dict(c) for t, c in table.items()}, "total": dict(tot),
               "chart_factors": chart_n, "skipped_matters": skipped, "marks": out},
              open(OUT, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
