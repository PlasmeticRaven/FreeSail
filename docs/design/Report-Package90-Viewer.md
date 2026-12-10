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

## 2026-12-05: T-v4b and T-v5, the hash a1f9330 on `claude/pkg-90-viewer`

**The reported hash is a1f9330 on `claude/pkg-90-viewer`.** It carries the owner's notes T-v4,
T-v4a and T-v4b (a whole lateen on the good hand) and T-v5 (the topsail over the tréou), built at
their causes, in one hash, as Part F asks. Her hash waits for it (T-v4a).

**The package's branch in it.** Since 6e99b66 I took `claude/pkg-90` by fast-forward at ed41491e,
a78bb22c and de2e0da (the owner's notes T-v4 to T-v5 and the preview), and merged it at 88ef86a9
by f5f37eb (docs only: the owner's notes V-d, T-w2, T-sh and B-1 to B-7). Neither brought code.
**The base for every comparison below is f5f37eb.**

| Commit | What |
|---|---|
| 3094d79 | T-v5: a square sail over a yard crossed only for its flying sail keeps its head as cut |
| a76311a | T-v4b: a whole lateen on the good hand swings about its mast's raked line, its clew out with its sheet; on the bad hand a clew forward of its mast is pressed on it |
| 6c6d1ef | the notes, under "Package 90, the viewer" |
| 33dc4c1 | its reader's findings: the sheet holds the clew only while the cloth stands on it; the frame's reach for the clew; the docstring and the notes corrected |
| a1f9330 | its reader's second reading: the notes count 82 square sails between two standing yards, not 84 (docs only) |

Beyond f5f37eb the hash changes `client/projection.js`, `tests/test_view_geometry.py` and the
notes, and this report. Her files are read from her branch at a3e3644 into scratch, never
committed.

### T-v4b: a whole lateen on the good hand

**The causes, measured** (T-v4b's reading, and one more):
1. **The swing's axis.** `lateenCut` swung the whole cut rigidly about the upright through its
   slings, by its sheet's angle. A clew under the slings lay on that axis and never went out.
   - Her great lateen's clew, filed on deck at the foot of her upright main (Forfait p. 121),
     stood 0.20 m to leeward of her middle line at every sheet. The cloth converged on the mast's
     foot: the owner's pinch.
   - The mizen's clew (0.85 m forward of its slings) and the bouffette's (1.20 m) went to
     windward as their peaks went to leeward.
2. **A raked mast.** Below the slings a raked mast stands forward of the slings' upright, so the
   cloth there swung to windward through the mast. Her mizen (raked 10 degrees) crossed its mast
   by 0.01 m at 0.3 rad, 0.25 at 0.56, 0.56 at 0.9, 1.36 at 1.3 and 2.35 at 1.5, near its foot.

T-v4's first reading, the leech's belly (`quadSail`), is not the cause (T-v4b corrects it), and
the belly is unchanged. The leech-chord case I had begun for that reading is not built.

**What is drawn now, and where** (`client/projection.js`, `lateenCut` and `clearOfMast`):
- **The good hand** (`clearOfMast`: its yard and its cloth both to leeward, not aback). The cut
  swings whole about its mast's raked line through its slings, by its sheet's angle: the same
  swing as `mastCut`'s (Rodrigues). So the mast runs beside the plane of its tack, throat and
  peak, to windward of it, and every length is kept. About an upright mast it is the old swing.
- **Its clew stands out with its sheet,** the cloth hinged on its yard. It is held off its slings'
  fore-and-aft plane, to leeward, by its distance below the head's line times the sine of the
  sheet's angle, wherever the swing leaves it short of that (judgement, the hinge). Its height
  and its place fore and aft are as filed: the sheet holds it down. Its tack stays at the car.
- **The bad hand, not aback** (`pressed`): a clew forward of its mast at its own height is held
  on the mast there, on the face its yard is on. That is the bouffette's. The great lateen's and
  the mizen's clews, filed at or abaft their masts, are where they were.
- **Only while the cloth stands on its sheet** (`sheeted`, 33dc4c1). Brailed up in its gear,
  loosed or furled, the cloth hangs from its yard as cut, on its swing: the clew is neither held
  out nor pressed.
- **The bad hand otherwise, and aback,** are drawn as they were, on the old swing.
- **The frame** (`reach`, `heights`) takes the swing about the raked line. Her projected bounds
  are the same on her two files at 16 bearings and three heels, on both hands and aback, both
  tacks, at sheets 0.2, 0.56, 1.3 and 1.48.

**Her clews, measured** (starboard tack, athwart her middle line, to leeward +):

| Sail | Hand | Sheet (rad) | Old | New |
|---|---|---|---|---|
| great lateen | good | 0.56 | 0.20 | 3.71 |
| great lateen | good | 1.3 | 0.20 | 6.56 |
| mizen | good | 0.56 | -0.25 | 2.06 |
| mizen | good | 1.3 | -0.62 | 3.58 |
| bouffette | good | 0.56 | -0.44 | 3.06 |
| bouffette | good | 1.3 | -0.96 | 5.39 |
| bouffette | bad | 0.56 | -0.84, 4.89 m forward of midships | -0.20, on the mast at 3.87 |
| bouffette | bad | 1.3 | -1.35, 4.19 m forward | -0.20, on the mast at 3.87 |

- **In the picture,** her great lateen's clew stood over her main's foot from every bearing. Now,
  on the good hand from her lee side, it stands off the foot by this much (in metres on the
  picture):

  | Sheet | 60° | 75° | 90° | 105° | 120° | 146° |
  |---|---|---|---|---|---|---|
  | 0.5 rad | 1.58 | 0.82 | 0 | 0.82 | 1.58 | 2.62 |
  | 1.3 rad | 3.18 | 1.65 | 0 | 1.65 | 3.18 | 5.27 |

  Square on her beam it is still drawn over the foot: it goes out toward the eye there, and its
  place fore and aft is her file's.
- **The hinge stretches the cloth** (judgement, for the owner's eye). Its clew keeps its height
  and its place fore and aft, so the foot runs farther from the tack at the car:

  | Sail | Edge | Old | 0.56 rad | 1.3 rad |
  |---|---|---|---|---|
  | great lateen | foot | 7.28 m | 9.46 | 13.16 |
  | great lateen | leech | 21.31 m | 20.45 | 18.31 |
  | bouffette | foot | 5.91 m | 8.18 | 11.84 |
  | mizen | foot | 3.60 m | 4.80 | 6.80 |

  A true hinge about the head's line would keep every length but lift the great lateen's clew off
  her deck, by about 1.0 m at 0.56 rad and 4.8 m at 1.3.
- **Her mizen's yard,** swung about her raked mizen mast, stands with its peak 0.19 m higher at
  0.56 rad and 0.90 m at 1.3. Its car is 0.10 and 0.47 m lower, and its length is 15.27 m as
  before. Her main is upright, so the great lateen's yard and the bouffette's are where they were.
- **Her mizen's cloth is clear of its mast** at every sheet from 0.3 to 1.48 rad. Measured
  athwart the mast at the mast's own place fore and aft, from her deck up, its outline stands to
  leeward of the mast's line by the yard's offset (0.20 m) at the least. Square to the cloth that
  is 0.17 m at 0.56 rad and 0.05 at 1.3, as every lug's and lateen's cloth stands off its mast. By
  the same measure it lay to windward of the mast's line by 0.01, 0.25, 0.56, 1.36 and 2.35 m at
  0.3, 0.56, 0.9, 1.3 and 1.5 rad.
- **The engine's probe** (its main raked 5.2 degrees), on the good hand at 1.3 rad: its clew 2.43
  m from her middle line, now 4.60. Its mast had crossed the cloth's plane by 0.28 m at the deck
  at 0.5 rad and 0.83 at 1.3; now it stands to windward of it.

**The mizen's and the bouffette's clews to windward on the good hand** (the owner asked whether
that is right too): **it was not right.** It came of the same swing about the slings' upright,
their clews forward of the slings. Both now go to leeward with their sheets (the table).

**The bouffette's abaft piece drawn as a figure eight, from larboard 79°: not in this mend, and
why.** It is not the swing's doing, and the swing could not mend it.
- **What it is.** At 1.3 rad from larboard 79° on the starboard tack, the bouffette's abaft piece
  is a thin triangle: its slings, its peak, and its leech where it meets the mast's plane. Its
  21.5 m2 are seen almost edge-on: the outline's straight lines close 1.55 m2 in the picture. Its
  bellied leech then crosses the straight line along the mast in the picture.
- **Old beside new.** The same happens on the old drawing, at the bearing where that piece turns
  edge-on: from 67 to 73 degrees there, and from 79 to 82 now, as the cut point on the leech
  moved. Over both tacks, sheets 0.3 to 1.48 rad and bearings 60 to 100 degrees on either side,
  the bouffette's pieces cross themselves in 131 views on the old drawing and 116 on the new.
- **Its cause** is how a piece is drawn: a bellied piece by its outline alone, and the cut at the
  mast's upright plane (`piecesAtMast`) leaving a sliver. That is V-d's ground, which the owner
  ruled comes after this hash (Part F, V-d). I take it into V-d's design.

**The lugs and the settees, for the same causes.**
- The first cause is not theirs: their clews lie abaft their slings and go out with their sheets.
- The second is theirs on a raked mast. On the good hand at 0.56 rad, by the same measure, the
  lugger's main and mizen lugs lie 0.04 and 0.65 m to windward of their masts' lines; her fore lug
  is clear.
- **Not built, for the lead.** The same swing about the mast's raked line would mend it, and would
  move the committed lugs and settee on raked masts on the good hand: the lugger's fore, main and
  mizen lugs and her taille-vent (raked 1.6 to 9.5 degrees), and the bilander's settee (2.8). The
  boats' masts stand upright. T-v4b's ask was the whole lateens, so I left these unmoved.

**Her mizen's clew on the bad hand: left as it was, for the lead** (the reader's finding).
- **What it is.** Her mizen's clew is filed 1 mm abaft its raked mast's line at its own height,
  and 0.85 m forward of its slings. So the press does not take it, and it stands where the swing
  about the slings' upright puts it, as before: 0.45 m to windward of the mast's face at 0.56 rad
  and 0.81 at 1.3. Below its slings the cloth stands off the raked mast to windward.
- **Why I left it.** The bad hand was to stay unmoved, and the owner saw the mizen right on both
  tacks ("The mizzen appears correctly on both tacks").
- **The edge.** A clew filed a few millimetres forward of that line would be held on the mast,
  0.45 m across. Drawing the bad hand too about the mast's raked line would hold the cloth on the
  mast all along it and take the edge away, but would move that outline: for the lead to rule.

### T-v5: the topsail over the tréou

**The cause.** With the tréou's yard crossed and standing, `squareCut` cut the topsail as a sail cut
to the yard below. Its clews went at nine-tenths of that yard's arms, and its head was solved from
its area against them and clamped at half its own yard. But the topsail was cut for her plain
sail, with no yard below.

**What is drawn now, and where** (`squareCut`, with `crossedForFlying`):
- **When:** the yard below is crossed only for its flying sail (every sail on it `flying`).
- **The head** is as cut with no yard below: HEAD_SPREAD (0.9) of its own yard, never narrowed to
  the file's area. Its own depth is its area over that head.
- **The clews** come down onto the yard below, within its arms. They spread from its own breadth
  toward CLEW_SPREAD of that yard by the share of the gap its own depth falls short of (judgement,
  where between). Its sheets go to the arms, as before.

**Her topsail with the tréou set** (her two files):

| | Old | New |
|---|---|---|
| head | 5.20 m (0.50 of its yard) | 9.35 m (0.90) |
| clews apart | 11.99 m (0.9 of the tréou's 13.32 m) | 9.89 m |
| depth | 7.80 m, the gap | 7.80 m |
| drawn area | 67.0 m2 | 75.0 m2 |

- **The area is not forced.** The drawn sail is 17.0 m2 (29 per cent) larger than her file's 58,
  since the sheeting stretches it. Clews at her own breadth would draw 72.9 m2.
- **The topsail alone,** the tréou's yard on deck, is as it was: 9.35 m head and foot, 6.20 m deep,
  58 m2. The tréou is as it was.

**The survey: every committed ship, every sail set.**
- **82 of the 109 square sails drawn on today's twenty files stand between two standing yards**,
  their clews on the yard below (the client's own branch, counted). The schooners' two fore
  topsails hang over a bare yard their files do not carry (`bareFoot`), their heads as cut: not
  among them. I first counted them in, 84; the reader caught it:

  | File | Sails |
  |---|---|
  | bilander | fore and main topsails and topgallants (4) |
  | brig, merchant brig | fore and main topsails, topgallants and royals (6 each) |
  | corvette, frigate, razee | the three masts' topsails, topgallants and royals (9 each) |
  | 74, 64, three-decker | the same nine, and the sprit topsail (10 each) |
  | hermaphrodite brig | fore topsail, topgallant and royal, main topgallant (4) |
  | cutter | topsail, topgallant (2) |
  | privateer schooner, topsail schooner | fore topgallant (1 each) |
  | smack | topsail (1) |

- **Narrowed below their own cut: 68 of the 82.** Each has its head solved from its file's area
  against its clews at nine-tenths of the yard below, the same arithmetic as her topsail's. None is
  clamped at half its yard; the narrowest heads are 0.57 to 0.78 of their yards, on the topsails
  and topgallants of the 74, the 64, the razee and the three-decker.

  | File | Between two yards | Narrower than their own cut | Heads, of their yards |
  |---|---|---|---|
  | bilander | 4 | 3 | 0.81 to 0.91 |
  | brig, merchant brig | 6 each | 4 each | 0.82 to 0.91 |
  | corvette | 9 | 8 | 0.81 to 0.93 |
  | frigate | 9 | 7 | 0.82 to 0.93 |
  | razee | 9 | 7 | 0.57 to 0.95 |
  | 74 | 10 | 10 | 0.69 to 0.90 |
  | 64 | 10 | 9 | 0.57 to 0.95 |
  | three-decker | 10 | 10 | 0.70 to 0.89 |
  | hermaphrodite brig | 4 | 3 | 0.82 to 0.90 |
  | cutter | 2 | 2 | 0.83 to 0.86 |
  | smack | 1 | 1 | 0.81 |
  | privateer schooner, topsail schooner | 1 each | 0 | 0.93 |

- **None of them moves.** None stands over a yard crossed only for a flying sail: the royals' yards
  are such, and nothing is set over them. Every figure, the frame and the bounds of all twenty
  files are the same (below).
- **A choice for the lead: the test as asked is not built.** "With a standing yard below, a square
  sail's head is never narrower than its no-yard-below cut" would move those 68 sails. Their heads
  stand for their files' areas, which the cases pin. One is the 64's sprit topsail, pinned at a
  9.30 m head and her file's 103 m2 by the slant, against Steel's 9.72 m and 15.43 m. Her topsail
  differs: she was cut for no yard below, so the area-solved head was never hers. I kept the rule
  to a sail over a yard crossed only for its flying sail, and pinned the twenty files unmoved. To
  take the wider rule, the 68 move and their pins move, declared old beside new: for the lead to
  rule on, not built.

### Today's twenty files, unmoved

Each file was drawn with every sail she can bend bent and set, sheeted as the trim wants at 40, 60,
90 and 135 degrees on either tack, braced to the limits, on the good hand, the bad and aback.
Every figure, the frame and the bounds are the same, old (f5f37eb) beside new. None carries a whole
lateen.

### Judgement, for the owner's eye

- **The hinge:** how far a whole lateen's clew stands out on the good hand, its height and place
  fore and aft kept as filed.
- **The mizen's yard on its raked mast:** its peak rises up to 0.90 m as it swings about the mast's
  line.
- **T-v5's "where between":** the clews spread from her own breadth toward the tréou's arms by the
  share of the gap her topsail's own depth falls short of.

### The pictures: for the coordinating session

The brief leaves the pictures to the coordinating session's live preview. A picture file in the
tree would also need a file my §7.1 row does not name. These are the views that show each mend,
her files at a3e3644, old (f5f37eb) beside new (a1f9330):
1. **The good hand from the quarter,** as the preview's picture 4: the starboard tack heading WNW,
   both lateens to leeward, from the lee quarter, by the wind and with the sheets eased.
2. **The same from the lee beam,** as picture 5.
3. **The bouffette bent in the great lateen's place,** on the good hand and the bad: on the bad it
   lies on the mast.
4. **The mizen from the weather quarter,** sheeted out: its cloth clear of its raked mast.
5. **The topsail with the tréou set, and alone,** as pictures 6 and 7: from larboard 101 degrees on
   the larboard tack.

I drew these through the page's own painter on scratch and looked at them; they show the table's
figures.

### The pins

**Moved, old beside new** (this package's own cases; in the notes, for a reader who did not move
them):
- `test_a_whole_lateen_lies_to_leeward_on_either_hand_and_against_its_mast_on_the_bad` (4):
  - the bad hand is pinned exactly where it was;
  - the good hand is pinned on the swing about the mast's raked line, its clew held out. The
    probe's clew was 2.43 m from her middle line, now 4.60; her peak is 0.07 m higher.
- `test_with_its_flying_sail_set_the_yard_below_takes_the_clews_as_before` is now
  `test_with_its_flying_sail_set_the_yard_below_takes_the_clews_within_its_arms` (2):
  - old: the clews at nine-tenths of the yard below's arms, 8.64 m apart, the head 6.22 m;
  - new: on that yard at the share of the gap, 6.93 m apart, the head 6.93 m; at 20 m2, 7.23;
  - the sheets to the arms, as before.
- `test_a_whole_lateens_short_luff_at_its_car_is_not_drawn_as_a_tongue` (6) is unchanged and
  passes: the swing keeps the luff's 0.30 m.
- `test_a_whole_lateen_is_brailed_and_furled_aloft_under_its_yard` (2): its depth is taken from
  the clew below its head as cut, which the swing keeps, where it took the set clew's. At f5f37eb
  the two were one; at a76311a the set clew stood out on its sheet and the festoons followed it
  (0.20 m lower at 25 degrees). Its assertions and figures are as at f5f37eb.
- `test_a_whole_lateens_clew_under_its_slings_goes_out_with_its_sheet_on_the_good_hand` (4): its
  plane's normal is taken to leeward, where it was turned toward the clew, so that its last
  assertion is not true by construction (the reader's finding). Its assertions are as they were.

**New** (35):

| Case | Cases | What it pins |
|---|---|---|
| `test_a_whole_lateens_clew_under_its_slings_goes_out_with_its_sheet_on_the_good_hand` | 4 | the clew out, the mast to windward of the cloth |
| `test_a_whole_lateens_clew_forward_of_its_mast_is_pressed_on_it_on_the_bad_hand` | 4 | the press; aback as it was |
| `test_with_its_flying_sail_set_the_yard_below_takes_the_clews_within_its_arms` | 2 | the head as cut, the clews |
| `test_no_square_sail_between_two_standing_yards_moved_with_the_topsail_over_the_treou` | 20 | every committed file |
| `test_a_whole_lateens_clew_is_held_by_its_sheet_only_while_its_cloth_stands_on_it` | 4 | brailed and loosed, both hands |
| `test_the_frame_reaches_about_the_whole_lateen_no_farther_than_it_goes` | 1 | the frame's reach |

That makes 208 in this package, one of its own renamed (its one case now two), none of the base's
removed or renamed. No threshold moved, and `tests/test_pictures.py` is untouched.

| Mutant | Fails |
|---|---|
| T-v5's cut on every yard below | 14 |
| no T-v5 | 2 |
| no lean of the clew | 6 |
| the lean on top of the swing | 6 |
| the old swing on the good hand | 6 |
| no press on the bad hand | 2 |
| pressed aback too | 2 |
| the good hand's swing on either hand | 6 |
| the sheet's hold in every state | 4 |
| the mast's press in every state | 2 |
| the clew's hold added to its swing's reach, as at a76311a | 1 |

### The reader

A reader who did not move the pins read the hash twice, at 6c6d1ef and at 33dc4c1.

**At 6c6d1ef.** Every pin's move and the eight mutants were as declared. It found two faults,
both mended at their cause in 33dc4c1 (above):
- **The festoons followed the sheet.** Brailed up, a whole lateen's festoons hung by the held
  clew's depth: the probe's after festoon 0.16, 0.39 and 0.51 m lower at 25, 45 and 85 degrees,
  her great lateen's 0.56 m at 0.56 rad and 1.26 at 1.3, not declared.
- **The frame took the clew's hold on top of its swing's reach:** 17.53 m about the probe's slings
  where its sail and yard go 10.42, so the probe was drawn smaller, its bounds up to 8.39 m wider.

It also found the mizen's bad hand not pressed (its clew 1 mm abaft its mast's line), left for the
lead (above), and five figures to correct: the share 0.18, the car 0.46, the measures at the masts
named, the sprit topsail's pin, the count.

**At 33dc4c1.**
- **The pins:** declared, none loosened. The brailed test is back to what it pinned at f5f37eb and
  now catches the hold-in-every-state mutant; the plane's normal to leeward makes that test
  stronger.
- **The notes' claims,** reproduced:
  - her great lateen and bouffette brailed, loosed and furled as at f5f37eb point for point;
  - the probe's reach 10.66 against 10.42 drawn;
  - her bounds the same as at f5f37eb in 13,824 scenes, more than my 6,144;
  - the stretch figures exact.
- **The frame:** no point of the sail or its yard escapes it at any sheet from 0 to 90 degrees by
  the quarter degree, on the probe and on her files; the tightest margin is 0.094 m.
- **The mutants:** as declared. Two more of its own: no sampling of the hold, caught (2); sampling
  every 15 degrees, not caught and harmless, since on these rigs the greatest reach falls at 0 or
  90 degrees, which are sampled.
- **Form:** clean.
- **One figure not reproduced:** 84 square sails between two standing yards. The client's own
  branch takes 82; the schooners' two fore topsails hang over a bare yard. Corrected in a1f9330,
  docs only.
- **Not checked by it:** the mizen's measure athwart its mast, and the lugger's 0.04 and 0.65 m.

### The tests on a1f9330

**The fast tier whole, on the hash against its base.** I ran it once on each tree, with
`-n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`, and compared them case by case from
their junit files.

| Tree | Cases | Passed | Skipped | Xfailed | Failed |
|---|---|---|---|---|---|
| the base, f5f37eb | 10,252 | 10,241 | 8 | 1 | 2 |
| the hash, a1f9330 | 10,286 | 10,277 | 8 | 1 | 0 |

- **Two browser tests of the base failed once,** both in `tests/test_pictures.py`.
  - The API door's case timed out: "the door did not get there in time", at 38.8 s, where it takes
    9.6 s on the hash.
  - The MCP bridge's case then found the watcher's station still held by the first: "No station
    is offered in this session".
  - My depth survey ran beside part of that run, at nice 15. Run alone on the base, the file passed
    twice, both cases. On the hash both pass.
- **No other case changed its outcome.** One is gone, renamed and declared:
  `test_with_its_flying_sail_set_the_yard_below_takes_the_clews_as_before`, now
  `..._within_its_arms`, its one case now two.
- **The 35 new cases all pass,** all in `test_view_geometry.py`:

  | Case | New |
  |---|---|
  | `test_no_square_sail_between_two_standing_yards_moved_with_the_topsail_over_the_treou` | 20 |
  | `test_a_whole_lateens_clew_under_its_slings_goes_out_with_its_sheet_on_the_good_hand` | 4 |
  | `test_a_whole_lateens_clew_forward_of_its_mast_is_pressed_on_it_on_the_bad_hand` | 4 |
  | `test_a_whole_lateens_clew_is_held_by_its_sheet_only_while_its_cloth_stands_on_it` | 4 |
  | `test_with_its_flying_sail_set_the_yard_below_takes_the_clews_within_its_arms` | 2 |
  | `test_the_frame_reaches_about_the_whole_lateen_no_farther_than_it_goes` | 1 |

- **The time:** 88 minutes on the base, with the survey beside part of it, and 68 on the hash.

**The slow tier, on a1f9330:**
- **The touched files' slow-marked cases** (`--slow -m slow`): 18 passed: the 12 browser plans, 4
  of the harbour's and 2 of the server's.
- **The touched files whole with `--slow`,** as at 6e99b66: 1,670 passed, none failed or skipped.

  | File | Passed |
  |---|---|
  | `test_view_geometry.py` | 1,369 |
  | `test_view_action.py` | 105 |
  | `test_server.py` | 61 |
  | `test_harbour.py` | 52 |
  | `test_flag_drawings.py` | 27 |
  | `test_practice.py` | 25 |
  | `test_browser_probe.py` | 13 |
  | `test_map_view.py` | 9 |
  | `test_boat_drawing.py` | 7 |
  | `test_pictures.py` | 2 |

- **`tests/test_pictures.py` and `tests/test_view_geometry.py` whole with `--slow`:** 1,371 passed.
- **`--slow -m every_hull`,** as the coordinating session asked: 1,379 passed.
- **The viewer's truths** (`-k "truth_7_43 or truth_7_44"`, with `--slow`): 20 passed.
- **No harbour or browser test failed on the hash.**
- **Geometry case counts,** slow included: 1,335 on f5f37eb and 1,369 on a1f9330. That is the 35
  new less the one renamed. None of the base's cases is otherwise removed or renamed.
- **Lint and line endings:** `ruff check` and `ruff format --check` are clean on the test file, and
  no Python line added is over 100 characters. `git diff f5f37eb..a1f9330` holds no carriage
  return.
- **No threshold moved,** and `tests/test_pictures.py` is untouched.
- **Commits:** each one's author is as the cloud gives it, with no trailer. No file or message
  names an AI model or its maker, beyond the branches' own names.

### Next: the boat's viewer list, then V-d

- **The boat's test, untouched.** The coordinating session asked that
  `test_no_committed_file_tows_a_boat_so_none_is_drawn`, which the engine's builder moves on its
  branch, be left alone in this hash. It is: this hash's hunks in `tests/test_view_geometry.py`
  end about 750 lines above it.
- **The order of the next work,** as the coordinating session set it: the boat's viewer list
  (Design-Package90-Boat.md §2.5, with B-7's step rescale) comes to me from it first, then the
  depth survey.
- **The survey is already measured** on this hash, in scratch, with a design and my pick. I hold
  its section until the boat's list is done, so that the work goes in the order set. The
  bouffette's figure eight goes into it.
- **The hash for T-v4b and T-v5 stays a1f9330.**

I stop here and wait for the coordinating session's word.

## 2026-12-05: V-d, the depth survey and a design (a document, on 2a37b408)

**A document only, for the owner: nothing is built from it** (the coordinating session's word,
after a1f9330 was merged onto `claude/pkg-90` at 2a37b408). The owner ruled that the survey
follow that hash (Part F, V-d), and set the work after it in order: the boat's viewer list, then
the lugs and the settee on raked masts (V-l), then this. So the design below waits for the
owner's word, and any build of it comes after V-l.

**The package's branch in it.** I took `claude/pkg-90` at 2a37b408 by fast-forward. It brought
docs only: the owner's words T-v6, V-p and V-l, and the preview's pictures 8 and 9. The client's
code there is a1f9330's. Every figure below is measured on that code's projection, with her
files at a3e3644 from her branch, in scratch.

**In short:**
- **At anchor and in working sail, the hull is nearly right.**
- **The rig is wrong wherever two big pieces overlap.** In working sail, 12.6 m2 a view on
  average is drawn in the wrong order by more than 0.3 m, 7.2 m2 by more than a metre. In light
  airs, with everything set, that rises to 23.3 m2 and 10.1 m2. The worst is the 74 in light airs
  from starboard 75 degrees, heeled: 149 m2.
- **Four causes.** Three are the painter's: one depth per piece; package 57's order; the upright
  cut at a raked mast. One is the hull's geometry: the schooners' streak is a hole, not an order.
  The bouffette's figure eight is the first and the third together, on a sail seen nearly edge
  on.
- **My pick:** mend it in the painter. Draw each set sail as tiles of its own surface and each
  spar in short pieces, every one sorted at its own middle, in a drawing list beside the figures.
  Simulated on six files, that takes away 83 per cent of the working-sail faults and 93 per cent
  of those deeper than a metre; in light airs, 78 and 89 per cent.

### How it was measured

- **A depth buffer in scratch.** Each view is projected by the client's own `project`, and every
  drawn figure is rasterised at the page's scale, 960 by 600 in the view box `ShipView.render`
  sets.
  - A sail of three or four edges takes the surface its drawn edges bound: a Coons patch of its
    curved edges. A sail cut at its mast takes its depth from its whole sail's surface, within
    its own outline.
  - Hull figures take their depth from their outline's triangles. Spars are strokes of their
    drawn width.
  - Per pixel, the figure the painter leaves on top is compared with the nearest figure.
- **A fault** is a pixel where the painter's top figure lies farther than the nearest by more than
  0.3 m. The checker's own error is below that: at 0.1 m the three-decker's side shows 34 m2 of
  slivers along its wales and bands, the depth across a long strip's triangles, and they fall to
  1.6 m2 at 0.3 m. At 1.0 m only gross faults are left.
- **Three states, all on the starboard tack:**
  - **As filed:** her sails as the files start, mostly furled.
  - **Working sail, 60 degrees off the wind:** every square sail but the royals, the sprit yards'
    sails and the tréou; every gaff, lug, lateen and sprit sail; the jib and the fore staysails.
  - **Light airs, 135 degrees off the wind:** every sail but the storm sails and those set in
    place of another, with the studding-sail booms rigged out.
- **The views:** 24 facings at heels 0 and 0.15 rad, on the twenty committed files and hers: 3,024
  views.
- **A first pass discarded.** It set the storm sails and alternatives too, and left the
  studding-sail booms housed. That drew each topmast studding sail's foot across its topsail to
  the far side of her middle line, a state the game does not make (it rigs the boom out to set
  the sail). Its studding-sail figures were the checker's state, not the painter's.

| State | Wrong by 0.3 m, a view | Wrong by 1 m, a view | Views over 1 m2 at 0.3 m | Most of it |
|---|---|---|---|---|
| as filed | 0.63 m2 | 0.22 m2 | 193 of 1,008 | the hull among itself, the bowsprit at the head, guns at the side |
| working sail | 12.55 | 7.24 | 742 | the headsails one over another; masts against courses and topsails; topsails against courses |
| light airs | 23.29 | 10.11 | 746 | the staysails one over another; square sails against staysails; yards under the sails above |

By ship, in working sail, a view at 0.3 m:
- the three-decker 54.1 m2, the 74 36.9, the razee 28.4 and the 64 28.2;
- the frigate 24.6, the hermaphrodite brig 17.1, the brigs 12.3 and the corvette 11.1;
- the lugger 9.9, the schooners 6.2 and 5.9, the cutter 5.7, the bilander 4.4, the smack 4.2;
- hers 2.0, and the boats 0.01.

### The faults and their causes

**1. One depth per piece: the most of it.** Each sail is one figure sorted at its centre. Where
two big sails overlap and their depths cross, whichever is sorted nearer covers the other over
the whole overlap.
- **The headsails, one over another.** In working sail the jib and the fore topmast staysail
  together make the largest pair, 2,729 m2 summed at 0.3 m. Each is sheeted to leeward at its own
  place, so from near the beam one lies nearer at its luff and the other at its leech. The worst
  is the three-decker from starboard 90 degrees, upright: 51.5 m2 of the fore topmast staysail
  drawn under the jib where it lies nearer.
- **The staysails between the masts,** in light airs, the same way: the three-decker's main
  topmast staysail over her middle staysail, 74.4 m2 from larboard 75 degrees, upright. Jib-headed
  sail against jib-headed sail (the jibs and the staysails) is 7,316 m2 summed in light airs, the
  largest of all.
- **A mast against its course.** The lower mast is one figure sorted at its middle, against a
  course bellied before it. It is drawn over the course where the course lies nearer, and under
  it where it does not: 1,138 and 1,005 m2 summed in working sail, the topmasts against their
  topsails 808 and 716. The worst is the three-decker from starboard 120 degrees: her whole main
  mast, 8.6 m2 of it, drawn over her main course, which lies nearer.
- **A gaff sail against a course,** on the hermaphrodite brig, whose fore sail and fore course
  hang on one mast: 23.7 m2 from starboard 105 degrees, heeled.

**2. Package 57's order: each piece sorted against its own mast's middle.** Package 57 moved a
sail's or a yard's sort point by its own mast's middle less that mast where the piece hangs, so
that a topsail set before its topmast's head is not drawn behind the mast from ahead. A sail on
the topmast and the yard below it, on the lower mast, are then sorted against two different
middles.
- **The 74 from astern, in light airs.** Her mizen topsail is sorted 0.70 m nearer than the
  crossjack yard its clews stand on (−18.08 against −17.37), so it is drawn over that yard, which
  lies nearer.
- **The three-decker in light airs from her starboard quarter, heeled** (135 degrees, 0.15
  rad). Nine yards are hidden under the sails sheeted to them, on all three masts, from her lower
  yards to her topgallant yards: 0.7 to 3.3 m2 each, the whole yard or most of it.
- Sail over yard is 470 m2 summed in light airs and yard over sail 440. Square sail against
  square sail, worst a topsail and the course below it on the lower mast, is 1,007 m2 in working
  sail: the same two middles, and one depth per piece.

**3. The upright cut at a raked mast (`piecesAtMast`).** A staysail or lug that reaches across its
mast is cut into the part forward and the part abaft, so the mast can be drawn between them. The
cut is the upright plane through the mast where the sail's centre is. On a raked mast, above and
below that height the mast stands off the cut, and that much cloth lies in the piece on the wrong
side of it:

| Ship | Sail, on | Rake | Mast off the cut, at the head; at the foot |
|---|---|---|---|
| privateer and topsail schooners | jib and fore staysail, fore mast | 11.3° | 1.58 m; 0.79 |
| hermaphrodite brig | jib; fore staysail; main staysail, fore mast | 10.3° | 1.72, 1.33, 1.36 m; 0.86, 0.67, 0.82 |
| tartane | mizen lateen | 10.0° | 1.20 m; 0.63 |
| lugger | mizen lug; main lug | 9.5°; 4.8° | 1.02, 0.95 m; 0.83, 0.82 |
| bilander | main settee | 2.8° | 0.43 m; 0.20 |

The worst is the hermaphrodite brig in light airs from starboard 105 degrees, upright. Her main
staysail's abaft piece is drawn behind her fore sail over 49.6 m2 where it lies nearer: the cut,
and one depth per piece. The cut alone would mend for this cause by cutting along the mast's
raked line (a shear of the path, which keeps its curves), but not the rest.

V-l, after the boat's list, swings the lugs and the bilander's settee about their raked masts on
the good hand. It moves their outlines and leaves this cut as it is: the cut is the painter's,
and design A below takes it away.

**4. The schooners' streak under the transom: a hole, not an order.** At facing 150, heel 0.147,
the deck shows through between the foot of the transom and the side's after strip. Drawn at four
times the page's scale, it is a thin pale wedge, and the depth buffer shows the same deck there,
since nothing nearer covers that pixel. No sort order and no depth test can cure it, as the hull's
notes found ("which no sort order cures"). It wants the hull's surface closed where the stern
meets the side: a mend in the hull's geometry, whichever design is taken.

**5. The bouffette's figure eight** (T-v4b, kept for here).
- **What the owner saw.** From larboard 79 degrees at 1.3 rad, starboard tack, the bouffette's
  abaft piece drawn as a figure eight.
- **What it is.** That piece, cut at its mast's upright plane, is a thin triangle seen nearly
  edge on: its slings, its peak, and its leech where it meets the cut. Its bellied leech crosses
  the straight cut in the picture. The piece is filled as one outline at one depth, so the
  crossing shows as two lobes.
- **Measured over T-v4b's sweep** (both tacks, the good hand, sheets 0.3, 0.56, 0.9, 1.3 and
  1.48 rad, bearings 60 to 100 degrees on either side every 3 degrees: 280 views):
  - a piece's outline crosses itself in 116 views on a1f9330, 131 before it (the count in the
    T-v4b section);
  - the whole sail's outline, uncut, crosses itself in 127.
- **So the cut is not the whole cause.** A bellied sail seen nearly edge on turns over in the
  picture, its leech passing across its luff, as the cloth does. Filled as one outline at one
  depth, cut or whole, it shows as a figure eight.
- **Under design A** the sail is drawn whole, as tiles of its surface, each at its own depth, and
  the cut is gone. Where the cloth turns over, a few tiles fold:
  - with 5 by 5 tiles, in 99 of the 280 views: at most 3.2 per cent of the sail's drawn area in a
    view, and 0.18 per cent over the sweep;
  - with 3 by 3 tiles, in 70 views: at most 7.0 per cent, and 0.35 per cent over the sweep.

  Those tiles lie along the turn, so the sail shows as the thin turned shape it is, with no lobe
  filled across it.
- **Under B** it is drawn exact. **Under C** it is not mended: C orders whole figures, and the
  turned outline is one figure.

**6. The hull among itself: small.** As filed, 0.63 m2 a view at 0.3 m.
- The worst is the three-decker from larboard 15 degrees, heeled: 8.7 m2 in many slivers of
  under half a square metre each, the bowsprit over her head and her wales and bands at the
  side.
- Also the 74's quarter gallery drawn under her side where it stands proud (2.6 m2 from 300
  degrees, heeled), and a gun carriage at a port drawn over the side (58 m2 summed at 1 m over
  1,008 views).

### Designs, my pick first

**A. Mend it in the painter: tiles and short pieces, each at its own middle (my pick).**
- **What it is:**
  - `project` keeps its figures as now, for the tests and the titles, and also returns a drawing
    list.
  - In that list each set sail is drawn as tiles of its own surface, the Coons patch of its drawn
    edges (four by four or five by five), and each spar as pieces of a metre or two on the page.
  - Every piece is sorted at its own middle, the hull's layers kept. Package 57's shift and the
    upright cut at the mast are then not needed in the list: tiles and pieces meet each other
    where they are.
- **What a player sees,** simulated in scratch on six files (the brig, the lugger, the privateer
  schooner, hers, the frigate and the three-decker; 16 views each), summed m2 at 0.3 m / 1 m:

  | State | Now | 3 by 3 tiles, 2 m pieces | 5 by 5 tiles, 1 m pieces |
  |---|---|---|---|
  | as filed | 58.7 / 21.6 | 47.0 / 14.3 | 44.4 / 14.1 |
  | working sail | 1,588 / 890 | 562 / 186 | 266 / 62 |
  | light airs | 2,760 / 1,128 | 1,221 / 332 | 614 / 124 |

  - The headsails, the staysails and the masts come out right over nearly all their overlaps.
  - What is left is where two surfaces lie closer than a tile's span or cross each other. It is
    drawn as a step along the tiles' edges, not over the whole overlap.
  - The hull is untouched.
- **Cost, moderate.**
  - In `client/projection.js`, the drawing list: the patch, the tiles, the pieces and their sort,
    about 250 lines. In `client/shipview.js`, drawing the list, about 40.
  - The tests of the figures stand. The tests of the painter's order, in
    `tests/test_view_geometry.py` and the hull's tests, move to the list, declared old beside
    new.
- **Risk:**
  - **Seams:** a hairline between tiles where the antialiasing meets. Each tile is drawn with a
    hairline stroke of its own fill, and the sail's edge stroke only along its outer edges.
  - **More shapes in the page:** the three-decker in light airs draws 36 sails and 43 spars
    among about 1,600 shapes. With 5 by 5 tiles and 1 m pieces, that becomes 875 tiles and 518
    pieces, about 2,900 shapes in all. I judge that within what SVG draws at this size on each
    redraw, but I have not timed it in a browser: a build would time it first.
  - **The order's tests:** a broad set, to be moved with care and read by a reader who did not
    move them.

**B. True depth per pixel: the ship drawn through WebGL.**
- **What it is:**
  - The ship drawn in a WebGL canvas under the SVG, which keeps the sky, the sea, the effects and
    the captions.
  - Sails as meshes of their surfaces, hull strips as triangles, spars as screen-wide quads, all
    against a depth buffer, with multisampling.
- **What a player sees:** every crossing right, by construction. Where the model's own surfaces
  pass through each other, they are shown passing through, as the checker shows them.
- **Cost, high:**
  - a second renderer, 600 to 900 lines;
  - the states' strokes and dashes (spars sent down, a sail blown out) redone in it;
  - the effects layered against it;
  - the ship's picture for the model (`ship_view`, through headless Chromium) made by WebGL
    under SwiftShader.
- **Risk, high:**
  - GPU and driver variance;
  - the antialiasing of 1 to 3 px spars;
  - the picture tests' floors for strokes and spread may move;
  - two drawing paths to keep in step.

**C. A mix: one figure per sail, ordered pair by pair by their depth where they overlap.**
- **What it is:** Newell's order. For each pair of figures that overlap on the page, sample both
  surfaces over the overlap and order the pair by the nearer, then sort topologically. Split a
  figure only where a cycle remains.
- **What a player sees:** at least what A gives, with no seams, and exact wherever two surfaces
  do not cross.
- **Cost, high:**
  - polygon overlap in the painter;
  - cycles, which staysails fanned between masts make;
  - about ten thousand pair tests for the three-decker in light airs, most rejected by their
    boxes.
- **Risk, medium to high:** cycles in practice, and an order the tests can pin only through the
  same machinery.

**My pick is A.** It takes away most of what a player sees wrong, in the client alone, at
moderate cost and with a known mitigation for its one new risk, and it mends the bouffette's
figure eight, which C does not. Then C's pair test only where A
leaves something the owner still sees. B only if the owner wants the drawing exact: its cost, and
the risk to the picture the model is shown, are out of proportion to what A leaves.

**Whichever is taken:** close the hull at the schooners' stern (cause 4). The small hull faults
(cause 6) are mended one by one as found: B would cure them, A does not touch them.

### The pictures: for the coordinating session

V-d asks for pictures across ships and angles. The brief leaves the pictures to the coordinating
session, and a picture or a design note would need a file my §7.1 row does not name, so under
the stop rule I wrote none. These poses show each cause. "Starboard 75" is 75 degrees from
her bow on her starboard side, her weather side on the starboard tack:
1. **The three-decker in working sail,** starboard tack, 60 degrees off the wind, from starboard
   90, upright: the jib over the fore topmast staysail (cause 1).
2. **The three-decker the same, from starboard 120:** her main mast drawn over her main course
   (cause 1).
3. **The three-decker in light airs,** 135 degrees off the wind, from starboard 135, heeled: her
   yards hidden under the sails above (cause 2).
4. **The 74 in light airs, from astern:** the crossjack yard under her mizen topsail (cause 2).
5. **The hermaphrodite brig in light airs, from starboard 105:** the main staysail's abaft piece
   hidden behind the fore sail (causes 3 and 1).
6. **A schooner at anchor, from starboard 150, heeled 0.147:** the pale streak under the transom
   (cause 4).
7. **The tartane, starboard tack, the bouffette set at 1.3 rad, from larboard 79:** the figure
   eight (cause 5).

I drew each through the checker in scratch, as three panels (the painter, the depth buffer, and
the disagreement in red), and looked at them. They show what the text says.

### The stop rule

- **Not written:** pictures or a design note under `docs/playtests` or `docs/design` other than
  this report. Both need a file my row does not name. If wanted, the coordinating session takes
  the pictures from the poses above, or names a file for them.
- **Not committed:** the checker, the survey and the simulation. They are scratch, under the
  session's scratchpad (`vd/zcheck2.py`, `vd/survey2.py`, `vd/survey3.py`, `vd/sim.py`,
  `vd/bouf.py`, and the instrumented copies of the projection, `vd/proj_inst.js` and
  `vd/proj_sim.js`). A builder of A would want the checker as a test; it needs a file my row does
  not name.

### Next

- **For the lead, recorded at 5ebe616e and not built** (as the coordinating session noted): the
  wider T-v5 rule, the 68 square sails drawn narrower than their own cut between two standing
  yards; and her mizen's edge on the bad hand.
- **The boat's viewer list** (Design-Package90-Boat.md §2.5, with B-7's step rescale) comes
  next, once the engine's served `boats` fields are merged onto `claude/pkg-90`. The coordinating
  session will tell me when, and I do not merge the engine's branch.
  `test_no_committed_file_tows_a_boat_so_none_is_drawn` is left as it is until then.
- **Then V-l,** its own small hash, which does not hold the tartane. **Then V-d's build,** if the
  owner takes a design.

I stop here and wait for the coordinating session's word.

## 2026-12-06: the boat's viewer list, the hash 770cc05 on `claude/pkg-90-viewer`

**The reported hash is 770cc05 on `claude/pkg-90-viewer`.** It carries the boat's viewer list
(Design-Package90-Boat.md §2.5; the owner's T-h, B-1 and B-7) in its own small hash. It
follows the tartane's hash and does not hold it (the owner's B-11: "No, it can follow").

**The package's branch in it.** I merged `claude/pkg-90` at 83c6ac9c by a merge commit, 12cf098:
the engine's part, with every ship's boat served. My V-d report's commit was not on the
package's branch, so it could not be taken by fast-forward. The package's branch has since gained
73695314, one line of Part F (B-11); the coordinating session allowed either as my base, and I
kept 83c6ac9c, where the tiers ran. **The base for every comparison below is 12cf098.**

| Commit | What |
|---|---|
| 12cf098 | the merge of `claude/pkg-90` at 83c6ac9c |
| ca45d94 | every ship's boat drawn astern while her served place is in tow, the frame holding her box only then, so the view rescales at a step; and its cases |
| fad4699 | the notes, under "Package 90, the viewer" |
| 770cc05 | its reader's findings: the static drawing pinned for every ship, the scale table's page and scene, the guard's name, the drawing's comment |

Beyond 12cf098 the hash changes `client/projection.js` (`towedBoatFigures` and one comment),
`tests/test_view_geometry.py` and the notes, and this report.

### The cause, measured

- **The drawing chose the boats to draw by the graph's `towed`.** The client fetches the graph
  once, on following her (`client/app.js`). Every committed file's boat is served `towed` false,
  aboard, so a boat veered astern afterwards was never drawn. The brig's launch in tow drew 0
  figures on the graph as fetched, and 13 on a graph fetched again afterwards.
- **The frame held her box wherever the graph said `towed`,** in tow or not: T-f's fixed frame,
  taken for the boat by V3.

### What is drawn now, item by item (§2.5)

1. **Every ship's boat is served:** the engine's part, read as served.
2. **She is drawn astern on her painter while in tow, for every ship.** `towedBoatFigures` draws
   each boat the graph serves while the snapshot serves her `place` "in_tow", by V3's drawing:
   12 m (TOWED_ASTERN_M) from the taffrail to her stem head, on the yawl's lines at her length.
3. **The view rescales in one step.** The frame holds her box while she is drawn, and not while
   she is aboard, away or lost. `ShipView.render` works the view box from the bounds at every
   render, so the view rescales at the snapshot that changes her place, and at no other (B-7: a
   step). The lateen yard's fixed frame stays as ruled.
4. **The pins move,** old beside new (below).
5. **Aboard, she is not drawn.** Nor is she drawn away or lost.

Beyond the list:
- **A static drawing,** with no snapshot, draws her as the graph serves her: in tow where
  `towed`. The client always draws with a snapshot.
- **A second boat in tow** hangs from the transom of the boat before her in tow, or from the
  taffrail where no boat before her is in tow. Before, she hung from that boat's place, empty
  while that boat was away.
- **`in_tow` is still served beside `place`,** and the drawing reads `place`. The two agree on
  every snapshot the engine serves (`boat_place`), so no case can tell which is read.

### What a player sees: the ship drawn smaller while her boat is in tow

Her drawn scale in tow over aboard, by the view box `ShipView.render` sets. The pose: unheeled,
her head east in 12 kn from the north. That is the larboard tack, so her starboard beam is her
lee side, the view the game opens on. The step hangs on the page's shape, so two pages are
given: 960 by 600, and the model's picture at 960 by 720.

| Ship | Boat | Lee beam, 960 by 600 | Lee beam, 960 by 720 | Weather quarter (larboard 135°) | Right astern |
|---|---|---|---|---|---|
| smack | the boat, 11 ft | 0.775 | 0.660 | 0.975 | 1.000 |
| bilander | the long-boat, 18 ft | 0.813 | 0.732 | 0.975 | 1.000 |
| brig | the launch, 25 ft | 0.876 | 0.784 | 0.988 | 1.000 |
| frigate | the launch, 31 ft | 0.882 | 0.882 | 0.996 | 1.000 |
| cutter | the boat, 15 ft | 0.930 | 0.775 | 0.987 | 1.000 |
| three-decker | the launch, 31 ft | 0.988 | 0.889 | 0.994 | 1.000 |

The notes give all fifteen ships. From right astern the boat lies along the line of sight. On
the wider page a tall ship's view is set by her height, so her boat widens it little.

**Today's twenty files are unmoved as they start.** I compared every committed file old (12cf098)
beside new, with her boat aboard as served at the start: her sails as filed, then with every sail
she can set, and as a static drawing. Every figure, the frame and the bounds are the same at 16
bearings and two heels. The five boats' own files serve no boat and draw none.

### The pins, old beside new

- **`test_a_boat_away_from_her_painter_is_not_drawn_and_the_frame_holds_her_place`** is now
  `..._and_the_frame_lets_her_go`.
  - Old: `away["frame"] == in_tow["frame"]`.
  - New: the frame away is the ship's alone, as with no boat served. The frame in tow is that
    plus her box's eight points.
  - Its least x is taken over the box, where it was taken over the whole frame in tow: the same
    point, her transom.
  - The old name is gone.
- **`test_a_boat_towed_astern_is_drawn_on_her_painter_at_her_length_on_the_water`** and
  **`test_no_committed_file_tows_a_boat_so_none_is_drawn`** are as the engine left them. Only
  their docstrings' words on what the drawing reads changed, and their assertions pass.
  - The guard keeps its name. It is a guard on the files, none of which tows a boat as filed.
  - The case that veers every ship's boat astern is the new one, which §2.5 item 4 foresaw.
- **New: 21.**
  - `test_every_ships_boat_is_drawn_while_in_tow_and_the_view_rescales_in_one_step`, 20 cases,
    one per committed file. Her graph is served once with her boat aboard. Then come her
    snapshots: aboard, veered astern, away from the tow, hoisted in again and lost; and the
    static drawing.
  - `test_a_second_boat_in_tow_hangs_from_the_boat_before_her_in_tow`, 1 case.
  - On the old drawing 17 of them fail: the fifteen ships with a boat, the second boat, and the
    away case. The five boats' own files pass on both.
- **No threshold moved,** and `tests/test_pictures.py` is untouched.

### Its reader

A reader who did not move the pins read fad4699 and found no fault in the code or the tests.
Every figure in the notes reproduced. They checked:
- §2.5's items;
- each pin's declaration, by a syntax-tree diff of the test file;
- the count: 1,369 cases at the base, 1,390 now;
- the 17 failures on the old drawing;
- the scale table, against `ShipView.render` itself;
- the twenty unmoved;
- the brig's 0 and 13.

**Ten mutants.** Eight failed.
- **One passed, and is mended:** a static drawing that draws every boat served, whatever her
  `towed`. The static drawing is now in the case of every ship, which fails 15 times on that
  mutant.
- **One passes, as it must:** `in_tow` read for `place` (above).

**Mended at the cause, at 770cc05:**
- **The scale table** now names its page and scene, with the model's picture beside it. The
  reader measured the step there as larger.
- **The guard's name** is explained.
- **The renamed case's narrowed least x** is declared.
- **Two citations** in the notes are corrected.
- **The drawing's comment** said a second boat hung from the first's transom; it no longer does.

**The branch's name** is the one word in the notes the reader thought borderline under the rule
on names. The notes no longer name it. This report names the branches, as the brief asks.

### The tests

The fast tier, with four workers, on the base and on the hash:

| | Base 12cf098 | Hash 770cc05 |
|---|---|---|
| Passed | 10,341 | 10,364 |
| Failed | 2 | 0 |
| Skipped | 8 | 8 |
| Xfailed | 1 | 1 |
| Time | 70 m 28 s | 65 m 50 s |

- **Two browser tests of the base failed once, on a tree with my files** (the base holds my
  earlier viewer work):
  - `test_the_api_door_shows_the_model_the_chart_and_the_ships_view_and_the_stub_says_what_it_saw`:
    the door did not get there in time.
  - `test_the_mcp_bridge_returns_the_chart_and_the_ships_view_as_images_that_are_not_blank`:
    the station was still held.
  - Run again alone on the base, each passed twice (18.6 s, 17.8 s). On the hash both pass in
    the whole tier.
- **The ids:** 22 are new on the hash and 1 is gone. The new are the 21 cases and the renamed
  case's new name; the gone is its old name. Every other id passes on both, save the base's two
  above.
- **The skipped eight and the xfailed one** are the same ids on both, the base's own.

The slow tiers, on the hash:
- `-m slow` on eleven files (the view, the browser, the harbour, the pictures, the boats): 18
  passed (4 m 29 s).
- `--slow` on the pictures, the view's geometry and the boat in tow: 1,511 passed (4 m 40 s).
- `-m every_hull`: 1,379 passed (5 m 24 s).

No test was skipped, xfailed or loosened by me, and no threshold moved.

### Pictures: for the coordinating session

The brief leaves the pictures to the coordinating session's live preview. These poses show the
list:
1. **The brig at sea in a light breeze,** before and after `veer the boat astern`, from her lee
   beam (the view the game opens on): the launch astern on her painter, and the step.
2. **The smack, the largest step,** her boat in tow, from her lee beam.
3. **The three-decker, her launch in tow, from right astern:** the boat painted over her hull,
   nearer. **And from ahead:** the boat under it.
4. **The frigate cleared for action** with little way on: the launch towing astern at the end,
   from her lee quarter.
5. **The bilander, her long-boat in tow, from her lee quarter.** She has no hull file of her own,
   and is drawn on the yawl's lines at her 18 ft.
6. **`send the boat` from the tow:** the boat not drawn while she is away, and the view back to
   the ship's alone at that step.

### Not built, as the design leaves it

- The boat drawn on the booms while aboard, and each boat her own place and drawing (§3).
- A rescale eased over seconds in place of the step. B-7: "the viewer's builder may refine it
  later".

### Next

The owner's reorder (Part F, V-o) puts the pilot first and V-l last:
- **The WebGL pilot (V-g), now,** on its own branch `claude/pkg-90-webgl-pilot`, cut from
  `claude/pkg-90` at ebba8e5c and never merged. Pushing to that branch was allowed in this
  session. Its report is on that branch's own copy of this file.
- **V-l, last:** the lugs and the bilander's settee on raked masts, swung about the mast's raked
  line on the good hand. It is its own small hash, which does not hold the tartane.

This hash is whole. I go on with the pilot on its own branch, as ordered.

## 2026-12-06: V-l, the lugs and the settee swung about their raked mast's line, at 051d45c

The owner's ruling of 2026-12-05 (Part F, V-l): "Yes, after the boat list". The order put it
last, after the pilot (V-o, V-g4). It is its own small hash on this branch: the
commit 69c257d on 5aac478, then the package's branch at 0876d794 merged in by a merge commit,
051d45c, as the coordinating session ordered. Nothing was rebased. The merge brings only the
owner's words (V-g8 to V-g26) and the pilot's four pictures. It touches no viewer file and needed
no hand. It does not hold the tartane. V-l touches `client/projection.js`,
`tests/test_view_geometry.py` and `docs/dev/TuningNotes.md` (under "Package 90, the viewer", V-l).

### The cause

T-v4b's second cause, on the lugs. A lug's cut, and a settee's, swung whole about its slings'
upright by its sheet's angle, on either hand. Below the slings a mast raked aft stands forward of
that upright, so the cloth there swung to windward through the mast.

**Measured old (5aac478) beside new, on the good hand.** T-v4b's own measure is the drawn outline
athwart its mast at the mast's own place fore and aft, from her deck up, to leeward of the mast's
line. By it:

| Sail | Rake | 0.3 rad | 0.56 rad | 0.9 rad |
|---|---|---|---|---|
| lugger, main lug | 4.8 degrees | 0.19 / 0.19 m | -0.04 / 0.19 | -1.02 / 0.20 |
| lugger, mizen lug | 9.5 | -0.12 / 0.19 | -0.65 / 0.20 | -1.23 / 0.20 |

Her fore lug (1.6 degrees) and the bilander's settee (2.8) were clear by it at these sheets.

A second measure holds at every sheet: where the mast's raked line stands against the plane of
the drawn tack, throat and peak.
- **Old:** the mast's line at the deck stood to leeward of that plane, through the cloth, by up
  to 1.55 m (the mizen lug at 1.3 rad), and on the settee by up to 0.26 m.
- **New:** it runs beside the plane, to windward of it, as far at the deck as at the slings: a
  mast's half-diameter times the cosine of the sheet's angle.

The tables are in the tuning notes.

### What is drawn now (`client/projection.js`, `lugCut`)

- **On the good hand, on a raked mast,** the cut swings whole about its pivot mast's raked line
  through its slings, as a whole lateen's has since T-v4b. Every length is kept. The good hand is
  the yard and the cloth to leeward, not aback.
- **A lug topsail** swings with its lower lug, its clew at that lug's peak.
- **The settee's sheet block** is placed by the same swing. On the bilander it stands 0.026 m
  farther to leeward.
- **As before:**
  - the bad hand, aback and lowered;
  - the clews, not held out by their sheets as a whole lateen's are (they lie abaft their
    slings);
  - every upright mast, to the last digit: the boats' lugs.

