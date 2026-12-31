# Sight across land: what the heights can give, and what it costs

For the lead, 31 December 2026, for package 78a (booked, not briefed). Nothing is built. Everything here was measured in
a scratch copy of the trunk at ce3d50fe, on the western Channel, the one region whose heights are whole.

The owner's thought (31 December): "we can probably get away with using the lowest-detail terrain for LOS-checking, and
"block" stand-ins for mast height and general hull dimensions, unless there's a performative way to do more complex
LOS-checking with the full terrain and models."

## 1. The answer

1. **There is a cheap way to use the full terrain.** The coarse ground clears the line, and the 3″ ground is read only
   where the coarse ground stands in the way: one or two cells a line. In every case tried (4,000 lines) it gave the
   same answer as the 3″ ground walked from end to end.
2. **It costs less than half of what a look spends today on each ship it sees:** about 55,000 processor instructions a
   line, against about 122,000. By the clock, 4 to 8 millionths of a second.
3. **The coarse ground alone saves nothing and is wrong near the shore.** That is where ships lie.
4. **A block for the ship is enough, and her height is all of it that counts.** Her length changed the answer in at most
   4 lines of a thousand.
5. **The 1″ ground is never needed.** Against it the 3″ ground was wrong in at most 3 lines of a thousand.
6. **Where no heights are built, I propose that land hides nothing, as today,** until the region's heights come.
7. **The marks are the larger half.** In Carrick Road the lookout has 34 marks in sight today, and 20 of them have land
   between: Coverack, Black Head, the Helford river.

## 2. Today

Nothing asks whether land stands between. A ship is seen within the horizon that the eye and her masthead give
(`geo.horizon_nm`: 2.08 times the sum of the roots, in miles and metres, the refraction inside the figure), within the
visibility, and within a mile at night. The rule is asked:

| where | for what |
|---|---|
| `ships.py`, `Vessels.strangers_of` (2483) | what each far captain sees, once a ship's minute |
| `ships.py`, `Vessels.in_sight` (2701) | what a lookout sees of other ships, once a ship's minute |
| `chart.py`, `Chart.in_sight` (2318 to 2325) | the marks, the land and the lights a lookout sees |
| `orders.py`, `_horizon` (5083) | whether a ship put into the world by order would have been seen |

The first two hold the same rule twice. One function for both, with the land asked inside it, is the small
condensation to begin with.

The eye is `lookout.height_of_eye`, and how high a ship stands is `lookout.rig_head`: a frigate 35.9 m and 35.9 m, a 74
52.3 m and 43.8 m, a cutter 18.6 m and 22.6 m, a man in a boat about 2 m.

## 3. The line

One walk along the line gives one number: **how high above the water, at the other ship's place, the land hides her.**
Under her deck, she is seen whole. Between deck and masthead, her topsails show over the land. Over her masthead, she
is hidden. So the block needs no second question, and "her topsails over the point" comes free (2 to 8 lines of a
thousand).

- **The curve is today's.** The walk uses the 2.08 of `horizon_nm`, so with no land under the line the answer is
  today's. (The drawn coast uses a refraction of 0.13, which is 2.066: the two part by 0.7% in distance.)
- **The tide:** heights stand on the chart's datum and ships on the tide, so the tide's height comes off the ground.
  One subtraction. My measures have the tide at the datum.
- **A straight line on the grid** stands at most 32 m from the true one at 20 miles, less than a cell.

## 4. The coarser levels of greatest heights

A coarse cell holds the greatest height in it, so a line that clears it clears everything in it. The walk goes over 96″
cells, enters the 12″ cells only where a 96″ one is in the way, and the 3″ cells only where a 12″ one is.

**What they cost to build and hold.** 12″ and 96″ are 4 and 32 cells, so they fit the 512-cell tiles exactly.

- **No file and no build step.** The two levels are made from a 3″ tile when a line first needs it: 1.2 ms, after the
  2.8 ms the tile's own reading takes. They are kept when the tile itself is let go.
- **33 kB a tile,** where the tile takes 512 kB in memory. The western Channel has 35 tiles: 1.2 MB. With every region
  built there would be some 1,200 tiles, about 38 MB if a game touched them all. It touches those near a ship.
- **If written to files instead,** a 15″ level of the western Channel is 208 kB, 5% on top of its 4.1 MB. I see no
  need for it.

**What a level alone gets wrong,** in each hundred pairs of ships above each other's horizon. One of each pair lies
within about 5 miles of land:

| | coast, 1 to 20 miles: frigate and frigate | coast: a boat sees a smack | Brest, under 6 miles: frigate and frigate | Brest: a boat sees a smack |
|---|---|---|---|---|
| truly hidden | 11.0 | 6.9 | 9.2 | 11.2 |
| greatest of 15″: hidden wrongly | 1.7 | 3.5 | 3.2 | 5.9 |
| greatest of 60″: hidden wrongly | 11.0 | 16.1 | 23.1 | 29.9 |
| greatest of 120″: hidden wrongly | 24.2 | 33.5 | 43.4 | 51.5 |
| mean of 15″: hidden wrongly, seen wrongly | 0.1, 0.9 | 1.3, 0.8 | 0.1, 1.0 | 2.8, 0.8 |
| greatest, then 3″ where it stands in the way | none | none | none | none |

