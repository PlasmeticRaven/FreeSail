# Report: package 90, the viewer (V1 to V3)

The viewer's session for package 90: the engine's new lateen, pole-mast and towed-boat states drawn
in the client, before the tartane's report (`docs/design/Plan-Package90.md` §6 rows V1 to V4, §7.1,
§9.1). Started by the owner on 2026-11-27. Branch `claude/pkg-90-viewer`, cut from 93cf624c (the
package's branch, carrying A1a to A1d, A4, A5 and A6).

The files this row owns, and the only ones edited for the steps: `client/projection.js` and
`tests/test_view_geometry.py`. `client/shipview.js`, `client/style.css` and `tests/test_pictures.py`
are untouched. The notes' section is "Package 90, the viewer" in `docs/dev/TuningNotes.md`.

## 2026-11-28: V1 and V2 built; V3 stopped; two questions and a choice for the lead

**Built** (each its own commit, pushed; the tiers on one hash follow in a later section):
- **V1**, the whole lateen drawn as its own (e0cba7d).
- **V2**, the pole mast and the yard below that does not stand, mended at its cause (24d239a).
- The notes' section, "Package 90, the viewer" (427ca81).

The measured figures, old beside new, the tartane's topsail among them, are in the notes' section.
In short: her topsail's loose foot is square with its own yard in each of her report's §14.2
states, 9.35 m broad, its clews 8.09 m over her water, as her builder measured in scratch; before,
90° askew before the wind and 26° by the wind braced 64°. The smack's topsail yard lies on her
square-sail yard (11.15 m over her water, against 14.35) whenever her topsail is not set, her start
and plain sail among them, since A6 furls it there: the plan's one expected move.

### Stopped: V3, the towed boat drawn astern (the stop rule)

The client is served no boat. `/api/ship` (`freesail/api/queries.py`, `ship_graph`) serves the
spars, sails, lines, hull, guns and ports, and no boats; `/api/state` (`snapshot`) serves no boat
in tow. A4 keeps her in the engine alone (`ship.extra["boat_in_tow"]`, `boats.keep_in_tow`;
TuningNotes, "Package 90, A4"). Drawing her needs `freesail/api/queries.py` to serve, for
instance:
- in the graph, each boat whose file tows her, with her `towed` key and her length (her own file's
  hull, which A4 already reads for her drag);
- in the snapshot, whether she is in tow now (A4's key: there while she is in tow, gone while she
  is away on an errand, manned or lost).

That file is neither in the viewer's row of §7.1 nor named by the card for it, so I have not
edited it. Once served, V3 is the viewer's alone: her hull on her painter A4's `TOWED_ASTERN_M`
(12 m) dead astern of the taffrail, at her file's length, and the painter from the taffrail to her
stem; nothing committed moves (no file tows a boat). **Asked:** whose step serves it, and whether
V3 waits for it in this package or goes to a later one.

### Not served: a manoeuvre's change of the lateens (V1's "peaked up its mast while it is changed")

The shift by itself is served exactly: `change_lateen` in hand on the sail, the sail in its gear.
V1 draws it peaked up the mast. A manoeuvre's change is not. In a tack, a wear, a fill away, a
box-haul or a box off (`LateenChange`, held on the manoeuvre's script), and for the yards a belay
hands on beyond the longest (the handed-on `change_lateen`'s one subject), the snapshot serves only
the manoeuvre and each sail `in_the_gear`, as it serves a lateen brailed up before the manoeuvre
began. Measured on the xebec probe (`tack ship`, 15 kn): from +60 s to +250 s her three lateens
were served `in_the_gear` with `lug_side` the old side, the only work in hand `('tack', 'Harpy',
'steady')`.

So in a manoeuvre the yards being shifted are drawn brailed up under their yards aloft, not
peaked. Guessing from "in the gear while a tack is in hand" would draw a lateen brailed up before
the tack peaked too, so I did not. The settee's mirror would serve it: a key on the snapshot's
sail, served only while its change is in hand, as `yard_lowered` is for a settee
(`api/queries.py`, and a mark the change keeps on the sail, `evolutions/scripts.py`: the engine
track's files). With it the drawing reads the key in one condition. **Asked:** is it wanted before
the tartane's report?

### A choice for the lead: the fixed frame and the peaked yard (JUDGEMENT)

The frame holds every state's figures (spec M3 §9 item 14). With her great yard peaked, the
tartane's frame top rises from 17.59 to 25.50 m (abeam 18.80 to 26.72 m high), so she is drawn about
30 per cent smaller in every view, to keep the view from rescaling for the minute her yard is
shifted. Left out of the frame, she is drawn at today's scale and the view zooms out while the yard
stands peaked. **Built the first way**; the second is one line. No committed file's frame moves.

### Found on the way (the engine's, not mine)

`ship/graph._square_foot_m`, read by A5's lateen rule, mixes a sail's centre above the water with
its yard's height above the deck. It overstates the foot by twice the deck's height: 1.08 m on the
tartane, whose topsail clears her lateen's yard by 0.03 m, not 1.11 m. It moves no classing on her
files. The viewer keeps the engine's arithmetic so that the two read every pole alike.

I carry on with the tiers on one hash for V1 and V2, and write them here when they are done.

## 2026-11-28: the hash for V1 and V2, with V1's mend: 20aca5e

**The reported hash is 20aca5e**, tiered whole on that exact hash (below). It is V1 and V2 as one
hash, without V3, on the lead's terms of nudge 88. It carries the package's branch merged three
times, each docs only, at 6c29d1d, ef5a9dd and a027600. The commits:

| Commit | What |
|---|---|
| e0cba7d | V1: the whole lateen drawn as its own |
| 24d239a | V2: the pole mast, and a yard below that does not stand |
| 427ca81 | the notes: V1 and V2 measured old beside new |
| 0000168 | this report: V1 and V2 built, V3 stopped, the questions |
| c28eeee | merge of `claude/pkg-90` at 6c29d1d (docs only) |
| 450108d | the notes: the owner's fixed frame, its figures on the page, the lead's rulings of nudge 88 |
| 1c27d37 | merge of `claude/pkg-90` at ef5a9dd (docs only) |
| fe22edd | V1's mend: each edge of a sail bellied by its own length (the owner's note T-v2) |
| 20aca5e | merge of `claude/pkg-90` at a027600 (docs only) |

Every commit's author is as the cloud gives it. My commits changed only `client/projection.js`,
`tests/test_view_geometry.py`, `docs/dev/TuningNotes.md` and this report; the merges bring the
package's docs alone. The figures,
old beside new, are in the notes' section "Package 90, the viewer".

### V1: the whole lateen (`client/projection.js`)

- **Keyed** as A1a keys it: `wholeLateen`, a lateen with `dipping`, not cut at the mast. No
  committed file carries one.
- **Its cut and yard** (`lateenCorners`, `lateenCut`):
  - three corners on its yard, from the file's cut;
  - the yard drawn whole from car to penne, slung a third of its length from the car where the
    head crosses the yard's filed height, on the mast's raked line;
  - a mast's half-diameter to the side the game serves it hanging (`lug_side`);
  - the whole cut swung about its slings by its sheet.
- **Its cloth**: to the lee of the tack on either hand, so against its mast on the bad hand; to
  windward when served `backed` (A1d).
- **Its placement** (`placeSpars`'s whole-lateen branch, before the lug's): aloft in every state.
  - Brailed up under its yard in its gear; a bundle along its head furled.
  - Peaked up its mast's raked line, abaft the mast, while `change_lateen` is in hand on it
    (`shifting`).
- **Its sheet**: to her rail on the side its cloth lies on, two metres abaft its clew.
- **Filed with no cut** (the probes): cut from its yard and its area.
- **The frame**: reaches its swing every way at its heights, and its yard peaked (`framePts`).
- **On her great lateen, old beside new:**
  - before, the yard was drawn as the head alone (23.63 m), it lay on deck in the gear and
    furled, and on the bad hand its cloth swung to windward;
  - now the yard is the file's 24.36 m, aloft in every state, and on the bad hand the cloth lies
    to leeward against the mast.

### V2: the pole mast, and the yard below that does not stand

- **The cause, mended where it lives** (`standsBelow`): a yard below is taken only where it
  stands, aloft, neither sent down nor on deck with its flying sail. It is read in the four places
  that choose a yard below:
  - the clews, `squareCut`;
  - the sheets, `yardBelow`;
  - a hoisting yard's reefed height;
  - where a pole's yard is lowered to.
- **The pole** (`poleYard`, mirroring `Ship.on_pole` with the engine's arithmetic): its upper
  yards drawn down onto the yard below, or to the hounds, while their sails are not set; halfway
  in `lower_and_clew_up`. A pole is drawn with no doubling.
- **The tartane's topsail**: its loose foot is square with its own yard in her report's three
  §14.2 states. It is 9.35 m broad, its clews 8.09 m over her water, as her builder measured in
  scratch. Before, it was 90° askew before the wind and 26° by the wind braced 64; with the tréou
  set, unchanged.
- **The smack's topsail yard** lies on her square-sail yard, 11.15 m over her water against 14.35
  m, whenever her topsail is not set, her start and plain sail among them; halfway, 12.75 m, in the
  lowering. This is the plan's one expected move (§6, §10.4), measured; her frame and scale are
  unmoved.

### V1's mend: each edge's belly by its own length (the owner's note T-v2, at the live look)

- **The cause.** A sail's belly was reckoned once for the whole sail and laid on every curved edge
  whatever its length. The whole lateen's 0.30 m luff at its car took the sail's whole belly and
  stood out a thin tongue: 2.56 m off its chord on her great lateen, 1.65 m on her mizen.
- **Mended where the belly is laid** (`edgeControl`), in the four-cornered sails' path
  (`quadSail`: square, gaff, lug, settee, lateen), the jib's and the goose-winged. No edge bellies
  more than `BELLY` of its own length; an edge as long as the length the belly is reckoned by is
  drawn as before. Her luffs now stand 0.04 m off their chords.
- **The same cause elsewhere**, found by measuring every committed file with every sail set. The
  outlines of sails on **15 of the 19 committed files move**, declared old beside new in the notes'
  table. The largest are:
  - the bilander's settee luff, 1.35 m off a 1.81 m luff, the same tongue as the lateen's, now
    0.22 m;
  - her jib's leech, 1.22 to 0.66 m;
  - the hermaphrodite brig's main topmast staysail, 1.16 to 0.67 m;
  - the 64's, the razee's and the 74's main staysails, about 0.4 m less;
  - the boats' lug luffs, about 0.15 m less;
  - the lugger's mizen lug's foot, 1.02 to 0.85 m.
- **What does not move:** the rest are a few centimetres. The cutter, the smack and the two
  schooners do not move. On every file no corner, spar, line, frame or view's bounds moves,
  measured at eight facings and four heels. **These moves lie outside the card's named moves.**
  They are built in this hash at the coordinating session's word ("mend it at its cause, in the
  hash you send now") and are declared for the lead's reading.

### The frame: the owner's choice

The owner chose **(a), the fixed frame**, at a live look on 2026-11-28
(Decisions-Package90-2026-11.md Part F, row T-f). The frame holds every state's figures, the peaked
yard among them; the reason put to them was that by her default practice she shifts at every tack
and wear. Measured on the page (`shipview.js`'s box, abeam): 35.80 × 25.27 m before, 36.89 × 33.54 m
now. So where the page's width sets her scale she is drawn 3 per cent smaller, and where its height
does, about 25 per cent. The coordinating session's preview with the peak left out showed her scale
unchanged because its view was set by its width, which the swing, not the peak, moves. Leaving the
peak out is `framePts` alone, which takes the height back to 19.23 m. No committed file's frame
moves.

### Pins moved, old beside new

**None.** One docstring's words changed, with its name and assertions kept:
`test_a_whole_lateen_with_its_cut_is_drawn_as_a_standing_lug_to_leeward` takes a lateen with
neither key. No threshold of `tests/test_pictures.py` moved, and that file is untouched.

**New cases: 71 in `tests/test_view_geometry.py`.** V1 has 24, V2 19 and the edge's belly 28;
none of the base's cases was removed or renamed (collected both ways). Run on the code before
them:
- V1's and V2's 43, on 93cf624c's projection: 32 fail and 11 pass. The 11 hold what was drawn so
  before: the unswung cut, the aback side, four of the frame's six facings, the pole as one stick,
  the topsail set aloft, and the clews to a yard below that stands.
- The belly's 28, on V2's: 17 fail and 11 pass, the 11 being files with no short edge drawn
  whole.

### Taken as judgement

- The peaked pose: the yard up the mast's raked line, a mast's half-diameter abaft it, slung
  where it was, raised only to keep its car `ON_DECK_M` over the deck.
- The whole lateen's sheet two metres abaft its clew, as any single sheet.
- The cut made for a whole lateen filed with none: `LATEEN_TILT`, the clew a loose foot's height
  over the deck by its area.
- A pole's yard lowered `YARD_ON_CAP_M` over the yard below, or over the hounds: the filed height
  of the highest yard below on its mast, of any class.
- Halfway in `lower_and_clew_up`.
- The edge's cap at `BELLY` of its own length.

### V3 and V4

On the lead's ruling (nudge 88), V3 waits for the engine's served step. That step serves each towed
boat (`towed`, her length, whether she is in tow now) and a whole lateen's change inside a
manoeuvre, a key served only while it is in hand. The viewer then draws both in the hash with V3
and V4, after that step and A9. Until then a manoeuvre's lateens being shifted are drawn brailed
under their yards aloft. The engine's `_square_foot_m` is mended in the same step, and the viewer
follows its arithmetic.

### The tests on 20aca5e

Every run is on the exact hash, with `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist
loadgroup"`.

- **The fast tier, whole, compared test by test with the base's** (93cf624c; junit both ways):
  - on 20aca5e, 9,269 cases: 9,260 passed, 8 skipped, 1 xfailed;
  - on the base, 9,198 cases: 9,189 passed, 8 skipped, 1 xfailed.
  - No case changed its outcome and none is gone. The 71 new cases are the view geometry's, and
    all pass.
- **The slow tier of the files the steps reach, with `--slow`**: 1,327 cases, all passed.
  - `tests/test_view_geometry.py` whole: 1,174 cases, none of them slow.
  - `tests/test_pictures.py` whole, 2, and `tests/test_flag_drawings.py` whole, 27: none of them
    slow.
  - `tests/test_browser_probe.py`: the 12 browser plans, every one. They are a-letter, action,
    ashore, asleep, boat-and-visitor, deck-and-below, dressed, prisoner, seated-officer, seated,
    signals and under-way.
  - `tests/test_harbour.py` whole, 50, with its 3 slow among them: the maker's save in the
    player's place, the API door started from the harbour, and the four scenarios' round trip in
    the browser.
  - `tests/test_server.py` whole, 61, with its 2 slow: the frigate's snapshot through state
    changes, and the clock eased on station.
  - No harbour or browser test failed in these runs. No loader was patched.
- **The merged base's practice tests**: `tests/test_practice.py` on a027600, in a detached
  worktree, 25 passed. It is the one test that reads the docs the merges changed, and it has no slow
  case.
- **The file rules**:
  - ruff clean on the whole tree;
  - no Python line over 100 characters;
  - `git diff 93cf624c..20aca5e | tr -cd '\r' | wc -c` is 0;
  - the view geometry's ids collected on the base and on this hash: 1,103 against 1,174, 71 added,
    none removed or renamed.

That is the hash. I stop here and wait for the lead's word; nothing more is pushed until it comes.

## 2026-11-28: nudge 93's list, built; the hash: 856dbcc

**The reported hash is 856dbcc**, tiered whole on that exact hash (below): 20aca5e (V1, V2 and V1's
mend) with the reader's list of nudge 93 built on it. The commits since 20aca5e:

| Commit | What |
|---|---|
| b9a2162 | this report: the hash 20aca5e and its tests |
| 3fc7b19 | nudge 93: the cut keeps its curves; a foot sags by its own length; three pins bite |
| 9aeeaa9 | the notes: nudge 93's list, every outline move declared old beside new |
| 856dbcc | merge of `claude/pkg-90` at 55d2dda (docs only: the owner's T-v3 and its pictures) |

Every commit's author is as the cloud gives it. My commits changed only `client/projection.js`,
`tests/test_view_geometry.py`, `docs/dev/TuningNotes.md` and this report. The measures in full,
the table of every moved edge among them, are in the notes' subsection "The reader's list of
nudge 93".

### 1. Every outline move, declared

- **Measured again** with every sail a file can bend bent and set, the unbent as filed among them.
  Her yards are braced to their limits and square, on either tack, with the wind at 40, 60, 90 and
  135 degrees. Each edge's bulge is given three ways: before the mend (V2), at 20aca5e, and now.
- **The table has 78 rows**, a pair of studding sails taking one. Each row is marked by what moves
  it: the belly, the mend of 20aca5e; or the sag, item 3.
- **The sprit topsails.** The reader's "leech and foot" are its two leeches: 0.99 to 0.89 m on the
  64 and 1.10 to 1.00 m on the 74. Its foot does not move.
- **Now declared too:**
  - the ringtails on the five files with one;
  - the storm staysails of the razee, the 64 and the 74.
- **The schooners, as it is.** At 20aca5e they moved by their ringtails alone (1.14 to 1.12 m).
  In this hash they move also:
  - by the foot's sag: their ringtails to none, their fore sails' loose feet, their studding
    sails' feet;
  - by the cut's curves, 0.04 m.

  Of the 19 files only the cutter does not move. The smack moves only by the cut's curves (her
  jib, 0.02 m).
- **Nothing else moves.** I measured V2 beside this hash on every file in 18 states, at eight
  facings and four heels:
  - no corner, spar, mast, yard, line, hull point or frame point moves;
  - no view's bounds moves;
  - no point is NaN.

  A cut sail's centre, which places its pieces along the view axis, moves with its sampled
  outline: by the sag alone, up to 0.14 m on the lugger's lugs.

### 2. The three pins, made to bite

Each fails with its rule taken out:
- **(a) The frame holding the peaked yard.** A new case on the tartane probe with her main struck
  to a pole (`_main_a_pole`; the jibs go with the topmast their stay was set up to). Her main's
  head is 17.0 m over her water. The frame's top is the peaked penne, 21.52 m. With the peak left
  out of the frame it falls to 17.0 m, and all four facings fail.
- **(b) The car lifted clear of the deck.** A new case with the probe's great yard slung at 5 m.
  Peaked where it was slung, its car would stand under the deck; it is raised to `ON_DECK_M` over
  the deck, no higher. With the lift taken out, both tacks fail. On the probe as rigged the car
  stood 4.69 m up.
- **(c) The every-ship guard.** It now takes:
  - every sail a file can bend, and the sails cut at their masts in their pieces;
  - both bracings, either tack and four winds;
  - besides the belly across, an up-or-down bound.

  With a four-cornered sail's leech uncapped, it fails on the 64 and the 74, by their sprit
  topsails at the winds other than 60.
- **The other mutants**, run on the new pins and the belly's, the sag's and the cut's cases:
  - the luff uncapped: 17 fail;
  - the foot uncapped: 8;
  - the jib's leech uncapped: 9;
  - the sag by the depth again: 11;
  - the cut made on the sampled outline: 5.

### 3. The foot's sag by its own length (`footSag`)

- **The cause.** A foot sagged FOOT_SAG of the sail's depth whatever its length. A ringtail's foot
  has no length, so with its belly capped (20aca5e) it hung a spike straight down from its clew:
  0.80 m on the corvette's to 1.12 m on the schooners'.
- **The mend.** Like the belly's: never more than FOOT_SAG of the foot's own length. A foot at
  least as long as the depth sags as before. The boomed spanker takes back exactly the sag it is
  given.
- **The moves.** The table's sag rows: the ringtails, the studding sails' feet, the lugs' feet and
  the schooners' fore sails' feet. The largest is the lugger's main lug's sag, 1.23 to 0.62 m.

### 4. The launch's lug: the cut at the mast, not the cap

- **The cause.** Its luff stands wholly forward of the mast (0.23 to 0.73 m). A sail cut at its
  mast was cut on its outline sampled at six points an edge and drawn as straight pieces. Seen from
  the quarter, the luff's corners turned 6 to 9 degrees each (8 to 13 before the mend). The cap
  made the luff lie along the mast, where those corners show against its straight line.
- **The mend** (`splitPathAtX`). Each curved edge is split at the mast and kept a curve. The luff
  is one curve again.
- **The bounds.** A curve's control point stands off it. On the yawl's lug, seen from ahead heeled
  0.3 rad, one stood 0.013 m past the frame, which would have rescaled her view while the lug is
  set. So a piece holds its share of the bounds, and its place along the view axis, by its sampled
  outline, as before. No bound moves.
- **The cut's own move** is at most 0.05 m (the hermaphrodite brig's jib).
- **The staysail pin** `test_a_staysail_that_crosses_a_mast_is_drawn_in_two_parts` holds
  unchanged: its straight edge is now the cut.

### Pins moved, old beside new

- **None of the base's.** No threshold moved, and `tests/test_pictures.py` is untouched.
- **This package's own cases:**
  - the every-ship guard is made stricter, as (c) above, with its name and its 19 files kept;
  - the frame case's views and assertions are moved unchanged into two helpers it shares with
    (a);
  - `lateen_by_the_wind` takes a rigged document.
- **New: 18 cases**: the frame over short masts 4, the low-slung lift 2, the ringtails 5, the
  foot's sag 1, the cut on a lens 1, the boats' luffs 5. That makes 89 in the package, none of the
  base's removed or renamed (collected both ways: 1,103 against 1,192).

### Taken as judgement

- A cut piece's share of the bounds and its centre come from its sampled outline, as before, while
  it is drawn with its curves.
- The guard's up-or-down bound is BELLY and FOOT_SAG of the edge, because a tilted cloth's belly
  has an upright part.
- The probes for (a) and (b): her main struck to a pole, with the jibs; and her great yard slung at
  5 m.

### The tests on 856dbcc

Every run is on the exact hash, with `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist
loadgroup"`.

- **The fast tier, whole, compared test by test with the base's** (93cf624c; junit both ways):
  - on 856dbcc, 9,287 cases: 9,278 passed, 8 skipped, 1 xfailed;
  - on the base, 9,198 cases: 9,189 passed, 8 skipped, 1 xfailed.
  - No case changed its outcome and none is gone. The 89 new cases are the view geometry's, and
    all pass.
- **The slow tier of the files the steps reach, with `--slow`**: 1,345 cases, all passed.
  - `tests/test_view_geometry.py` whole: 1,192 cases, none of them slow.
  - `tests/test_pictures.py` whole, 2, and `tests/test_flag_drawings.py` whole, 27: none of them
    slow.
  - `tests/test_browser_probe.py`, 13: the 12 browser plans, every one, and the plans' own case.
    The plans are a-letter, action, ashore, asleep, boat-and-visitor, deck-and-below, dressed,
    prisoner, seated-officer, seated, signals and under-way.
  - `tests/test_harbour.py` whole, 50, with its 3 slow among them.
  - `tests/test_server.py` whole, 61, with its 2 slow.
  - No harbour or browser test failed in these runs. No loader was patched.
- **The merged base's practice tests**: `tests/test_practice.py`, 25 passed. They ran on 55d2dda
  alone, and again in the fast tier on 856dbcc. It is the one test file that reads the docs the
  merge changed.
- **The file rules**:
  - `ruff check .` and `ruff format --check .` clean on the whole tree;
  - no Python line over 100 characters;
  - `git diff 93cf624c..856dbcc | tr -cd '\r' | wc -c` is 0;
  - the view geometry's ids collected on the base and on this hash: 1,103 against 1,192, 89
    added (18 since 20aca5e), none removed or renamed.

That is the hash. I stop here and wait for the lead's word; nothing more is pushed until it comes.

## 2026-11-28: V4 built on A9, held for the hash with V3

The coordinating session's word (nudge 94): A9 is in `claude/pkg-90` at 157f870d, so V4 may be
built; its hash goes with V3, after the engine's served step (the towed boat, and the lateen's
change in a manoeuvre: nudge 88). So **this is a finished step, not a hash for the gate.**

| Commit | What |
|---|---|
| 93f9565 | merge of `claude/pkg-90` at 157f870d (A9 with the *Concepción*'s report, nudge 94) |
| 367e123 | V4: a port named by its deck as the log names it |

V4 changes only `client/projection.js`, `tests/test_view_geometry.py` and the notes' subsection "V4:
a port's words by the log's "-deck" form", where the measures are in full. Every commit's author is
as the cloud gives it.

### V4: what it says, and where

- **The cause.** The viewer said "-deck" of the upper deck alone, and every other deck by its bare
  word (`portFigures`). The log says the lower, the middle and the upper deck with "-deck"
  (`freesail/combat/ports.py`, `_DECKS_SAID_SO`): "The lee lower-deck ports are shut". So the 74
  and the 64 said "a lower port", and a three-decker would say "a middle port".
- **The mend**, where a port's words are made: `DECKS_SAID_SO`, the log's list, in the exported
  `constants`. A port on one of its decks is said "<deck>-deck port"; every other deck by its own
  word, as before. No other place in the client names a deck.
- **A test holds the viewer's list to the log's**, since one is JavaScript and the other Python.

### Measured, old beside new

Every port's and lid's words, on every committed file and on the three-decker probe, her guns
secured, run out, and shut by the sea: 1,710 figures. **Words alone move**, and every figure's
deck, side, place, part and state is the same.

- **The 74's lower-deck ports** (28 figures) and **the 64's** (26): "a lower port" becomes "a
  lower-deck port" in each of its four forms ("its lid shut", "open", "'s lid, hauled up", "shut,
  the sea at its sill").
- **The probe's middle-deck ports**: "a middle port" becomes "a middle-deck port"; her lower-deck
  ports move as the 74's.
- **Nothing else moves:** "an upper-deck port", "a quarterdeck port", the razee's "a forecastle
  port", and the empty ports, on every file.

### Tests

- **New: 18 cases**, each made to fail with its rule taken out:
  - the viewer's list is the log's, 1;
  - every port on the 14 files with a hull profile, 14;
  - the 74's and the 64's lower-deck ports, 2;
  - the probe's middle-deck ports, 1.

  With the old rule put back, 5 fail. With the quarterdeck added to the list, 7.
- **Pins moved: none**, of the base's or of this package's. There are now 107 cases in the package,
  none of the base's removed or renamed.
- **Run on this tree**, with `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist
  loadgroup" --slow`, all passed:
  - 1,564 cases: every test that runs the client, and the three decks' and the lee ports' tests,
    which say the log's words. The client's are the view geometry whole (1,210), the view action,
    the boats' and the flags' drawings, the map view, the pictures, and the 12 browser plans;
  - the viewer's known truths, 7-437 to 7-444: 20 cases;
  - the harbour whole and the server whole, with their slow cases: 111;
  - the practice tests: 25.
- **No harbour or browser test failed.**
- **The file rules:** ruff check and ruff format clean on the whole tree, no Python line over 100
  characters, and no CR byte.
- **Not yet run: the whole fast tier** and its comparison with a base on the merged tree. Those
  go with the hash, once V3 is built.

### Held

- **V3, and the lateen's change in a manoeuvre,** wait for the engine's served step (nudge 88).
- **If the reader's report on 856dbcc brings a list,** it comes before anything more here.

I stop here and wait for the coordinating session's word.

## 2026-11-28: nudge 95's two points built, held for the hash with V3

The coordinating session's word (nudge 95): 856dbcc is on the trunk at cfc1032b. For the hash that
carries V3 and V4, it asked three things: a long foot's sag pinned on a ship file, V4's words
declared, and `claude/pkg-90` merged. **This is a finished step, not a hash for the gate.**

| Commit | What |
|---|---|
| 1f69677 | merge of `claude/pkg-90` at 8a95cb6: a174cca2, then the preview's README (docs only) |
| e5d455c | the course's long foot pinned; V4's words declared figure by figure |

The merge moved no code, test or ship file of this branch. The notes hold both points in full,
under "Nudge 95: a long foot's sag pinned on a ship file" and "V4: a port's words by the log's
"-deck" form".

### A long foot's sag, pinned on a ship file

- **New: `test_a_course_whose_foot_is_longer_than_its_depth_sags_by_its_depth`**, 4 cases: the
  frigate's main course set, square and braced to her limit (64 degrees), on either tack.
- **What it holds.** Her clews hang straight under her head, so her cloth stands upright and its
  belly is level. Her foot's control then stands straight under its chord's middle by the sag
  alone: 2 FOOT_SAG of her depth.
- **Measured:** her depth 10.197 m, her foot 21.870 m, the sag 1.224 m. The sag is the same
  before and after nudge 93's mend.
- **The mutants**, each failing all four cases: the sag by the foot alone; by the greater of the
  two; not twice over; no sag.
- **The old rule passes it**, by the depth alone, because a long foot's sag is the old rule's. The
  ringtails' cases and the unit case fail that one.

### V4's words, declared

The notes' V4 table now gives each word, old beside new, with its count of figures. 440 of the
1,710 figures move, by their words alone.

| File | Figures | Each of the four words |
|---|---|---|
| the 74 | 112 | 28: her 14 lower-deck ports a side |
| the 64 | 104 | 26: her 13 a side |
| the three-decker probe | 224 | 28 a deck, on her lower and her middle deck |

The four words are "its lid shut" (her guns secured), "open" and "'s lid, hauled up" (her guns run
out), and "shut, the sea at its sill" (shut by the sea). Each goes from "a lower port" to "a
lower-deck port", and on the probe from "a middle port" to "a middle-deck port".

**A correction to my last section:** its "28 figures" and "26" are a count for each word, not for
each state. With her guns run out, each port is two figures, the port open and its lid.

### Tests

- **Run on e5d455c:** the view geometry whole and the practice tests, 1,239 cases, all passed.
  Ruff check and ruff format are clean, no Python line is over 100 characters, and there is no CR
  byte.
- **Pins moved: none.** There are now 111 cases in the package, none of the base's removed or
  renamed.
- **The whole tiers go with the hash**, once V3 is built, on the merged tree, against a base run
  there.

### Held

- **V3, and the lateen's change in a manoeuvre,** wait for the engine's served step (nudge 88).

I stop here and wait for the coordinating session's word.

## 2026-11-28: the three drawing rules, a hash of their own: f66f8e9 on `claude/pkg-90-viewer-rules`

**The reported hash is f66f8e9, on a new branch of mine, `claude/pkg-90-viewer-rules`** (nudge
98: the lead's yes to a small hash of its own, ahead of V3 and V4).
- It is cut from `claude/pkg-90` at 8a95cb6, as the lead's word asked, and is one commit on it.
  - `claude/pkg-90` has since moved to 8a27d9b, the engine's fourth pass: nineteen files, neither
    of these two among them.
  - f66f8e9 merges onto 8a27d9b with no conflict (`git merge-tree`). I have merged 8a27d9b into
    nothing.
- It changes `client/projection.js` and `tests/test_view_geometry.py` alone.
- It holds the three rules alone: none of V4's words, and none of nudge 95's pin.

| Hash | What |
|---|---|
| f66f8e9 | a foot before its deck; a band's end steps with the side; a brace past its own mast |

`claude/pkg-90-viewer` merges it (8d8c113), and V3 and V4 follow there, as before.
- My hash of the first two rules, b6f56c4 on `claude/pkg-90-viewer`, is superseded by this one. It
  goes no further on its own.
- Nudge 97's section above, its two rules and its measures, holds for f66f8e9, which carries the
  same changes line for line.
- The notes' subsection is on `claude/pkg-90-viewer`, as the lead's word keeps this hash to the
  two files: "Nudges 97 and 98: three drawing rules met by the Concepción's file". It comes in with
  V3 and V4's hash. Every move is declared here too, below.

Her file was read from her branch, at b451dea4, into a scratch folder outside the tree. Her two
changed lines since 3d073ee5 are comments. It was never committed, and her branch was not merged.

### The third rule: a brace led to its own yard's mast (`mastAftOf`)

- **The cause.** A brace leads to the nearest lower mast more than half a metre abaft its yard,
  else to the side. A square yard is slung before its mast, by 0.05 of her beam. So where a mast
  stands upright, or nearly, in a broad ship, its yards hang more than half a metre forward of its
  foot, and the rule found the yard's own mast.
- **More than her mizzen.** Her nine yards hang 0.83 m forward of their masts, and all eighteen of
  her braces led to their own masts.
  - On today's files, the fore yards of the 74, the 64 and the razee did the same: their braces
    ended on their own fore mast, not the main mast.
  - The 74's mizzen, raked 2.91 degrees, carries her yards aft of its foot, so her mizzen braces
    came to her rail.
- **The mend:** a yard's own lower mast, found by its parents, is never the mast its brace leads
  to. Her builder suggested this road.
- **On her file:**
  - her fore yards' braces now lead to her main mast;
  - her main yards' to her mizzen;
  - her mizzen yards' six to her rail, at x -22.51 to -26.75. That is the 74's set, which her
    builder filed as her row.

### Today's nineteen files: every move, old beside new

I compared every skeleton figure on every file, old (8a95cb6) beside new (f66f8e9), point for
point, in three states: as filed, under plain sail braced up, and with no snapshot. **Nothing
differs but eighteen braces.** These are the fore yards' braces of three files, either side; each
end stands 0.3 m off the middle line:

| File | Brace | Old end: x, height | New end: x, height |
|---|---|---|---|
| the 74 | fore yard's | her fore mast, 19.84; 20.66 m | her main mast, -2.81; 20.66 m |
| the 74 | fore topsail yard's | 19.84; 24.36 | -2.81; 25.66 |
| the 74 | fore topgallant yard's | 19.84; 24.36 | -2.81; 27.56 |
| the 64 | fore yard's | 19.23; 19.62 | -2.78; 19.62 |
| the 64 | fore topsail yard's | 19.23; 23.02 | -2.78; 24.32 |
| the 64 | fore topgallant yard's | 19.23; 23.02 | -2.78; 25.62 |
| the razee | fore yard's | 19.22; 18.19 | -2.84; 18.19 |
| the razee | fore topsail yard's | 19.22; 21.59 | -2.84; 22.89 |
| the razee | fore topgallant yard's | 19.22; 21.59 | -2.84; 24.09 |

- **The 74's raked mizzen is among the cases, unmoved.** Her six mizzen braces end on her rail, as
  before.
- **The paint order and the picture.** I painted every file as the page paints it, old beside new,
  in the same 8,208 views: each figure in its page colour, at 20 pixels a metre. Two side strips,
  which the page fills and strokes alike, paint the same. Besides the eighteen braces themselves,
  where they were and where they are:
  - the frigate's mizzen mast's foot now over her quarterdeck, 49 pixels in 14 views from near
    ahead: rule 1's fault, mended;
  - on the 74, the 64 and the razee, their far side seen from inside: 65, 123 and 82 pixels, in 21,
    18 and 12 views.
    - The painter lays each of those strips after the last rig figure in front of it
      (`sortFigures`), and the moved braces were among those figures.
    - The pixels lie between their far side's strips and their fore lower studding sail booms, a
      channel wale, a band, guns run out, open lids and outlines. Every one is on the far side.
  - **Nothing else, on any file.**

### Each rule pinned: it fails with the rule taken out

- **The foot** (2 cases): the frigate with a long strip under her main mast, and with two strips
  meeting at her foot.
  - Mutants: the clamp out, 2 fail; no clearance, 2; the first strip alone, 1.
- **The band** (1 case): the 74 with a port in her closure, across her knuckle.
  - Mutants: the step out, 1 fails; the ends by their stations' heights alone, 1.
- **The brace:**
  - `test_a_brace_leads_aft_to_the_next_mast_and_never_to_its_own`, 14 cases, on every file with a
    hull profile;
  - `test_an_upright_mizzens_yards_brace_to_the_rail_as_a_raked_ones_do`, 4 cases: the 74's mizzen
    as filed and stood upright, on either tack.

  With her own mast not skipped, 5 fail: the 74, the 64 and the razee, and the upright mizzen on
  either tack. Before the mend, the upright mizzen's six braces ended up her own mizzen.
- **Pins moved: none.** No threshold moved, and `tests/test_pictures.py` is untouched.
  - Two scripts of this package changed, as nudge 97's section says: `FOOT_SORTED` and `BANDS`.
  - New: 21 cases against 8a95cb6, none of its cases removed or renamed.

### Her cases

All pass on her file at f66f8e9, with her branch's rows:
- the foot's;
- the band's, with her row in `CHORD_OFF_THE_SIDE_M`: her worst chord is 0.273 m;
- her four line cases, `LINES_ON_THE_RAIL`, the 74's set.

On 8a95cb6 all six of these fail: her four line cases, her foot's and her band's. The fifth line
case, as the game serves her, passes on both.

### The tests on f66f8e9

All on f66f8e9 in its own worktree, beside its base 8a95cb6:

| The fast tier whole | 8a95cb6 | f66f8e9 |
|---|---|---|
| passed | 9,310 | 9,330 |
| skipped | 8 | 8 |
| xfailed | 1 | 1 |
| failed | 0 | 1 |

Test by test against the base:
- **New:** 21, every one passed.
- **Gone:** none.
- **Outcome changed:** one, the tide's timing truth
  `test_truth_7_284_the_blend_adds_a_membership_and_not_a_gauge`.
  - It failed once, under the whole tier's load, at 0.0156 s against the eleven gauges' 0.0099
    s, where it must be within a quarter.
  - It is Python alone, the engine's tide, and draws on neither file of this hash.
  - Run alone on f66f8e9 three times, it passed each time.

**The slow tier of the touched files** on f66f8e9: 1,506 passed, none failed or skipped.

| File | Passed |
|---|---|
| `test_view_geometry.py` | 1,213 |
| `test_view_action.py` | 99 |
| `test_server.py` | 61 |
| `test_harbour.py` | 50 |
| `test_flag_drawings.py` | 27 |
| `test_practice.py` | 25 |
| `test_browser_probe.py` | 13 |
| `test_map_view.py` | 9 |
| `test_boat_drawing.py` | 7 |
| `test_pictures.py` | 2 |

- The viewer's truths (`-k "truth_7_43 or truth_7_44"`, with `--slow`): 20 passed.
- **No harbour or browser test failed**, in either tier.
- `ruff check` and `ruff format --check` are clean.
- No Python line is over 100 characters, old or new.
- `git diff 8a95cb6..f66f8e9` holds no carriage return.
- `test_view_geometry.py` collects 1,192 cases on 8a95cb6 and 1,213 on f66f8e9.
- The commit's author is as the cloud gives it, with no trailer.

### Held

- **V3, and the lateen's change in a manoeuvre,** wait for the engine's served step (nudge 88).
- **V4** is on `claude/pkg-90-viewer` and merges this hash (8d8c113). It follows as before when the
  lead's watcher has f66f8e9.

I stop here and wait for the coordinating session's word.

## 2026-11-28: nudges 103 and 104 on `claude/pkg-90-viewer`, at c4395d6: twenty braces, and a beak

**`claude/pkg-90-viewer` is at c4395d6.** It carries V4, nudge 95's long-foot pin, nudge 103's
twenty braces and nudge 104's beak. V3 and the lateen's change in a manoeuvre still wait for the
engine's served step (below).

| Hash | What |
|---|---|
| 0169dc6 | `claude/pkg-90` at 9640ded0 merged: the three rules as merged, package 125 |
| 84f63e7 | nudge 103: the twenty braces declared, and the brace case with every sail set |
| c4395d6 | nudge 104: a level spar on a beak laid on its top (`levelRoot`) |

### Nudge 103: twenty braces move by the third rule, not eighteen

**Why I counted eighteen.** My comparison and the brace case drew three states: as filed, under
plain sail, and with no snapshot.
- In all three the 74's royals are furled.
- A furled royal is on deck with its yard, so its braces are not drawn.

**The comparison widened.** Every skeleton figure of every file, old (8a95cb6) beside f66f8e9,
point for point, in eighteen states:
- as filed, and with no snapshot;
- on either tack, braced up: under plain sail, and with every sail in each of its seven states but
  furled.

**Twenty braces move, and nothing else on any file.** The two besides the eighteen:

| File | Brace (either side) | Old end, x and height | New end |
|---|---|---|---|
| the 74 | fore royal yard's (royal aloft) | fore mast, 19.84; 24.36 m | main mast, -2.81; 27.56 m |

- They move in the 14 of the 18 states with her royal aloft: in the gear, loosed, sheeted, set,
  blown out, goose-winged or unbent, on either tack.
- The 64's and the razee's royals' braces end as they did, on their main masts. So do those of
  the five other files that cross royals.

**The picture with every sail set.** Each sail set by id, braced sharp up on either tack, with her
guns run out: 5,472 views, painted in the page's colours as before. Besides the twenty braces:

| File | Pixels | Views | Where |
|---|---|---|---|
| the frigate | 12 | 4 | her mizzen mast's foot over her quarterdeck, from near ahead (rule 1) |
| the 74 | 115 | 6 | far side from inside: her quarterdeck's 3rd and 2nd guns, forecastle's 3rd |
| the 64 | 110 | 2 | far side from inside: her quarterdeck's 2nd guns |
| the razee | 20 | 3 | far side from inside: an open lid, a band |

- Each of the three far sides is the third rule's knock-on, as before: the painter lays a far
  side's strips after the last rig figure in front of each, and the moved braces are among those.
- With the third rule alone taken out of f66f8e9, only the frigate's pixels move.

**The pin.** `test_a_brace_leads_aft_to_the_next_mast_with_every_sail_set_royals_and_all`:
- 14 cases, the files with a hull profile, every sail set by id, braced sharp up;
- each brace of a yard on a mast must be drawn, none left out of the reading;
- each must end at the next lower mast abaft its yard's own.

The 14 merged cases are kept, their ids unchanged. They share the body
(`_each_brace_leads_aft_of_its_own_mast`), and the brace script now draws the snapshot it is given
(none as filed, as before).

| Mutant | Fails |
|---|---|
| a yard's own mast not skipped | 8: the three files in both cases, the upright mizzen both tacks |
| the same for a royal's yard alone | 1: the 74 with every sail set; the case as filed passes it |
| the royals' braces not drawn | 8: each file that crosses royals |

The second mutant is the reader's gap. The new case closes it.

### Nudge 104: the tartane's beak, and the level-spar rule

**The cause.**
- A bowsprit whose file's end gives no rise from the stem head lies level. It is rooted at the
  rail at the stem, no higher than the stem head: the cutter's, the lugger's and the smack's, on
  hulls with no head.
- Her éperon is the berthelot laid on her beak (her design's §4.3). Her Pages §5.4 has the beak's
  middle line level to its eye, 8.35 ft above her water at both ends.
- Her file has it level at 2.85 m, her beak's top (`head_m`'s last point, x 14.36), where the rule
  rooted it at her bow rail at the stem, 3.67 m.
- Her jib's tack, cut from her file's corners at 2.85 m, hung 0.82 m under the drawn spar's end.

**The mend: the rule knows a beak** (`levelRoot`). A level spar on a hull with a head is rooted on
the head's top where that stands under the rail at the stem. The drawing already runs that top
level back to the stem (`headFigures`), so the spar lies on it. Otherwise the spar stays at the
rail, as before. No key is added, and her data is as filed: the rule reads the drawn hull, as the
old one did.

**Today's nineteen files, unmoved.** No level spar of theirs stands on a hull with a head: the
three have none, and the eleven with a head carry bowsprits rising from the stem head. In the
eighteen states above, every skeleton figure is the same point for point, and so are the frame,
the hull, the spars and the stays.

**Her two files.** I read them from her branch at 93476710 into a scratch worktree, never
committed; her branch was not merged. In the eighteen states:
- her bowsprit alone moves, 0.82 m down: its heel (10.58; 3.67) to (10.58; 2.85), and its end
  (13.99; 3.67) to (13.99; 2.85), level;
- her jib's tack is now at the spar's end, which was 0.82 m above it;
- nothing else of hers moves.

**Her row is hers to file.** `LEVEL_ROOT_M` for her two files must read (2.85, 3.67, 2.85), where
she filed (3.67, 3.67, 2.85).
- With her row as filed, 4 of her cases fail on this code. They are her level case and
  `test_the_bowsprit_stands_from_the_stem_head_its_length_up_to_its_ends_height`, on each file;
  both read the row's root.
- With her row as the rule draws it, and the level case's head branch below, her 94 cases pass.
  So does her branch's whole `tests/test_view_geometry.py`, 1,286 cases, on this code.

**The pins.** `test_a_level_spar_on_a_beak_is_laid_on_its_top_and_on_no_head_over_the_rail`, 2
cases on the cutter, given a beak in memory: a knee from just forward of her stem to its top,
2.25 m forward of it.
- Its top under her rail at the stem, at 2.10 m (her file's end, as the tartane's éperon's end is
  at her beak's top): old, her spar at her rail, 2.44 m, 0.34 m over it; now on it, level, with the
  head drawn and its top there.
- Its top over her rail, at 2.70 m: her spar at her rail, as before.

`test_a_level_bowsprit_is_rooted_at_the_rail_at_the_stem_beside_its_sheets_height` now takes a
hull with a head: its root must be the head's top, under the stem head. A hull with none keeps its
file's end under the root, and the three's assertions are as they were.

| Mutant | Fails |
|---|---|
| the beak not known | 1: the beak under the rail |
| the head's top taken whatever its height | 1: the beak over the rail |

### V3, still waiting

The trunk is at d4652eb3. `freesail/api/queries.py` there serves no boat in tow, so V3 and the
lateen's change in a manoeuvre still wait for the engine's served step (nudge 88). When it is on
the trunk I merge `claude/pkg-90` with it, build both, and report the whole hash with its tiers.

### The tests on c4395d6

The slow tier of the touched files on c4395d6: 1,544 passed, none failed or skipped.

| File | Passed |
|---|---|
| `test_view_geometry.py` | 1,251 |
| `test_view_action.py` | 99 |
| `test_server.py` | 61 |
| `test_harbour.py` | 50 |
| `test_flag_drawings.py` | 27 |
| `test_practice.py` | 25 |
| `test_browser_probe.py` | 13 |
| `test_map_view.py` | 9 |
| `test_boat_drawing.py` | 7 |
| `test_pictures.py` | 2 |

- The viewer's truths (`-k "truth_7_43 or truth_7_44"`, with `--slow`): 20 passed.
- **No harbour or browser test failed.**
- `test_view_geometry.py` collects 1,213 cases on 9640ded0 and 1,251 on c4395d6. The 38 new are
  V4's 18, nudge 95's 4, the braces with every sail set 14 and the beak 2; none is removed or
  renamed.
- `ruff check` and `ruff format --check` are clean. No Python line is over 100 characters, and
  `git diff 9640ded0..c4395d6` holds no carriage return.
- No threshold moved, and `tests/test_pictures.py` is untouched.
- Each commit's author is as the cloud gives it, with no trailer.
- The fast tier whole, against a base, waits for the whole hash with V3. If the lead wants these
  four without V3, the hash is c4395d6 as it stands, and I run it against 9640ded0 on the word.

I stop here and wait for the coordinating session's word.

## 2026-11-28: V3 and V4's hash, 6e99b66 on `claude/pkg-90-viewer` (the lead's nudge 106)

**The reported hash is 6e99b66 on `claude/pkg-90-viewer`.** It merges `claude/pkg-90` at 202e3e57
(8a5566f), the trunk with the engine's served step. Beyond that base it changes:
- `client/projection.js`, `client/shipview.js` and `client/style.css`;
- `tests/test_view_geometry.py`;
- the notes, under "Package 90, the viewer", and this report.

It carries, as nudge 106 lists them:

| Item | What | Commits |
|---|---|---|
| 1 | V3, the boat in tow astern on her painter | 6e99b66 |
| 2 | a whole lateen peaked while it is served `shifting` | 6e99b66 |
| 3 | V4, a port named by its deck as the log names it | 367e123, e5d455c |
| 4 | nudge 95's long-foot pin on the frigate's main course | e5d455c |
| 5 | nudge 103's twenty braces, declared and pinned with every sail set | 84f63e7 |
| 6 | the tartane's beak (`levelRoot`) | c4395d6 |

With them, the pole rule's foot is reckoned at the deck, as the engine's `_square_foot_m` now
reckons it (6e99b66). The preview's README already says that pictures 7 to 10 were taken on the
first hash (the coordinating session's 8a95cb6), so it is unchanged here.

### V3: the boat in tow

**What is drawn** (`towedBoatFigures`; the tartane's design §10 item 6).
- **When:** each boat her file tows (the graph's `boats`) is drawn while the snapshot serves her
  `in_tow`. With no snapshot, a static drawing, she is drawn as her file has her, in tow.
- **Where:** on the middle line astern, on her painter. The painter runs `TOWED_ASTERN_M` (12 m,
  the engine's scope in `world/boats.py`) from the taffrail on the middle line to her stem head.
  Her length lies abaft it, on the water up to her gunwale.
- **A second boat,** if a file tows two, rides on her own painter from the first's transom, as
  boats are towed in a string. No file tows two.
- **Her shape:** she is served her length alone, so she is drawn on the sixteen-foot yawl's lines
  scaled to it (judgement). That is the boat the tartane tows, and the five committed boats' files
  are all about a quarter as broad as they are long. She has two sides of five strips each, each
  seen only from its own side, a gunwale on either side, and a transom.
- **Her kind:** `boat`, ranked with the hull in the painter's ties. `shipview.js` paints her and
  `style.css` gives her the hull's colours. Her painter is a line, class `painter`.
- **Upright:** her figures are projected unheeled, as she floats on the water astern. Her
  painter's inboard end heels with the ship.
- **Paint order:** seen from abaft she is painted over the hull; from ahead, under it.

**The frame holds her box whenever her file tows her,** in tow or not, so the view does not rescale
as she is sent away and comes back. That is the full rig's convention: every state's figures.

**For the owner's eye**, beside the frame's other question (nudge 88, item 3). On the tartane's
files the frame now runs aft to her boat's transom, 26.29 m abaft midships where it ran to 14.06.
Abeam, the frame grows from 31.8 m across to 44.0, so she is drawn 28% smaller. Left out of the
frame, the boat would be held by the bounds only while she is drawn, and the view would rescale as
she is sent and comes back. Either way is one line, in `towedBoatFigures`'s frame.

**Her files**, read from her branch at 93476710 into scratch, never committed, on this tree's
engine:
- her boat is served in tow and drawn on her painter: 12 m from her taffrail (x -9.72, 3.30 m) to
  her stem head (x -21.72), her 15-ft boat abaft it;
- her frame is as above.

### A lateen peaked while it is served `shifting`

**The rule now:** a whole lateen's yard is drawn peaked up its mast, abaft it (V1's pose), while
its sail is served `shifting`, and at no other time. The change round the mast may be in hand by
itself, or in a tack, a wear, a fill away, a box-haul or a box off. It is drawn as served.

**Old:** V1 read only the shift by itself, from the evolutions in hand: `change_lateen` not
waiting, the sail in its gear, whatever its step. It drew no other, so in a tack the yards being
shifted were drawn brailed up under their yards aloft.

**Measured on the xebec probe tacked** (seed 7, 15 kn, settled as the engine's tests settle it). At
each twentieth second of 320, the yards drawn peaked are exactly those served `shifting`: three
together, then the mizen's set, then the foresail's and the mainsail's.

**V1's states changed:** its two states of the shift by itself (`_shifting`, and the frame's case)
now carry the key, as the game serves it in the shift. The evolution is kept.

### The foot at the deck

The pole rule (V2) reads a square yard over a whole lateen, with no braced yard below, by its
sail's foot against the lateen's yard. It uses the engine's arithmetic, which is now at one datum,
the deck: `2 (centre - deck) - yard`.
- **The tartane's topsail,** on her files as now filed: its foot 9.34 m over her deck, against her
  lateen's yard at 8.31 m. It is on a pole by either datum, and the viewer and the engine agree.
- **The polacre probe's mizen topsail cut deep,** its centre at 9.5 m (the new case): its foot is
  5.5 m by the deck's datum, under her lateen's yard at 7.0, so not a pole. By the old datum it was
  8.5 m, a pole.

### Today's nineteen files: every move, old beside new

**The hash beside its base** (202e3e57 beside 6e99b66): every skeleton figure of every file, point
for point, in nudge 103's eighteen states. Only V4's words move, as declared in its own section:

| File | Figures a state | Old words | New words |
|---|---|---|---|
| the 74 | 28 shut lower ports | "a lower port, its lid shut" | "a lower-deck port, its lid shut" |
| the 64 | 26 shut lower ports | the same | the same |

That is 504 figures on the 74 and 468 on the 64 over the eighteen states. Nothing else moves.

**V3's commit beside its parent** (8a5566f beside 6e99b66): every projected scene is the same, its
figures, their order and its bounds. That is eighteen states, 24 bearings and six heels, 49,248
scenes in all.
- No committed file tows a boat, so none is served `boats`; the guard case pins it.
- None carries a whole lateen.
- The smack's topsail, the one committed pole, is reckoned as it was: her sail stands over no
  lateen.

### The pins

| Case | Cases | What it pins |
|---|---|---|
| `test_a_boat_towed_astern_is_drawn_on_her_painter_at_her_length_on_the_water` | 1 | as served |
| `test_a_boat_in_tow_floats_upright_as_she_heels_and_is_painted_where_she_lies` | 1 | heel, order |
| `test_a_boat_away_from_her_painter_is_not_drawn_and_the_frame_holds_her_place` | 1 | sent away |
| `test_no_committed_file_tows_a_boat_so_none_is_drawn` | 19 | the guard |
| `test_a_lateen_is_peaked_while_and_only_while_it_is_served_shifting_in_a_tack` | 1 | the xebec |
| `test_a_lateen_in_its_gear_is_peaked_by_the_served_key_and_not_by_the_work_in_hand` | 2 | key |
| `test_the_yards_drawn_on_a_pole_are_those_the_engine_hands_from_the_yard_below` | 1 | deep mizen |

The three boat cases run the tartane probe with her boat towed, in a world, as the game serves her:
in tow, and sent away. Nudges 103 and 104's pins are in their own section above.

| Mutant | Fails |
|---|---|
| the boat drawn whether in tow or not | 1 |
| the boat heeled with the ship | 1 |
| her painter from the ship's middle | 3 |
| the frame not holding her | 1 |
| peaked by the work in hand, as V1 was | 2 |
| the served key not read | 8, V1's peaked cases among them |
| the foot at the old datum | 1, the deep mizen topsail |

### The tests on 6e99b66

**The fast tier whole, on the hash against its base.** I ran it once on each tree, with
`-n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`, and compared them case by case from
their junit files.

| Tree | Cases | Passed | Skipped | Xfailed | Failed |
|---|---|---|---|---|---|
| the base, 202e3e57 | 9,581 | 9,572 | 8 | 1 | 0 |
| the hash, 6e99b66 | 9,645 | 9,636 | 8 | 1 | 0 |

- **No case changed its outcome, and none is gone.**
- **The 64 new cases all pass**, all in `test_view_geometry.py`:

  | Item | New |
  |---|---|
  | V3, the boat in tow, with the guard over the nineteen files | 22 |
  | V4, the ports by their decks | 18 |
  | the twenty braces with every sail set | 14 |
  | nudge 95's long-foot pin | 4 |
  | the lateen by the served key, in its gear | 2 |
  | the beak | 2 |
  | the xebec's tack | 1 |
  | the deep mizen topsail | 1 |

- **No test failed once in either run.** There was no timing failure this time.

**The slow tier of the touched files, on 6e99b66:** 1,570 passed, none failed or skipped.

| File | Passed |
|---|---|
| `test_view_geometry.py` | 1,277 |
| `test_view_action.py` | 99 |
| `test_server.py` | 61 |
| `test_harbour.py` | 50 |
| `test_flag_drawings.py` | 27 |
| `test_practice.py` | 25 |
| `test_browser_probe.py` | 13 |
| `test_map_view.py` | 9 |
| `test_boat_drawing.py` | 7 |
| `test_pictures.py` | 2 |

- **The browser plans:** all twelve are played, and every line is as its plan expects. The case that
  finds the plans and names each one's game passes too.
- **No harbour or browser test failed.**
- **The viewer's truths** (`-k "truth_7_43 or truth_7_44"`, with `--slow`): 20 passed.
- **Geometry case counts:** `test_view_geometry.py` collects 1,213 cases on 202e3e57 and 1,277 on
  6e99b66. The 64 new are those above. None of the base's cases is removed or renamed.
- **Lint and line endings:** `ruff check` and `ruff format --check` are clean, and no Python line is
  over 100 characters. `git diff 202e3e57..6e99b66` holds no carriage return.
- **No threshold moved,** and `tests/test_pictures.py` is untouched.
- **Commits:** each one's author is as the cloud gives it, with no trailer.

I stop here and wait for the coordinating session's word.