**What moves.** Every committed file was compared old beside new: as filed, as a static drawing,
and with every sail set at 0.56 rad, the lugs on the good hand and the bad, on both tacks. Every
figure and the frame were compared, point for point.
- **The lugger:** her fore, main and mizen lugs and her two lug topsails, with their yards, sheets,
  and the topsails' braces and lifts.
- **The bilander:** her settee, its yard, its sheet and its derrick.
- **Nothing else moves, and no frame does.**

A corner moves at most 0.84 m at 0.56 rad and 1.84 m at 1.3 rad, both on the mizen lug, carried out
on its longer arm about the raked line. Her taille-vent files no cut and is drawn from its yard,
unmoved; T-v4b's list had named it.

### Found beside it, for the lead: the lugger's fixed frame does not hold her lugs

Her frame swings each lug yard about its middle by half its length, as every yard. A lug is slung
a third from its fore end, and her lug topsails stand above her lower mastheads.

**The fault was there before V-l.** Her topsails rise above her bounds by 5 to 8% of their height
at every sheet.

**V-l makes it larger in width.** The swing about the raked line carries a clew below the slings
out on a longer arm. Seen from ahead or astern, eased off past 0.9 rad, her lugs run past her
bounds' sides:

| Sheet | 0.9 rad | 1.1 rad | 1.3 rad | 1.48 rad |
|---|---|---|---|---|
| old | within | 2.4% | 5.5% | 6.9% |
| new | 4.2% | 9.7% | 17.1% | 20.9% |

