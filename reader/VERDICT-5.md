PASS: ffa0bf72 mends both my shoulds and the may, drowns nothing I could find that stands, and stops no order I found that was right; three small mays are left, none of them for the cut.

Read on `claude/ships-scratch-one-whole` at fede40e0, with ffa0bf72's own parent beside it for old against new; Linux, Python 3.13, 4 cores. **The hour was enough for this one commit.** It was not spent on X-9, the chart's lookout mend, or the pinned days.

## In plain words

- The rivers about Falmouth and Plymouth are water from afar at high tide, save for a few spots the builder names too.
- Every mark that stands above the highest tide is still drawn from afar, the four of Bas among them.
- Our own ship can no longer be engaged, chased or boarded by her key.
- "Chase", with no name, goes for the stranger even when our consort is nearer. With nobody else in sight it is refused, and says why.

## MUST

None.

## SHOULD

None.

## MAY

- **`chase the sail`** still takes our own consort where she is the only sail in sight. OBSERVED. "The sail" is a kind, so this is as ruled; but it says no more than "chase" does. One line in `freesail/orders/navigation.py` or `Lookout.find` would treat it as no name.
- **A key typed in capitals** is not known for a key: refused as a name nothing answers to. No harm. As before this commit.
- **The lead's 404** for a world with no chart region: left for after the gate, with a sound reason. I have not tried it.

## 1. The coast

**My own place, 50.0971 N 5.1529 W, at the highest tide,** eight placings of the grid (OBSERVED):

| | Before | Now |
|---|---|---|
| from 800 m | open water, 8 of 8 | open water, 8 of 8 |
| from 3,000 m | **land, 8 of 8** | open water, 8 of 8 |

**The rivers.** For each, 500 points at random over its box, from a berth 4,200 m off its middle, two placings of the grid, against the chart's own ground. A point counts where the ground for 60 m about it is all water, or all standing. "False land" is water drawn as land.

| River | False land at high water, before and now | At 1 m of tide, before and now |
|---|---|---|
| the Truro river | 3 and 2, of 186 | 0 and 0 |
| the Helford | 8 and 2, of 140 | 0 and 0 |
| the Percuil | 9 and 1, of 164 | 0 and 0 |
| the Penryn | 10 and 2, of 118 | 0 and 0 |
| the Lynher | 17 and 12, of 138 | 7 and 7, of 34 |
| the Laira | 9 and 1, of 74 | 2 and 1, of 44 |
| the Cattewater | 10 and 5, of 246 | 0 and 0 |

- **Standing ground drawn as water:** none, at either tide, before or now, in six of the seven, of 472 to 860 looks each. By the Truro river 2, the same before and now.
- **The Lynher's 12** are more than the builder's none, because my points are the whole box and not the river's line; the far cell is 100 m wide and takes the highest of its samples. The 7 at low water were there before too.

**Does the wider rule drown anything that stands? No, in what I tried (OBSERVED).**
- **The chart's marks:** of 227 in the heights' boxes, 106 have ground above the highest tide close by them. At that tide, on six placings, every one is drawn on every placing, before and now, from 3 km on one side and from 5.2 km on the other. None is more than a metre lower.
- **The four marks of Bas,** sixteen placings, the Castle on 088, at two miles, a mile and three cables, at 0.87 and 9.32 m of tide: the English Castle 17.6 to 25.6 m, the Isle Verte 9.9 to 10.4, the Pierre Blanche 9.9, each on all sixteen. The Roche Piguet is drawn at low water and is open water at the highest. As in my last verdict.
- **What I did not try by name:** spits and sea walls that are no mark of the chart. The rivers' points above would show one of 60 m or more; a thinner one could be lost.

**Is her place told more closely? No.** INFERRED. The rule takes heights away and adds none, and the ground drawn in their place is the chart's own, on the same grid.

**One thing I looked for because of the clock's history.** The rule asks the tide's shared table from the page's own thread, outside the game's lock. Its answers hang on the place alone and not on who asks first, and it keeps no order that two threads could break. Four threads at once, 24,000 asks: no error, and no two answers apart. The test of the clock beside the coast's reader passes.

