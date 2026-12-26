# Milestone 7 close-out: powder

A record for the owner and the lead of what milestone 7 built, its gates with the owner's words,
what was never played, what it handed on, and its list of 24 November gone through line by line. In
the form of `M4-CloseOut.md`. Not a gate: the owner closed the milestone on 24 November 2026.
Written 26 December 2026 from the records, read at the trunk's b61bb6d5; nothing was run for it.

**The placings.** On 26 December 2026, about 04:50 UTC, the owner decided the five points of
`docs/dev/Milestones-6-7-8-Proposal-2026-12-25.md`: "Your 5 milestone decisions can be adopted as
proposed." Rows marked **AGREED** rest on that word. Rows marked **THE LEAD, 26 December** are the
lead's placings of that day. Carried faults 451 to 465 and the gates' lists of
`docs/dev/MilestonePlan.md` are on the trunk since dcd66ed3.

"The carried list" is `docs/dev/CarriedForward-M7.md`. Gates 8b, 8c and 8d are the plan's. The names
of models, and which model built or played what, are left out of this page.

## Where milestone 7 ended

What it set out to prove: "combat is the same system" (`docs/TechnicalSpec-M7.md`, line 28). It
began on 24 October 2026 with the first merge and closed on 24 November. The build `m7` was cut on
19 November and again on 20 November, and released on 21 November as `gate-m7`; the whole suite was
green in the cloud on the tree that was cut (run 149; `docs/gates/gate-m7.md`). The game as it then
stood is `docs/TheGameAsBuilt.md`.

## What landed

Each package's row and record are in `docs/dev/M7-WorkPackages.md`. The hash is the merge on the
trunk, the last one where a package came in steps.

**The fight, the voice between ships, and the one world**

| Package | What | Merged |
|---|---|---|
| 70 | The combat core: guns as parts, the gunnery's cycle, the hits, damage as state, morale and the strike | 24 October, 80f64f7e |
| 71 | Colours, the private signal, the hail, the lights and the bell, signals hoisted and read | 24 October, 142b7398 |
| 72 | The squadron, the convoy and station keeping; the regimes of a nation's ships | 24 October, 29b538b4 |
| 73 | Water, damage control, wounds and the fight on deck | 28 October, ec56664b |
| 74 | Prizes, the strike and what follows, captivity, the court, the far fight | 7 to 11 November, eea685c4 |
| 76 | The signal books built out: Britain, France, Spain, the United States, Naples | 7 November, 649c5478 |
| 83 | The one-world study, a design | 27 October, 10fa0919 |
| 84 | The one world, in eleven steps: the player's ship a hull among the hulls | 28 to 30 October, 1a2dbbb8 |
| 82 | The boat as a vessel; the player aboard another ship; a world with no player's ship | 30 and 31 October, 452810e1 |
| 82b | The door follows its person; the visitor's name; the far ship's hail | 6 November, f207fd83 |
| 88 | The captain's pass: the convoy's stall, the offing among islands, true colours held | 31 October, 291683db |

**The ships and the view**

| Package | What | Merged |
|---|---|---|
| 75 | The *Indefatigable*, the *Prince de Neufchatel*, the 74, the settee, the bilander; hulls, fits and roles | 30 October to 15 November, 113f5252 |
| 81 | The guns, their fire and smoke drawn | 7 November, a8b716d4 |
| 90, in part | The Spanish and Mediterranean ships: the groundwork alone by the closing (the whole lateen, the boat in tow). The five ships came after | b765b169, 24 November |
| 102 | Every signal flag drawn; hoists seen; ships dressed | 11 to 13 November, 452979ba |

**What a person or a model knows, reads and does**