**The mend.** Her frame would take each lug yard about its slings, reaching its cut's and its
topsail's furthest corner, every way, at the heights its swing reaches, as the whole lateen's
frame does. That moves her bounds, and so her scale, in every state: a rescale, for the lead and
the owner to rule on (T-f, B-7). Not built.

The bilander's frame holds her settee at every sheet, old and new.

### The tests

All on the merged hash, 051d45c, with four workers, beside the commit 69c257d's own run before
the merge:

| | 69c257d | 051d45c |
|---|---|---|
| The fast tier | 10,368 passed, 8 skipped, 1 xfailed (87 m) | 10,368 passed, 8 skipped, 1 xfailed (71 m) |
| `-m slow` on eleven files | 18 passed (5 m 17 s) | 18 passed (4 m 55 s) |
| `--slow` on the pictures, the view's geometry and the boat in tow | 1,515 passed (5 m 52 s) | 1,515 passed (5 m 4 s) |
| `-m every_hull` | 1,379 passed (7 m 56 s) | 1,379 passed (6 m 6 s) |

- **The same ids on both:** the fast tier's 10,377 ids are the same on both hashes, each in the
  same state. The skipped eight and the xfailed one are the suite's own.
- **No test failed on either.**
- **ruff** is clean, and no Python line is over 100.

