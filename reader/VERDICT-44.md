# Verdict 44: the sweeps' successor, at 84c51b0cc: NOT YET, for two musts

On the delta from d2733a6c5. My own must there is closed. "The join" is this hash with the trunk b4d6e8c2a and Falmouth's way in (9e21b90df, which is in neither); "the trunk" here is b4d6e8c2a with that same way in. OBSERVED means I ran it and saw it; INFERRED means read from the code.

## The musts

**1. "Come to an anchor" does not stop the sweeps.** OBSERVED. The work rounds her to and waits for her way to come off, or for seven minutes; her sweeps pull her all the while.
- A captain's xebec on the last legs into Falmouth, wind N 2.5 knots, on the join: told at 62 minutes to anchor at Carrick Road, she is pulled on into three fathoms, where the anchor is belayed; told again, and turned about by her captain six times, and ashore at 157 minutes, two and a half miles up the river. On the trunk she lies safe in the outer road.
- With the men made to lie on the sweeps as she rounds to, and the captain wanting them no more once the anchor is ordered (`mend-anchor-rough.diff`), she lets go at 71 minutes in four fathoms and lies there.
- It was so on d2733a6c5 too, and I did not find it then. It is for a player's order as well: in open water she runs on up to half a mile before she lets go.

**2. A fifteenth place.** `captains.py`, `_leg_serves` and `_entry_stop_for` (with `_conn_for`, which asks the first) judge a leg of the way in by the wind, six points, and do not ask `steered_anywhere`. OBSERVED on the join: the brig, wind N 2.5 knots, her pilot aboard at 31 minutes and never given the conn, her captain put her on the Black Rock at 64. With the two made to ask, the pilot has the conn at 52 minutes and takes her clear of it. On the trunk she lies safe in the outer road.
I read the rest of the code for others and found none that steers her. Left by the wind, and harmless or rightly so: the rule of the road's "on which tack", and how sails are trimmed.

**Correction to my early word.** I gave the brig with the wind E as a case of the first must. She is not a clean one: with her sweeps laid in at once she still drifts into too little water and goes ashore at 112 minutes for 110, and the trunk loses her too, on the Black Rock. And the "3 to 5 minutes" without sweeps were ships with hardly any way on; with the rough mend she still takes 6 to 12 in most, and runs on a third of a mile at most for a half.

## What was asked

- **My own must on d2733a6c5: closed.** OBSERVED. Eight captains anchored off Falmouth, brig and xebec, in 0.5 and 2.5 knots, four winds: the sweeps laid in within two minutes each time. The twelve that anchored farther in, on the join, had them in too.
- **The line in `physics/oars.py`: no equation.** READ: one field, `told`, what her deck has been told of where she lies. Nothing else in the file is changed by the delta.
- **The Manacles, by my own play: closed.** OBSERVED. The brig at 50.03 N 5.05 W at two in the morning, sail set and bare, five airs to 2.9 knots, three headings, `sweep her` and `steer 150` in four orders and spacings: 120 runs, every one steady on 150 within the hour, none aground.
- **Captains in a calm near land.** OBSERVED.
  - *Off the headlands* (the Manacles, the Lizard, the Dodman, the Eddystone, Rame Head, the Start; eight hours; 0.5 to 2.5 knots): 49 games with sweeps, none aground. Without them, 38 games, 7 aground. The sweeps save ships here.
  - *On the last legs into Falmouth* (1 and 2.5 knots): 4 of 16 aground with them, 6 of 16 without. Not worse over all; but the two with the wind N are the musts above, and the trunk loses neither.
  - I set those captains on the last legs myself; I have not seen one get there from sea in the fourteen hours I gave him.

## Edges, a line each

- "By the captain … laying the sweeps in", the 1,500 metres and the *Naval Chronicle*'s year: my shoulds of verdict 40, done.
- Conned by the pilot, a ship that is rounding to for her anchor is still given his courses, one a minute, against the anchor's own helm. OBSERVED; the trunk's, by the code.
- `put her about` at her sweeps turns her to the course a tack would have ended on, and that can be the land again: the xebec above was put about six times in an hour and a half.

**What ran:** `tests/test_sweeps.py` whole with the slow ones on the named hash, 132 passed. Not the pinned days. The scripts are in `reader/sweeps-44/`.
