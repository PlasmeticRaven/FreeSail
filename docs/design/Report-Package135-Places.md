# Package 135: the view from where a person stands (report)

The view's builder, 26 December 2026, for the lead and the owner: nudge 516, the deck view's
places, the boom and the tops, as one hash.

**Branch** `pkg-135-places`. **To take: 8d12cb74,** for the stage after the fifth. 46fcda62 and
6ba57cb6 are not to be taken by themselves. In it, from below:

| Commit | What it is |
|---|---|
| 46fcda62 | the places, the boom and the tops |
| 3f56e5ee | a mend of my own fault in their words (below) |
| 6ba57cb6 | the picture a model has by default (the owner on carried fault 278, nudge 750) |
| aa229be6 | the reader's must on that (nudge 761) |
| 01522a83 | the reader's should (nudge 762) |
| fbf7e3ec | ca2cb405 taken in: the shoulds' hash as the fifth stage has it, and so the trunk with its third stage (0335b5bf) |
| 8d12cb74 | one line in `tools/checkpoint_names.py`: the class that says where a person stands is ruled on, and is in no checkpoint |

**Read** by the view's reader, who passed 46fcda62's part, found a must and a should in 6ba57cb6,
and passed the whole; and passed by package 138's builder (nudge 773).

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
aback. Under sail the fore top sees 0 to 60 % of what is ahead, 0 in the middle case, and not 90
to 100. The masthead sees 0 to 97 %, 12 in the middle, and not 68. The forecastle sees best ahead.
The owner's answer on the masthead was given with the wrong table before them. The new one is in
`docs/design/Proposal-DeckView-Places.md`, section 1. I found it by looking at the first pictures.

## The picture a model has when it says no more

The owner, 26 December, as relayed: "From the deck as default, orbit available and described in
the order description."

![Two pictures of one moment: what the captain sees from the quarterdeck with no word more, and the
ship herself by the orbit](pictures/package135-places/by-default-and-by-the-orbit.webp)

| `ship_view` asked with | In a game that draws the deck (`--picture orbit`) | In the plain game, or `webgl` |
|---|---|---|
| nothing | from where the station stands, looking ahead; before, the ship from off her | the ship from off her, as before |
| `facing='90'` | the same, looking to starboard; before, the ship from her starboard beam | the ship from her starboard beam, as before |
| `orbit='yes'` | the ship herself from off her | the same as with nothing |
| `focused_on`, `glass` | from where it stands, through the glass; with the orbit, past the ship and no glass | refused in words, as before |

- **The order's description says it,** and that not every game draws the deck: one description
  serves all three kinds of game, and it is true in each. With what it takes it is 473 tokens by
  the game's own measure, for 420.
- **Where the deck cannot be drawn** (no WebGL2 on the machine, or its drawing lost twice), one
  who asked for nothing more is shown the ship from off her, by the plain picture, and is told:
  "What is seen from her deck could not be drawn, so she is shown from off her." One who asked by
  name for the deck, for a thing to look at or for the glass is refused, and told to ask with
  `orbit`. This was the reader's must: 6ba57cb6 gave no picture at all there.
- **What it costs then.** The game's lock is held 0.2 s more for the second drawing: 0.6 s in all
  with no WebGL2, 1.1 s with the drawing lost twice, where a good picture takes 1.5 s. At the
  worst its two limits allow 10 s and then 5 s.
- **The plain game is as it was,** until the new view is made the default (agreed by the lead,
  nudge 756).
- **`from_deck` is offered no more and answered still.** A saved game's shelved picture names the
  call that made it. One that named a `facing` alone now looks that way from the deck.
- **`leeward` from the deck looks to leeward.** It looked ahead.
- **Her own canvas "hides nearly the whole of the horizon",** and is never said to hide the whole.
  That was the reader's should: a brig stood in the gap at the edge.
- **From a boat** she is seen from the boat, as before.
- **For a director nothing changes.** It stands on no deck, is offered no `ship_view`, and is
  refused in words if it asks. Its picture is the player's chart.
