NOT YET for carried fault 571's successor, 8db63530efcd89fd8eaf618df579b3eccad6e79e: one must, a ship lost that the trunk sails out.

The officer's reader, by play, 1 January 2027, beside 70578cb81 (the trunk's commit it stands on; "the trunk" below). Linux, Python 3.11. Early word sent at 15:02 UTC.

## THE MUST

**A course shaped that is refused her takes away the wear she is to have, and she goes ashore with no course at all.**

Falmouth, Carrick Road, 14 June 1805, ten in the morning, wind N, twelve knots, the frigate. `get under way`; four minutes after the anchor is aweigh, `steer SE by S`; half a minute on, `shape a course for Ushant`.

| | |
|---|---|
| both trees say | SE by S: "she is worn round for it. 'Wear ship' will follow 'get under way'". The course shaped, S: "there is no room to wear ... she is kept full and by on the starboard tack to claw off" |
| the trunk | the wear comes in its turn; she lies SE by S and stands out at 4.5 knots |
| here | "Belayed the wear for SE by S (146°), not begun: **she is to steer S (176°)**." She is to steer no such thing: by the wind on the starboard tack, ashore at 13 minutes, nothing more said |

Forty-eight such games there (wind N and 20 degrees east of it, first SE by S, SSE or S by E, then Ushant or Plymouth, at two times and two gaps): **18 are ashore here that the trunk keeps afloat**; 3 the other way, all for Plymouth. In Plymouth Sound the same, wind NNE, `steer S`, `shape a course for Ushant`: the trunk sails out, here the frigate is ashore at nine and a half minutes and the merchant brig at eight.

**Why.** `navigation.give_judged_course` lets go and belays for the later course whatever the judgement was. Where it was "no room to wear" she has not been given the later course, nor is it held.

**Least mend, tried in a copy** (`last-course-78/mend-tried.diff`, ten lines): where there is no room to wear, belay nothing and let go nothing held. None of the 48 is then ashore that the trunk keeps afloat, and Ushant from the Sound goes out again. `test_queued_wear.py` passes with it, 64. A chase and a station go by the same function; I did not play those.

## WHAT WAS ASKED

**1. The musts on 5adc0782d.** None of my verdicts was on that hash. I played those of VERDICT-35 on `claude/reader-chart-2bii` and the one you had ruled. **All are closed:** in irons after NW, NE (both tacks, 45 s and two minutes); a course dead before the wind; a wear by name, the schooner and the lugger; a held course under a shape, points, full and by, a heave-to and `lie a-try`, and a waiting wear under those and an anchor.

**2. Does the last order ever lose, and nothing said?** By `steer`, a shape, points, a tack or a wear by name: no, but for the must. **By two doors yes, as on the trunk:** `wear short round` or `boxhaul`, and then a `steer`: "Helm ordered: steer S", and she ends by the wind on ENE. See the first should.

**3. Does anything held take her ashore, or into a ship, where the trunk would not?** I found none. The must is the other way about: a thing let go. In 180 games by lot (road and sea, six kinds of ship, 6 to 20 knots, two to five orders by more doors than before) 53 are ashore here and 52 on the trunk; the one more steers the last course he gave, W by N into the land, which the trunk had lost. Not on the last course: 25 on the trunk, 10 here, and every one of the ten is wrong on the trunk too. Into a ship: no game of mine had a second ship near.

**4. The three left of the seven: right to leave, no must.** The same on the trunk to the knot. The log says "Missed stays". She is where NE, 45 degrees from the wind, has put her: aback before the second order came.

**5. The fifth, the error that stopped the game: gone by every road I found.** A waiting wear and then `lie a-try`, `scud`, `heave to`, `moor`, `come to an anchor`, `get under way`, `furl all sail`, the colours struck; a shape and a steer given lying to; a wear by name and then a heave-to. No error there, nor in the 180.

## SHOULDS

- A course given while `wear short round` or `boxhaul` waits or is in hand is taken and lost without a word: hold it as for a wear by name.
- `moor` under way is refused four minutes later ("no anchor is down"), but has belayed the wear at once: ashore in Carrick Road at 13 minutes, where the trunk sails out.
- A tack that misses leaves the earlier course steered: a word that the later one is given up.
- The trunk's own, to number: `shape a course for Ushant` alone, as she weighs in Carrick Road, is refused for want of room to wear at three of the four times I gave it, and she is ashore in 10 to 17 minutes with no second word.

## WHAT RAN

`before.py` (15 scenes), `then_shape.py` (48), `lots.py` (180) and `sound.py` (18), each on both trees; `shape.py` (16) on both; `doors.py` (25, nine of them on the trunk). The copy with the mend: the 48, the 18, and `tests/test_queued_wear.py`, 64 passed. Saves (`saved.py`, `crossing.py`): a course held till she is round, till she is boxed off, and behind a wear by name, each opens by checkpoint and by its acts to the same ship twenty minutes on; two trunk saves, in mid-tack and with two wears waiting, open here by checkpoint and go on.

## NOT CHECKED

The pins and the first action (the chart's reader's); the suite, and the test files on the named hash itself; Falmouth's hundred and the 254; a chase, a station or a rules captain giving the later course; two ships near each other; a standing order's points while a course is held; plants.

The scripts are in `reader/last-course-78/`.
