# 4a63c00d (carried fault 369), the data's own consistency: second reader

**PASS WITH FINDINGS. No must, one should, five mays.** Read for the thirteen that stay; Ceuta is left aside as ruled.
Stage f03a1ce9b, compared with aaaf45a2. TRIED means run or counted by me; READ means by the text alone.

## Should
**S1 (TRIED). The six features indexes were not built again, so the chart cannot find the new marks by place.**
`Chart.nearby` looks only in `data/charts/features/<region>.index.json` (`freesail/world/chart.py`, 1540 and 2252). At
aaaf45a2 all 24 indexes agree with their files. Here six do not: balearics, channel-mid, channel-west,
mediterranean-west, sicily, strait. All fourteen marks are missing from them, and `nearby` finds none at its own place.
Finding by name works, so blockade, "distance to" and the two truths are right.
- *In play today:* little. Of the ground notes I asked about these marks, only St Mary's change: its mark says "sand",
  and with a true index the lead there brings up "sand" for "loose sand, not very tenacious", or for "rock" or nothing
  further out. The other thirteen have no bottom to give, so the later step that writes their bottoms would have no
  effect until this is mended.
- *No test tells.* The indexes are not in the manifest's fingerprint, and `--check` does not compare them.
- *With it:* the manifest's `feature_count` and `features_by_kind` were not moved either: channel-west 227 for 229,
  channel-mid 123 for 124, strait 100 for 102, mediterranean-west 107 for 111, balearics 89 for 92, sicily 123 for 125.
  Nothing in the game or the tests was found reading them.
- *Cure:* write the six indexes and counts by the tool's own `build_index`, and hold index to file by a test. It moves
  no tile, and the next commit touches the strait's file anyway.

## Mays
- **M1 (TRIED).** Nothing holds a mark's sentence to its figure: Syracuse's sentence changed to "Twenty fathoms" passes
  7-1117 and 7-1121. For eight of the thirteen (ivica, palma, algiers, malaga, almeria, cartagena, oran, tangier) the
  depth stands only in the sentence; file and mark give none. All eight sentences are right by the chart today.
- **M2 (READ).** St Helier's file still says beside the place "a league without the bay ... (Faden: 15 and 20 fathoms)",
  over a depth that is now 7. The place is 1.1 miles from the road of St Aubin; the chart has 7.4 fathoms.
- **M3 (TRIED).** St Mary's says 7 fathoms in all three places; the chart has 10.4 m, 5.7 fathoms. The file's comments
  say "12 m at the datum" and "half a mile south" of the Woolpack; it is 0.31 miles. The 7 is Imray's. Older than this hash.
- **M4 (TRIED).** The report rests on the depth *at* the marks ("10 to 62 m"), but a captain counts the road reached a mile
  and a half off. Within that, Syracuse has up to 375 m, 205 fathoms, and a fifth of the water is over 40 fathoms: much
  as Ceuta (275 m, a fifth). Among the other twelve the deepest is Algiers, 92 m. You have ruled Syracuse stays; one
  sentence in the report should say this, and 374's builder should have it as a case.
- **M5 (TRIED).** 7-1117 fails with `(57, 14) == (57, 15)` if an unmeasured mark is given a depth, a true one too. That is
  intended, but its message does not say "move the count".

## 1. The data against itself
- **Place, name and depth (TRIED).** For all fourteen the file and the mark have the same place to the metre and the same
  name. Where depth is given (st-helier 7, st-marys 7, morlaix 6, syracuse 28, trapani 10) file, mark and sentence agree.
- **Bottom (TRIED).** Only St Mary's gives one: sand in file and mark; its sentence is silent. None contradicts.
- **Sentences (TRIED).** Each distance and bearing measured from the mark it names: all right to the words used.
- **Every `feature:`** of every road, anchorage and mooring of the 127 ports exists on the chart (TRIED).
- **Gibraltar's and Tarifa's files** are the trunk's, byte for byte: the diff with be8fab3c is empty (TRIED).
- La Rochelle's and Lorient's moorings and marks are one place now (TRIED). No name of the old chart is answered differently.

