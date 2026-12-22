PASS WITH FINDINGS: one must, small, and in the lookout's code, not in the ground. The chart passes.

The second reading of step 2b-ii, 22 December 2026. Played on `claude/trial-2` at 1c0603f3, unless another tree is named. "The trunk" is 155cc207; "the last hash" is 3b0bed66.

**In short.** The channel of Bas is now what the report says. A frigate goes through by the new bearings at a spring, a neap and on 12 June, and a 74 at a spring, with the builder's own figures. Going west works as well. My two musts of this morning are cured in the ground. What fails is the first name in the directions: ask the ship for the bearing of the English Castle and she says it is not in sight.

OBSERVED means I ran it and saw it. INFERRED means I read it.

## MUST

**M1. "The English Castle" is still not in sight when her bearing is asked.** OBSERVED on trial-2 and on dee76b69.
- The directions begin "keep the English Castle on 088". From the western entrance, by day, `the bearing of the English Castle` answers "not in sight", and `take a bearing of the English Castle` is refused.
- `the bearing of the Grand Château aux Anglois` answers "E (92°)" at the same moment.
- `steer for the English Castle` and `the distance to the English Castle` do know her. So the report's "answers to the English Castle" is half true.
- Cause, INFERRED: `Chart.find_feature` reads the new `also:` names; `Lookout.find` (`freesail/world/lookout.py`, about line 1709) does not.
- *Least mend:* let `Lookout.find` try `f.also` after the names it tries now, with a test that asks the bearing by that name.

## SHOULDS

- **S1. The Roche Piguet never covers in the lookout's words.** OBSERVED. Her head stands 6.6 m over the datum by the reader the keel uses. At 7.5, 8.1 and 9.2 m of tide she is under water, and `the bearing of the Roche Piguet` still answers "WNW". The last turn in the directions is made by her, and at the top of a spring a player's eye finds no rock. *Mend in the words alone:* turn east when **the English Castle bears 040**. I sailed that: the same water to the centimetre for a frigate at all three tides and a 74 at the spring, and 035 to 045 all serve.
- **S2. A captain bound for Morlaix by himself does not arrive.** OBSERVED, and older than this chart. Every order "shape a course for the offing of Morlaix bay" is refused, "The chart has no place named ...". A merchant brig put about, put her pilot off, and ten hours later was 30 miles out to sea. INFERRED: the port's `outer_road` has no `feature:`. On the trunk the same order is refused, and she struck.
- **S3. The pilot of Brest tells a 74 that "the ships of the line moor in the Penfeld under the castle".** OBSERVED, aboard a 74. The mooring takes the ground under her at low water of springs. The pilot of Morlaix says "the coasters go up on the flood" to quays no ship can reach. Both are the port files' words, true of the period and not of this chart.
- **S4. Dartmouth's anchorage is deep and narrow.** OBSERVED. See point 5.

## MAYS

- St Michael's Mount and the Bec de la Chèvre have ground, but their marks stand off it, by 240 m and 520 m. A cutter sailed across each mark's own point at high water of springs. The builder's file says where the ground is.
- The lookout calls the Pierre Blanche's ground "the land about the Grand Château aux Anglois".
- `steer for the English Castle` from the entrance shapes ESE for the flood. It is no substitute for holding her on 088.

## 1. THE CHANNEL OF BAS

Wind west 12 knots, topsails, helm orders alone. The least water is under her middle.

| ship, entering | steered every 20 s, bearings exact | every minute, whole degrees | the builder |
|---|---|---|---|
| frigate, 28 June 17:20 | passes, 3.31 m | passes, 2.95 m | 3.31 |
| frigate, 21 June 10:25 | passes, 2.03 m | passes, 1.51 m | 2.03 |
| frigate, 12 June 16:40 | passes, 2.62 m | passes, 2.19 m | 2.6 |
| 74, 28 June 17:20 | passes, 1.37 m | passes, 1.00 m | 1.45 |
| 74, 21 June 10:25 | passes, 0.16 m | **strikes** | 0.27 |

**Where is the least water?** For the frigate, and the 74 at a spring, at 48.735 N 3.988 W, abreast of the Isle Verte on the north edge of the narrows. The report's shoalest place, 48.7349 N 3.9830 W, is 370 m further east. The narrows are the right place to fear.

**How much room?** One bearing wrong at a time, the others right:

| bearing | serves a frigate at all three tides | the 74 at a spring | first that strikes |
|---|---|---|---|
| English Castle 088 | 085 to 090 | 077 to 089 | 090 for the 74; 084 and 092 for the frigate at the neap |
| Isle Verte 120, the turn | 109 to 131 | 109 to 131 | none tried |
| Pierre Blanche 110 | 108 to 111 | 099 to 111 | **112**, for the frigate and the 74 at a spring; 106 for the frigate at the neap |
| Roche Piguet 070 | 059 to 075 | 059 to 075 | 081 |