| Package | What | Merged |
|---|---|---|
| 85 | The orders, the primer and the library read over for a model reader | 30 October, 252df5b1 |
| 86 | The owner's local work folded in: practice and resupply among it | 28 October, cd97ce7e |
| 65 | The place's knowledge: what reaches a person where that person stands | 5 to 7 November, c597a7d1 |
| 95 | The sail by her name | 6 November, 9936e12a |
| 97 | The readers of a ship's own fields audited | 6 November, 7e479b79 |
| 98 | The mends from the owner's play of 9 November | 10 November, b148e721 |
| 100 | Letters and things as one system | 10 November, 56e3befd |
| 60, steps 1 and 2 | A ship bought, and the player's ship changed in play | 15 November, 4cc57053 |
| 109 | The mends from the owner's play of 12 November | 13 November, 0c2eb51f |

**The chart and the tide**

| Package | What | Merged |
|---|---|---|
| 79a to 79d | The regimes sourced; the Channel east; the western Mediterranean; the Gulf of Lion to the Tyrrhenian | 29 and 30 October, fc79be2d |
| 89, 94, 93 | The gauges' own water; the seams and the islets; the tiles rebuilt on their true water | 30 October, 069eef81, df9d4dc2, d9465d9b |
| 101 | The Catalan coast | 10 November, 1a4a4337 |
| 104 | The Sardinian sea and the coast to Cape Bon | 12 November, f2deb5dc |
| 105 | Sicily and Malta | 13 November, 801b80e7 |
| 106a, 106b | The Canaries; Morocco's Atlantic coast | 13 and 14 November, 25b98f06, 9381a4f9 |
| 111 | The chart's audit | 13 and 14 November, 848bbcae |
| 112, steps 1 and 2 | The ocean to the Cape Verde Islands; the layers' order | 14 November, b481938e, 3165111b |
| The chart session's step | The depth along the tracks | 15 November, 9907d212 |

**The harbour, the reviews, and safety before the gate**

| Package | What | Merged |
|---|---|---|
| 96 | The harbour designed and rebuilt | 15 November, 468c095f |
| 103a | The range of years audited, 1792 to 1825 | 15 November, 32df95c3 |
| 110 | Slavery in the world, and its suppression: a design note | closed 13 November |
| 114 | The cold review of the whole | 14 November, 08faf8e5 |
| 115 | What was unsafe or untrue: the server, the saved game, the newcomer's trips, the director's limits | 15 and 16 November, 9649ff25 |
| 116 | Four small mends: the brig's anchor, the colours struck, the wheel shot away, the prize doctrine | 17 November, 8dd5f3df |
| 117 | The consent brief revised | 17 and 18 November, 7ac35e13 |
| 118 | The director's mends, and the far ships' lines | 19 November, 0e534dd3 |
| 119 | The merchant brig's watches, five and five | 20 November, 8d67c9c3 |
| 121 | Her service is her papers' | 20 November, d29ef942; its follow-up 21 November, b42d4cac |
| 120 | A word put in a mouth reaches the player | 20 November, 5e57e563 |

By number, counting a split package once: forty-five (82 and 82b apart), and the chart session's step.

## The gates, with the owner's words

**The interim gate** (`docs/gates/gate-m7-interim.md`). A draft of 29 and 30 October: "This is not a
full gate: no build is cut for it, no release, no verdict closes the milestone on it." It stood
pending until 24 November and closed by the sentence that closed the older gates:

> "Closing milestone 7 may also close the older gates."

**Gate M7** (`docs/gates/gate-m7.md`). **Closed, with a list,** the owner, 24 November:

> "I think, unless there's something you want me to take a look at specifically now, the gate could
> probably be marked closed with a list."

With it, on the steps played on an earlier build:

> "some of the things gated here I have just been testing on the close pre-gate version, which,
> despite not being exactly the same, is largely the same by what I can tell"

And on step 9:

> "The one reason I am happy to pass step 9 as not played on the gate build, is that I did run that
> one adversarial action, and was happy with it's outcome, it only ending before the parole feature
> was implemented."

**The four sub-gates of the specification**, 7a to 7d (`TechnicalSpec-M7.md`, section 30): a
single-ship action; signals and the convoy; the regimes; six ships against six. None has a page, a
run or a verdict that was found. **Gate M7 stood for all four (AGREED).**

## What was never played

**Of gate M7's walk** (`docs/playtests/2026-11-24-gate-m7-owner-runs/README.md`):

