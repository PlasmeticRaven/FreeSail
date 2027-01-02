An early word on THE TRUNK, and not on package 154's tip alone: an ordinary order stops the game's clock for good.

Python 3.11.18. On the trunk at 230e2167a, and the same on 1fb053c18 and cd5a44b8a. At 587809b65, before package 154's sight across land came in, the same order runs.

> `ship: a merchant brig "X" of Britain at 50 0 N 5 5.4 W, bound for Falmouth, intent: bound for Falmouth`

our frigate a mile off. The next second: `ZeroDivisionError`, and then "The clock is stopped, by a fault in the game and nothing you did ... and the game cannot go on from it."

**The cause:** `freesail/world/sight.py`, `_hidden`:

    d = t * miles or 1e-6
    if over < 0.0:
        best, far = math.sqrt(-DROP * over), end * miles
        if best > d:
            d = best if best < far else far      # far is 0.0 where `end` is 0.0

An eye that stands exactly on a line of the coarse cells (one every 1.6 minutes of latitude and of longitude, so at 50 0 N) and looks to the west or the south, or along it, leaves the first cell at `end` = 0.0. Where that cell holds land lower than the eye, it divides by nothing. A ship under way comes on one by no chance (none in 20,000 places taken at random); a place typed in whole minutes may.

**How far it reaches:** it is narrow. Of eight places I typed about Falmouth one stopped the clock; asked of the rule itself, 108 of 59,625 lines drawn from places typed to the tenth of a minute, most of them on the parallel of 50 0 N. But the game is lost by it: the save that the message offers opens, and stops again in the same second.

**To close it:** `d = max(far, 1e-6)` there, or pass over a cell that the line leaves where it enters, with a test from 50 0 N.
