"""The further printed reasons of the cited reading (app/raman_saab/cited/reasons.py)."""
from __future__ import annotations

import ast
from collections import Counter
from pathlib import Path

import pytest

from app.raman_saab.chart.model import RamanChart
from app.raman_saab.cited import corpus, reading
from app.raman_saab.cited import reasons as rs
from app.raman_saab.judges import house_template as ht
from app.raman_saab.procedure import grading as gr
from app.raman_saab.procedure.matters import MATTERS

_APP = Path(__file__).resolve().parents[3] / "app" / "raman_saab"
_needs_books = pytest.mark.skipif(corpus.file_for("3HCC") is None,
                                  reason="book texts not on this machine")

#: A word the cited lines must contain (spelled as the scan spells it).
_ANCHORS = {
    "3HCC:2178-2181": "learned", "3HCC:2187-2192": "Malavya", "3HCC:8437-8440": "Raja Yoga",
    "3HCC:2225-2229": "questionable", "3HCC:2289-2294": "Ruchaka", "3HCC:2355-2358": "Bhadra",
    "3HCC:1508-1518": "Adhi", "3HCC:1151-1156": "Sunapha", "3HCC:5751-5755": "Saraswathi",
    "3HCC:4390-4395": "Damini", "3HCC:9301-9313": "Bandhana", "3HCC:1737-1768": "poverty",
    "3HCC:1932-1941": "virtuous", "HPA-20:122-126": "Kesariyoga", "HPA-20:161-165": "Vesi",
    "HTJAH-I:2955-2956": "Gajakesari", "HTJAH-I:2893-2896": "Chandramangala",
    "HTJAH-I:16152-16181": "humble", "HTJAH-I:608-610": "financial prosperity",
    "HTJAH-I:18515-18517": "upachaya", "NH:9340-9342": "Upachaya",
    "HTJAH-I:5616-5617": "house of loss", "HTJAH-I:9173-9174": "house of loss",
    "NH:5684-5688": "house of loss",
    "HTJAH-II:11037-11040": "renounces",
    "HTJAH-II:16426-16427": "imprisonment", "HTJAH-II:16429-16430": "captivity",
    "NH:8563-8567": "Marutha", "NH:8510-8511": "Marutha", "HTJAH-I:4211-4212": "Papakarthari",
    "HTJAH-I:2720-2721": "hemmed", "HTJAH-I:1839-1841": "Subhakarthari",
    "HTJAH-I:15019-15020": "subhakartari",
    "HTJAH-I:4418-4419": "natural benefice", "HTJAH-I:2809-2810": "fairly strong",
    "HTJAH-I:5780-5793": "dual", "HTJAH-I:979-980": "Navamsha", "HTJAH-I:486-487": "Navamsha",
    "HTJAH-I:1859-1860": "Vargottamamsa", "HTJAH-I:1831-1832": "Navamsha",
    "HTJAH-I:3942": "movable", "HTJAH-I:1117-1119": "movable", "HTJAH-I:2802-2804": "Dwirdwadasa",
}


@pytest.fixture(scope="module")
def r() -> reading.CitedReading:
    return reading.from_birth("Baseline", "1990-07-15", "12:00", 5.5, 12.97, 77.59,
                              stability=False)


def _all(chart: RamanChart) -> list[tuple[int, str, rs.DisplayReason]]:
    return [(h, m.key, x) for h, ms in MATTERS.items() for m in ms
            for x in rs.display_reasons(chart, h, m.key)]


