PASS WITH FINDINGS. The long passage's pin is passed: its reason is true, and the luff-up alone is what moves it; no other pin moves in any day or passage I sailed, though one shipped scenario, `prize-home`, meets such a tack too; there is no MUST of mine.

X-9 as named, 2373c057, on the tree that would be cut, 75367348, beside its base d9171797. This adds to `reader/VERDICT-x9-b93e4b04.md`, which stands: its three points, and the three mended tests. Python 3.11.18, Linux.

## In plain words

- The schooner's week to Lisbon is the same on both codes until she is put about off Cascais. X-9 brings her up to the wind first. She is about three seconds later, a cable further on, and every small thing after it falls a little otherwise.
- I switched that one thing off in X-9, and the old passage came back whole, all three groundings with it.
- Bringing her up first is what a seaman does. It cost her no ground to leeward. She runs on a cable and a half along her old course while she comes up, which matters only with land close ahead.
- Her captain runs her onto the rocks two hours and a quarter later, on both codes. X-9 did not put her there.

## MUST

None.

## SHOULD

**S1, from the first verdict, stands:** the check in truth 7-903 that can no longer fail.

**S2. Sail the long passage on Windows before the cut, or expect its Windows figure to be wrong.** `tests/test_trials_144.py`, `_grounded_by_system(linux=1, windows=1)`.
- The one grounding held for Windows was read before X-9. The same tack comes on that system too if its week is alike, and what follows it is chance (INFERRED).
- The comment says that it has not been sailed there since. The least mend is one reading on Windows.

## MAY

**M5. A ship luffed up first runs on ahead before she turns.** The schooner went 216 m along her old course where she had gone 91. With land close ahead that is a cable and more. No order says so, and a captain with land ahead gives the same `put her about`. OBSERVED once, here. I ask no mend: before X-9 a ship put about from a quarter missed stays there altogether.

## (a) The pin: PASSED

`("long-passage", "rules")`, her groundings on Linux: 3, now 1. Still exact, as before, with her miles to go in the same band and "not finished".

- **How I sailed it.** Both codes from Falmouth to 632,200 s: the same log, line for line (5,778 lines), and I took a save on each. Then both on to 652,000.
- **Where they part.** At 632,281 her captain's order 'the offing' gives `put her about`, the wind 103° off, five knots. At 632,282 the old log says "Ready about", and the new "Luff up and brace up: she is brought by the wind to go about." Her track parts in that same second.
- **Is it the luff-up and nothing else? Yes.** The join with only that reading of the wind switched off gives the old track and the old log, line for line, to 652,000.

| | Old | X-9 | X-9 without the luff-up |
|---|---|---|---|
| About on the new tack | 632,548 | 632,551 | 632,548 |
| Takes the ground | 640,585, 644,034, 649,836 | 640,564 | 640,585, 644,034, 649,836 |
| Then | off at 643,980 and 649,800, aground again | bilged and lost at 646,278 | as the old |

- **The reason given in the test is true,** each figure of it: three seconds, 21 seconds, five knots and a half in both, one fathom for two, the bilging.
- **She is the worse for it by chance.** Between the tack and the rock are 8,300 seconds and more tacks and a wear of the captain's. On both codes the lookout calls "Land close ahead ... She will be on it in three minutes", and the captain shapes a course along the shore.

## (b) Is it right at that moment? Yes

- **Is it what a seaman does?** Yes. A tack begins by the wind: she is luffed up and braced up, and then stayed. She keeps her way while she comes up, 4.4 knots at "Ready about" 72 seconds after the order. Before, the helm went down with her sails trimmed for a reach.
- **Does it cost her ground to leeward?** No. From where the order found her:

| As she is about | Old | X-9 |
|---|---|---|
| made good to windward | 51 m | 73 m |
| at most along her old course | 91 m | 216 m |
| to windward 24 minutes on | 929 m | 975 m |

- The land was a mile to windward and abeam, and came no nearer.
- **Other ships,** from the roads of my first verdict, 20 and 25 knots, the wind a few degrees abaft the beam, both codes round: the frigate loses 7 to 15 m more to leeward, the corvette 8 and 60, the brig 80 to 137 less, the merchant brig 31 and 75 less. No rule in it.
- **From a quarter** the old way missed stays in every road I sailed.

## (c) Does any other pinned day or passage meet it? One scenario does, and no pin of it moves

**Who gives such a tack.** The captains' rules never say `tack ship`. They say `put her about`:
- in the books of `data/captains/`: 'the offing', and in some 'land ahead' and 'land close ahead';
- in `freesail/world/captains.py`: danger ahead (line 3741), and the enemy through the wind's eye (5603).

It goes through off the wind only where her sheets or yards read as close hauled; else it is refused. So any ship under a rules captain near land may meet it, and I looked by sailing.

**What I sailed with every tack watched.**

| Sailed | Tacks by `put her about` or `tack ship` | With the wind abaft the beam |
|---|---|---|
| the long passage, under its rules captain | 6 | **1, this one** |
| the other thirteen situations of `test_trials_144.py`, under theirs, on both codes | 18 | none |
| on c3448fdb: the five captain's trials of `test_captain_trials.py`, and the gates' days and passages of `test_known_truths.py` | 3 | none |
| nineteen shipped scenarios, twelve hours each | 0 to 26 a scenario | none |
| `prize-home`, twelve hours | 1 | **1, the prize *Deux Frères*, at 26,700 s** |

- **`prize-home`** (added after my first push):
  - The prize's 'the offing' puts her about in Falmouth's approaches. She is luffed up first, and is about at 26,987.
  - With the luff-up switched off, the old run comes back whole, so it is the only cause.
  - **What becomes of her is carried fault 221, and it is not the same now.** Before, she goes down at 37,646 s ("A merchant brig has gone down"). With X-9 she takes the ground on mud at 31,364 s, and at the end of the twelve hours she is still there, aground, her pumps gaining on the leak. She takes the ground on both; I sailed one run of each, and no further.
  - The Amazon's own log is the same until 27,000, and she anchors at the same second, 28,423.
  - So the figures and the words of carried fault 221, that she is cast away in every play, want reading again on the final tree.
  - **No pin moves.** The one test that sails it that far, truth 7-623 of `test_known_truths.py`, meets the tack and passes; it asserts the recruits' numbers and no tick of hers. `test_prize_scenarios.py` passes, and runs only its first minutes.
- **The other thirteen situations, old beside new:** ten give the same digest. Three gain X-9's one line for a ship going astern, and every other line is the same: `errand`, `gale-sea-room` and `lee-shore`. No pin of theirs holds a count of lines or a digest, so **no other pin of that file moves,** though these three were not declared.

## Tests on 75367348

With `--slow`: `test_captain_trials.py`, `test_driver.py` and `test_replies_placed.py`, 132 passed; truth 7-623 and `test_prize_scenarios.py`, 6 passed. None failed or was skipped.

## Not checked

- Windows. The first reader's must (107c3c44), beyond its words on the days above.
- The long passage beyond 652,000 s, and its test itself, which sails the week twice.
- Pinned runs in other files than those named: I did not run the whole slow tier with the tacks watched.
- The far ships' tacks.
