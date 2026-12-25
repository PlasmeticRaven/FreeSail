# Package 135: the viewer's seven joined (report)

The view's builder, 25 December 2026, for the lead: nudge 513's point 1.

**Branch** `pkg-135-join`. **To take: 6e810da1.** One join of seven pieces, with the trunk at
7e5ae56e in it (the view pilots, St Malo, Dartmouth, stages 1 and 2), and 907a22c6, the mend of
who is in a model's picture, on the trunk since at 10afb4b7. It holds all of the trunk's code:
laid on it, no file of code or test differs from what was run here. Each piece is a merge of its
own, in the order below, with its commits whole.

## In a line

The seven stand together on today's trunk. Its 84 files of tests pass whole, 6,880 tests, and so
do the page, the browser plans and the pace, each alone. Its check is green on Linux and on
Windows.

## The table

| | Piece | Its commits | Its tests | What a player sees |
|---|---|---|---|---|
| 1 | 256, the page keeps to the present | 2bac0093, with the trunk to daca85ca | `test_page_present`, `test_ship_gl`, the browser plans | on a slow machine the page shows the game as it is now, and a hold shows in seconds |
| 2 | 260, part A, the sea aboard any ship followed | 9dd5324b | `test_seaway_aboard`, `test_seaway` | aboard another ship the sea is drawn, and she rolls and heaves on it |
| 3 | 254, the lugs on their raked masts | b4d94bf2 to da1d884e | `test_view_geometry`, `test_ship_gl_lateen` | the lugger's lugs and the bilander's settee hang clear of their masts |
| 4 | 246, the xebec (items 1, 4's band and 5) | 21f6a07e, aeae0267, 9b53506b, 7bc5f762 | `test_view_geometry`, `test_ship_gl_plates` | her mizen yard swings over the rail; the pale specks on every ship's dark side are gone |
| 5 | 86 and 246's fourth item, the bows | 7b1355c8 | `test_hull_form`, `test_profiles`, `test_ships_in_sight`, `test_view_geometry` | the polacre's bowsprit comes through her stem; the xebec has her long beak |
| 6 | 253, her boat astern | 4cd96101, with the trunk to 90683aa2 | `test_ship_gl_boat`, `test_view_geometry` | veer the boat astern and she is drawn there, towing |
| 7 | 284, what runs past the eye | d4720be3 | `test_ship_gl_eye`, and the pilots' test of 72 ways | with the wheel right in, no sail or side goes missing |
| | words alone: the deck view's proposal, the table of lookouts | d098fb5a to 64c573fb, and the join's own | none | nothing |

**One reader each by its own commits, and two for the bows,** as ruled. Nothing in the seven is of
the shared core.

## What joining changed

Git found conflicts in three code files. The rest joined by itself, the painter's files among it.

| File | Pieces | How it was settled |
|---|---|---|
| `client/projection.js` | the xebec and the bows | each adds constants at the same spot: both kept |
| `client/shipgl.js` | the boat, then 284, with the pilots | by hand: the boat's `world`, the pilots' `uInside` and `place`, 284's `onEye` with its comment reworded for the deck |
| `tests/conftest.py` | the boat and 256 | both names kept |

**For the join's reader, look hardest at** `world`, `onEye` and `place` in `client/shipgl.js`.

**One test is the join's own,** since no piece had both the boat and an eye on deck: the boat's
test in `tests/test_ship_gl_boat.py` now looks from aboard too, over the taffrail. With the boat
left at the ship's heave it fails from both eyes, by 4 rows of pixels and by 27. From the
quarterdeck itself the frigate's stern hides the boat, as it would in life.

## 284: which of the two mends, held to an exact drawing

The first comparison asked one question only, whether a spar shows through a sail. For this report
I made a reference that works out each pixel's depth for itself, by the drawing's own rule, and
held both mends to it: 21 ships, their working sail set, 48 eyes in the orbit and 24 on deck. The
table counts the pixels where only one of the two is wrong.

| | Pixels | Only 7a04c070 wrong | Only d4720be3 wrong |
|---|---|---|---|
| the orbit, the wheel at or near its nearest | 36.3 million | 50,166 | 2,289 |
| from the deck | 18.1 million | 7,180 | 1,786 |

So d4720be3 stands. **It is not exact:** close to the eye a yard can be half covered by its own
sail's edge line, as on the bilander below. The exact drawing costs the graphics card its quickest
way of dropping hidden pixels, so I leave it.

![Two views in the orbit with the wheel right in, each drawn three ways: by 7a04c070, by d4720be3
and exactly. On the three-decker the eye is against a spar, which the first loses. On the bilander
the second half covers a yard that should be covered only near the
eye](pictures/package135-join/two-mends-beside-the-exact-drawing.webp)

## What was run on it

| Tests, slow ones in | How it ended |
|---|---|
| the view's geometry, the hulls, rigs, lateens and boats; the served data, the view's actions, the ships in sight, the server; the coast, the flags, the primer, the doors' names; the whole of the new view, the pictures, the harbour, the page's keys and credits; the guards that read the whole tree; and the console, the squadrons, the bridge, the heights and the measuring: 84 files | 6,880 passed |
| 256's page, alone | 8 passed |
| the browser plans, alone | 13 passed |
| the picture's budget (1.5 s), alone | passed |
| its one check, with Windows (run 51845289193) | all six shards green: on Linux 3,938, 4,066 and 5,037 passed, on Windows 3,937, 4,066 and 5,035 |
| lint and format | clean |

The same files had passed on the join with the trunk at 26809f6c in it: 6,872.

**The one conflict with the trunk** was `docs/dev/TuningNotes.md`, two additions at one place:
both kept. `tests/conftest.py` joined by itself. No other file was changed on both sides.

**What a picture costs.** With twelve ships and no graphics card, in three rounds by turns, the
join took 4.7, 4.2 and 4.2 s, and the trunk (10afb4b7) 4.0, 4.3 and 3.9, for a limit of 5. The
xebec piece is the likely cause: every ship's side plates now meet at their seams, which is 27%
more triangles over eight ships tried.

**Not run by me:** the whole suite; Windows, but by the one check; the long days; and
`test_laid_afloat`, two hours of physics, which my own time limit cut short with no failure up to
there. Carried fault 146 stands (truth 7-284 on Python 3.13).