| Step | State |
|---|---|
| 1, 2, 3, 5: the first passage, a trade, a fight, a save taken up again | Played on the gate's build |
| 4: a wheel shot away | Did not arise |
| 6 to 8: the director, and models at the stations | Played on the owner's build of a few days before the cut, not on the cut |
| 9: a model commanding the other ship in a fight | Not played on the gate's build; passed as not played, in the words above |

So what the owner has not seen, by the carried list's section 2, is a model at war with the owner's
ship under the revised brief, "through to a parole asked by a model". A record of it since was not
found. A model that takes a prisoner still has no orders for parole or for landing one; no later
mend was found. It is carried fault 460 since 26 December, for gate 8c, whose walk has a model
commanding the other ship.

**Of the interim gate's items.** Fifteen items and two judgements (J1, the lee ports and the roll;
J2, a ship hove to that forereaches). No run of them as items was found, and no ruling on J1 or J2.
Both go to the owner, among the questions waiting, in the sittings of about nine (the lead, 26
December).
Items 9 and 10, the lead seated blind and at the director's seat, have kin in the lead's two plays
of 18 November, which were made alone and not with the owner.

**Of the sub-gates.** Fights, signals, convoys and squadrons were played (24 October, 25 to 27
October, 5 November; the folders of those dates under `docs/playtests/`). The six against six and its
measure: not found; it is now the lead's own measure, beside gate 8c's walk.

## Milestone 7's list, discharged

The list as it stood at the end of 24 November (the carried list at commit 86fa56d3). The page was
begun that morning with thirteen older faults; 14 and 15 were added the same day and are counted.
Faults numbered 16 and up came later, and are milestone 8's.

- **MENDED:** on the trunk, and where.
- **MOVED:** into milestone 8's backlog or later, under its number where it has one.
- **CLOSED:** neither mended nor moved: dropped, or found to be no fault.

**The owner's four** (section 1)

| Line | Kind | Where |
|---|---|---|
| 1. The first passage teaches the time's compression | MOVED | Carried fault 459. Placed by the owner with the player's first hours, after milestone 8 (decision 79) |
| 2. A game can be ended from the harbour | MENDED | Package 126, part one, 27 November, 7bc7de20 |
| 3. Fog comes on and clears over a time | MENDED | The same |
| 4. The game's own captain replaces a spar carried away | MENDED | Package 126, part two, 27 November, 1a55c9c2 |

**The ten not mended at the gate** (section 3)

| Line | Kind | Where |
|---|---|---|
| 1. Handed back in a fight, the cutter can lie aback for an hour | MOVED | Carried fault 452: gate 8c, with the fight's known faults |
| 2. `give chase` sets one course and does not follow | MOVED | Carried fault 453: gate 8c, with the same. Still so on 22 December (`docs/gates/gate-m8a.md`, "Known before you start") |
| 3. The first passage, begun without bracing up, lies aback a quarter of an hour | MOVED | Carried fault 454: after milestone 8, with the player's first hours. No later state found |
| 4. A game with a model seated loads by replay | MENDED | Its known causes, one by one: package 129, 29 November, af670a32 (carried fault 16); then faults 204 and 223, whose commits f260ba19 and 2c508488 reached the trunk by 1ff800cf, 26 December. **Inferred** from the history and the code: the two entries do not say they are mended, and nobody was found to have tried it since. Package 138's builder was asked on 26 December whether a case is left: **TRIED by it on the trunk the same day, no case found** in a game of today's (fourteen stations of two ships, 54 saves, all opened by the checkpoint). What still falls to a replay is by design: a checkpoint missing or not the save's, a load to an earlier tick, a stopped game, and fifteen older saves |
| 5. No road of news carries what far ships do | MOVED | Carried fault 455: after milestone 8, with the career study (package 92), whose brief has the news |
| 6. A privateer's or a merchantman's people are the ship file's | MOVED | Package 124, not begun: gate 8c |
| 7. The log read back is judged by where the player stands now; `fill away` ordered twice | MOVED | Package 122, not begun: gate 8c |
| 8. The studding-sail booms stand an hour of 32 knots | MOVED | Carried fault 456: gate 8d. It is the physics, and so the owner's. No measure of their wear found |
| 9. Leeway under reduced sail shrinks where the sources have it grow | MOVED | Carried fault 457: gate 8d. It is the physics, and so the owner's. Still so on 22 December (`gate-m8a.md`). The owner's note 11 on gate 8a asks for a trial of leeway; it waits for the owner (`docs/playtests/2026-12-24-owner-gate-notes/TRIAGE.md`) |
| 10. Six keys of the prize doctrine that nothing reads | MOVED | Carried fault 458: gate 8c, with the prize's work. Still so, read in the code on 26 December: two are named in comments, none is read |