## 2. The keys

At quarters, through the page; OBSERVED.

| Order by her key: `engage`, `chase`, `lay her aboard` | |
|---|---|
| our consort, the stranger by | refused: "The Active is our own consort." |
| our consort, the stranger gone | refused, the same words |
| "the KEY", "the brig KEY", "the sail KEY" | refused, the same words |
| our prize | refused: "The Hope is our own prize." |
| our consort, struck and not yet taken | refused as ours |
| the stranger's own key | goes to the stranger |
| a friend who has only hailed | goes to her, as before |
| our prize, retaken | goes to her: engaged; the other two refused for our own ship being hove to |
| our consort, taken by the enemy | goes to her |
| `keep station` by our consort's key | goes to her |

## 3. The may that changes play

| No name said: `chase`, `chase her`, `lay her aboard` | What happens |
|---|---|
| our consort the nearer (1,185 m), the stranger at 1,617 m | the stranger is chased |
| our consort at 739 m, the stranger at 1,423 m | the stranger is chased |
| our consort alone | refused: "There is no stranger in sight to chase: name the sail to chase her." |
| our prize alone (`chase`) | refused, the same words |
| our consort struck, the stranger by | the stranger is chased |

I did not set a scene with the stranger the nearer: both my berths put our consort nearest.

- **Shipped orders:** the nameless `give chase` stands in the naval cruise's book and in the books of the King's ship, the revenue cruiser and the cruiser. In those I read, it is given only "if a stranger in sight is in sight". I played that order with our consort alone and with our prize alone in sight: it is held, "no stranger in sight", and never reaches the new refusal. So I find no day that should move. The ships session's sailing is the proof, and not this.
- **The regatta's `chase the sail`** stands in three trials, "a strange sail, a consort" among them. She is a consort of her nation and not of the company, so she is not refused.
- **The game's own captain does use this road** (`captains.py`: a man of war in doubt closed to be hailed; the chase; boarding). By reading: he names his stranger by her rig where he can, and says it without a name only of a sail he holds a stranger or an enemy. **I find nothing he rightly did that he is now stopped from.** INFERRED. The one change for him: where he would once have chased our own consort for want of anybody else, he is refused.

## 4. The reef's test

It passes as it stands, on all 19 of its cases. Planted in the drawing, one at a time:

| Fault | |
|---|---|
| no reef drawn | 19 of 19 fail |
| the cloth cut up from the foot, not along the yard | 19 of 19 fail |
| the head left whole | 18 of 19 fail |
| half the reef with her sheet eased | 18 of 19 fail |

**What it protected for the others:** every assertion but one is as it was. The fixed half metre is a share of the head, 3 per cent, which is a smaller step on a great lateen than half a metre was. In exchange each reefed head is held to one length at every sheet, and the area to the engine's as before. I think it the better test. I did not find which case lets the last two by, nor run the old test beside it.

## 5. The rest

- **Pins:** no digest and no count of lines is touched. The reef's step is the one bound changed, and the notes have it old beside new; the test of a covering bank asks three banks where it asked one.
- **Served words:** `tests/test_in_world.py` passes. No model's name and no machine's path in the lines the commit adds.
- **Planted on the game's side:** the coast's rule out, 11 fail; a rule five metres too greedy, 3 fail, the marks of Bas among them; the key's refusal out, 9 fail; the nameless chase left as it was, 1 fails.

## What I ran

- On fede40e0, with their slow tests: `test_coast_in_sight`, `test_sail_keys_ours`, `test_in_world`, `test_window_and_never_a_hand`, `test_view_payload`: 189 passed. The reef's: 19 passed.

## Not checked

- X-9 and the chart's lookout mend; the twelve pinned days; the orders' whole file; the whole suite.
- The Mediterranean; Scilly's and Brest's changed cells but by the chart's marks in them.
- Any picture by eye; Python 3.11; Windows.
