# Standard cases 7 and 9: what is known, and the tools (26 December 2026, 12:55 UTC)

**The mend of case 7 is NOT SOUND and is not to be merged:** `../patches/case7-pilot-out-NOT-SOUND.diff`, with `git apply`, over the trunk's code of 0335b5bf (documents since). It was tried for the play copy of 26 December and held back.

## Case 7: `let the pilot take her out`

**The cause.** Coming in, the pilot judges his legs, goes by the port's marks, waits at anchor for the stream, weighs and casts her. Going out he did none of it: the leg to his first mark was never judged ("open water": going out it is the channel); he stood straight for the outer road, at Falmouth over the Black Rock; a ship with no sail set and no way on her was given a course she could not steer; given her at anchor, he did nothing. The ports' `leave_on` is read by no code.

**What the patch does** (`freesail/world/dealings.py`): the way out by the road he uses coming in. At anchor, or adrift with no sail set, he weighs her from her anchor with her topsails set, when the stream serves; with no headway she is kept full and by, on the helm's own care, till she has it; a mark is passed when she is nearer the next and the way to that is open; the boat he asked for goes home when he is given her again. Falmouth has a track `out:`, read by the pilot alone. Its test: `tests/test_standard_case_7.py`.

**What it gives at Falmouth** (a frigate, five winds, flood and ebb, eight ways of giving her to him; before its last two changes): 43 out, 19 waiting at anchor, 16 aground, of 78; the trunk 23, 8 and 25 of 79, and 20 given at anchor where nothing happens. The way in is the trunk's.

**Why it is not sound:**

1. Three ships of 76 at a third of the ports are newly ashore: **Portsmouth** (wind fair and on the beam) and **Hyères** (fair). Brest is cured in one. Not traced. BEGIN HERE.
2. One of the test's three whole games fails: the ship weighed under bare poles and given him adrift. He anchors her north-east of the Black Rock, weighs at the end of the flood, counts the eastern mark as reached at two cables (`PILOT_CONN_MARK_M`), and steers for the outer road across the rock.

**Tried and dropped, so as not to try them again:** the mark in `in:` (with an easterly wind the way in is worse); the side of a rock chosen by which she lies (it turns about as she closes, and three ships struck); the Road's mark in the channel's middle (no difference to this); full and by for every course near the wind, inward too (she came to her anchor nearer the rock).

**Still to do:** every port old beside new (`allout.py`); `tests/test_ports.py`, the captains' and the known truths; the report.

**True to the tide, and left:** the twelve hours aground of player B's game: 5.12 m when she struck, 5.11 at the next high water. The master's "she will float as it makes", said at the top of a spring, is not.

## Case 9: the cutter of `dispatches-falmouth` under her captain

Twelve seeds, ninety minutes, left to him: 2, 4, 5, 8, 10 and 12 go ashore, on 0335b5bf and on aa505e83 alike. The cause, in `captains.py` and the merchant's `beating` book, nothing built:

1. `the offing` ("when the nearest land is under N miles then put her about") is always true in a harbour, and tacks her toward the western shore as soon as he takes up the book;
2. `land ahead` is answered by several rules at once: one puts her about, another shapes the course again, and the course cancels the tack (seed 2);
3. his line to the outer road crosses the Black Rock (seeds 5 and 10).

The lead's leave (26 December, 11:25): step 1, one answer to land ahead, and no `the offing` inside a port's water, above 431f7d58 on `claude/ships-scratch-told-whoever`; step 2, bound out of a port he uses the pilot's road, when that is sound.

## The tools

- `play.sh TREE SCENARIO LINES OUT`: lines typed at the game's own console. `play2.py FILE.play --from TICK`: a kept case given line by line, her place, water and head noted.
- `pout.py in|out PLACE WIND HOUR HOW`: the pilot given the conn at Falmouth. HOW: -2 at anchor, -3 topsails set and weighed, -4 `get under way`, 0 weighed under bare poles, 20 the same and twenty minutes adrift. `grid.sh`, `gridin.sh` and `tab.py` run and count them. `TALK=1` says every minute.
- `allout.py N OF HOW`: every OF-th port from the N-th, the same.
- `sail.py`, `job.sh`, `c9trk.py`: case 9 by seeds, and one seed minute by minute.
