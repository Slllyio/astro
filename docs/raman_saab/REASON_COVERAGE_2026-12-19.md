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
reworded because they said more than the lines do. (A second reader has since reviewed them:
see the third round.)

Side finding: the order-of-checks block cites `HTJAH:` without a volume, which the source viewer
cannot open. The new items use `HTJAH-I:` and `HTJAH-II:`, which it can.

# Third round, 2026-12-21: second review, wrong-chart control, the opposite readings

**Quote the difference, not the raw count.** The step-by-step checks and the extra reasons match
**948** of Raman's 2,002 stated reasons on the right chart, with the right direction. Taken from
other people's charts they still match **495**. What they say about the chart in hand is the
difference: **453 of 2,002 (23%)**. The raw count that also includes the rules is 1,133.

## The control

`tools/raman_saab/reason_coverage.py` now runs it every time. Method, committed before its first
run: for each matter, 25 other charts are drawn with a fixed seed (20261221), never one with the
same birth moment; the reader and the extra reasons are read on them and matched to Raman's
reasons for the real chart with the same rule; the average is subtracted. The judge's column
(580) was matched by hand, so it cannot be controlled and is left out of the difference.

| kind of reason | stated | raw, start | raw, now | right, start | right, now | wrong chart, now | difference, start | difference, now |
|---|---|---|---|---|---|---|---|---|
| lord's house | 134 | 103 | 105 | 82 | 91 | 15 | 68 | 76 |
| aspects on the house | 151 | 113 | 113 | 108 | 108 | 40 | 67 | 68 |
| lord's associations | 160 | 123 | 123 | 106 | 106 | 51 | 55 | 55 |
| occupants | 140 | 109 | 109 | 62 | 62 | 11 | 51 | 51 |
| from the Moon and other frames | 175 | 96 | 96 | 89 | 89 | 46 | 43 | 43 |
| named yogas | 154 | 91 | 79 | 76 | 63 | 28 | 44 | 35 |
| lord's dignity | 62 | 44 | 44 | 33 | 33 | 3 | 30 | 30 |
| hemming | 53 | 49 | 49 | 49 | 49 | 21 | 28 | 28 |
| nodes | 92 | 55 | 55 | 52 | 52 | 35 | 17 | 17 |
| dusthana lords | 42 | 33 | 33 | 30 | 30 | 13 | 17 | 17 |
| karaka | 175 | 156 | 157 | 147 | 149 | 134 | 15 | 15 |
| Navamsa | 144 | 107 | 107 | 102 | 102 | 88 | 14 | 14 |
| other planet readings | 222 | 44 | 43 | 16 | 14 | 11 | 4 | 3 |
| timing, life facts, maraka, maxims | 298 | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| **All** | **2,002** | **1,143** | **1,133** | **952** | **948** | **495** | **455** | **453** |

The extra reasons alone: 295 matched against 174 at the start, 293 against 172 now; difference
121 both times. So this round did not raise the figure. It removed matches that the text did not
support and replaced them with ones it does. The karaka and Navamsa rows are mostly what any
chart would show.

## Second review

Read-only reviewers saw only each claim, its direction and the cited lines, not the engine's
output or these figures.

| | supported | partly | wrong line | not supported | direction wrong |
|---|---|---|---|---|---|
| first pass, all 66 items | 39 | 27 | 0 | 0 | 0 |
| second pass, 27 reworded or new items | 17 | 9 | 0 | 1 | 0 |

What was done with the partly supported ones:

* **Removed**: "profession" from the Malavya and Hamsa yogas, "education" from Budha-Aditya,
  "gains" from Lakshmi, "wealth" from the dwirdwadasa line, "fortune" from the raja yogas, the
  house free of malefics (his chart for it ends with the house weak), Adhi's health and long life
  when fewer than three benefics form it.
* **Condition restored**: Sasa and the Moon, Sakata "often nominal", Bandhana's two reliefs, the
  Sun's combustion in the ascetic yogas, Chandra-Mangala's uncancelled debility.
* **Better passage**: raja yogas and position (3HCC:8437-8440; he heads the section in the
  10th-house chapter "Combinations for Political Power", HTJAH-I:15631), hemming (HTJAH-I:4211-4212,
  2720-2721, 1839-1841, 15019-15020 instead of a glossary), Neechabhanga (HTJAH-I:16152-16181).
* **Marked as one chart's reading**: Jupiter by nature, the Navamsa place of a planet, all
  hemming of a house or planet, the wavering mind of a movable Moon.
