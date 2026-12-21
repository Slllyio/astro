"""More of the reasons Raman states, shown beside the rules: evidence, never a verdict.

The reason coding (``docs/raman_saab/REASON_COVERAGE_2026-12-19.md``) counted which of Raman's
stated reasons the cited reading leaves out. This module adds the ones his books state as a
general matter and a chart can show: named yogas carried to the matter their printed results
name, hemming, the natural reading of an aspect, the Navamsa round the house and its lord, and a
few printed statements on movable signs and planet spacing.

DISPLAY ONLY. Nothing here is read by a judge, the procedure reader or a golden test; the
judge's own yoga table (``doctrine/yoga_routes.py``) is separate and untouched. Every item
carries a sign and a citation token whose lines were read before the item was written. Where the
passage is one of his worked charts and not a general statement, or where a threshold is ours,
``basis`` says so.

HELD, with the reason:

* Sankha and Kahala: the registry deferred both because their condition holds in a third to a
  half of all charts (``doctrine/yogas.py``, re-attempt of 2026-08-03). Parijatha is as loose.
* Mahabhagya needs the native's sex, which a chart does not carry.
* The raja yogas 245-263: "of no consequence" unless vital, with no printed test (3HCC:8580-8584).
* A star lord's strength: Raman gives examples, not a rule.

Usage:
    from app.raman_saab.cited.reasons import display_reasons
    display_reasons(chart, 10, "profession")      # tuple[DisplayReason, ...]
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from app.raman_saab.chart import varga
from app.raman_saab.chart.constants import SIGN_LORDS
from app.raman_saab.chart.model import RamanChart
from app.raman_saab.doctrine.drishti import ASPECT_HOUSES
from app.raman_saab.doctrine.yoga_routes import YOGA_ROUTES
from app.raman_saab.doctrine.yogas import detect_yogas
from app.raman_saab.ordinals import ordinal
from app.raman_saab.primitives import relationships as rel
from app.raman_saab.primitives.dignity import dignity
from app.raman_saab.primitives.functional_nature import NATURAL_BENEFICS, NATURAL_MALEFICS
from app.raman_saab.procedure import grading as gr
from app.raman_saab.procedure.matters import matter_for

PRINTED = "printed"          # a general statement in the book
APPLIED = "applied"          # the passage is one of his worked charts
CONVENTION = "convention"    # a threshold here is ours, not his

_GOOD_HOUSES: Final = frozenset({1, 4, 5, 7, 9, 10})
_DUSTHANA: Final = frozenset({6, 8, 12})
_SEVEN: Final = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
_STRONG: Final = ("exalt", "own", "moolatrikona")


@dataclass(frozen=True)
class DisplayReason:
    """One extra reason: ``kind`` is the coded reason type it belongs to."""
    kind: str
    text: str
    weight: int              # +1 for the matter, -1 against it, 0 named only
    cite: str
    basis: str = PRINTED
    name: str = ""           # the yoga's name, for ``kind == "named_yoga"``


# -- 1. named yogas ---------------------------------------------------------------------------

#: yoga id -> (name, ((matters, sign, what the book says it gives, citation), ...)). Each row
#: rests on the yoga's own printed results or remarks, so it reaches only the matters they name.
_Row = tuple[tuple[str, ...], int, str, str]
YOGA_SHOWN: Final[dict[str, tuple[str, tuple[_Row, ...]]]] = {
    "Y.MALAVYA": ("Malavya", (
        (("self",), 1, "strong mind and body, renown, learning", "3HCC:2178-2181"),
        (("wealth", "vehicles", "marriage", "children"), 1,
         "great riches, conveyances, happiness from wife and children", "3HCC:2187-2192"),
        (("education",), 1, "learning", "3HCC:2178-2181"))),
    "Y.HAMSA": ("Hamsa", (
        (("self",), 1, "righteous, pure in mind, liked by others", "3HCC:2039-2042"),)),
    "Y.SASA": ("Sasa", (
        (("profession",), 1, "head of a village or town, or a king", "3HCC:2225-2229"),
        (("self",), -1, "questionable character, covetous; much less so when the Moon is free of "
         "affliction", "3HCC:2225-2261"))),
    "Y.RUCHAKA": ("Ruchaka", (
        (("self", "profession", "wealth", "longevity"), 1,
         "strong, famous, wealthy, long-lived, a king's equal or an army's leader",
         "3HCC:2289-2294"),)),
    "Y.BHADRA": ("Bhadra", (
        (("self", "longevity"), 1, "strong body, helps relatives, lives to a good old age",
         "3HCC:2355-2358"),)),
    "Y.BUDHA_ADITYA": ("Budha-Aditya", (
        (("self",), 1, "high intelligence, skill, reputation, comforts",
         "3HCC:2382-2384"),)),
    "Y.PARVATA": ("Parvata", (
        (("self", "wealth", "profession"), 1,
         "wealth, prosperity, liberality, head of a town or village", "3HCC:1857-1859"),)),
    "Y.SUNAPHA": ("Sunapha", (
        (("wealth",), 1, "self-earned property", "3HCC:1151-1156"),
        (("self", "profession"), 1, "a ruler or his equal, intelligent, of good reputation",
         "3HCC:1151-1156"))),
    "Y.ANAPHA": ("Anapha", (
        (("self",), 1, "fine appearance, good reputation, generosity", "3HCC:1252-1255"),)),
    "Y.AMALA": ("Amala", (
        (("self", "wealth"), 1, "lasting fame, spotless character, a prosperous life",
         "3HCC:1787-1789"),)),
    "Y.CHATUSSAGARA": ("Chatussagara", (
        (("self", "profession", "wealth", "children", "longevity"), 1,
         "good name, a ruler's equal, long and prosperous life, good children",
         "3HCC:1553-1557"),)),
    "Y.DAMINI": ("Damini", (
        (("self", "wealth"), 1, "intellect, fame and wealth", "3HCC:4390-4395"),)),
    "Y.UBHAYACHARI": ("Obhayachari", (
        (("self", "wealth"), 1, "eloquent, liked by all, wealthy and famous",
         "3HCC:2016-2019"),)),
    "Y.LAKSHMI": ("Lakshmi", (
        (("wealth", "self"), 1, "wealth, integrity, reputation", "3HCC:2507-2510"),
        (("education",), 1, "learning", "3HCC:2507-2510"))),
    "Y.BANDHANA": ("Bandhana", (
        (("losses",), -1, "imprisonment; less when Saturn owns the Lagna or benefics aspect",
         "3HCC:9301-9313"),
        (("disease_enemies",), -1, "confinement", "HTJAH-I:6096-6097"))),
    "Y.SAKATA": ("Sakata", (
        (("self", "wealth", "fortune"), -1, "loses fortune and may regain it; in his own experience the poverty is "
         "often nominal", "3HCC:1737-1768"),)),
    # Profession: he prints raja yogas as "combinations for political power" under the 10th
    # house (HTJAH-I:15631) and grades the position they confer (3HCC:8437-8440).
    "Y.RAJA.KT": ("Raja", (
        (("profession",), 1, "a kendra lord with a trikona lord (HTJAH-I:622-628); confers "
         "position and power, in degrees", "3HCC:8437-8440"),
        (("wealth",), 1, "its yoga karaka confers fame, honour and financial prosperity",
         "HTJAH-I:608-610"))),
    "Y.RAJA.910X": ("Raja", (
        (("profession",), 1, "the 9th and 10th lords in each other's houses (HTJAH-I:630-632); "
         "confers position and power, in degrees", "3HCC:8437-8440"),)),
    "Y.RAJA.910A": ("Raja", (
        (("profession",), 1, "the 9th and 10th lords aspect each other (HTJAH-I:634); confers "
         "position and power, in degrees", "3HCC:8437-8440"),)),
}
#: Golden signification keys in ``YOGA_ROUTES`` -> the matters read here (dhana yogas only).
_WEALTH: Final = frozenset({"wealth", "gains"})


def _yoga(name: str, row: _Row, detail: str = "", basis: str = PRINTED) -> DisplayReason:
    _matters, sign, says, cite = row
    return DisplayReason("named_yoga", f"{name} Yoga{detail}: {says}", sign, cite, basis, name)


def _houses(chart: RamanChart) -> dict[str, int]:
    return {n: p.rasi_house for n, p in chart.planets.items()}


def _strong_neecha_bhanga(chart: RamanChart) -> list[str]:
    return [n for n in _SEVEN if n in chart.planets and gr.raman_neecha_bhanga(n, chart)]


def _adhi(chart: RamanChart, matter: str) -> list[DisplayReason]:
    """Adhi by degree (3HCC:1508-1518): one benefic in full strength, two, or all three in the
    6th, 7th and 8th from the Moon. ("Full strength" is read as exalted or own sign: ours.)"""
    moon = chart.planets.get("Moon")
    if moon is None:
        return []
    got = [n for n in ("Mercury", "Jupiter", "Venus") if n in chart.planets
           and gr.count(moon.sign, chart.planets[n].sign) in (6, 7, 8)]
    if not got or (len(got) == 1 and dignity(got[0], chart) not in _STRONG):
        return []
    rank = {1: "a leader", 2: "a minister", 3: "an eminent station"}[len(got)]
    rows: tuple[_Row, ...] = (
        (("profession",), 1, f"{rank}; almost a raja yoga", "3HCC:1508-1518"),
        (("self", "wealth", "longevity"), 1,
         "trustworthy, happy, in affluence, healthy and long-lived", "3HCC:1494-1498"),
        (("disease_enemies",), 1, "defeats enemies, healthy", "3HCC:1494-1498"))
    detail = f" ({', '.join(got)} in the 6th, 7th or 8th from the Moon)"
    if len(got) < 3:                       # one or two: he prints only leader and minister
        rows = rows[:1]
    return [_yoga("Adhi", r, detail, CONVENTION if len(got) == 1 else PRINTED)
            for r in rows if matter in r[0]]


def _moon_yogas(chart: RamanChart, matter: str, fired: frozenset[str]) -> list[DisplayReason]:
    """Gajakesari and Chandra-Mangala, whose reach Raman makes depend on the house."""
    out: list[DisplayReason] = []
    h = _houses(chart)
    if "Y.GAJAKESARI" in fired and h["Jupiter"] not in _DUSTHANA:      # HTJAH-I:2950-2951
        if matter == "self":
            out.append(_yoga("Gajakesari", ((), 1, "generous, many relations, lasting reputation",
                                            "3HCC:1024-1027")))
        if matter == "profession":
            out.append(_yoga("Gajakesari", ((), 1, "a place of authority, respect",
                                            "HPA-20:122-126")))
        if matter == "wealth" and (gr.lord_of(chart, 2) == "Jupiter" or h["Jupiter"] == 2
                                   or "Jupiter" in gr.aspecting_house(chart, 2)):
            out.append(_yoga("Gajakesari", ((), 1, "Jupiter is connected with the 2nd, so he is "
                                            "bound to make the person earn well",
                                            "HTJAH-I:2955-2956")))
    pair = ("Moon", "Mars")
    if "Y.CHANDRAMANGALA" in fired and not any(
            dignity(n, chart) == "debil" and not gr.raman_neecha_bhanga(n, chart) for n in pair):
        if matter == "wealth":
            out.append(_yoga("Chandra-Mangala", ((), 1, "generally bright results in finances, both planets being free of "
                                                 "uncancelled debility",
                                                 "HTJAH-I:2893-2896")))
        at = {"wealth": 2, "fortune": 9, "profession": 10, "gains": 11}.get(matter)
        if at in (h["Moon"], h["Mars"]):
            out.append(_yoga("Chandra-Mangala", ((), 1, f"can be productive of good in the "
                                                 f"{ordinal(at)}", "3HCC:1449-1450")))
    return out


def _solar_yogas(chart: RamanChart, matter: str) -> list[DisplayReason]:
    """Subhavesi: benefics, and no malefic, in the 2nd from the Sun (3HCC:1932-1943)."""
    sun = chart.planets.get("Sun")
    if sun is None or matter not in ("self", "wealth", "fortune"):
        return []
    second = [n for n in _SEVEN if n != "Moon" and n in chart.planets
              and gr.count(sun.sign, chart.planets[n].sign) == 2]
    if not second or any(n in NATURAL_MALEFICS for n in second):
        return []
    row: _Row = ((), 1, "wealthy, a good speaker, charitable", "HPA-20:161-165") \
        if matter == "wealth" else ((), 1, "fortunate, happy, virtuous, famous", "3HCC:1932-1941")
    return [_yoga("Subhavesi", row, f" ({', '.join(second)} in the 2nd from the Sun)")]


def _saraswathi(chart: RamanChart, matter: str) -> list[DisplayReason]:
    """3HCC:5751-5755: Jupiter, Venus and Mercury in the Lagna, 2nd, 4th, 5th, 7th, 9th or 10th,
    Jupiter in his own, exaltation or friendly sign."""
    h = _houses(chart)
    if matter not in ("self", "education", "wealth", "marriage", "children") or any(
            h.get(n) not in (1, 2, 4, 5, 7, 9, 10) for n in ("Jupiter", "Venus", "Mercury")):
        return []
    if dignity("Jupiter", chart) not in _STRONG and gr.sign_relation(
            "Jupiter", chart.planets["Jupiter"].sign) != "friend":
        return []
    return [_yoga("Saraswathi", ((), 1, "learned in all sciences, famous, rich, good wife and "
                                 "children", "3HCC:5756-5758"))]


def _parivraja(chart: RamanChart, matter: str) -> list[DisplayReason]:
    """The ascetic combinations Raman prints under the 10th house, where he says why they belong
    there (HTJAH-II:11001-11006, 11030-11040). A combust member breaks the group ones."""
    if matter not in ("profession", "losses"):
        return []
    h = _houses(chart)
    why = []
    burnt = {n for n in _SEVEN if n in h and chart.planets[n].combust_fraction}
    if sum(h.get(n) == 10 for n in _SEVEN) == 4 \
            and not any(h.get(n) == 10 for n in burnt):            # HTJAH-II:11032-11035
        why.append(("four planets in the 10th", "HTJAH-II:11032-11035"))
    for hs in _GOOD_HOUSES:
        group = [n for n in _SEVEN if h.get(n) == hs]
        if len(group) >= 5 and gr.lord_of(chart, 10) in group and not burnt & set(group):
            why.append((f"five planets with the 10th lord in the {ordinal(hs)}",
                        "HTJAH-II:11030-11035"))
    moon = chart.planets.get("Moon")
    if moon and "Saturn" in gr.aspecting_planet(chart, "Moon") \
            and SIGN_LORDS.get(moon.navamsa_sign) in ("Saturn", "Mars"):
        why.append((f"the Moon in the Navamsa of {SIGN_LORDS[moon.navamsa_sign]}, aspected by "
                    "Saturn", "HTJAH-II:11037-11040"))
    return [_yoga("Parivraja", ((), 1, "renunciation, a spiritual life", cite), f" ({w})")
            for w, cite in why]


def _bandhana(chart: RamanChart, matter: str) -> list[DisplayReason]:
    """The confinement combinations Raman prints under the 12th (HTJAH-II:16426-16439), beside
    the one in Three Hundred Combinations (``Y.BANDHANA``)."""
    if matter != "losses":
        return []
    h, out = _houses(chart), []
    row = lambda cite: ((), -1, "captivity, usually", cite)
    if all(any(h.get(m) == x for m in NATURAL_MALEFICS) for x in (2, 5, 9, 12)):
        out.append(_yoga("Bandhana", row("HTJAH-II:16429-16430"),
                         " (malefics in the 2nd, 5th, 9th and 12th)"))
    lagna_lord = gr.lord_of(chart, 1)
    if h.get(lagna_lord) and _flankers(chart, 1, NATURAL_MALEFICS) \
            and _flankers(chart, h[lagna_lord], NATURAL_MALEFICS):
        out.append(_yoga("Bandhana", row("HTJAH-II:16426-16427"),
                         f" (the Lagna and its lord {lagna_lord} both hemmed between malefics)"))
    return out


def _marutha(chart: RamanChart, matter: str) -> list[DisplayReason]:
    """Raman defines Marutha only inside a worked chart (NH:8564-8567), so it is marked so."""
    s = {n: p.sign for n, p in chart.planets.items()}
    if matter not in ("wealth", "profession") or not all(
            n in s for n in ("Jupiter", "Venus", "Moon", "Sun")):
        return []
    # His own chart has Jupiter in Venus's sign, so the trine counts the sign itself.
    if gr.count(s["Venus"], s["Jupiter"]) in (1, 5, 9) and gr.count(s["Jupiter"], s["Moon"]) == 5 \
            and gr.count(s["Moon"], s["Sun"]) in (1, 4, 7, 10):
        row: _Row = ((), 1, "one of the factors making for immense wealth", "NH:8563-8567") \
            if matter == "wealth" else ((), 1, "social, financial and professional eminence",
                                        "NH:8510-8511")
        return [_yoga("Marutha", row, basis=APPLIED)]
    return []


def _named_yogas(chart: RamanChart, matter: str) -> list[DisplayReason]:
    records = {y.id: y for y in detect_yogas(chart)}
    fired = frozenset(records)
    out = [_yoga(name, row) for yid, (name, rows) in YOGA_SHOWN.items() if yid in fired
           for row in rows if matter in row[0]]
    for yid in sorted(fired & set(YOGA_ROUTES)):
        y = records[yid]
        if y.kind == "dhana" and yid.startswith("Y.DHANA") and matter in _WEALTH:
            out.append(DisplayReason("named_yoga", f"{y.name}: {y.effect}", 1,
                                     f"{y.source.work}:{y.source.line}", PRINTED, "Dhana"))
    if "Y.VIPAREETA" in fired and matter == "profession":
        y = records["Y.VIPAREETA"]
        out.append(DisplayReason("named_yoga", f"{y.name}: {y.effect}", 1,
                                 f"{y.source.work}:{y.source.line}", PRINTED, "Vipareeta Raja"))
    if matter == "profession":
        both = {gr.lord_of(chart, 9), gr.lord_of(chart, 10)}
        if len(both) == 2 and all(n in chart.planets and chart.planets[n].rasi_house == 12
                                  for n in both):
            out = [r for r in out if r.name != "Raja"]
            out.append(_yoga("Raja", ((), -1, "the lords of the 9th and 10th join, but in the "
                                      "12th, the house of loss: the yoga's indications disappear",
                                      "NH:5684-5688"), basis=APPLIED))
        for n in _strong_neecha_bhanga(chart):
            out.append(_yoga("Neechabhanga Raja", ((), 1, "men from humble ranks who rise",
                                                   "HTJAH-I:16152-16181"),
                             f" ({n} debilitated, the debility cancelled)"))
    return (out + _adhi(chart, matter) + _moon_yogas(chart, matter, fired)
            + _solar_yogas(chart, matter) + _saraswathi(chart, matter)
            + _parivraja(chart, matter) + _bandhana(chart, matter) + _marutha(chart, matter))


# -- 2. hemming -------------------------------------------------------------------------------

def _flankers(chart: RamanChart, house: int, group: frozenset[str]) -> str:
    """The ``group`` planets in the 12th and 2nd from ``house``, named; "" unless both hold one."""
    sides = [[n for n, p in chart.planets.items() if n in group and p.rasi_house == x]
             for x in (gr.sign_from(house, 12), gr.sign_from(house, 2))]
    return " and ".join("/".join(s) for s in sides) if all(sides) else ""


def _hemming(chart: RamanChart, house: int, bodies: dict[str, str]) -> list[DisplayReason]:
    """The house, the Lagna, the Moon, and every body under judgment, with the planets that hem
    them named (the reader's own items say only "between malefics")."""
    places = {f"the {ordinal(house)} house": house, "the Lagna": 1}
    for planet, role in bodies.items():
        if planet in chart.planets:
            places[f"{planet} ({role})"] = chart.planets[planet].rasi_house
    out = []
    for who, at in places.items():
        planet = "(" in who
        for group, sign, word, cite in (
                (NATURAL_MALEFICS, -1, "malefics (papakartari)",
                 "HTJAH-I:4211-4212" if planet else "HTJAH-I:2720-2721"),
                (NATURAL_BENEFICS, 1, "benefics (subhakartari)",
                 "HTJAH-I:1839-1841" if planet else "HTJAH-I:15019-15020")):
            by = _flankers(chart, at, group)
            if by and not (who == "the Lagna" and house == 1):
                out.append(DisplayReason("hemming", f"{who} is hemmed between the {word} {by}",
                                         sign, cite, APPLIED))
    return out


# -- 3 and 5. aspects on the house, company of the lord ---------------------------------------

def _natural(chart: RamanChart, house: int, lord: str) -> list[DisplayReason]:
    """The natural reading where the reader's item is weighed down by lordship. Raman asks for
    both to be balanced (HTJAH-I:5780-5793) and says both aloud of Jupiter for Aquarius Lagna:
    good as a natural benefic, bad as a lord (HTJAH-I:4418-4419). Only Jupiter: both passages
    speak of him, and of a lord joined by the Moon, Mercury or Venus Raman keeps to lordship
    ("a malefic in this case", HTJAH-I:1805-1806)."""
    out: list[DisplayReason] = []
    on_house = gr.aspecting_house(chart, house)
    for n in on_house:
        if n == "Jupiter" and gr.influence(chart, n, lord, None, "aspects").weight < 1:
            out.append(DisplayReason("house_aspects", f"{n} aspects the {ordinal(house)} house: "
                                     "good as a natural benefic, to be set against his lordship",
                                     1, "HTJAH-I:4418-4419", APPLIED))
    if not on_house:
        out.append(DisplayReason("house_aspects", f"no planet, good or bad, aspects the "
                                 f"{ordinal(house)} house, which Raman counts fairly strong", 1,
                                 "HTJAH-I:2809-2810", APPLIED))
    at = chart.planets.get(lord)
    if at is None:
        return out
    joins = [n for n, p in chart.planets.items() if n != lord and p.rasi_house == at.rasi_house]
    for how, names in (("joins", joins), ("aspects", gr.aspecting_planet(chart, lord))):
        for n in names:
            if n == "Jupiter" and gr.influence(chart, n, None, lord, how).weight < 1:
                out.append(DisplayReason("lord_association", f"{n} {how} the lord {lord}: good "
                                         "as a natural benefic, to be set against his lordship",
                                         1, "HTJAH-I:5780-5793"))
    return out


# -- 4. the Navamsa ---------------------------------------------------------------------------

def _nav_company(chart: RamanChart, sign: int, who: str, cite: str,
                 skip: str = "") -> list[DisplayReason]:
    """The natural benefics and malefics in, or aspecting, one Navamsa sign: one line, signed by
    which group is larger (our convention, as ``grading._navamsa_house`` does for occupants), so
    that a body touched by both kinds does not read as evidence for and against at once."""
    near = [n for n, p in chart.planets.items() if n != skip
            and (p.navamsa_sign == sign
                 or gr.count(p.navamsa_sign, sign) in ASPECT_HOUSES.get(n, ()))]
    good, bad = [n for n in near if n in NATURAL_BENEFICS], [n for n in near if n in NATURAL_MALEFICS]
    if not near:
        return []
    said = [f"{word} {', '.join(g)}" for word, g in (("natural benefics", good),
                                                     ("natural malefics", bad)) if g]
    return [DisplayReason("navamsa", f"in the Navamsa {who} is joined or aspected by the "
                          + " and the ".join(said),
                          (len(good) > len(bad)) - (len(good) < len(bad)), cite, CONVENTION)]


def _navamsa(chart: RamanChart, house: int, bodies: dict[str, str]) -> list[DisplayReason]:
    nl = varga.navamsa_sign(chart.asc_lon)
    out: list[DisplayReason] = []
    if house == 1 and nl == chart.asc_sign:
        out.append(DisplayReason("navamsa", "the Lagna is vargottama (the same sign in Rasi and "
                                 "Navamsa), hence strong", 1, "HTJAH-I:1859-1860"))
    target = gr.sign_from(nl, house)
    out += _nav_company(chart, target, f"the {ordinal(house)} house ({gr.SIGNS[target]})",
                        "HTJAH-I:979-980")
    if house == 1:
        bodies = {**bodies, SIGN_LORDS[nl]: bodies.get(SIGN_LORDS[nl], "lord of the Navamsa Lagna")}
    for planet, role in bodies.items():
        p = chart.planets.get(planet)
        if p is None:
            continue
        who = f"{planet} ({role})"
        at = gr.count(nl, p.navamsa_sign)
        sign = -1 if at in _DUSTHANA else 1 if at in _GOOD_HOUSES else 0
        out.append(DisplayReason("navamsa", f"in the Navamsa {who} is in the {ordinal(at)} from "
                                 "the Navamsa Lagna", sign, "HTJAH-I:486-487", APPLIED))
        friend = gr.sign_relation(planet, p.navamsa_sign) if planet in _SEVEN else "neutral"
        if SIGN_LORDS[p.navamsa_sign] != planet and friend != "neutral" \
                and p.navamsa_sign not in (rel.EXALTATION[planet][0], rel.DEBILITATION[planet][0]):
            good = friend == "friend"
            out.append(DisplayReason("navamsa", f"in the Navamsa {who} is in "
                                     f"{gr.SIGNS[p.navamsa_sign]}, {'a friendly' if good else 'an inimical'}"
                                     " sign", 1 if good else -1,
                                     "HTJAH-I:1831" if good else "HTJAH-I:1867-1868", APPLIED))
        out += _nav_company(chart, p.navamsa_sign, who, "HTJAH-I:1831-1832", planet)
    for n in _SEVEN:                       # the other planets that touch the house
        p = chart.planets.get(n)
        if p is not None and n not in bodies and p.vargottama and (
                p.rasi_house == house or n in gr.aspecting_house(chart, house)):
            out.append(DisplayReason("navamsa", f"{n}, who touches the house, is vargottama", 1,
                                     "HTJAH-I:3779-3780", APPLIED))
    return out


# -- 6. the few planet readings that are printed as general statements ------------------------

def _general(chart: RamanChart, matter: str) -> list[DisplayReason]:
    out: list[DisplayReason] = []
    movable = (1, 4, 7, 10)
    moon = chart.planets.get("Moon")
    if matter == "self":
        if moon is not None and moon.sign in movable:
            out.append(DisplayReason("other", "the Moon in a movable sign makes the mind wavering "
                                     "and somewhat unsteady", -1, "HTJAH-I:3942", APPLIED))
        lord = gr.lord_of(chart, 1)
        if chart.asc_sign in movable or (lord in chart.planets
                                         and chart.planets[lord].sign in movable):
            out.append(DisplayReason("other", f"the Lagna or its lord {lord} in a movable sign: "
                                     "travel in distant lands with profit", 1, "HTJAH-I:1117-1119"))
        if lord in chart.planets and chart.planets[lord].rasi_house == 1:
            out.append(DisplayReason("other", f"the Lagna lord {lord} in the Lagna: if well "
                                     "disposed, fame in his own community and country", 1,
                                     "HTJAH-I:1000-1001"))
    signs = {n: chart.planets[n].sign for n in _SEVEN if n in chart.planets}
    spaced = [n for n, s in signs.items() if any(gr.count(s, t) in (2, 12)
                                                 for m, t in signs.items() if m != n)]
    if matter == "self" and len(spaced) >= 6:
        out.append(DisplayReason("other", "almost all the planets are in the 2nd and 12th from "
                                 "each other (dwirdwadasa), which retards success in life", -1,
                                 "HTJAH-I:2802-2804", CONVENTION))
    return out


# -- 7. the place of the lord: the house of loss, the house of growth ---------------------------

def _own_loss(chart: RamanChart, house: int, lord: str) -> list[DisplayReason]:
    """A lord in the 12th from his own house. Only the houses where Raman says it: the 5th
    (HTJAH-I:5616) and the 9th (HTJAH-I:9149-9150, 9173). Of the 7th lord he only says to mark
    the place (NH:2076-2077), so it is left out."""
    cite = {5: "HTJAH-I:5616-5617", 9: "HTJAH-I:9173-9174"}.get(house)
    if cite is None or lord not in chart.planets \
            or chart.planets[lord].rasi_house != house - 1:
        return []
    return [DisplayReason("lord_house", f"{lord} (lord of the {ordinal(house)}) is in the 12th "
                          "from his own house, its house of loss", -1, cite, APPLIED)]


def _upachaya(chart: RamanChart, house: int, bodies: dict[str, str]) -> list[DisplayReason]:
    """A lord or karaka in the 11th, which Raman counts for him as an upachaya (HTJAH-I:18515-18517;
    NH:9340-9342). The 3rd and 6th are upachayas too, but there he usually counts the
    place against the planet, so they are left out; so are the lords of 6, 8, 12
    and of the 11th, and the 7th lord, whose printed result there is more than one marriage
    (HTJAH-I:8023)."""
    if house in _DUSTHANA or house in (7, 11):
        return []
    return [DisplayReason("karaka" if role == "karaka" else "lord_house",
                          f"{n} ({role}) is in the 11th, an upachaya (house of growth)", 1,
                          "HTJAH-I:18515-18517" if role == "karaka" else "NH:9340-9342", APPLIED)
            for n, role in bodies.items()
            if n in chart.planets and chart.planets[n].rasi_house == 11]


def display_reasons(chart: RamanChart, house: int, matter: str) -> tuple[DisplayReason, ...]:
    """Every extra reason for one matter of ``house`` (``matter`` is a key of ``MATTERS``)."""
    m = matter_for(house, matter)
    lord = gr.lord_of(chart, house)
    bodies = {lord: f"lord of the {ordinal(house)}"}
    if m.karaka:
        bodies[m.karaka] = (bodies[m.karaka] + " and karaka") if m.karaka in bodies else "karaka"
    hemmed = dict(bodies)
    hemmed.setdefault(gr.lord_of(chart, 1), "lord of the Lagna")
    hemmed.setdefault("Moon", "the Moon sign")
    return tuple(_named_yogas(chart, m.key) + _hemming(chart, house, hemmed)
                 + _natural(chart, house, lord) + _navamsa(chart, house, bodies)
                 + _own_loss(chart, house, lord) + _upachaya(chart, house, bodies) + _general(chart, m.key))