A greatest height never shows a ship that is hidden. It hides ships that are in plain sight, because a ship under a
shore shares her coarse cell with the hill behind her. If one coarse level alone is wanted, the mean of 15″ is the one.

**What the 3″ ground itself gets wrong:**

- **Low spits and islands.** Of the 1″ pieces' land, 0.3 to 0.7% has no 3″ cell under it; at St Mary's 4%. In 2,987
  pairs at Falmouth and Brest it changed at most 3 answers in a thousand.
- **Rocks.** Of 26 rocks in the region's features that stand above water, 22 have no 3″ cell: the Gull rock (38 m),
  the Brisons (27 m), the Great Mincarlo (20 m). Of 24 islands, one has none (Béniguet).
- **The chart's features could stand for those:** each has a place and a height, and some an extent. I would leave
  them out at first. A rock hides a ship only while she passes close behind it, and most have no width on record, so
  one would have to be judged.

## 5. Where no heights are built

Whole today: the western Channel. Cartagena has a piece of 12 km by 9. The reader answers "land, no height" everywhere
else (`Chart.land_height_at` gives NaN, and `heights_built_at` False). I tried four answers on the western Channel, where
the truth is known. Wrong answers in a hundred pairs, on the coast at 1 to 20 miles:

| where no height is built | frigate and frigate | cutter sees a lugger | a boat sees a smack |
|---|---|---|---|
| land hides nothing (today) | 11.1 | 11.6 | 7.1 |
| the view's stand-in: a shore of 6 m, and each named head a rise | 10.4 | 8.3 | 1.2 |
| any land hides | 2.5 | 1.7 | 0.2 |
| half a mile of land under the line hides | 1.4 | 1.4 | 2.3 |

**I propose the first, region by region with the heights.** Half a mile of land is much the better guess here, but this
is a high coast. On a low one (Portsea, the Texel) it would hide ships whose masts stand well above the land, with
nothing in the picture to show why. I have no built low coast to measure that on; the Channel's middle would be the
first. If the lead wants sight across land everywhere at once, half a mile is the rule to try.

## 6. At scale

Each ship looks at every other once a ship's minute, which at sixty times is once a second of the clock.

| ships | where | pairs | lines walked | hidden | the lines, a ship's minute |
|---|---|---|---|---|---|
| 10 | 40 miles by 30, the Lizard and Falmouth | 90 | 36 | 14 | 0.3 ms |
| 50 | the same | 2,450 | 956 | 188 | 5.7 ms |
| 200 | the same | 39,800 | 16,917 | 4,583 | 96 ms |
| 200 | the whole region, near its coasts | 39,800 | 3,323 | 308 | 16 ms |

- **The lines are not what limits the number of ships.** For the third row, today's own look at the ships in sight
  comes to about 245 ms (worked out from 14.5 millionths a ship seen). A ship found hidden is not looked at further, so
  about 66 ms of that is saved.
- **Distance and horizon first, then the line.** A pair out of range is never walked.
- **If more is ever wanted,** answers can be kept: from one minute to the next, at six knots, at most 14 in a thousand
  changed. I would not build that now.
- **The marks:** 34 at Falmouth add about 0.2 ms to a look that takes 0.5 ms.

**What the package should measure,** old beside new, by counted instructions and not the clock (this computer's clock
drifts by a tenth; the count repeated within 0.4%):

1. a look with 10, 50 and 200 ships and a coast between, and the pace truths;
2. the walk against the 3″ ground walked whole, which must never differ;
3. tiles read and memory held over a long passage down a coast;
4. how often a sail comes and goes at a head's edge, since each is a line in the log.

## 7. For whoever writes the brief

- **Two steps.** Ships first: small, and the owner's question. Marks second: a mark's own ground must not hide it (I left
  out the last 0.3 mile), and the lookout's words change wherever a coast is near.
- **Pinned days will move,** by the marks most of all: 29 of the shipped scenarios lie in the western Channel.
- **To be decided there:** what the lookout says of a sail gone behind the land, and what a captain does whose chase
  goes behind a head. Not looked into here: signals between ships (`signals.py`) and a squadron's relays
  (`captains.py`), which may judge by distance on their own.
- **The picture may part from the lookout a little.** Beyond 6 km the drawn coast takes the highest of its samples in
  each 400 m cell, so it may cover a topsail that the lookout sees.

The scripts are in `kit/sight/`: `walk.py` is the walk, `acc2.py` the levels, `unbuilt.py` section 5, `scale.py`
section 6, `cgsight.py` the counted instructions.
