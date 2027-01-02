# Carried fault 569: a captain's glass turned afresh at every mark

Found by package 134's builder on 1 January 2027, looking for why its first try at carried fault 500 lost two frigates off Brest that the trunk brings in. Built on the trunk of that day, and named above its code tip 24bb47386.

## In brief

- **The fault.** A captain on passage has a book of orders, and some of them go by the glass: "every glass, take a bearing of the land; take a fix". The book is written again at every mark of his track, because one of its orders names the mark. Every glass in it was turned afresh with it.
- **What it did.** Where the marks lie ten or twenty minutes apart, which is a port's approach, no glass ever ran out. A frigate coming in upon Brest took no bearing and no fix from 3,420 to 6,237 seconds, 47 minutes, with the flood setting her along. Her account was three quarters of a mile out at the shoals.
- **The mend,** six lines in `Captain._reload_leg_book` (`freesail/world/captains.py`): an order that is the same on the new leg keeps its glass; an order new to the leg, such as the one that names the mark, begins afresh.
- **What it does at Brest.** Of 32 frigates sailed in, 16 come to anchor where 12 did, and 7 take the ground where 12 did (section 2).
- **It must not merge alone.** Two of the 32 take the ground with it that the trunk keeps afloat. Both come in with carried fault 500 above it, which is named apart and merged with it (section 2).
- **What moves:** every passage of more than one leg. Six pinned days, in section 3. One of them loses a schooner at Falmouth that the trunk keeps, on a track of the port's that is laid over a rock: carried fault 566.

## 1. The rule

| An order of the captain's book | Old, at a new mark | New |
|---|---|---|
| the same words on the new leg ("every glass, take a bearing of the land; take a fix"; "every glass, trim the sheets"; the lead in pilot water) | a whole new glass | the glass it had runs on |
| one that names the mark ("every hour, shape a course for ...") | a whole new glass | the same: a whole new glass, since it is a new order |
| one that goes by an event, not the glass | written again | written again |

**What is kept of the old.** One road only is changed, the writing again of the same state's book for a new leg. A change of state (on passage to beating and back, each with a book of its own) still turns every glass afresh, as before.

## 2. Brest, 32 ships

The 36-gun frigate under her own captain, from 48° 15.8' N, 4° 51' W, bound for Brest, 14 June 1805; a steady wind of 15 knots; seed 7. Eight hours of the day by four winds (S, SW, W, NW), each sailed three hours and a half. A ship is counted by what befell her first.

| | The trunk | With 569 | With 569 and 500 |
|---|---|---|---|
| came to anchor | 12 | 16 | 20 |
| still at sea | 8 | 9 | 6 |
| took the ground | 12 | 7 | 6 |
| anchored within a mile of the road | 2 | 3 | 13 |

**Why it may not merge alone.** Two ships that the trunk leaves afloat take the ground with 569:

| Ship | The trunk | With 569 | With 569 and 500 |
|---|---|---|---|
| 03:00, wind S | anchored, 1.59 miles from the road | aground coming to an anchor, 6,674 s | anchored, 0.18 of a mile from the road |
| 15:00, wind NW | at sea | aground in the Goulet, 8,761 s | anchored in the bay, 11,954 s |

Her account is truer with 569, so she goes farther in. There she meets the next fault: a mark struck off two miles short of it, and a course laid over the shoal that the mark is there to clear. That is carried fault 500.

**The six that are left with both** are carried fault 567 (four of them: the lookout cries "close ahead" and the captain holds his course), 374 (one), and one put about by her own book on to the tack that stands in.

## 3. What moves

Six pinned days move, all on Linux. What they have in common: the sheets are trimmed and the bearings taken by the glass from the first leg on, and not a whole glass after each mark.

| The day | Old | New | Why the new is the truer |
|---|---|---|---|
| **The merchant runs for the road in thick weather** (`test_captain_trials.py`) | at anchor 12,540 s, in port 12,900; anchor let go 12,850 in 13 fathoms; 430 lines, `721994a9550babff` | 12,000, 12,360; 12,310 in nine and a half; 469 lines, `7211ba164fad0f37` | The hand lead is hove every ten minutes across the mark passed at 1,380 s, as his orders say. No ground touched on either. **One thing is worse:** at 3,900 s, in fog, he brings her to for the deep-sea lead and goes without it. The hand lead falls in that same second, and he takes its "No bottom at twenty fathoms" for the cast he wanted. That is carried fault 602, the trunk's own, which this hash brings out (section 6). |
| **The same day as a trial of the regatta** (`landfall-haze`) | ended at 12,900 s | 12,360 | The same. |
| **The schooner on an intent alone, seed 7** (`test_known_truths.py`) | beating 23,340 s, on passage 28,020, in port 110,460; pilot aboard 108,480; anchored 110,430 in ten fathoms; 2,104 lines, `a49527a213ef77e4` | 23,160, 27,840, 112,260; 110,940; 112,233 in twelve and a half; 2,162 lines, `76ff503d78afcd41` | 41 fixes for 35 and 55 bearings for 48. She makes the same voyage to the same road, half an hour later. |
| **The squadron's promotion, truth 7-155, the crewed half** | sailed at seed 7 | sailed at seed 3, the bound the same | See below. |
| **Coming to anchor in a tideway** (`anchor-tideway`) | on the Penwin and the Vaze at 7,621 s, got off; in irons off the Manacles to the trial's end | clears them; on the Black Rock at 28,981 s, and **lost** | See below. |
| **Falmouth to Lisbon** (`long-passage`) | not finished; 8.9 miles to go in a band, one grounding | not finished; 13.2 miles to go, four groundings; pinned as a state | The lead's ruling of 1 January: she arrives, or she does not. She does not, by carried fault 566. |

