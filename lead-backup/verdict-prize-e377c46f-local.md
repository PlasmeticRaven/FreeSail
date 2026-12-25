**The prize's must, by e377c46f: PASS.** Read on the builder's tip alone. No must and no should. Both my last findings, the stale marks and the joining line, are mended.

## The Mounts Bay ship
| Where she fell asleep | How she got there | Her plan now | Her way |
|---|---|---|---|
| 49 53 N 5 12 W, west of the Lizard | really sailed, awake, north wind, by an order over the captain's head | `49 52 N 5 06 W, 50 00 N 4 57 W, outer road, Carrick Road`, 24.3 miles, no land crossed; the trunk's plan to the letter | in port after 9 hours |
| 50 00 N 5 24 W and 49 57 N 5 18 W, in the bay | the last miles by my hand; north wind and south-west | the trunk's plan to the letter: round by the Ushant soundings, 229 and 226 miles, no land crossed | still on her way after 40 hours, as far as I ran her |

At 96c23cc1 the plan crossed the land from all three places. The long way round by Ushant is the trunk's own.

She still touches dry ground for some minutes (34 on the first row) though no line of her plan crosses land. That is a sleeping ship beating to windward or set off her line. The plan is the trunk's own, so the straying is too; see "For later".

## The table's rows, tried by play
| State at the falling asleep | How made | Row says | What happened |
|---|---|---|---|
| Order over his head | sailed round the Lizard | no | no; the trunk's plan |
| The player's hand on her | sailed the same way | no | no; the trunk's plan |
| A model at the station | seated, and sailed the same way; his state still read "on passage" | no | no; the trunk's plan |
| The same model, its door silent | paused west of the Lizard; he was beating | yes | the marks were given, and the chart then refused them for the cape between: the trunk's plan. Both halves of the new rule in one scene |
| On passage | south-wester, off Falmouth | yes | yes; 10.8 miles against the trunk's 29.4; in port in 102 minutes, none dry |
| Beating | north wind, off Falmouth | yes | yes; 11.9 miles against 28.4; in port, 6 minutes dry in tacking |
| On passage, one mark left | sailed in close to the road | yes | yes; Carrick Road alone, 3.1 miles against 36.7; in port in 27 minutes, none dry |
| Evading | a French frigate set on her | no | no; later her plan is the port's whole track from its first mark |
| At anchor | she came to one by herself off the road, in a hard wind | no | no |
| In company | joined again | no | no; she keeps her station |

No ship sailed over the land by a plan that crossed it, but for the evading ship: she ran from the frigate over the shore and laid her next plan from there. She was given no marks, and "away from the enemy" is the trunk's.

## The joining line
| Port | Places | Plans that cross the land | The trunk's plan crosses too | Worse than the trunk | Longer than the trunk |
|---|---|---|---|---|---|
| Plymouth | 130 | 4 | 4 | 0 | 0 |
| Falmouth | 160 | 1 | 1 | 0 | 0 |
| Brest | 120 | 3 | 3 | 0 | 0 |

- The places are every ten degrees, half a mile to five miles off the outer road, wherever there are five metres.
- Fourteen other laid tracks, by the planner alone: Vigo, Milazzo, Ustica, Marsaxlokk, Brest, Dartmouth, Ferrol, Angra, Poole, Rosas, Maddalena, Setubal, Santander, Corunna. 932 places; none worse than the whole track, none longer. At Milazzo and Maddalena the joined line crosses land less often than the whole track does (0 against 19, 28 against 38).
- **The cost:** no fresh plan is longer than the trunk's, anywhere I looked. Where no line in serves she goes the trunk's own long way, up to 94 miles from off Plymouth.

"The trunk's plan" here is this tip's planner with the let-go rule switched off; the diff from f35ec208 does not touch how a port's track is laid whole.

## For later (the same on the trunk)
A sleeping ship beating, set off her line, or running from an enemy strays over dry land, though her plan is clear. No ship was lost by it.

## Not under reading
The stand-by for a cast, "close off" a port, the bearings against the station.

## What I ran
- My own scenes above, eleven in one file and five in another, on the worktree, changing nothing in it.
- The builder's tests on these rules, with `--slow`: 38 passed (not steering, steering and not else, cape between, Penlee, westward, joined across, old marks, far detail, trades out).
- Each run under a time limit and `ulimit -v`. Two workers, but for some minutes three: I started a third before the first had ended.

## What I did not check
- States by play: hove to for a boat, in a pilot's hands, keeping station, chasing, engaging, struck, in distress, hove to for weather. The first two I only read; the others the builder's test sets by hand.
- The awake table of eight places round Plymouth, the saves of section 21, the rest of the suite.
- This commit joined to the second stage.
- The trunk's own tree run beside it (see the note under the joining line).