**The older faults** (section 4; the numbers are the carried list's own)

| Fault | Kind | Where |
|---|---|---|
| 1. A waiting order says so in its reply alone | MENDED | Package 127, 27 November, 572133ac |
| 2. A failed tack logged "Tacked" | MENDED | Package 125, 28 November, 6790dd87 |
| 3. "Filled away" said of a ship going astern | MENDED | Package 127, 572133ac |
| 4. Plain-sail work sets a topsail in a gale | MENDED | Package 127, 572133ac |
| 5. A ship in stays cancels the player's take-in | CLOSED | Dropped: "could not be reproduced by a player's orders" (the carried list, after fault 23) |
| 6. The harbour keeps one game's doors into the next | MENDED | Package 126, part one, 7bc7de20 |
| 7. A dire strain warning held back by a lesser | MENDED | Package 127, 572133ac |
| 8. The smack's cast names a topsail that stays furled | MENDED | Package 127, 572133ac |
| 9. A waiting `set the topsail` never taken up | MENDED | Package 127, 572133ac |
| 10. Five ships draw a gun outside their side | MOVED | Fault 10: with the view. It is of the old view; the view's builder is asked whether the new one shows it, before the new view is made the default |
| 11. The merchant brig and the bilander never complete a tack in fifteen minutes | CLOSED | Package 125, 6790dd87, with nothing built: with sail set and one trim they come round 12 and 14 times of 15 |
| 12. `lie a-try` not taken under the game's captain | MENDED | Package 126, part two, 1a55c9c2 |
| 13. `clear for action` says the boats are towing when they are not | MENDED | Package 127, 572133ac |
| 14. The helm kept as for headway while she goes astern | MOVED | Fault 14: gate 8d, her handling. The sweep of 21 December tried it once and did not get it |
| 15. A boat stove by a shot can still be sent ashore | MOVED | Fault 15: package 151, people and boats, which is gate 8c's. The order still asks only whether she is lost or away, read in the code on 26 December |

**The count:**

| | Lines | MENDED | MOVED | CLOSED |
|---|---|---|---|---|
| The owner's four | 4 | 3 | 1 | 0 |
| The ten | 10 | 1 | 9 | 0 |
| The older faults | 15 | 10 | 3 | 2 |
| **All** | **29** | **14** | **13** | **2** |

**Of the thirteen moved,** each has a number and a place since 26 December. The lead
numbered eight of them that day, 452 to 459, and placed faults 10, 14 and 15; lines 6 and 7 of the
ten were already packages.

| Where | Lines |
|---|---|
| Gate 8c, the ship fights and is kept | The ten's 1 (452), 2 (453), 6 (package 124), 7 (package 122) and 10 (458); fault 15, with package 151 |
| Gate 8d, her people and her handling | The ten's 8 (456) and 9 (457), the physics and so the owner's; fault 14 |
| With the view, before the new one is the default (gate 8b) | Fault 10 |
| After milestone 8 | The owner's 1 (459) and the ten's 3 (454), with the player's first hours; the ten's 5 (455), with package 92 |

**The table is accepted by the lead, 26 December 2026, and given to the owner to read. With that,
milestone 7's list is discharged.** Faults found since are milestone 8's.

## What else was handed on, and where it stands

What the same page carried beside the list, and the milestone's packages that were not finished at
the closing.

| Handed on | State today |
|---|---|
| Package 125, the moment of the haul | Mended: 28 November, 6790dd87 |
| Package 90's ships | Merged: the *Diana*, 27 November, a9e0a3f7; the *Purísima Concepción*, 4 December, 9e116df9; the tartane, 10 December, f6345ce6; the polacre, 18 December, 74665df1; the xebec, 22 December, b09c0aed. Owed: the xebec's sweeps |
| 77, the fight's and damage control's evolutions | Open: approved, not launched. Gate 8c |
| 87, the warrant officers' stations | Open: not begun. Gate 8c |
| 78b, fine control of the sails, the gybe by hand | Open: not begun. Gate 8d |
| 60, steps 3 to 5 | Held at the owner's word. Gate 8d |
| 78a, sight across land | Open: placed with the player's first hours |
| 78, ships colliding | Dropped from the milestone by the owner, 10 November; "kept in the backlog archive for consideration", 24 December |
| 80, prizes and the continuation | Open in its row. The sweep of 21 December holds it overtaken by 74 and 117, but for cutting out by the boats, and proposed striking it; the owner agreed to "most" of the strikes on 24 December, and none was seen applied. **THE LEAD, 26 December, by the same reading as for 69 and 55 (one exception named, the collision package): STRUCK, but for cutting out by the boats, which goes to package 151, people and boats** |
| 91, the viewer's light and air | Open in its row. The sweep proposed striking it once the new view is in. **THE LEAD, 26 December, by the same reading: STRUCK on the day the new view is made the default, and not before** |
| 92, the career study; 123, the corsair; 103b, what play owns | Open: the world that moves and the career |
| 96, the deeper layer: a ship's configuration as one thing | Designed, not built. The same milestone |
| 99, the views by what a person knows | Held by the owner, 9 November. Placed with the first hours |
| 107, ports filled out; 112, step 3, the coarse seas | Not begun, at the owner's word |
| 108, a scenario from plain words | Not briefed |
| 110's three building packages | Wait for the owner's word |
| 106, the coast southward of the Canaries | Not begun, under the owner's hold |
| Milestone 7c, the data made true across 1792 to 1825 | Not begun |
| What 7b left | `docs/dev/M7b-CloseOut.md` |

## What milestone 7 left that is in no list today

| Left behind | Is it so? | Where it stands | Placing |
|---|---|---|---|
| Sub-gates 7a to 7d have no record | So: no page, run or verdict was found for any | The milestone closed at gate M7 | **AGREED:** gate M7 stood for all four |

**Found while drafting, and placed by the lead, 26 December:**

| Found | Placed |
|---|---|
| Eight lines of the list above that had no number | Carried faults 452 to 459 |
| Package 65b, the follow-up to the place's knowledge: booked at 65's close (`M7-WorkPackages.md`, "Package 65, steps 7 and 8"), in no row of its own and not on the carried list | After milestone 8, with the player's first hours |
| The orders a model wants for parole and for landing prisoners: in section 2 of the carried list, with no number | Carried fault 460, gate 8c |
| The interim gate's two judgements, J1 and J2: no ruling found | To the owner, in the sittings of about nine |
| The six against six and its measure | The lead's own measure, beside gate 8c's walk |

## Not found, and inferred

- **Not found:** a record for 7a to 7d (agreed: gate M7 stood for them); a run of the interim gate's
  items; a ruling on J1 or J2 (now put to the owner); the measure of six against six (now the lead's);
  a model asking parole of the owner (now in gate 8c's walk, with fault 460); a later state for the
  ten's lines 3 and 8; whether fault 10 shows in the new view (now asked of the view's builder). A
  gate for faults 10, 14 and 15 was not found either; the lead placed them on 26 December. Looked in:
  `docs/gates/`, `docs/playtests/`, the specification, the carried list, the sweep, the M7 package
  page (searched, not read through), and the history.
- **Inferred:** that the ten's line 4 is mended, from the history and the code (package 138's
  builder is asked). That its line 5 goes with package 92 was inferred, and is now the lead's placing.
