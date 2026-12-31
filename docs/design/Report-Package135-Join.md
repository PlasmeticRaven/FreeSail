# Package 135: the viewer's seven joined (report)

The view's builder, 25 December 2026, for the lead: nudge 513's point 1. One join of seven pieces,
on the view pilots at 76163b37, which have the trunk at be8fab3c in them. Each piece is a merge of
its own, in the order below, with its commits whole, so that one can be left out and the join made
again without it.

## In a line

The seven stand together. Of the tests that reach them 6,419 passed, a few files counted twice. One
failed, a pace test run beside others, and it passes alone. The whole suite is still to be run.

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

**One test is the join's own,** since no piece had both the boat and an eye on deck: the boat's test
in `tests/test_ship_gl_boat.py` now looks from aboard too, over the taffrail. With the boat left at
the ship's heave it fails from both eyes, by 4 rows of pixels and by 27. From the quarterdeck itself
the frigate's stern hides the boat, as it would in life.

## 284: which of the two mends, held to an exact drawing

The first comparison asked one question only, whether a spar shows through a sail. For this report I
made a reference that works out each pixel's depth for itself, by the drawing's own rule, and held
both mends to it: 21 ships, their working sail set, 48 eyes in the orbit and 24 on deck. The table
counts the pixels where only one of the two is wrong.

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

## What was run

The join was made first on the pilots' 8e9a2144 and again on 76163b37. Reports and notes aside, the
second is the first with the pilots' four changed files and no other difference, so what those files
do not reach was not run twice.

| Tests, slow ones in | On | Passed |
|---|---|---|
| the view's geometry (`test_view_geometry`) | the first | 1,794 |
| the hulls, the rigs, the lateens and the boats: 20 files | the first | 1,901 |
| the served data, the view's actions, the ships in sight, the server: 9 files | the first | 365 |
| the coast, the islands, the credits, the guns' check: 6 files | the first | 126 |
| the range audit, the yards, the primer, the flags, the workflows: 9 files | the first | 1,448 |
| the pictures, the painter, the server, the doors' names, the ships in sight, the boat, the eye, the seaway | the second | 263 |
| the rest of the new view, the harbour, the page's keys and credits, the ships' particulars | the second | 499 |
| 256's page, alone | the second | 8 |
| the browser plans, alone | the second | 13 |
| the two pace tests of a picture, alone | the second | 2 |

The new view and the pages ran on the first as well: 416 passed. The pace test of a picture with
twelve ships failed there, beside three other runs, at 5.4 s against its bound of 5.

**What a picture costs now.** With twelve ships and no graphics card, in three rounds by turns, the
join took 3.8, 3.9 and 3.9 s, and the pilots' own hash 3.5, 3.7 and 3.5. The xebec piece is the
likely cause: every ship's side plates now meet at their seams, which is 27% more triangles over
eight ships tried.

**Not run by me:** `test_laid_afloat`, two hours of physics, which my own time limit cut short with
no failure up to there; the whole suite; Windows; the long days. Carried fault 146 stands (truth
7-284 on Python 3.13).