- **A station with nobody in it** sees from its own post: the lookout's is the masthead.

## A fault of mine, found by that piece's test

In 46fcda62 a model on deck that looked at a ship was told "What is seen [899.07, 837.99], looking
at a merchant brig": her place in metres, ahead and to starboard, where the words should say "from
her deck". It is untrue, and nearer than a model may know her. One name was used twice in
`_aimed`. The picture was right, and so were the words of a mark. My test and the check asked only
that the words have "through the glass" in them. Now
`test_a_thing_looked_at_is_said_to_be_seen_from_where_he_stands` has them whole, from the four
places, of a ship and of a mark; its four of a ship fail on the old form.

## Where the eye is

`ShipGL.placeEye`, for the page and a model's picture alike. The figures are judgement but for the
heights.

- **The quarterdeck:** as it was, at 1.65 m. Where a boom sweeps it at the height of a head, 1.3 m
  to the side away from the boom, held 0.6 m within her side. With the boom near amidships he
  keeps his side.
- **The deck is the forecastle.** He stands before the fore mast, or beside it where there is no
  room. Where her bows are higher than his head he is stepped up to look over them, as a man would
  on the bitts or the bowsprit's heel: on the brigs, the polacres and the xebecs among others.
- **The tops are the fore top,** at the rim from which her own sails hide less. He stays on a side
  while the other is little better. He is never before his own topsail when it is aback.
- **The masthead is the lookout's own place.** `lookout.masthead` works out the one height, and
  the mast, for the sightings and for the view. No ship's height moved: all 26 are pinned to the
  last figure as they were, and so is the height by which each is seen. Which heights do move is
  the next hash's (below).
- **One function says where a person is:** `world/stands.py`. Package 151's record answers there
  when it comes, and the view changes by nothing but new names.

## The tops

![The frigate's main top from abaft, and from abeam with her topsail full before
it](pictures/package135-places/a-top.webp)

- **One key on a lower mast,** `top`: its height, its breadth and its length. The generator writes
  it for twelve ships and nothing else in any file moved.
- **The size** is Steel's rule (1794, vol. I, TOPS), which is Falconer's too: a third of the
  topmast athwart, and three quarters of that fore and aft. Steel gives it for tops in general, so
  one source serves the merchantmen.
- **The height** is the hounds, from the mast heads the files were made with. Every top falls 0.35
  to 1.31 m above its lower yard. The bilander's are where Gwyn's drawing has them. The
  hermaphrodite brig's fore top is Cobb's word. That the two schooners have one is judgement, from
  the hands their files station in it.
- **Drawn** in both views as a planked platform with its rim. The hole and the rail are not drawn.
- **Small and known:** with a topsail full, a sliver of the rim shows through its foot from ahead.
  In life the sail's foot is cut to clear it.

## Four faults of mine, mended

The tests found the first, and my own reading of the whole change the other three.

- **Saves of the topped ships loaded by replaying the whole game.** The checkpoint admits a list
  of names, and the top's was not on it. Four ships' own tests failed, and it is added.
- **A game saved before the tops would have been told a frigate has none.** An old save keeps her
  masts as they were. She now takes the tops her file gives when the save is loaded, as an old
  save's words of a rig are read again. Tried on real saves of the frigate, the schooner and the
  cutter, which rightly gets none.

- **The fore mast gone, the eye stayed in the air** where the fore top had been. The game now says
  which top is the foremost that stands, and the words follow: "from her main top".
- **A ship close aboard was counted as her own canvas,** 91 % of the horizon hidden for 85. It is
  measured with no other ship drawn.

`tests/test_rig_classing.py` held that no spar is pickled with a new key. It now holds that a top
is pickled where the file gives one and on no other spar. An empty top pickled, and a top lost in
the save, each fail it.

**Four lists that name what is served and filed now name the top and the stand,** and nothing else
in them moved. They are the fields of another ship's drawing, the payload's keys that are called a
"place", and what the physics reads of the brigs', the frigate's and the schooners' files. No
force, no gun and no hand reads a top.

