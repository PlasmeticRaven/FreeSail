# Carried fault 170: the planner refuses passages the water allows (measured first; the guards built, the search after the gate)

Asked by the lead on 21 December, 21:46 to 21:59 UTC, of package 134's builder. Everything here is on the trunk's code and chart, on Python 3.11, by `Planner.legs_for` and `ships.land_crossing`. The scripts are outside the repository.

## In brief

- The seventeen refusals are reproduced, leg for leg. **All seventeen are passages the water allows, and none is shut in.** A way exists for each with three miles of offing between the two ends, most of them within a few miles of the straight line.
- **It is not only a refusal.** The game's own captain, bound for Dartmouth from the west, put her ashore by the Bolt Head. A far ship sailed over the land by the Bolt Tail for some two hours and nothing was said.
- **It is not only the Western Channel.** Refused, of twelve starts at sea to the region's ports: channel-east 14 per cent, the Strait 30, northern Biscay 47.
- **A mend of about a hundred lines finds a way for all seventeen**, tried in scratch. It would act only where today's plan crosses the land.

## Where the guards act, and where they do not

They keep a ship from **sailing a passage across the land**. They are no general watch against running aground, in port or out of it.

| | Watched for | Not watched for |
|---|---|---|
| **The player's own ship, sailed by the game's captain** (with orders or without) | The land ahead on her course, within six miles, once every ten minutes. It works at sea and on passage only. | Rocks and shoals on the chart that are not land. Anything while she is beating to windward, clawing off, or steering for the pilot. **Anything inside a port's own waters**, from its anchorage to a mile beyond its outer road. |
| **Ships far off** | A passage laid across the land: she is given a way round it, or stands off and asks for one. | How far her tacks and the tide carry her to either side of her course (carried fault 198). The depth of water. Within ten miles of her port with no other way in, she still crosses a corner of the land, as today. |

**So the player's cutter is not saved in Falmouth harbour.** In "The dispatches", with no orders given, she beats out of the harbour. She is in the port's waters and beating, and no guard looks. Her first course also crosses the Black Rock, as her own log says (carried fault 287, not mended here).

**Eleven games of it, old beside new.** "The dispatches", no orders given, fourteen hours, no sea running. "Old" is the trunk (a945f8c2); "new" is the guards on the cure of carried fault 282.

| Seed | The player's cutter, old | New | Others aground, old | New |
|---|---|---|---|---|
| 1 | safe | the same | none | none |
| 2 | ashore after 20 minutes, 50 09.6 N 5 01.6 W | the same | none | none |
| 3 | safe | the same | Providence, Fortitude, Nancy, Polly | the same four; Nancy at 11.6 hours, not 12.3 |
| 4 | ashore after 25 minutes, 50 10.1 N 5 02.7 W | the same | none | none |
| 5 | safe | the same | none | none |
| 6 | safe | the same | Betsey | the same |
| 7 | safe | the same | none | none |
| 8 | ashore after 34 minutes, 50 10.0 N 5 02.8 W | the same | none | none |
| 9 | safe | the same | Betsey | the same |
| 11 | safe | the same | Good Intent | **none** |
| 42 | safe | the same | Bayonnaise | the same |

- **The guards save her at none of the three, and strand her at none of the eight.** Her place at every hour is the same in all eleven, old and new.
- **All three are on the harbour's own shore,** in the first of her tacks out, and not on the Black Rock.
- **The two differences are not the guards' work.** No guard acted in any of the eleven. On the old tree the Nancy (seed 3) was woken 8 miles from where she thought she was, and the Good Intent (seed 11) 25, both running home to Plymouth. That is carried fault 282, and its cure is what changes them.
- **The other ships that go ashore are not the guards' either.** The Providence, the Fortitude, the Polly and the two Betseys are Plymouth fishing smacks. They take the ground in the Sound itself, the port's own water. The Bayonnaise, whose station is off the Lizard, goes ashore four cables from Rame Head.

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