- The report's own margins (086 to 089, 115 to 125, 108 to 111, 065 to 075) all hold.
- **A point either side is too much** for the Castle and the Pierre Blanche, and for the Roche Piguet on one side. It is not for the turn at the Isle Verte.
- **The Pierre Blanche is the bearing to be nice about:** let her come to 112, two degrees out, and a frigate is ashore at a spring.
- **A slack helm fails at a spring.** Correcting by two degrees for each degree out, once a minute, the frigate struck at 27 minutes and the 74 at 15. At the neap and on 12 June the frigate still passed so.
- I found no form of standing order that waits on a mark's bearing, so a player holds these by asking.

**Going west.** The report gives no directions for it. By the same marks turned about (the Castle back on 088 astern, that is 268), the frigate passed on five tides and the 74 on two, steered closely: 1.9 to 3.6 m and 1.4 to 1.7 m under them. By the slack helm, two of five frigates and both 74s struck in the narrows. Turn when the Castle comes on 088, not when the Isle Verte bears 120: from the east that bearing comes too late.

**The first bearings struck a 74 at a spring. These do not.** The Castle on 090 still does.

## 2. THE FOUR MARKS

| mark | first seen from the west | from the north-east | a keel, at high water of springs |
|---|---|---|---|
| the English Castle | at 7 miles | at 6 miles | strikes from the three sides with water, hailed |
| the Isle Verte | at 6.4 | at 6.8 | not reached: the ground dries for 500 m on every side |
| the Roche Piguet | at 7 miles in the readings; the lookout never calls her | the same | a cutter goes over her, with 9.3 m of tide on 6.6 m of rock: right |
| the Pierre Blanche | at 3 miles, "a danger" | at 3 miles | strikes from the north and the east, hailed a cable off |

- The sizes above are true distances; the lookout's own estimates differ.
- The data the chart's panel draws from has all four, by name and place; the Castle by her French name only. I did not look at the panel drawn.
- The Roche Piguet does not cover in the lookout's words: S1.
- `the dangers` lists the Pierre Blanche and not the Roche Piguet.

## 3. THE THIRTEEN MARKS GIVEN GROUND

**A keel strikes them.** OBSERVED, a cutter at high water of springs steered at each from up to four sides, wherever there was water to start from. She struck every time at the English Castle, the Pierre Blanche, Looe Island, Annet, Nornour, Round Island, Peninnis Head, the Île de Sein, the Île Vierge, the Sept Îles and the Taureau. All were hailed but one side of the Taureau. The other two are in the MAYS. Béniguet I did not try.