## The masthead, by the owner's word

The owner was told how much her own canvas hides from there, and answered (V-g67, as the ship
session relayed it): "I think we should go with the lookout's place, as putting the camera
somewhere no one could stand probably won't read right. If the view is blocked, that's fine, as
long as it would be in real life. On a ship where the lookout would be able to climb higher, they
should, like on the larger ships, depending on where they would have ever stood historically. I
imagine a lookout might have had an expected place, but also could climb higher if necessary."

- **This hash is that answer** but for the heights: the view is from the lookout's place, and the
  words say when her canvas hides it.
- **The heights are a hash of their own after it,** by the lead's ruling (nudge 698): the ten that
  come down, and any ship for which a source has a lookout higher. The view follows, since it
  reads the one height.

## Tests

- `tests/test_deck_places.py`, new, 26: the stand, the refusals, the heights, the tops in the
  files, old saves, and the eye on all 21 ships under sail in two winds. Ten things put wrong with
  the eye, one at a time, each failed one of them.
- `tests/test_ship_gl_frame.py`, one more: the page's caption and its button.
  `tests/test_picture_gl.py`, three more: the words from the top, her own canvas, and each
  station's own place.
- **Eight old test files changed,** each because the ships have tops now, and none lets more
  through: `test_helm_kind` (the cutter's places without tops), `test_hull_brig`,
  `test_hull_frigate` and `test_hull_schooner` (the top is named beside the keys no force reads),
  `test_rig_classing` (above), `test_ships_in_sight` and `test_view_payload` (the new keys are
  listed), and `test_parity` has the stand's road declared.

**Run here, slow tests with them, on a cloud machine with Linux and Python 3.13.** The branch took
in the shoulds and their readers' mends one by one, so the runs are said by what was in it. After
240bfdc0 only a model's words about a picture changed, and their tests.

| On the places with | What | How it ended |
|---|---|---|
| the join and the shoulds | the whole view, the pictures, the page's keys, the ship files, the saves, the doors, the primer | 4,242 passed |
| the same | the harbour, the guards that read the whole tree, the lateen ships, the captains, the squadrons | 1,640 passed |
| 240bfdc0 | the whole view, the pictures, the page's keys, the harbour, the sea, the new tests | 622 passed |
| 240bfdc0 | the picture's budget (1.5 s); the page that keeps to the present; the browser plans; each alone | 1, 8 and 13 passed |
| 240bfdc0 | the guards that read the whole tree | 1,216 passed |
| 77f9816b | the saves, the replays, the people, the orders, the lookout, the scenarios, the agents | 1,749 passed, 1 expected failure |
| 17d7f044, which is 46fcda62 | the new tests, the pictures' words | 84 passed |
| 46fcda62 | the clock's fault, with its page; the sails' keys at every door | 72 and 6 passed |
| 46fcda62 | **the known truths, all of them but the 13 on pace** | 902 passed, 8 expected failures, 1 failed: truth 7-284, carried fault 146 (this machine's Python) |
| 46fcda62 | 32 more files that the changed ships and doors reach | 1,355 passed, 1 expected failure |
| 46fcda62 | the trials of what a station is told, `test_trials_144`, whole (rule 9) | 98 passed |
| 46fcda62 | its check, with Windows (run 51886742792) | below, shard by shard |
| 6ba57cb6 | 21 files: the pictures, the doors, the agents, the primer | 2,110 passed, 1 expected failure |
| **8d12cb74, the hash itself** | the whole view, the pictures, the page's keys, the places, with a browser | 892 passed, none skipped |
| **8d12cb74** | the picture's budget (1.5 s); the page that keeps to the present; the browser plans; each alone | 1, 8 and 13 passed |
| **8d12cb74** | the doors, the saves, the agents and the guards that read the whole tree, by Python 3.11, the game's own | 3,262 passed, 1 expected failure, 1 failed for want of a browser there; it passes with one |
| **8d12cb74** | the trials, `test_trials_144`, whole, by Python 3.11 | 98 passed |
| **8d12cb74** | its check, with Windows (run 51921967824) | **the three Linux shards green, read by name:** 13,873 tests, each collected once and each ended, 13,635 passed, 1 expected failure, 237 skipped, none failed. The three Windows shards are still running: by rule 11 they hold no merge |

**Not run again on 8d12cb74: the known truths whole.** They ran on 46fcda62. Since then the hash
has had words, one drawing's fallback, two lines in a list, and the third stage's code, which has
been on the trunk since its own gate. The next stage's whole run has them.

**The first runs found 29 failures,** before any merge: lists and names that the change touches,
said above, each mended then.

**No ship is sailed otherwise by the rules** (nudge 691): no captain, no force and no figure of a
hull is touched, and every pinned day among the known truths is the same. What a person may do
changes in one thing: on a ship with no tops, `go aloft` and its like are refused.

**With twelve ships a picture** took 4.4, 4.2 and 4.3 s in three rounds by turns, for a limit of
5. On the trunk it took 4.0, 4.3 and 3.9, and on the shoulds alone 4.4, 4.4 and 4.2.

**The check on 46fcda62, shard by shard.** Each shard was collected here on the same commit, and
its list compared, by the test's name, with the junit file the shard left. The three together are
the fast tier's 13,323 tests, each once: 27 more than 17d7f044's, all this hash's own.

| Shard | Collected | Ended | Passed | Skipped | Expected failure | Failed | Collected and not ended |
|---|---|---|---|---|---|---|---|
| Linux 0 | 4,067 | 4,067 | 4,002 | 64 | 1 | 0 | none |
| Linux 1 | 5,139 | 5,139 | 4,988 | 151 | 0 | 0 | none |
| Linux 2 | 4,117 | 4,117 | 4,095 | 22 | 0 | 0 | none |
| Windows 0 | 4,067 | 4,067 | 3,999 | 67 | 1 | 0 | none |
| Windows 1 | 5,139 | 5,139 | 4,988 | 151 | 0 | 0 | none |
| Windows 2 | 4,117 | 4,117 | 4,095 | 22 | 0 | 0 | none |

On Windows 189 of the names have a ship's file written with a backslash; read with a plain stroke
they are the same names.

**What the check does not cover.** On each system 229 of the tests it skips want a browser, and
its machines have none while the suite runs. Every file with such a test ran here with one, as
above. Nothing here has run on Windows with a graphics card.

**The slow tests, by count.** On 46fcda62 868 of the 1,538 ran, the known truths' among them. On
8d12cb74, with the third stage's own in it, there are 1,789: 292 ran here, and 1,497 in 110 files
did not. 293 of those are known truths. They ride the stage's whole run.

**Tried without building anything:** over the trunk, and over each piece of the fifth stage, this
hash meets one place, the end of `docs/dev/TuningNotes.md`, where both sides add sections and both
are to be kept. Every other file merges cleanly.

## What is not done

- **The captain who is also the master** (the schooner's) goes aloft by one record and stays on
  the quarterdeck by the other, as before. That fault goes to package 151.
- **`marines to the tops` is still taken on the xebec and the polacre-of-war,** which have none:
  "eight of the 38 sent aloft as marksmen". It counts in a fight's figures
  (`combat/small_arms.py`), so I found it and left it for the lead.
- The poop, the waist, the other tops and the time a climb takes are package 151's names and
  orders.
- **The lookout's heights,** by the owner's word of 26 December: lower on ten ships, one mast
  higher on the three-decker, the seventy-four, the sixty-four and the razee, and the rest as they
  are. They are the next hash, and the view's masthead goes with them
  (`docs/design/Table-Lookouts.md`, on `pkg-135-lookouts`). The new view is made the default only
  when they are merged.
- Carried fault 146 stands (truth 7-284 on Python 3.13).