- **Told a passage across the land, she is refused** in the words of her making ("Hope's plan crosses the land on the leg to 50 19.48 N 3 28.33 W; give her a way by marks: say 'via' and a headland or a position"), and keeps the intent and the plan she had. It is asked before anything of hers is changed (`FarCaptain.refuses`).
- **However she comes by it, she does not sail it.** `FarCaptain._plan` reads the guard of her making. It is met when a set's goal is given her, when she weighs, or when her plan is laid afresh in the middle of a passage. Then, in this order:
  1. for the same passage, she sails by what is left of the plan she had, where that keeps off the land;
  2. where she lies in a port's water (no farther out than its outer road and a mile), she goes out by that port's own track to sea, as a ship that sails from it does. She is not refused for want of it either. *This was added at the push check:* a brig half a mile without Falmouth's outer road, told she was bound for Brest, was refused, because the straight way crosses the isles of Ushant. Six tests of the prize court and of the prize money begin so (four in `tests/test_prize_court.py`, truths 7-362 and 7-363). None of the 105 starts of the bench below lies in a port's water, so its figures stand;
  3. where the land in her way is close to her, her first leg is laid again round it by **an offing she can have where she is**: two fifths of the water she has, where that is less than the league her captain gives a headland and no less than the pilots' quarter of a mile. Such a mark is passed when she comes within that offing, and not beaten back for;
  4. at an anchor, she stays there;
  5. at sea, she stands off (below), says once in her own log that she wants a mark to pass by, and **tries the passage again every hour from there**, except while she is hove to for weather or off after a stranger.

### What "stands off" steers by (the lead's question of 22 December, 02:56 UTC)

*Does standing off take a ship away from the danger, on every region's lee shores?* As first built (bdeb6488, withdrawn), **it did not**. She made for the nearest open water, and beat to it where she could not lay it. The line to the water was read against the land, and her boards do not go along the line. In the Iroise with the wind west she came within 0.05 of a mile of the rocks. What she steers by now (`Planner.open_water`, `Planner.stands_off`):

1. **The wind:** only a place she can lay without beating, 75 degrees and more off it.
2. **The nearest land:** the line to it comes no nearer the land than four fifths of what she is now, or six miles, whichever is less. It crosses no charted danger by a cable, and has ten metres of water, or four fifths of what she has under her, whichever is less. *Ten metres serves every hull:* the deepest the game has, the three-decker, draws 7.9. (The water is the far ship's reading alone; the game's captain has another rule, below.)
3. **The open water by the chart:** of such places within twenty miles, the nearest with ten miles of water about it. In narrower water, the one with the most, if it is a mile more than she has.
4. **None better, or she has her ten miles already:** she stays where she is.
5. **There she goes to and fro across the wind** between two marks a league apart, which she lays on either tack. *Why not lie to:* a far ship lying to drives a knot to leeward and never takes the ground, so in time she would drive over the land.

**The stream does not go by the line.** Off Ushant it set the Naiad towards the rocks of Molène at some six knots while the line she was given was clear. So a far ship reads her own distance from the land every minute. When it is less than four fifths of the most she has had since she stood off (or six miles, whichever is less), she goes no farther and keeps the place where she is until the next trial. A far ship's body can keep a place as long as she outsails the stream.

**Chosen again every hour,** from where she is and by the wind she then has, so a shift of wind or a turn of the stream is met within the hour. **She cannot go to and fro between two places** (fault 168 in another coat): in one wind each place chosen has a mile more room than the last, until she has ten.

**Measured, far ships:** 420 runs of eight hours in 21 regions of the chart, from the Channel to the Azores, Sicily and Mogador. (Left out: the Salvages; and two stretches of Morocco, where no refused passage could be drawn.) Twenty starts a region, five places by four winds, 1.6 to 7.9 miles off the land, each bound for a port her plan crosses the land to reach. The same ship from the same place beside the trunk's:

| Wind | Runs | Over the land, trunk | Over the land, guard |
|---|---|---|---|
| on the nearest shore, 34 knots | 105 | 69 | 2 |
| on the nearest shore, 16 knots | 105 | 76 | 2 |
| along it, 34 knots, one way | 105 | 59 | 1 |
| along it, 34 knots, the other | 105 | 56 | 1 |
| **all** | **420** | **260 (52,949 minutes)** | **6 (494 minutes)** |

- **While she stands off, none is ever over the land,** and only three come more than a twentieth of a mile inside four fifths of where they began (or six miles): 5.7 to 4.2 miles, 7.45 to 5.6 and 7.85 to 5.6.
- **The six are ships that had found a way and gone on by it** (found on the way, below). One of the six is over the land longer than on the trunk, 179 minutes against 92: bound for Algeciras, beating through the Strait.
- **It is a floor and not a cure.** In 360 of the 420 she is still standing off at the end of the eight hours, wanting a mark. That is for the search. In four she is given a way at once by the nearer berth.

