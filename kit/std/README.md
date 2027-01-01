# Standard cases 7 and 9: what is known, and the tools (26 December 2026, 12:55 UTC)

**Case 7 is mended: 6718ad4b2 on the chart session's harbours branch** (1 January 2027), with its report,
`docs/design/Report-StandardCase7.md`. The patch of 26 December, which was not sound, is taken away; what it taught is in the report.

## Case 9: the cutter of `dispatches-falmouth` under her captain

Twelve seeds, ninety minutes, left to him: 2, 4, 5, 8, 10 and 12 go ashore, on 0335b5bf and on aa505e83 alike. The cause, in `captains.py` and the merchant's `beating` book, nothing built:

1. `the offing` ("when the nearest land is under N miles then put her about") is always true in a harbour, and tacks her toward the western shore as soon as he takes up the book;
2. `land ahead` is answered by several rules at once: one puts her about, another shapes the course again, and the course cancels the tack (seed 2);
3. his line to the outer road crosses the Black Rock (seeds 5 and 10).

The lead's leave (26 December, 11:25): step 1, one answer to land ahead, and no `the offing` inside a port's water, above 431f7d58 on `claude/ships-scratch-told-whoever`; step 2, bound out of a port he uses the pilot's road, when that is sound.

## The tools

- `ports.sh TREE -4 OUT` sails every port's pilot out in two winds; `mk.py OLD NEW` sets two such runs side by side, and `cmpg.py OLD NEW` two of `grid.sh`'s.
- `one.py PORT fair|beam -4 [EVERY]`: one of those games told minute by minute.
- `plants10.py [NAME...]`: each of case 7's thirty-seven rules taken out by itself in a copy, and what its tests say.

- `play.sh TREE SCENARIO LINES OUT`: lines typed at the game's own console. `play2.py FILE.play --from TICK`: a kept case given line by line, her place, water and head noted.
- `pout.py in|out PLACE WIND HOUR HOW`: the pilot given the conn at Falmouth. HOW: -2 at anchor, -3 topsails set and weighed, -4 `get under way`, 0 weighed under bare poles, 20 the same and twenty minutes adrift. `grid.sh`, `gridin.sh` and `tab.py` run and count them. `TALK=1` says every minute.
- `allout.py N OF HOW`: every OF-th port from the N-th, the same.
- `sail.py`, `job.sh`, `c9trk.py`: case 9 by seeds, and one seed minute by minute.