* **From the second pass**: the karaka in the 11th was re-cited, because the first passage only
  names the place; a lord in the 11th was re-cited to NH:9340-9342; the 7th lord in the 12th from
  the 7th was removed, because Raman only says to mark it.

These last corrections were checked by me against the text, not by a third blind pass.

## The opposite readings

47 at the start, 45 after the review fixes, 47 now: the new house-of-loss line settled one (NH 21) and
the new 11th-house lines brought three (HTJAH-I h5_18, NH 37, NH 74), where Raman's stated reason is a
different factor of the same planet. The 45 were classed one by one. **None is a reader bug.**

| what is behind it | count | where |
|---|---|---|
| Raman signs one planet in the Navamsa (or counts Navamsas gained, or reads from the Moon); our line is the netted company of the house or lord, or another planet | 24 | HTJAH-I charts 18, 40, 43, 44, 45, 52 (twice), 61, h5_16; HTJAH-II h11_05, h11_12; NH 19, 23, 26, 29, 30, 31, 35, 45, 47, 59, 65, 67, 75 |
| his reason is a malefic on the lord; ours is Jupiter on the same lord, so both can be true | 8 | HTJAH-I 10, 57, h5_08; HTJAH-II 74, 78, h12_04, h12_09; NH 19 |
| he names Jupiter among several planets and the code gives the whole one sign | 4 | HTJAH-I 45, h5_05; HTJAH-II h7_01; NH 28 |
| he reads Jupiter by his lordship | 3 | HTJAH-I 42; HTJAH-II h9_06, h9_07 |
| an unrelated planet remark matched by planet name | 4 | NH 29 (twice), 45, 55 |
| a special condition on a yoga | 2 | NH 21, 58 |

* **Fixed**: NH 21. A raja yoga of the 9th and 10th lords in the 12th is now shown as lost to
  "the house of loss" (NH:5684-5688).
* **Tested and held**: showing Jupiter without a sign wherever he is a malefic by lordship. The
  opposites fall from 45 to 30, but the difference falls from 444 to 432, and Raman does count
  him for good in most of those charts. The line already says it is to be set against his lordship.
* In NH 58 Raman lets Ketu spoil Gajakesari. That is one chart, so it is not made a rule.

## Navamsa

Two narrower versions built from how he signs his 144 Navamsa reasons were measured: only one-kind
company, dignity, vargottama and the lord's bad places (difference 12.2), and the present lines
without the good places (11.1). The present block gives 13.8, so **neither was kept**. This row
stays the weakest: a wrong chart matches 88 of the 102.

## Specific planet readings

The 193 missing ones were all read. No new general rule came out of them.

* Already in the engine: Lagna lord in the 2nd with the 2nd lord in the 11th (HTJAH house 2, no. 32).
* Held, only in worked charts: averaging the planets in the 11th and 12th to count elder brothers
  (HTJAH-I:16624-16673; counted differently in each of the three charts), Lagna lord in the Lagna
  in a fixed sign against living abroad (HTJAH-I:13446), Mars in the 6th to 8th for coverture.
* The rest are one-chart remarks: star lords, sums such as "all three factors are strong",
  planet characters, sign characters.

## Karaka, nodes, lord's house, occupants

* **Lord's house: two readings added.** The lord in the 11th, an upachaya, counted for him
  (NH:9340-9342; the karaka likewise, HTJAH-I:18515-18517), and the 5th or 9th lord in the 12th
  from his own house, "the house of loss" (HTJAH-I:5616-5617, 9173-9174). Difference 68 to 76.
  Left out: the lords of 6, 8, 11 and 12, the 7th lord in the 11th (more than one marriage,
  HTJAH-I:8023), and the 3rd and 6th as good places, which he usually counts against the planet.
* **Why these were unsigned before**: the step-by-step reader gives no weight to a lord in the
  2nd, 3rd or 11th, because no general rule for them is printed. The printed results of each lord
  in each house are already on the page as rules, mostly described without a sign.
* **Occupants, held.** 48 are named without a sign: the planet falls in another house by degree
  than by sign, or he is good by nature and bad by lordship. Raman balances these case by case.
* **Nodes, held.** Rahu in the 3rd, 6th or 11th is printed as good only against early death
  (HTJAH-I:9813-9814). In his own charts he signs Rahu in the 3rd against the matter 14 times of 16.
* **Karaka, held.** Its 14 opposites come from the same balance of nature and lordship. A wrong
  chart matches 134 of the 149, so there is little to gain here.
