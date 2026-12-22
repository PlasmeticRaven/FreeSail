# Carried fault 170: the planner refuses passages the water allows (measured first, nothing built)

Asked by the lead on 21 December, 21:46 to 21:59 UTC, of package 134's builder. Everything here is on the trunk's code and chart, on Python 3.11, by `Planner.legs_for` and `ships.land_crossing`. The scripts are outside the repository.

## In brief

- The seventeen refusals are reproduced, leg for leg. **All seventeen are passages the water allows, and none is shut in.** A way exists for each with three miles of offing between the two ends, most of them within a few miles of the straight line.
- **It is not only a refusal.** The game's own captain, bound for Dartmouth from the west, put her ashore by the Bolt Head. A far ship sailed over the land by the Bolt Tail for some two hours and nothing was said.
- **It is not only the Western Channel.** Refused, of twelve starts at sea to the region's ports: channel-east 14 per cent, the Strait 30, northern Biscay 47.
- **A mend of about a hundred lines finds a way for all seventeen**, tried in scratch. It would act only where today's plan crosses the land.

## 1. The seventeen, sorted

Miles are nautical. "Way" is the shortest over a one-mile grid of water ten metres deep and more, three miles off the land except near the two ends.

| Port | Start (N, W) | Why no way is found | Straight | Way |
|---|---|---|---|---|
| Falmouth | 50.4 5.6 | A: Cornwall; Godrevy Island named twice | 37 | 49 |
| Plymouth | 50.4 5.6 | A: Cornwall; St Agnes Head twice | 51 | 86 |
| Brest | 50.4 5.6 | A: Cornwall; Godrevy Island twice | 131 | 137 |
| Roscoff | 50.4 5.6 | A: Cornwall; Godrevy Island twice | 115 | 121 |
| Morlaix | 50.4 5.6 | A: Cornwall; Godrevy Island twice | 119 | 124 |
| Dartmouth | 50.4 5.6 | A: Cornwall; St Agnes Head twice | 82 | 124 |
| Dartmouth | 49.8 5.3 | A: the Bolt Tail twice | 77 | 78 |
| Dartmouth | 50.0 4.6 | A: the Bolt Tail twice | 48 | 46 |
| Dartmouth | 49.9 6.0 | A: Mullion Island twice | 101 | 104 |
| Roscoff | 49.6 3.6 | A: the Isle of Bas twice | 54 | 52 |
| Roscoff | 48.0 5.6 | A: the Black Rocks twice | 76 | 80 |
| Morlaix | 48.6 6.0 | A: the Lavandière twice | 84 | 82 |
| Roscoff | 48.15 4.9 | B: the leg to the first mark | 49 | 70 |
| Morlaix | 48.15 4.9 | B: the leg to the first mark | 54 | 80 |
| St Mary's | 48.15 4.9 | B: the leg to the first mark, on the far side of Ushant | 116 | 116 |
| Dartmouth | 48.15 4.9 | B: the leg from the first mark to the second | 142 | 154 |
| Morlaix | 48.0 5.6 | C: to and fro off Béniguet (carried fault 168), and B | 82 | 89 |

A way a mile or two shorter than the straight line is the grid's own slack at its two ends (up to three cells).

- **A, twelve of them: the same headland twice.** The search gives the headland nearest to where the line meets the land an offing, and tries again from there. If the next line meets the land nearest to the same headland, it gives up. It never tries the next headland along.
- **B, four: a leg nobody tries.** The search tries the line from each mark to the goal and never the line out to the mark. Its own description says "the two halves tried again", and only the second half is.
- **C, one: the to and fro of carried fault 168.** Its mend lays each mark once. The plan is refused still, by B.
- **Truly shut in: none.**

**Dartmouth from the west.** The line from the Lizard's latitude to 50 19.48 N 3 28.33 W crosses the land between the Bolt Tail and the Start. The search lays one mark, three miles off the Bolt Tail (50 11.9 N 3 55.0 W). From there the line meets the land at 50 13.4 N 3 49.8 W, and the headland nearest to that is the Bolt Tail again, not the Start some eight miles on. So it stops. One mark three miles off the Start, 50 12 N 3 34 W, clears the whole passage: 80 miles where the straight line is 77.

## 2. What a ship so refused does in play

One sailed or ordered case each, the wind west at 12 knots.

