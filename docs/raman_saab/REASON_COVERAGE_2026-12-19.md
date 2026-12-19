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
