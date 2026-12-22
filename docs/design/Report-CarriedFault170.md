# Carried fault 170: the planner refuses passages the water allows (measured first; the guards built, the search after the gate)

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

## 5. The guards, built (the lead's ruling of 21 December, 23:02 UTC)

The lead ruled the two guards in before the gate and the search after it, in a hash of its own.

### The far ship

- **Told a passage across the land, she is refused** in the words of her making ("Hope's plan crosses the land on the leg to 50 19.48 N 3 28.33 W; give her a way by marks (via)"), and keeps the intent and the plan she had. It is asked before anything of hers is changed (`FarCaptain.refuses`).
- **However she comes by it, she does not sail it.** `FarCaptain._plan` reads the guard of her making. It is met when a set's goal is given her, when she weighs, or when her plan is laid afresh in the middle of a passage. Then, in this order:
  1. for the same passage, she sails by what is left of the plan she had, where that keeps off the land;
  2. at an anchor, she stays there;
  3. at sea, she stands off and on between two marks a league apart in the nearest open water, says once in her own log that she wants a mark to pass by, and **tries the passage again every hour from there**.
- *Why not lie to:* a far ship lying to drives a knot to leeward and never takes the ground, so in time she would drive over the land. Going to and fro she stays where there is water.

### The game's captain of the player's ship

- **What he does.** Every ten minutes he reads the next six miles of his course against the chart, from the account. Where it crosses the land he lays his plan afresh once, from where she is. If the land comes ahead again on the same leg, he says once: "Captain Bowen finds no way round the land, bound for Dartmouth: by the chart the course for 50 19.48 N 3 28.33 W crosses it close ahead. She stands off, and wants a course or a mark to pass by ('via <a headland or a position>')."
- **Then she keeps an offing.** Within six miles of the land she sails out to the nearest water with ten miles about her, water she can lay for before any she must beat to, and is brought to there. She does so again whenever the land comes within six miles.
- **He tries the passage again every hour from the offing**, and takes it where no leg crosses the land.
- **What that gives at Dartmouth:** he says it at 3 h 06 min, stands out, finds the way round the Start at 4 h 46 min, and she is in port, anchored in the Range, at 12 h 50 min. On the trunk she is ashore at 3 h 46 min.

**What I tried first and dropped, with the reasons:**
- **Heaving to alone.** She forereached north with the stream and took the ground off Plymouth nine hours later. *The captain under a free intent does just this* (`Captain._free`: hove to, and nothing after). It is the same danger, on the trunk today, and is not mended here.
- **Refusing at the plan instead of at the land.** It would have stopped ships that sail today: the shipped course from Falmouth to Funchal at its start, since its last leg, a thousand miles on, crosses Madeira; and a shipped merchantman bound for Brest.
- **Reading it inside a port's water.** Two shipped merchantmen in Plymouth Sound and Carrick Road, with land all round them, were stopped. Nothing is read within a port's outer road and a mile.
- **Standing off without trying again.** In the shipped blockade the Naiad, ordered from her station off Ushant to Torbay in the gale, would never have got there.
- **Reading it while she beats or claws off.** A ship beating does not stand along the line, and has her captain's rules of the lee shore. Read there, it moved the pinned trial of the gale with sea room (`tests/test_captain_trials.py`, 1,749 lines of log to 1,774) and laid her an 84-mile plan off Molène that she did not need. It is read on passage alone, and that trial stands at its pin.

**Larger than a few dozen lines:** some 330 in the code, a third of them words. So the small hash was named without them, as the lead's message provided, and they come as the next.

### Measured over the shipped runs

All 49 scenarios and all 17 regatta courses, six hours each or a course's limit, with every act of either guard recorded:
- **One act in the 66 runs: the Naiad's, in `data/scenarios/blockade.yaml`.** The other 65 have the same planner calls and the same plans as the measure of 18 December, run for run.
- At a world's making the business tries passages that cross the land and is refused them, as before. The draw is untouched, since the guard of a ship's making is the one it was.

**The run that moves, declared: `blockade.yaml`, from tick 11,400.** The Naiad, commanding the squadron off Brest, is ordered to Torbay as the gale comes on. Both trees are the same to that tick (48 24.7 N 5 02.7 W, two miles south-east of Ushant).