**Measured, the strong streams and the close lee shores:** 136 runs of 26 hours, two whole tides, by a ship made to stand off for all of it (every way refused her). Seventeen places: the Raz, the Four, the Race of Alderney, the Faro and its north mouth, the Strait's middle, off Tarifa, Gibraltar bay's mouth, off Portland, Dover and Beachy Head, the bay of St Malo, Mount's Bay, off the Lizard, Quiberon bay, the bight by Arcachon, and off the Rhône; from 0.7 to 6.3 miles off at the start. The wind on the shore, along it either way, and going round eight points every four hours; 16 and 34 knots.
- **None is ever over the land.** The least water under any was 5.3 m, off Dover in a gale along the shore.
- **In 134 of the 136 she holds her ground:** never nearer than four fifths of where she began, or six miles, by more than a twentieth of a mile. On a dead lee shore in Mount's Bay she lies 4.1 to 4.3 miles off for 26 hours, having begun 4.3 off.
- **The two that lose more:** the bay of St Malo in a gale going round, from 6.3 miles to 3.8 and out again; and the Race of Alderney in a gale along the shore, from 3.35 to 2.43 and then away. In both she is hove to for weather, as her captain's own rules have her, and drives.
- **Where there is no better place** (the Faro in half its winds, Gibraltar bay's mouth with the wind on the shore) she lies where she is, 1.7 and 4.2 miles off, for all the 26 hours.
- **With her offing made she does not stay in one place: she works slowly out to sea,** a mile or two an hour, since her two marks are chosen again each hour from where she is and on the side with more water. After 26 hours some were 40 to 60 miles off. It does her no harm, and it tries the passage from new places, which is how a way is sometimes found; but a ship left so for days would be far from where she was wanted.
- The Fromveur itself was not in the draw, the point I gave it being too shoal. The shipped blockade sails it (below).

**The cost of the choice.** A far ship reads her distance from the land every minute, from the chart's distance field, and chooses her place once an hour. The minute's reading takes 20 microseconds here, the choice of a place 6 to 41 milliseconds; the hourly trial of the passage itself is the planner's, 0.4 to 1.3 seconds, and is what the search would shorten. **It reads only what a checkpoint holds:** three far ships saved while they stood off, or just after, and read back sailed on to the same places with the same log.

### The game's captain of the player's ship

- **What he does.** Every ten minutes he reads the next six miles of his course against the chart, from the account. Where it crosses the land he lays his plan afresh once, from where she is. If the land comes ahead again on the same leg, he says once: "Captain Bowen finds no way round the land, bound for Dartmouth: by the chart the course for 50 19.48 N 3 28.33 W crosses it close ahead. She stands off, and wants a course or a mark to pass by: say 'via' and a headland or a position."
- **Then she keeps an offing.** Within six miles of the land she stands off by the same rule as the far ship, but for the water, and is brought to there. *He reads no depth along the line,* only his chart's shore and its dangers, as in all his planning, and he has his lead. A standing test keeps the chart's soundings out of his code, because in this game they are the true bottom. An earlier build of mine broke that rule; the test caught it on 22 December, and the reading was moved to the far ship's side. The test now names the three other ways of reading a depth as well. Where there is no better place she stands to and fro across the wind, a league each way. She does so again whenever the land comes within six miles, and turns from one place to the next with her way on. His own rules of the lee shore and of the gale stand over it.
- **He tries the passage again every hour from the offing**, and takes it where no leg crosses the land.
- **What that gives at Dartmouth:** he says it at 3 h 06 min, stands out, finds the way round the Start at 4 h 46 min, and she is in port, anchored in the Range, at 12 h 50 min. On the trunk she is ashore at 3 h 46 min.

**Is he safer standing off than sailing on?** (The lead's question of 22 December.) Thirty-six passages of six hours, the player's brig put six miles short of where her plan crosses the land and bound across it, in nine places from the Channel to Sicily; a steady wind on the nearest shore at 16, 30 and 38 knots, and along it at 30:

| Wind | Passages | Aground on the trunk | Aground with the guard |
|---|---|---|---|
| on the shore, 16 knots | 9 | 8 | 1 (Hyères) |
| on the shore, 30 knots | 9 | 9 | 1 (Hyères) |
| on the shore, 38 knots | 9 | 9 | 2 (North Cornwall, Ferrol) |
| along the shore, 30 knots | 9 | 7 | 1 (Guernsey) |
| **all** | **36** | **33** | **5** |

**Yes. In none of the 36 does she fare worse than on the trunk.** The five:
- **Hyères, twice: after a way was found.** She stood off safely, two and a half miles off and more, and struck on the way in. The way the planner then gave her passes the rocks by some four cables. A way is asked not to cross the land, and not to keep an offing; that goes to the design.
- **North Cornwall and Ferrol in 38 knots: standing off.** Two miles off a dead lee shore, the brig cannot claw off. She holds on for three hours in both; on the trunk she strikes in 40 minutes off Cornwall, and at much the same time as this off Ferrol.
- **Guernsey: he never acted.** She was beating for a mark on the far side of the isle, and he reads the land ahead on passage alone. She strikes at the same second on both trees.

**Two faults of the first rule showed only there, and are mended:** she hove to and filled away by turns at the six-mile line, tacked with no way on, lay aback and drove to within a cable of the Cornish cliffs; and in the Strait the stream set her past the place she stood off to, and she beat back for it three hours and struck.

**What I tried first and dropped, with the reasons:**
- **Heaving to alone.** She forereached north with the stream and took the ground off Plymouth nine hours later. *The captain under a free intent does just this* (`Captain._free`: hove to, and nothing after). It is the same danger, on the trunk today, and is not mended here.
- **Refusing at the plan instead of at the land.** It would have stopped ships that sail today: the shipped course from Falmouth to Funchal at its start, since its last leg, a thousand miles on, crosses Madeira; and a shipped merchantman bound for Brest.
- **Reading it inside a port's water.** Two shipped merchantmen in Plymouth Sound and Carrick Road, with land all round them, were stopped. Nothing is read within a port's outer road and a mile.
- **Standing off without trying again.** In the shipped blockade the Naiad, ordered from her station off Ushant to Torbay in the gale, would never have got there.
- **Reading it while she beats or claws off.** A ship beating does not stand along the line, and has her captain's rules of the lee shore. Read there, it moved the pinned trial of the gale with sea room (`tests/test_captain_trials.py`, 1,749 lines of log to 1,774) and laid her an 84-mile plan off Molène that she did not need. It is read on passage alone, and that trial stands at its pin.

**Larger than a few dozen lines:** some 330 in the code, a third of them words. So the small hash was named without them, as the lead's message provided, and they come as the next.

### Measured over the shipped runs

All 49 scenarios and all 17 regatta courses, six hours each or a course's limit, with every act of either guard recorded:
- **All 66 have the same planner calls and the same plans, run for run,** as without the guards (328 calls, 252 distinct plans).
- **No ship is kept from her passage in any of them.** One is given her first leg anew by a nearer berth: the Naiad, in `data/scenarios/blockade.yaml`. The game's captain never acts.
- **Measured again with the rule for a ship lying in a port's water:** the 49 scenarios, six hours each, are the same with it and without, log for log and ship for ship. It could have let new traders into the draw, and does not. The courses have no trade drawn in them.
- At a world's making the business tries passages that cross the land and is refused them, as before. The draw is untouched, since the guard of a ship's making is the one it was.

**The run that moves, declared: `blockade.yaml`, from tick 11,400.** The Naiad, commanding the squadron off Brest, is ordered to Torbay as the gale comes on, a mile under Ushant (48 24.7 N 5 02.7 W on both trees). Her plan's first leg cuts the isle's corner. With the guard it is laid again by two marks up the middle of the Fromveur, and she goes at once.

| Tick | The trunk | With the guard |
|---|---|---|
| 11,400 | by 48 31.0 N 5 01.8 W, a leg that crosses the corner of the isle | by 48 27.0 N 5 01.4 W and 48 27.8 N 5 01.1 W, then the same |
| 14,400 | 48 31.6 N 5 01.1 W | 48 31.4 N 5 01.2 W |
| 21,600 (six hours) | 48 43.0 N 4 49.6 W | 48 42.8 N 4 49.8 W |
| 37,920 | the gale over, recalled to the station | the same tick |
| 43,200 (twelve hours) | 49 20.4 N 4 22.8 W | 49 20.2 N 4 23.0 W |
| 172,800 (48 hours) | 49 51.3 N 5 02.5 W | 49 51.5 N 5 02.6 W |

- **The player's own ship is the same to the last line.** The Amazon's log is 2,349 lines with one digest on both trees at 48 hours (`5ae3d851847556ec`), and at every six hours between.
- **No pin moves.** Truth 7-154 passes as it stands on the trunk: the goal restored at 37,920, the lights at 38,640, the Hortense out at 43,200, the Nimble 34 m from her station at the gale's end and 18 m at the day's.
- *What is not better in it:* on the trunk the stream carries the Naiad clear of the corner her line crosses, and she passes a quarter of a mile off Ushant's rocks in 22 m. With the guard she starts the narrows a little to the eastward and passes a tenth of a mile off, in 18 m. The Nimble passes 0.35 of a mile off, in 27 m, where the trunk has 0.5. Neither is ever on the ground on either tree.
- **Three ways of the guard were tried on her and dropped,** each by sailing her: beating out to open water (an hour among the rocks of Molène, a cable or two off); holding her place against the stream (the Nimble, slower, was swept four miles from her station and was 966 m out of it at the gale's end); and trying again every ten minutes (the Nimble in a metre of water).
- **The other days carried to 48 hours have no act of either guard, and so do not move:** `gate-4c-day`, `gate-5a-day`, `gate-5b-passage`, its thick and its schooner's, `merchant-passage`, `merchant-intent`, `naval-cruise`, `first-passage`, `bona`, `convoy` and `convoy-six`, each played by its own book.

### What is said, word for word

- The game's captain, in the ship's log: "Captain Bowen finds no way round the land, bound for Dartmouth: by the chart the course for 50 19.48 N 3 28.33 W crosses it close ahead. She stands off, and wants a course or a mark to pass by: say 'via' and a headland or a position."
- The reasons with his orders, after it: "the land near: to stand off it"; "off the land, and no way found round it"; "no way found round the land"; "a way found round the land".
- To whoever tells a far ship: "Hope's plan crosses the land on the leg to 50 19.48 N 3 28.33 W; give her a way by marks: say 'via' and a headland or a position". The words of her making say the same (they ended "(via)").
- In a far ship's own log: "No way found round the land, bound for Dartmouth: the plan crosses the land on the leg to 50 19.48 N 3 28.33 W. She stands off and on and wants a mark to pass by." At an anchor: "She stays at her anchor and wants a mark to pass by."

### The truths (`tests/test_captains.py`, `test_fault_170_*`)

| Truth | Without the guards, or as first built |
|---|---|
| A far ship told the passage is refused, keeps her own, and takes it by way of Start Point | without: she takes it |
| A far captain who comes by such a plan stands off and on, says so once, and in a day is never within five miles of the land | without: over the Bolt Tail |
| A plan laid afresh for the same passage: she sails by the rest of the plan she had | without: she takes the new one |
| Lying off Falmouth's outer road and bound for Brest, she goes out by Falmouth's own track | as first built: refused |
| Under Ushant, a way by an offing she can have there: up the Fromveur, never in less than five metres | as first built: refused, and among the rocks |
| On a dead lee shore in the Iroise she never comes nearer than four fifths of where she was | as first built: within a cable of the rocks |
| Hove to for weather, she is not set sailing by the hourly trial | as first built: she was, and ran over Gomera |
| The game's captain off the Bolt Head: never aground in six hours, the line said once, then a way found | without: she takes the ground |
| The game's captain off North Cornwall, 30 knots dead on shore: five hours, never aground, four miles off once she has her offing | without: aground in 49 minutes |

### Found on the way

- **St Malo's own track crosses the land on the chart**, both ways: "crosses the land on the leg to 48 41 N 2 05 W" out, and "48 40 N 2 04 W" in. It is the one port of the 127 whose tracks do (215 tracks read). By the guard of her making, no far ship can be made bound there or out of there. For the chart session.
- **A far ship's boards and her drift are read against the land by nothing** (carried fault 198), on the trunk or here. Once she has a clear way she may still be over the land: beating, for her long boards do not go along the line; or set by the stream. Six of the 420 runs show it after a way was found: two on a beat (68 minutes over Tarifa, 149 over the south of Sardinia), two set by the stream off Cherbourg (50 and 47 minutes), one a minute inside Dunkirk's own track, and one bound for Algeciras, which I did not see again when I ran it alone. On the trunk a far brig bound for Porto Santo passes within a tenth of a mile of the Desertas on one board.
- **The refusal to a player who shapes a far ship's course across the land** (`ships.port_course`) ended in a form to fill, "('shape a course for Dartmouth via <a headland or a position>')". By the lead's word of 22 December, 14:35 UTC, it is said in words, in a commit after this hash: "the course for Dartmouth by the tracks crosses the land on the leg to 50 19.48 N 3 28.33 W; give the way by marks: say 'via' and a headland or a position".
- **The way tried again from the offing cures some of the seventeen by itself**, since a line that is foul from under the land is often plain from ten miles out. It is no substitute for the search: it finds a way only where one straight look from the offing serves.

## 6. A ship near her port comes in (the lead's rulings of 22 December, 17:15, 17:31 and 18:05 UTC)

The guards of section 5, at c0d051d3, were not merged. Truth 7b-106 was red on the whole run: the smack Brothers, done fishing in Gerrans Bay, never came home to Falmouth. The lead's reader then found that brigs told to go into a port they lay near were left at sea. The guard was right that their plans crossed the land, and had nothing to give them but the open sea.

**The smack's own case.** The marks of her fishing ground lie partly on the dry land, and at far detail she works them all the same, on the trunk too (fault 198). Her two hours ended with her over the land, and every way home from there crosses it. So she kept her place on the land and asked again every hour, for ever.

### What a far ship does now, where her plan as first laid crosses the land

One road for her own captain and for the order that asks him (`FarCaptain._way`, `_way_from`), so an order no longer refuses what he would find. In this order:

1. **A port's own marks, from one to the next, are not read as land.** They are its pilots'. The game's captain already read them so. Read as land, they stopped every ship bound to St Malo, Oran, Cartagena or Genoa.
2. For the same passage, what is left of the plan she had, as before.
3. **Out by the port's track from the mark nearest her,** where she lies in a port's water. In Brest's outer road she was sent up the Goulet for the track's first mark, and refused.
4. By a nearer berth, as before.
5. **Into her port's track at the first mark she can lay for,** where the track begins on the far side of the land; or else **round the land by one mark or two in open water** (`Planner.led_round`, `_way_round`). The marks tried lie in rings about the two ends of the leg, from two miles to twenty. The widest berth that serves is taken: a mile, a half, a quarter, a cable.
6. **Over the land already, she sails to the nearest water that has a way from it,** and by that way. She is not moved in an instant: her body goes there minute by minute.
7. **No way found, and within ten miles of the port or place she is bound for: she goes in by the plan as it was laid,** over a corner of the land, as on the trunk. *This is the lesser harm, by the lead's ruling:* a ship who crosses a corner of the land far from any eye, and not one who never arrives. In the measures below it is needed only for the Mole of Girgenti, whose own mark stands on the chart's dry land.
8. Else she stands off as in section 5, or is refused in words. A way named with `via` that crosses the land is still refused to whoever tells her: he can name a better.

**The draw is as it was.** The world's business puts no ship on the sea whose plan, as first laid, crosses the land (`Business._put`), though a ship at sea told the same is led round. Otherwise every peopled day would have moved.

**The game's captain of the player's ship is not touched.** He reads the land close ahead, as in section 5.

### Measured

*On the trunk as gate m8a left it (a945f8c2), with the chart's step 2b-ii and X-9 in it, and before that on the trunk of 22 December (f6e2035a). The figures are of the later unless it is said. The columns of c0d051d3 and 7d591192 are of the earlier.*

**The reader's 155 brigs** (`reader/BRIGS-155.md`, its own script), two to eight miles from a port's outer road, twelve hours, 14 knots from any side:

| | Trunk | c0d051d3 | Now |
|---|---|---|---|
| In port | 127 | 115 | **129** |
| In port on the trunk and stopped | | 12 | **none** |
| Refused when told by order | | 20 | **none** |
| Over the land, ships | 62 | 44 | 49 |
| Over the land, minutes | 4,484 | 1,781 | 1,736 |

**My own draw,** 384 brigs into every port of 21 regions, the same way (three could not be sailed: the order reads no place named "the Goletta, the road of Tunis"):

| Of 381 | Trunk | 7d591192 | Now |
|---|---|---|---|
| In port | 344 | 315 | **345** |
| In port on the trunk and stopped | | 29 | **none** |
| Refused when told by order | | 47 | **none** |
| Over the land, ships | 115 | 78 | 93 |
| Over the land, minutes | 5,052 | 1,962 | 2,357 |

On the earlier trunk both counts of ships in port were the same, and those over the land within one ship and 21 minutes.

- **Four ships are over the land for longer than on the trunk,** one of the reader's and three of mine: Lipari 17 minutes to 44, the Maddalena 38 to 108, Hyères 13 to 26, Vigo 74 to 84. The way each is given keeps off the land. Her boards, beating along it, do not (fault 198).
- **Common passages,** those the reader found refused: from the outer road, and from half a mile without it, of Falmouth, Plymouth, Dartmouth, Torbay, St Mary's, Brest, Roscoff and Morlaix, each to the seven others. **All 112 have a way.** Some are long, since a port's track is joined at its beginning: Torbay to Plymouth is 63 miles where the straight line is 27.
- **The business's own fishermen:** from the eight grounds it draws them on, five places at each, every one has a way home. At 7d591192, 13 of the 40 places had none (Palais and St Mary's).
- **Of the seventeen passages of section 1, three are still refused:** Plymouth and Dartmouth from the north of Cornwall, which want three marks, and Morlaix from among the rocks of the Iroise. They are for the search.
- **The four regions of section 3, asked again** by the same script (the chart has changed since, and a few of its starts with it). Of the plans that cross the land as first laid, a far ship is now led round in all but the Strait's:

| Region | Plans | Cross the land as first laid | Still refused |
|---|---|---|---|
| channel-west | 96 | 16 | **none** |
| channel-east | 96 | 13 | **none** |
| biscay-north | 36 | 17 | **none** |
| the Strait | 84 | 25 | 12 |

  *The Strait's twelve* are all through it from one sea to the other: Malaga, Algeciras and Ceuta from the Atlantic, Cadiz from the Mediterranean. They want more marks than two. She is refused in words, or stands off and asks for a mark, as by section 5; the trunk sends her over Andalusia or the Rif. For the search.
- **What it costs:** nothing for a plan that keeps off the land. Where it crosses, the search takes from a few tenths of a second to four seconds here, beside the planner's own half second to two. The longest are those that find nothing. A ship standing off asks again every hour, so each such ship costs up to four seconds of the machine's time for every hour of hers; a day is a minute and a half. No ship in a shipped scenario does it in the six hours sailed.

**The shipped scenarios,** six hours each, on db92082d beside the new trunk: 48 of the 49 are the trunk's whole, log for log and place for place at every hour. `blockade.yaml` moves as section 5 says and by as much: the Naiad and the Nimble are a fifth of a mile astern of the trunk's at four, six and twelve hours, and an eighth of a mile from them at 48. The Amazon's log and her place in it are the trunk's at every hour to the 48th. It is 2,353 lines with one digest on both trees (`18cf3af6f4d33259`); section 5's figures of it (2,349, `5ae3d851847556ec`) are of the earlier trunk. The 17 regatta courses were not sailed again: no guard acted in any of them, and what is new here is asked only where one does.

**A day of each shipped scenario, the guards on carried fault 282's cure beside the cure alone.** 35 of the 49 are sailed (c19868ac beside bb4a20b8), no orders given. Every ship's place each hour, the player's log, who took the ground, and who slept and woke:

- **31 are the same whole.**
- **No ship takes the ground that did not, and none is saved.**
- **Four differ, all by far ships led round the land:**

| Scenario | What differs |
|---|---|
| `blockade` | The Naiad, bound for Torbay, is given a way round. She and the Nimble are 0.2 mile from where they were, from the fourth hour. |
| `lugger-roscoff` | Traders for Falmouth and Morlaix and two westward passages are given ways round. No ship is in another place at any hour of the day. |
| `merchant-brig`, `merchant-cutter` | One of the business's ships is 1.6 to 3.4 miles from where she was, from the 18th hour to the 20th; the Hirondelle, bound for Camaret, 1.6 to 8.9 miles from the 23rd. |

The other fourteen are not sailed: `merchant-schooner-plymouth`, `merchant-ship`, `morocco`, `naval-cruise`, `portugal`, `prize-home`, `smack-falmouth`, `spithead`, `squadron`, `strait`, `tarragona`, `tender`, `the-channel-observed`, `the-faro`.

**The ships package 150 found aground in a day** strike at the same minute with the guards and without:

| Scenario | Ship | Hours in | Changed by the guards |
|---|---|---|---|
| `merchant-ship` | Sally | 0.62 | no |
| `smack-falmouth` | Twende Brødre | 1.88 | no |
| `merchant-schooner-plymouth` | Columbia, São Pedro | 1.97, 2.08 | no |
| `prize-home` | Deux Frères, Bom Jesus, Amazon | 8.72, 16.67, 23.88 | no; the prize's mend keeps the first and the last off |
| `captive` | Amazon | 12.22 | no; the prize's mend does (carried fault 221) |
| `merchant-brig`, `merchant-cutter` | Fortitude | 15.65 | no |
| `dispatches-falmouth` | Speedwell | 22.9 | no |

**The Amazon in `captive`** is not in the player's hands. She strikes to the Didon at 14:02, and the player is a prisoner in the Didon's cabin. The Didon's prize master, Mr Gordon, sails her in company. In the dark the Didon beats for Brest and the prize keeps her station. Land is reported ahead at eight cables, and his order to put her about is refused, since she is not close-hauled; the station's order stands. She strikes at six knots ten minutes later, at 02:12. On the prize's branch she does not take the ground in the day.

### The tests

- `tests/test_captains.py`, new: a brig off St Peter Port and one off Palais come in and are never on the land; a ship over the land is sailed to the water; the Mole of Girgenti, near and far; out from Brest's outer road; the business draws no ship that is led round.
- **Three of section 5's tests, not yet on the trunk, ask for another passage.** They showed a ship with no way by one bound for Dartmouth or Roscoff, and she now has one. They are now bound for a mark on the high ground of Dartmoor, or in the middle of Brittany. What they hold her to is the same.
- **The known truths whole, with their slow tests** (`tests/test_known_truths.py --slow`, 921), at 1d4322cf: 905 pass, 8 fail as they are marked to, and 8 failed. **Truth 7b-106 passes:** the smack is home. All eight that failed are floors of speed (truth 51's and its kin, "ticks a second"), measured while five other jobs ran on the same four processors. Run again alone, seven pass. The eighth, `test_the_pace_on_the_gates_day_with_the_region_loaded_holds_truth_51s_floor`, is at the machine's edge on the trunk too: of six timings of each tree turn about, two of the trunk's are under its 500 (478 to 627) and one of this tree's (493 to 618). The two trees do the same work in it, function for function, 38,495,172 calls in 3,000 ticks. The whole run on the stage is to show it.
- **The slow tests of the files the code is in, and of the captains:** `test_captains`, `test_brains`, `test_squadrons`, `test_business`, `test_weigh_signals_checkpoint`, `test_world_orders`, `test_captain`, `test_captain_rules`, `test_captain_trials`, `test_hull_smack`: 213 pass on db92082d, none fails (212 at 1d4322cf). *Left out:* the slow tests of every other file.
- *Why my gate had not shown it:* I had run the slow tests of the files the code is in, and not the known truths' slow tier, which sails far ships home. The 49 scenarios and 17 courses of section 5 covered the ships those days draw or name, over their first six hours. None of them has a ship given her errand by a test, nor a far ship at the end of her fishing.

## 7. On the trunk of 25 December (b6114b25)

The branch now holds the trunk's code as it stands (be8fab3c, by the merge 03229001) and the waking's (`claude/pkg-134-waking`, ebe44b0d), on which the guards were built. The ruling asks for the guards to be named on this trunk; their scene at Falmouth is to be sailed again by whichever lands second, the guards or the chart's mended way in.

**One of the guards' own tests failed there, and the fault was the test's.** `test_fault_170_with_no_way_found` sent a ship to the Mole of Girgenti by its name, which is a mark on the chart and also a port. When it was written, the game read the mark. Since carried fault 341's mend it reads the port, and to a port with a road she has a way. The test now asks for the mark by its own name (`girgenti-mole`). What it holds her to is the same: with no way found, she goes in by the plan as laid if she is near, and stands off if she is far. The guards themselves are not changed.

**What the guards change, in short,** from the sections above:

- **In the 49 shipped days:** of the 35 sailed for a day beside the waking's cure alone, 31 are the same whole. In four a far ship is led round the land. No ship takes the ground that did not, and none is saved.
- **In the owner's Falmouth passage** (eleven seeds): nothing. They neither save her nor strand her.
- **Of package 150's strandings:** none.

@@CHECKS