No test was skipped, xfailed or loosened by me. The pins that moved are in the tuning notes under
"Package 90, the viewer", V-l, old beside new.

### Poses, for the coordinating session

1. **The lugger close-hauled on the starboard tack, her lugs on the good hand at 0.56 rad,** from
   her lee bow, old beside new. Her mizen lug's cloth, which came through the mizen mast below the
   slings, now stands to leeward of the mast all the way down.
2. **The same eased off to 1.3 rad, seen from right ahead:** her main lug's clew out on the swing.
   This is the frame's finding: the clew runs past the view's side.
3. **The bilander on the larboard tack, her settee at 0.9 rad,** from her lee quarter: the
   settee's luff beside the raked main mast.

### Found while checking the owner's pictures of (f), for the coordinating session

The combined pilot and its presentation are on the pilot's branch at 47d8080, in its own copy of
this report. There, V-g34's five items are answered under "The open faults". Two of them are in
the trunk's own code, not the pilot's, so they are written here as well. Neither is mended: V-l's
hash holds the lugs alone.
- **The caption runs off the picture at the quarter facings, in the trunk's plain picture.** At
  3465f79, and on this branch at 051d45c, the frigate's caption ends at 1,041 px of a picture 960
  wide at 48°, at 1,060 px at 135°, and at 775 px at the beam.
  - **The cause:** `client/shipview.js`, a viewer file, sets the caption's type at 3.5% of the
    view box's height, while its words grow with the facing. At a quarter the box is bound by its
    height, so the type is largest (25 px against 21 at the beam) where the words are longest.
  - **The mend proposed:** the type also bounded by the box's width, measured on the drawn words,
    or the words set in two lines. It moves the pictures, so their pins are to be checked first.
    It waits for an order.
