# A reading of the guard: beb32bf4a, with 7ec5efadc and c4dd333e4

*Player-reader B, 26 December 2026, 12:41 to 13:20 UTC. Linux, Python 3.13. Read: the delta b99d9011..beb32bf4a, the report at 76cf60fb8, the merge 7ec5efadc and c4dd333e4.*

## Verdict: NOT YET, for four red tests and no fault in the guard's rule

I found nothing in the rule itself that is a must. Four slow tests fail. All four mends are to the tests and the record.

| Test | Fails on | The cause |
|---|---|---|
| `test_captain_trials`: the merchant in thick weather (`trial-trade-thick`) | beb32bf4a and c4dd333e4 | one line's words, tick 4800 |
| `test_captain_trials`: the merchant and the privateer (`trial-trade-stranger`) | beb32bf4a and c4dd333e4 | two lines' words, ticks 11,940 and 58,740 |
| `test_known_truths`: the schooner on an intent alone (merchant-intent) | beb32bf4a (not run on the tip) | four lines' words |
| `test_road_too_deep`: at the anchorage itself, `ground-under-her-in-time` | c4dd333e4 only | the chart session's merge moved La Palma's road 440 m |

**The first three are one cause.** Commit beb32bf4 (147) says "filling away (no cast in a quarter of an hour)" where the log said "(the cast had)". The new words are true: in the days I looked into, the lead was still in hand. Every other line of the three days is the same on 756c2529 and beb32bf4a, and on 756c2529 the stranger's and the intent's days are b99d9011's own.

| Day | Pinned | On beb32bf4a |
|---|---|---|
| `trial-trade-thick` | 878db368ce836756 | 24f2ca189ff9ec80 |
| `trial-trade-stranger` | 71086bd222bea759 | 49cc304cece25063 |
| merchant-intent, 36 hours | 22afe7363d153f4c | 2de05da6dbaf380e |

The mend: the three digests with the reason beside each, and the report's section 7 and TuningNotes, which say that one trial moved and that every other line is the same. Any other pinned day with a rules captain wants the same look; I ran only `test_captain_trials.py` whole and the five "own constants" of the known truths.

**The fourth.** On the tip the road lies 440 m from where the scene was laid, so he comes on ground with the shore ahead and heaves to first. The ship is safe: one order, none refused, an anchor holding two hours later. But the case "he anchors without lying to when there is room" is no longer tried there. The scene wants laying again from the road's new place (`_from_la_palma` has the old one written in), and not the assertion loosened. The report's La Palma tables were sailed on the old mark.

## 1. The three strait tests

What each protected is kept, save what the lead's own condition gave up.

- **One refusal allowed, by night at Tarifa and Gibraltar: a true reason.** He goes by chart and lead now, and may be out at the edge of the deep. At Tarifa he is refused at 82 fathoms, where the limit is 80, and anchors a minute later. "None refused" is still asked by day at Gibraltar and in both La Palma cases.
- **Half a mile to a mile and a half, Tarifa: true, but it holds little.** He anchors 1.06 miles off, over the first ground after he counts the road reached. A mile and a half is that same reach, so only an anchor let go before it would fail.
- **Two heave-tos to one, Gibraltar by day: a true reason.** He lies to once, fills away once, and finds ground on the next stand.

Planted by me on beb32bf4a, each in the whole file with its slow tests:

| Breakage | Caught by |
|---|---|
| He never lies to a second time | come up with the anchorage |
| His glass ten times as long | Gibraltar by day |
| His chart read 15 fathoms too shoal (a needless refusal) | Gibraltar by night; what the forecastle tells him |
| Refused short of the road, he heaves to | Ceuta, the brig, and nothing else |
| He forgets what the forecastle told him | the fog; what the forecastle tells him |
| 147: his cast is not called off before he fills away | 147's first test |

Edge: at Tarifa `heave to <= len(refused)` was right before 756c2529. He stands on now, so it can ask for none.

## 2. The pin that moves

Line by line on b99d9011 and beb32bf4a. The state "at anchor" and its books at 12,900, "in port" at 12,960, and the four lines at 12,660, 12,661 and 12,762 are the guard's, as section 7 says. **One more line differs and is in no table: tick 4800, above.** It is 147's, not the guard's or 413's. None is 413's.

## 3. What he knows

**The condition is met.** The refusal's depth is read out of the line's own words, to the half fathom; I tried the reader on every half fathom from ten to four hundred, and it fails only below thirteen, where the words are not figures and no ship but a boat is refused. The last cast is the same figure `the depth` gives a player, with the lead's own error in it, at the place by account. The chart is at the account, the tide the master's. The hailed land is the lookout's bearing and estimate. I found no read of the true depth or place in the new code.

## 4. What a seated model is told

Changed in one way, and truer: one who stands by for a sounding is woken when a heave-to drops the cast, with the line that says so. It would have waited till eight bells.

## 5. Saves

Made on the trunk (7c6b3c17), opened on beb32bf4a by the checkpoint and by replay; all four open, say which build wrote them, and go on.
- **A schooner off Orotava, "at anchor" as she sails, refused in the deep.** On the trunk she has no anchor down two hours later. By the checkpoint he orders her anchor with ground under her 34 minutes on, and it holds her by the fortieth. By replay she is off the road still at the end of two and a half hours, not falsely at anchor.
- **The thick day at 12,600, the order given and the anchor not yet down.** Anchored and in port by both roads.

A third, made on beb32bf4a just after a refusal: gone on with, by checkpoint and by replay, one digest at the end.

## 6. The four breakages, and c4dd333e4

They are not on beb32bf4a. I planted two there (he does not sound; an old cast outranks the refusal) and all 22 tests passed. On c4dd333e4 I planted all four: **each of the four new tests is green on the code and red with its own breakage.**

## 7. The merge 7ec5efadc

- **The manifest:** as its builder says. Beside the two sides joined, only `built` and one source's `status` differ, and `build_hash`. I worked that hash out again from the tree: a0d5364463b7f760, as written.
- **The other files:** it is not so that each is one side or the other. Eight are both sides joined: `ceuta.yaml`, `tarifa.yaml`, `strait.yaml`, `conftest.py`, `test_captains.py`, `test_ports.py`, `test_known_truths.py` and `TuningNotes.md`. Seven are git's own merge to the letter; `TuningNotes.md` had a conflict and keeps both sections whole. No change of either side is lost.

## Edges, one line each

- 147: the mark that a cast is his own stays after the cast is over, so a deep-sea cast that another orders later, still waiting for hands, is called off as his (tried); the test's second half does not see it, for the mark is spent there already.

## Not done

The tip's chart and port tests (cut off by my time limit), the merchant-intent day on the tip, the other known truths, the 98 trials with models, Windows, and any play.
