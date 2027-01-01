# VERDICT-60: 2acc26a0 (`claude/pkg-154-sight-across-land`, carried fault 612): the weather's centre goes with a ship

**PASS on 2acc26a0aa0c0f9b3c46e5332544b7094d126896. No must.** One fault met on the way is older and the trunk's: an observed game that stops with an error (section 4). Read 1 January 2027, Python 3.11.18, Linux, beside 188c69f78 and the trunk at 3b8de5d7b.

## 1. My own two probes (TRIED)

| A ship 1,100 km off followed two minutes, and let go | At the follow's end | An hour | More |
|---|---|---|---|
| A player's own frigate: the trunk | 346, 26 kn | 336, 30 | 319, 31 |
| 188c69f78 | 252, 24 | 254, 27 | 263, 24 |
| **this hash** | **346, 26** | **336, 30** | **319, 31** |
| The near ship of an observed world, nobody followed | 334, 27 | 329, 28 | 317, 30 |
| **the same, the far one followed, this hash** | **334, 27** | **329, 28** | **317, 30** |

All four systems stand in each of this hash's rows.

## 2. A player who takes command of another ship (TRIED): his new ship's weather
He takes up a merchant brig at Falmouth and leaves the frigate at her anchor. With his brig set 1,100 km off, the centre goes with her, and a place has its own sky: two of the three systems about Falmouth, far behind her, are dropped as they are for any ship that sails so far. The frigate followed from there, and his own again, moves nothing. (On the trunk he kept Falmouth's weather out there, which was fault 574.)

## 3. An observed world (TRIED)
- **The nearest ship gone,** the centre goes to the one left, 1,160 km off. The four systems are then dropped within the hour, which is right of the rule and leaves her a calm until the next are drawn: that is carried fault 615's ground, not this.
- **Saved while a far ship is followed:** opened by checkpoint and by journal, the same systems, centre, wind and log, then and half an hour on.
- **A player's game saved the same way,** near ship and far, opened by both roads, his own ship followed again and half an hour played: the same log to the line, the same systems.

## 4. OLDER, AND THE TRUNK'S: an observed game opened from its checkpoint stops (TRIED on both)
An observed world; `follow` any ship, near or far; save; open it by its checkpoint; `follow nobody`. At the next minute: `AttributeError: 'NoneType' object has no attribute 'in_sight'` (`lookout.py:508`), and the game stops. Played on without a save, or opened by its journal, it runs. The eye's chart is left out of the checkpoint and is not put back where the eye is not the hull followed at the save. A player's game is not touched: I tried it. It wants a number of its own.

## 5. Tests
Those of `test_pinned_sky.py` on following, looking and observers: 10 passed. The two new ones hold every system and the winds beside a world where nobody was followed.

**Not checked:** the pinned days, the figures of fault 615, the whole suite.

Probes: `reader/probes/p59/` (`follow.py`, `pf.py` again; `command.py`, `more2.py`, `saveplayer.py`, `chart.py` new).