- **The console's caption says "(to leeward)" for any facing** while the live view is at its own
  default. `facingWords` in `client/app.js`, not a viewer file, asks the live view's state, not
  the facing asked. The model's tool sends its own words, so its picture is right.

### The pilot's V-g36, for the coordinating session

V-g36's mend is on the pilot's branch alone: its code at cc370f4, and its note at 33768bf in
that branch's own copy of this report, under "V-g36". It mends the drawn sea's two jumps and
the page's clock, old beside new at 1x and 10x over an aged game. It touches no file of this
branch.

### Next

This is the last item of the order. I stop here and wait for the coordinating session's message.

## 2026-12-06: V-g37, the method for the coast's heights, on the pilot's branch

The coordinating session's order V-g37 (the owner's, at 74a5448c on the package's branch): the
method used to build Cartagena's coast with its real heights, for the chart session and its
sub-sessions, ports first.
- **It is on the pilot's branch alone,** in a file of its own,
  `docs/design/Method-Coastline-Heights.md`, at 9f72fa7. Its note is at 6f763af in that branch's
  copy of this report.
- **It is for the coordinating session to carry** onto the package's branch alone, docs only.
- **It touches no file of this branch.**

### Next

The owner says this closes the week's work. I stop here and wait for the coordinating session's
message.