## 2. The two truths, by plants (TRIED)
| plant | 7-1117 | 7-1121 | the chart's audit |
|---|---|---|---|
| none | pass | pass | pass |
| Gibraltar marked, its file with or without `feature:` | FAILS | FAILS | not run |
| Tarifa marked by another name, its file naming it | FAILS | FAILS | not run |
| the same mark, the file silent (no captain can reach it) | pass | pass | not run |
| Syracuse's mark 20 fathoms for 28 | FAILS | pass | not run |
| Algiers' mark given 5 fathoms, the file none | FAILS, by the count | pass | not run |
| Syracuse 60 fathoms in file and mark, over 28 of water | pass | pass | FAILS (`f-depth`) |
| Lorient's mooring `feature:` misspelt | FAILS | pass | not run |
| La Rochelle's mooring loses its feature, name misspelt | FAILS, by the count | pass | not run |
| Lorient's mooring for 60 feet of draught, in 4 fathoms | pass | pass | FAILS (`k-shut`) |
| St Mary's outer road given `deep_draught_ft: 60` | pass | pass | not told |
| Málaga's mark moved 556 m | FAILS | pass | not run |

They protect for the fourteen what they did for the sixteen. A draught deeper than its water is told at a mooring, by the
audit. On an outer road nothing tells, but the game reads that figure only at a mooring, so it would do nothing.

## 3. The counts (TRIED, all right)
229 features in channel-west, 227 before; 57 moorings with no mark, 70 held; 15 anchorages and outer roads with no depth to
compare, 17 with the two; 120 ports read "blockade", 106 before; 28 new names; nearest marks 580 m to 2.8 km. The report's
table adds to 37 captains, 25 ashore before and 18 now. The five others refused "blockade" are fault 373's.

## 4. Do the changed tests give anything up? No (READ, and by the plants)
- `test_chart.py`: 227 to 229, twice. Same strictness.
- 7-1117, old: an outer road the chart does not find is passed over silently. New: only the listed two are, and they must
  have no mark and no feature. Old: the anchorage must name a feature. New: the outer road must too, and a mooring's
  feature, if named, must exist. Moorings are held to place, new. The cable and half-fathom limits are unchanged.
- 7-1121 is new. No assertion was loosened or removed.

## 5. No tile moves: true (TRIED)
Under `data/` only seven features files, the manifest's one line and sixteen ports' files change. The fingerprint recomputed
is the committed 0fd0b6a2449d89a2. The recipe test passes. The tiles were not rebuilt from the sources.

## THE CHECK FOR THE NEXT COMMIT: Ceuta the third name
I made that change in a scratch copy (Ceuta's file as at aaaf45a2, its mark out, the name on the list) and ran the two truths.

| figure | now | with Ceuta out |
|---|---|---|
| 7-1117's count of places with no depth to compare | 15 | **14** (the test fails until it is moved: tried) |
| the report's "17 with the two" | 17 | **17, "with the three"** |
| moorings with no mark | 57 | 57 |
| channel-west's features, in `test_chart.py` | 229 | 229 (Ceuta is the strait's) |
| ports that read "blockade" | 120 | **119** (tried) |
| ports refused for want of a mark | 2 | 3 |
| new names the chart answers to | 28 | **26** (tried) |
| the strait's features | 102 | **101** (and in its manifest count and index, by S1) |
| the manifest's fingerprint | 0fd0b6a2449d89a2 | 56efe641647cb76d if the strait's file only loses Ceuta's entry and nothing else hashed changes |

In words:
- The test's comment ("The two outer roads of 127", "places to wait under sail") and both docstrings ("two still have
  none", "At two there is still no answer"). Ceuta's reason differs: 30 fathoms at the mark, deep water a mile and a half off.
- The report: "fourteen marked, two that wait" becomes thirteen and three; "nine of them in this step" becomes **eight**; the
  table's 37 captains become **35**, with 25 ashore before and 18 now unmoved, eleven better and four worse unmoved; Ceuta's
  row in both tables; "Where none went ashore before at Ceuta and Ivica".
- "10 to 62 m, thirty-four fathoms at the most" stays (Algiers).
- Ceuta's file must be the trunk's, byte for byte.

## What I ran
Fast tests of test_ports, test_chart and test_chart_audit on the stage: no failure. test_chart_audit fast and slow on
the stage: all pass. The plants above, in my own copy.

## Not checked
No ship sailed, nor the report's voyages, days or 374's figures; the slow tests of test_ports and test_chart; the old books at
their originals; the tiles rebuilt; the 76 anchorages whose figure parts from the water.
