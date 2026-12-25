# bb2d31291 (carried fault 363), read by the code and the data

**PASS WITH FINDINGS. No musts, one should, five mays.** The change does what it says. The ships were not sailed here
beyond what the two test files sail; that is the other reader's.

## 1. Truth 7-1117
Holds what the account says. For each of 127 ports: the anchorage must name a feature; the chart must find a mark by
that name; the port's place, and the file's own latitude and longitude where given, must lie within a cable of it; the
depths, where both exist, within half a fathom. An outer road is held only if the chart finds its name.

Today: every anchorage names a feature, none is passed over; 229 of 254 places have a position of their own in the file,
none over 30 m from its mark; every depth compared is equal.

| plant | result |
|---|---|
| mark moved a cable and a half; fault 363 itself; the file's own place 482 m off | fails |
| no feature named; a feature the chart has not; another mark earlier taking the name | fails |
| depth 4.5 for 6 | fails |
| depth 6.4 for 6 (inside the half fathom, by design); the mark with no depth | passes |
| an outer road with no feature and a name the chart has not | passes, silently |

Passed over: 16 outer roads (algiers, almeria, cartagena, ceuta, gibraltar, ivica, malaga, morlaix, oran, palma,
st-helier, st-marys, syracuse, tangier, tarifa, trapani). Depth not compared at six places: oporto and royan (both
places), setubal's anchorage, st-peter-port's outer road.

## 2. "No tile moves"
True. Under `data/`, only channel-mid.yaml, manifest.yaml, dartmouth.yaml and st-malo.yaml change. The manifest's one line
is the build's fingerprint, which hashes the features files; recomputed at 8429d1c6a, bb2d31291 and the stage's head, it
equals the committed one each time. The features index, recomputed, is the committed one. In the build the features feed
the index, the checks and the counts, not the tiles (by reading; the tiles were not rebuilt).

## 3. Who reads `st-malo-road`
- The captain's `{anchorage}` and "distance to": now the anchorage itself. Truer; this is the mend.
- The planner's leg and the pilot go to the port's place, which was already there: the same answer.
- A course shaped for "the road of St Malo" now leads to mid-channel instead of the strand. Truer.
- The arming's ground: sand at both places, the same.
- Truth 7-1105 (test_chart_audit.py) plants a track on this mark: run, passes. No scenario or pin found with its place.
- `atlantic-east` and `channel-mid` both give the new place, 9.75 m at the datum.

## 4. The frigate
**The moved mark does not put a berth where she cannot swing.** Least water under the keel over the whole circle, at the
lowest the tide can be:

| | new place | old place |
|---|---|---|
| brig | 3.3 m | touches, by 3.4 |
| frigate | 2.2 m | touches, by 4.7 |
| 74 | 0.3 m | touches, by 6.7 |
| three-decker | touches, by 1.1 | touches, by 8.3 |

The refusal belongs to the place she rounded to, not to the mark. To let go she needs her draught and a fathom, 6.43 m, at
low water *by her master's reckoning*. The mark has 9.75 m at the datum. But a patch of 5.8 m (Bellin's 4 1/2) lies from
50 to 280 m off it, north-north-east round to east-south-east, and about a third of the water within 300 m has less than
6.43 m at the datum. The master's three fathoms (5.5 m) fits that patch. The dead end after the refusal is 357, as the
report says. But 357 is not quite the whole of it: see S1.

## 5. Truths 7-1118 and 7-1119
- **7-1118** keeps Dartmouth's own tracks in 7 m and more. The old way out fails it, and so does the old way in. The old
  leg from the sea passes, rightly: it is clear water. Measured: 7.27 m least on the way in, 6.4 m within 50 m.
- **7-1119** keeps Berry Head's end from Brixham road, and the shore's distance from the outer road. Torbay's old tiles
  fail it at once; on them the shore is 1,134.6 m off, the text's 1,135.

The Homestone lies 4.05 cables from the Blackstone, bearing 192 true, 213.5 by the day's compass: "south by west" and
"S.W. by S." are both right. The swinging figures in Dartmouth's report (fault 359's section) are right on both charts.

## 6. Tests
`test_chart_waters.py` and `test_ports.py`, fast and slow, one worker: **195 passed**, 31 min 38 s.

## Findings
**Should**
- **S1. Name the second cause in the report.** "That is carried fault 357" explains why she has no further order, not
  why she was refused. The let-go test asks draught and a fathom by the master's reckoned tide; the berth's rule asks the
  chart's water at the true lowest tide. At 5.8 m at the datum with the lowest tide 1.0 m above it, a frigate keeps 2.2 m,
  more than the fathom, and is still refused if he reckons 5.5 m. With 357 mended she would no longer be lost, but could
  still be refused good water beside this mark. One sentence there, or in 357's entry, would keep it. (That she rounded to
  over the patch is inferred from the depths; the other reader's log can settle it.)

**Mays**
- M1. 7-1117 could list the 16 outer roads it passes over, so that a misspelt name is not a silent pass.
- M2. It could say, or count, where no depth is compared; a mark that loses its depth passes.
- M3. It does not hold moorings. La Rochelle's stands 524 m and Lorient's 301 m from the chart's mark of the same name.
  Not looked into; either may be meant.
- M4. The new `says` of St Malo's road gives six fathoms and no word of the 4 1/2 close to the eastward; the old gave
  "four or five". The `fix` has it, but a captain reads `says`.
- M5. In the report's table the schooner anchors 344 m off for 15 m. She is safe, but it is a second figure that went the
  other way, and the text says "One is worse".

## Not checked
- The report's table of voyages: not sailed again. Its own count (three aground before, two now) agrees with its rows.
- The tiles rebuilt from the sources; Faden, White, Bellin, Imray and Collins at their originals.
- In Dartmouth's report, fault 359's counts of ports (96, 64, 50), and that 7-1097 finds the cliffs plant too.
- Any test file but the two, and 7-1105.
