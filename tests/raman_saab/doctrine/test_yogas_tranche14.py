"""Tranche 14 (2026-12-10): the Srik/Sarpa (Dala) correction and six general-section 3HC yogas.

Fire/silent pairs on synthetic stated-position charts. Unless stated, the Lagna is Aries
(asc_lon=0.0), so whole-sign house h spans lon [(h-1)*30, h*30).
"""
from __future__ import annotations

import dataclasses

from app.raman_saab.chart.model import RamanChart, SpecialPoint
from app.raman_saab.doctrine.yogas import YOGAS, YOGA_FAMILIES, YogaRecord

_NEW_IDS = ("Y.VANCHANA_CHORA_BHEETHI", "Y.PARIJATHA", "Y.SAREERA_SOUKHYA",
            "Y.DEHAKASHTA", "Y.DEHASTHOULYA", "Y.MATRUMOOLADDHANA")


def _chart(lons: dict[str, float], asc_lon: float = 0.0) -> RamanChart:
    return RamanChart.from_stated_positions(
        {p: {"lon": l, "bhava": 1} for p, l in lons.items()},
        asc_lon=asc_lon, ayanamsa="raman")


def _yoga(yid: str) -> YogaRecord:
    return next(y for y in YOGAS if y.id == yid)


def _with_gulika(chart: RamanChart, lon: float) -> RamanChart:
    sign = int(lon // 30) + 1
    point = SpecialPoint(name="Gulika", lon=lon, sign=sign, bhava=1, navamsa_sign=sign)
    return dataclasses.replace(chart, upagrahas={"Gulika": point})


class TestTranche14Registry:
    def test_new_records_registered_once_with_family_and_other_kind(self):
        """Each new record is in YOGAS once, in the named-3HC family, and never modulates."""
        ids = [y.id for y in YOGAS]
        for yid in _NEW_IDS:
            assert ids.count(yid) == 1
            assert YOGA_FAMILIES[yid] == "named (3HC)"
            assert _yoga(yid).kind == "other"


class TestSrikSarpa:
    def test_all_three_benefics_in_kendras_fires_srik(self):
        """Mercury, Jupiter and Venus all in kendras, no malefic there, forms Srik (3HCC:4635)."""
        c = _chart({"Moon": 5.0, "Mercury": 95.0, "Jupiter": 185.0, "Venus": 275.0,
                    "Sun": 125.0, "Mars": 65.0, "Saturn": 155.0})
        assert _yoga("Y.MALA").fires(c) is True

    def test_venus_with_moon_in_kendras_does_not_fire_srik(self):
        """The Moon is left out of account (3HCC:4646-4648): Venus and the Moon are not Srik."""
        c = _chart({"Venus": 5.0, "Moon": 95.0, "Mercury": 125.0, "Jupiter": 155.0,
                    "Sun": 125.0, "Mars": 65.0, "Saturn": 215.0})
        assert _yoga("Y.MALA").fires(c) is False

    def test_malefic_in_a_kendra_spoils_srik(self):
        """Kendras must be held exclusively by benefics (3HCC:4644-4645)."""
        c = _chart({"Moon": 35.0, "Mercury": 95.0, "Jupiter": 185.0, "Venus": 275.0,
                    "Sun": 125.0, "Mars": 65.0, "Saturn": 5.0})
        assert _yoga("Y.MALA").fires(c) is False

    def test_moon_in_kendra_does_not_spoil_sarpa(self):
        """All three malefics in kendras with only the Moon beside them forms Sarpa."""
        c = _chart({"Sun": 5.0, "Mars": 95.0, "Saturn": 185.0, "Moon": 275.0,
                    "Mercury": 35.0, "Jupiter": 65.0, "Venus": 35.0})
        assert _yoga("Y.SARPA").fires(c) is True


class TestParijatha:
    def test_raman_chart_34_chain_fires(self):
        """Libra Lagna, Venus in Pisces, Jupiter in Aries, Mars in own Scorpio (3HCC:2898-2902)."""
        c = _chart({"Venus": 335.0, "Jupiter": 5.0, "Mars": 215.0}, asc_lon=185.0)
        assert _yoga("Y.PARIJATHA").fires(c) is True

    def test_both_terminal_planets_weak_and_off_angle_does_not_fire(self):
        """Mars in Virgo (12th) and the Moon, lord of Jupiter's Cancer navamsa, in Leo (11th)."""
        c = _chart({"Venus": 335.0, "Jupiter": 12.0, "Mars": 165.0, "Moon": 125.0},
                   asc_lon=185.0)
        assert c.planets["Jupiter"].navamsa_sign == 4, "fixture: Jupiter in Cancer navamsa"
        assert _yoga("Y.PARIJATHA").fires(c) is False


class TestSareeraSoukhya:
    def test_lagna_lord_in_lagna_fires(self):
        """Mars, lord of Aries Lagna, in the 1st (a kendra) forms Sareera Soukhya (3HCC:4800)."""
        assert _yoga("Y.SAREERA_SOUKHYA").fires(_chart({"Mars": 5.0})) is True

    def test_none_of_the_three_in_kendra_does_not_fire(self):
        """Lagna lord, Jupiter and Venus all outside the kendras."""
        c = _chart({"Mars": 35.0, "Jupiter": 65.0, "Venus": 125.0})
        assert _yoga("Y.SAREERA_SOUKHYA").fires(c) is False


class TestDehakashta:
    def test_lagna_lord_in_eighth_unaspected_fires(self):
        """Mars in Scorpio, the 8th from Aries, with no benefic aspect (3HCC:4828-4829)."""
        assert _yoga("Y.DEHAKASHTA").fires(_chart({"Mars": 215.0, "Jupiter": 65.0})) is True

    def test_lagna_lord_with_saturn_fires(self):
        """Mars joined by the malefic Saturn in the same sign."""
        assert _yoga("Y.DEHAKASHTA").fires(_chart({"Mars": 65.0, "Saturn": 70.0})) is True

    def test_benefic_aspect_on_lagna_lord_cancels(self):
        """Jupiter in Cancer aspects Scorpio by its 5th: the yoga is defunct (3HCC:4834-4836)."""
        assert _yoga("Y.DEHAKASHTA").fires(_chart({"Mars": 215.0, "Jupiter": 95.0})) is False


class TestDehasthoulya:
    def test_venus_ruled_lagna_fires(self):
        """Taurus Lagna: the lagna lord Venus is a watery planet (arm 116, 3HCC:4902-4903)."""
        assert _yoga("Y.DEHASTHOULYA").fires(_chart({"Venus": 125.0}, asc_lon=35.0)) is True

    def test_lagna_lord_and_navamsa_lord_in_ramans_watery_signs_fires(self):
        """Mars in Cancer (Leo navamsa) with the Sun in Capricorn, watery in Raman's list (114)."""
        c = _chart({"Mars": 95.0, "Sun": 275.0, "Jupiter": 65.0})
        assert c.planets["Mars"].navamsa_sign == 5, "fixture: Mars in Leo navamsa"
        assert _yoga("Y.DEHASTHOULYA").fires(c) is True

    def test_no_arm_satisfied_does_not_fire(self):
        """Aries Lagna, Mars in Taurus, Jupiter in Gemini not aspecting the Lagna."""
        c = _chart({"Mars": 35.0, "Saturn": 125.0, "Jupiter": 65.0})
        assert _yoga("Y.DEHASTHOULYA").fires(c) is False


class TestMatrumooladdhana:
    def test_second_and_fourth_lords_conjoined_fires(self):
        """Venus (2nd lord) with the Moon (4th lord) for Aries Lagna (3HCC:5379)."""
        assert _yoga("Y.MATRUMOOLADDHANA").fires(_chart({"Venus": 125.0, "Moon": 128.0})) is True

    def test_fourth_lord_aspects_second_lord_fires(self):
        """The Moon in Aquarius aspects Venus in Leo by its 7th."""
        assert _yoga("Y.MATRUMOOLADDHANA").fires(_chart({"Venus": 125.0, "Moon": 305.0})) is True

    def test_unrelated_lords_do_not_fire(self):
        """Venus in Leo and the Moon in Taurus: no conjunction, no aspect."""
        assert _yoga("Y.MATRUMOOLADDHANA").fires(_chart({"Venus": 125.0, "Moon": 35.0})) is False


class TestVanchanaChoraBheethi:
    def test_lagna_lord_with_saturn_fires(self):
        """Arm (c): Mars, lord of Aries Lagna, joined by Saturn (3HCC:1696-1697)."""
        assert _yoga("Y.VANCHANA_CHORA_BHEETHI").fires(
            _chart({"Mars": 5.0, "Saturn": 8.0})) is True

    def test_malefic_in_lagna_with_gulika_in_fifth_fires(self):
        """Arm (a): the Sun in the Lagna and Gulika in the 5th (3HCC:1692-1693)."""
        c = _with_gulika(_chart({"Sun": 5.0, "Mars": 65.0}), 125.0)
        assert _yoga("Y.VANCHANA_CHORA_BHEETHI").fires(c) is True

    def test_gulika_outside_the_trines_does_not_fire(self):
        """The Sun in the Lagna but Gulika in the 3rd: arm (a) fails, arm (c) absent."""
        c = _with_gulika(_chart({"Sun": 5.0, "Mars": 65.0}), 65.0)
        assert _yoga("Y.VANCHANA_CHORA_BHEETHI").fires(c) is False
