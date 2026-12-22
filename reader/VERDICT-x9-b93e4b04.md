PASS WITH FINDINGS. On what I was asked X-9 is sound: the save holds, every moved pin has X-9 as its cause, the tack is right for square-rigged ships, and the three mended tests hold but for one check gone idle; there is no MUST of mine.

X-9 is b93e4b04, with its three mended tests c4f2161d. Read on the join c3448fdb, beside worktrees of its base d9171797, of b93e4b04 and of 11b9f969; the three tests on the join 7eed9b15, whose game is the same. The first reader's must, on the line to a ship going astern, is that reader's, and I say nothing of it. Python 3.11.18, Linux.

## In plain words

- A game saved while the watch hauls a lateen ship's sheets in goes on exactly as play does. A game saved before X-9 loads and goes on under the new rules, and says so.
- The two pinned days each gain one line, and nothing else in them moves. The line is true, and the order it names does fill her.
- A square-rigged ship ordered to tack from close hauled does just what she did. From a reach she is now luffed up first. From a quarter she used to miss stays, and now she nearly always comes round.
- Every time a lateen ship refused a tack was told `wear ship`, the wear brought her round.

## MUST

None.

## SHOULD

**S1. One check in truth 7-903 can no longer fail.** `tests/test_replies_placed.py`, in `test_truth_7_903_a_save_from_before_with_its_stations_acts_is_replayed_by_them`: `assert [list(x) for x in lines(by_transcript)] != play["lines"]  # the fault, as it was`.
- It shows that the save, replayed by its stations' conversation, parts from the game: the reason it is replayed by their acts.
- X-9 adds two lines to every replay of that save, so this is now true however well it replays. The good road, by the acts, passes it too. OBSERVED.
- The fault is still there: with the declared lines taken out, that road still differs.
- Least mend: take them out there as well, `[[e.tick, e.kind, e.text] for e in as_the_trunk_logged(by_transcript, "pkg138-trunk-two-stations")] != play["lines"]`. I tried it, and it holds today.

## MAY

- **M1. The brig and the merchant brig, in 20 knots of gusts, can lose by the luff what they had before.** Gusts 0.3, seed 7, the wind just abaft the beam (94 and 93° off), `tack ship`.
  - Before, the brig tacked in 199 s and the merchant brig in 409. Now each misses stays and wears round, on the new tack at 375 and 573 s. On seed 1 both tack, before and now.
  - It is their own unsureness in that wind and not the luff's rule: on that seed both also miss from just before the beam, on both trees, where nothing has changed.
  - A second settling of the brig's road went the other way: missed before, worn round now.
  - The notes measured 15 knots alone. OBSERVED. The least mend is a line in `docs/dev/TuningNotes.md`.
- **M2. A ship that could tack from a beam reach takes longer about it.** The frigate, the corvette and the topsail schooner tacked there before too, and now take 21 to 136 s more. The brigs are anything from 60 s slower to 196 s faster. The builder's notes say so of 15 knots. It is true to the sea, and I ask nothing.
- **M3. On the lee shore's day the order named is not begun for twenty minutes.** The captain gives `box her off` at 55740. It waits behind the deep-sea lead ("'Box off' will follow 'heave the deep-sea lead'") and begins at 56934, she going astern meanwhile. She is boxed off at 57112. It is the same without X-9. OBSERVED. For the lead's book: a manoeuvre that recovers a ship going astern might belay the lead.
- **M4. A blank shows in the reference an agent reads.** `freesail/agents/tools.py:2483` prints a tack's refusal with its blanks unfilled: "... {speed} through the water{wear_serves}." `{speed}` showed so before, and the page says that words in braces are filled in by the game.

## 1. What a save holds: passed

- **What X-9 stores,** all in the hull's own `extra`, and all plain numbers, words, lists and true-or-false:
  - `hauled_for_helm`: whether it was said, each sheet as the watch last saw it, and the sheets other hands have put elsewhere;
  - `astern_s`: how long she has gone astern;
  - `told_astern`: that she has been told.
- One mark more, `for_the_helm`, is on the sheet's own work in hand, among its orders' figures.
- **On the register:** all three, in `freesail/core/extra_stores.py`, each with a world that plays it. The two worlds are new in `tools/checkpoint_names.py` (`lateens`, `astern`). No new class is stored, so the list of names a checkpoint may hold, `freesail/core/checkpoint_names.py`, rightly does not move. That list is of classes; it holds no name of the haul's because the haul needs none, and the six saves below read back from their checkpoints.
- The fault of `LateenChange` is older, and I say no more of it.
- **Saves I made on the join,** by the game's own save, each loaded by its checkpoint and by the replay, and sailed on 25 to 55 minutes beside the game never saved:

| Save | In hand when saved | Then |
|---|---|---|
| the King's xebec, 40 s after `full and by` off a reach | two sheets being hauled | `heave to` (refused her), `full and by`, `tack ship` |
| the trader, the same | none being hauled; the watch minding all three | the same |
| the tartane, the same | her jib's sheet being hauled | `heave to` (hove to), and the same |
| the polacre, the same | nothing: her helmsman goes by her topsail | the same |
| the tartane going astern, before the two minutes | the count, at 17 s | told, then `trim sails` |
| the xebec, her mizen sheet eased by order | that sheet on the list of others' | `trim sails` |

- **All six: the same log, place, head, way and store by all three roads.**
- **Saves made before X-9** (on d9171797), loaded on the join: the xebec and the tartane kept full and by, and the tartane going astern. Each loads from its checkpoint. Said: "The checkpoint was written by another build ... the game goes on from where it was saved, under this build's rules." Nothing is missed: the watch starts to haul in the next second, and the tartane is told at two minutes.

## 2. The pins: passed

### X-9's thirteen figures: each PASSED

Ten are asserted by the tests, and three stand in the tartane's docstring alone.

I took `d9171797` as old. For the cause I took one part of X-9 out of the join and sailed the test again.

| Test | Old | New | What brings the old back |
|---|---|---|---|
| `test_lateen_whole.py`, forereaching, told `full and by` | 64.8° off, 1.86 kn | 60.56°, 1.76 | the watch's haul taken out |
| the same file, hove to and the wind risen | 53.97°, 2.74 | 53.93°, 2.95 | the same |
| the same file, the wear given up, boxed off by night | 87.66°, 3.47 | 66.46°, 4.60 | the same |
| the same, by day | 90.13°, 3.97 | 70.22°, 5.13 | the same |
| `test_tartane.py`, her own tack in 22 kn: great yard, mizen yard | 0.73, 0.52 | 0.61, 0.51 | her trim for her own point taken out |
| the same, in its words: how she lies, her way, her tack's time | 83.4°, 7.07 kn, 685 s | 64.6°, 6.08, 677 | the same |

- With the haul out, the old `test_lateen_whole.py` cases pass whole on the join.
- The tartane's old figures had drifted before X-9: the base gives 71.7°, 6.79 kn, 680 s, 0.755 and 0.52. The docstring says so.
- The new tests are no weaker: the same bands, on the new figures.

### The join's three pins: PASSED

I sailed both days on Linux with X-9 and without it.

| Pin | Without X-9 | With it |
|---|---|---|
| `TRIAL_TRADE_STRANGER_LINES` and digest | 1,355, b271c7aa447c96a4 | 1,356, 71086bd222bea759 |
| `TRIAL_STATION_LEE_SHORE_LINES` | 1,593 | 1,594 |

- **No other line moves.** One line comes in on each day, none goes out, and the rest are the same tick, kind and word in the same order.
- **The line is true on both.**
  - The schooner, 725 s: astern since before 605 and still at 1.4 kn, on a course, only her fore topgallant going up. Boxed off by her captain from 841, she has way at 905 and 2.6 kn at 960.
  - The frigate, 55632 s: astern since 55511, still at half a knot, only the lead being hove. Boxed off at 57112, "she has way again" at 57120 (M3).

### The three mended tests (c4f2161d): PASSED, with S1

| Test | What it protected | Now |
|---|---|---|
| truth 7-903, the two stations' save | every line, tick and kind of the trunk's game, and its digest, by the acts' road; and the loader's words | **the same,** once two declared lines are out. The check on the other road is idle (S1) |
| truth 7-907, the save with no station | the digest, the count of 32 lines, and the loader's words | **the same,** once two declared lines are out |
| `test_driver.py`, the refused reef | the refusal, word for word | **more:** the new words, word for word, and the order named is given and done: the driver unbent, the smaller mizzen set |

- **Is taking the declared lines out a true holding? Yes.** I tried it on both saves by altering the log before the check. It fails if a declared line is gone, is said twice, comes a second later or has other words; if any other line slips in; and if a line of the trunk's is gone or reworded.
- **Does the replay part from the game as played?** By those two lines alone; every other line, its tick and the digest are the trunk's.
- **Is it said?**
  - Of these two saves the loader says that they were written by another build and are replayed under this one's rules, and that they were made before the log was marked, "so its replay cannot be checked against the game as it was played". That is true, and as before.
  - A save made on the base with its marks, replayed on the join: the line comes in at 703, and the loader says "Its replay parted from the game as it was played between ... tick 600, and ... tick 1200." So a parting by one line of words is said too.
  - The tests stamp a copy of each save as this build's own. For that copy alone the words "which give the log as it was played" are held with two lines more in the log. No player's save is so.

