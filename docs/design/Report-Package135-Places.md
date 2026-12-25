# Package 135: the view from where a person stands (report)

The view's builder, 25 December 2026, for the lead and the owner: nudge 516, the deck view's places,
the boom and the tops, as one hash. It stands on the join of the seven and the four shoulds.

## In a line

The view from the deck is now from where you are in the ship: the quarterdeck, the forecastle, the
fore top or the masthead. The tops are drawn, and a ship with none says so.

![Six views: the schooner's quarterdeck, the frigate's and the polacre's forecastles, two fore tops
and the schooner's masthead](pictures/package135-places/from-where-he-stands.webp)

## What a player and a model see

| | Before | Now |
|---|---|---|
| "from the deck", wherever you stand | always the quarterdeck | where you stand, and the caption says where |
| gone below | the quarterdeck still | the view goes back to off her, and the button says "you are in the cabin: she is seen from the deck" |
| the schooner's quarterdeck | 0.08 m from the main boom | 1.3 m to windward of it |
| `go aloft` on the cutter, the smack, the xebecs, the polacres, the lugger and the tartanes | "went aloft into the tops" | "The Sherbourne has no tops. On deck she has the quarterdeck and the deck; aloft, her masthead is the lookout's." |
| a model at the lookout's station | sees from the quarterdeck | sees from the masthead, at the height it reports from |
| a frame filled by her own topsail | a grey picture and no word | "Her own canvas hides most of the horizon that way." |
| the lower masts of twelve ships | bare | their tops, 27 of them |

## A correction first

**What I told you of the view from aloft was wrong.** I had measured it with every square sail
aback. Under sail the fore top sees 0 to 60 % of what is ahead, 0 in the middle case, and not 90 to
100. The masthead sees 0 to 97 %, 12 in the middle, and not 68. The forecastle sees best ahead. The
owner's answer on the masthead was given with the wrong table before them. The new one is in
`docs/design/Proposal-DeckView-Places.md`, section 1. I found it by looking at the first pictures.

## Where the eye is

`ShipGL.placeEye`, for the page and a model's picture alike. The figures are judgement but for the
heights.

- **The quarterdeck:** as it was, at 1.65 m. Where a boom sweeps it at the height of a head, 1.3 m
  to the side away from the boom, held 0.6 m within her side. With the boom near amidships he keeps
  his side.
- **The deck is the forecastle.** He stands before the fore mast, or beside it where there is no
  room. Where her bows are higher than his head he is stepped up to look over them, as a man would
  on the bitts or the bowsprit's heel: on the brigs, the polacres and the xebecs among others.
- **The tops are the fore top,** at the rim from which her own sails hide less. He stays on a side
  while the other is little better. He is never before his own topsail when it is aback.
- **The masthead is the lookout's own place.** `lookout.masthead` works out the one height, and the
  mast, for the sightings and for the view. No ship's height moved: all 26 are pinned to the last
  figure as they were, and so is the height by which each is seen.
- **One function says where a person is:** `world/stands.py`. Package 151's record answers there
  when it comes, and the view changes by nothing but new names.

## The tops

![The frigate's main top from abaft, and from abeam with her topsail full before
it](pictures/package135-places/a-top.webp)

- **One key on a lower mast,** `top`: its height, its breadth and its length. The generator writes
  it for twelve ships and nothing else in any file moved.
- **The size** is Steel's rule (1794, vol. I, TOPS), which is Falconer's too: a third of the topmast
  athwart, and three quarters of that fore and aft. Steel gives it for tops in general, so one
  source serves the merchantmen.
- **The height** is the hounds, from the mast heads the files were made with. Every top falls 0.35
  to 1.31 m above its lower yard. The bilander's are where Gwyn's drawing has them. The
  hermaphrodite brig's fore top is Cobb's word. That the two schooners have one is judgement, from
  the hands their files station in it.
- **Drawn** in both views as a planked platform with its rim. The hole and the rail are not drawn.
- **Small and known:** with a topsail full, a sliver of the rim shows through its foot from ahead.
  In life the sail's foot is cut to clear it.

## Four faults of mine, mended

The tests found the first, and my own reading of the whole change the other three.

- **Saves of the topped ships loaded by replaying the whole game.** The checkpoint admits a list of
  names, and the top's was not on it. Four ships' own tests failed, and it is added.
- **A game saved before the tops would have been told a frigate has none.** An old save keeps her
  masts as they were. She now takes the tops her file gives when the save is loaded, as an old
  save's words of a rig are read again. Tried on real saves of the frigate, the schooner and the
  cutter, which rightly gets none.

- **The fore mast gone, the eye stayed in the air** where the fore top had been. The game now says
  which top is the foremost that stands, and the words follow: "from her main top".
- **A ship close aboard was counted as her own canvas,** 91 % of the horizon hidden for 85. It is
  measured with no other ship drawn.

`tests/test_rig_classing.py` held that no spar is pickled with a new key. It now holds that a top is
pickled where the file gives one and on no other spar. An empty top pickled, and a top lost in the
save, each fail it.

**Four lists that name what is served and filed now name the top and the stand,** and nothing else
in them moved. They are the fields of another ship's drawing, the payload's keys that are called a
"place", and what the physics reads of the brigs', the frigate's and the schooners' files. No force,
no gun and no hand reads a top.

## Tests

- `tests/test_deck_places.py`, new, 26: the stand, the refusals, the heights, the tops in the files,
  and the eye on all 21 ships under sail in two winds. Ten things put wrong with the eye, one at a
  time, each failed one of them.
- `tests/test_ship_gl_frame.py`: the page's caption and its button. `tests/test_picture_gl.py`: the
  words from the top, her own canvas, and each station's own place.

**Run, slow tests with them, on a cloud machine with Linux and Python 3.13:**

| What | Passed | Failed, and what of it |
|---|---|---|
| the drawing's geometry, the hulls, the payload, the ships in sight | 2,113 | 11: the lists above and the tops' own name in the drawing; mended, all pass |
| the ships' own files, the lookout, the places, what a person knows | 518 | 16: the checkpoint's list, and the pickle's test; mended, all pass |
| the other ship files, the parity rule | 2,078 | 1: the stand had no road declared on the station's side; declared, passes |
| the checkpoints, the replays, the primer and its in-world rule, the new tests | 1,381 | none |
| the people, the doors, the orders, the scenarios | 798 | 1: the cutter's list of places without tops; the test holds it now, passes |
| the tools' words, the agents, the desk | 509 | none |
| the whole view (`test_ship_gl*`) | 293 | 1 by the clock, below |
| the pictures, the page, the harbour, the browser plans | 147 | 1 by the clock, below |
| the known truths, their fast tier | 630 | 1: truth 7-284, carried fault 146 (this machine's Python) |
| the walk that goes aloft in a browser (truth 7-448), truths 7-453 and 7-459, and the tests mended last | 88 | none |
| 19 test files, those that read the whole tree among them, fast tier | 2,721 | none |

**The two that failed by the clock** ran beside four and five other runs. Alone on the machine both
pass. The picture of twelve ships stands close to its limit here, half the tool's wait of ten
seconds, and it did before this work:

| Tree | Six pictures, seconds | The two medians of three |
|---|---|---|
| the join, 7f56cdb0 | 4.02 to 5.16 | 5.04, 4.56 |
| the four shoulds, c7050235 | 3.94 to 4.86 | 4.72, 4.37 |
| the places | 4.20 to 4.64 | 4.43, 4.59 |

**Not run by me:** the whole suite, Windows, and the slow tier of the known truths but for truths
7-448, 7-453, 7-459 and 7-606.

**Tried without building anything:** this branch merges with no conflict over the trunk at
39535204b, the lead's first combined stage (289fc2a6) and package 138's tip (1976678f). Over the
second stage (7f960ecd) one place meets, in `docs/dev/TuningNotes.md`: a blank line against the
join's own section, and the section stays.

## What is not done

- **The captain who is also the master** (the schooner's) goes aloft by one record and stays on the
  quarterdeck by the other, as before. That fault goes to package 151.
- **`marines to the tops` is still taken on the xebec and the polacre-of-war,** which have none:
  "eight of the 38 sent aloft as marksmen". It counts in a fight's figures
  (`combat/small_arms.py`), so I found it and left it for the lead.
- The poop, the waist, the other tops and the time a climb takes are package 151's names and orders.
- The lookout's lower places on ten ships wait for the owner's word
  (`docs/design/Table-Lookouts.md`).
- Carried fault 146 stands (truth 7-284 on Python 3.13).