**Nothing shipped passes over one.**
- Every leg of every western port's tracks has the depth it had at the last hash, but for the Dart, which is deeper. The nearest to a new ground is Roscoff's eastern track, 269 m from the Pierre Blanche.
- No scenario's start in the region lost water, nor any ship's place given in degrees. Places given in words or in minutes I did not read.
- Of 72 plans between eight ports and two places at the edges, 29 are refused in words, "crosses the land on the leg to ...". Of those that stand, none passes nearer a new ground than 346 m (the Taureau, on Morlaix's own track).

**A course shaped across one is told.** "Crosses the Pierre Blanche"; "crosses the land about" the Castle, Round Island, Nornour, Looe Island, the Île Vierge and Annet. The master says it and steers it all the same, as he always did.

## 4. THE EDDYSTONE AND THE LONGSHIPS

- Both are lights and not ground. A cutter went over each from four sides, 3 to 27 m from the mark, with no hail, and a course shaped across either is given without a word.
- Both are on the known list with the reason.
- **Truth 7-200 passes: the owner's tender comes home.** 7-1087b and c pass too. I found nothing left of the first attempt.

## 5. DARTMOUTH, THE CATTEWATER, MORLAIX

**Dartmouth.** The river is open: 8.3 m at the anchorage and 6.0 in the pool, where the last hash had 1.7 and dry ground.
- *A plan from the bay:* stands. A brig and a frigate each sailed it and anchored in the Range at two hours. There they lay "in port" till I stopped them at nine hours. The captain does not go up to the harbour; the trunk's brig did the same.
- *With the pilot's conn,* seven tries. In a breeze of 12 knots the brig twice and the frigate once took the ground, two on the bank beyond the berth and one at the entrance. In 6 knots a cutter anchored and lay clear for twelve hours. A brig and a frigate anchored, and each touched as she swung. A schooner did not get in.
- The deep water at the berth is about 200 m wide. On the trunk three of three took the ground, with less water. It is better, and still tight.
- *The world's traders:* two merchant brigs bound for Dartmouth arrived at the anchorage. **One of them sailed over Devon to do it,** from Prawle Point for an hour, over ground 130 m high. The trunk does the same.

**The Cattewater.** The mouth has 6.5 and 8.3 m, where it had 4.7. A cutter sailed in to the head of it twice with 7.1 m under her at the least. She stood on to the bank while she shortened sail to anchor. A brig and a frigate took the bank on the way: I put that to my steering.

**Morlaix.**
- The anchorage is open. Under the pilot a merchant brig anchored and lay twelve hours with 5.3 m under her. A lugger could not get back to her water to let go, and a frigate took the mud. On the trunk the lugger lay well and the other two did not.
- Two of the world's traders bound there arrived.
- No reading offers the town's quays as a berth, and `shape a course for the quays of Morlaix` is refused. The boat goes to the quay for the prices and comes back. Only the pilot's words mislead: S3.

## 6. THE PENFELD

OBSERVED with the game's own test of the keel at the mooring. A frigate floats on every heading at 1.34 m of tide, and at the year's low springs, 0.95 m. A 74 is aground on every heading at both, and floats at a neap's low water.
- `come to an anchor` is refused in the river to both, for want of water at low water (each had by then touched the bank under my steering). If a 74 lets go all the same, she is warned: "two fathoms and a half here at low water, and she draws 21 feet".
- At a single anchor both swing on to the banks, as the file says.
- One voice still says there is water for a ship of the line: S3.

## 7. THE PINNED DAYS AND PACKAGE 134's TWO PLACES

- **The six days, sailed on dee76b69, are the last hash's line for line:** gate 5b, the schooner, gate 5c's merchant and cruise, gate 6a, truth 78. The same digests I passed this morning. PASSED.
- **The two places of `test_captains`: the chart moved them, and nothing else.** I ran the one code over three charts:

| place | the trunk's chart | the last hash's | this one |
|---|---|---|---|
| by the isle of Sein | 48 01.3 N 4 46.6 W | 48 01.2 N 4 46.6 W | 48 01.7 N 4 46.7 W, 47 59.4 N 4 47.1 W |
| Morlaix from the Iroise | 48 22.4 N 4 51.6 W, 48 21.2 N 4 52.7 W | 48 22.3 N 4 51.6 W, 48 25.3 N 4 48.0 W | the same as the last hash |
| the new place off the Penmarks | 47 45.8 N 4 25.6 W | the same | the same |

  Portland and Cornwall do not move. PASSED.
- I did not sail the six on trial-2, whose digests you say are pending.

**Run on trial-2,** Linux, Python 3.13: `test_captains`, `test_chart_waters` and `test_ports` whole with `--slow`, and truth 7-200: **173 passed**.

## 8. WHAT WOULD SURPRISE THE OWNER, FOR THE GATE'S PAGE

1. **A ship left to her own captain and bound for Roscoff from the north-east is cast away on the Isle of Bas.** OBSERVED: twelve of twelve, a lugger, a schooner, a merchant brig and a cutter at three hours each, wind north-east 13 knots, on this chart **and on the trunk's**. Her plan goes round the island by the west and she strikes its north side. The gate's step 3 asks for this very approach. Bring her in by hand: round by the western entrance, or in by the eastern channel at a fit tide.
2. **From the west most arrive.** Ten of twelve anchored on each tree, and the merchant brig struck twice on each. **One case more is this chart's:** a lugger that anchored on the trunk stood on while her anchor was made ready, and struck at 48.7377 N 4.0119 W, a bank that dries 2.4 m since step 4 and had 2.7 m of water before. Let go early in Roscoff's road.
3. **A course shaped for the road from the north-east crosses the island's end or the bank, and the reply does not say "crosses the land".** The road's name hides it. Carried already.
4. **The master's words at the turn of the tide** and the pilots' boat bearing away unanswered are as the report has them.
5. **Out of Roscoff's road no captain's plan stands,** to any of seven ports: "crosses the land on the leg to 48 47.7 N 4 00.1 W". The report counts these among the refusals.
6. **Falmouth, Plymouth, Brest.** Frigates under their own captains anchored in the Sound and in the Bay of Brest at the same hours as the trunk's. For Falmouth, neither tree's had anchored in eight hours: she beat out to her first mark. Nothing in it is the chart's.
7. **At Dartmouth** a ship under her own captain stops in the Range.

## NOT CHECKED

- The chart's panel and the view as drawn. I read the panel's data alone.
- Béniguet's new ground by a keel. The Sept Îles from more than one side.
- The Roche Piguet and the Isle Verte by a keel at every state of the tide.
- `tests/test_heights.py`, `tests/test_chart_audit.py`, the credits, the tools, Windows, and the other trials of 7-923.
- The period sheets themselves, and so whether Bellin's Pierre Blanche is rightly placed.
- Gusts, other winds, night and thick weather at Bas.