## 2026-12-10: V-g39, package 135's step 1 planned on the pilot's branch at 324faf4

The lead asked, in nudge 165, for a one-page plan for package 135's step 1.
- **It is on the pilot's branch alone,** in a file of its own,
  `docs/design/Plan-Package135-Step1.md`, at 324faf4. Its commit touches nothing else.
- **Its note is at 657ec0e** in that branch's copy of this report. The note gives the facts
  checked for the plan, and the real build's steps with nudges 166 and 167 folded in.
- **It is for the coordinating session to carry** onto the package's branch alone.
- **It touches no file of this branch.** Nothing was begun from any branch that holds b5d60d36;
  neither this branch nor the pilot's knows that commit.

### Next

I stop here and wait for the coordinating session's message.

## 2026-12-10: the steps with nudges 168 and 169, on the pilot's branch at 0f5735b

The real build's steps now carry the lead's nudges 168 and 169, after the owner's V-g40.
- **They are in the pilot's branch's copy of this report,** at 0f5735b.
- **In step 1,** the sun is a named stand-in worked from the reckoning. The payload test
  follows the rule as rewritten and declares its exemptions. No WebGL picture's bytes are
  pinned.
- **In step 2,** the true sun, moon and stars are served to a tenth of a degree.
- **The step-1 plan at 324faf4 is not rewritten.** The note says how its items 7 and 8 now
  read.