| Tick | The trunk | With the guard |
|---|---|---|
| 11,400 | plan by 48 31.0 N 5 01.8 W, a leg that crosses the ground by Ushant | no way found; stands for open water to the south-west |
| 14,400 | 48 31.6 N 5 01.1 W, past the isle | 48 24.9 N 4 56.0 W |
| 15,000 | | tried again: by 48 26.8 N 4 53.5 W and the Four |
| 21,600 (six hours) | 48 43.0 N 4 49.6 W | 48 37.8 N 4 47.1 W |
| 32,400 | 49 02.2 N 4 30.7 W | 48 57.3 N 4 29.2 W, five miles astern of the other |
| 37,920 / 37,800 | the gale over, recalled to the station | the same, two minutes sooner |
| 43,200 (twelve hours) | 49 20.4 N 4 22.8 W | 49 15.6 N 4 22.3 W |

*What is not good in it:* in that hour she beats among the rocks east of Ushant, a cable or two from the ground at the nearest. No open water lay where she could reach it without beating. A far ship does not take the ground, and she never crosses it.

**Carried to 48 hours, old beside new:**
- **The player's own ship is the same to the last line.** The Amazon's log is 2,349 lines with one digest on both trees at 48 hours (`5ae3d851847556ec`), and at every six hours between.
- **Where each ends at tick 172,800:** the Naiad 49 51.3 N 5 02.5 W on the trunk, 49 50.2 N 5 01.4 W with the guard, 1.3 miles apart, on the same business; the Nimble in her wake on both, 49 51.1 N 5 02.2 W and 49 49.8 N 5 01.1 W. The Hortense and the Amazon end where they did.
- **One pin moves, by two minutes:** truth 7-154 (`tests/test_known_truths.py`), "the goal restored at **37920**", is **37800**. The squadron is recalled when the wind where the Naiad is has gone down to 28 knots. Five miles farther south it is there two minutes sooner (measured at tick 37,800: 28.0 knots where the guard has her, 28.2 where the trunk has her). **The rest of that truth stands unmoved:** blown off at 11400; the night lights at 38640; the Hortense out at 43200; the Nimble 33 m from her station at the gale's end and 19 m at the day's (34 and 18 on the trunk; a cable allowed); the Amazon hove to through the gale and keeping her station after. *For the lead's reader to pass.*
- **The other days carried to 48 hours have no act of either guard, and so do not move:** `gate-4c-day`, `gate-5a-day`, `gate-5b-passage`, its thick and its schooner's, `merchant-passage`, `merchant-intent`, `naval-cruise`, `first-passage`, `bona`, `convoy` and `convoy-six`, each played by its own book.

### What is said, word for word

- The game's captain, in the ship's log: "Captain Bowen finds no way round the land, bound for Dartmouth: by the chart the course for 50 19.48 N 3 28.33 W crosses it close ahead. She stands off, and wants a course or a mark to pass by ('via <a headland or a position>')."
- The reasons with his orders, after it: "the land near: to stand off it"; "off the land, and no way found round it"; "no way found round the land"; "a way found round the land".
- To whoever tells a far ship: "Hope's plan crosses the land on the leg to 50 19.48 N 3 28.33 W; give her a way by marks (via)". These are the words of her making, unchanged.
- In a far ship's own log: "No way found round the land, bound for Dartmouth: the plan crosses the land on the leg to 50 19.48 N 3 28.33 W. She stands off and on and wants a mark to pass by." At an anchor: "She stays at her anchor and wants a mark to pass by."

### The truths (`tests/test_captains.py`, `test_fault_170_*`)

| Truth | On the trunk |
|---|---|
| A far ship told the passage is refused, keeps her own, and takes it by way of Start Point | fails: she takes it |
| A far captain who comes by such a plan stands off and on, says so once, and in a day is never within five miles of the land | fails |
| A plan laid afresh for the same passage: she sails by the rest of the plan she had | fails |
| The game's captain off the Bolt Head: never aground in six hours, the line said once, and then a way found from the offing that keeps off the land | fails: she takes the ground |

### Found on the way

- **St Malo's own track crosses the land on the chart**, both ways: "crosses the land on the leg to 48 41 N 2 05 W" out, and "48 40 N 2 04 W" in. It is the one port of the 127 whose tracks do (215 tracks read). By the guard of her making, no far ship can be made bound there or out of there. For the chart session.
- **The way tried again from the offing cures some of the seventeen by itself**, since a line that is foul from under the land is often plain from ten miles out. It is no substitute for the search: it finds a way only where one straight look from the offing serves.
