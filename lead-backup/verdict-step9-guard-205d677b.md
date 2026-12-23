PASS WITH FINDINGS: no must. The must and shoulds of my second verdict are mended, and all eight pins pass. One should of words, and an older fault found behind it that is not this commit's.

Read: 816ae5c6, and the eight pins of de1dac19, on 205d677b. 22 December 2026, Linux, Python 3.11. My probes are in `r2/` beside this file.

# MUST

None.

# SHOULD

**1. One kind of second is still off the list: a ship given up by the game inside it** (`freesail/core/fault.py:76`, `OF_THE_BROKEN_SECOND`). OBSERVED, in the encounter at the turn of a minute, with another ship's body marked lost as a foundering marks it (I marked it by hand; the tick then gave her up by its own road, `freesail/world/crews.py:708`).
- **No station held aboard her:** the held save's `hull_logs` lacks her. It loads as it should; only a check of her log is lost.
- **A station held aboard her:** the held save's `hulls` lacks her whole block, with her captain's replies and journal. That save does not load as the second before. Her captain is not at his station, and the replay parts from the play at the first thing he did. The loader says so in words.
- So the sentence in `fault.py` that a stopped game's save "loads, and runs, as the game of the second before" is not so in that second.
- Why a should and not a must: it is rare; the cause is older than the guard (below); and the report says plainly that a kind of second nobody has tried could differ in one thing more.
- Least mend: `hulls` and `hull_logs` on the list with a line, and the sentence made to except it. The true mend is the next one's.

**2. For the carried list, not this commit's: a save made after such a ship is gone cannot be replayed.** OBSERVED on the chart's own tree too (10058c32), which has no guard. Her stations' replies leave the save with her (`World._hull_blocks`). With the checkpoint the save loads right. Without it, or on another build, the replay is another game from the first thing her captain did, and the loader says so. It wants a model at a station of a ship that sinks or is otherwise done with.

# MAY

1. `stop()` while a tick takes longer than two seconds, then `start()`, leaves two clock threads on one game (OBSERVED with a tick made slow). It was so before this commit, and I found nothing in the game that starts a server's clock again after stopping it (READ).
2. The clock's thread re-raises the exit after saying it. A plant that swallows it there is seen by no test, and does no harm that I can see.

# YOUR SEVEN, IN ORDER

**1. The must.** Mended.
- The three names are there with a line each (READ), and each is seen to differ by the new test.
- The untrue sentence is put right in `fault.py`, in section 18 of the report and in the tuning notes (READ).
- Broken again by me (OBSERVED): 136 seconds that had something new in them, over six scenarios of 100 minutes at most (the leak, the prize taken home, the squadron, the convoy, the great guns, the captive), with an officer and a watcher seated; and world orders given inside the second (the eye moved, a person made, a ship made, a mark, a letter). Nothing off the list. What I then found by looking for a ship that goes is SHOULD 1.

**2. An exit in the clock's thread.** Mended. OBSERVED by my own scene:
- The exit is said at once: one line on the page, one on the window, the file, and the state says held. `hold`, the speed, the easing, `state`, `save x` and a page opened after it all show the fault.
- `replace_world`, then `go`: the new game runs. It has its thread before `go` is given.
- **Two threads, or a dead one named alive?** I ran twelve rounds of an exit, half in a tick and half between two, with `go`, `go` and `hold` hammered from three threads round it and a new game taken up in the middle. No game was left silent. There was one clock thread at the end of each round, and it was the one named.
- After a stopped World, `go` is refused and no thread is made.
- Six plants caught: a thread at every `go`; the ended mark never cleared; none at a new game; none at all; the exit not said; one made for a stopped World.

**3. The sun.** Mended. OBSERVED: my still sun is caught (1 sun in 30 frames), and so are a sun that moves in one of the loop's frames in three (11 in 30) and the loop gone. The sound view passes.

**4. The shapes of key.** Mended. OBSERVED with made-up strings: the door's own header printed as a dictionary is taken out now. The kinds no door knows still stay in the file, and `Harness.md` says so.

**5. The may.** So. OBSERVED: with the file not to be written, a made-up key is not in what goes to the error stream. The plant that leaves it unscrubbed is caught.

**6. The eight pins: all eight passed.** OBSERVED. I sailed all eight on the joined tree, and each came to its new pin. Then I took the colours' lines out of each joined day and worked the digest of the rest: each time it is the chart's own pin exactly.

| Day | Old (chart's / step 9's) | New | Colours' lines | Set beside the chart's own day, sailed |
|---|---|---|---|---|
| the cruiser in the gale | 8083965e / eee052c5 | 979460a9 | 57582 | yes |
| the merchant and the privateer | 19b89421 / b19cdf22 | b271c7aa | 57820 | yes |
| gate 5b's passage | 76a5c595 / 462777cb | 7b442c5d | 58061 | yes |
| the schooner's passage | f94c8d0c / d0a0c74f | 2afa27d0 | 58060 | yes |
| the naval cruise | 77f9249d / feb705e6 | a206011e | 50841, 79272, 137217, 165827 | yes |
| the merchant passage | 97224d7b / 4ff72681 | 40348b76 | 54259, 82722 | by the digest |
| the schooner on an intent | 944a9289 / c67b8d96 | d34689af | 54277, 82776 | by the digest |
| the fake captain's passage | 927502dd / 3765b77f | 69f73c69 | 54259, 82722 | by the digest |

- For the first five, record by record: nothing of the chart's day is gone or changed, and only these lines are added. Each ends at the same place to the last figure.
- The builder's reason is true for each of the eight.
- The other four of the twelve have no new pin. I did not sail them.

**7. Any other pin.** None. OBSERVED: I compared every named constant of every test file that either side changed, over the two parents and the merge. The eight digests and four line counts (757, 2,194, 3,157, 2,104) are the only pins that are neither parent's, and each has old beside new above it. No constant that both sides moved was taken from one side in silence. 816ae5c6 touches no digest. The one test it asks more of, the exit said at once and not at the next word, has old beside new in the tuning notes.

**Plants in the guard this time:** nine, eight caught; the ninth is MAY 2. **Runs, on a clean copy with `--slow`:** the guard's file and the frame's, 91 passed.

# NOT CHECKED

- The four pinned days whose pin did not move at the merge, and the whole suite.
- d2a45f83, b220cbe9 and the chart's data: others'.
- A true foundering, sailed: I marked her body lost by hand.
- The console after an exit by my own hand: by the builder's test alone, which is caught when the mend is taken out.
- The director's own world orders given by a model inside the second; a real door's model let go in it.
- Windows; Python 3.13.

Nothing was pushed or changed in the repository or in the tree given. My copies are removed.