| Road | What happens |
|---|---|
| A far ship made by the director, "bound for Dartmouth" | **Refused in words:** "Hope's plan crosses the land on the leg to 50 19.48 N 3 28.33 W; give her a way by marks (via)". Honest. |
| A far ship already at sea, told `intent bound for Dartmouth` | **Accepted, and she sails over the land.** She crossed the Bolt Tail's ground in the fourteenth and fifteenth hours, 38 and 48 m above the datum by the chart, and came out the other side. Nothing was said and no warning was set. `FarCaptain._plan` has no guard. |
| The player's ship under the game's captain | **Ashore.** From 50 07 N 4 06 W her captain rounded the Bolt Tail's mark and shaped for Dartmouth's: "the line crosses the land about the Bolt Head". She was put about twice with the land a mile to leeward and the same course shaped again each time, and she struck at five and a half knots, 3 h 46 min after the order. |
| The player's own order, `shape a course for Dartmouth` | A straight course is shaped, and the line says "the line crosses the land about the Bolt Tail". Honest; the choice is the player's. |
| A station's order on a far ship, the same words | **Refused in words**, with the advice to give the way by marks. "Via Start Point" is then taken and is clear. |

The business of the sea leaves out any route the guard refuses (`business.py`), so traders are never drawn on these passages. A mend would open them, which is the risk in section 4.

## 3. Other regions

Twelve starts at sea drawn by one seed, five miles off the land and more, to every port of the region with water on its chart.

| Region | Ports | Plans | Refused | Where |
|---|---|---|---|---|
| channel-west (the seventeen) | 7 | 84 | 17 (20%) | as above |
| channel-east | 8 | 96 | 13 (14%) | Dover 5, the Downs 5, Le Havre, Poole and Portsmouth 1 each |
| the Strait | 7 | 84 | 25 (30%) | Malaga 8, Cadiz 4, Algeciras, Ceuta, Gibraltar and Tangier 3 each, Tarifa 1 |
| biscay-north | 3 | 36 | 17 (47%) | Le Palais 11, Lorient 4, Paimboeuf 2 |

The starts are few and drawn at random, so read these as "one in seven to one in two" and not closer.

## 4. The mend I would build, and its size

**Tried in scratch, three kinds, on the seventeen:**

| | Found |
|---|---|
| Both halves tried again, and the next headland where the nearest has been used | 3 of 17 |
| The shortest way over the headlands' own offing marks | 7 of 17, up to 6 s each on this machine |
| **The shortest way over a one-mile grid of open water, drawn tight into marks** | **17 of 17, one to three marks each, 0.4 s at most** |

The third, on a hundred refused lines drawn from each of the four regions, found a way for 396 of 400. Six of those still cross the land at an end and would be refused as now. Of the 55 refusals in section 3 it found 54.

**The shape of it:**
- It is asked **only where today's search ends in a plan that crosses the land**. A passage that is sailed today is laid by today's code, mark for mark.
- The grid keeps three miles off the land where it can and one where it must, in ten metres and more. The way is then drawn into the fewest marks whose legs keep nine tenths of a mile off, and is read by the land's guard before it is given.
- **Size:** about a hundred lines in `captains.py`, no new data, and tests at the seventeen.

**With it, one line of a guard:** `FarCaptain._plan` reads the guard, and a far ship whose plan crosses the land keeps her last plan or lies to, and says so. It is worth having whether or not the search is mended, since a goal truly shut in will always exist.

**The risks:**
- **The business's draw.** Routes now left out would be let in, so a long day with the business in it could draw other ships. That moves pins. It must be measured old beside new over every pinned day before a hash is named. This is the reason not to slip it into a small hash.
- **The time a plan takes.** A tenth to four tenths of a second here at the first asking, up to five seconds for the worst of the four hundred; the grid's cells are kept once read. The business asks for many plans at a world's making, and that has not been timed.
- The one-mile grid cannot see a passage narrower than itself. Ports are still entered by their own tracks, as now.

**My advice for milestone 8a's gate:**
- **Before it:** the far ship's guard. A ship sailing over Devon is the plainest thing a player could see, and the guard is small.
- **The search:** also before it if the pins allow. Dover and the Downs, Gibraltar, Malaga and Dartmouth are places the owner will send a ship, and the game's captain goes ashore on the way to one of them.