### The two Windows figures: read, and in order; not sailed

- `test_the_merchant_passage_casts_the_deep_sea_lead_at_the_iroises_mark`: Linux 90250 stands, and Windows gets a figure of its own, 90251. Before, both systems were held to 90250.
- `test_the_schooner_on_an_intent_alone_...`: six Windows figures, old beside new: in port 110400 to 110640; let go 110371 to 110603; the pilot waits 110040 to 110280; brought up 111302 to 111525; the boat 111420 to 111600; lines 2,130 to 2,125.
- No Linux figure is touched in that commit. The cause given is the chart's, not X-9's, and the figures move together, by three to four minutes.

## 3. The tack: passed

Four ships (the 36-gun frigate, the brig, the cutter, the topsail schooner), 12 and 20 kn, steady and in gusts, `tack ship` and `put her about`: 144 roads, 11b9f969 beside b93e4b04, her place, head, way, yards and sails compared each second for 15 minutes.

- **With the wind before the beam: 78 of 78 the same,** second for second. That is close hauled, full and by, and a point before the beam.
  - Five of them have one line more in the log, all where the tack was refused and she lay going astern: "Two minutes going astern ...". It is X-9's part 4, not the tack.
- **With the wind abeam or abaft: 42 of 66 the same.** All 42 are refused as they were: "She is not close-hauled; bring her by the wind before going about." The cutter always is.
- **The other 24 are luffed first:**

| | Before | Now |
|---|---|---|
| 14 | tacked | tacked, later by the time she takes to luff |
| 8 | missed stays, left on the old tack | tacked |
| 1 | missed stays | missed stays and wore round |
| 1 | tacked | missed stays and wore round (M1) |

- **From a quarter** (127 to 135° off) every one let through in these roads missed stays before, within 94 s. Now each comes round.
- **True to the sea:** yes. She is told "Luff up and brace up: she is brought by the wind to go about", is ready about in 56 to 85 s, and is then stayed. At "ready about" in 20 and 25 kn her head is 69 to 84° from the true wind, with 7 to 11 kn of way: before the beam, and not always close hauled yet.
- I sailed the frigate and the brig again in 20 and 25 kn, and the corvette and the merchant brig in 20, on seeds 1, 2, 3 and 7. With the wind before the beam, all the same second for second. From a quarter nine more missed before; eight now come round, and one still misses (the brig, 25 kn, seed 7).
- **Pinned days of square-rigged ships:** none I sailed meets it. I watched every tack of the pinned days as their tests ran: the eight of `test_captain_trials.py`, and the gates' days and passages of `test_known_truths.py`. In 21 tacks, three were ordered by the tack's own word, all with the wind before the beam. One had the wind abaft it (the frigate in thick weather, 52800 s), but it was put about for a course, where a square-rigged ship is read as she was. All those days pass.

### The refused tack's words (786660e1): passed

- Every one of the 26 files, ordered `tack ship` and `put her about` at 0, 1 and 1.9 kn ahead and 1 kn astern: 832 cases, 528 of them refused for want of way.
- **The twenty ships with no whole lateen: every word as before.**
- The six with one: the new ending in 64 cases, all with headway, and never at rest or astern.
- **Is it true?** Four lateen files in 3 to 12 kn, by the wind, on the beam and hove to: told `wear ship` 47 times, and it brought her round 47 times. Where the wear would be refused, it was not named.

## Tests on the join, with what I ran

With `--slow`. None failed and none was skipped.

| Run | Passed |
|---|---|
| on c3448fdb: `test_server.py`, `test_orders.py`, `test_in_world.py`, fast tier alone (2 slow tests of theirs left out) | 889 |
| on c3448fdb: `test_extra_stores.py` 15, `test_checkpoint.py` 21, `test_lateen_trim.py` 136, `test_tack_reading.py` 73, `test_tackle_orders.py` 46 | 291 |
| on c3448fdb: the pinned days, `test_captain_trials.py` 8 and 78 of `test_known_truths.py`, the names a checkpoint may hold (7-606) among them | 86 |
| on 7eed9b15: `test_driver.py` and `test_replies_placed.py`, whole | 124 |

## Not checked

- X-9's other parts, beyond what a save, a pin or a tack met of them.
- Windows, the browser, and the whole suite.
- The squadrons, a far ship's tack, and a tack given for a course.
- Other square rigs than those named, and winds over 25 knots.
- A save in a game of two crewed ships, and one taken in the middle of a lateen's change.
- Whether `box her off`, given at the two lines of the two trunk saves, fills her there.