- **The note corrects one fact in the plan:** a mark's bearing in the lookout's items is served
  to the nearest point, not true.
- **It touches no file of this branch.** Step 1 still waits for the tartane.

### Next

I stop here and wait for the coordinating session's message.

## 2026-12-10: package 135's seats' step planned on the pilot's branch at 5edfa2c

The lead asked in nudge 170 for a one-page plan: each seat's picture and chart of its own ship
(the owner's note 18).
- **It is on the pilot's branch alone,** in `docs/design/Plan-Package135-Seats.md` at 5edfa2c.
  Its commit touches nothing else.
- **What it proposes:** a painter kept by the server, a headless browser of its own, paints each
  station from its own hull's snapshot and drawing. No page paints for a station.
- **Its note is at c4d9938** in that branch's copy of this report. It holds what the reading
  found, the picture's cost as measured, and the owner's notes placed in the steps.
- **One fault beyond note 18:** the chart picture draws the player's pencil marks for every
  station, the player's own ship's included.
- **Notes 12 and 2, and today's clamp,** are proposed for a hash of today's view of their own,
  on this branch by my pick, since step 1 promises every pinned picture unmoved.
- **It touches no file of this branch.**

### Next

I stop here and wait for the coordinating session's message.

## 2026-12-10: the seats' step with nudge 171, on the pilot's branch at 409042f

The lead's nudge 171 is folded into the steps in the pilot's branch's copy of this report. The
seats' plan at 5edfa2c stands unrewritten. Two points are for the lead:
- **The idle time:** I propose letting the browser go after five minutes with no picture asked.
- **The director's chart:** its tool's words call it the player's chart and promise the
  player's pencil. I propose painting it from the player's ship; whether the director keeps
  the pencil is the lead's word.

It touches no file of this branch. Nothing is built.

### Next

I stop here and wait for the coordinating session's message.
