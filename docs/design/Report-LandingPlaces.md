# Report: where a boat lands at each port (carried fault 585, the chart session's half)

*The chart session, 1 January 2027. Data: `landing:` in the 127 files of `data/ports/`. Code: the field's reader in `freesail/world/ports.py` (`Port.landing`). Tools: `tools/landing_places.py`, `tools/water_ways.py`. Tests: `tests/test_landing_places.py`, truth 7-1204 and four more. Nothing in the game reads the field yet: the order `pull for the quay` is package 151's, on the trunk already, and it reads `shore:`.*

## What was wrong

`shore:` in a port's file is the town. Package 151 had a launch pull for it from each port's anchorage: 28 of 127 reached it, and 90 took the ground short of it, the middle one 769 m off. 116 of the marks stand on dry land, 16 m up the hill in the middle case, and at 25 ports there is land on the line and water again beyond.

## What was done

A new field beside `shore:`, which is not moved:

```yaml
landing:                         # tools/landing_places.py
  lat_deg: 28.95602
  lon_deg: -13.54247
  by: [[28.96107, -13.53568]]
  words: "the nearest the boat comes to the town's mark, 2.7 cables from it: a pull of 0.6 miles in 2 legs"
```

Of all the places a boat can be pulled to from the anchorage, with a metre of water at the datum all the way, and ground that no tide covers within a cable, it is **the nearest to the town.** Where a straight line from the anchorage reaches it, that is the pull (78 ports). Where the harbour bends, `by:` gives the turnings in their order, each leg
straight and with 0.8 m all along it by the chart's own reader. Where the sand dries out farther than a cable everywhere, it is as near as the water comes, and the words say so (Cagliari, Calais, Dunkirk, La Goletta, Paimboeuf).

**What package 151's builder named:** Arrecife, two legs round the reef, 0.6 miles; Djidjelli, three legs round its reef, 1.1; Genoa 0.2 miles, straight, and 3.7 cables from the town's mark, for the chart's harbour is shut by the modern mole; Palma half a cable from its mark; Oristano, whose anchorage lies 14.7 km from the town, 6.5 miles in two legs, and two miles short of it.

**Far from their towns, as the ground is:** Rochefort 9.8 miles and Morlaix 6.2 (their roads are at the river's mouth, and the river above has less than a metre at the datum); Oran, La Rochelle, Oporto, Oristano and St Helier two miles.

## What the truth holds

**7-1204: every port has a landing a boat can reach.** From the anchorage by the file's own turnings: 0.8 m at the datum all along, no charted rock with less within forty metres, and dry ground at the highest tide within a cable of the place (sixty metres more allowed for the grid's step), or within a mile where the words say the sand dries. Four plants, each caught: no landing at a
port; the town's mark given for the landing; the turnings left out; a landing out at sea.

To be run again, `python tools/landing_places.py --write`, when a port's anchorage, its town's mark, the ground between them or the tide's level there moves. **Three are coming:** Falmouth's anchorage moves with standard case 7's bundle; the ten harbours where the chart itself is wrong; and the gauges with no mean level of their own, whose tide stands metres too high over Sardinia,
Naples and the Strait, so that low ground which is dry there reads as covered.

## A saved game

**The saves read every field a port has,** and the first hash of this (00d2a807) did not admit the new class to a checkpoint: every game saved on it with a port in it was refused its checkpoint and opened by its journal. The lead found it by three tests that I had not run. `Landing` is on the list now (`freesail/core/checkpoint_names.py`).

| A game lying in Falmouth, its launch ordered out, saved by | opened by | How | The game fifteen minutes on |
|---|---|---|---|
| this build | this build | its checkpoint, and its journal | the same, to the line |
| this build | the trunk before it | its journal: "Its checkpoint was not used: ... it holds a thing of a kind a checkpoint may not hold, 'Landing'" | the same, to the line |
| the trunk before it | this build | its checkpoint, every port's landing None | the same, to the line |

Two tests hold the first and the third: a game saved in port opens by both roads with its landings and goes on the same; and the kept saves of older builds open with none.

## The figures that are judgement

A metre of water for a launch that draws two feet and a half; 0.8 m on a leg between the grid's places; a grid of twenty metres; sixty metres kept off foul ground where there is the room.

## What ran, and what did not

Python 3.11, on this commit's own files. **Passed:** `tests/test_landing_places.py` (5); `tests/test_checkpoint.py`, `test_older_checkpoints.py` and `test_checkpoint_rulings.py` whole, slow ones in, with truth 7-606 in every world of it and the captain's run that is replayed to its digest (136 together); the fifteen guards. **On the first hash, and nothing since touches them:** `tests/test_range_audit.py` (45); the chart's full audit (2); `tests/test_ports.py` by `-k refused` (4). Four plants were tried in the truth's own process, each alone.

**Not run:** the whole suite. No day of the game was sailed for its own sake: nothing in the game reads the field but its loader and the saves.
