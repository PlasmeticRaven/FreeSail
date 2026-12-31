# Package 135: a ship in a model's picture, and said not to be in it (nudge 626)

**Branch** `pkg-135-inframe`. **To take: 907a22c6,** two commits over 26809f6c: e2854094, a fault
found on the way, and 907a22c6, the cure.

## The cause, in a sentence

A browser that has drawn nothing before on its machine gives the page the first copy it made of
the WebGL canvas again and again, so the page compared six copies of one drawing, found no
difference with the brig or without her, and told the model that a ship who is in the picture
"cannot be made out in it".

**The picture was right.** Only the telling was wrong.

## What the page told on a red picture

The pilots' first picture, asked twenty times over on one fresh Windows machine of the cloud, with
all of it kept (nudge 643's leave; run 51818903468, 5784addf). The first time was red, and the
nine after it green. (My loop then stopped by a slip of its own.)

| | The first time | The nine after |
|---|---|---|
| how strong her mark | **0** | 623,727 |
| the page's copies of its drawings | six, **all the first to the last byte** | each as it was drawn |
| the WebGL itself, asked at the end | the last drawing, as it should be | the same |
| the brig in the picture kept | yes, 130 pixels of her | yes, the same 130 in each of the three kept |
| the words | "she lies that way and cannot be made out in it, so small or so faint" | "is in the picture" |

**It is the cold machine that brings it.** In both red checks this was the first test on its
machine to draw in a browser. Where another picture test came first, all after it were right. In
the second run below, on four more fresh machines, the copy was stale on every one. A machine
whose browser has drawn before doesn't show it: the ship session had her in 62 pictures of 62 on
such a one, by the card, by SwiftShader and by WARP.

**Why the browser does it I don't know.** It says of itself that its graphics process never
crashed.

## My first cause was wrong

I first took it for a drawing lost on the way, and pushed e2854094 for that. Its check was red by
the same test. A lost drawing gives the same words, but an empty picture, and this one was not
empty.

## The mend

- **The page reads its drawings from the WebGL itself** (`ShipGL.pixelsOf`), and no longer through
  a copy the browser makes. On that red picture the WebGL itself was right.
- **No threshold and no answer moves.** Where the copies were good, the new reading is the same to
  the last byte: 19 drawings of six pictures laid side by side.
- **It costs** about 50 to 100 ms of the 1.45 s a picture asked by a seat takes here.

**Tried on four fresh Windows machines** (nudge 644's leave; run 51820856810, 6fa8fb81), the page
reading the old way as well, to lay beside the new:

| Machine | The browser's second copy of the first picture | What the mended page said of her |
|---|---|---|
| three kept busy, one quiet | wrong by 432 bytes on each: the brig, whole | in the picture, 623,727, on each |

So the old page would have been red on all four, and the new one was right on all four. The
scratch branch is `pkg-135-probe`, merged nowhere. One of the three runs allowed is unused.

## The other commit, e2854094

A real fault, met in looking for this one, and not the cure. If the browser's graphics process
dies while a picture is drawn, the page isn't told until its task ends, and a model was handed an
empty sea as its picture. I killed that process here to see it. The page now asks once the picture
is read whether its canvas held the drawing, and if not:

- it draws the picture again, once, where there is time;
- else it gives today's picture, as where the browser has no WebGL2;
- and for a picture from her deck, or of a thing in sight, it gives none, in words.

The two stand together: the second reads the drawing, and the first makes sure there was one.

## The tests

| Test | What it holds |
|---|---|
| `test_who_is_in_a_picture_is_told_from_the_drawing_and_not_from_a_copy_of_it` (new) | the page is given the first copy for ever, and says the same of her: in it from one side, not from the other |
| `test_the_pictures_of_the_pilots_are_drawn_and_have_the_brig` (mended) | nothing given up. It looks for the brig in the picture's own pixels first, and only then at what the page says; its floor is of the view alone; and a failure says all that the page counted and which browser drew |
| `test_a_picture_whose_drawing_was_lost_is_drawn_again_and_not_told_of` (new) | a drawing lost at each of five moments |
| `test_a_picture_lost_past_mending_is_todays_or_from_her_deck_none` (new) | lost twice, and lost with no time for another |

**Planted faults, each found on 907a22c6:** the page reading through a copy again (by the first
test); and eight in the lost drawing's mend (by the last two).

## Files

`client/painter.js`, `client/shipgl.js`, `tests/test_picture_gl.py`, `docs/dev/TuningNotes.md`.

## What was run on 907a22c6

| What | How it ended |
|---|---|
| its own file, the pictures, the painter, every `test_ship_gl*`, the page's keys and credits, the view's payload, the in-world words, the workflows, `test_conftest_lists`, `test_extra_stores` | 409 passed |
| the picture's budget (1.5 s), alone | passed; the median 0.84 and 0.85 s, against 0.84 and 0.86 s on 26809f6c |
| the browser plans (`test_browser_probe --slow`), alone | 13 passed |
| the guards that read the whole tree (`test_range_audit`, `test_lateen_whole`, `test_knowledge`, `test_replay`, `test_driver`, `test_token_doors`, `test_one_arithmetic`, `test_hull_form`, `test_profile`), the harbour and the server | 1,351 passed |
| its one check, with Windows (run 51821909418) | all six shards green. On Windows the pilots' test was again the first on its machine to draw, where it had failed twice, and passed |
| lint and format | clean |

**Not run:** the whole suite, the long days and `test_laid_afloat` (nothing of the game's own
changes). Carried fault 146 stands: truth 7-284 fails on this machine's Python 3.13.

## Beside it, the same on the trunk, and not built

- **Where the browser has no WebGL2 at all, a picture asked from her deck is today's, seen from
  off her, under the words "What is seen from her deck".** One condition mends it, the one
  e2854094 has for a lost drawing.
- **The tests' skip and the painter look for a browser differently.** With no browser of
  Playwright's the other browser tests skip, while the painter's draw by the machine's own. That
  is as meant, and it is how this was found.

## For the readers

Two, since a test is mended (nudge 284). No core file is touched. The places to look hardest:
`pixelsOf` in `client/shipgl.js`, and `afterALoss` in `client/painter.js`, that no road through it
gives a picture under the words of another.