class TestDisplayReasons:
    def test_every_reason_is_signed_and_cited(self, r: reading.CitedReading) -> None:
        """Every item carries a sign, a known basis and a resolvable kind of citation token."""
        items = [x for _h, _m, x in _all(r.chart)]
        assert items
        for x in items:
            assert x.weight in (-1, 0, 1) and x.text
            assert x.basis in (rs.PRINTED, rs.APPLIED, rs.CONVENTION)
            assert x.cite.split(":")[0] in ("HTJAH-I", "HTJAH-II", "3HC", "3HCC", "HPA-20", "NH")
            assert (x.kind == "named_yoga") == bool(x.name)

    def test_hemming_is_shown_exactly_when_both_neighbours_hold_one(
            self, r: reading.CitedReading) -> None:
        """A house is hemmed when the 12th and 2nd from it both hold a planet of one class."""
        at = {n: p.rasi_house for n, p in r.chart.planets.items()}
        for h in range(1, 13):
            shown = {x.weight for x in rs.display_reasons(r.chart, h, MATTERS[h][0].key)
                     if x.kind == "hemming" and x.text.startswith(f"the {reading.ordinal(h)} house")}
            want = {w for w, group in ((-1, rs.NATURAL_MALEFICS), (1, rs.NATURAL_BENEFICS))
                    if all(any(at[n] == side for n in group)
                           for side in (gr.sign_from(h, 12), gr.sign_from(h, 2)))}
            assert shown == want, h

    def test_natural_reading_is_jupiters_alone(self, r: reading.CitedReading) -> None:
        """Raman reads an aspect by nature against lordship only of Jupiter (HTJAH-I:4418)."""
        said = [x.text for _h, _m, x in _all(r.chart) if "set against his lordship" in x.text]
        assert all(t.startswith("Jupiter") for t in said)

    def test_place_of_the_lord_matches_the_chart(self, r: reading.CitedReading) -> None:
        """House of growth: the 11th only. House of loss: the 12th from the lord's own house."""
        at = {n: p.rasi_house for n, p in r.chart.planets.items()}
        for h in range(1, 13):
            lord = gr.lord_of(r.chart, h)
            got = {x.weight for x in rs.display_reasons(r.chart, h, MATTERS[h][0].key)
                   if x.kind == "lord_house"}
            want = ({1} if at[lord] == 11 and h not in (6, 7, 8, 11, 12) else set()) \
                | ({-1} if h in (5, 9) and at[lord] == h - 1 else set())
            assert got == want, h

    def test_raja_yoga_in_the_twelfth_is_read_as_lost(self) -> None:
        """Tippu Sultan (NH chart 21): Raman says the yoga's indications disappeared."""
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import test_goldens as tg  # loaded by path (tests/ is not a package)
        rec = next(x for x in tg._TRACK_B_RATCHET if x["id"] == "NH.chart_21")
        raja = [x for x in rs.display_reasons(tg.build_chart(rec), 10, "profession")
                if x.name == "Raja"]
        assert [x.weight for x in raja] == [-1]

    def test_one_navamsa_company_line_per_body(self, r: reading.CitedReading) -> None:
        """A body touched by both kinds gets one netted line, not one for and one against."""
        for h, ms in MATTERS.items():
            for m in ms:
                who = Counter(x.text.split(" is joined or aspected")[0]
                              for x in rs.display_reasons(r.chart, h, m.key)
                              if " is joined or aspected" in x.text)
                assert not who or max(who.values()) == 1, (h, m.key)

    @_needs_books
    @pytest.mark.parametrize("cite,word", sorted(_ANCHORS.items()))
    def test_cited_lines_say_what_the_item_rests_on(self, cite: str, word: str) -> None:
        """The cited book lines contain the word the item rests on."""
        assert cite in (_APP / "cited" / "reasons.py").read_text(encoding="utf-8")
        assert word in " ".join(corpus.passage(cite)["text"].split())


class TestDisplayOnly:
    def test_only_the_cited_reader_imports_the_reasons(self) -> None:
        """No judge, procedure or doctrine module may read the display reasons."""
        users = set()
        for path in _APP.rglob("*.py"):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                names = ([node.module or ""] + [f"{node.module}.{a.name}" for a in node.names]
                         if isinstance(node, ast.ImportFrom)
                         else [a.name for a in node.names] if isinstance(node, ast.Import) else [])
                if any(n.endswith("cited.reasons") for n in names):
                    users.add(path.relative_to(_APP).as_posix())
        assert users == {"cited/reading.py"}

    def test_verdicts_equal_the_judges_own(self, r: reading.CitedReading) -> None:
        """The scored verdicts on the page are exactly what the judge returns."""
        for hr in r.houses:
            judged = {s.signification: s.verdict
                      for s in ht.judge_house(r.chart, hr.audit.house).significations}
            assert {t.matter: t.verdict for t in hr.audit.matters} == judged

    def test_both_renderers_print_every_reason(self, r: reading.CitedReading) -> None:
        """Markdown and HTML each carry every reason's text, citation and the notice."""
        md, html = reading.to_markdown(r, quotes=False), reading.to_html(r)
        assert "did not enter the verdict" in md and "did not enter the verdict" in html
        for _h, _m, x in _all(r.chart):
            assert x.text in md and x.cite in md
            assert reading.e(x.text) in html and x.cite in html
