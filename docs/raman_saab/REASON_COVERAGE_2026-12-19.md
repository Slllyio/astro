# Reasons shown: the rules alone, and with Raman's order of checks beside them (2026-12-19)

User decision 2026-12-19: with the verdict score at its measured limit (240 / 334 / 31 on 365,
eight further cited fixes held on 2026-11-05, no unseen Raman charts left), the next round of
work is to put more of the reasons Raman himself states on the page, each tied to his text.
This is coverage of his stated reasons. It is not accuracy, and no verdict changed.

Tool: `python -m tools.raman_saab.reason_coverage` (matching rule fixed and committed before the
first run; it is mechanical and looser than the hand matching behind the judge's column, so the
combined figure is an upper estimate). Data: `reason_coding/procedure_reader_coverage.json`.

| Kind of reason | Raman states | Rules show | Order of checks shows | Either | Checks read it the other way | Checks name it, uncounted |
|---|---|---|---|---|---|---|
| other (specific planet readings) | 222 | 29 | 0 | 29 | 0 | 0 |
| karaka | 175 | 103 | 147 | 156 | 14 | 6 |
| reading from the Moon or another frame | 175 | 16 | 89 | 96 | 18 | 1 |
| lord's associations | 160 | 53 | 93 | 113 | 33 | 24 |
| dasa timing (not in a birth chart) | 158 | 0 | 0 | 0 | 0 | 0 |
| named yogas | 154 | 28 | 0 | 28 | 0 | 0 |
| aspects on the house | 151 | 38 | 74 | 83 | 18 | 26 |
| Navamsa | 144 | 29 | 38 | 52 | 21 | 45 |
| occupants | 140 | 96 | 62 | 109 | 16 | 48 |
| lord's house | 134 | 83 | 82 | 103 | 13 | 37 |
| known life facts (not in a birth chart) | 93 | 0 | 0 | 0 | 0 | 0 |
| Rahu / Ketu | 92 | 30 | 52 | 55 | 12 | 3 |
| lord's dignity | 62 | 28 | 33 | 44 | 6 | 22 |
| hemming | 53 | 20 | 4 | 23 | 0 | 0 |
| 6th/8th/12th lords | 42 | 7 | 30 | 33 | 7 | 3 |
| maraka / longevity | 27 | 16 | 0 | 16 | 0 | 0 |
| general maxim | 20 | 4 | 0 | 4 | 0 | 0 |
| **All** | **2,002** | **580 (29%)** | **704 (35%)** | **944 (47%)** | 158 | 215 |

Of the 1,751 reasons a birth chart can carry at all, the rules show 33% and the two together up
to 54%. (Two coded matters, 9 reasons, have left the scored pool since October.)

## What shipped

The cited reading (`app.raman_saab.cited`) now prints, for every house, "Raman's own order of
checks": the house, its lord, the karaka and the view from the Moon, each item with its sign and
book line, and the Navamsa note. It comes from the procedure reader, which stays a separate
instrument. Its own conclusion is printed with its record (151 of 389 as a judge) and labelled
as not the verdict.

## What is still missing, in order of size

1. Specific planet readings ("Mercury in Lagna aspected by Saturn: solid intellect"): 193.
2. Named yogas carried to the matter they decide: 126. Raman most often applies Adhi (12),
   Bandhana (10), Malavya (6), Dhana (6), Gajakesari (5), Hamsa, Subhavesi, Parivraja and
   Chandra-Mangala (3 each). Most are already detected; they are not routed to the matter.
3. Navamsa: 92 missing, and 45 where the reader names the planet but gives it no weight.
4. Aspects on the house: 68 missing, 26 named but uncounted (the functional-nature rule zeroes
   them where Raman counts the natural benefic).
5. Hemming: 30. The reader's kartari check almost never fires where Raman cites one.
6. Lord's associations: 47 missing, and 33 read the other way.

# Second round: filling the gaps (2026-12-19)

Owner's request: "Fill the gaps". A new display layer, `app/raman_saab/cited/reasons.py`, adds
the reasons Raman's books state as a general matter, each with its sign and book line, under
"More of what Raman counts" in the cited reading (HTML and markdown). No judge, rule, polarity,
golden or baseline changed: the ratchet reads 240 / 334 / 31 on 365, as before.

The matching rule for the new items was committed (2b6ce95c) before any of them was written.
"New lines" is the number of Raman's reasons the new items match. "Other chart" is the control:
the same items taken from a different chart with the same house. "Both signs" counts matches
where the page also carries an item of the opposite sign for that reason.

