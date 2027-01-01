# VERDICT-56: 63a381e1 (`claude/ships-night-answers`, carried fault 559): the answers by night, the successor of b13e3e5e

**PASS on 63a381e1f42c54a56dfd9e78c69bf10840d08679. No must; one should.** Read 1 January 2027, Python 3.11.18, Linux, beside the trunk at be0302cb0. It joins the trunk at 3b8de5d7b clean.

## 1. What I asked on b13e3e5e, each again by my own scenes (TRIED)
- **The must, by day:** my own game (a brig signals, the frigate answers, a signal of ours after), saved on the trunk at be0302cb0, replays here to our log and hers, to the line. The work is logged "The signal is up: the answering pendant."
- **A stranger is told a light and no more:** the French cutter at 1.6 and 2.5 miles has "A light shows abeam to starboard, bearing ESE: one light." She is told of no answer. At 3.5 miles she sees nothing. The friend at 1.9 miles still has "The light answers the signal: one light."
- **The warning is true:** a signal of guns alone from a dark ship says she "will not see it". At 1.9 miles nothing of it reaches her; with the stern lantern up she reads it, and the warning is not given.
- **The sentence on the naming:** the code is as it was. Beyond a mile, nobody is told who answered, lantern or none.

| Our signal by night, hers the answer | Trunk | Hash |
|---|---|---|
| 0.9 mile, both dark | "The brig-sloop of war hoists the answering pendant." | "... answers the signal: one light." |
| 1.5 and 1.9 miles, both dark | nothing | "The light answers the signal: one light." |
| 1.9 miles, both lit | "The sail hoists the answering pendant." | the same as above |
| 3.3 miles | nothing | nothing |
| 1.9 miles by day | "The brig hoists the answering pendant." | the same as the trunk |

## 2. The light in the picture (TRIED, in a browser)
The tender's scenario begun at 23:30, the cutter two cables off, seen from the frigate's deck: dark before, one warm light at her masthead while the answer is up, with its path on the water, and gone a quarter of an hour after. No pendant, and no error on the page.

## 3. A night saved on the trunk, signal and answer in it (TRIED)
- **By its checkpoint:** the same log, ours and hers; the load says it goes on under this build's rules, and the next answer is by a light.
- **By its journal alone:** it parts at the answer and only there ("hoists the answering pendant", "answers the signal: one light"). The load says so: it parted between 23:33 and 23:40, and "is another game's from the same beginning".

## 4. THE SHOULD (TRIED on both): a stranger's light takes a friend's place in `answer the signal`
A friend signals by night and we read it. Before we answer, a stranger with another nation's book shows an answering light to somebody else. Then `answer the signal`:
- **Trunk:** "(to the signal read, the fleet is to tack together)".
- **Hash:** "(to a signal not of our book)". The order answers the stranger's light, and the friend's signal is not put down as answered.

`_answer` takes the last thing in the locker's log that was read or seen, and the stranger's light is now kept there as a signal seen. The new test's words say there is nothing in it to answer; there is. It needs a second nation's pair within three miles in those few minutes, so I hold it for no must. The cure is for that light not to be counted among the signals to be answered.

## 5. The pinned days
None moves: no pinned figure is changed in the hash, and the three Linux shards are green by the builder's reading of their logs. I did not sail them.

## 6. The tests (READ, and run)
- **The one line changed,** "1.9 miles, no lantern" now read, protects what it did: that a dark ship's signal is not read beyond a mile is held by the test of guns alone.
- **My plant that stayed green on b13e3e5e** (the answer's light not given to the picture) has its own test now.
- **Run here,** the seven files of signals and flags, slow ones in: 220 passed.

**Not checked:** the pinned days; fog by night, where the answer is still the pendant; the whole suite.

Probes: `reader/probes/p60/` (with `p54/`).
