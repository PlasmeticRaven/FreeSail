# VERDICT-61: bc00a4fb (`claude/pkg-148-outside-door`): a station made ahead, 577 joined with 595

**PASS on bc00a4fb8ada4f23063414791653d072fa43aaf1. Both musts of VERDICT-54 are mended, and its edge.** Read 1 January 2027, Python 3.11.18, Linux. Consent and the door's side are the other reader's.

## 1. The two musts, and the edge (TRIED)

| Game of VERDICT-54 | ca4c137f, by the transcript | This hash |
|---|---|---|
| the player's seat, stood down, then a model at it (the officer's, the master's, the lookout's) | the save will not open | agrees |
| the owner in a boat, then a model captain | parts at the boat | agrees |
| her seats given up, she asleep beyond the range, another station filled | her own log parts | agrees |

The first two were opened as a player opens them too, by the journal with no checkpoint beside it: they open, and agree.

## 2. The rest, each by the transcript, the acts and the checkpoint (TRIED)
- **Twelve more of VERDICT-54's games,** with the seats' own among them: all agree, so 577 has come through the join whole. With the three above, fifteen games, forty-five readings.
- **New ones,** by the transcript and the acts: a model at a station, gone, the player at it, and another model after (officer, master, lookout); the owner in a boat, a captain, gone, and another captain; the player's seat, the boat, and then an officer, a captain and a master, one after another. All agree, the other ships' logs with them.

## 3. The list made again (READ)
One question, `agents.agent.there`, with `holds_now` beside it, is now asked at twenty places and more in sixteen files. I made the search again. What is left asks `started`, or the released station of the save itself, or reads a harness in hand, but for two, and I find no road to either:
- `world/ships.py:1341`, whether anybody holds a station in a ship whose voyage is over: in play she would be gone, and nobody could have come to her after.
- `world/reports.py:1074`, who gives orders by the captain's leave: a station not yet come has been given none.

## 4. Tests
`test_stations_made_ahead.py`, `test_seats_made_ahead.py`, `test_boat_hull.py`, `test_ship_changed.py`, slow ones in: 57 passed in 352.95s (0:05:52). The new file plays both musts and the edge by all three roads.

**Not checked:** a prize with a seated captain, older saves, consent, the whole suite.

Probes: `reader/probes/p58/` (`ahead.py` again, `ahead2.py` new).
