**PASS** on the tests the chart session's depth sweep changed, by tree 03b5c405 over e4c975a3. No catch is given up, and no test is skipped or marked as expected to fail. One should, a sentence in the report.

My tree is theirs: the three patches of `claude/charts-kit` at 123fa36f, applied in order with `git am`, give 03b5c405290fe9cf3cc85cce298db38765f858f7. Python 3.11.18. No agent program was started. All tried unless marked read.

## Each changed test

"Old test, new marks" is the test as it was on e4c975a3, run with the sweep's data.

| Test | What changed | Old test, new marks | Protects what it did? |
|---|---|---|---|
| 7-1123, a brig swings clear | Collo and San Sebastian come off the exact list; Morlaix and Santa Cruz de Tenerife keep their places, with new reasons | fails: "take it off" | Yes, and two ports more |
| **7-1126**, new | the water of the mark's own figure | none | New: below |
| Every port's note of the bottom | Le Palais's three on the exact list; one line more on the holding | fails | Yes, but for the three places ruled not given: below |
| Biscay north's depths | Le Palais's place; the least depth 8 fathoms, where it was half of that | passes | Yes, and asks more |
| Portugal's depths | Lagos's place | passes | Yes, the same figure |
| The Channel east's depths | Guernsey's place | passes | Yes, the same figures |
| 7-278, the tide at Dunkirk | the place | passes | Yes |
| 7-300 and 7-304, Naples | the place | passes | Yes |
| 7-512, the two passages | the last place of each | passes | Yes: no land on a leg, the length |
| 7-514, the road of Tunis | the place | passes | Yes: depth, both bearings, six hours at anchor |
| 7-297, Agincourt Sound | the comment alone | the same test | Yes: below |
| `test_islands.py` | `ANGRA_ROAD` | passes | Nothing reads that name, before or now. The test of Angra's depth takes its place from the chart, and passes |

**Forced or not:** three changes are forced, the two lists and the note. The places copied from marks are not: the old ones still pass. They are moved to stand where the mark stands, and every assertion is kept or tightened, so nothing is lost by it.

## The ones asked for by name

**Le Palais.** The anchor holds there just as before. A frigate let go at the new mark, on the old data (note "sand and mud") and on the new (no note), the factor 0.9 on both:

| Wind | with the note | without |
|---|---|---|
| west, 30 knots, 4 hours | brought up, moved 15 m | the same |
| west, 45 knots, 4 hours | never brought up, driven 35,593 m | the same |
| the same gale, at the old mark | never brought up, 34,930 m | the same |

The list is exact, so a note given to Le Palais later must take it off, and any other port that loses its note still fails.

**7-297 and 7-309.** They are right to stay. I asked 7-297's questions at the new mark: there is no land to the north within the 4.5 km it looks, and 111 places with a fleet's water, where the truth asks 120. The frigate lies six hours in the north-wester there too, on weed. So the new mark is a good berth and no fleet's road. 7-309 asks of the water's level and has its place written in it; no line of it is changed.

**7-1126.**
- **On e4c975a3 without the sweep's data it fails,** and names the 28 ports by name, each with its figure and water.
- **The whole of a port's change put back** (mark and figure): caught at all 28, by the test's own sum.
- **The mark alone put back,** the new figure left: caught at 26. By the test itself I tried four: Naples and Ivica fail, Girgenti and San Fiorenzo pass.

## SHOULD

**S1. The report says that a truth holds the marks, and at two it does not.** At Girgenti (5.4 fathoms for 7) and San Fiorenzo (6.9 for 8) the figure came down with the move, so the old mark is no longer short by a quarter, and neither 7-1126 nor 7-1123 sees it put back.
- **Least mend:** one sentence to that effect where the report says "A truth holds it: 7-1126".

## What I ran

On 03b5c405, one worker, under a time and a memory limit, the slow tests with them:
- `test_tackle_orders.py`, `test_islands.py` and `test_chart.py` whole: 139 passed
- `test_ports.py` whole: 70 passed
- of `test_known_truths.py`, 7-278, 7-297, 7-299, 7-300, 7-304, 7-309, 7-512 and 7-514: 8 passed

None failed.

## What I did not check

- The rest of `test_known_truths.py`, the whole suite, and Windows.
- The marks, figures and sources, and the captains sent in (the chart's reader's).
- The two entries off the audit's list, which are no test's under `tests/`.