| Kind of reason | Raman states | Before | After | New lines match | Other chart | Both signs | Read opposite |
|---|---|---|---|---|---|---|---|
| named yogas | 154 | 28 | 91 | 76 | 31 | 0 | 2 |
| hemming | 53 | 23 | 49 | 48 | 24 | 9 | 0 |
| aspects on the house | 151 | 83 | 113 | 40 | 18 | 0 | 3 |
| Navamsa | 144 | 52 | 107 | 96 | 70 | 60 | 24 |
| lord's associations | 160 | 113 | 123 | 19 | 12 | 0 | 12 |
| other (specific planet readings) | 222 | 29 | 44 | 16 | 14 | 5 | 6 |
| every other kind | 1,118 | 616 | 616 | 0 | 0 | 0 | 0 |
| **All** | **2,002** | **944 (47%)** | **1,143 (57%)** | 295 | 169 | 74 | 47 |

Of the 1,751 reasons a birth chart can carry, 1,143 is 65%. The page gains 8.5 lines per matter
on average (22 at most).

**How to read the gain.** Named yogas and hemming match about twice as often on the right chart
as on a wrong one, so they carry real information. The Navamsa gain is weak: 96 against 70, and
60 of the 96 also have a line of the opposite sign beside them. The specific planet readings row
is near chance (16 against 14). None of this is accuracy.

**Order of work.** The rule was fixed first, but the items were revised after a first run, so
the figures are not blind. The revisions: a Navamsa body touched by benefics and malefics now
gives one netted line instead of one for and one against (matches fell); the natural reading was
cut back from all benefics to Jupiter (matches fell from 1,161 to 1,141 with both changes);
Marutha's trine was widened to count the same sign, because Raman's own chart for it has Jupiter
in Venus's sign (two matches, both on that chart).

## Shipped and held, gap by gap

1. **Named yogas.** Shipped with the results his text prints for each: the five mahapurusha
   yogas, Adhi by degree (one strong benefic, two or three), Gajakesari, Chandra-Mangala,
   Sunapha, Anapha, Subhavesi, Obhayachari, Budha-Aditya, Amala, Parvata, Lakshmi, Saraswathi,
   Chatussagara, Damini, Sakata, Bandhana, Parivraja, the raja, dhana, vipareeta and
   neechabhanga raja yogas. Marutha is defined only inside a worked chart and is marked so.
   Held: Sankha and Kahala (fire in a third to a half of charts), Parijatha (as loose),
   Mahabhagya (needs the native's sex), raja yogas 245 to 263 (3HCC:8580-8584), Papadhi, and
   Bandhana forms found only in single worked charts. 38 of the 154 coded reasons name no yoga
   the fixed rule can match (mostly exchanges of signs), so they stay missing.
2. **Hemming.** The old items never named the hemming planets and looked only at the house and
   the Moon. The new ones name them, and cover the house, the Lagna, its lord, the house lord,
   the karaka and the Moon. Held: hemming by degree inside one sign.
3. **Aspects on the house.** Shipped: Jupiter's aspect read by nature beside the reading by
   lordship (HTJAH-I:4418-4419, 5780-5793), the unaspected house, the house free of malefics
   (the last two from worked charts, marked so). Held: the same for the Moon, Mercury and Venus,
   because Raman keeps to lordship there ("a malefic in this case", HTJAH-I:1805-1806).
4. **Navamsa.** Shipped: the house counted from the Navamsa Lagna, the lord's and karaka's
   Navamsa house, sign and company, the vargottama Lagna, vargottama planets touching the house.
   Held: counts of Navamsas gained (number of siblings or children), the 22nd drekkana.
5. **Lord's associations.** Shipped: Jupiter by nature, as above. The 33 older opposite readings
   stay; most come from the functional-nature rule, which his text also supports. The new items
   add 12 opposite readings of their own, mostly where Raman names a malefic on the lord and the
   new line shows Jupiter.
6. **Specific planet readings.** 193 were missing. A sample of 40 (seed 40) was read and
   grouped. Four groups are printed as general statements and shipped: the Moon in a movable
   sign, the Lagna or its lord in a movable sign, the Lagna lord in the Lagna, and planets in
   the 2nd and 12th from each other (the "six of seven" threshold is ours). The rest are
   one-off readings of a single chart, or sums of other factors, and are not encodable as rules.

Each cited passage was opened and compared with the wording of its item; three items were
reworded because they said more than the lines do. No second reader has reviewed them.

Side finding: the order-of-checks block cites `HTJAH:` without a volume, which the source viewer
cannot open. The new items use `HTJAH-I:` and `HTJAH-II:`, which it can.