**The schooner lost at Falmouth is worse off than on the trunk,** and the cause is not in this hash. She clears the rocks that stopped her on the trunk, beats up to the harbour, and goes in by the port's own track. That track runs from the outer road straight to Carrick Road, 87 metres from the middle of the Black Rock, which is a hundred metres in extent and covers at half tide. With one mark laid in the eastern channel (50° 08.8' N, 5° 01.5' W, in a scratch copy) the same ship on the same code is in port at 29,220 s and never touches. That is carried fault 566's, and the chart's. Carried faults 500 and 567 do not change her day by a line. On the trunk a ship that gets so far has a pilot, and he warns of the rock right ahead. This one had none: he hailed her while she was beating, and the captain's book for beating does not answer him, on the trunk either.

**The squadron, truth 7-155.** The truth says that at 7,200 s every ship is within a cable and a half of her station. Its assertion and its bound stand. The crewed half is now sailed at another seed, for a fault that the trunk has too: a cutter ahead of her station has nothing left to shorten, and runs up past her commodore. The worst of the three ships at 7,200 s, in cables from her station:

| Seed | 1 | 2 | 3 | 4 | 5 | 7 |
|---|---|---|---|---|---|---|
| The trunk | 0.47 | 1.21 | 0.43 | 13.2 | 9.45 | 0.75 |
| With 569 | 0.62 | 1.4 | 0.44 | 9.65 | 0.49 | 1.67 |

At seed 7 the commodore trims her sheets at 1,860 s for 2,160, and the cutter is 31 metres outside the bound. This hash's reader sailed twelve seeds: over the bound are 4, 5, 8 and 11 on the trunk, and 4, 7, 8, 10 and 11 with 569, the cutter every time. When that fault is mended the truth is to be sailed at seeds 3, 4, 5, 7, 8, 10 and 11, all within the bound.

**Falmouth's mark is laid since,** in a hash of the chart's that merges in the same stage: 50° 08.54' N, 5° 01.50' W, on the leading line.

**Not measured here: Windows.** The schooner's figures for Windows are the old ones, and are to be read from the daily run there.

## 4. Saves

A save made on the trunk in the middle of a leg (the frigate off Brest, 5,400 s, making for the last of the track's marks before the road), opened with 569:

| Opened by | What comes through |
|---|---|
| its checkpoint | The same book and the same glasses, to the second. The game says that the save was written by another build. Sailed on to 7,200 s her log is the trunk's own, 275 lines, `f9bf69c223abe75a`. |
| its replay | The replay parts from the game as it was played, and says so: "Its replay parted from the game as it was played between Middle watch (03:46), tick 2814, and Middle watch (03:50), tick 3000. From there the Amazon's log is another game's." |

A book loaded before the mend holds the trunk's glasses, and keeps them over the next mark from then on. No save's form is changed.

## 5. What was run

On Linux, Python 3.11, on the trunk's code tip 24bb47386 with this hash above it, except where said.

| What | Result |
|---|---|
| The known truths that sail a captain (67 tests), with the squadrons, crews, ports, replay, checkpoint, letters, bilander and Neufchatel tests that do: 94 tests and two more, slow tier in | 94 passed; the two that failed are the schooner's and truth 7-155 above, and pass with their pins laid again |
| The captains' trials, the captains, the brains, the prize sailed home, the regatta, slow tier in (on the merge before, be0302cb0) | 173 passed; the one that failed is the thick weather day above, and passes now |
| The rules captain's trials in `tests/test_trials_144.py`, all 14 | 11 passed; the three that failed are above. Two pass now. The long passage takes an hour: its new pins were tried on the row that it had written, and hold |
| `tests/test_captains.py`, the fast tier, last | 43 passed (its 12 slow ones passed on the merge before) |
| The guards that read the whole tree, by name | 38 passed |
| `ruff check .`, `ruff format --check .` | clean |

**Not run:** the rest of the known truths, about 200 tests, which I left out as sailing no rules captain on a passage by their names and words, and the whole suite. They are left to the stage's run. Nothing was run on Windows.

**Its own test** is `test_an_order_that_is_the_same_on_the_new_leg_keeps_its_glass` in `tests/test_captains.py`. It fails without the mend.

## 6. Found on the way, and not touched

- **A change of state still turns every glass afresh.** A captain who goes from "on passage" to "beating" and back has two books, and each is loaded new. A ship beating in may still go an hour between fixes if she changes state often. It is the same on the trunk.
- **One lead taken for the other: carried fault 602.** A captain who has brought her to for the deep-sea lead fills away at the first cast reported, and the book's hand lead ("No bottom at twenty fathoms") is taken for it. It is the same on the trunk. The merchant's day in thick weather now shows it, since her hand lead falls due in that very second.
- **The pilot's hail is not answered by a captain who is beating: carried fault 598.** The order that answers it is in the book for a passage and not in the one for beating. His cutter bears away, and no other comes for six hours.
- **A ship ahead of her station with nothing left to shorten runs past her commodore: carried fault 597** (section 3). It is mended with carried fault 492's pace.
- **By three hours the line is three and a half cables out and more, and the consorts say "in station": carried fault 609,** found by this hash's reader on both trees at twelve seeds.
