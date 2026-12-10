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

## 2026-12-06: the WebGL pilot, a first frame, on `claude/pkg-90-webgl-pilot`

**This branch is the pilot's alone.** It was cut from `claude/pkg-90` at ebba8e5c by the owner's
word (Part F, V-o), and is never to be merged. Pushing to it was allowed in this session.
Today's SVG view stays the default, and is unchanged.

**What draws.** A new file, `client/shipgl.js`, draws the ship through raw WebGL2, with no library,
no build step and no network. It takes `Projection.buildSkeleton`'s figures in the ship's own
metres, and replaces only the last step (the painter's order and the SVG elements) by triangles
drawn against a depth buffer:
- a sail of three or four edges as the Coons patch of its curved edges, 8 by 8;
- any other outline ear-clipped in its own plane, the shortest ear first;
- spars, lines and outlines as quads of the stylesheet's widths in pixels;
- the colours and widths read from style.css;
- the heel, the facing, the faces seen from one side only (`outward`) and the cut at the water
  (`sea`) done in the shaders, as `project` does them;
- the view box `ShipView.render`'s, from the same bounds.

The SVG still draws the sky, the sea, the caption and the effects, under the canvas.

**The switch:** `?view=webgl` on the page's address, or the key g. Beside the new file, it changes:
- `client/app.js`: the WebGL branch of `drawShip` and of the model's picture, and the switch;
- `client/index.html`: the canvas and the script;
- `client/style.css`: the canvas laid over the view.

**The first frame:** the three-decker in light airs, from her starboard beam, unheeled. That is
every sail she can set, 135° off the wind on the starboard tack. Her 2,230 figures make 23,427
triangles, on the same view box as the SVG's to the pixel.

**Seen already, to be judged against the depth checker in the measures:**
- **The hull's flush figures need their triangles laid on her curved side.** The first ear-clip
  fanned long chords across a strip of the side, and the bands broke behind them. The shortest
  ear first lays a strip rung by rung, and the bands are whole.
- **The port lids are drawn whole over the bands.** The SVG's painter lays part of each lid under
  a band's strip.
- **The lower studding sail at the fore** is drawn before the hull's bow, where the painter has it
  behind.

**The pose to look at:** the three-decker, every sail set in light airs, from her lee beam. Load
the page with `?view=webgl`, and press g to see today's view in its place.

**The committed tests are unchanged.** The server's, the pictures' and the harbour's files pass on
this branch: 109 passed, none skipped. The whole tier comes with the measures.

**Next, the measures:**
1. correctness against the depth checker on the named poses;
2. speed;
3. the look;
4. the model's picture;
5. a second ship;
6. the cost.

## 2026-12-06: the WebGL pilot's measures, on `claude/pkg-90-webgl-pilot` at ab026cf

The owner saw the first frame live and wrote two notes. In Part F, V-g2: "a plain upgrade". In
V-g3: "a further pilot is entirely reasonable". The six measures the pilot was briefed for come
first, in this section. The experiments come after, each in a section of its own. Nothing of the
pilot is to be merged; full integration is the lead's to rule.

### What the pilot is, file by file

| File | What |
|---|---|
| `client/shipgl.js`, new, 690 lines | the renderer: the mesh from the skeleton, the shaders, the draw |
| `client/app.js`, 84 lines added, 7 removed | the switch, the WebGL branch of `drawShip` and of the model's picture, the scene's sketch |
| `client/index.html`, 2 lines | the canvas and the script |
| `client/style.css`, 3 lines | the canvas laid over the view |
| `client/projection.js`, 3 lines | a sail's pieces carry their whole sail's path (`whole`); `project` does not copy it, so the SVG view is unchanged |

**The switches:**
- `?view=webgl` on the page's address, or the key g. Today's SVG view is the default.
- `&sketch=RANGE,BEARING[,EYE[,TURN]]` for the scene's sketch (measure 5).

**Since the first frame, three mends came from the checker and the look:**
- **A sail cut at a mast for the painter is drawn whole, once,** on its own curved surface. The
  depth buffer sorts it against the mast pixel by pixel. Laid flat, its pieces had stood off the
  surface: 15.5 m² of fault per view on the brig's jib, and 16.1 m² on the bouffette, at 0.3 m.
  Both are nothing now.
- **A hull strip is laid rung by rung** (the shortest ear first), so the bands and lids flush on
  her side are whole.
- **A flag's parts are laid in their drawing's order,** so the ensign's canton shows.

### 1. Correctness, against the depth checker

**The method.** V-d's checker (`zcheck2`, in scratch) and WebGL each draw every view at 960 by
600 pixels:
- WebGL draws a pass of each figure's number, and a pass of its depth in metres.
- For each pixel both cover, the checker gives the nearest figure and its depth.
- A fault is a pixel where the figure shown is a different one, farther than the nearest by more
  than the tolerance. The painter's (today's SVG) is measured the same way.
- A fault pixel is counted only where its four neighbours are faults too. The two rasterisers'
  edges differ by a pixel, and those pixels are not counted.

**The poses,** as named: working sail, 60° off the wind, and light airs, every sail she can set,
135° off. Each pose has 16 views: eight bearings, unheeled and heeled 0.15 rad. The tartane, with
her bouffette set, has 22 views: six more are in the bearings where its outline crosses itself.

The fault per view, mean, m² of the ship's own plane:

| Pose | Views | Painter, at 0.3 m | WebGL, at 0.3 m | Painter, at 1 m | WebGL, at 1 m | Views over 0.1 m² at 0.3 m, painter / WebGL |
|---|---|---|---|---|---|---|
| three-decker, working sail | 16 | 22.04 | 0.41 | 14.55 | 0.25 | 15 / 5 |
| three-decker, light airs | 16 | 51.50 | 0.40 | 22.30 | 0.25 | 16 / 5 |
| 74, working sail | 16 | 15.58 | 0.14 | 9.07 | 0.04 | 15 / 4 |
| 74, light airs | 16 | 40.32 | 0.14 | 16.91 | 0.04 | 16 / 4 |
| hermaphrodite brig, working sail | 16 | 10.85 | 0.02 | 6.20 | 0.00 | 14 / 1 |
| hermaphrodite brig, light airs | 16 | 29.35 | 0.02 | 14.81 | 0.00 | 16 / 1 |
| tartane, the bouffette's figure eight | 22 | 2.44 | 0.00 | 1.29 | 0.00 | 20 / 0 |

- **Of the painter's fault, WebGL shows the nearest figure on 98% to 100%,** pose by pose. On the
  tartane the share is 90%; the rest is pixels on an edge.
- **The bouffette's figure eight is drawn right in every view.** Where its outline crosses itself
  as seen, its whole surface folds, and the depth buffer draws the fold. The painter faults in 20
  of the 22 views at 0.1 m.
- **What is left of WebGL's fault is the hull at her stern:** the transom against the side, and
  one strip of the side against another. A strip there is far from flat: one runs from the side
  under the counter to the keel. The checker lays it flat on the screen, and WebGL flat in its own
  plane. The two flat forms of one bent outline differ by up to 1.85 m inside it.
- **Where both show the same figure,** its depth differs by more than 0.3 m over 0 to 4.6 m² per
  view. That is the same cause, and it is not counted, since the figure shown is the same.
- **A real build would lay the hull's surface from her stations,** not from her strips' outlines.
- **The checker's own form moves this little.** With its ear-clip taking the shortest ear first,
  WebGL's fault at 0.3 m is 0.77 m² on the three-decker, 0.09 on the 74, 0.06 on the brig and 0
  on the tartane.

### 2. Speed

**The setting.** The three-decker in light airs: 2,230 figures, 23,263 triangles. The view is 960
by 600, in headless Chromium, the preview's kind of browser. **Its WebGL2 is software:** ANGLE on
SwiftShader, run on the CPU. Times are the median of three runs, in milliseconds.

| | SVG | WebGL |
|---|---|---|
| **A new snapshot,** script | 15.5 (skeleton 4.4, project 4.4, render 6.2) | 22.6 (skeleton 5.1, mesh 16.0, upload 2.1, draw 0.2) |
| **A turn of the view,** script | 12.2 | 1.7 |
| **Frames, turning a step each frame:** between frames, median / 95th | 16.7 / 33.4 | 16.7 / 33.4 |
| the same, script in each frame | 11.7 | 1.2 |
| **Frames, a new snapshot each frame:** between frames, median | 16.7 | 33.4 |
| the same, script in each frame | 15.3 | 18.0 |

- **A turn costs a seventh of the SVG's.** The mesh is kept, and only the view's uniforms change.
- **A new snapshot costs half as much again as the SVG's.** The cost is the mesh: 16 ms. The
  hull's triangles are already kept while her points are.
- **A real build would keep each figure's vertices while its points are,** and draw a stroke as
  one instance, not six vertices. That cuts the mesh to the sails, the lines and the guns that
  move.
- **The snapshot comes once a tick.** That is once a second at 1x. At 60x it is once a game
  minute, still one snapshot a second on the page.
- **The first skeleton of a session** takes 150 ms both ways: it builds the hull's caches.

### 3. The look

**What holds.**
- **The fills are flat and the outlines kept,** at the stylesheet's widths, sharp at the screen's
  pixel ratio. The colours are read from style.css, so the stylesheet still dresses the ship.
- **The edges are smoothed** by the canvas's multisampling, where SVG smooths them exactly. At 1x
  the difference is a shade on the edge pixels.

**What differs, and why.** Every difference is what the depth says:
- the sails layered as they stand, at every angle (the owner's "consistent and correct");
- a yard before its sail where the yard is nearer;
- a mast behind its sail where the sail is nearer;
- a port lid whole over its band;
- the lower studding sail before her bow;
- a sail seen nearly edge-on shows the crescent its belly makes, where the painter fills its
  outline;
- the bouffette's fold;
- a piece's cut along its mast is not stroked, since the sail is drawn whole.

**Left out of the pilot:**
- The smoke and the flash stay in the SVG, under the canvas. Smoke before her is hidden by her.
- The dashes are not drawn.
- The words each figure gives under the pointer (the SVG's titles) are not given.

**Real lighting, plainly: light and shade on the cloth and the hull.**
1. **The normals.**
   - A sail's patch gives its normal at every vertex, from its two edges' slopes.
   - The hull's comes from her stations: the strips share their points, and the normals are
     averaged across them.
   - A spar is shaded across its stroke's width, as a round thing, or drawn as a tube.
2. **A sun.** Its bearing and height come from the ship's time, date and place, in a few lines.
   The sky's colour comes from it.
3. **Shading.**
   - The cloth is lit by its face's angle to the sun. On the far side, it is lit by the light
     through it: canvas glows with the sun behind it.
   - The hull is lit by her faces.
   - Today's flat colours become the cloth's and the paint's own colours. The outlines stay on
     top.
   - This is about 100 to 150 lines of shader and mesh. Its cost at the draw is small: a few sums
     a pixel.
4. **Shadows,** of sails on sails and on the deck, and of the hull on the sea. They need a second
   depth pass from the sun: about 150 lines, and about twice the draw.
5. **The sea.** It must be drawn in WebGL, a plane to the horizon, to be lit or to show the sun's
   glitter: the SVG band cannot be lit.
6. **Night and the model's picture.** A lit picture changes with the hour. The picture tests'
   floors hold by day; night needs a ruling (the moon, the lanterns). Until measured, the
   picture's path stays unlit.

**Other ships and a coastline behind,** plainly: see measure 5.

### 4. The model's picture

- **The hidden browser draws WebGL2 in software:** ANGLE on SwiftShader, in the pre-installed
  Chromium the picture tests launch.
- **The picture follows the switch.** With the page in WebGL mode, `ship_view`'s picture is drawn
  by WebGL on its own canvas of 960 by 720, over the SVG's sky, sea and caption. By default it is
  today's.
- **Measured by the committed picture checks' own measures,** through a scratch copy of the
  picture test that opens the page in WebGL mode (never committed). Both checks pass: the API
  door's and the MCP bridge's.
  - The picture's spread of shades (the test's floor 4.0): 44.1 in WebGL, 44.6 in SVG.
  - Its share of dark pixels (the floor 0.1%): 3.49% in WebGL, 3.60% in SVG.
  - It is drawn in about 37 ms in WebGL, against 75 ms in SVG: medians of ten pictures at eight
    bearings, of the frigate in the Falmouth lesson.
- **No threshold moves,** and `tests/test_pictures.py` is untouched.

### 5. A second ship, and what terrain needs

**Built, as a sketch:**
- `ShipGL.render` takes other ships, each placed and turned among the ships drawn, and an eye for
  perspective.
- Every ship is drawn in the one depth buffer. The near plane, a metre before the eye, clips what
  is behind it.
- In the game, `&sketch=400,60` draws herself again, 400 m off on her starboard bow, seen in
  perspective from 150 m. The game serves the viewer no second ship's drawing, so the sketch
  draws her own twice. The two share one mesh, so the sketch adds a draw and no mesh.

**What a scene needs beyond the sketch:**
- **Every ship in sight served to the viewer:** her graph once, and her state at each snapshot.
  That is her place, heading, heel, sails and yards.
- **A level of detail by distance:** no lines or guns beyond a few hundred metres.
- **An eye at a height,** so that the sea has a horizon and a far ship stands on it. Today's view
  fits one ship and is seen from afar; in the sketch the far ship stands past the SVG's sea band.
- **The sea drawn in WebGL** to the horizon, with haze.
- **Strokes thinned with distance,** as the sketch does.
- **A view's framing that is not one ship's box.**

**Terrain.** What the charts hold:
- the coast's outlines: 6.2 MB of GeoJSON;
- the depth tiles: 385 MB, an elevation grid whose land cells are not heights. At the summit of
  Pico, 2,351 m, they read 0 to 44 m;
- 1,955 heights at points: hills, headlands, lights and towns, in `data/charts/features`.

A land surface needs one of two sources:
- a height model brought into the chart build, with its licence;
- heights drawn from the features' points: a hill raised to its height, falling to the coast.

Then it needs:
- the land meshed within the coast;
- the earth's curve: a coast 10 nautical miles off has sunk about 15.6 m;
- haze with distance;
- depth over miles: the land drawn first in its own depth range, the ships after in theirs.

**No terrain is built.**

### 6. The cost

**The lines:** 690 new, and 92 added and 7 removed in four files (above).

**The dependency:** none. It is WebGL2 itself, with no library, no build step and no network. The
client's network rule holds.

**The risks:**
1. **WebGL2 missing or blocked** (old graphics, some virtual machines). The pilot falls back to
   the SVG, with a line in the log.
2. **A lost context** (the graphics reset) is not handled in the pilot.
3. **A second drawing of the same skeleton to keep in step.**
   - The class of each figure is spelt twice: in `ShipView.render` and in `shipgl.js`.
   - The tests pin the skeleton and the SVG, not WebGL's pixels.
   - A real build needs the checker as a committed test of the WebGL view, and its pictures.
4. **The words under the pointer** are lost unless a pass of figure numbers finds the figure
   under it. The pilot already draws that pass for its measures.
5. **Software speed** where no graphics card is. Here it holds 60 frames a second turning.
6. **The hull's bent strips** (measure 1), until the hull is laid from her stations.

**What a real build would take, in steps for the lead to size:**
1. **The renderer made whole:**
   - the smoke and the flash in WebGL;
   - the dashes;
   - the words under the pointer;
   - a lost context handled;
   - each figure's vertices kept, and instanced strokes;
   - the hull from her stations.
2. **The checker a committed test** of the WebGL view, on these poses. The pictures as tests.
3. **The default switched** when the owner and the lead rule, the SVG kept where WebGL2 is not.
4. **Then, each its own step:** light and shade, other ships, a coastline behind.

### My pick

**Take the WebGL view forward as the ship's view, in the real build's steps, the SVG kept as its
fallback.** It is the lead's to rule.
- Against the checker, it removes the painter's faults: from 2.4 to 51.5 m² per view at 0.3 m,
  down to the hull's bent strips, under half a square metre.
- It draws the figure eight that no painter's order can.
- It turns the view at a seventh of the cost, and opens the way to light, ships and coast.
- Its price is a second drawing to keep in step, and a mesh dearer than the SVG's at each
  snapshot.
- V-d's designs A, B and C for the painter would not then be needed. None is built.

### Poses, for the coordinating session

1. **The three-decker, every sail set in light airs,** studding sails out, from her starboard beam,
   `?view=webgl`, with g to compare: the lower studding sail before her bow, and the lids whole.
2. **The hermaphrodite brig in working sail, heeled, from her starboard quarter:** a yard before
   its sail, and her mainmast behind its sail where the sail is nearer.
3. **The tartane, her bouffette set on the starboard tack,** sheet eased, from 80° on her starboard
   bow: the figure eight drawn as one sail folding.
   - Her file is on the tartane's branch, not on this one. Her pose needs this branch's client
     files over that tree.
4. **The three-decker from her lee beam with `&sketch=400,60`:** a second ship in the scene.
5. **The model's picture,** `ship_view` from her lee beam and from 135°, with the page in WebGL
   mode, beside today's.

### The tests

On ab026cf, the pilot's code as measured. The pilot adds and changes no test.
- **The fast tier whole:** 10,343 passed, 8 skipped and 1 xfailed, none failed (70 m 35 s). The
  skipped and the xfailed are the base's own: the eight read a commit this clone has not got
  (f5be9110), and the one is decision 60's.
- **The slow tier** (`--slow`) of the pictures, the view's geometry and action, the boats' drawing
  and tow, the harbour, the server and the flags: 1,742 passed (6 m 58 s).
- No harbour or browser test failed.

No test was skipped, xfailed or loosened by me, and no threshold moved.

### Next

The experiments, each pushed with a note and a pose in a section of its own, behind a switch,
today's view the default, with its speed measured beside it:
1. light and shade;
2. a second ship from the world;
3. the coast behind.

Then V-l.

## 2026-12-06: the pilot's first experiment, light and shade, and her lanterns, at b8522ca

On `claude/pkg-90-webgl-pilot` alone, never merged. Behind its own switches, with the WebGL view
on; off by default.
- **The light:** `&light=1`, or the key u.
- **Her lanterns:** `&lanterns=stern`, `top` or `nets`, or the key y in turn.
- **A fixed sun for a pose:** `&sun=AZIMUTH,ALTITUDE`, degrees true.

The owner asked for the lanterns during the work: "lanterns could be added for the light tests
too, if feasible." They are added.

### What it draws

**The sun.**
- It is worked from the ship's clock (`ship_time`) at her reckoned latitude, as the engine works
  it in `freesail.core.sun`, with Spencer's series as NOAA gives them. On the plane her easting
  counts as well (`ship.x`).
- The page's elevation agrees with the engine's to 0.0001° at five times through the year. Its
  azimuth is worked beside it; the engine does not need one.
- **Two things the snapshot does not serve, so the page goes without:**
  - A scenario's own latitude on the plane: the page takes the engine's default, 50° N.
  - Her run east since the start on the sphere: the clock is taken for her own meridian's. That
    is 4 minutes of the sun's hour for each degree she has made east.

**The cloth.**
- Each sail is lit by its normal across its patch, on the face seen. The belly shows as a
  gradient from luff to leech.
- A sail seen from its shaded side takes 60% of the sun through it: canvas glows against the
  light.

**The hull.** Each face is lit by its outward normal. A deck, or another face seen from both
sides, takes its normal turned to the viewer.

**The sea.**
- The band takes the sky's light.
- It takes the sun's glint, brightest at the water's edge, when the view looks toward a low sun.
- At sunset it takes the sky's warmth.

**The sky.** The SVG's sky behind the canvas is recoloured by the sun's height:
- the stylesheet's own above 15°;
- warmer below that;
- dimming from 3° above the horizon;
- a night blue from 7° below.

There is no moon.

**The outlines** are kept, dimmed with the sky.

**Her lanterns.** Each is a glow, a white core in a warm halo, larger by night. It lights the
cloth and the hull near it, half as bright at 4 m and a tenth at 12 m, and lays a streak down the
sea below it.
- **The stern lantern** stands on its crane 0.9 m above the taffrail, at the top of the transom as
  drawn.
- **The top lights:** one in each lower mast's top, 1.5 m abaft the mast and 1 m above the
  topmast's heel.
- **A lantern at her nets:** in her foremost rigging, 4 m above the mast's foot.
- **The places are judgement:** the game names the lights, not where they hang.
- **The game knows her lights but does not serve them.** They are kept in her signal locker
  (`hoist the lights`, `hoist the top lights`), and the `lights` reading gives them. The
  snapshot's flags for the viewer leave the night's lights out (`freesail/api/viewer_flags.py`).
  So the page takes them from its address or the key. Serving `lights` beside `flags` would let
  the view show what she shows: one step in the engine, not the viewer's, for the lead to rule.

### What it does not draw

- **Shadows:** of the sails on the sails and the deck, and of the hull on the sea. Each needs a
  second depth pass from the sun: about 150 lines, and about twice the draw.
- **The moon,** and the stars.
- **Another ship's lanterns.**
- **The light on the waves:** the sea is a band seen edge-on, so the glint and a lantern's streak
  are laid on it as gradients.

### The model's picture

**Unchanged.** The picture's path passes no light: a lit picture would change with the hour, and
the picture tests' floors are set by day. It stays out of the picture's path until it is measured
there.

### Speed

**How it was measured.** The measures' setting: the three-decker in light airs, 960 by 600, in
headless Chromium, whose WebGL2 is software (ANGLE on SwiftShader, on the CPU). Measured once for
all three experiments, on the code with all three in it: every switch off, and each switch alone,
in one run. Five rounds, interleaved; the medians of the rounds' medians, in milliseconds. The
whole table is in the combined pilot's section.
- **A turn, script and pixels:** the view turned and drawn, then one pixel read back, which makes
  the browser finish the picture. In software, that is where these experiments cost.
- **Frames come in slots** of 16.7 ms here: 60 frames a second, or 30, or 20. The WebGL view with
  every switch off turns at 60, at the slot's edge: one frame in twenty already takes two.
- **No graphics card was measured.** There is none here. On one, the pixels' work runs in
  parallel, and these costs would be far smaller; how much smaller is not measured.

| | Switches off | The light | Her lanterns, by night |
|---|---|---|---|
| **A new snapshot,** script (its mesh) | 23.1 (14.7) | 24.1 (15.1) | 21.6 (15.2) |
| **A turn of the view,** script | 1.5 | 1.4 | 1.7 |
| **A turn, script and pixels** | 16.7 | 19.0 | 23.2 |
| **Frames turning,** between: median / 95th | 16.7 / 33.4 | 16.7 / 33.4 | 33.3 / 33.4 |

The lanterns are her three top lights, under a sun 20 degrees below the horizon.

- **The light costs the script little:** about 1 ms a snapshot, near this run's noise (her
  lanterns' snapshot measured less than none), and nothing measurable on a turn. It costs 2.3 ms
  of pixels a turn, and still turns at 60 frames a second here.
- **The lanterns cost 6.5 ms of pixels a turn:** each pixel of the cloth and the hull is lit by
  each lantern, each glow is drawn, and the sea's every pixel takes each streak. That takes the
  turning here from 60 frames a second to 30.
- **The normals are carried with every switch off:** 18 floats a vertex, where the measures' code
  had 14. A snapshot with every switch off measured 23.1 ms here (upload 2.5); the measures' code
  measured 22.6 (upload 2.1) in their own run.

### The tests

On b8522ca: the tests that read the client or drive its browser, ten files (the server, the
harbour, the browser's probe, the downloads, the map view, the pictures, the flags' drawings, the
known truths, the director and the agents' API), 860 passed, none failed or skipped (21 min). The
whole tiers are run on the combined pilot. No test was added, skipped, xfailed or loosened.

### Poses, for the coordinating session

1. **The three-decker in light airs, from her starboard beam, by day:** the sun 40° up, broad on
   her starboard bow, on the viewer's side. In the game that is `&light=1&sun=AZ,40` with AZ her
   heading plus 45°. The belly of each sail is shaded.
2. **The same against the light:** the sun 30° up on her larboard beam, beyond her (AZ her heading
   plus 270°). The square sails are seen from their shaded side and glow, and the sea glints.
3. **The hermaphrodite brig in working sail, heeled, from her starboard quarter, at night, her
   stern lantern lit:** the foot of her mainsail is warm in its light, and its streak is on the
   sea.
4. **The three-decker at night with her top lights:** a light in each top, each sail near it
   warm.
5. **In the game:**
   - `?view=webgl&light=1` lights her by the game's own clock. The three-decker's start at 04:00
     on 1 June, 50° N, is a grey dawn with the sun just under the horizon.
   - Then y for her lanterns, and u to compare.
   - `&sun=200,-15&lanterns=stern` is a night with her stern lantern lit.

## 2026-12-06: the pilot's second experiment, the ships in sight, at c106e49

On `claude/pkg-90-webgl-pilot` alone, never merged. Behind its own switch, with the WebGL view on:
`&scene=1`, or the key k. Off by default.

### What it draws

**Each sail in sight, as the snapshot serves her (`strangers`), and from nothing more:**
- **At her bearing.** The lookout gives a sail's bearing as taken (package 37j: she is no mark).
- **At the lookout's estimate of her distance,** never her position: the game serves the page
  none, by design (package 36: "never her position").
- **Turned to the course made out of her,** where the lookout's words give its point ("standing
  to the north-westward (NW by W)"). Until her course is made out, she shows her beam.
- **Unheeled:** her heel is not served.
- **Drawn as herself,** a stand-in: the game serves the page no other ship's drawing. A cutter is
  drawn as the frigate, and is said to be one.
- At most four sails.

**The view.**
- It is in perspective, from 400 m beyond her middle, so that a far ship is small. The eye is at
  the water's height: every ship stands on the one horizon.
- The sea is drawn across the whole view, where the SVG's sea band ends at her own box.
- **The air's haze.** Whatever lies beyond her middle is hazed toward the sky by the visibility
  the snapshot serves (`weather.visibility_miles`). The haze leaves 2% of a thing's contrast at
  that distance, as a seaman's "visible" means. Where no visibility is served, 10 miles is used
  (judgement).

### What a real scene needs: steps for the lead

1. **The engine to serve each sail in sight:**
   - her drawing's graph once, as `/api/ship` serves her own;
   - at each snapshot, her heading, heel and sails.
2. **A ruling on her distance.** Today the page has the lookout's estimate, as the captain has.
   Drawing her there keeps the game's rule that the page is told no truth the deck does not know.
   It also draws her where the deck judges her, not where she is.
3. **A level of detail with the distance:** no lines or guns beyond a few cables.
4. **Her own lanterns by night,** with the light experiment, once her lights are served.

### The model's picture

**Unchanged.** The picture's path draws her alone.

### Speed

**How it was measured.** The measures' setting: the three-decker in light airs, 960 by 600, in
headless Chromium, whose WebGL2 is software (ANGLE on SwiftShader, on the CPU). Measured once for
all three experiments, on the code with all three in it: every switch off, and each switch alone,
in one run. Five rounds, interleaved; the medians of the rounds' medians, in milliseconds. The
whole table is in the combined pilot's section.
- **A turn, script and pixels:** the view turned and drawn, then one pixel read back, which makes
  the browser finish the picture. In software, that is where these experiments cost.
- **Frames come in slots** of 16.7 ms here: 60 frames a second, or 30, or 20. The WebGL view with
  every switch off turns at 60, at the slot's edge: one frame in twenty already takes two.
- **No graphics card was measured.** There is none here. On one, the pixels' work runs in
  parallel, and these costs would be far smaller; how much smaller is not measured.

| | Switches off | The ships in sight |
|---|---|---|
| **A new snapshot,** script (its mesh, its upload) | 23.1 (14.7, 2.5) | 22.7 (15.7, 3.7) |
| **A turn of the view,** script | 1.5 | 2.7 |
| **A turn, script and pixels** | 16.7 | 29.6 |
| **Frames turning,** between: median / 95th | 16.7 / 33.4 | 33.3 / 50.0 |

Four stand-ins, at 1.5 to 4.5 km.

- **A snapshot costs no more script,** within this run's noise. Each stand-in is her own mesh,
  drawn again at its own place and turn: nothing more is built or uploaded on the page. A sail
  served with her own drawing would need her own mesh, once, and again when her sails change.
- **A turn costs 1.2 ms of script,** five ships drawn where one was, **and 13 ms of pixels:** the
  four ships, the sea across the whole view, and the haze worked in every pixel. That takes the
  turning here from 60 frames a second to 30.
- **Far ships are small,** and their pixels few; at a few cables their pixels would cost as hers
  do. A level of detail with the distance would cut the script.

### The tests

On c106e49: the tests that read the client or drive its browser, ten files (the server, the
harbour, the browser's probe, the downloads, the map view, the pictures, the flags' drawings, the
known truths, the director and the agents' API), 860 passed, none failed or skipped (21 min). The
whole tiers are run on the combined pilot. No test was added, skipped, xfailed or loosened.

### Poses, for the coordinating session

1. **The encounter at its start** (`--scenario data/scenarios/encounter.yaml`), with
   `?view=webgl&scene=1&facing=180`. The view is from right astern of the Amazon, looking ahead.
   - The cutter Renard is right ahead. The lookout makes her "two miles", and the page draws her
     at 4,416 m, small on the horizon and faded by the haze.
   - The brig Two Brothers, on the larboard bow, lies past the view's edge, as the perspective
     puts her. The key [ turns the view to bring her in.
2. **The same with `&light=1`:** the June forenoon's sun on both.

## 2026-12-06: the pilot's third experiment, the coast behind, with real heights, at da8160a

On `claude/pkg-90-webgl-pilot` alone, never merged. Behind its own switch, with the WebGL view on:
`&coast=1`, or the key c. Off by default. The owner's V-g4 allowed a subagent to source the
heights, and one did. The place is the coordinating session's suggestion: Cartagena's
approaches, from the Cabeço de Roldán to the little isle Escombrera.

### What is real, and what is judgement

**Real:**
- **Where the land is.**
  - The mask is the game's chart's own: a cell is land where the chart's point reading
    (`Chart.depth_at`) puts dry ground at its middle. The chart answers from its level-3 tiles,
    0.5" here. The subagent's copy of the rule gives the chart's own answer at all 16,393 points.
  - The line drawn along the water is the chart's own coast, from
    `data/charts/coast/mediterranean-west.geojson`: 12 lines of 157 points in the piece.
- **How high it is.**
  - Copernicus DEM GLO-30, the Copernicus WorldDEM-30: a 1" surface model, its 2021 release,
    metres above the EGM2008 geoid.
  - It came from the dataset's open bucket in the Registry of Open Data, with no sign-in. Two
    tiles: Copernicus_DSM_COG_10_N37_00_W002_00_DEM (27,713,326 bytes) and
    Copernicus_DSM_COG_10_N37_00_W001_00_DEM (5,020,532 bytes), each 3600 by 3600 floats.
  - Each cell of the piece is the mean of the 3 by 3 one-second samples about it.
  - The highest is 474 m (483 m at 1"), the Roldán massif west of the harbour.
- **Where it lies from her:** her reckoned position, since the snapshot serves the page no
  other. Where her reckoning is out, the land is drawn out with it. To draw it where it truly is,
  the page would have to be told her true position, which the game keeps from it by design (the
  snapshot's comment, package 33a). That is a ruling for the owner and the lead.

**Judgement:**
- the land's colour;
- the haze: the served visibility, as for the ships (12 miles in the pose);
- the resolution: 3", about 90 m by 75 m;
- the land falling to the water across a cell at the shore;
- the earth's curve, less the navigator's 0.13 for refraction;
- the eye at the water, 400 m beyond her middle.

### What the data say, and do not

- **It is a surface model.** Buildings, the Escombreras works and trees stand on the ground, and
  cannot be parted from it. The town reads 17 m.
- **The game's shore and the model's differ by a cell in places,** and the game's rule wins.
  - 205 cells the game calls sea have land in the model, up to 79 m: chiefly the headlands of the
    Podadera and Navidad at the harbour's mouth, where the chart's shore (EMODnet) lies inside
    the model's cliffs. They are drawn as sea.
  - 291 cells the game calls land lie at sea level in the model. They are drawn as a low
    fringe.
  - The best shift of the model by whole seconds cuts the 496 cells only to 415. So the
    difference is the chart's coarser shore, not a misreading.
- **The chart's own heights agree, where its points stand on the heights.**
  - The fort of Galeras is said to be 200 m; its hilltop reads 208 m, 470 m from the feature's
    point.
  - The chart's point for the Cabeço de Roldán ("500 m") stands on its shore. Its summit, 483 m,
    is 1.06 km north. A chart point names a hill; it does not stand on its top.
- **No voids:** the sea reads 0 in the model.

### The files, and the licence

Committed, on this branch alone, and never the raw download:
- **`client/coast-cartagena.json`,** 55,828 bytes: the 97 by 169 cells, the chart's lines in the
  piece, and the sources, licence and attribution in words.
- **`client/coast-cartagena.licence.txt`,** 3,524 bytes:
  - the licence's name;
  - its attribution;
  - its sentence on liability, which it requires in the notice the heights are distributed
    under;
  - what it allows and requires;
  - the source tiles;
  - the game's own chart's part.

Both sit in `client/` itself: the client's own test reads every entry there as a file, so a
folder would fail it.

**The licence:** "Licence for Copernicus DEM instance COP-DEM-GLO-30-F Global 30m Full, Free &
Open". It is a section of ESA's "Copernicus Contributing Mission Data Access Licence" (issued 21
February 2025), which the provider's page for the dataset links to.
- **It allows,** free of charge, worldwide and for all time: reproduction, distribution, showing
  to the public, and adaptation and combination with other data.
- **It requires:**
  - its notice wherever the data are shown, adapted or not: "produced using Copernicus
    WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided
    under COPERNICUS by the European Union and ESA; all rights reserved";
  - its liability sentence in the licence the data go out under;
  - no suggestion of endorsement;
  - the same terms on anyone allowed to pass the data on.
- **How the pilot meets it.** The page writes the notice in the log when the coast is first
  drawn. The licence file beside the data carries it.
- **A real build** would carry the notice in the game's about text, with the chart's own.

### What a real build needs, for the lead

1. **The heights for every charted coast,** by the same steps in the chart build.
   - This piece, about 13 km by 9 km, is 56 KB at 3".
   - A band a few miles deep along every coast the game charts would be tens of megabytes. It
     would be served by region and fetched as she nears, at a coarser step with the distance.
2. **A ruling on where the land is drawn:** her reckoning, as here, or the truth.
3. **The far land** beyond the piece, and a level of detail.
4. **The chart's height points checked against the model,** where they disagree as Roldán's does.

### The model's picture

**Unchanged.** The picture's path draws no coast.

### Speed

**How it was measured.** The measures' setting: the three-decker in light airs, 960 by 600, in
headless Chromium, whose WebGL2 is software (ANGLE on SwiftShader, on the CPU). Measured once for
all three experiments, on the code with all three in it: every switch off, and each switch alone,
in one run. Five rounds, interleaved; the medians of the rounds' medians, in milliseconds. The
whole table is in the combined pilot's section.
- **A turn, script and pixels:** the view turned and drawn, then one pixel read back, which makes
  the browser finish the picture. In software, that is where these experiments cost.
- **Frames come in slots** of 16.7 ms here: 60 frames a second, or 30, or 20. The WebGL view with
  every switch off turns at 60, at the slot's edge: one frame in twenty already takes two.
- **No graphics card was measured.** There is none here. On one, the pixels' work runs in
  parallel, and these costs would be far smaller; how much smaller is not measured.

| | Switches off | The coast |
|---|---|---|
| **The first draw with it on,** script | 28.5 | 46.1 |
| **A new snapshot,** script (its mesh) | 23.1 (14.7) | 22.2 (15.0) |
| **A turn of the view,** script | 1.5 | 1.5 |
| **A turn, script and pixels** | 16.7 | 21.5 |
| **Frames turning,** between: median / 95th | 16.7 / 33.4 | 33.2 / 33.4 |

- **The land's mesh is built once,** on the first draw: 16,393 cells, about 18 ms, kept for the
  session and uploaded once.
- **A snapshot and a turn cost no script measurable.** The land is placed by her reckoning and
  heading at each draw: a turn and a shift.
- **It costs 4.8 ms of pixels a turn:** the land, the sea across the whole view, and the haze in
  every pixel. That takes the turning here from 60 frames a second to 30.
- **The file is fetched once,** 55,828 bytes, when the switch is first turned on.

### The tests

On da8160a: the server's and the map view's tests, which read every file of the client, the two new
ones with them: 68 passed, none failed or skipped. The whole tiers on this hash are in the
combined pilot's section. No test was added, skipped, xfailed or loosened.

### Poses, for the coordinating session

**The pose's scenario.** It is scratch and not committed: a scenario file is read by the tests'
sweeps, and this branch adds none. To run it, save these lines as a scenario file and start the
server with `--scenario` on it:

```yaml
name: Off Cartagena, the pilot's coast pose
seed: 7
start: 1805-06-14T17:30
position: 37 31.8 N 0 59.1 W
region: mediterranean-west
nation: britain
ports: [cartagena]
ship:
  file: data/ships/frigate-36.yaml
  heading_deg: 90
  speed_kn: 4
wind:
  gustiness: 0.2
  variability: 0.2
weather:
  wind:
    - {at: 1805-06-14T00:00, from_deg: 0, knots: 8, air_mass: neutral}
  background:
    {hpa: 1018, gradient_hpa_per_100km: 0.4, high_toward_deg: 200}
  systems:
    - name: a summer high
      kind: high
      radius_km: 900
      track:
        - {at: 1805-06-13T12:00, x_km: 300, y_km: -500, hpa: 1024}
        - {at: 1805-06-15T12:00, x_km: 500, y_km: -600, hpa: 1022}
  sky: {sky: clear, weather: fine, visibility: the horizon}
  sea: true
ships:
  - {id: two-brothers, description: merchant brig, name: Two Brothers, nation: britain,
     position: 37 33.3 N 0 59.4 W, goal: "cruising off Cartagena within 5 miles",
     intent: "cruise off Cartagena within 5 miles", colours: shown}
orders:
  - set plain sail
```

The frigate is three miles south of the mouth on a June evening, heading east, the land on her
larboard hand.

1. **`?view=webgl&coast=1&facing=90`:** from her starboard beam, looking north to the land.
   - The Roldán massif rises behind her stern, the hills of Escombrera behind her bow.
   - Both are pale with the haze at about three miles.
2. **`&light=1` added:** the game's 17:30 sun, 20 degrees up and west by north, lights the
   western faces of the hills. Her starboard side is in shade.
3. **`&sun=330,-12&lanterns=stern` added:** night. The land is a dark silhouette against the sky,
   her stern lantern lit.

## 2026-12-06: the stern's flicker under the light, found and mended at its cause, at 96e9522

On `claude/pkg-90-webgl-pilot` alone, never merged. The order V-g6's first item: "The stern's
flicker: find its cause and mend it first. ... Mend it at its cause, and say which it was." The
light at b8522ca stays the baseline under `&light=1`, unchanged.

### Which it was

**The coordinating session's second guess: the transom and a side strip, fighting in depth.** They
are not near each other in the drawing. The pilot's own triangles put them in one plane.

- **The figure.** Her last strip of the side, on each hand (the three-decker's figures 424 and
  429), is one outline. It runs from the side under the counter to the sternpost, up the post to
  the foot of the transom, and out along that foot to the transom's corner. Seen square to her
  side, which is the strip's own plane (Newell's), the transom's foot is a point: its two ends fall
  together.
- **What the pilot did there.** Its ear clip found no ear left, and its last resort fanned the five
  points left from the transom's upper corner. Three long triangles went across the stern.
  - One lay in the transom's own plane, over half the transom from its foot to its upper corner,
    0 to 0.1 mm from the transom's strips and at the same layer.
  - The depth test chose between the two by rounding, and the choice changed as she rolled.
- **Why under the light.** The fight was there with the light off, between two near shades of the
  same brown (0.29 and 0.35), and showed little. The light shades the strip by its own plane and
  the transom by the transom's, about 82 degrees apart. The fight became dark wedges flickering in
  a lit transom.
- **The owner's pose.** From the lee beam itself, the transom is edge-on, and on this machine the
  fight did not show there. A little aft of the beam (`facing=240`), it does: measured below.
- **The measures' section saw its trace.** It put "what is left of WebGL's fault" at the stern,
  "the transom against the side", and laid it to the strip being far from flat. Its flatness was
  not the cause: the fan was.

### The mend (`client/shipgl.js`, `earClip`)

- **Where the ear clip finds no ear in the outline's own plane,** it now clips the outline in the
  planes nearest that one where the outline is simple: no two points together, and no two edges
  crossing. That is how the SVG view fills it, seen from that side.
  - The planes are the outline's own turned about her three axes, each way: an eighth of a right
    angle first, then a quarter, then three eighths.
  - Of the simple ones at the least turn, the triangles of least area are kept: the surface that
    spans the outline with no fold. A strip and its fellow on the other side choose alike by it.
- **Only where none is simple** does it fall back, to the shortest cuts in the ship's metres, never
  to a fan.
- **Every outline the old clip finished is clipped as before,** triangle for triangle.

### What moves

**Every ship's outlines, old beside new,** from the game's 20 ship files, the boats with them:
- **241 outlines** the old clip could not finish are clipped anew, 5 to 34 a ship:
  - 170 strips of the side;
  - 20 of the bottom, 8 of the wales and 1 of the deck;
  - 22 outlines, 12 bulkheads and 8 heads.
- **Their triangles' area falls** from 880.1 m² to 755.6 m² in all. The three-decker's falls from
  266.9 to 203.4, the hermaphrodite brig's from 26.7 to 14.9.
- **No triangle's longest edge grows.**
- **The area grows on 12, by at most 1.14 m²:** the 74's after strips of the side, 41.26 to 42.39
  on each hand.

**Nothing else moves:** no other figure, no colour, no layer and no light.

### Measured, old beside new

**Live: the figure under each pixel, snapshot to snapshot, with the clock running at 1x.** This is
the measures' own pass of each figure's number: 20 snapshots 0.4 s apart, at 1400 by 900. The
count is the pixels traded between a strip of the side and a strip of the transom.

| Ship and view | Old (c3f93d5) | New |
|---|---|---|
| three-decker, the game's start, her starboard quarter (`facing=135`), lit | 3,976 | 0 |
| the same, the light off | 4,231 | 0 |
| the same, her larboard quarter (225), lit | 3,660 | 0 |
| three-decker, the owner's pose (`--wind 0,7 --heading 225`), a little aft of the lee beam (240), lit | 455 | 0 |
| the same, from the lee beam itself (270), lit | 0 | 0 |
| the cutter, the 74 and the hermaphrodite brig, each at her two quarters (135 and 225), lit | 0 in all six | 0 in all six |

What still changes figure at the stern is a thing moving: the ensign flying, and the edges of the
quarter galleries as she rolls. No two strips trade there.

**The depth checker,** as the measures' section ran it, old (its own run) beside new. This is
WebGL's fault at 0.3 m: the mean m² a view where the figure shown is farther than the nearest by
more than that.

| Pose | Views | Old | New |
|---|---|---|---|
| three-decker, working sail | 16 | 0.41 | 0.00 |
| three-decker, light airs | 16 | 0.40 | 0.00 |
| 74, working sail and light airs | 16 each | 0.14 | 0.14 |
| hermaphrodite brig, working sail and light airs | 16 each | 0.02 | 0.08 |
| tartane, the bouffette | 22 | 0.00 | 0.00 |

- **The three-decker's fault is gone:** it was the transom against the side.
- **The brig's rises, in the two views from right astern** (0.63 m² in each). Her last strip of the
  side runs under a counter that stands out over her run.
  - The new triangles keep the counter's underside level, the surface of least area. So from
    right astern, her side farther forward shows below the counter.
  - The checker lays the same outline flat on the screen, and shows the strip itself there. The
    old fan had closed the stern below the counter with a flat face.
  - Which is right is the hull's own surface, which the strips' outlines do not carry. The
    measures' section said it: a real build lays the hull from her stations.
- **The 74's is the same:** her faults are elsewhere on the side.

### Speed

- **A snapshot, unchanged:** the outlines' triangles are kept from snapshot to snapshot, as before.
  The mesh built from a fresh skeleton took 13.9 and 13.8 ms old, and 13.3 and 14.9 ms new, in
  two runs each (the three-decker in the page).
- **The first draw, or a new ship:** her outlines are clipped afresh once. The outlines the old
  clip finished cost the same. Those it could not finish are now clipped in up to six planes each.
  - Over every figure, in Node, two runs each, old then new:

    | Ship | Old | New |
    |---|---|---|
    | three-decker | 2.2, 2.8 ms | 3.1, 4.3 ms |
    | 74 | 7.1, 7.0 ms | 11.9, 11.7 ms |
    | smack (34 such outlines, the most) | 2.7, 1.6 ms | 10.5, 6.8 ms |

  - This machine was loaded when these were taken, so they hold to a few milliseconds.

### The model's picture

- **With the WebGL view on,** the picture is drawn from the same triangles, so its stern is
  mended with the view's. A picture is one frame, so the fight showed there as a fixed pattern of
  wedges, not a flicker.
- **With the view off (the default),** the picture is the SVG's, unchanged.

### The tests

On 96e9522: the server's tests, the map view's and the browser's probe, which read every file of
the client and load the page: 69 passed, none failed or skipped. The whole tiers run on the
combined pilot. No test was added, skipped, xfailed or loosened.

### Poses, for the coordinating session

1. **The owner's own pose, turned a little aft of the lee beam:** the three-decker with
   `--wind 0,7 --heading 225`, `?view=webgl&facing=240&light=1`, the clock running from 04:20 at
   1x and faster. Her lee quarter, the transom lit, with no dark wedges coming and going on it.
2. **The game's default start,** `?view=webgl&facing=135&light=1`: her starboard quarter, where
   the old fight was strongest.
3. **The same with the light off:** the transom one even shade.

## 2026-12-06: the free orbiting camera, at 390ae73

On `claude/pkg-90-webgl-pilot` alone, never merged. The order V-g7: "a free orbiting camera,
right after the flicker and before (a) to (d)". Behind its own switch, with the WebGL view on:
`&orbit=1`, or the key O. Off by default.

**The key is O, shift and o.** The key o alone is the chart's ring tool (package 37n), so the
orbit could not take it.

### What it does

- **A drag** turns the eye round her, all the way round, and tilts it.
  - The eye's height runs from 0.5 m above the water up to a quarter of her height above her
    trucks, and the tilt is never steeper than 85 degrees.
  - Zoomed far out, that height holds the tilt low: 7.6 degrees for the frigate at the wheel's
    1.7.
- **The wheel** brings the eye nearer or takes it farther, from 0.15 to 4 times the distance at
  which she fills the view from any bearing.
- **A double-click** brings it back to her lee side: 4 degrees up, at 0.7 of that distance.
- **[ and ]** still turn it a point, and \\ back to leeward.
- **The eye looks at the middle of her frame,** through a lens 40 degrees high.

### What is drawn, and how

- **In perspective, the depth in metres from the eye.**
  - The near plane lies half the way to her nearest point, and never nearer the eye than 5 cm.
    A close view keeps what is close, and a far one its depth's steps.
  - The far plane lies beyond the farthest thing drawn: the coast, or a ship in sight.
  - Her faces are turned to the eye from where it stands, not from a view along one bearing.
- **The sea is a plane to the horizon.** It is drawn first and writes no depth, as the fixed
  view's band of sea does, so her hull below the water is drawn as served.
  - Its colour is the sea's, taking the sky's by Fresnel's share at the angle the eye meets it.
    It is hazed to the sky by the served visibility, as the ships are.
  - The plane is flat. The horizon is the plane's own, with no dip: from 20 m the dip is 0.13
    degrees, a pixel and a half in this panel. The coast keeps the earth's curve, as in
    experiment three.
- **With the light (`&light=1`):**
  - The sun's disc, 0.54 degrees across, and its aureole, are in the sky while it is up.
  - Its glitter on the water is the share of the waves' facets tilted to mirror it to the eye.
    - The facets' slopes spread by the served wind: Cox and Munk's fit for a clean sea, a mean
      square slope of 0.003 + 0.00512 times the mean wind in m/s. At 8 knots that is 0.024.
    - Their reflectance is Fresnel's. The facets hidden by nearer waves, looking along the sea,
      are left out by Smith's share.
    - So the glitter is a broad path under the sun, brightest toward the horizon, and wider in
      more wind.
  - Her lanterns light the water by the same slopes: each a streak toward the eye.
- **The coast and the ships in sight** are seen from the same eye.
  - Off Cartagena, the brig in sight three kilometres off stands small and hazed against the
    hills.
- **Hidden while it orbits:** the SVG's sky, sea, sea line and its smoke and flashes, drawn for
  the view from afar. The WebGL draws the sky and the sea. The smoke and the flashes come back
  in the WebGL with experiments (a) and (b).

**Judgement:**
- the lens, 40 degrees;
- the home view;
- the limits of the height and the zoom;
- the near plane's half;
- the glitter's exposure: a soft shoulder to white, not cut off at it;
- the lanterns' streaks' strength;
- the sun's disc's soft edge.

### What it does not do, for a real build

- **Touch:** a pinch and a drag with two fingers. The pilot takes the mouse alone.
- **Her hull and rig are not kept out of the eye's way.** At the nearest zoom, from some
  bearings the eye passes into her rig, and close under her side it can pass into her hull.
- **Waves as shapes.** The sea is a flat plane, so she stands on it with no wave along her side.
- **Depth far off with the eye close.** The depth's step grows as the square of the distance
  over the near plane.
  - With the eye inside her rig, the near plane falls to 5 cm. By the depth buffer's 24 bits,
    the browser's usual, the step at the coast's 8 km is then about 76 m, so the hills' ridges
    may cross wrongly. That is computed, not measured.
  - WebGL2 has no reversed depth, so a real build would draw the far and the near in two passes.

### The model's picture, and the fixed view

- **The fixed view is unchanged:** every pixel the same, old (1efa7c5) beside new. That held for
  60 views:
  - the three-decker and the hermaphrodite brig;
  - unlit, lit, and at night with her stern lantern;
  - five bearings each;
  - with the ship alone and in the scene's perspective.
- **The model's picture is unchanged.** Its path takes no orbit.

### Speed

Measured as the pilot's measures were: the three-decker at 960 by 600, in headless Chromium,
whose WebGL2 is software (ANGLE on SwiftShader, on the CPU), her mesh kept.
- **"A draw"** is the whole picture to its last pixel, with the browser made to finish it.
- **"Frames"** is the time between frames as the browser shows them, the view stepped once a
  frame, 40 frames.
- **Under load:** V-l's test tiers ran beside these, four workers. Each figure is the median of
  six (three runs, twice each), the range in brackets.

| | The fixed view's turn | The orbit's turn | Its tilt | Its zoom |
|---|---|---|---|---|
| Light off: a draw, ms | 1.5 (1.2 to 2.2) | 6.7 (2.6 to 9.2) | 3.8 (2.4 to 6.7) | 4.4 (2.6 to 7.6) |
| Light off: frames, median / 95th, ms | 33 / 50 | 33 / 58 | 33 / 67 | 33 / 75 |
| Light on: a draw, ms | 1.9 (1.5 to 7.7) | 4.2 (2.8 to 7.3) | 4.3 (3.0 to 5.0) | 3.8 (3.4 to 5.6) |
| Light on: frames, median / 95th, ms | 33 / 58 | 50 / 75 | 33 / 67 | 33 / 75 |

- **The orbit's cost is the sea:** a ray to the plane for every pixel, with its Fresnel, haze
  and glitter, where the fixed view draws a band.
  - In software that is work on the CPU, 2 to 5 ms a draw here.
  - On a graphics card it is a pixel shader of a few dozen operations.
- **The frames held at 30 a second under this load,** the orbit's lit turn at 20.
  - The pilot's own measures, on this machine unloaded, held 60 turning.
  - The orbit has not been measured unloaded. It is measured again with the combined pilot.

### The tests

On 390ae73: the server's tests, the map view's, and the browser's probe, which reads every file
of the client and loads the page. 69 passed, none failed or skipped. The whole tiers run on the
combined pilot. No test was added, skipped, xfailed or loosened.

### Poses, for the coordinating session

The scenario is experiment three's, off Cartagena (its lines are in that note), the frigate
three miles south of the harbour's mouth on a June evening.

1. **`?view=webgl&orbit=1&coast=1&scene=1&light=1&facing=120`:** her starboard quarter, the lit
   hills behind her. Drag to turn her round and lift the eye. Double-click to come home.
2. **The same at `facing=0`:** from right ahead, looking west into the evening sun, its glitter
   on the water to starboard of her.
3. **The same at `facing=100`:** the brig in sight, small and hazed against the hills, well left
   of her.
4. **The wheel three steps in, then a drag down:** low and close under her rig, the near plane
   holding her spars whole.
5. **`&sun=330,-12&lanterns=stern&facing=180`, the wheel three steps out:** night from right
   astern, her stern lantern and its streak on the water toward the eye, and the land dark
   against the sky.

## 2026-12-06: the orbit held to the world, at 6edf111

On `claude/pkg-90-webgl-pilot` alone, never merged. The owner's word on the orbit: "it should
have an option to unlock the camera from the ship rotation when in orbit mode." The
coordinating session put it next, before experiments (a) to (d).

### What it does

- **`&orbit=world`, or the key w in the orbit,** holds the eye's bearing to the world. She turns
  under it.
- **The default is unchanged:** `&orbit=1` turns the eye with her heading.
- **The key w was free:** no key of the page, the chart's or the pilot's took it.
- **How:** her turn between two snapshots is taken off the view's bearing, which is reckoned
  from her bow.
- **As before:**
  - the eye's distance and tilt;
  - the double-click, home to her lee side by her heading at that moment;
  - [ and ], a point each way.
- **The log:** the orbit's line names the key. Each press of w says which way it now holds.

### Measured

Off Cartagena (experiment three's scenario), she was ordered to steer north at 10x, from
heading 90 degrees. Her heading, the view's bearing from her bow, and their sum, the eye's
bearing to the world, at each snapshot read:

| Heading | Held to the world: from her bow | Its world bearing | As before: from her bow | Its world bearing |
|---|---|---|---|---|
| 90 | 120 | 210 | 120 | 210 |
| 81 | 129 | 210 | 120 | 201 |
| 53 | 157 | 210 | 120 | 173 |
| 23 | 187 | 210 | 120 | 143 |
| 11 | 199 | 210 | 120 | 131 |

- **After a double-click** at heading 9 to 10: 90 degrees from her bow, her lee side, both ways.
- **After ] once:** 101 degrees, a point on.
- **The tilt and the zoom** stayed where they were throughout.

### The model's picture, the fixed view and the speed

- **All three unchanged:** this touches the page alone, and only while the orbit is held.
- **The renderer is untouched.** A held orbit draws as an orbit at that bearing.

### The tests

On 6edf111: the server's tests, the map view's, and the browser's probe. 69 passed, none failed
or skipped. No test was added, skipped, xfailed or loosened.

### Pose, for the coordinating session

**The Cartagena scenario, `?view=webgl&orbit=world&coast=1&light=1&facing=120`,** then the order
`steer north` and the clock at 10x. The hills stay where they are in the view, and she swings
under the eye.

## 2026-12-06: experiment (a), the guns' flashes as lights, at 6bf2f26

On `claude/pkg-90-webgl-pilot` alone, never merged. The order V-g6, item (a): "the gun's flash as
a point light from the firing events, a ripple in a broadside". Behind its own switch, with the
WebGL view on: `&flash=1`, or the key f, which was free. Off by default. It works with the light
on or off, and in the orbit.

### What it is drawn from

- **The firing events are the game's own,** as package 81 reads them: the rise in each gun's
  served `fired` count between two snapshots.
- **The flash's place and its 0.15 s** are the action's own (`effects`), at the muzzle as run
  out.
- **Its strength** is the gun's served charge over 6 lb: 1 for the frigate's 18-pounders, 2 for
  a 36-pounder's 12 lb. It fades as the square of its time left.

### The light

- **A point light at the muzzle** while the flash lives, warm white.
  - It lights a face by 3 at its foot, times its strength, falling to half at 3 m: judgement.
  - A face takes it by its own normal, turned to the viewer's side, as it takes the sun and her
    lanterns. A sail takes it through the cloth from behind, as the sun's. A line takes half.
  - It lights her alone, as her lanterns do: another ship takes none of it.
- **A glow at the muzzle,** three times the flash's own size, drawn in the WebGL. The SVG's star
  is left out while the switch is on.
- **On the water, in the orbit:** each flash is a streak toward the eye by the waves' slopes, as
  her lanterns' are, at about a lantern's strength. The fixed view's band of sea takes none.
- **At most 16 at once,** the strongest. A frigate's broadside, rippled, has two or three alive
  at once.
- **The WebGL is redrawn every frame while a flash is alive,** and once after.

### The ripple

- **What the game serves.** A broadside at the word fires every gun that is ready and bears in
  one tick (`Battery._broadside`). The snapshot stamps every round with that tick, which the
  design's §4.1 already said ("Plainly, for the lead").
- **What the pilot draws.** The rounds that share a stamp are rippled through that tick from
  forward aft, evenly, one second from the first to the last.
  - The plume and the recoil follow each round's own moment, so the smoke runs aft with the
    flashes.
  - Rounds the game stamps in different ticks, as "fire as they bear" does, keep their own.
- **Judgement, plainly.** The game keeps no time within a tick. The ripple's order and length are
  the pilot's. A real build would stamp each round with its own moment in the engine.

### Measured

**The broadside stepped.** The page's action clock was pinned once the broadside was served,
then stepped a tenth of a second at a time, a frame at each step.
- The frigate fired 11 rounds at the word, and in a second run 19.
- The flashes ran from her forecastle gun aft, two alive at each step. Each lit her side about
  its port, a warm pool fading over 3 to 6 m.
- By day (the sun 35 degrees up) the pools show faintly at the ports. At dusk and by night they
  are bright.

**Speed.** The three-decker at 960 by 600 in the harness, her mesh kept, a draw to its last pixel.
Each figure is the median of three runs of twelve draws, in ms. V-l's tiers ran beside these, so
they hold to a few milliseconds.

| | Fixed, light off | Fixed, light on | Orbit, light off | Orbit, light on |
|---|---|---|---|---|
| No flash | 2.7 | 2.2 | 4.4 | 6.9 |
| 16 flashes, the most | 3.6 | 2.4 | 6.7 | 7.4 |

**The live frames through a broadside:** the frigate's, 2.5 s from the rounds' arrival, the time
between frames as the page shows them, in ms, two runs each.

| | Frames | Median | 95th | Longest |
|---|---|---|---|---|
| The switch off | 127, 71 | 16.7, 33.3 | 50, 67 | 100, 150 |
| The switch on | 66, 97 | 33.3, 16.7 | 83, 67 | 100, 100 |

- **No difference shows** beyond the machine's own swing.
- **The heavier work in a broadside is the recoil's, as before the switch.** While a gun runs in,
  her skeleton and mesh are rebuilt each frame. The ripple spreads that over the second.

### What it does not do, for a real build

- **No shadow.** A flash lights every face turned to it, even one that another part of her hull
  stands in front of.
- **The smoke is not lit by it yet.** The plume is still the SVG's here, under the WebGL's
  canvas where her hull is. Experiment (b) draws the smoke in the WebGL.
- **The fixed view's sea** takes no flash.

### The model's picture, and the fixed view

- **The fixed view, the switch off:** every pixel the same, old (1efa7c5) beside new. That held
  for the same 60 views as the orbit's note.
- **The model's picture is unchanged.** Its path passes no flash.

### The tests

On 6bf2f26: the server's tests, the map view's, and the browser's probe. 69 passed, none failed
or skipped. No test was added, skipped, xfailed or loosened.

### Poses, for the coordinating session

**The pose's scenario** is the game's own `data/scenarios/exercising-the-great-guns.yaml` with
three changes, kept in scratch:
- `start: 1805-06-14T20:40`, dusk;
- no `standing_orders`;
- these orders in its `orders:` list: `beat to quarters`, `cast loose the guns`, `load with round
  shot`, `run out the guns`, `engage a mark four cables on the starboard beam` and `hold your
  fire`.

Run it at 10x until her starboard guns are loaded and run out (about two minutes of her clock),
bring the clock to 1x, and give `fire`.

1. **`?view=webgl&flash=1&light=1&facing=90`:** her starboard broadside at dusk. The flashes run
   aft along her side in a second, each lighting her side about its port.
2. **`?view=webgl&flash=1&light=1&orbit=1&facing=60&sun=300,-10`:** at night from her starboard
   bow, in the orbit. Each flash streaks the water toward the eye.
3. **`&sun=200,35` in place of the night:** by day, the pools faint at the ports.
4. **The same first pose without `&flash=1`:** the SVG's stars, all at once in the tick, as
   before.

## 2026-12-06: experiment (b), the smoke as particles, at 4cc63c9

On `claude/pkg-90-webgl-pilot` alone, never merged. The order V-g6, item (b): "the smoke as
particles, replacing the plume: seeded from firing, along the barrel, rising, expanding, drifting
with the served wind, fading, lit; give the count and cost; mind the blending order against the
sails". Behind its own switch, with the WebGL view on: `&smoke=1`, or the key s, which was free.
Off by default. It works with the light on or off, in the fixed view and in the orbit.

The owner's word on (a), through the coordinating session: "I won't cast final judgement until I
see it along with the smoke." So the flash lights the smoke from inside, and the first pose is
after dark.

### What it is drawn from

- **The rounds are the game's own,** as experiment (a) reads them: the rise in each gun's served
  `fired` count between two snapshots.
- **From the action's plume (`effects`), once a round:** its muzzle as run out, its barrel's
  direction, and its charge's scale, (charge / 6 lb) to the third, as the plume's.
- **The drift is the served apparent wind,** its angle and speed, as the plume's.
- **The life is the plume's,** 30 s.
- **The rounds of one tick are rippled,** forward aft over a second, as with the flashes. The
  ripple now comes with either switch.

### The puffs

Each round lets go 40 puffs: half in the blast, the rest over a quarter of a second. Each puff
is a disc turned to the eye, soft at its edge and lumped by a noise of its own.
- **Along the barrel:** thrown out to about the plume's 4 m, spread a little about the barrel,
  most of the way in a tenth of a second.
- **Rising:** 0.8 m in the first seconds, then 0.12 m a second.
- **Expanding:** each puff swells from 0.3 m by 1 m in the blast's first few hundredths of a
  second, then grows by 0.75 m a root second.
- **Drifting:** each takes up the apparent wind over a second and a half, then moves with it. It
  wanders a little, 0.35 m a root second.
- **Fading:** its opacity thins as the plume's life runs out. A puff never sinks below the water.

All of that is judgement, held to the plume's own figures. Seen as a whole, one 18-pounder's cloud
keeps about the plume's opacity. These are the cloud's column opacities from ahead, on a quarter-
metre grid, the mean where it is above a tenth:

| Seconds after | 0.04 | 0.15 | 1 | 4 | 12 | 20 | 25 |
|---|---|---|---|---|---|---|---|
| The puffs: opacity | 0.65 | 0.66 | 0.67 | 0.61 | 0.46 | 0.29 | 0.17 |
| The puffs: area, m² | 7 | 22 | 39 | 57 | 77 | 74 | 48 |
| The plume: opacity | 0.85 | 0.85 | 0.82 | 0.74 | 0.51 | 0.28 | 0.14 |
| The plume: area, m² | 2 | 2 | 9 | 32 | 54 | 82 | 102 |

- **The cloud is larger than the plume in its first seconds:** a blast throws its smoke out at
  once, where the plume grows over 2.5 s.
- **It is smaller in its last seconds,** where the plume's disc grows on.

### Lit

- **By the sun and the sky,** as a ball of smoke: each puff shaded across its face, brighter
  toward the sun.
- **By her lanterns,** as her faces are.
- **By the guns' flashes, from inside.**
  - The smoke takes a flash's light twice as strongly as a face does, and falling to half at
    6 m, not 3. Smoke scatters the light through itself, so a cloud glows about the flash.
    Judgement.
  - The blast's own cloud is there while its flash lives: 3 m² of it in its first 0.02 s and
    7 m² by 0.04 s. So each gun lights its own smoke and the smoke of the guns before it.
  - Measured with the switch on and its first figures, before this was mended: the blast's puffs
    were a few half-metre dots until a tenth of a second, by when the flash had faded to a tenth.
    Seen whole, no flash lit the smoke visibly.
- **Hazed** with the distance, as the ship is.

### The blending order, against the sails

- **Drawn after her solid parts and the faint lines,** before her lanterns' and the flashes'
  glows.
- **Read against the depth, written to none.** A sail, a spar or her hull before a puff hides it.
  A puff before them veils them.
- **The puffs among themselves:** sorted every frame from the farthest to the nearest, by their
  middles along the view, each laid over those behind it, its colour premultiplied by its
  opacity.
- **The flashes' glows are drawn after the smoke,** so a flash shows through its own cloud.
- **Seen with plain sail set,** from either side and in the orbit: the smoke blown across her deck
  under the courses is hidden where a course stands before it and veils the course where it lies
  before it.
- **Two faults remain, plainly:**
  - **Where a puff cuts through her deck or side,** the cut is a hard line. Soft edges there need
    the depth as a texture, so her parts drawn first to a framebuffer of their own; the pilot does
    not.
  - **A faint line** (the see-through strokes, also unwritten to the depth) before a puff is drawn
    under it, not over it.

### The count

- 40 puffs a round.
- The frigate's broadside, rippled, 11 to 12 rounds: 440 to 480 puffs.
- A three-decker's broadside, 50 rounds: 2000 puffs.
- At most 4096, about two three-deckers' broadsides together; past that, the later rounds' puffs
  are not drawn.

### The cost

Measured unloaded this time: V-l's tiers had finished. In headless Chromium, whose WebGL2 is
software (on the CPU).

**A draw in the harness.** The three-decker at 960 by 600, her mesh kept, with a broadside's
2000 puffs (50 rounds) at three ages. Each figure is the median of three runs of twelve draws, in
ms.

| | Fixed, light off | Fixed, light on | Orbit, light off | Orbit, light on |
|---|---|---|---|---|
| No smoke | 1.4 | 1.5 | 2.7 | 3.0 |
| 1 s after | 3.4 | 3.9 | 5.9 | 5.2 |
| 5 s after | 3.0 | 3.3 | 4.6 | 5.9 |
| 15 s after | 3.5 | 3.3 | 5.6 | 4.6 |

- **Most of the 2 to 3 ms is the CPU's,** placing and sorting the puffs every frame. Timed alone,
  in the same engine:
  - 480 puffs: 0.4 ms, after the first call (1.4 ms, before the engine had compiled it);
  - 2000: 1.2 to 1.6 ms;
  - 4080: 2.7 to 2.9 ms.
- **A real build would place them on the graphics card:** each puff's constants sent once, its
  place at the moment worked out in the vertex shader. Only the sort would stay on the CPU.

**The page's own redraw.** The frigate's 12 rounds, 5 s after, the browser made to finish each
redraw, the median of 30.

| | No smoke | Smoke |
|---|---|---|
| Fixed, ms | 1.4 | 1.8 |
| Orbit, ms | 1.5 | 2.1 |

**The live frames.** The frigate's broadside: 3 s in each state, from 2.5 s after the rounds'
arrival, in ms, two runs.

| | Frames in 3 s | Median | 95th | Longest |
|---|---|---|---|---|
| Fixed, smoke off | 178, 168 | 16.7, 16.7 | 16.8, 33.3 | 33, 67 |
| Fixed, smoke on | 115, 107 | 16.7, 16.7 | 33.4, 50.1 | 117, 100 |
| Orbit, smoke off | 131, 171 | 16.7, 16.7 | 50.0, 16.8 | 67, 100 |
| Orbit, smoke on | 95, 88 | 33.3, 33.3 | 50.0, 50.1 | 133, 83 |

- **With the smoke, the WebGL is drawn anew every frame while a round's smoke lives,** 30 s. With
  it off, the page redraws only the SVG's plume.
- **The frames fall from 60 a second to 29 to 38.** The redraw itself is 2 ms of a frame's 17.
  The rest is the browser presenting the canvas anew each frame, which this machine does in
  software. That is inferred from these figures, not measured apart.
- **One mend in the page, the pilot's own:** it set the canvas's size on every redraw, which makes
  its buffer anew even at the same size. It now sets it only when the size changes.
  - Before the mend, the fixed view with the smoke ran 100 and 92 frames in the 3 s, median
    33.3 ms both.
  - Nothing it draws changed.

### What it does not do, for a real build

- **The smoke is placed in her own frame,** as the game's plume is. When she turns, the smoke
  already let go turns with her. A real build would leave it in the world's frame.
- **No gusts and no eddies:** the air moves the smoke evenly, and each puff wanders on its own.
- **No shadow,** neither the smoke's on her nor hers on it.
- **The places are worked out on the CPU** (above).

### The model's picture, and the fixed view

- **The fixed view, the switch off:** every pixel the same, old (1efa7c5) beside new, for the
  same 60 views as the orbit's note.
- **The model's picture is unchanged.** Its path passes no smoke.

### The tests

On 4cc63c9: the server's tests, the map view's, and the browser's probe. 69 passed, none failed
or skipped. No test was added, skipped, xfailed or loosened.

### Poses, for the coordinating session

**The scenario** is experiment (a)'s: the dusk guns, in scratch. Run it at 10x until her
starboard guns are loaded and run out (about two minutes of her clock), bring the clock to 1x,
and give `fire`.

1. **After dark, the orbit:**
   **`?view=webgl&smoke=1&flash=1&light=1&orbit=1&facing=60&sun=300,-10`,** the wheel in a little.
   Each flash lights the smoke about it from inside, warm. The cloud runs aft along her side with
   the ripple, and the guns aft light the smoke of the guns before them.
2. **After dark, the fixed view: `?view=webgl&smoke=1&flash=1&light=1&facing=90&sun=300,-10`.**
   The same broadside along her starboard side.
3. **By day, with sail set:** the scenario with `set plain sail` first in its orders, and
   **`?view=webgl&smoke=1&flash=1&light=1&orbit=1&facing=250&sun=200,35`.**
   - From abaft her larboard beam, low, the wheel in a little.
   - The smoke is blown across her deck under the courses, hidden by the courses before it.
   - Eight seconds on, it lies to leeward of her, before her hull.
4. **The same by day in the fixed view, `&facing=270`:** her larboard beam, the cloud drifted
   across to leeward before her hull and under her courses.
5. **The second pose without `&smoke=1`:** the SVG's plume, a disc a round, under her hull.

## 2026-12-06: experiment (c), the flags as cloth, at f4fc231

On `claude/pkg-90-webgl-pilot` alone, never merged. The order V-g6, item (c): "the flags as
cloth: mass-spring or PBD, in the served apparent wind, at package 102's sizes, with a CPU cost
figure". Behind its own switch, with the WebGL view on: `&cloth=1`, or the key b, which was
free. Off by default. It works with the light on or off, in the fixed view and in the orbit.

### What it is drawn from

- **The flags are the ones the game serves,** as package 102 draws them:
  - her colours;
  - her signals' hoists;
  - her flags while she is dressed.
- **Each flag's place, size and drawing are the projection's own figures,** read back from them:
  - its luff (the points least far to leeward) and its head (the highest of them);
  - its fly and hoist;
  - its parts and outlines, with their colours.
- **Package 102's sizes, as served for the frigate** (beam about 11.7 m):

  | The flag | Fly, m | Hoist, m | Its grid |
  |---|---|---|---|
  | Her ensign, two | 5.85 | 2.93 | 13 by 7 |
  | Her pendant | 14.58 | 0.30 | 25 by 2 |
  | The jack | 2.93 | 1.46 | 13 by 7 |
  | A signal flag, dressed: 20 of them | 3.51 | 2.34 | 10 by 7 |
  | A signal flag of another proportion: 5 | 3.51 | 1.75 | 13 by 7 |
  | A signal pendant: 4 | 7.02 | 1.17 or 0.35 | 25 by 5 or 2 |

- **The wind is the served apparent wind,** its angle and speed: 4.3 to 4.8 m/s in the poses'
  scenario. The flat flag stands to leeward of it, drooped 15 degrees whatever the wind.
- **The flat flags are left out of her mesh while the switch is on.** The cloth takes their place.

### The model, position-based dynamics

- **Each flag is a grid of particles.** A cell is a sixth of its hoist, and never shorter than
  a 24th of its fly.
- **Its luff is held on its halyard,** straight down from its head.
- **The rest moves by Verlet steps** of 1/120 s, the page's frames taken in whole steps.
- **Six passes a step hold its lengths:**
  - along and down the cloth, at full stiffness;
  - across the cells' diagonals, at 0.003 (shear);
  - across two cells, at 0.02 (bending).
  - A hundredth of its motion is taken off each step.
- **Its weight** is bunting's, 0.2 kg a square metre.
- **The wind's pressure on each half-cell:**
  - across the cloth, by 1.2 times its dynamic pressure;
  - along it, by 0.12: a fluttering flag's drag.
  - Both are figured from the air's motion relative to the cloth.
- **The flutter comes from the wind,** varied where it reaches the cloth:
  - its speed by 15%;
  - turned by 30% of its speed across and 18% up and down;
  - in waves of 7, 2.9 and 1.3 m travelling with it.
- **A new flag is let settle 2 s** before it is first drawn. No frame is taken as longer than
  0.05 s.
- **When the wind shifts,** the cloth swings to the new wind. It is not laid out anew.
- **Its parts and outlines are laid on the cloth:**
  - Each is cut along the grid's cells, once a snapshot.
  - Each frame they are carried by the cells' corners, with each particle's normal for the light.
  - The cloth takes the light as the flat flag does: through itself from behind.
- **All of that is judgement.** At first, with shear at 0.7, the flag swung as a stiff plate:
  16 degrees of droop at any wind. Shear and bending were let down until it hung and fluttered.

### Measured, the cloth alone

A flag in a steady apparent wind, its figures as the frigate's, the same code taken out of the
page and run in Node. "Droop" is the fly's middle below its head, as an angle. "Flutter" is the
spread of the fly's middle across the wind, as a share of the fly.

| The flag | 2 m/s | 4.6 m/s | 8 m/s | 12 m/s | Flutter | A step |
|---|---|---|---|---|---|---|
| Ensign, 6 by 3 m | 55° | 34° | 16° | 7° | 4 to 6% | 45 to 63 µs |
| Signal flag, 3.6 by 2.4 m | 52° | 32° | 14° | 6° | 5 to 8% | 34 to 37 µs |
| Pendant, 15 by 0.3 m | 63° | 36° | 17° | 6° | 1 to 3% | 20 to 24 µs |

- **The cloth hangs lower in light airs and streams out in a breeze.** The flat flag's 15
  degrees sits about 8 m/s.

### The CPU's cost

In headless Chromium, whose WebGL2 is software (on the CPU). The cloth's own time each frame is
its steps, its normals and its parts laid on it; uploading those to the card is the draw's.
Three seconds of the page's frames, three runs each; the time a second from the third run.

| | Flags | Cloth, ms a frame (median) | Cloth, ms a second | Frames in 3 s | Frame median, ms |
|---|---|---|---|---|---|
| Her own, fixed | 4 | 0.8 to 0.9 | 47 | 172 to 174 | 16.7 |
| Her own, orbit | 4 | 0.9 to 1.1 | 41 | 118 to 129 | 16.7 to 33.3 |
| Dressed with a hoist, fixed | 33 | 5.6 to 9.5 | 276 | 84 to 101 | 33.3 to 33.4 |
| Dressed with a hoist, orbit | 33 | 6.4 to 10.7 | 233 | 71 to 79 | 33.3 to 33.4 |
| The switch off, either | 4 or 33 | none | none | 180 to 181 | 16.7 |

- **The cost figure, the CPU's:**
  - in the page, 60 to 100 µs a flag for each step of 1/120 s, laying its drawing on it
    included; the step alone, 20 to 63 µs;
  - her own four flags, 4 to 5% of one core;
  - dressed, 33 flags, a quarter of one core.
- **The frames:**
  - With her own flags, the fixed view keeps 60 a second. The orbit falls to about 40.
  - Dressed, both fall to 30.
- **The WebGL is drawn anew every frame while the switch is on.** With her own flags the cloth
  takes 1 ms of a frame, so most of the orbit's fall is the browser presenting the canvas each
  frame in software, as with the smoke. Dressed, the cloth's 6 to 11 ms is a part of it. Inferred
  from these figures, not measured apart.
- **One mend in the code, the pilot's own:** the first build made its arrays anew each step and
  each vertex, 18 to 22 ms a frame for the 33 flags. It now steps in plain numbers into arrays
  made once.

### What it does not do, for a real build

- **No collision:** a flag passes through its staff, the rigging, a sail, and its neighbours in a
  hoist.
- **Its weight acts down her own mast,** not straight down when she heels.
- **On the page's own clock.** The cloth flutters while the game is held, and at 10x the wind's
  waves still pass at their own pace.
- **The tapered pendants are simulated as rectangles,** their drawing laid on the rectangle.
- **Another ship in the scene** shows her flags as cloth only where she is drawn from the same
  parts as the first ship.
- **The steps run on the CPU.** A real build would run them in a worker, or on the graphics card
  by transform feedback.

### The model's picture, and the fixed view

- **The fixed view, the switch off:** every pixel the same, old (1efa7c5) beside new, for the
  same 60 views as the orbit's note.
- **The model's picture is unchanged.** Its path passes no cloth.

### The tests

On f4fc231: the server's tests, the map view's, and the browser's probe. 69 passed, none failed
or skipped. No test was added, skipped, xfailed or loosened.

### Poses, for the coordinating session

**The scenario** is experiment (b)'s by day: the dusk guns with `set plain sail` first in its
orders, in scratch. Give `dress ship` and `make the signal to tack`, and run it at 10x for about
40 s of the page's time.

1. **`?view=webgl&cloth=1&light=1&orbit=1&facing=180&sun=200,35`,** the eye lifted a little and
   the wheel in: from astern. Her colours, her pendant, her hoist and her flags dressed overall
   hang and flutter to leeward, each at its own droop.
2. **The same with the key b:** the flat flags, every one at 15 degrees.
3. **`&facing=270`,** her larboard beam: the ensign at her peak in its wind, the cloth's shading
   moving across it.
4. **The fixed view, `?view=webgl&cloth=1&light=1&facing=90&sun=200,35`.**
5. **Without dressing her, the order `make the signal to tack` alone:** her ensign, her pendant
   and the hoist, the pendant's 14.6 m streaming and turning.

## 2026-12-06: the pilot's motion on the game's clock, at 4ca8c68

On `claude/pkg-90-webgl-pilot` alone, never merged. The owner on experiment (c), through the
coordinating session (V-g18): "One small note, the flags still move when the clock is paused.
Small thing, but noticeable." The order: mend it at its cause, before (d), and look for the same
cause in everything else the pilot moves.

### The cause

The cloth stepped by the page's own time between frames, whatever the game's clock was doing.
Everything else the pilot moves already took the action's clock (`clockAt`, package 81's): the
game's time between snapshots, held while the clock is held.

### The mend

- **The cloth now steps by the game's clock,** the action's:
  - **held:** still, and not drawn anew;
  - **at 1x:** as before;
  - **faster:** stepped faster.
- **How it is capped:** its time runs at most twice the page's own (CLOTH_MAX_RATE, 2), and no
  frame of the page's counts for more than 0.05 s.
  - Each step stays 1/120 s, so it is as stable as at 1x.
  - Its cost is at most about twice its cost at 1x.
  - Past the cap, the cloth's wind and its motion run together on the cloth's own time, slower
    than the game's. So at 10x it still flutters evenly, at twice the pace of 1x.
- **The page draws the flashes, the smoke and the cloth anew only as the game's clock moves.**

### Item by item

1. **The flags as cloth:** on the page's own time. It moved while the clock was held. Mended
   above.
2. **The smoke's puffs:** already on the game's clock: each puff is placed from its round's moment,
   so the smoke was still while the clock was held.
   - It was drawn anew every frame while held, with nothing changed: about 50 draws a second.
   - Mended: drawn only as the clock moves.
3. **The flashes' fade and the ripple:** the same clock as the smoke.
   - Still while held. The ripple's second is the game's, so at 10x a broadside's ripple takes a
     tenth of a second.
   - The same needless draws while held, mended with the smoke's.
4. **The glitter and the lanterns:** nothing in them moves. The sea's glitter and the lanterns'
   glows have no time in them. They change only with her, by snapshot.
5. **The orbit's own motion:** the page's, as it should be.
   - The drag, the wheel, the double-click and [ ] redraw at once, held or not.
   - A turn of the eye while the clock is held leaves the cloth, the smoke and the flashes still.
   - The orbit held to the world turns with her heading as each snapshot serves it: the game's.
6. **Not the pilot's, and already on the game's clock:** the guns' recoil and the SVG's own plume
   and flash (package 81).

When the clock is held, the server sends a snapshot at the game's own tick. Between snapshots the
page's clock is its own reckoning of the game's, so the smoke and flashes may settle to the game's
time by a fraction of a snapshot's interval at the moment of the hold. That is inferred from the
code, not measured, and is as package 81's recoil does.

### Measured

**Her own four flags** (two ensigns, her pendant and the jack), the dusk scenario. Two seconds of
the page's time in each state.
- "Moved" is whether the cloth's particles moved.
- "Drawn" is the page's draws.

| The clock | The game's time, s | The cloth's time, s | Drawn | Moved |
|---|---|---|---|---|
| Held | 0 | 0 | 0 | no |
| 1x | 2.01 | 2.01 | 112 | yes |
| 2x | 3.98 | 3.97 | 108 | yes |
| 10x | 19.90 | 4.07 | 105 | yes |
| Held again | 0 | 0 | 0 | no |

- **Before the mend** (93cb581), held: 112 draws in the two seconds, and the cloth moved.
- **After it:** none, and still. A second run gave the same.
- **A draw forced while held** (as a turn of the eye forces one) left the cloth's particles where
  they were.

**The smoke and the flashes,** a broadside of the dusk scenario, the clock held a second after the
rounds. Two seconds of the page's time:

| | Drawn, held | Their pixels, held |
|---|---|---|
| Before the mend (93cb581) | 96 | unchanged |
| After it | 0 | unchanged |

- The pixels are read from a draw forced at each end.
- Let go again, both drew 55 to 98 times and moved.

**The cost, dressed with a hoist** (33 flags), three seconds of the page's frames, two runs:

| The clock | Cloth, ms a second | Cloth, ms a draw (median) | Frames in 3 s |
|---|---|---|---|
| Held | 0 | none drawn | 180, 180 |
| 1x | 226, 272 | 5.5, 9.9 | 104, 75 |
| 10x | 420, 416 | 23.5, 22.3 | 54, 57 |

- **Held,** the page keeps 60 frames a second.
- **At 10x,** the cloth takes about twice its time at 1x, as capped.

### The fixed view, the model's picture and the tests

- **The fixed view, the switches off:** every pixel the same, old (1efa7c5) beside new, for the
  same 60 views.
- **The model's picture is unchanged.** Its path passes none of this.
- **On 4ca8c68:** the server's tests, the map view's, and the browser's probe. 69 passed, none
  failed or skipped. No test was added, skipped, xfailed or loosened.

### Pose, for the coordinating session

**Experiment (c)'s scenario, `?view=webgl&cloth=1&light=1&facing=90&sun=200,35`.**
1. Hold the clock: the flags stop where they are.
2. Let it go at 1x: they flutter as before.
3. At 10x: they flutter faster, at twice the pace of 1x.

## 2026-12-06: square sails aback held by her masts, at 109547f

On `claude/pkg-90-webgl-pilot` alone, never merged. The owner, through the coordinating session
(V-g19): "...when aback, let's try, rather than having them flip through the mast, press against
it as the lateens on the wrong side do the mast." Behind its own switch, with the WebGL view on:
`&aback=1`, or the key a, which was free. Off by default. Her mesh is made anew when it is turned.
The SVG view is not touched.

### The cause

- **The belly's direction:** the projection turns a backed sail's belly aft, and a square sail's
  yard hangs before its mast. So the belly carries the cloth through the mast: the course through
  the lower mast, the topsail through the topmast and the lower masthead, and so on up.
- **Nothing in the drawing knows the mast is there.** The belly is laid over the corners' surface
  whatever stands in its way.
- **The cause proper is projection.js's belly,** for both views. The pilot may not edit
  projection.js further (its three lines are used), so the trial is laid in `shipgl.js` over the
  skeleton, on the sail's Coons grid. A real build would move it into the projection's belly, so
  that the SVG view and the WebGL view hold the cloth alike.

### The mend (`pressed`, in shipgl.js)

1. **Which masts hold:** her masts, her bowsprit and her jib boom, each piece of each stick.
   - **Each one's radius:** an inch across for each yard of its stick's whole run (r = run / 72),
     the old rule of thumb. Judgement.
   - **Yards, gaffs, booms and studding-sail booms hold nothing.** Tried, a yard meeting a
     studding sail's inner clew pulled the drawing studding sail by up to 1.48 m (the 74 under
     all sail and her studding sails).
2. **When a mast holds a sail:** where the belly has carried the cloth across it.
   - **Either:** its axis passes through the drawn cloth more than its radius inside the sail's
     outline.
   - **Or:** it stands in the belly's pocket. A point of the belly, two cells or more from the
     sail's corners, passes within the mast's radius of its axis, where the axis lies 0.05 m or more
     before the corners' surface (ABACK_CLEAR). This is the lower mast rising into a topsail's
     belly through its open foot, which the first test alone missed.
   - **It must lie along the sail,** within 30 degrees of the corners' surface (ABACK_ALONG). A
     mast standing more steeply through that surface is where the rig is laid, not where the belly
     carries the cloth, and is left. None of the 22 poses below has one.
   - **The mast a sail is laced or made fast to** lies at its edges and in its corners' surface,
     within a hundredth of a metre, and holds nothing.
3. **A column of the cloth is run down the mast's place first.**
   - With a yard braced round, its slings before the mast, the mast's place falls off the middle
     column, between two columns of points. The hove-to frigate's main topsail, braced 66 degrees
     from square, has it 0.53 m off the middle, where the columns are 1.85 m apart. No point lay on
     it to be held, and the mast passed through the cell between them.
   - So the column nearest the mast's place is drawn anew at it, row by row, moved at most 0.45 of a
     cell (ABACK_SHIFT).
   - A yard square has a column on it already, and nothing is moved.
4. **The cloth is held on the side of the mast its head lies,** its yard's side, in the sail's own
   frame (the corners' surface's normal, turned to that side).
   - At each point, the cloth may lie no nearer the mast's axis, level with the point, than its
     radius.
   - Beside the mast, it may fall behind that by half its distance across the sail from the mast,
     past the radius (ABACK_DRAPE, 0.5).
   - Cloth behind that is brought forward to it along the normal. The rest of the belly is as it
     was, and the head stays on its yard.
   - So the cloth lies flat against the mast's face down the sail's middle, and the leeches and the
     foot still belly aft where the mast does not hold them.
   - Where her mast rakes before a plumb course's clews, the cloth lies against the mast's face
     before the corners.
5. **Cloth so pressed may meet another mast:** the lower masthead below a topsail's topmast, drawn
   on the same axis with a larger radius. Up to three times (ABACK_PASSES), the masts the pressed
   cloth now crosses hold it too.

All the constants are judgement, set by the crossings measured below and by looking from her beam
and quarters.

**What it does not hold:**
- **Her tops, crosstrees and caps:** the skeleton draws none, so the cloth is held by the mast
  alone, not by the top.
- **The yard's slings** hold through the head, which stays on its yard.

### Each sail that can be backed: does it pass through a spar today?

Measured on 13 rigs, each with every bent sail set and backed, the wind 20 degrees on her
starboard bow and her yards square. Also on 9 more poses:
- the 74, the three-decker and the hermaphrodite under all sail and studding sails, the wind on
  her quarter ("light"), and under working sail, the wind 60 degrees on her bow ("working");
- the tartane with her bouffette;
- the game's frigate hove to and drawing. With
the press off ("today"), the depth is how far inside the sail's outline a spar's axis crosses
it.

| The sail | Through a spar today? | With the press |
|---|---|---|
| **Square sails aback,** every square rig: frigate, three-decker, 64, corvette, brig, hermaphrodite, both schooners' topsails, cutter, smack, bilander, the tartane's main topsail | **Yes, through their own masts:** 103 crossings, 0.44 to 3.81 m inside | None |
| **Square sails drawing with the wind before the beam,** yards square (the working poses, not flagged backed) | **Yes, the same way:** their belly is laid aft, 0.6 to 2.4 m inside | None |
| **A course hung plumb under a mast raked before its clews,** drawing (the hermaphrodite's fore course, the wind on her quarter) | **Yes,** 0.77 m | None: the cloth lies against the mast's face before the corners |
| **Square topsails over a gaff:** the brig's main topsail, the schooners' and the hermaphrodite's fore topsails, the frigate's and corvette's mizzen topsails, the cutter's and smack's square sails | **Yes, through the gaff,** 0.5 to 3.3 m | None: held before the mast, the cloth clears the gaff's jaws |
| **The mizzen topsail over a lateen yard** (the three-decker, the 74 working) | **Yes,** 0.41 and 0.76 m | None |
| **The three-decker's sprit topsail,** lying along her bowsprit and jib boom at 33 degrees from level | **Yes,** 2.80 and 3.81 m | None: held under them |
| **Gaff sails** (spankers, schooners' and cutters' mainsails) | **No.** They meet their mast and gaff only at their luff and head | Unmoved |
| **Staysails and jibs** | **No.** They meet the bowsprit, jib boom or mast only at their tack | Unmoved |
| **Gaff topsails** | **No.** | Unmoved |
| **Lugs and settees** (the lugger, the bilander's settee) | **No crossing at all** | Unmoved |
| **Lateens,** the 74's, 64's and three-decker's mizzen courses, the tartane's lateen and bouffette held aback (A1d) | **No.** They meet the mast and yard only at their edges: the projection already lays a lateen on the wrong side against its mast | Unmoved |
| **Studding sails** | **No deeper than a boom's own radius** | Unmoved |

**The crossings, the press off beside on.** "Deep" is more than the spar's own radius inside the
sail's outline. Spars other than masts are given a radius of their own length / 72 for this count.

| | Masts, off | Masts, on | Other spars, off | Other spars, on |
|---|---|---|---|---|
| The 13 rigs aback | 79 | 0 | 17 | 8 |
| The 74, the three-decker and the hermaphrodite, light and working; the tartane's bouffette | 21 | 0 | 5 | 4 |
| The game's frigate, hove to and drawing | 3 | 0 | 5 | 8 |
| All 22 poses | 103 | 0 | 27 | 20 |

**The deepest mast crossing today, by rig:**

| Rig | Depth, m |
|---|---|
| The three-decker | 3.81: her sprit topsail, by the jib boom |
| The 64 | 2.41: her mizzen topsail |
| The frigate | 1.62: her mizzen royal |
| The corvette | 1.19 |
| The brig | 1.02 |
| The hermaphrodite | 0.88 |
| The schooners | 0.80 |
| The tartane's main topsail | 0.73 |
| The bilander | 0.67 |
| The cutter | 0.66 |
| The smack | 0.46 |

All are 0 with the press.

### The 20 crossings left, none of them a mast's, and their causes

1. **The topsails' and topgallants' clews at their studding-sail booms:** the frigate, the brig and
   the 64, 0.09 to 0.21 m inside. That is a boom's radius or a little more, and the same off and
   on. The booms run out at the yard arms through the clews: the rig's placement.
2. **The hermaphrodite working, her fore gaff sail by her lower studding-sail booms:** 1.46 m, the
   same off and on. The booms lie across the gaff sail's foot.
3. **The game's frigate hove to: other masts' yards in braced sails.** The same off and on.
   - Her fore topsail by her main yard: 1.61 m.
   - Her main course by her fore yard: 1.45 m.
   - Her main course by her crossjack yard: 1.47 m.
   - Her spanker by her crossjack yard: 0.41 m.

   She serves her yards braced 59 to 68 degrees from square. At that, the yards' length reaches
   across the space between her masts.
4. **New with the press, at a topsail's foot, where it is held at the lower masthead:** two
   placements in projection.js, both inside the lower mast's radius.
   - **The 74 working: her main topsail by her run-in topmast studding-sail booms,** 1.04 m, at the
     foot's middle.
     - The booms are drawn run in at the topsail yard's x, 0.45 m abaft the lower yard. That is
       0.26 m before the mast's axis, inside its 0.32 m radius, and they span across the mast.
   - **The game's frigate hove to:**
     - her main topsail by her main yard, 0.81 m;
     - the same sail by her two run-in topmast studding-sail booms, 0.79 and 0.80 m;
     - her main topgallant by a topgallant studding-sail boom, 0.38 m.

     All are at the foot's middle.
     - **The main yard** is braced 64 degrees about its slings, 0.6 m before the mast, so its axis
       passes 0.25 m from the lower mast's axis, inside the mast's 0.32 m radius.
     - **The run-in booms** are drawn from the mast's axis itself, at the lower yard's height.
   - **What happens:** the press brings the topsail's foot to the masthead's face, where the
     projection has drawn the yard and the booms.
   - Without the press, the mast passed through the cloth there instead. Before the column was run
     down the mast's place, her main topsail crossed her main topmast by 0.98 m and her topgallant
     crossed its mast by 0.51 m.

### The frigate aback, from her beam and her quarters

**The game's own frigate,** experiment (b)'s by-day scenario.
- The order `brace the main yards aback` at 10x, then the clock held after 12 s of the page's
  time.
- At tick 692 she lies with her main course, topsail and topgallant backed, the apparent wind 55
  degrees on her starboard bow.
- She serves her main yards braced 64 to 68 degrees from square, her fore and mizzen 59.
- **The game refuses `brace all the yards aback`:** it does not understand "all".
- **`brace the fore yards aback` and `brace the mizzen yards aback` after it** let her pay off to
  87 degrees, with nothing backed. That pose was measured too, and the press moves nothing in it.

**The fixed view, 960 by 600:** the pixels each figure shows (its figure number drawn as its
colour), the press off beside on.

| Facing | Her main mast, px | Her fore and mizzen masts, px | Her backed sails, px |
|---|---|---|---|
| 90, her starboard beam (windward) | 1033 → 213 | 902, 806 unchanged | 50402 → 51302 |
| 135, her starboard quarter | 1029 → 184 | 967, 817 unchanged | 19189 → 20206 |
| 225, her larboard quarter | 155 → 979 | 178, 103 unchanged | 55973 → 55084 |
| 270, her larboard beam (leeward) | 233 → 1079 | 149, 76 unchanged | 48575 → 47581 |

- **Today the belly carries her main sails through her main mast.** So the mast shows from
  windward, where the cloth should hide it, and is hidden from leeward, where it stands before
  the cloth.
- **With the press, it is the other way.**
  - From windward the backed cloth hides her main mast: the mast stands behind it.
  - From leeward her main mast stands before the cloth all the way up.
- **The backed sails' area changes by 2 to 5%.** The cloth is held, not cut away.
- **Seen from her beam, her quarters, astern and her bow,** the cloth lies flat down the mast's
  face, and the leeches still belly aft beside it.
  - From windward, faint dashes of her topgallant mast still show through near the topgallant's
    head. The spars' strokes are drawn 0.03 m nearer than their axes, and the topgallant mast's
    radius is 0.08 m.

### The cost

To make her mesh, the press off beside on: the median of 41 builds each, alternated, two runs,
in ms.

| Pose | Off | On |
|---|---|---|
| The frigate, all aback | 11.8, 9.4 | 12.8, 10.4 |
| The three-decker, all aback | 16.4, 11.1 | 18.1, 11.9 |
| The game's frigate hove to | 8.2, 7.4 | 8.5, 7.9 |
| The 74, light, nothing held | 16.0, 23.7 | 16.6, 24.9 |
| The cutter, all aback | 3.6, 4.6 | 4.1, 4.8 |

- **The press costs 0.2 to 1.7 ms a build.** The mesh is made once a snapshot, and when the
  switch is turned, not each frame.
- **The outline's floats are the same count off and on** in every pose.
- **A draw is unchanged:** her mesh has the same number of vertices off and on. That is from the
  code; the frames were not timed.

### The fixed view, the model's picture and the tests

- **The fixed view, the switches off:** every pixel the same, old (1efa7c5) beside new, for the
  same 60 views.
- **The model's picture is unchanged.** Its path passes no press.
- **On 109547f:** the server's tests, the map view's and the browser's probe. 69 passed, none failed
  or skipped. No test was added, skipped, xfailed or loosened.

### For a real build

- **Move the hold into projection.js's belly,** for both views, and keep a column of the sail on
  the mast's place.
- **Two placements in projection.js meet the pressed cloth at a topsail's foot,** and would want
  looking at:
  - a lower yard braced round its slings swings inside its mast's radius;
  - the run-in studding-sail booms are drawn across or from the mast's axis.
- **Tops, crosstrees and caps would hold the cloth too,** once drawn.

### Poses, for the coordinating session

1. **The live game hove to.**
   - The scenario: experiment (b)'s by day, the dusk guns with `set plain sail` first in its
     orders, in scratch.
   - At 10x give `brace the main yards aback`, and hold the clock when her main yards have come
     round, about 12 s of the page's time.
   - The view: **`?view=webgl&aback=1&light=1&orbit=1&facing=225&sun=200,35`,** from her larboard
     quarter, the eye lifted a little.
   - Her main mast stands before her backed main course, topsail and topgallant all the way up.
     The cloth lies flat against it down their middles, their leeches bellied aft beside it.
   - The key a gives today's drawing: the mast lost in the cloth in patches.
2. **The same, `&facing=90`, her windward beam:** the backed cloth before her main mast, which
   today shows through it.
3. **The fixed view, `?view=webgl&aback=1&light=1&facing=135&sun=200,35`,** her starboard
   quarter, the key a to compare.

## 2026-12-06: experiment (d), the sun's shadows, at 4cbe72f

On `claude/pkg-90-webgl-pilot` alone, never merged. The order V-g6, item (d): "Lighting pushed
further, your pick: sun shadows, a scattering sky, a lit sea to the horizon with Fresnel and
glitter, tone mapping and bloom, AO; plus a short note on the ceiling in WebGL2: PBR, cascaded
shadows, SSAO, SSR, volumetrics; what needs WebGPU compute; costs."

Behind its own switch, with the WebGL view and the light on: `&shadow=1`, or the key h, which was
free. Off by default. It does nothing without the light. It works in the fixed view and in the
orbit, with every other switch.

### The pick, and why

- **Sun shadows.** With the light on (experiment 1), each face takes the sun by its slope alone, so
  a course under a topsail, the deck under the courses and the water under her lee are as bright
  as the topsail itself. Shadow is the largest cue the light still lacks.
- **The lit sea is in place already:** the orbit's sea to the horizon has its glitter, and turns to
  the sky's colour toward the horizon by Schlick's Fresnel (experiment 1 and the orbit).
- **Not built:** the scattering sky, tone mapping and bloom, and AO. The ceiling note below says
  what they would take.

### How it is drawn (`shadowOf`, `shadowPass`, `sunlit` in shipgl.js)

1. **A map of her faces' depths as the sun sees them,** drawn before all else.
   - 2048 by 2048 depths, square about her frame as the sun sees it, with 2 m to spare.
   - A texel of 3.3 to 4.2 cm for the frigate as the sun moves, 4.2 to 5.1 cm for the three-decker,
     1.7 to 1.9 cm for the cutter (worked from her frame as the map's code does).
   - Each face's depth is pushed a little away from the sun by its slope (a polygon offset of 1.5
     by its slope and 2 units), against its own shadow.
   - What lies below the water casts none.
2. **A point takes the sun by the share no nearer face of hers stops.**
   - The point is first lifted 1.5 texels off its face toward the sun.
   - Nine samples, 5 cm apart about it, are compared by the card (a shadow sampler), and their
     share is the light.
   - This softens the edge by a few centimetres. A real penumbra would grow with the distance to
     the face that casts it; this one does not.
3. **What takes the shadow:**
   - **her faces:** her hull, her deck and her fittings;
   - **her sails, from either side:** a sail lit through from behind is darkened by what shades its
     sunward side;
   - **the flags, flat or as cloth;**
   - **the smoke's puffs:** a puff in her shadow is darker;
   - **the orbit's sea:** in her shadow, the water's own colour (what it gives up from beneath, lit
     by the sun) takes 40% less, and the sun's glitter on it none.
4. **What casts it:** her faces, her sails and her flags. The flags as cloth go into the map as
   they move.
5. **The map is kept** while her mesh, her heel, the sun and her flags' cloth are as they were.
   - A turn of the view, the orbit's drag or the wheel draws no new map.
   - Counted, in the harness: over six turns of the view, the map's framebuffer was bound twice,
     to make it and to draw it once. With her heel moved by a millionth each draw, it was bound 6
     times in 6.
   - Counted, in the page with the flags as cloth: with the clock held, it was drawn anew in none of
     30 redraws. With the clock let go at 1x, it was drawn anew on every draw: 50, counting the
     page's own frames between them.

All its figures are judgement:
- the map's size and margin;
- the offset and the lift;
- the nine samples' spacing;
- the sea's 40%.

They were set by looking for acne and for light leaking at the feet of her sails, from her beam,
her quarter, her bow, astern, above and low, by day.

**What it does not do:**
- **Her spars and rigging cast and take no shadow.** They are lines drawn a few pixels wide on the
  screen, with no width in the world.
- **The smoke casts none,** on her or on itself.
- **Other ships in the scene cast none.** The map is hers alone.
- **Only the sun casts.** Her lanterns and the guns' flashes light without shadows.
- **The penumbra does not grow with distance** (above).

### Seen

By day, `sun=200,35` and `sun=230,35`, from her beam, quarter, astern, above and low:
- **Her sails shade the sails below and to leeward of them,** and the deck under the courses.
- **Her shadow lies on the orbit's sea,** darker and without the glitter.
- **The smoke is darker in her shadow.**
- **No acne was seen** on her faces or her sails.
- **Thin bright slivers cross a few shadowed sails and her deck** where the sun comes between two
  sails. One sliver on the deck by her main mast's foot could not be told, by looking, from light
  leaking under a sail's foot.
- **With every switch on together** (the light, the cloth, the shadows, the sails held, the smoke
  and the flashes), in the live page, in the orbit and the fixed view: no errors.

### The cost

In headless Chromium, whose WebGL2 is SwiftShader: software, on the CPU. This browser offers no
timer query, so the card's own time cannot be read apart. Every figure here is the CPU's time
with the browser made to finish the draw.

**A draw in the harness:** the three-decker lit, 960 by 600, her mesh kept. Each figure is the
median of three runs of twelve draws, in ms, two runs: an earlier one on the shadows' code before
it was merged with the press, and one on 4cbe72f.

| | No shadows | Shadows, the map kept | Shadows, the map drawn anew every draw |
|---|---|---|---|
| Fixed view | 1.5, 1.3 | 2.1, 2.0 | 2.2, 1.9 |
| Orbit | 3.2, 2.6 | 4.0, 3.0 | 3.3, 3.5 |

- **The shadows add about 0.4 to 0.8 ms a draw,** the nine samples a pixel.
- **The map drawn anew adds little on top:** the map's own draw is her faces once, with no shading.

**The page's own redraw on 4cbe72f.** The game's frigate dressed, with sail set, `sun=200,35`,
`facing=250`. Each figure is the median of 30 redraws, the browser made to finish each, in ms,
two runs.

| | Shadows off | Shadows on |
|---|---|---|
| Flags flat, fixed | 1.8, 1.9 | 1.4, 1.3 |
| Flags flat, orbit | 1.7, 2.4 | 2.1, 2.9 |
| Flags as cloth, clock held, fixed | 2.2, 2.0 | 2.0, 2.6 |
| Flags as cloth, clock held, orbit | 2.2, 2.2 | 3.5, 2.4 |
| Flags as cloth moving (clock at 1x), fixed: the map drawn anew each frame | 2.7, 2.3 | 2.6, 2.4 |
| Flags as cloth moving (clock at 1x), orbit: the map drawn anew each frame | 3.7, 2.5 | 3.5, 3.0 |

- **In the page, the shadows cost about as much as the spread between runs:** at most 1.3 ms a
  redraw, and often nothing to be seen.
- **A turn of the view draws no new map.** The map is drawn anew only as she, her heel, the sun or
  the cloth changes.

### The fixed view, the model's picture and the tests

- **The fixed view, the switches off:** every pixel the same, old (1efa7c5) beside new, for the
  same 60 views.
- **The model's picture is unchanged.** Its path passes no shadow.
- **On 4cbe72f:** the server's tests, the map view's and the browser's probe. 69 passed, none failed
  or skipped. No test was added, skipped, xfailed or loosened.

### The ceiling in WebGL2: a short note

**What this machine's browser gives,** measured:
- the renderer: ANGLE over Vulkan on SwiftShader, a software device;
- WebGL 2.0 with GLSL ES 3.00;
- textures up to 8192, 2048 array layers, 3D textures up to 2048;
- up to 4 samples of antialiasing;
- 8 colour attachments, and float colour buffers (`EXT_color_buffer_float`) with linear filtering;
- transform feedback;
- `WEBGL_multi_draw` and `OVR_multiview2`;
- no timer query;
- WebGPU offered, but with no adapter.

What follows is judgement, not measured.

- **Physically based shading** (a GGX highlight, lit from a prefiltered sky): within WebGL2. Each
  pixel's shading costs a little more.
  - She is drawn in flat colours without textures. It would show in her paint and the sea's
    highlight more than in her canvas.
- **Cascaded shadows:** within WebGL2, as a texture array (one layer a cascade) or an atlas, each
  cascade drawn anew as the view moves.
  - They are needed once the scene spans more than her: the ships in sight at range, the coast.
  - Her one map covers her alone at about 3 cm a texel. A ship a mile off would need a cascade of
    its own, or a map a ship.
  - Cost: a draw of the casters for each cascade, each frame the view moves.
- **Ambient occlusion (SSAO):** within WebGL2.
  - Her depth and normals go to two colour attachments in the first pass, then one full-screen
    pass of 8 to 16 depth samples a pixel, and a blur.
  - It would darken her deck under the gangways, her guns' ports and the sails' feet.
  - Cost: two full-screen passes a frame. On this machine's software device that would be the
    expensive part; on a graphics card, far less.
- **Screen-space reflections (SSR):** possible in WebGL2, by marching each pixel's ray through the
  depth buffer.
  - But her sea is a plane, and a plane's reflection is cheaper and exact drawn as her mirror: her
    mesh drawn a second time, flipped about the water, into a texture.
  - SSR loses what is off the screen; the mirror does not.
- **Volumetrics** (light shafts through the smoke, haze lit by the sun, the smoke shading itself):
  within WebGL2, by marching rays in a fragment shader through a 3D texture, or through a map of
  the smoke's opacity as the sun sees it (float targets are there).
  - Cost: per pixel and per step. The heaviest of these.
- **What wants WebGPU's compute:**
  - **Sorting the smoke's puffs on the card:** WebGL2 has no compute, so the sort stays on the CPU
    (experiment (b)).
  - **The cloth's steps on the card:** transform feedback can do the steps in WebGL2. Compute does
    them, and the collisions with her rigging, more plainly.
  - **Many lights:** her lanterns, the flashes and other ships' lights. Compute culls them into a
    grid over the screen (clustered lighting). WebGL2 must loop over every light for each pixel,
    which keeps them to a few dozen at a bearable cost.
  - **A sea of waves by FFT:** possible in WebGL2 by ping-ponging fragment passes, natural in
    compute.
  - **Draws made on the card** (indirect draws): for a fleet or a coast drawn in pieces.
- **The browser here has WebGPU but no adapter.** Nothing WebGPU could be tried on this machine.

### Poses, for the coordinating session

1. **By day, the orbit: `?view=webgl&light=1&shadow=1&orbit=1&facing=250&sun=200,35`,** the game's
   frigate with sail set (experiment (b)'s by-day scenario), the eye lifted a little.
   - Her topsails shade her courses, her courses shade her deck, and her shadow lies on the water
     to leeward without the glitter.
   - The key h for the same without the shadows.
2. **From astern, low, `&facing=180`:** her sails shading one another down the masts, the spanker
   shading the ensign.
3. **With `&smoke=1&flash=1` and `fire` (the dusk guns by day):** the smoke darker where it drifts
   into her shadow.
4. **The fixed view, `?view=webgl&light=1&shadow=1&facing=90&sun=200,35`:** her beam, the shadows
   on her side and deck.

## 2026-12-06: the masts in the shadows and the backed tint under the press (V-g22)

On `claude/pkg-90-webgl-pilot` alone, never merged. The owner on (d) and the aback trial, seen live
off Cartagena with every switch on (V-g22): "The shadows don't seem to be showing every part of
the ship, such as the masts. The sails aback no longer need to be shaded, as they are quite well
visually shown backed." Two small mends, before (e). Only `client/shipgl.js` was touched.

### 1. The masts in the shadows

**The cause.** Her spars were drawn only as lines a few pixels wide on the screen, with no width in
the world, so they had nothing to put into the sun's map.

**The mend.** With the shadows on (`&shadow=1` or h, with the light), each spar is a round thing of
its true width:
- **Its radius** (`sparRadii`):
  - A mast, a topmast and the masts above, the bowsprit and the jib boom take the press's rule:
    an inch across for each yard of the stick's whole run of that class (`SPAR_RADIUS`, 1/72).
  - **The ship files give no spar's diameter.** The 74's file names her fore topsail yard's
    diameter in a comment only, not as a field. So every other spar (a yard, a lug or lateen
    yard, a gaff, a boom, a sprit, the flying jib boom, a studding sail boom) takes three-quarters
    of an inch for each yard of its own length (`ROD_RADIUS`, 1/96). That is judgement.
  - What it gives, in metres across: the frigate's main mast 0.63, fore mast 0.49, main topmast
    0.36, fore yard 0.46, fore topsail yard 0.34, bowsprit 0.31, mizzen boom 0.28; the
    three-decker's main mast 0.74 and fore yard 0.62; the cutter's mast 0.45 and boom 0.30.
  - The three-decker's lateen mizzen yard comes out 0.63 across, which is likely too thick for a
    yard of two spars fished together. The rule does not know that.
- **It casts** (`rodQuads`): into the map, each spar is a quad about its axis, its diameter
  across, turned square to the sun and to the axis: the outline a round spar shows the sun.
  - The quads are made on the CPU only when the map is drawn anew (her mesh, her heel, the sun or
    the cloth changed). The map's key is as before.
  - They cast on her sails, her deck and the orbit's sea.
- **It takes the shadow, lit round across its width** (`ROD_VS` and the `ROD` lines of the
  fragment shader):
  - Each spar's stroke is drawn again over itself, the same quad a tenth of a layer nearer
    (`ROD_NUDGE`, 3 mm).
  - Each pixel across it is read as a point on the spar's round face: from the side to the
    viewer's right of its way on the canvas, through the face toward the viewer, to the other
    side.
  - The point takes the sun by its slope and by the share of the sun's light the map lets reach
    it, read at its face (the axis plus its radius along its normal). It takes the sky's light,
    her lanterns and the guns' flashes as a face does.
  - Without the shadows, her spars are drawn as before: one stroke, dimmed with the sky.
- **The drawn width is still the stylesheet's,** a few pixels whatever the range. Its shadow is
  its true width. Close in, in the orbit, a mast's shadow on the deck is wider than the mast as
  drawn. Drawing the spars at their true width as seen would be the next step. It was not asked
  for, and it was not built.

**Seen.**
- The frigate with her sails furled, from above, the sun at 250°, 55° high: each mast's shadow
  lies across her deck from its foot to her side and on over the water. The bowsprit, the jib
  boom and the mizzen boom lay theirs on the water and the deck.
- With sail set (the aback trial's frigate, sun at 200°, 35°): the yards lay thin shadows across
  the sails below and before them, and the mizzen mast lays one on the spanker.
- The masts are darker on the side away from the sun.
- In the live page (the game's frigate, dusk with sail set) with every switch on (the light, the
  shadows, the sails held, the cloth, the smoke and the flashes), in the fixed view and the orbit:
  no errors.

**The rigging, tried and not built.**
- In a scratch copy, each of her lines (34 on the frigate) was cast the same way, 2 cm in radius:
  a shroud of about four inches across (judgement).
- On a map of about 3.3 cm a texel, softened over nine samples 5 cm apart, a line 4 cm across
  casts a faint grey hairline, broken where it crosses the texels. From above the frigate's deck,
  in the sun at 55°, they could barely be found. At the view's usual range they were not to be
  seen.
- The cost was within the spread between runs: about 2.7 to 3.3 ms a draw, against 1.8 to 3.6
  without them, the map drawn anew each time.
- So they add little, and nothing that reads as rigging. They were left out.
- What would make them tell is a map fine enough to hold a line, about a centimetre a texel
  close in. That is a map of her rig alone, or the cascades of (d)'s ceiling note.

### 2. The backed tint

- **With the sails held** (`&aback=1` or a), a backed sail takes the plain canvas in the WebGL
  (`meshOf`: its style read without its `backed` class). Its shape on the mast and its light show
  it backed.
- **Without the press,** it keeps its darker tint (`--canvas-backed`), as the shape alone does not
  show it.
- **All the backed sails take it, the fore-and-aft ones too:** a jib or a spanker held to windward,
  whose belly lies to windward and shows it.
- **Lit, a backed sail turned to the sun is near white,** as a sail drawing in the same sun is: the
  plain canvas under the full sun. It was darker before only by its tint.
- **Today's SVG view keeps its tint.** That is the lead's to rule.
- Seen: the frigate, the brig and the three-decker hove all aback, from the quarter and in the fixed
  view, lit with and without the shadows, and unlit: only the backed sails changed.

### The cost

In headless Chromium's software WebGL2 (SwiftShader). A lit draw with the shadows, the renderer
before this mend (old) beside it (new). Each figure is the median of three runs of twelve draws,
in ms, her mesh kept.

| | Fixed, the map kept | Fixed, the map anew each draw | Orbit, the map kept | Orbit, the map anew |
|---|---|---|---|---|
| Three-decker, old | 1.3 | 1.3 | 2.6 | 2.5 |
| Three-decker, new | 1.4 | 2.0 | 2.5 | 3.5 |
| Frigate aback, old | 1.1 | 1.0 | 1.7 | 1.8 |
| Frigate aback, new | 1.0 | 1.2 | 2.4 | 2.7 |

- **With the map kept** (a turn of the view): the spars drawn again cost nothing that the runs'
  spread lets be seen.
- **With the map drawn anew:** about 0.2 to 1 ms more, the spars' quads made and sent each time.
  The map is drawn anew only as she, her heel, the sun or the cloth changes.
- Her spars: 43 on the frigate and the three-decker, 33 on the brig, 10 on the cutter.

### The fixed view, the model's picture and the tests

- **The fixed view, the switches off,** and lit, by night and in the scene's sketch: every pixel
  the same, old (1efa7c5) beside new, for the same 60 views. The spars' second drawing is made
  only with the shadows on.
- **The model's picture is unchanged.** Its path passes no shadow and no press.
- **On the working tree:** the server's tests, the map view's and the browser's probe. 69 passed,
  none failed or skipped. No test was added, skipped, xfailed or loosened.

### Poses, for the coordinating session

1. **The masts across her deck:** `?view=webgl&light=1&shadow=1&orbit=1`, with `&sun=` 55° high
   and abaft her beam (its azimuth, from north, her heading less about 110°), the game's frigate
   with her sails furled, the eye lifted high over her beam. Each mast's shadow runs from its
   foot across the deck and over the side.
2. **The yards on the sails:** the same with sail set and `&sun=` 35° high, nearly astern, from
   her quarter: the yards' shadows lie across the sails below them.
3. **The backed tint:** the frigate hove to, `&aback=1&light=1`, from her quarter; then the key a
   to see the tint come back with the press off.

## 2026-12-06: experiment (e), the ships in sight as themselves, with V-g17, at 996749e

On the pilot's branch alone, never merged. The orders V-g15 and V-g16, item (e): "other
ships drawn as themselves, not as a mirror of hers"; and V-g17, the owner's reading of "never her
position": "If the player could see another ship with their eyes, or the land, for instance, I
don't have a problem with the 'true position' being represented."

Behind its own switch, with the WebGL view: `&ships=1`, or the key e, which was free. Off by
default. It needs a server started with the pilot's flag:

```bash
python -m freesail.ui.pilot_ships --pilot-ships --scenario <file>
```

Without the flag, or with the game's own server, the page says once that no ships in sight are
served and draws what it drew before. With the switch off, `&scene=1`'s stand-ins are as they were.
It works in the fixed view and in the orbit, by day and by night, with every other switch.

### What is drawn

**Each sail the lookout lists in sight** (her readings' `strangers`), the four nearest
(`SHIPS_MAX`, judgement):
- **Her own ship's drawing,** from her own graph (asked once, `/api/pilot/ships/<id>/graph`), by the
  same skeleton code as hers (`buildSkeleton`, `meshOf`).
- **What the deck can see of her, at each snapshot** (`/api/pilot/ships`, asked once a snapshot):
  - her heading and heel;
  - her sails set, reefed, backed or shivering, and her yards braced; her lines;
  - her colours and the signals she flies, as flags, or as cloth when `&cloth=1`, on her own
    apparent wind;
  - her guns run out;
  - her own rounds: their flashes, which light every ship, and their smoke, from her guns' rounds
    counted between two snapshots, rippled along her guns as hers are;
  - her shot holes, where the game has them.
- **Her place: her true place from her, in her own axes, at any range she is in sight** (V-g17).
  - The lookout's estimate stays for the words alone.
  - So nothing blends across a mile, and nothing jumps when the glass makes her out. She is drawn
    where she is from the first snapshot, and moves as she moves.
  - She is not drawn between snapshots: she steps once a snapshot, by her run in it (about 3 m a
    second at six knots, at the game's speed of 1).
- **Less of her with distance** (judgement):
  - her lines within 1,500 m (`SHIPS_LINES_M`);
  - her flags within 4,000 m (`SHIPS_FLAGS_M`);
  - her flags as cloth within 1,000 m (`SHIPS_CLOTH_M`);
  - beyond, her hull, spars and sails, in the scene's haze as the stand-ins were.
- **Her lanterns by night,** by her locker's `lights` as served (a stern lantern, top lights, a
  lantern at her nets), placed as hers are. At most four a ship and sixteen in all, hers first.
  With the ships on, every lantern lights every ship.

**The glass's gate was not applied.** V-g15 said "once the glass has made her out"; V-g17 widened it
to "at ANY range she's in sight". She is drawn as herself as soon as the lookout lists her, at any
level the glass has made out (`made_out` is served beside her, unused by the drawing).

**Awake and far.**
- **A ship awake** (her hull's physics running) is read from her hull as the game's snapshot reads
  hers: her heel, sails, guns, rounds and holes as they are.
- **A ship asleep, or far,** has no rig of her own in the world. A copy of her ship is loaded from
  her file on the server (kept per vessel), and her sail set on it by her far body's word, by the
  game's own rule for a promotion (`crews._set_sail`), trimmed to the wind at her heading. She is
  drawn unheeled, her guns housed, her hull whole. Nothing of the world is changed by it.

**What it does not do:**
- **Other ships cast no shadow,** and take none of hers. The sun's map is hers alone.
- **She is not blended between snapshots** (above).
- **Her far copy is not her:** a far ship's guns, holes and heel are not hers until she wakes.

### The coast at its true place (V-g17, item 2)

- **The server serves the coast's place from her truth:** the metres north and east from her true
  place to the middle of the pilot's piece of coast (`coast` in `/api/pilot/ships`), within about
  32 miles (`COAST_REACH_M`, judgement).
- **The page places the coast by it,** in place of her reckoning, wherever it is served. With the
  game's own server, it is placed by the reckoning as before.
- **The chart and her account are untouched:** they keep the reckoning.
- **Measured, old beside new,** in a scratch launcher that set her account a mile to the SSW
  (200°) of her true place at the start, the frigate heading east off Cartagena, from her
  starboard beam (`coast=1&facing=90`):
  - **Old,** by the reckoning: the coast's middle 7,296 m north and 193 m east of her (ahead).
  - **New,** at its true place: 5,556 m north and 441 m west of her (astern).
  - The hills stand 1.7 km nearer and 634 m further aft, as they truly lie: larger, and moved
    toward her stern.
  - The heights' file and the mesh are the same; only the coast's place differs.

### The page never shows her position (V-g17, item 3)

- No latitude or longitude of hers, or of any other ship's, is served or shown. Each thing's place
  is given from her, in her own axes or in metres north and east.
- **But the coast's offset is a fix.** The page holds the coast's file, whose box is in latitude
  and longitude. Her true place is the box's middle less the served offset, to the metre. Nothing
  on the page does that sum, but anyone reading the page's traffic could. The ruling below says
  what a real build would need.

### The engine side, and the files touched

The engine side is one new file, on the pilot branch alone:
- **`freesail/ui/pilot_ships.py` (new):** the game's server as `freesail.ui.server` starts it, with
  one more flag, `--pilot-ships`, and two routes read under the driver's lock:
  - `GET /api/pilot/ships`: each sail in sight, nearest first, with her place, heading, heel,
    lights, the glass's level and what the deck can see of her, in the shape of the game's own
    snapshot; and the coast's place;
  - `GET /api/pilot/ships/{id}/graph`: her drawing, once.

The page's side:
- **`client/app.js`:** the switch, the key e, the asking once a snapshot, each ship's skeleton and
  mesh kept until what is served of her changes, her rounds' flashes and smoke, and the coast's
  served place.
- **`client/shipgl.js`:** another ship's flags as cloth, kept by her key; every lantern and flash
  lighting every ship with the ships on; a point of hers taken into her axes (`intoHers`); the coast
  placed by a served offset.

No other file was changed. The new file reads, and does not change, the game's own:
- `queries.ship_graph` and `queries._action_entries`;
- the snapshot's private helpers `_lug_side`, `_only_when_true`, `_settee_sheet_side`,
  `_spar_state` and `_sail_state`;
- `crews._set_sail`, `loader.load_ship`, `viewer_flags`, `viewer_guns` and `signals.Locker`.

A real build would make those helpers public, or serve the ships in sight from `queries` itself.

### Measured

In headless Chromium on SwiftShader (software, on the CPU), as for every pilot experiment. Each
redraw figure is the median of 30 redraws, the browser made to finish each (`gl.finish`), in ms,
two runs. The game's frigate, the clock held, the ships' graphs in hand.

**The redraw, with the ships off, on (their meshes kept), and on with each one's mesh made anew
every draw:**

| | Off | On, kept | On, each made anew |
|---|---|---|---|
| Two ships (the brig at 287 m, the merchant brig at 2.8 km), fixed view | 1.2, 0.9 | 1.6, 1.2 | 13.2, 16.5 |
| Two ships, the orbit, lit by day | 1.5, 1.7 | 2.0, 1.9 | 15.8, 13.5 |
| Four ships (and a schooner at 1.6 km, a cutter at 2.3 km), fixed view | 1.3, 1.3 | 2.1, 1.4 | 30.0, 28.5 |
| Four ships, the orbit, lit by day | 1.7, 1.9 | 2.3, 2.1 | 24.9, 24.1 |

- **Drawn with their meshes kept, the ships cost little:** about 0.2 to 0.8 ms a redraw for two or
  four.
- **Made anew, each ship costs about 6 to 7 ms:** her skeleton, her mesh and its upload.

**Her mesh's cost,** kept, in ms (her skeleton, then her mesh), over the four runs, and the
vertices of her faces:

| Ship | Range | Skeleton | Mesh | Vertices |
|---|---|---|---|---|
| The brig-sloop (lines, flags) | 287 m | 0.7 to 1.4 | 4.3 to 4.9 | 18,015 |
| The schooner (flags) | 1.6 km | 0.4 to 1.1 | 2.5 to 3.3 | 11,151 |
| The cutter (flags) | 2.3 km | 0.4 to 1.5 | 3.5 to 4.2 | 16,833 |
| The merchant brig (flags) | 2.8 km | 0.7 to 1.1 | 4.2 to 6.8 | 17,511 |

**Her updates a snapshot:**
- **The ships are asked once a snapshot,** one asking at a time. Counted: 30 askings in 30
  snapshots.
  - The server sends a snapshot every tick below 10x, every ten at 10x and every sixty at 60x.
  - So that is one asking a second at 1x, 10x and 60x, and up to nine a second at 9x.
- **Each asking's size:** 54.5 KB for two ships, 75 KB for four, 94 to 97 KB for three with a
  frigate among them (what the deck can see of a frigate is the largest part).
- **Each asking's time:**
  - About 3 ms on the server, the clock held (from the shell, the median of five). The first
    asking, which loads the far ships' copies from their files, took 244 ms.
  - In the page, from asking to answer, a median of 64 ms (at most 127 ms) as the clock stepped,
    the asking waiting on the driver's lock while the tick ran.
- **Each ship's graph is asked once:** 45 to 84 KB a ship (the schooner 44.7 KB, the cutter 49.9,
  the merchant brig 78.3, the brig-sloop 83.7).
- **Each ship's mesh is made anew whenever what is served of her changes.**
  - Her snapshot's tick is left out of the key: a mend made in this experiment (see below).
  - Counted over 30 snapshots, each of the four ships was made anew at every one, the far ships
    too. The wind's gusts move a far ship's yards and sheets each second on her copy.
  - So, at 1x, about 6 to 7 ms of the CPU a ship a second, and up to nine times that at 9x.

**A mend at the cause, made during the measure.** At first each ship's mesh was keyed on her
snapshot's tick, so she was made anew at every snapshot, whether or not anything of her had
changed. Now it is keyed on what is served of her, read once an asking (0.03 to 0.07 ms a ship).
The count above shows that, with the wind's gusts, it spares nothing in this scene. It spares the
mesh when the wind is steady or the clock is held and the page asks again.

### The fight, by day and after dark

**No ship in sight fired at her in five tries.** The model captains chose not to:
- **The frigate with the French brig-sloop on her beam,** a cable and a half, then a cable on a
  parallel course: the brig ran from the frigate, by the game's rule for a cruiser before a superior
  force (`_overmatched`). The frigate fired at about four cables as the brig ran.
- **A British brig-sloop of a size with her:** the French brig kept British colours, shifted to her
  own when fired on, answered by the private signal's reply, and did not fire, in 1,140 seconds.
- **A British cutter, the weaker:** the same. The cutter fired; the brig did not.
- **The cutter, with a British frigate cruising for prizes a cable beyond the brig:** the frigate
  did not engage the brig, under British colours or, once the cutter fired on her, her own, in the
  four minutes watched after.

**So the rounds of a ship in sight were checked by a broadside put into the page.** The page's own
store of her rounds was given the broadside as a served round lands there (her guns' rounds counted
between two snapshots, `firingsBetween`, the path her own rounds take). The frigate's starboard
broadside, twenty guns, at 420 m by day and 565 m after dark, was stamped just now and four seconds
ago:
- **By day:** the flashes run along her side and light her sails above them, with the glitter on
  the water toward the eye. Four seconds on, the smoke lies along her side.
- **After dark:** the same flashes light her side and sails out of the dark; her top lights and the
  brig's stern lantern burn, each with its streak on the water. The cutter's own stern lantern (the
  override `&lanterns=stern`) lights her quarter.
- In every shot, no errors.

Her own rounds, fired by the game, came to the page as before: counted in the runs, the frigate's at
about four cables, the brig-sloop's and the cutter's at a cable.

**The strangers' lights were set by hand for the night pose.** The scenario's world orders
`ship "Lively": hoist the top lights` and `ship "Railleur": hoist a stern lantern` set nothing at
the start; I did not find why, and it is outside the pilot. A scratch launcher set their lockers'
`lights` at the start, and the server served them as set: "top lights", "stern lantern".

### Two rulings for the real build, not made here

**The parity rule** (tests/test_parity.py: what the page sees, the model captains can read).
- **What the page now sees of a ship in sight:** her true bearing and range to the metre at any
  range; her heel; her sails set, reefed and braced; her guns run out; her rounds; her holes; her
  lights. The coast's true place.
- **What the captains read today:** the lookout's bearing and estimate (in the words' steps:
  "two cables", "a mile"), the glass's level of what is made out, her colours and signals.
- **Giving the captains the same** would mean `Perception.strangers` carrying her true range and
  bearing, her sail plan and heel, and her guns run out:
  - their judgement sharpens: the book's range opens at the true range, a chase is judged on her
    true rate of closing, a ship's guns run out are seen before she fires;
  - the lookout's levels lose their part in place, and the model captains' behaviour moves, so
    every pinned trial of a meeting at sea would be measured again;
  - the coast's true place would be a fix for them, which the reckoning's whole game is built to
    withhold.
- **Or only the view shows them:** the parity test gains a declared list of what the view shows and
  no reading carries (each thing's true place in sight, her heel, her sails as drawn), and says why.
- The lead's to rule.

**"Never her position" (package 36), as the owner reads it in V-g17.** The pilot serves no
position, but two things let a page work one out:
- **The coast's offset,** with the coast's file in latitude and longitude, gives her true place to
  the metre (above).
- **A ship in sight at her true place** gives it too, to anyone who knows where that ship is.

To keep the rule's spirit, a real build would need:
- **The coast served already placed in her frame** (its mesh turned and set from her by the
  server), never an offset to a point whose latitude the page holds; or the coast's file served in
  her frame with no latitude in it.
- **What is in sight served only as far as it is in sight,** by the same visibility and haze the
  lookout uses: a hill or a ship beyond the horizon is not served.
- **A test that no payload the view receives holds a latitude or longitude of hers, or a point from
  which hers follows by a sum.**

**What serving true relative places means for the engine:**
- **A second channel from the truth to the page,** beside the readings: the view reads where things
  are, not what the crew reckons. It must be kept apart from every reading a captain takes, or the
  parity rule decides it (above).
- **A visible state for far ships:** a far body has no rig, heel or guns. The pilot loads a copy of
  her file and sets her sail by the far body's word; a real build would keep that copy with her far
  body, or serve less of a far ship (her hull and sails alone).
- **A cost a snapshot,** measured above, which grows with the ships in sight.

### The fixed view, the model's picture and the tests

- **The fixed view, the switches off:** every pixel the same, old (1efa7c5) beside new, for the
  same 60 views.
- **The page with the switch off:** nothing is asked of the server and nothing is drawn but what
  was drawn before. The key e turns it on and off again; on the game's own server it says once
  that no ships in sight are served (the asking's 404 is the browser's one console line), and
  draws as before.
- **The model's picture is unchanged.** Its path draws her alone and passes no ships, no coast and
  no lights of theirs.
- **On 996749e:** the server's tests, the map view's and the browser's probe. 69 passed, none failed
  or skipped. No test was added, skipped, xfailed or loosened. The new file is ruff clean, with no
  line over 100.
- **With every switch on together** (the light, the cloth, the shadows, the sails held, the smoke,
  the flashes, the coast and the ships), in the fixed view and the orbit, by day and after dark: no
  errors.

### Poses, for the coordinating session

**The scenarios,** kept in scratch, each started with
`python -m freesail.ui.pilot_ships --pilot-ships --scenario <file>`:
- **By day:** the game's frigate (`data/ships/frigate-36.yaml`) off Cartagena, from
  1805-06-14T17:30, at 37 31.8 N 0 59.1 W, heading 090° at four knots, the wind north at eight
  knots, clear. In sight:
  - the French brig-sloop *Railleur* at 37 31.65 N 0 59.05 W, cruising for prizes off Cartagena,
    her colours shown;
  - the British merchant brig *Two Brothers* at 37 33.3 N 0 59.4 W.
  - Orders: `set plain sail`, `beat to quarters`.
- **Four sail:** the same, with a Spanish schooner at 37 32.4 N 0 58.3 W and a British cutter at
  37 30.9 N 1 00.2 W, both cruising off Cartagena.
- **The fight:** the game's cutter (`data/ships/cutter.yaml`) heading 248°, the brig at
  37 31.60 N 0 59.05 W, and the British frigate *Lively* at 37 31.50 N 0 59.03 W, cruising for
  prizes. Give the cutter `engage the brig-sloop to larboard`.
- **The fight after dark:** the same from 21:50. The frigate's top lights and the brig's stern
  lantern are set at the start by hand: `vessel_locker(v).lights = "top lights"` (and
  `"stern lantern"`) after `prepare_game`, in a launcher of a few lines.
- **The coast:** the by-day scenario, her account set a mile to the SSW (200°) of her true place
  after `prepare_game` (`world.navigation.reckoning.set_position`), served once with
  `--pilot-ships` and once without.

**The poses:**
1. **By day, `?view=webgl&ships=1&light=1&orbit=1&facing=250&sun=200,35`,** after five minutes or
   so of her clock, her sail set: the brig as herself, seen across the frigate from her larboard
   quarter, at her true place under two cables to starboard, her colours, sails and lines; the
   merchant brig far off, without her lines.
2. **Four sail, the same address:** the schooner and the cutter at a mile or more, each her own
   rig, in the haze.
3. **The fight by day, `?view=webgl&ships=1&flash=1&smoke=1&light=1&orbit=1&facing=90&sun=200,35`,**
   on the cutter, the clock held. Her broadside, stamped now, given in the browser's console:
   `var P = FreeSailApp.pilotShips, s = P.data.ships.find(x => x.id === "lively"),
   t = FreeSailApp.state.snapshot.tick; P.firings.lively = s.snap.guns.filter(g =>
   g.id.endsWith(".starboard")).map((g, i) => ({gun: g.id, tick: t - 0.02 - i * 0.01}));
   FreeSailApp.drawShip();` (`t - 4` for her smoke).
4. **The fight after dark,** the same address without `&sun=` and with `&lanterns=stern`: her
   flashes out of the dark, her top lights, the brig's stern lantern and the cutter's own.
5. **The coast, old beside new, `?view=webgl&coast=1&facing=90`,** on the two servers of the
   coast's scenario: the hills by the reckoning, a mile out, and at their true place.
6. **The switch off, `?view=webgl&scene=1`:** the stand-ins as before; the key e for the ships as
   themselves.

## 2026-12-06: her ensign at the peak (V-g24), at 64aa193

On the pilot's branch alone, never merged. The owner, seeing experiment (e) live off Cartagena
with every switch on: "It's looking absolutely fantastic so far, but I notice, the red ensign at
the peak no longer seems to render." The order was to find the cause by turning the cloth (b),
the ships (e), the shadows (h) and the sails held (a) off one at a time, mend it at its cause,
and add a check that her served flags are all drawn under every combination of the switches.

**Not found: the fault does not show in this container's browser.** Her ensign at the peak was
drawn in every pose and every combination tried. So it is not mended; nothing was changed in the
drawing on a guess. The check is added, and it can be run in the owner's own browser, where the
fault shows. One other fault of (e)'s was found on the way, in the keys, and is mended; it does not
touch the flags.

### The pose

The owner's pose, as near as picture 3's log shows it: the game's frigate *Amazon* off Cartagena
from 1805-06-14T17:30, plain sail set, the British merchant brig *Two Brothers* to the northward.
This is (e)'s by-day scenario without the French brig-sloop and without `beat to quarters`. The
brig starts 2.8 km off, as the coordinating session found. Her flags were served as the
coordinating session saw them: the red ensign at the peak and the red pendant at the main truck.
The page's address was the owner's:
`?view=webgl&orbit=1&light=1&shadow=1&aback=1&coast=1&ships=1&flash=1&smoke=1&cloth=1`.

### What was tried, and the ensign drawn in each

- **The four switches off one at a time** (b, e, h, a), and b with e: drawn in each. This was done
  at tick 0, and at tick 600 with her sails set and hove to. It was done in the owner's pose and
  in (e)'s by-day pose, where the brig-sloop lies a cable and a half off and her flags are cloth
  too.
- **The page opened at the start and held open,** as the owner's was, the clock run at 10x for ten
  minutes of the game: drawn in each of ten shots.
- **The clock at 1x, 10x, 60x and 300x** in turn, with her cloth's particles read after each: every
  number finite, and the ensign drawn.
- **The orbit at eight bearings,** at 17:40 and again at 19:10 under the low sun: drawn in each.
- **Other screens:** 1920 by 1080 at a pixel ratio of 1.25; 1440 by 900 at 2; 2560 by 1440 at 1.
  Over the 64 combinations of the orbit, the cloth, the ships, the shadows, the sails held and the
  coast, there was no fault on any of them.
- **The new check over every combination of the ten switches:** 1,024 combinations at 19:10,
  with no fault. The ensign showed in at least 444 pixels, the pendant in at least 120.

### The three suspects, read through

- **Another ship's cloth in her buffers** (`otherCloth` sends its fills to `c.clothParts`, the
  buffers her own cloth draws from). This is not it, by the code and by the pose.
  - Her fills are sent again before she is drawn in every frame (`clothPass`: `if (i ||
    !clothUp)`), except a frame in which the sun's map has just sent them. The map sends them
    each time it is drawn anew, before her pass, with nothing between.
  - In (e)'s by-day pose the brig-sloop's flags were cloth beside hers, and hers were drawn.
  - In the owner's pose the brig lies beyond `SHIPS_CLOTH_M`, and no other cloth was made.
- **Her mesh's flags left out while her cloth isn't built.** Not it. The mesh leaves her flags out
  on the same switch the cloth is built on (`glView.cloth`), in the same draw. The kept mesh is
  only kept while its switch is the same (`same` asks `meshCloth === cloth`).
- **V-g22's spars covering the peak.** Not it. A spar's round face is drawn on its own stroke's
  quad, as wide as the gaff's line on the screen, and the ensign showed clear of the gaff in
  every shot.

### Why it may not show here

This container gives one WebGL2: SwiftShader, a software card, through ANGLE on Vulkan. It has
24-bit depth and four samples. Asking Chromium for any other ANGLE back end gave the same card.
The owner's browser draws on their own card.

So the fault is one of two things:
- **the card's:** a difference this browser cannot show;
- **a state of the game the poses here did not reach:** a flag served otherwise, a wind, or a
  sequence of keys.

The page's files are served with `Cache-Control: no-cache`, so a stale script in the owner's
browser is unlikely.

### The check

- **In the page:** `FreeSailApp.flagsDrawn(names)` (`client/app.js`). It needs the clock held and
  is run from the browser's console.
  - **Which flags:** her served flags, `flags` and her signals' `hoists`.
  - **The combinations:** every combination of the switches named, by default all ten: the
    light, the scene, the coast, the orbit, the flashes, the smoke, the cloth, the ships, the
    sails held and the shadows.
  - **How each flag is tested:** for each combination the view is drawn as it stands, then once
    more with each flag left out, and the canvas's pixels that differ are counted (a pixel
    differs by more than 6 in its four channels summed).
    - A flag is left out by making its place no place, so the other flags keep their names and
      their cloth keeps its state.
  - **A fault:** a flag that shows in the view of its camera alone, but in no pixel under a
    combination. The cameras are the fixed view; the scene's eye, which the coast and the ships
    in sight take too; and the orbit.
  - **What it returns:** each combination's pixels, the faults, and the browser's card
    (`renderer`) and depth bits.
  - **The cost here:** two seconds for 16 combinations, 130 seconds for all 1,024.
- **On the command line:** `python tools/pilot_flags_check.py` (new). It works through these
  steps:
  1. It serves the game with the ships in sight, in a thread of its own process on a free port.
     Its consent records and saves go to a temporary folder.
  2. It opens the page in the pre-installed Chromium with every switch on.
  3. It advances the clock 600 ticks and holds it, then runs the page's check.
  4. It prints each flag's fewest pixels and every fault, and exits 1 on a fault or a page
     error.
  - **Options:** `--scenario`, `--ticks` and `--switches`.
  - **The pose:** with no scenario it writes the owner's pose, with the brig-sloop a cable and a
    half off as well, so that another ship's flags are cloth too.
  - **Its run on 64aa193:** 1,024 combinations at tick 600, with no fault, in 156 seconds
    (3 minutes 38 seconds with the serving and the page's opening). The red ensign at the peak
    showed in 428 pixels at the fewest, the red pendant at the main truck in 119. Each camera
    alone: the fixed view 563 and 136, the scene's eye 619 and 143, the orbit 511 and 125. Exit 0.
  - **Why it is not a test:** the slow tier is chosen in `tests/conftest.py`, which is not the
    pilot's file. A test file would have put a two-minute browser run in the fast tier.

### What would find the cause

These steps are on the owner's machine. Set the pose where the ensign is missing, and hold the
clock. Then, in the browser's console:

```js
FreeSailApp.flagsDrawn(["cloth", "ships", "shadow", "aback"])
```

This takes a couple of seconds here. Then run `FreeSailApp.flagsDrawn()`, all 1,024
combinations, which takes a few minutes. What to bring back:
- the result's `faults` and `alone`;
- its `renderer` and `depthBits`;
- a picture of the view with the ensign missing, and its bearing.

A fault names the switches it needs, and the renderer names the card. With those, the cause can
be found and mended at its root.

### Found on the way, and mended: the keys

(e) put the asking of the ships in sight between the switches' keys and the lanterns' turn, so the
lanterns' `else` hung from the asking:
- With the ships or the coast on, the y key did nothing.
- With both off, every other switch's key turned her lanterns as well.

Pressing y, y, u, f, b, e, e, y gave:
- **At d605c54, ships and coast on:** her lanterns stayed none throughout.
- **At d605c54, both off:** stern, top, nets, none, stern, stern, top, nets.
- **Now, in both:** stern, top, top, top, top, top, top, nets.

The asking now follows the whole chain, after any switch.

### Files touched

- `client/app.js`: the keys, and the check.
- `tools/pilot_flags_check.py`, new: ruff clean, no line over 100.

`client/shipgl.js` is untouched, so the fixed view's pixels and the model's picture are as they
were. The page never calls the check itself.

### Tests

- `tests/test_server.py`, `tests/test_map_view.py` and `tests/test_browser_probe.py` with
  `--slow`: 83 passed, none skipped, in 310 seconds. They were run on the tree that became
  64aa193, with (g)'s server side beside it uncommitted (`freesail/ui/pilot_ships.py`, not in
  this commit).
- `ruff check` and `ruff format --check` on the new tool: clean; no line over 100.
- No test was skipped, xfailed or loosened, and no pin moved.

### Poses, for the coordinating session

- **The owner's pose:** the scenario above, served with
  `python -m freesail.ui.pilot_ships --pilot-ships --scenario <file>`, and the owner's address. The
  ensign shows from 17:30 on.
- **The check:** `python tools/pilot_flags_check.py` on the pilot's branch, or
  `FreeSailApp.flagsDrawn()` in any browser with the clock held.

## 2026-12-06: experiment (g), her lights from the game and the night signals drawn (V-g21), at 4bd9025

On the pilot's branch alone, never merged. Built as a proof of concept, as the owner asked
(V-g30): enough to show it works, to measure it and to show it live. The grander design is under
"For the real build" below.

**What it does.**
- **Her lanterns come from the game:** her locker's `lights`, served by the pilot's server.
  `&lanterns=` and the key y now set them over the served lights.
- **The night signals are drawn:** hers and each ship in sight's, read from the words of what
  is shown or fired, on the game's clock from each one's breaking out.
  - With the light (u): their lanterns in their figure, their rockets and their false fires.
  - With the flashes (f): their guns' flashes.
  - With the smoke (s): the guns' and the fires' smoke.
- **They need the pilot's server:** `python -m freesail.ui.pilot_ships --pilot-ships`. The page
  asks it for her lights whenever the light is on, as it asks for the ships in sight.
- **Others' signals are served, contrary to the viewer's ruling of 2026-11-11.** That ruling
  served no ship's signals but the followed ship's own. The pilot serves the others' too, as
  V-g16 and V-g21 ask.

### Her lanterns

- **Served:** `own.lights`, the words her locker keeps: none, stern lantern, top lights, or a
  lantern at her nets. The game's snapshot serves none of them.
- **The override:** `&lanterns=none|stern|top|nets`, or the key y in turn: as served, none,
  stern, top, nets, then as served again.
- **Seen:** her stern lantern as served in each night pose below. The game gives a ship in
  company her stern lantern for `hoist the top lights`.
- **Checked:** the turn from each start (served, `none`, `top`), six presses of y each, the
  words given to the drawing at each step.

### What the words are read as

`ShipGL.nightShow(words)` reads the words of a night or fog signal into:
- its lanterns, each set in a figure with its count and its place;
- its guns, rockets and false fires, each at a time from the breaking out;
- whether the guns repeat;
- the words it draws as nothing.

It was run over every distinct form in the six books' night and fog signals (271), and three of
the private tables' night forms: 274 in all.
- Each was read as the words say, after two mends in the draft: a light's place lost when no
  figure came before it, and "half a minute after one" not counted as a gun.
- 14 forms have parts drawn as nothing: muskets, musketry, a drum, a bell, horns, conchs, a
  swivel, and "the private signal's lights".
- Four are drawn as nothing at all: "a volley of musketry", "bells rung", "drums beaten" and
  "the private signal's lights" (that last needs the month's table, which is not served).

**The times are judgement** (the books give none):
- **The order:** each part in the words' order, one after another.
- **Guns:** one every 5 s; 2 s quick; 15 s slow; 30 s "at half a minute's interval". "A minute
  after" counts from the last gun before.
- **Rockets:** a rocket 4 s after what went before.
- **False fires:** a false fire burns 60 s; "one after another" lights each as the last goes out.
- **Lanterns:** shown from where their words come until the signal is hauled down.
- **Repeats:** guns "at intervals" or "repeated" fire every 120 s; "every half hour" every 1800 s;
  "every hour" every 3600 s.
- **The maker's choice:** "a rocket or false fire" is drawn as a rocket.

### How they are drawn (judgement)

- **The places:**
  - **The mizen peak:** the aftermost gaff's outer end, else the aftermost mast's head.
  - **A named topmast head:** that mast's topmast head; a two-masted ship's mizen is her main.
  - **The ensign staff:** 2.6 m above her stern lantern.
  - **The masthead, and no place given:** her main's highest point.
- **The figures:** the lanterns are 1.5 m apart, hung below their place.
  - Abreast or horizontal: across her.
  - One over the other: a column.
  - A triangle or a square: their corners.
  - In one place: a cluster.
  - High and low: across her by the main topmast head, and 3 m above her main mast's foot.
  - Lights at every masthead: one at each.
- **"N lights" with no place:** fore and aft, at her mastheads and her ensign staff, spread over
  them.
  - The first try hung them along a line from her fore top to her stern lantern. They stood among
    her sails and read as glows on the canvas.
  - At the trucks they stand clear above the sails.
- **A rocket:**
  - **The rise:** let go from her lee quarter, it rises in 2.5 s to 6 m above her highest
    masthead, with four sparks trailing.
  - **The burst:** ten stars, thrown out and falling, gone in 1.6 s.
  - **Its height:** far less than a signal rocket rose. The orbit frames her with about 13 m
    above her trucks, so a burst 55 m above her rail lay at the frame's top edge and out of it.
  - **Its light:** a rocket's sparks and stars glow and light nothing. They are 60 m up, and a
    flash's light falls to half in 3 m, so lighting her with them changed no pixel. It cost
    28 ms a frame in the orbit, where the sea's every pixel summed them.
- **A false fire:** held 1 m out beyond her quarter and 1.5 m above her rail, both quarters in
  turn. It burns about half again as strong as a 6 lb gun's flash at its first instant, with a
  flicker and two seconds to catch. Its smoke is let go every 4 s as a small round's.
- **A signal gun:** the next of her lee side's guns, fore to aft (judgement: guns fired to
  leeward). Its flash and smoke are made by the action's own code (`effects`), as the ships in
  sight's rounds are.
- **The colours:** each glow takes its own colour: the lanterns warm, a rocket's a pale gold, a
  false fire's a blue-white.
  - The light a false fire throws on her faces takes the flashes' one colour, warm, since the
    faces' shader has one colour for all the flashes.
- **The limits:**
  - **Glows:** up to 48 in all.
  - **Lighting:** the first 16 lanterns (hers, then the signals', then the ships in sight's)
    light the faces and the sea, as before. So do the 16 strongest flashes that light at all.

**The clock.** Each signal is timed from its breaking out on the game's clock, as the action's
flashes and smoke are: still while the clock is held, and drawn anew each frame while it runs.
The cloth's frame carries the drawing while any signal is yet to come or still burning (its
smoke included).

### What is served, and what is not

**Served,** pilot-only, by `GET /api/pilot/ships`:
- **`own.lights`.**
- **`own.signals`, and `signals` on each ship in sight:** each night signal, fog signal,
  private signal and reply she has made and not hauled down, with:
  - its key, its book and its words (`Entry.show`, `Entry.fire`, the private table's);
  - its meaning;
  - the tick it was made, and the tick it breaks out.
- **A private signal or its reply:** only when it is by lights or fire. By day it is flags, and
  is served as flags already.

**Not served:**
- **A hoist not yet run up.** Hers appeared once it broke out, 66 s after the order, and not
  before. So the page never sees a signal before it shows.
- **The fog signals kept** (`Locker.fog_signals`, `fog_since`): a bell every two minutes at
  anchor, a gun every half hour under way in company, the drum alone. They are sound, apart from
  the gun. Serving `fog_since` would draw that gun as a repeated signal.
- **An answer by night.** The game's answer is the answering pendant, a flag, by night as by
  day. It is not a night signal, and is not drawn.
- **The month's private table.** So "the private signal's lights" is drawn as nothing.

### What was seen

The pose: the game's frigate *Amazon* off Cartagena after dark (from 1805-06-14T21:50), plain
sail set. The British brig-sloop *Wasp* lies a cable and a half on her starboard beam, and the
merchant brig is to the northward. Every shot was taken with the clock held at the second named.

1. **"Make the signal to reef the topsails"** (the night book's No. 9: four lights and a rocket
   or false fire), the orbit from her larboard quarter:
   - **At once:** four lanterns, at her three mastheads and her ensign staff.
   - **Seconds 1 and 2:** the rocket rising from her lee quarter with its trail.
   - **Second 3:** its stars above her trucks.
   - **Second 10:** the stars gone, the lanterns burning on.
2. **"Make the signal enemy in sight"** (two guns and a rocket or false fire):
   - **The guns:** her foremost lee gun at second 0 and the next at second 5, each with its
     flash and smoke.
   - **The rocket:** at second 10.
3. **"Make the signal negative"** (two false fires): one at each quarter, lighting her mizen,
   their smoke drifting off to leeward. Still burning at second 30.
4. **The brig-sloop's own signal, served:**
   - **How it was made:** in a launcher in scratch, since the game's captains made none in this
     pose. It sets her stern lantern and makes the night book's "a strange sail in sight" (one
     gun, two lights one over the other and a rocket) on her locker at tick 90, as her captain
     would.
   - **Seen across the frigate from her larboard bow** at 318 m: her gun, her two lanterns, her
     stern lantern, and her rocket bursting over her.

No error on the page in any of them. On the game's own server, with the light alone, the page
says nothing and draws as before (her lights are asked once, and the 404 is the console's one
line, as with the ships). With the ships on as well, it says once that no ships in sight are
served.

### The cost by night

A finished frame was timed in this container's software card (SwiftShader), the clock held at
about 21:52:
- **The timing:** fifteen frames, each finished by reading a pixel back. Three runs each, the
  range given.
- **The full hoist,** put into the page at once:
  - her reef signal's four lanterns as its rocket bursts;
  - her enemy-in-sight's first gun as it fires;
  - two false fires half a minute alight with their smoke;
  - lights at every masthead, with a gun;
  - the brig-sloop's own signal at eight seconds.
- **What that makes:** 9 lanterns, 13 flashes (3 that light), 19 smoke rounds and 3 guns.

| The view (the light, the flashes, the smoke, the ships in sight) | Without the signals (ms) | The full hoist (ms) |
|---|---|---|
| The fixed view | 11 to 14 | 33 to 35 |
| The orbit | 20 to 24 | 52 to 56 |
| The orbit, every switch on (the cloth, the shadows, the sails held, the coast as well) | 23 to 26 | 52 to 64 |

Each part alone, against 10 to 11 ms with none in the fixed view (one run each, about 2 ms of
noise):

| Part | Fixed view (ms) | Orbit (ms, against 21) |
|---|---|---|
| Four lanterns | up to +2 | +5 |
| A rocket's burst (glowing only) | none | none |
| A rocket's burst, lighting as the flashes do (the first try) | +5 | +28 |
| A gun as it fires | up to +3 | none |
| A gun's smoke at 10 s | +1 | none |
| Two false fires, without their smoke | +1 | +2 |
| Two false fires with their smoke (16 rounds) | +7 to +8 | +6 |

- **The smoke is the most of it.** A false fire's smoke let go every 2 s (32 rounds) cost
  +17 ms; every 4 s it costs about half that.
- **Reading the signals:** at most 0.3 ms a frame. Each signal's words are read once and kept by
  its key, its breaking out and its words.

### The fixed view, the model's picture and the tests

- **The fixed view, the switches off:** every pixel the same, old (1efa7c5) beside new, for the
  same 60 views, lit and by night.
- **The model's picture is unchanged.** Its path draws her alone, without the light, her
  lanterns or any signal.
- **The page on the game's own server:** as above.
- **The tests:** `tests/test_server.py`, `tests/test_map_view.py` and `tests/test_browser_probe.py`
  with `--slow`, on 4bd9025's tree: 83 passed, none skipped, in 295 seconds. No test was
  skipped, xfailed or loosened, and no pin moved. `freesail/ui/pilot_ships.py` is ruff clean.

### For the real build

- **The night book in full.** The figures of the 1799 book's leaves 38 and 39 (lights in figures
  in the presence of an enemy), the places each book gives its lights, and the signal's lanterns
  hoisted by their halyards in the time the game gives a hoist.
- **The game to fire a signal's guns.** The game fires no gun for a signal, so the guns are
  drawn on the page's times. The engine should time each gun within the signal, so the game and
  the picture agree by construction. A signal gun would then be heard where the game hears it.
- **A rocket's true height,** with a view that can follow it up.
- **Each light's own colour on the faces:** a colour for each flash in the shader, so a false
  fire's blue-white lights her as it glows.
- **The fog signals kept** (`fog_since`) served and drawn, and the sounds (a bell, a drum,
  muskets) said in words, since they cannot be seen.
- **Served through the game's own snapshot**, not the pilot's route, under a ruling on whether
  others' signals are served.
- **A false fire's smoke as one stream** in place of rounds: fewer puffs, at a fraction of the
  cost.

### Files touched

- `client/shipgl.js`:
  - `nightShow`, `signalLampsOf`, `signalFlashesOf`, `signalSmokeOf`, with a rig's places
    (`rigOf`, `signalPlaceOf`, `quarterOf`);
  - `opts.signalLamps`;
  - each flash's own colour, and glowing only;
  - glows up to `MAX_GLOWS`, with `MAX_LAMPS` and `MAX_FLASHES` lighting.
- `client/app.js`:
  - her lanterns as served (`herLanterns`), the override's turn;
  - the night signals (`nightIn`, `nightOfShip`), the others' flashes and smoke as one ship's
    (`flashesFor`, `roundsFor`);
  - the server asked with the light on, the missing server said once with the ships or the coast;
  - the cloth's frame kept while a signal is alive.
- `freesail/ui/pilot_ships.py`: `own` (`own_lights`), and `signals` on each ship in sight
  (`night_signals`). It is ruff clean, with no line over 100.

### Poses, for the coordinating session

- **The scenario,** in scratch: the game's frigate (`data/ships/frigate-36.yaml`) off Cartagena,
  from 1805-06-14T21:50, at 37 31.8 N 0 59.1 W, heading 090° at four knots, the wind north at
  eight knots, clear.
  - In sight: a British brig-sloop (`brig-sloop`) at 37 31.65 N 0 59.05 W, and the British
    merchant brig *Two Brothers* at 37 33.3 N 0 59.4 W, both cruising off Cartagena.
  - Orders: `set plain sail`, `hoist the top lights`.
  - Served with `python -m freesail.ui.pilot_ships --pilot-ships --scenario <file>`.
- **The address:** `?view=webgl&light=1&flash=1&smoke=1&ships=1&orbit=1&facing=250`, and
  `facing=336` to look across her at the brig-sloop.
- **The poses:**
  1. After five minutes or so, her sail set, order `make the signal to reef the topsails`. Hold
     the clock a second to three seconds after it breaks out (66 s after the order) for the
     rocket and its burst; the lanterns stay.
  2. `make the signal enemy in sight`: hold at its breaking out, and five seconds after, for the
     guns; ten to thirteen seconds after for the rocket.
  3. `make the signal negative`: the two false fires, any time in the minute after.
  4. **The brig-sloop's signal:** her signal made on her locker after `prepare_game`, at tick 90
     (`signals.make_hoist(vessel_locker(v), books, entry, quals, "wasp", 90, at_once=True)`, the
     entry `books.find("a strange sail in sight", "night")`), in a launcher of a few lines. Seen
     at `facing=336` from tick 95 to about 100.

## 2026-12-06: experiment (f), the model captains' picture at the pilot's standard (V-g20, V-g28), and the rocket's longer burst (V-g31), at c4d46bc

On the pilot's branch alone, never merged. Built as a proof of concept, as the owner asked
(V-g30): enough to show it works, to measure it and to show it live. The grander design is under
"For the real build" below. The owner's condition for bringing the WebGL into the full game is
that this standard holds for the model's ship view; this section is that case, and it goes into
the combined pilot's presentation.

**What it does.**
- **`&picture=pilot`:** the ship's picture that `ship_view` asks of the page is drawn by the
  pilot's WebGL, with all of the pilot's things on, whatever the page's own switches:
  - the light by the hour, her lanterns and the night signals as served;
  - the coast and the ships in sight at their true places, in the scene's perspective and haze;
  - the flashes and the smoke;
  - the flags as cloth, at their state when the picture is taken;
  - the sails held by her masts, and the sun's shadows.
- **The tool's request and post are today's.** `freesail/agents/pictures.py` and the server's
  `/api/picture` are untouched. The page asks the pilot's server for the ships in sight, her
  lights and the coast when the picture is asked, draws, and posts the picture as before.
- **Without the switch, the picture is today's.** Checked byte for byte against the pushed pilot
  (2e505a2) in the same pose and tick: the plain picture and the `view=webgl` one alike.
- **`&pss=N`:** drawn N times as large each way and scaled down (supersampling), 1 to 4. The
  default is 2 (below).
- **`&pshadow=PX`:** the size of the sun's shadow map, 256 to 8192. The default is 2048, the live
  view's.

**The stop rule.** The order says a pilot picture path must be a new file, or stop and say so.
It lives in `client/app.js`, one of the pilot's client switch files, beside the switches it
reads. It touches no server or tool file. `client/shipgl.js`, the pilot's own file, gains the
shadow map's size as an option.

### The two mends found on the way

- **The night sky behind her.** The WebGL leaves the sky clear, and the picture's backdrop kept
  the day's grey under it. At dusk and by night she stood in a pale box under a dark band. The
  picture now gives its backdrop the sky by the hour, as the live view does. By day no pixel
  changed.
- **The broadside's ripple.** The page spreads a broadside's rounds over a second, fore to aft,
  only when its own live view draws WebGL flashes or smoke. On a page with the plain view, the
  picture drew all eleven flashes at once at the firing tick: the picture hung on the page's
  switches.
  - **Mended at the cause:** each round now keeps its time within the ripple whatever the
    switches. Its tick moves by it only where the WebGL view draws the flashes or the smoke, as
    before, so the default view's rounds are unchanged.
  - **The picture** draws copies of the rounds at their times within the ripple.
  - **Checked:** two pages watched the same broadside, one plain and one with every WebGL switch
    on. Their pictures were byte-identical at the firing tick, two seconds on and six on.

### The poses

All are off Cartagena with the frigate *Amazon*, the hidden browser's software WebGL, and the
clock held.

| Pose | Hour | Tick | What is in it |
|---|---|---|---|
| Day | 17:30 | 613 | The French brig-sloop on her beam, the merchant brig, the coast |
| Dusk | 20:40 | 0 | The French brig-sloop, the coast; her sails not yet set (the start) |
| Night | 21:50 | 110 | The British brig-sloop with her stern lantern and her night signal's two lanterns; the signal gun's smoke; her own stern lantern; her sails not yet set |
| Night, her broadside | 21:50 | 374 to 543 | Plain sail set, her larboard battery fired at a mark, seen from larboard; the brig-sloop beyond her |

### The measures

The picture tests' own measures (`tests/test_pictures.py`): the spread of the luminance over
white (the floor `BLANK_STD` 4.0) and the share of pixels under `DARK_LEVEL` 110 (the floor
`DARK_FRACTION` 0.001). Times are in ms, from the tool's request on the page to the picture made:

- the first picture on a fresh page, which pays the context, the shaders and her mesh;
- the same page again;
- a fresh page again.

| Pose | Picture | Times (ms) | Spread | Dark share |
|---|---|---|---|---|
| Day | Today's (plain) | 105 / 50 / 128 | 46.2 | 0.040 |
| Day | Today's with `view=webgl` | 458 / 59 / 368 | 45.9 | 0.040 |
| Day | Pilot, ×1 | 795 / 149 / 719 | 48.9 | 0.043 |
| Day | Pilot, ×2 (the default) | 938 / 224 / 850 | 48.9 | 0.043 |
| Day | Pilot, ×2, map 4096 | 845 / 277 / 904 | 49.1 | 0.044 |
| Day | Pilot, ×3 | 979 / 344 / 985 | 48.8 | 0.043 |
| Dusk | Today's (plain) | 78 / 40 / 170 | 45.2 | 0.038 |
| Dusk | Pilot, ×1 | 792 / 102 / 592 | 6.6 | 1.0 |
| Dusk | Pilot, ×2 | 665 / 132 / 648 | 6.6 | 1.0 |
| Dusk | Pilot, ×2, map 4096 | 787 / 171 / 709 | 6.6 | 1.0 |
| Dusk | Pilot, ×3 | 737 / 195 / 854 | 6.6 | 1.0 |
| Night | Today's (plain) | 99 / 57 / 95 | 45.2 | 0.038 |
| Night | Pilot, ×1 | 645 / 79 / 671 | 5.8 | 1.0 |
| Night | Pilot, ×2 | 718 / 136 / 760 | 5.7 | 1.0 |
| Night | Pilot, ×2, map 4096 | 720 / 181 / 886 | 5.7 | 1.0 |
| Night | Pilot, ×3 | 863 / 207 / 835 | 5.7 | 1.0 |
| Night, broadside, at the firing tick | Pilot, ×1 | 654 / 179 | 16.3 | 0.999 |
| Night, broadside, 6 s on | Pilot, ×1 | 405 / 274 | 15.7 | 0.998 |
| Night, broadside, at the firing tick | Pilot, ×2 | 1106 / 331 | 16.4 | 0.999 |
| Night, broadside, 6 s on | Pilot, ×2 | 248 / 284 | 16.2 | 0.997 |

- **Of the time:** the pilot's server is asked in 5 to 30 ms, and 130 to 165 ms three times
  while it was busy. The WebGL's own drawing is 45 to 90 ms on a page that has drawn before, and
  250 to 475 ms the first time.
- **Plain sail set, by night,** the spread is about 15 to 16.
- **Every picture passes both floors.**

### Where the floors would fail: by night (a ruling for the lead, nothing moved)

- **By day** the pilot's picture stands far above both floors: a spread of 49, against 4.0.
- **At dusk and by night the frame is honestly dark.** Every pixel but the caption, her lanterns
  and the flashes is under 110. So:
  - **The dark share can't fail and says nothing:** it is 1.0 whether she is drawn or not.
  - **The spread is held by the caption and her lanterns.** It is 5.7 at night with her sails
    furled, and 4.3 to 4.5 without the caption's band, against the floor of 4.0.
  - **Within her own drawn box it is no better:** 4.1 by night and 3.2 at dusk, her sails
    furled. Measuring her box alone would not hold it.
  - **Her sails set hold it:** pale canvas on the dark sky gives 15 to 16 for the frame and 19.6
    in her box.
- **Where it would fail:** a ship at anchor or with her sails furled, by night, with her lanterns
  out of the frame. For instance, seen from the side away from her stern lantern, or with the
  lantern doused. The caption alone would carry the spread, at about 4.5, a hair above the floor.
- **What would hold them, for the lead to rule:**
  1. **The picture tests' poses stay by day, as now.** `lesson-falmouth` starts at 08:00. A
     night picture gets its own test of what the page says it drew, beside its pixels: the
     picture's own record of the ships, lanterns, flashes, rounds and coast drawn (the pilot
     keeps it as `pilot.what`).
  2. **A night eye, the owner's to rule:** the moon and the starlight from the almanac, so that
     her hull and furled spars stand grey against the sky, as a dark-adapted eye on deck sees
     them. It is a change of the look, not of the test.
- My recommendation is (1) now and (2) in the real build. The floor is not moved, and should not
  be: 4.0 is a blank frame's measure, and a true night picture is near one.

### The budget (V-g28)

- **The wait:** the tool waits `PAINT_WAIT_S` = 5.0 s for the page's post.
- **The budget proposed:** 1.5 s from the request to the picture made, in this container's
  software WebGL, for the worst pose. That pose is night, every switch on, a broadside's flashes
  and smoke, and the first picture on a page. The rest of the 5 s is for the PNG's encoding,
  the post, and a machine that is busy or has the tab in the background.
- **Measured against it:** the worst was 1.1 s, the broadside at the firing tick at ×2 on a
  fresh page. On a page that has drawn before, it was 0.15 to 0.35 s. Every pose and setting
  fits the budget.

**What each addition costs, on a page that has drawn before:**

| Addition | Cost | What it buys |
|---|---|---|
| The pilot's things over today's GL picture | +90 ms by day | The light, the scene, the ships, the coast, the cloth, the shadows |
| ×2 supersampling | +30 to +80 ms | The rigging's lines smoother; 0.9 % of the pixels change by more than 8 of 255 by day. Taken as the default. |
| ×3 supersampling | +60 to +120 ms more | Almost nothing more: 0.8 % against ×2 by day, 0.02 % by night |
| A 4096 shadow map | +40 to +55 ms | 0.2 % of the pixels by day, none by night. Not taken. |
| A broadside's flashes and smoke | +70 to +190 ms, in a pose with her sails set as well, so not the rounds alone | The rounds drawn |

- **Smoke settled:** the smoke needs no settling. Each puff is placed from its round's own age
  and numbers, not stepped from frame to frame, so it is settled by construction.
- **The cloth settled:** the cloth settles from rest for `CLOTH_SETTLE_S` (2 s) in fixed steps.
  Its cost is in the times above.
- **(h)'s sea** will be measured against the same budget, its components counted in.

### The tool call, refined (proposed, not built)

Today the tool is `ship_view(facing)`, where `facing` is degrees from the bow or a name, leeward
by default. A model captain could ask:

| Argument | What it is | Cost | Parity and fairness |
|---|---|---|---|
| `facing` | As now: where the eye stands, from her bow | None | As now |
| `height` | The eye's height: the orbit's tilt, from the water near her rail to looking down on her trucks, in degrees or words ("low", "from aloft") | The orbit's view draws its own sky and sea: about twice the fixed view's frame in the live view (20 to 24 ms against 11 to 14). Estimated from the live frames, not measured in the picture. | The player can orbit freely in the pilot; the model would get the same eye, one still at a time |
| `zoom` | Nearer to read her rig, farther to see the ships about her, within the orbit's limits | None in pixels; the shadow map's reach | As the player's wheel |
| `light` | The light by the hour, on or off; the true hour by default | Not measured here | **Amended after the owner's V-g33** ("Model may switch it off"): the model's picture takes a `light` choice as the player's key u does, one still at a time, and the true hour stays the default. My proposal had been the light always on, because off at night shows her as by day, which no eye on deck sees. |
| `coast`, `ships` | Shown or not | Less, never more: their meshes and one asking of the server (5 to 30 ms) | Off only takes away; a model might want her own rig clear of them |

- **The parity rule:** the player and a model are at parity for the roles on ships, and every
  drawn thing is first a reading.
  - **What the picture draws is each a reading:** the ships in sight (the lookout's list, at
    their true places by the owner's V-g17), the coast in sight, her lights and her signals, the
    guns' rounds, the hour and the wind.
  - **It adds no reading.** The only things drawn beyond a reading's words are the places
    themselves, which the owner allowed for the player and the model alike.
- **Fairness against the player:**
  - The player watches the live view continuously, with its motion.
  - The model sees a still on request, at the cost of a tool call and an image in its context.
  - The arguments above give it the player's freedom of eye, one still at a time. Nothing in
    them shows the model more than the player can see.

### Determinism (for the tests)

- **No chance:** the pilot uses no `Math.random`. Every scatter is a hash of the game's own
  numbers: a round's gun and tick, a signal's key.
- **What moves with wall time in the live view:**
  - the clock between snapshots, carried on by the wall clock;
  - the cloth, stepped from frame to frame with a step capped by the wall clock;
  - the ships in sight, as last asked every few seconds;
  - so the flashes, the smoke and the signals as drawn at the frame's clock.
- **How the picture fixes each:**
  - everything is drawn at the snapshot's own tick;
  - the server is asked anew when the picture is asked;
  - the cloth is made anew and settled from rest, with no wall time;
  - the rounds are drawn at their times within the ripple, whatever the switches (the mend
    above).
- **Measured:**
  - Every picture taken twice from the same page was byte-identical: every pose and setting in
    the table, and each of the broadside's.
  - A fresh page gave the same bytes in every pose without her rounds alive. That includes the
    brig-sloop's signal gun's smoke at night, which is drawn from the signal's served break-out
    tick and so needs no watching.
  - The picture is the same whether the page's own view is plain or WebGL with every switch on.
- **The limit:** her rounds, and the others', are known only by the page's watching. The
  snapshot serves each gun's count of rounds, not their ticks.
  - So a fresh page opened after a broadside draws none of its smoke, and the measure says so
    (`freshSame` false, rounds 0).
  - The others' rounds are drawn only on a page that asks the ships (`ships=1`).
  - The tests' pictures, with no rounds alive, are unaffected.

### For the real build

- **Serve each gun's last fired tick.** Today the engine keeps each gun's count and the battery's
  last tick. Serving the tick in the snapshot (`snapshot_guns`) and in each ship in sight's lets
  the picture draw a broadside from the state alone, on any page. This is combat's, the lead's.
- **The picture's own record** of what it drew goes back with the tool's words, so a model knows
  what was there to see, and a night test reads it.
- **The tool call's arguments as proposed,** with the light a choice as the key u is and the
  true hour the default (amended after the owner's V-g33).
- **The night eye:** the moon and the starlight from the almanac, so that her hull and spars
  stand grey against the night sky, in the live view and the model's picture alike (ruled for
  the real build by the owner's V-g32; the pilot's look and the picture tests' floor stay as
  they are, and the night test of the picture's record is still the lead's to rule).
- **A page always open to paint:** the picture still needs an open page. The lead's design (one
  painter, the player's page) stands. A hidden browser kept by the server for the models' stations
  is the grander step, for the lead to weigh.

### The rocket's burst, longer (V-g31)

The owner, at 2e505a2: "the rockets' burst could have the particles last a bit longer and drift
down further, for effect."

| | Before | Now |
|---|---|---|
| The stars burn | 1.6 s | 4.0 s |
| Thrown out | at 12 m/s, slowing to a stop at the end: 9.6 m out | at 12 m/s, slowed by the air in 0.8 s: 8.3 m at 1.6 s, 9.5 m at the end |
| Falling | 2 m/s² from rest: 5.1 m by the end | sinking to 4.5 m/s, reached in about half a second: 5.2 m at 1.6 s, 16 m by the end |
| Fading | as the square of the time left | slower at first, quicker at the end |
| Size | 0.4 m | from 0.4 m to 0.25 m as they fade |

- **The page's rule for a signal still alive** now follows the rocket's and the false fire's own
  lengths, which `ShipGL` gives (`ROCKET_S`, `FALSE_FIRE_S`). Before, they were hand-set figures
  in the page.
- **Within the orbit's frame, as before.** The burst is where it was, 6 m above her highest
  masthead. The stars fall from it toward her mizen masthead, inside the frame throughout.
- **The cost:** the same ten glows, for 2.4 s longer.
- **Seen, old beside new:** two servers in the same pose, at 2e505a2 and now.
  - Old, seconds 3 to 6 after the signal broke out: the stars at 3 and 4, gone at 5.
  - New: the stars at 3, 4, 5 and 6, sinking toward her mizen masthead and fading. They are
    gone at 6.5.
  - The poses are below.

### The fixed view and the tests

- **The 60-view check** of the fixed view against 1efa7c5: same 60, differ 0.
- **The tests:** `tests/test_server.py`, `tests/test_map_view.py`, `tests/test_browser_probe.py`
  and `tests/test_pictures.py`, with `--slow`: 85 passed.
- **A browser test failed once on this tree, and it was mine.** The first run failed the browser
  probe's `boat-and-visitor` plan at step 21 (the ship's view not drawn), with the page's error
  `Cannot read properties of null (reading 'guns')`.
  - **The cause:** the ripple, now run on every snapshot, read her guns before the page had her
    ship.
  - **Mended:** a guard. The whole set then passed.

### Files touched

- `client/app.js` (a switch file):
  - the picture path behind `&picture=pilot`, `&pss=` and `&pshadow=`;
  - the sky by the hour behind the picture;
  - the rounds' ripple kept whatever the switches;
  - the alive rule from `ShipGL`'s lengths.
- `client/shipgl.js` (the pilot's own):
  - the shadow map's size as an option;
  - the rocket's longer burst;
  - `ROCKET_S` and `FALSE_FIRE_S` given out.

### Poses, for the coordinating session

- **The day, dusk and night pictures:**
  - the (e) pose (`Off Cartagena, the brig in sight`, from 1805-06-14T17:30), and the same at
    20:40 for the dusk;
  - (g)'s night pose (from 21:50, with the brig-sloop's night signal made on her locker at tick
    90);
  - served with `python -m freesail.ui.pilot_ships --pilot-ships --scenario <file>`;
  - the address `?picture=pilot` (and `&pss=1|2|3`, `&pshadow=4096`);
  - `FreeSailApp.picture("ship")` in the page's console gives the picture.
- **Her broadside by night:**
  - (g)'s night pose with these orders added: `beat to quarters`, `cast loose the guns`, `load
    with round shot`, `run out the guns`, `engage a mark four cables on the larboard beam`, `hold
    your fire`;
  - at ten times the clock until her larboard guns are run out (about tick 370), then held, the
    word `fire`, and a tick at a time;
  - the picture from the larboard beam (`FreeSailApp.picture("ship", 270)`), at the firing tick
    and six seconds on;
  - a second page at `?picture=pilot&view=webgl&light=1&flash=1&smoke=1&cloth=1&ships=1&coast=1&shadow=1&aback=1`
    takes the same picture.
- **The rocket, old beside new:**
  - (g)'s night pose, at 2e505a2 and at this commit;
  - `?view=webgl&light=1&flash=1&smoke=1&ships=1&orbit=1&facing=250`;
  - after five minutes, the order `make the signal to reef the topsails`, held at seconds 3, 4,
    5 and 6 after it breaks out (66 s after the order).

## 2026-12-06: experiment (h), the sea state and the ship in the seaway (V-g27), the roll's coherence for the guns (V-g29), and the owner's rulings V-g32 and V-g33, at bbd7208

On the pilot's branch alone, never merged. Built as a proof of concept, as the owner asked
(V-g30): each stage shown live and measured, the first stage proved well, the rest proved where
it was small and described where it was large. The grander design is under "For the real
build" below. Nothing under `freesail/physics/` changed: the view reads what the engine serves.

**What it does.** `&sea=1`, or the key v, with the WebGL view and the pilot's server:
- **The sea served.** The pilot's server serves the sea about her and her motion (`own.sea`),
  which the game's snapshot gives only as words and two angles:
  - the wind sea's and the swell's heights, bearings and periods (`world/sea.py`);
  - her roll, pitch and heave as `physics/motion.py` keeps them, her natural roll period and her
    waterline length (`Particulars`);
  - the battery's order to fire on the roll (`roll_doctrine`: "up", "down" or none);
  - the game's seed;
  - her run from where the game began and her way over the ground, read only to keep the drawn
    waves fixed in the water as she sails through them.
  - Each ship in sight also gains her natural roll period and length.
- **Stage 1, the waves** (proved): the served sea's waves run on the orbit's sea to the horizon.
- **Stage 2, her motion** (proved for the roll and the heave; the pitch described): she rolls and
  heaves on those waves by her own response, her heavier rolls the engine's. The ships in sight
  ride the same water at their places, by their own roll periods.
- **Stage 3, the details** (the whitecaps and the waterline proved; the spray and the wake
  described): whitecaps on the crests by the wind's force; the water's own depth written, so a
  crest hides her hull below it.
- **V-g29, the roll for the guns** (proved and measured): while the order to fire on the down
  (or up) roll is in force, each of her rounds' flash, smoke and recoil is drawn at her next
  roll of that name on its side, its ripple about it.
- **The model's picture** (`&picture=pilot`, experiment (f)) draws her roll and the ships in
  sight's at its tick, whatever the page's switches.
- **On the game's clock:** the sea and the ships' motion move as the clock runs and stand still
  while it is held, as the flashes, the smoke and the cloth do.

**The choice: a sum of regular waves, in closed form of the clock, in the orbit's sea shader.**
- **What it is:**
  - The wind sea is ten waves, in bins from 0.75 to 2.5 times its peak frequency, their heights
    by Pierson and Moskowitz's spectrum about the served period, their bearings spread 35° either
    side of the wind's.
  - The swell is four waves, narrow about its own period (0.88 to 1.15) and bearing (8°).
  - The heights are set so that each train's drawn significant height (four times the root of
    its variance) is the served one. The bearings within the spread and the phases are numbers of
    the game's seed.
  - A swell within five points of the wind sea is the same water, as the engine counts it: the
    greater of the two is drawn alone.
  - Each pixel's ray meets the flat water, then takes two steps toward the waves' height (the
    heights alone), and the water's normal and its whitecaps are taken there from the whole sum.
  - A wave shorter than a few of a pixel's footprint is let go where it lies, so the far sea does
    not shimmer.
- **Why this one:**
  - **It is a function of the state and the clock alone.** The same seed, served sea and tick
    draw the same water in any frame and in the model's picture: (f)'s determinism holds with
    nothing kept between frames.
  - **Gerstner sums in the vertex shader** would need a mesh of the sea out to the horizon, where
    the orbit's sea is one full-screen ray-cast plane today. Their trochoid's sharper crests are
    the look's gain, for the real build.
  - **An FFT ocean** needs float render targets and several passes a frame. It is the real
    build's answer to the cost (below), and too much for a proof.
  - **Pre-baked looping textures per sea state:** the served sea moves continuously (its heights,
    periods and bearings change through the hour), so the bake would want many states or a blend
    between them, and a loop's seam in time.
- **The cost:** see "The cost of each stage".

**Stage 2: her response.**
- **Her table:** for each drawn wave, worked once for the served waves when the seaway is made
  (fourteen rows, 0.1 ms), not baked over every period and heading. The numbers are the same.
  - **Her roll:** the wave's slope across her (by its bearing from her heading) through her
    natural roll as a driven oscillator. Her roll period is served, worked as `physics/motion.py`
    works it (2πk/√(gGM), k = 0.4 of her beam); her damping is the engine's (`ROLL_DAMPING`,
    0.2); the frequency is the one she meets the wave at, by her speed through the water.
  - **Her heave:** the water's height under her middle, each wave by the share of her length it
    spans (the engine's `PITCH_WAVE_LENGTHS`).
- **Scaled to the engine:** her drawn roll's significant swing times `MOTION_GAIN` (1.27) is the
  served `roll_deg`, so the heaviest tenth of her drawn swings is the engine's "heavier rolls of
  the watch"; her heave likewise.
- **The phase:** each wave's phase at her middle is taken from her run from where the game began,
  carried on between askings at her way over the ground.
- **Measured over an hour of game time** in the pose at tick 498 (the served roll 8.6°, heave
  1.24 m, pitch 2.9°):

| | Served | Drawn |
|---|---|---|
| Her heavier rolls (the heaviest tenth of her swings) | 8.6° | 8.3° (her largest 10.9°) |
| Her roll's spread (σ) | | 3.39°; 2.54σ, the heaviest tenth of a Rayleigh train, is 8.61° |
| Her heave | 1.24 m | σ 0.49 m; 1.27 × 2σ is 1.24 m |
| The French brig-sloop's heavier rolls (her period 7.08 s, 1.9 km off) | none served | 9.9° |
| The merchant brig's (7.08 s, 1.7 km off) | none served | 9.4° |

  - **The heaviest tenth falls 4% short of the served** because the shorter sea's small
    wavering about level counts as swings: 104 of 1,009 swings in the hour were under 1°.
- **Her pitch is not drawn.** The shaders place every ship by her heel alone, about one axis.
  Pitch is a second axis through every program, the view's bounds, the shadows and the ships in
  sight's placing: for the real build. Her served pitch was 2.9°.
- **The fixed view draws her roll, not her heave.** Its sea is a flat band with no water at her
  side. A heave drawn there lifted her clear of the band in the model's picture, her keel shown
  above the sea: mended by drawing the heave (hers and the ships in sight's) only where the water
  is drawn, in the orbit.
- **Her boat in tow** is drawn as part of her (experiment V3's painter), so she carries it as she
  rolls. Its own response at its place on the painter is for the real build. No boat was in tow
  in this pose.
- **The ships in sight** are scaled by her own ratio of the engine's roll to the drawn: the
  engine serves no motion for them. Their snapshots serve no speed through the water, so they
  meet the waves as if lying still.

**Stage 3: the details.**
- **The whitecaps** (proved): on the crests above 0.55 of the drawn sea's highest, from 5.5 m/s
  of wind (a moderate breeze's) to full at 14. In the pose's 16 knots (8.2 m/s) they are a
  quarter on.
- **The waterline** (proved): the orbit's sea writes its own depth, so the water's surface hides
  her hull below it as she rolls and heaves. On a roll to windward her bilge comes out of the
  water on the near side, as it should.
- **The bow spray and the wake** (described, under the real build).

**What was seen.** In the pose below, the clock stepped:
- **In the orbit, from the starboard beam:** at tick 420 her roll was +3.3° (her starboard side
  down, toward the eye) and her deck showed. At 423 it was -8.7°, and her side and her bilge stood
  out of the water. Her masts swung between the frames.
- **The waves:** the two trains crossing, the long swell under the short sea; at a distance they
  read as a fine texture, and the far sea is calm, the short waves let go there.
- **A 2.2 m sea's slopes are gentle** (the swell's about 3°, the wind sea's about 7°). From a
  high eye the waves read as texture more than as hills. A low eye near her shows them better.
  The trochoid's sharper crests (Gerstner) would help here in the real build.

**V-g29: her rounds on the roll.**
- **Built:**
  - **The named roll:** her side passing level going down (or up), in a swing that goes on to at
    least 0.3 of her significant roll. The short sea's wavering about level is passed over
    (judgement: no gun captain fires on a wobble).
  - **Her rounds:** while the order is in force and the sea is drawn, each round fired in a tick
    is drawn at her next named roll on its side after that tick, its ripple centred on it. Its
    flash, its smoke and its recoil all follow, as they all read the round's drawn time.
  - **Rounds yet to be drawn** are placed again at each newer asking of the server.
  - **The engine's tick for each round is unchanged:** the view draws it when she is on the
    roll, up to a roll and a half later.
- **The measure:** the broadside pose below, at ten times, her larboard guns firing as they bear
  at a mark on her beam. First 900 game seconds without the order, then 900 with "fire on the
  down roll". For each round, the distance from its drawn time to her nearest down roll on its
  side:
  - **as drawn:** by the seaway she was drawn rolling by at that time;
  - **as placed:** by the seaway it was placed by.

| Her rounds | Rounds (ticks fired in) | Within a tenth of a roll period (0.82 s) of a down roll, as drawn | As placed |
|---|---|---|---|
| Without the order | 147 (63) | 24% | 23% |
| With "fire on the down roll" | 145 (67) | **94%** | 100% |

  - **By chance:** 406 down rolls came in the hour, one every 8.9 s, so about 19% of rounds would
    land within 0.82 s of one. Without the order, 24% did.
  - **The wait:** with the order, a round was drawn a median of 4.9 s after its tick, at most
    13.5 s.
  - **The up roll with the order:** 1% of rounds drawn near one.
- **Two mends found by the measure, old beside new** (the share as drawn, with the order):
  1. **Her run carried on by her speed through the water along her heading:** 61%. Her track over
     the ground ran about 8% faster than that and about 2° off it (her leeway and the stream). Mended at the
     cause: the server serves her way over the ground as the world's dealings take it, and the
     run is carried on at that. 86%.
  2. **A round placed once, as it came:** 86%. It was then drawn seconds later by a seaway asked
     later. Mended: a round whose ripple has not begun is placed again by each newer seaway.
     94%.
- **What still parts them:** two askings ten seconds apart now agree on her named rolls within
  0.05 s and on her roll within 1°. Sixty seconds apart, while she gathered way (3.0 to 3.25 m/s)
  and came up 2°, they were up to 8° of roll apart. The view guesses at her track between
  askings, and that is the case for the engine keeping the phase (below).

**Determinism in the model's picture.**
- **The roll:** the picture asks the pilot's server at its tick and draws her roll and the ships
  in sight's from that asking. In the pose at tick 423, and again at tick 498 on the final tree:
  - the same page twice gave the same bytes;
  - a fresh page gave the same bytes;
  - a plain page and a page with the sea, the orbit, the light and the ships on gave the same
    bytes as each other.
  - The picture's own record carries her drawn roll (-8.68° at tick 423), the live view's at
    that tick.
- **Her rounds on the roll:** the picture keeps the page's placing of each round, so the picture
  and the live view agree. A fresh page knows no rounds already fired: experiment (f)'s limit,
  unchanged.
- **A still at a whole tick:** a round's flash lasts a fraction of a second, so the picture at a
  whole tick shows it only when the named roll falls just before the tick. The smoke shows
  either way. The real build's served firing moment (below) would let a picture be asked at the
  flash.

**The cost of each stage.** Timed as in (f) and (g): this container's software card
(SwiftShader), a canvas of 915 by 436, each frame finished by reading a pixel back, fifteen
frames, three runs, the clock held, at the pose:

| The view (the light, the ships in sight, the coast) | Without the seaway (ms) | Her motion, the waves dropped (ms) | Her motion and the waves (ms) |
|---|---|---|---|
| The fixed view (draws no waves) | 18 to 22 | 17 to 21 | 19 to 24 |
| The orbit | 25 to 26 | 23 to 26 | 59 to 63 |
| The orbit, every switch on (the flashes, the smoke, the cloth, the shadows, the sails held) | 37 to 48 | 37 to 42 | 71 to 78 |

- **Her motion** costs nothing seen: working the seaway and her roll takes 0.1 ms a frame.
- **The waves** cost about 3.5 ms each on the software card, in the orbit, per frame: with 0, 1,
  4, 8 and 14 waves, 26, 28, 44 to 54, 58 to 95 and 77 to 92 ms (two runs each, the three march
  steps of the first build).
  - **The march's steps, old beside new:**

| March | Frame (ms) | Pixels moved by more than 8 levels in 255, against three steps |
|---|---|---|
| Three steps (the first build) | 70 to 74 | |
| Two (kept) | 61 to 64 | 0.8% |
| One | 51 to 57 | 3.3% |

  - **The heights alone in the march** (no slopes until the last) made no difference measured.
  - On a real card, fourteen waves with two steps are about 60 sines and cosines a pixel. Far
    under a millisecond at this size, by estimate: no real card was measured here.
- **The whitecaps and the water's depth** are in the waves' pass. The depth written alone (the
  waves on, none summed) cost nothing measured.

**Where the drawn motion and the engine's reduced model can disagree.**
- **The engine keeps no phase.** It holds the heavier rolls' size, eased over 90 s, and nothing
  of when she rolls. The view invents the when from the seed and the clock, and its size is
  tied to the engine's. The guns' steadiness under the order (`combat/shot.py`) halves the
  roll's share of the scatter whenever the round goes, whatever the drawn roll.
- **The rounds' times.** The engine fires each round at its tick. With the order, the view draws
  it up to 13.5 s later, on the roll.
- **Which waves roll her.** The engine rolls her by the significant wave's slope on the beam,
  magnified near her period and capped. The view rolls her by each wave's slope through her
  response. They agree in size by the scale, not in the make-up.
- **Her track between askings,** guessed at her way over the ground (above).
- **Her pitch,** served and not drawn.
- **The ships in sight's motion,** not served: drawn at her scale, as if lying still.

**For the real build (the grander design).**
- **The engine keeps the roll's phase.** A seaway state in the engine: each wave's phase from the
  seed, carried by the clock and her own run, with her roll and pitch as driven oscillators. It
  serves the roll, its rate and its phase to the view. The data and the picture then agree by
  construction: the log's "rolling heavily" and the drawn roll are one motion, on any page.
  Physics, the lead's to rule.
- **The gun captain waits for the roll the order names,** up to half a roll period: the order's
  true cost against its steadier aim. The round's moment is served within its tick, so its flash
  is drawn when it went off and the picture can be asked at it. Combat, the lead's to rule.
- **The sea:**
  - An FFT ocean, or a tile of heights and normals baked per train each frame, for a constant
    cost a pixel whatever the count of waves.
  - Gerstner's sharper crests.
  - The fixed view to draw the water near her too, so that her heave and the waterline are drawn
    in every view.
- **Her pitch:** a second axis through the shaders' placing, the bounds and the shadows.
- **Her bow spray:** particles (the smoke's system) when her bow meets a crest, by her pitch's
  rate and her speed.
- **Her wake:** a trail on the water from her track (her run served), fading with the distance
  astern, its width by her speed; pre-baked as a texture if liked.
- **A foam line where the hull meets the water,** from the depth's difference.
- **The ships in sight's motion** served as hers is, and her boat in tow riding its own place on
  the painter by its own table.

**The owner's rulings on (f), recorded.**
- **V-g32, the night eye:** "Yes, in the real build". The moon and the starlight from the
  almanac, so her hull and spars stand grey against the night sky, in the live view and the
  model's picture alike.
  - Written into the real-build list in (f)'s section above and into the combined pilot's.
  - The pilot's look stays as it is, and the picture tests' floor does not move.
  - The night test of the picture's record is still the lead's to rule.
- **V-g33, the light in the model's picture:** "Model may switch it off". The model's picture
  takes a `light` choice as the player's key u does, one still at a time, and the true hour stays
  the default.
  - (f)'s proposed `ship_view` arguments are amended above to match.
  - My proposal had been the light always on. Nothing was built for the pilot.

**The fixed view and the tests.**
- **The fixed view, the sea's switch off:** every pixel the same, old (1368120) beside new, for
  the same 60 views, lit and by night.
- **The model's picture without the served sea** draws as before: it draws her roll only where
  the pilot's server serves the sea.
- **The tests:** `tests/test_server.py`, `tests/test_map_view.py`, `tests/test_browser_probe.py`
  and `tests/test_pictures.py`, with `--slow`, on this tree: 85 passed, none skipped. No test
  failed on the way.
- **ruff** is clean on the server's file, and no Python line is over 100.

**The files touched.**
- `client/app.js`, the pilot's switch file: the switch and its key, the server asked with it,
  her roll and heave, the ships in sight riding, her rounds placed on the roll and the measure,
  and the picture's seaway.
- `client/shipgl.js`, the pilot's own file: the waves, her response, the named roll, the orbit's
  sea shader's waves, whitecaps and depth.
- `freesail/ui/pilot_ships.py`, the pilot's own file: `own.sea` and each ship in sight's roll
  period and length.
- This note.
- Nothing under `freesail/physics/` or any other engine file.

**The poses** (scratch scenarios, never committed; the coordinating session takes the pictures):
- **The seaway:** Off Cartagena with the wind raised to 16 knots from the north (a moderate sea on
  her beam), a long swell from the south-west left by a gale six hours before (put into the
  sea's hourly record by the scratch script before the start). The frigate heads east at 4 knots
  under plain sail, the French brig-sloop a cable and a half on her starboard beam and the
  merchant brig a mile to the north. "A confused sea, the swell from the south-westward": wind
  sea 1.07 m at 4.1 s, swell 1.92 m at 8.3 s. Run seven minutes at ten times for her roll to
  build (the engine eases it over 90 s), then held. Look at
  `?view=webgl&light=1&ships=1&coast=1&orbit=1&sea=1`:
  - from the starboard beam, low and near (tilt about 3°, zoom 0.5), at ticks 420 and 423;
  - from 30° off her starboard bow, a little higher (tilt 7°, zoom 0.6).
- **Her broadside on the roll:** the same, at quarters, her guns cast loose, loaded with round
  shot and run out, a mark four cables on her larboard beam, her fire held. Run to her larboard
  guns loaded and her roll built, then "fire as they bear", then "fire on the down roll", at ten
  times. Look at `?view=webgl&light=1&ships=1&coast=1&orbit=1&sea=1&flash=1&smoke=1&facing=270`.


## 2026-12-06: the combined pilot and its presentation, for the owner and the lead, at 8cdae52

On the pilot's branch alone, never merged. The owner's V-g4: "The final pilot can combine all
three light, second ship, and coastline together, once all constructed, for presentation to me
and to the lead when they are next available." This is that pilot, with everything built since:
the orbit, the flashes, the smoke, the cloth, the sails held, the shadows, the ships in sight as
themselves, her lights and the night signals, the model's picture and the seaway. The owner
approved the last of them, the seaway, in V-g34, and that ended the experiments. Each has its own
section above, with its measures, its poses and its limits. This one is the presentation:
- how to see it all;
- what each part showed and what it costs, on this container's card and on the owner's;
- where the model's picture stands, the owner's condition for the full game;
- the owner's rulings, V-g2 to V-g34;
- the rulings owed to the lead;
- what the real build would take, in steps for the lead to size, the SVG kept as the fallback;
- the open faults, as seen once or as described, with what the owner's pictures of (f) and (h)
  showed.

Every part was built as a proof of concept, as the owner asked (V-g30). The grander design of
each is in its section's real-build list and gathered below. Three things are left to the real
build and not drawn in the pilot: the night eye (V-g32), her pitch, and the roll's phase served
by the engine (V-g29). Nothing here is merged, and the game's own view is unchanged until a
switch is pressed.

### How to see it

**The pilot's server** is the game's own with one more flag, which serves the ships in sight,
the coast's place, her lights and signals, and the sea (`freesail/ui/pilot_ships.py`, the pilot's
file):

```bash
python -m freesail.ui.pilot_ships --pilot-ships --scenario <a scenario>
```

**Everything at once:**
`?view=webgl&light=1&ships=1&coast=1&orbit=1&flash=1&smoke=1&cloth=1&aback=1&shadow=1&sea=1`

**Each part has its switch, and its key on the page.** Today's view is the default; the key g
turns the WebGL view on and off, and each key below turns its part on and off with it on.

| Switch | Key | What it draws | Its section |
|---|---|---|---|
| `?view=webgl` | g | The ship's view drawn by WebGL2. The SVG stays behind it, for its caption, and as the fallback where the browser gives no WebGL2 | The measures |
| `&light=1` | u | The sun by her clock and place, the cloth and the hull shaded by it, the sky and the sea by its height. By night, her lanterns as the game serves them, and the night signals made | The first experiment; (g) |
| `&lanterns=none`, `stern`, `top` or `nets` | y, in turn | Her lanterns set over the served ones | The first experiment; (g) |
| `&sun=AZIMUTH,ALTITUDE` | | A fixed sun for a pose, in degrees true | The first experiment |
| `&shadow=1` | h | The sun's shadows: her faces, sails, masts and spars on one another, on the smoke and on the orbit's sea | (d); V-g22 |
| `&orbit=1`, or `&orbit=world` | O (shift and o); w | A free eye about her: drag to turn and tilt it, the wheel to come nearer, a double-click for her lee side. w holds its bearing to the world as she turns under it | The orbit; the orbit held to the world |
| `&ships=1` | e | The ships in sight as themselves, at their true places, from their own ship files: their sails, heel, flags, lights, guns run out, flashes and smoke | (e); V-g17; V-g24 |
| `&scene=1` | k | The second experiment's stand-ins at the lookout's bearing and estimate, when e is off | The second experiment |
| `&coast=1` | c | The coast off Cartagena with its real heights, at its true place, hazed | The third experiment; V-g17 |
| `&flash=1` | f | The guns' flashes as lights on her, the sea and the smoke | (a) |
| `&smoke=1` | s | The guns' smoke as particles, drifting in the wind | (b) |
| `&cloth=1` | b | The flags as cloth in the apparent wind, on the game's clock | (c); the game's clock |
| `&aback=1` | a | A sail aback held by her masts, its leeches bellied beside them | Sails aback; V-g22 |
| `&sea=1` | v | The seaway: the served sea's waves, she and the ships in sight rolling and heaving on them, her rounds on the roll the order names | (h); V-g29 |
| `&picture=pilot` (`&pss=N`, `&pshadow=PX`) | | The model's picture drawn by the WebGL with all of the pilot's things | (f) |
| `&facing=DEGREES` | [ and ], \ | The view's bearing from her bow, a point at a time; \ for her lee side again | |

The night signals (g) are drawn with the light, the flashes or the smoke on. The orbit's sea
draws the waves; the fixed view draws her roll alone, its sea a band.

### The poses

The scenarios are kept in scratch and never committed. The coordinating session takes the
pictures. Each part's own poses are in its section; these show them together:
1. **The seaway off Cartagena, by day:** experiment (h)'s pose. The wind is raised to sixteen
   knots from the north, and a long swell from the south-west crosses it. The frigate heads east
   under plain sail, the French brig-sloop a cable and a half on her beam, the merchant brig a
   mile off, the hills behind.
   - With everything on, the orbit low on her starboard beam: her roll, the waves crossing, the
     coast's hills hazed, her flags as cloth, the shadows of her sails.
2. **Her broadside on the down roll:** (h)'s broadside pose, `&flash=1&smoke=1&facing=270`, at
   quarters with her guns run out, a mark on her larboard beam. "Fire as they bear", then "fire
   on the down roll": her rounds go off as she rolls toward the mark.
3. **By night:** experiment (g)'s pose, off Cartagena at 21:50 with her top lights hoisted and
   the British brig-sloop and merchant brig in sight. Her signals to reef the topsails (its
   lanterns and its rocket's burst, now 4 s, V-g31), "enemy in sight" (its guns and rocket) and
   "negative" (its two false fires), and the brig-sloop's own signal, a strange sail in sight.
4. **The model's picture:** `&picture=pilot`, `ship_view` from her lee beam and from 135°, in
   pose 1 (her roll drawn) and in (f)'s broadside by night.
5. **Today's view, for the comparison:** the key g on any of them.
6. **The ship between (the owner's second picture of (f)):** (f)'s day off Cartagena from 16:30,
   the wind north at eight knots, the frigate heading east at four, the British brig-sloop a
   cable and a half on her starboard beam. From the game's start, the clock held at tick 30,
   `ship_view` from her starboard beam (90); then the clock run on to tick 330 and the same picture
   again. The first shows the brig-sloop between the eye and her, the second shows her (the open
   faults, below).
7. **The caption at the quarters:** the same at tick 330, `ship_view` at 48° and 135°, today's
   picture beside the pilot's.

### What it costs, all together

**How it was measured:** on the live page in pose 1, the clock held, 1,400 by 900. A finished
frame was timed (each frame finished by reading a pixel back), with each part alone and all
together, in the fixed view and in the orbit. Three rounds, interleaved; the median of each
round's fifteen frames, and the rounds' range given. This container's WebGL2 is software
(SwiftShader, on the CPU); no graphics card was measured.

| Part, alone | Fixed view (ms) | Orbit (ms) |
|---|---|---|
| Every switch off | 8 to 12 | 13 to 19 |
| The light | 10 to 11 | 15 to 23 |
| The light and the shadows | 17 to 21 | 25 to 30 |
| The ships in sight | 11 to 14 | 15 to 20 |
| The coast | 14 to 23 | 18 to 24 |
| The cloth | 9 to 17 | 14 to 16 |
| The sails held | 8 to 15 | 13 to 14 |
| The seaway | 8 to 15 (her roll alone) | 49 to 50 (the waves) |
| The flashes and the smoke, none alive | 8 to 15 | 14 to 20 |
| **All together** | **29 to 30** | **70 to 73** |

**What the parts cost beyond this table,** as measured in their sections:
- **The guns' rounds:** a broadside's flashes and smoke. The smoke is most of it: (b) measured
  the puffs' placing at 0.4 ms for 480 to 2.9 ms for 4,080, and (g) a false fire's smoke let go
  every 2 s at +17 ms.
- **By night:** (g)'s full hoist (9 lanterns, 13 flashes, 19 smoke rounds) took the orbit from
  20 to 24 ms to 52 to 56 ms.
- **A new snapshot:** each ship's mesh is made anew when what is served of her changes; the
  sections give each.
- **The waves:** about 3.5 ms a wave in software. The orbit's waves are most of its cost
  all together.
- **On a graphics card** these pixels run in parallel and would cost far less. Every frame in
  this table is the CPU's.

**On the owner's card** (an RTX 4090 through ANGLE on Direct3D11, a pixel ratio of 1), from the
coordinating session's pictures of 6 December:
- **The model's picture** took 25 to 140 ms at ×2, from the request to the picture made. This
  container's software card took 650 to 950 ms for the same.
- **No live frame was timed on it.** The owner played the seaway at 8cdae52 with every switch on,
  and named no slowness (V-g34).

### What each part showed

Each part's cost is a finished frame here, alone, in the fixed view and in the orbit (the table
above). On the owner's card only the model's picture was timed.

| Part | What it showed | Its cost here (ms) | The owner |
|---|---|---|---|
| The conversion (`view=webgl`) | Today's ship drawn by WebGL2 from the same skeleton: the sails layered right at every angle, the painter's faults the checker found gone, a turn of the view at a seventh of the SVG's cost | 8 to 12; 13 to 19 | V-g2: "a plain upgrade" |
| The light (`light`, `lanterns`) | The sun by her clock and place, the sky and the sea by its height, her lanterns lit by night | 10 to 11; 15 to 23 | V-g6: "a very good baseline" |
| The stand-ins (`scene`) | Other ships at the lookout's bearing and estimate | in the ships' row | V-g8 |
| The coast (`coast`) | The coast off Cartagena with its real heights, at its true place, hazed | 14 to 23; 18 to 24 | V-g8, V-g11 |
| The orbit (`orbit`, w) | A free eye about her, the sea to the horizon, held to the world by w | the orbit's column | V-g12: passed |
| (a) The flashes | The guns' flashes as lights on her, the sea and the smoke | 8 to 15; 14 to 20, none alive | V-g13, V-g14: approved |
| (b) The smoke | The smoke as particles in the wind, lit from inside by the flashes | its placing, 0.4 for 480 puffs to 2.9 for 4,080 | V-g14: approved |
| (c) The cloth | The flags as cloth in the apparent wind, on the game's clock | 9 to 17; 14 to 16 | V-g18: approved |
| (d) The shadows | Her faces, sails, masts and spars shadowing one another, the spars at true widths | 17 to 21; 25 to 30, with the light | V-g22, V-g23 |
| The sails held (`aback`) | A square sail aback pressed against its mast, its leeches bellied beside it | 8 to 15; 13 to 14 | V-g19, V-g22 |
| (e) The ships as themselves | The ships in sight from their own ship files, at their true places | 11 to 14; 15 to 20 | V-g15 to V-g17, V-g25 |
| (f) The model's picture | The model captains' picture at the pilot's standard, deterministic, within its budget | 650 to 950 a picture; 25 to 140 on the owner's card | V-g20, V-g28, V-g32, V-g33 |
| (g) Her lights and the night signals | Her lanterns from the game, and the night book's signals drawn, hers and the ships in sight's | the full hoist took the orbit from 20 to 24 to 52 to 56 | V-g21, V-g31: approved |
| (h) The seaway | The served sea's waves, her roll and heave, the ships in sight riding them, her rounds on the roll the order names | 8 to 15, her roll alone; 49 to 50, the waves | V-g27, V-g29, V-g34: approved |
| **All together** | | **29 to 30; 70 to 73** | V-g34: "very very good" |

### The model's picture: the owner's condition for the full game

The owner's condition for bringing the WebGL into the full game is that the model's ship view
stands at the pilot's standard. Experiment (f) and (h) show where it stands:
- **What it draws:** `&picture=pilot` draws the ship's picture by the WebGL, with all of the
  pilot's things on whatever the page's own switches. That is the light by the hour, her
  lanterns and the night signals, the coast and the ships in sight at their true places, the
  flashes and the smoke, the cloth settled from rest, the sails held, the shadows, and her roll
  and the ships in sight's at its tick.
- **The tool is unchanged:** its request and its post are today's.
- **Deterministic:** the same state gives the same picture. The same page twice, a fresh page,
  and a plain page against one with every switch on, all gave the same bytes, by day, by night
  and in the seaway. The one limit is rounds already fired: a fresh page does not know them,
  because the snapshot serves each gun's count and not its tick.
- **Within its budget** (V-g28): 1.5 s proposed against the tool's 5 s wait. The worst
  measured was 1.1 s, a broadside by night on a fresh page; the seaway's first picture took
  0.7 to 0.95 s. On the owner's card a picture took 25 to 140 ms.
- **The picture tests' floors** pass by day and at dusk. By night, the frame is honestly dark.
  - The spread is held by the caption and her lanterns.
  - The night test of the picture's record is still the lead's to rule.
  - The night eye is ruled into the real build (V-g32).
- **The tool's arguments,** proposed and not built: a facing, a height, a zoom, the coast and
  the ships shown, and the light a choice as the key u is, the true hour the default (V-g33).

### The owner's rulings, V-g2 to V-g34

Each is a row of the package's decisions (Part F), given here by its gist; the owner's own words
are quoted where they are short.
- **V-g2:** the first frame seen live, "a plain upgrade"; full integration the lead's.
- **V-g3:** a further pilot of experiments on its own branch, nothing merged until the lead
  approves.
- **V-g4:** a small real coast with its heights sourced for the pilot; the final pilot combining
  the light, the second ship and the coast, for the owner and the lead. This is that pilot.
- **V-g5:** her lanterns in the light experiment.
- **V-g6:** the light kept as the pilot's baseline, "a very good baseline"; the stern's flicker
  to be mended; asked for the flashes, the smoke, the cloth, and the light pushed further.
- **V-g7:** a free orbiting camera.
- **V-g8:** the scene off Cartagena: "very very intrigued, as it looks quite evocative
  initially".
- **V-g9:** WebGPU "Only if WebGL falls short".
- **V-g10:** a play off Cartagena, a note: "just enjoying having the view". The scratch
  scenario's merchant brig, given a cruiser's errand, fired on the frigate; the game's accepting
  that without remark is noted for the lead.
- **V-g11:** the verdict for the lead: "Overall, a great pilot, and very strong for convincing me
  to bring it in to the full game, as it adds a lot right away to the feel." Consistent coastline
  heights are the hardest part, after the chart's coast is brought up to spec.
- **V-g12:** the orbit passed. In orbit, an option to hold the eye's bearing to the world: the
  key w.
- **V-g13 and V-g14:** the flashes approved, "a solid broadside ripple in the dark"; then the
  flashes and the smoke together: "I am quite pleased with the test, and I don't see any
  immediate problem with it."
- **V-g15 and V-g16:** other ships drawn as themselves, in the pilot. The engine change, and the
  parity rule on what the captains may read, wait for the lead. Inside about a mile, once made
  out, a ship is drawn where she is.
- **V-g17:** the owner's reading of "never her position", for the lead: the view may draw what is
  in sight, ships and land, where it truly lies from her; her own position is never given.
- **V-g18:** the cloth approved, to step by the game's clock and stand still while it is held,
  and the same looked for in every moving thing. Done.
- **V-g19:** a square sail aback pressed back against its mast, tried in the pilot; today's view
  after the lead.
- **V-g20:** the owner's condition for the full game: the model captains' ship view kept to the
  same standard. Experiment (f).
- **V-g21:** her lanterns from her served lights, and the night book's signals drawn, in the
  pilot. Experiment (g).
- **V-g22:** her masts and spars to cast and take the sun's shadow; the backed tint dropped under
  the press in the pilot, kept in today's view until the lead rules.
- **V-g23:** the pilot's spar widths stand for the pilot; afterwards each ship's spars get their
  own diameters, sourced spar by spar.
- **V-g24 and V-g24a:** her ensign at the peak not drawn once in the owner's preview. No cause
  was found and it was not seen again, so it was set aside, not mended; the check stays.
- **V-g25:** for the lead: the 3D view's chief gain for a player is judging range, relative place
  and motion, on the simulation already built.
- **V-g26:** for the lead: navigation by the land in sight; charts with the period's errors made
  playable when the land is seen truly; tests of how the model captains handle it; a ruling for
  the captains who read no images.
- **V-g27:** the seaway, experiment (h): the drawn sea from the game's own, nothing under the
  physics changed.
- **V-g28:** the model's picture is drawn on request, so it may spend more time than the live
  view, within a budget the pilot proposes, deterministic for the same state.
- **V-g29:** the guns on the down roll as drawn, in the pilot; for the real build, the engine to
  keep the roll's phase and the gun captain to wait for the roll the order names.
- **V-g30:** each remaining experiment a proof of concept: "no need to rush larger changes for
  the pilot, a proof of concept is still enough, even if planned grander in design."
- **V-g31:** (g) approved; the rocket's stars to burn longer and fall farther. Done.
- **V-g32:** the night eye in the real build, in the live view and the model's picture alike; the
  pilot and the picture tests' floor left as they are; their night test for the lead.
- **V-g33:** the model's picture takes a `light` choice as the player's key u does; the true hour
  the default.
- **V-g34:** (h) approved, the last of the experiments: "Really good, I wish I more detail to
  say, but everything is striking me in how well it's working. Further rumination and testing
  will surely show problems, but for now, very very good."

### The rulings owed to the lead

1. **The WebGL view into the full game, and when** (V-g2, V-g11, V-g20): the steps below, the
   default switched, and the SVG kept as the fallback.
2. **What the view may show, before the ships in sight and the coast:** the parity rule (V-g15)
   and "never her position" as the owner reads it (V-g16, V-g17).
3. **The night:** the night test of the picture's record, and the night eye's design (V-g32).
   Her ensign stays flying by night (the owner's pictures of (f)): the game serves it at every
   hour, and the view draws what is served. Whether she strikes her colours at sunset, or shows
   them by night for a ship in sight, is the engine's.
4. **The engine's part:** her lights served in the snapshot (V-g21); each round's moment and each
   gun's last fired tick; the roll's phase and the gun captain's wait (V-g29); a signal's guns
   fired; the ships in sight's motion served.
5. **Today's view:** a square sail aback pressed on its mast, and the backed tint (V-g19, V-g22).
6. **The spars' sources** (V-g23), with the owner.
7. **The coast:** the source's licence and its notice; Teide above int16's 3,276.7 m (metres on
   land, or a clip); the coast drawn true against her reckoning (V-g17).
8. **The captains who read no images,** and the period's charts (V-g26). A merchant brig set up
   as a King's cruiser, accepted without remark (V-g10).
9. **The model's picture's frame** (the open faults, below): a signal alive drawn whole, and a
   ship between the eye and her.

### For the real build, in steps for the lead to size

1. **The WebGL view made whole,** as the measures' section set out:
   - the dashes;
   - the words under the pointer, by the pass of figure numbers the pilot already draws;
   - a lost context handled;
   - each figure's vertices kept, and strokes drawn instanced;
   - the hull laid from her stations, not from her strips' outlines;
   - the checker a committed test of the WebGL view, and its pictures as tests;
   - the default switched when the owner and the lead rule.
   - **The SVG kept as the fallback.** Today's painter stays and keeps its tests. It draws the
     view wherever a browser gives no WebGL2 or loses its context, and the model's picture falls
     back to today's picture. Where the WebGL draws, the SVG stays behind it for its caption,
     as in the pilot.
   - The caption fitted to the picture's width (the open faults, below), in today's view first.
2. **The light and the night:**
   - the sun worked as the page works it, or served; the scenario's latitude on the plane served
     with it;
   - her lights served in the game's snapshot, beside her flags (the pilot serves them on its
     own route);
   - the night eye, the moon and the starlight from the almanac (V-g32), with the twilight's
     light by the sun's depth down to 18° below, where the pilot's ends at 7° (the open faults);
   - each light's own colour on the faces;
   - the night book in full: the 1799 book's figures of lights, the places each book gives its
     lights, and the lanterns hoisted in the time the game gives a hoist;
   - the engine to fire a signal's guns, a rocket's true height, the fog signals kept and served.
3. **The shadows:** the smoke and the other ships casting, and the far and the near drawn in two
   depth passes (WebGL2 has no reversed depth).
4. **The guns' rounds:**
   - each round stamped with its own moment in the engine, and each gun's last fired tick served,
     so the picture draws a broadside from the state alone;
   - the smoke's puffs placed on the graphics card and left in the world's frame as she turns;
   - a false fire's smoke as one stream.
5. **The cloth:** collisions with its staff and rigging, its weight down the true vertical as she
   heels, and its steps in a worker or on the card.
6. **The sails held:** moved into the projection's belly for both views. The two placements that
   meet the pressed cloth at a topsail's foot need looking at, and the tops, crosstrees and caps
   would hold the cloth too once drawn.
7. **The spars' own diameters** (V-g23): each ship's spars given their own diameters, sourced
   spar by spar, as a field the ship files and the generator carry. It needs:
   - a source for each spar of each ship (a table of masts and yards for her rate and year, or
     her own draught), and the owner's word on which sources stand;
   - a field in the ship file's spar entries (a diameter at the partners or the slings, and at
     the head or the arms where it tapers), read by the loader and carried in the graph;
   - the generator to write it, and every generated file regenerated byte for byte;
   - the viewer to read it where given and the pilot's rule where not (masts: their run over 72;
     other spars: their length over 96), with a test that each ship file's spars carry it;
   - the shadows' widths and the rods' radii then taken from it.
8. **The ships in sight,** with two rulings first (experiment (e)):
   - **The parity rule:** the captains given what the view shows (their true range and bearing,
     her sail plan and heel, her guns run out), or the parity test given a declared list of what
     the view alone shows, and why.
   - **"Never her position"** (package 36, as the owner reads it in V-g17): the coast served
     already placed in her frame, never an offset from a point whose latitude the page holds;
     what is in sight served only as far as it is in sight; and a test that no payload the view
     receives gives her place by a sum. (h)'s served run from where the game began is such a
     thing too: the real build's seaway lives in the engine (step 11), and the run is not
     served.
   - Then: a far ship's visible state kept with her far body, the snapshot's helpers made public
     or the ships served from `queries` itself, a level of detail with the distance, and the
     ships in sight served through the game's own snapshot.
9. **The coast:** consistent heights along the whole chart (below), and its ruling on her
   reckoning against the truth.
10. **The model's picture** (f):
    - the picture's own record of what it drew returned with the tool's words;
    - the tool's arguments as proposed, with the light a choice (V-g33);
    - the night test of the record, the lead's to rule;
    - **its frame:** everything drawn that is still alive inside it. A signal's rocket at its true
      height and its stars' fall are taken into the view box in one step when it is let go, and
      held until the last star is out, as the boat list rescales for a boat (B-7). The caption
      gets a band of its own above the drawing, never under it;
    - **a ship between the eye and her:** the eye brought in short of that ship, or the ship drawn
      and named in the caption as between, the owner's choice (the open faults);
    - a page always open to paint: the lead's design (one painter, the player's page) stands,
      and a hidden browser kept by the server for the models' stations is the grander step.
11. **The seaway** (h, V-g29):
    - **The engine keeps the roll's phase:** a seaway state, each wave's phase from the seed,
      carried by the clock and her run, her roll and pitch as driven oscillators. It serves her
      roll, its rate and its phase, so the log's "rolling heavily" and the drawn roll are one
      motion on any page. Physics, the lead's to rule.
    - **The gun captain waits for the roll the order names,** up to half a roll period, the
      order's true cost against its steadier aim; and the round's moment within its tick
      served. Combat, the lead's to rule.
    - **The sea:** an FFT ocean or a baked tile of heights and normals for a constant cost a
      pixel; Gerstner's sharper crests; the fixed view drawing the near water, so her heave and
      waterline are drawn in every view.
    - **Her pitch** as a second axis through the shaders, the bounds and the shadows.
    - **The bow spray** as particles, **her wake** from her track, **a foam line** at the hull.
    - **The ships in sight's motion** served as hers is, and her boat in tow by its own table.
12. **The orbit:** touch (a pinch, a drag with two fingers), and her hull and rig kept out of the
    eye's way when it comes close.
13. **Later, WebGPU's compute,** where WebGL2 strains: the smoke's sort, the cloth's steps and
    collisions, many lights, the FFT sea, and draws made on the card. The browser here has
    WebGPU but no adapter, so nothing was tried.

### Consistent coastline heights across the whole chart

The owner names this the hardest part, once the chart's coast is brought up to spec. What it would
take, measured against the chart as committed:

1. **The source.** The pilot's own, Copernicus GLO-30, for every coast the game charts.
   - The chart's coast files run 34,832 km of line in 24 regions, from the Channel to Sicily and
     out to the Azores and the Canaries. They touch 200 of the model's one-degree tiles.
   - The two tiles off Cartagena were 27.7 MB and 5.0 MB as downloaded, so the 200 would be
     between 1 and 6 GB. The build would fetch them once, and they would never be committed, as
     with the chart's other sources.
2. **The licence and its notice.** The same licence as the piece's.
   - The chart's build already writes each source's licence, attribution, address, retrieval
     date and checksum into the chart's manifest, and the attribution block the game shows in its
     about text. The model's notice would join them.
   - Its liability sentence must go into the licence the chart's data go out under, with the
     same terms on anyone they are passed to.
3. **Where the heights go, and the size.** The chart's tiles already hold the land, as height
   above their datum. The level-2 tiles, at 3" (the pilot's own step), carry GEBCO's smooth fill
   under the land, in whole decimetres (int16).
   - The model's heights would be written into those same cells: no new tiles. The 307 MB of
     level-2 tiles would grow only as rough land compresses worse than the smooth fill. That is
     to be measured on one region first.
   - int16 decimetres stop at 3,276.7 m. Teide, on Tenerife, is 3,715 m. Metres on land, or a
     clip, is a ruling.
   - Land seen from the sea beyond a level-2 tile, out to the served visibility, would take its
     heights from the level-1 tiles (30", in metres).
4. **The chart's shore against the model's.** The mask stays the chart's, as in the pilot: a cell
   is land where the chart says so.
   - Off Cartagena the two differed on 496 cells of 16,393 (3%). 205 the chart calls sea are
     cliffs in the model, up to 79 m, so the headland is drawn cut. 291 the chart calls land are
     at the model's sea level, and are drawn as a low fringe.
   - Across the chart this is a measure per region. Its worst places are where the chart's coast
     most needs bringing up to spec. A cliff the chart cuts off is mended in the chart, not in the
     heights.
5. **The datum.** The model's heights are above the EGM2008 geoid, near mean sea level. The
   level-2 tiles' datum is lowest astronomical tide. The build already raises GEBCO's land by the
   mean level above that datum, and the same raise would serve.
6. **A build step,** in the chart's build after its merge:
   - for each level-2 and level-3 tile, each land cell takes the mean of the model's one-second
     samples over it, raised to the datum and written over the fill (level 3, at half a second,
     is finer than the model: interpolated there);
   - the manifest gains the source, and the build's report the shore's measure, region by
     region;
   - it runs where the downloads are present, as the chart's other sources do.
7. **Its tests:**
   - every land cell above the datum, and every sea cell below it, as the mask says;
   - the chart's own height points against the model's highest within a set distance. The fort
     of Galeras (200 m) agrees: 208 m, 470 m from its point. The Cabeço de Roldán's point (500 m)
     stands on its shore, and its summit (483 m) is 1.06 km north;
   - the shore's disagreement under a bound set region by region;
   - no height clipped unless ruled;
   - the notice in the manifest and in the about text;
   - the tiles byte for byte, as the chart's tests already hold them.
8. **To the page:** the heights about her, served by region as she nears, the level-2 tiles near
   and level 1 beyond. Served in her frame, by step 8 above.

### The open faults

**From the owner's pictures of (f), at 1368120a on the owner's card** (the package's branch,
`docs/playtests/2026-12-06-webgl-pilot-model-pictures-and-seaway/`):

1. **The first picture "drawn twice too large" was a ship between the eye and her.** Found and
   reproduced; it is not a size.
   - **The cause:** the picture's eye stands 400 m from her middle on the facing asked
     (`SCENE_EYE_M`), in perspective. At the game's start the brig-sloop lies a cable and a half
     on her starboard beam, so from the starboard beam the brig is between the eye and her, about
     a third as far from the eye. She is drawn over the frigate, larger. In the owner's picture
     2, the frigate's stern, mizen and ensign still show at its left.
   - **Reproduced** here in a scratch scenario like the owner's, from the start, the clock held:
     at tick 30 the brig is served 7 m ahead and 278 m to starboard, 123 m from the eye, and she
     fills the picture. At tick 330 she is 669 m astern, and the same picture shows the frigate.
     The owner's reloads did not bring it back because the game had run on.
   - **Not mended:** what the picture does with a ship between is a choice for the real build
     (step 10). The caption is laid under the drawing, so the near ship covered it too.
2. **The caption runs off at the quarter facings, and it is the trunk's own.** The trunk's plain
   picture at 3465f79 does the same, to the pixel, and so does the viewer's branch:

   | Facing | The caption's end (px, the picture 960 wide) | The type (px) |
   |---|---|---|
   | 48° (starboard, 48° from the bow) | 1,041 | 25 |
   | 90° (the starboard beam) | 775 | 21 |
   | 135° (starboard, 135° from the bow) | 1,060 | 25 |

   - **The cause,** in `client/shipview.js`: the caption's type is 3.5% of the view box's
     height, while its words grow with the facing. At a quarter the box is bound by its height,
     so the type is largest where the words are longest.
   - **Not mended in the pilot,** as the order said. The mend is the viewer's, in
     `client/shipview.js`: the caption's type also bounded by the box's width, measured on the
     drawn words, or the words set in two lines. For the coordinating session to order; it moves
     the pictures, and their pins are to be checked.
3. **The rocket's burst at the picture's top edge.** The pilot's rocket rises only 6 m above her
   highest masthead (`ROCKET_ABOVE_M`), far below a true signal rocket, so that its burst falls
   in the view's margin above her trucks. Its stars then fall across the caption. The real build
   frames a signal still alive whole (step 10): the box taken out in one step to its true height,
   and held until the last star is out. At a true height she is smaller in the frame for those
   seconds. The other way is to keep her scale, and name a burst above the frame in the caption.
   That is the owner's choice.
4. **The dusk at 19:51 drawn as dark as the night at 21:56:** true of the pilot, not of the sky.
   - **The pilot's light** goes from full day at 3° above the horizon to full night at 7° below,
     "past civil twilight's end; no moon".
   - **On 14 June 1805 off Cartagena** (37° 31.8′ N), by the game's clock and the pilot's own sun:

     | The game's clock | The sun | The pilot's share of the day's light |
     |---|---|---|
     | 19:22 | sets | 0.67 |
     | 19:51 | 5.7° below | 0.05 |
     | 19:53 | 6° below: civil twilight ends | 0.03 |
     | 20:00 | 7° below | 0: the pilot's full night |
     | 20:32 | 12° below: nautical twilight ends | 0 |
     | 21:16 | 18° below: astronomical night | 0 |
     | 21:56 | 22.6° below | 0 |

   - **At 19:51 the sky is still light.** A seaman sees the horizon, her hull and her sails
     plainly at the end of civil twilight, and the sky's light falls on until 18° below. The
     pilot gives that moment 5% of the day's light, so the dusk is drawn too dark. 21:56 is full
     night, drawn right.
   - **Not mended:** V-g32 left the pilot's look as it is and ruled the night eye into the real
     build. The twilight's fall belongs with it (step 2).
5. **Her ensign stays flying by night.** The game serves it at every hour, and the pilot draws
   what is served. On the lead's list.
6. **The console's caption** says "(to leeward)" for any facing while the live view is at its own
   default (`facingWords` in `client/app.js` asks the live view's state, not the facing asked).
   The trunk does the same. The tool sends its own words, so a model's picture is right. For the
   coordinating session.

**Seen once and set aside:** her ensign at the peak not drawn (V-g24, V-g24a). The check stays
on the pilot's branch, for where the fault shows.

**As described in the sections,** and left for the real build:
- her pitch, not drawn (h);
- the fixed view's sea a band, and her heave drawn in the orbit alone (h);
- her drawn roll a phase the page makes, not the engine's (h, V-g29);
- rounds already fired unknown to a fresh page's picture (f);
- the two placements that meet the pressed cloth at a topsail's foot (the sails held).

### My pick

**Bring the WebGL view in as the ship's view, by the real build's steps above, the SVG kept as
its fallback.** It is the owner's and the lead's to rule.
- **It removes the painter's faults** the checker found, and draws what no painter's order can.
- **It turns the view at a seventh of the SVG's cost.** On that it carries the light, the ships
  and the coast that the owner found "adds a lot right away to the feel".
- **The model's picture stands at its standard** by day, deterministic and within its budget.
  By night it waits on the night eye and the night test (V-g32). Its frame, and its caption at
  the quarters, are the open faults' items 1 to 3.
- **Its price:**
  - a second drawing of the skeleton to keep in step;
  - the parity and "never her position" rulings that seeing the truth brings;
  - the engine work that makes the drawn world and the game's one by construction: the rounds'
    moments, the roll's phase, the signal guns.
- **The order I would take it in:**
  1. step 1, the renderer made whole and its tests, with the light (step 2's first half) and the
     shadows;
  2. then the rulings of step 8;
  3. then the ships in sight, the coast and the seaway, each with its engine part.

### The tests

All on this tree, 8cdae52: the pilot's code as at bbd7208, its last.
- **The fast tier, whole:** 10,343 passed, 8 skipped and 1 xfailed, in 88 minutes on three
  workers. The skips and the xfail are the suite's own, as on the base. No test failed.
- **The slow subset,** with `--slow`: `tests/test_pictures.py`, `test_view_geometry.py`,
  `test_view_action.py`, `test_boat_drawing.py`, `test_boat_towed.py`, `test_harbour.py`,
  `test_server.py`, `test_flags.py`, `test_flag_drawings.py`, `test_browser_probe.py`,
  `test_map_view.py` and `test_practice.py`: 1,804 passed, none skipped. No test failed.
- **(h)'s own,** on the same code: the fixed view, the sea's switch off, the same 60 views as
  before it, lit and by night.
- **ruff** is clean, and no Python line is over 100.
- **The checks of the owner's pictures** ran on scratch servers beside the fast tier, at a low
  priority: the first picture on the pilot's server, and the caption on the trunk's and the
  viewer's own. Their scenario is scratch and never committed.

## 2026-12-06: V-g36, the seaway's jumps mended at their causes, at cc370f4

The coordinating session's order (Part F, V-g36, at 2e8cc9b1 on the package's branch). The owner
played a local build of package 90 at f4427812 with this pilot at 47d80807 laid on: a bilander out
of Torbay, started from the harbour, the season's weather, the business on and the sea kept.
- At 1x, "the movement of the waves and roll of the ship appear choppy in a way that they did
  not in the initial pilot".
- At 10x, "there is still a noticeable intermittent jump".

The order named two faults and a third, smaller, and asked for each to be mended at its cause,
for the same causes to be looked for elsewhere, and for a test at their level. All three are
mended here, on the pilot's branch alone, and `tools/pilot_sea_check.py` is the test. The
measures below are old (47d8080) beside new, at 1x and 10x, over a game aged to tick 10,600.

### What changed

**1. Each game has its own drawn sea, and nothing is counted from where it began (fault 1).**
- **The cause:** `pilot_ships.ships_routes` took where the game began once, at the server's start.
  A server started the harbour's way has no game then, so every harbour game had no origin. The
  page then set her run to nought at each asking, and the water snapped back by her way each
  second. A server started with a scenario kept that game's origin for every later harbour game.
- **The mend:** there is no origin. The sea is carried from asking to asking (2), and the
  carry belongs to its game. The routes make it anew, with the far ships' copies, whenever the
  driver's world is another (a harbour game, or a save taken up).
- **Measured at the routes:** a driver started with no scenario, then the harbour's games in
  turn (the bilander, then `data/scenarios/canaries.yaml`).
  - **Old:** `run_m` was null in every game.
  - **Old, the driver started with the bilander:** the Canaries game was served a run of 2,418 km
    south and 901 km west of Torbay.
  - **New:** each game's first asking starts its own sea, with its sums at nought.
- **The same cause elsewhere:**
  - **`FarCopies`, keyed by vessel id, file and fit, was also kept across games.** It is set
    anew at each asking from the far body's word, so I found no wrong drawing from it. But it
    held the last game's copies, and anything on them that the setting does not touch. It is
    now made anew for each game.
  - **Nothing else in the routes outlives a game.**
  - **The page keeps nothing across games:** it reloads itself on the driver's restart message
    when the harbour takes up a new game.

**2. The waves are carried, never counted from the game's start (fault 2).**
- **The cause:** each wave's phase was a closed form of the game's clock and her run from the
  start, by the train's period and bearing at the asking. The engine moves the wind sea once a
  game minute (here its bearing by about 0.3°, its period by about 0.01 s). Each move re-phased
  every wave by its change times the whole game's time and run, so the error grew as the game
  aged.
- **The mend:** the server carries each train (`SeaCarry`, `train_carried`):
  - **Its height, period and bearing,** eased toward the served over SEA_EASE_S, 20 game
    seconds (judgement);
  - **three sums:** its peak frequency over the game's time, and its square along her way over
    the ground, both along the train's bearing and across it.
  - **Each wave's phase at her middle** follows from the three sums. Its height, length and
    bearing follow from the train's as eased.
  - **Her heavier roll, her heave and her roll period,** which her drawn motion is scaled to,
    are eased by the same rule.
- **The page carries each train between askings by the server's own rule** (`ShipGL.trainsAt`,
  `stateAt`, `motionServedAt`):
  - the heights, periods, bearings and the frequency's sum in closed form;
  - her run's two sums over the same five points of Gauss and Legendre (judgement).
- **So each asking takes up exactly where the page had come to.** Over 600 askings at 1x and 180
  at 10x, the page's carry and the server's next asking differ by nought in every value, to the
  last digit.
- **Her roll's response is taken from the waves as carried, every frame**, not as at the asking.
- **The crossing rule moves to the server:** a swell within five points of the wind sea is the
  same water, and the greater of the two is drawn alone. The handover is therefore eased too.
  - At tick 10,800 of the measured game, the swell grew past the wind sea.
  - With the phases carried but the heights held between askings, this was the largest jump
    left: 2.75° at 10x, in ten-second steps.
  - A train easing away is kept until under 2 mm, not dropped at 2 cm.
- **The same cause elsewhere:** I read the pilot's other moving parts for anything drawn as a
  closed form of the time since a start, by a rate served now.
  - **The cloth** is stepped on, a step at a time. The night signals, the flashes and the guns'
    recoil run from their own tick, by fixed constants.
  - **Her roll and heave, and the other ships' riding in her seaway,** are drawn from the waves
    as carried.
  - **The smoke is the one of the kind, and a small one.** Each puff is placed by the apparent
    wind as now, times its age. A move of the wind therefore moves every puff alive by the move
    times its age, which is at most 30 seconds, not the game's.
    - **Measured** over 2,400 ticks of each of the two scenarios here, the apparent wind moved
      between 10x's snapshots by 0.06 m/s (median), 0.18 at most. A puff ten seconds old so
      moves about half a metre, against its own breadth of some seven.
    - **Not mended:** the mend would carry each round's drift, summed from its firing. It is
      written here for the real build's list.

**3. The page's clock eases its rate and is never clamped (the third).**
- **The cause:** `P.clockAt` stops at the next snapshot's tick and waits for it, so a late
  snapshot froze the clock for some frames.
- **The mend:** the pilot's own clock (`gameNow` in `client/app.js`).
  - **Its rate is the snapshots' own,** measured between their arrivals, each new pair weighed in
    by three tenths (judgement). A server that cannot keep up runs slower than its compression:
    at 10x the scratch server below ran its ten ticks in about 1.04 real seconds.
  - **It runs CLOCK_LAG_S,** a tenth of a real second, behind the newest snapshot's clock carried
    on at that rate.
  - **It gains on that clock, or falls back toward it,** by its error over one real second, at
    between half and one and a half times the compression, never backward.
  - **It steps only to an error beyond three snapshots' ticks or two real seconds** (a new game,
    or the clock moved on by hand).
  - **Held,** it runs on to the held tick and stops there.
  - **The lag is a judgement:** a snapshot up to that late is in hand before its time is drawn,
    so a round stamped with its tick is drawn from its start.
- **One clock draws all the pilot's moving parts:** her flashes and smoke, the cloth, the night
  signals, the sea and her guns' recoil.
  - The action's frame now runs on to a round that is in hand before its time.
  - The model's picture gives its own clock, as before.
- **Today's view keeps `clockAt` and its clamp.** It is in `client/projection.js`, which this
  branch may not edit further, and the default view's rounds are drawn as before. The same mend
  in the real build is a ruling for the lead.

### Measured, old beside new

**The game:** a scratch bilander out of Torbay, as the owner's (seed 7, 12 June 1805, the
season's weather, the sea kept, the business on, under way south-south-east at 3 knots). It was
ticked to 10,600 and asked as the page asks, once a snapshot:
- each tick at 1x, from 10,600 to 11,200;
- each tenth tick at 10x, from 10,600 to 12,400.

The sea was moderate: the wind sea 0.73 m and the swell 0.66 to 0.73 m from about the same
bearing, the swell overtaking it at 10,800. The engine moved the wind sea ten times in the 1x
window and thirty in the 10x. Each jump is the drawn value by the new asking's seaway less that
by the one before, both at the new asking's tick, by each tree's own `client/shipgl.js`.

**Her drawn roll's jump at each asking, in degrees** (median, 95%, most; her served heavier roll
7.4° and 7.1°):

| | 1x, 600 askings | 10x, 180 askings |
|---|---|---|
| Old, the harbour's start (no origin) | 0.57, 1.62, 2.56 | 2.83, 7.80, 11.84 |
| Old, a server started with the game | 0.004, 0.017, 10.94 | 0.03, 4.49, 10.92 |
| New | 0.000, 0.003, 0.014 | 0.004, 0.023, 0.057 |

- **Old, the harbour's start:** over a third of the askings at 1x jumped by more than half a
  degree. The owner's 3.05, -4.74, 2.30, 1.78 and -2.77 at 1x, tick 5,250, are of this kind.
- **Old, a server started with the game:** the jumps fell at the sea's moves, up to 10.9°.
- **New:** none over a tenth of a degree. What is left is her served heading and speed, which
  move her response at each snapshot.

**The water's jump at each asking,** at points fixed 100 and 300 m north and east of her middle,
as a share of the sea's height there (most of the four points; 95% in brackets):

| | 1x | 10x |
|---|---|---|
| Old, the harbour's start | 44% (18%) | 125% (74%) |
| Old, a server started with the game | 104% (0.2%) | 109% (42%) |
| New | 0.1% (0%) | 0.2% (0%) |

**The page's clock and her roll, in the page.** A scratch server from each tree, started the
harbour's way, and the same bilander's game taken up from the harbour on its page
(`?view=webgl&orbit=1&sea=1`, headless Chromium at 60 frames a second). The game was held, aged
to tick 10,600 by the driver's tick, then run a minute at 1x and a minute at 10x. The page
recorded each frame's clock and her drawn roll, each snapshot's arrival with the clock drawn
then, and at each new seaway the jump in her drawn roll (both seaways at the clock drawn).

| | Frames it stood still | Its rate over the compression (5%, median, 95%) | Against each snapshot as it came, game s (most, median) | Her drawn roll's jump at a new seaway, degrees (median, 95%, most) |
|---|---|---|---|---|
| Old, 1x | 0 of 3,599 | 0.97, 1.00, 1.02 | +0.023, +0.007 | 0.009, 1.57, 2.09 |
| New, 1x | 0 of 3,600 | 0.97, 0.99, 1.01 | -0.066, -0.077 | 0.000, 0.006, 0.007 |
| Old, 10x | 94 of 3,594, up to 49 ms | 0.56, 1.00, 1.02 | +0.144, +0.090 | 0.27, 6.07, 9.59 |
| New, 10x | 0 of 3,600 | 0.94, 0.96, 0.98 | -0.533, -0.736 | 0.002, 0.015, 0.056 |

- **Old, 10x:** the snapshots came 1,043 ms apart (median), not 1,000. The old clock ran at the
  compression, reached the next snapshot's tick first and stood there until it came: 94 frames
  in the minute, up to three together. Each snapshot came to a clock at its tick or just past it
  (by 0.09 game seconds, median), so a round stamped with that tick was never in hand before its
  time.
- **New:** the clock never stood, ran at the server's own pace (0.96 of 10x here), and was behind
  every snapshot as it came: by about 0.07 game seconds at 1x, and 0.5 to 0.7 at 10x. A round
  stamped with the newest snapshot's tick is in hand before its time, and drawn from its start.
- **Her roll in the page:** at 10x, a jump of up to 9.6° old and 0.06° new. The old 1x jumps are
  the harbour game's missing origin (1).

**V-g29's measure, on the page's clock and the carried sea.** (h)'s broadside in a seaway, from
its scratch scenario, at 10x: 15 game minutes of "fire as they bear", then 15 of "fire on the
down roll". The share of her rounds drawn within a tenth of a roll period of a down roll:

| | With the order | Without it |
|---|---|---|
| Old (47d8080) | 97% (155 of 159) | 41% (69 of 167) |
| New | 99% (158 of 160) | 39% (65 of 166) |

Every round was drawn, old and new. Her served heavier roll was 3.96° in both, against 8.58°
when (h) was measured on an earlier base, so these are beside each other and not beside (h)'s.

### The test at their level: `tools/pilot_sea_check.py`

On the pilot's branch only, beside `pilot_flags_check.py`. It runs in about half a minute and
exits 1 on a fault.
1. **Each game its own sea:** a driver started with no scenario, the pilot's routes on it, and
   three harbour games taken up in turn. Each game's first asking must start its own carry,
   and its second must have carried it on.
2. **The page and the server agree:** the game aged to `--age` and asked as the page asks, at 1x
   and 10x. The page's own `shipgl.js`, run in node (`tools/pilot_sea_check.js`), carries each
   asking on to the next. Every train's values, and her motion's, must be the server's within
   1e-9.
3. **What is drawn does not jump:** the water at the four fixed points must move by no more than
   1% of its height at a new asking. Her roll's jump is printed.

On this tree it gives:
- **1x:** a difference of nought, her roll's jump at most 0.014°, and the water's 0.14% of its
  0.70 m.
- **10x:** nought, at most 0.057°, and 0.16% of 0.71 m.

The old code cannot be put through it, since it has no carry; its figures above are from the same
askings, measured by its own `shipgl.js`.

### What is not the same as before

**The drawn sea at a tick is now this game's carry on this server, not a function of the tick
alone.**
- **On one server:** every page and the model's picture draw the same sea at the same tick. A
  second asking at the same tick carries nothing on.
- **On a second server playing the same game, asked at other moments:** the waves have the same
  heights, lengths and bearings to within the ease, but other phases.
- **For the real build:** the engine would carry the phases itself, once a tick, and every server
  would agree. This joins the roll's phase served by the engine (V-g29) in its list.

### The tests

On this tree, the code as committed at cc370f4, with four workers:
- **The slow subset, with `--slow`:** the same twelve files as at 8cdae52
  (`tests/test_pictures.py`, `test_view_geometry.py`, `test_view_action.py`,
  `test_boat_drawing.py`, `test_boat_towed.py`, `test_harbour.py`, `test_server.py`,
  `test_flags.py`, `test_flag_drawings.py`, `test_browser_probe.py`, `test_map_view.py` and
  `test_practice.py`). 1,804 passed and none skipped, in 9 m 25 s, as at 8cdae52.
- **The fast files that read the client or the tools:** `tests/test_downloads.py`,
  `test_ship_loader.py`, `test_agents.py`, `test_agent_api.py` and `test_director.py`. 234
  passed and 1 xfailed, the suite's own.
- **No test failed.** The whole fast tier was not run again: the change is the pilot's server
  file, two of its client files and two new tools.
- **`tools/pilot_sea_check.py`** exits 0, in 36 s, with the figures above.
- **Lint:** ruff is clean, `node --check` passes on the three scripts, and no Python line is over
  100. No client file names a web address or a CDN.
- **Today's view:** the new clock is called only where the pilot's view is on, so today's view
  draws by `clockAt` as before; the picture tests above draw it.

No test was added, skipped, xfailed or loosened. The new check is a tool beside the pilot's
others, not a test in the suite.

### Files touched

- `freesail/ui/pilot_ships.py`: `SeaCarry`, `train_carried` and the crossing rule; the routes'
  state per game; no origin.
- `client/shipgl.js`: the seaway's waves, response and motion as carried (`wavesOf`,
  `trainsAt`, `motionServedAt`, `stateAt`, `motionAt`, `seawayAt`, `ridingAt`, `nextRoll`).
- `client/app.js`: the page's clock (`gameNow`), and the pilot's flashes, smoke and action
  frame on it.
- `tools/pilot_sea_check.py` and `tools/pilot_sea_check.js`: new.
- This note.

Nothing under `freesail/physics/`, and nothing in `client/projection.js`.

### Poses, for the coordinating session

1. **The owner's own:** the owner's bilander from the harbour, the sea kept, aged past an hour,
   at 1x, then at 10x. The water and her roll should run on through each second's asking and
   each minute's move of the sea.
2. **A harbour game after another, on one server:** the second game's water is its own from
   its first second.
3. **A broadside with "fire on the down roll" at 10x** (V-g29's pose): each flash is drawn
   whole at her down roll, on the same clock as the cloth and the sea.

## 2026-12-06: V-g37, the method for the coast's heights, ports first, at 9f72fa7

The coordinating session's order (Part F, V-g37, at 74a5448c on the package's branch). The
owner's words: "I'd like you to have the viewer session organize the methodology that was used
for constructing Cartagena's coastline, for future expansions of the coastline by the chart
session and sub-sessions. The focus should be on ports, as always, with the coastline most
detailed there, and the precise detail less important farther from marked locations."

### The file

- **`docs/design/Method-Coastline-Heights.md`,** a file of its own, at 9f72fa7. It touches
  nothing else.
- **For the coordinating session to carry** onto the package's branch alone, docs only, for the
  chart session and the lead. This branch stays unmerged.

### What it holds

1. **What was done for Cartagena,** step by step: the source and its two tiles and how they were
   fetched; the licence and its notice; the chart's mask and line kept as the shore; the 3" step,
   the mean of nine, the datum; the file and its size; how the view draws it; the checks.
2. **The method for a new region, ports first:**
   - three tiers by distance from the marked places, each with its step, its checks and its bounds;
   - what to check at a port: the height points, the shore, the leading marks and transits, the
     landfall mark, the views, the modern works, the step at the patch's edge;
   - the order of work, with the game's 127 ports by region as its spine.
3. **How it fits the chart's build:** the presentation's section as ten steps, from the fetch to
   the page.
4. **How it divides among sub-sessions:** the chart session's own hash first, then a sub-session's
   brief, what it produces, checks and sends back.
5. **The rulings owed:** the notice; Teide and int16; the coast true or by her reckoning; the
   tiers; judged heights replaced; the modern works.

### Measured for it, beyond what was written before

No new downloads: the two tiles already in scratch, the bucket's readme saved at the fetch, and
the chart as committed.
1. **The seven height points in Cartagena's box,** each against the model within 100 m, 300 m and
   1 km.
   - Only Galeras's height is from a source (Smyth 1854, p. 431), and it agrees: 208 m.
   - The other six are the chart's judgement or memory. The Podadera's 50 m reads 91 m within
     100 m, and Navidad's point stands at the water.
2. **The chart's level-2 tiles already clip** at int16's 3,276.7 m: 374 cells under Teide and 114
   under Mulhacén. Etna's tile reaches 3,263.1 m in GEBCO's fill. So Teide is not alone in the
   ruling.
3. **The game's 127 ports placed:** 112 lie in a level-3 harbour patch and 14 do not.
4. **The scenarios' ports by use:** of 48 that name ports, Falmouth and Plymouth are in 32 each and
   Brest in 29. So the western Channel comes first.
5. **The model's tiles are 2400 columns wide from 50° N** (the bucket's readme). The Channel reads
   both widths, where the Cartagena reader assumed 3600.

### Judgement

Every choice that is not a measure or a source is marked in the file. The tiers' radii and steps
are proposals for the owner and the lead:
- the port's harbour patch, and at least 3 miles about its points, at 1";
- 1 mile about each mark and along each transit, at 3";
- the rest of level 2 at 3", and level 1 at 30" beyond.

### The bounds kept

- No code and no new download. The subagent's scratch scripts were read for the steps; none is
  committed.
- The owner's books are cited by page from the chart's own features file, never their text.

### The tests

On this tree with the file: `tests/test_downloads.py`, which checks the files the game ships by
their folders, 20 passed. No other test reads `docs/design/`. No test was added, skipped, xfailed
or loosened.

### Next

The owner says this closes the week's work. I stop here and wait for the coordinating session's
message.

## 2026-12-10: V-g39, step 1's plan at 324faf4, and the steps with nudges 166 and 167

### The file

`docs/design/Plan-Package135-Step1.md`, at 324faf4: 69 lines and 813 words. It is one page,
plain and numbered, with no code, and its commit touches nothing else. It holds:
- the scope by file;
- the tests: the depth checker committed, the pictures as tests, the SVG's tests untouched;
- what step 1 must not move;
- the rules' fingerprint shown equal.

It settles the two points:
- **The sun** is worked in the page from the reckoning, and nothing is served. If the owner
  wants the true sun, the engine serves it in step 2, in her frame and rounded, under the
  payload test.
- **The payload test in step 1** covers what the view receives: the socket's hello and
  snapshots, and `/api/ship`. What it would find today is listed there. On the plane,
  `ship.x` and `ship.y` are her true run; that is the lead's to rule.

### Facts checked for it, at the trunk's 6040f374

1. **The fingerprint.** `core.world.fingerprint_of` reads only `freesail/**/*.py` and `data/`,
   less the chart's tiles. So a hash in `client/`, `tests/` and `docs/` leaves it equal.
2. **The page's files.** `/client` is mounted as static files, so a new file there needs no
   server change.
3. **The hull's stations.** The graph serves them already (stage 0H), so the hull laid from her
   stations is the page's work alone.
4. **What the view reads:**
   - the socket's hello (the drawing, the snapshot, the log, the marks) and its snapshots;
   - `/api/ship`.

   `/api/chart` is the chart pane's.
5. **The reckoning block** is None on the plane. At the observer's view it is the truth, by
   design.
6. **The lookout's sightings** carry a true bearing and a distance by the eye's estimate. The
   error is drawn once for each sighting episode, about a fifth out either way, as
   `world/lookout.py`'s head note says.
7. **The pilot's own change to `client/projection.js`** is three lines, at bd4996f: a field
   that the SVG's `project` never reads.
8. **The trunk's browser tests** are `tests/test_pictures.py`, `tests/test_browser_probe.py`,
   `tests/test_harbour.py` and `tests/test_known_truths.py`. numpy is already a dependency.

### The steps, with nudges 166 and 167

This amends the list "For the real build, in steps" above. It was read at 9d5deca0 and
8b19cfbd.

1. **Step 1** is as the plan has it. None of nudge 166's work is in it.
2. **Step 2, the light and the night,** also takes the sky from the simulation:
   - the clouds from the weather the game already holds, their cover and kind as the log says
     them;
   - rain, haze, fog and a squall coming, drawn as they are said;
   - the stars and the moon from the almanac if it can be done, with the night eye;
   - a mark's light by night, with her lights.
3. **Step 9, the coast,** becomes how the view draws the land, the dangers and the marks, and
   how they are served from her own position. It is proved on the pilot's piece off Cartagena,
   with a second small piece if a step needs another kind of coast. Its parts:
   - **The dangers first,** with a fair first set of models: a rock awash, a rock above water,
     a reef or ledge breaking, a bank that dries, and a wreck if the chart has one. Water breaks
     on them where the game has it so.
   - **The marks as stand-ins,** each of its kind at its true place and height, to be refined
     later: a lighthouse, a tower, a beacon, a church or castle the directions name, a buoy.
   - **The land's heights built for what can be seen from the water.** Inland ground is
     simplified. The step's plan says how "seen from the water" is decided (a line of sight
     from the sea within the served visibility is the plain test) and what that saves.
   - **The format owed to the chart session:** what a tile or piece must hold for the view to
     draw it. It goes in the report as soon as the step fixes it.
4. **Not package 135's:** the heights of the world's coasts, port by port and region by region,
   with the dangers' and the marks' data. They are the chart session's, by the method of the
   coast's heights (V-g37), when the owner sets it going. Step 9's old line, "consistent heights
   along the whole chart", is read that way now.

### Next

I stop here and wait for the coordinating session's message.

## 2026-12-10: the steps with nudges 168 and 169 folded in

This amends the steps in V-g39's note above, as the lead's nudge 168 (trunk fe12de9e) and nudge
169 (trunk dfdfbdc8) have them. Nudge 169 follows the owner's V-g40: the sun is drawn truly.
The step-1 plan, `docs/design/Plan-Package135-Step1.md` at 324faf4, is not rewritten. Its items
7 and 8 are read as below. Step 1 still waits for the tartane, whose hash is not yet in the
trunk at dfdfbdc8.

### Step 1, as the plan has it, with these words

1. **`client/projection.js`:** the pilot's three lines are allowed, one computation that both
   views read. The condition: the SVG's tests untouched and passing, its pinned pictures
   unmoved.
2. **The sun is a stand-in.** The light works the sun in the page from her reckoning, and it is
   named a stand-in in the code and in the report. Nothing is served, and the rules'
   fingerprint stays equal.
3. **The payload test, by the rule as now written.** It fails on a stated place: her latitude
   or longitude, her true run from the start, a thing's latitude and longitude, or an offset
   from a point whose place the page holds. It passes what is seen from her. The plan's sum
   check (item 7) is struck with the words it rested on. Declared in it, each with its reason:
   - **the reckoning:** what her master makes of it, not her place;
   - **the plane:** exempt, since it has no globe. The test asserts the ground of that: a world
     on the plane carries no reckoning. If one ever does, the test fails and the lead rules
     again. `shipgl.js` reads neither `ship.x` nor `ship.y`;
   - **the observer's view:** its reckoning block is the truth by design, with no hull
     followed;
   - **the player's pencil marks in the socket's hello:** places the player clicked on the
     chart, never the truth's (`ui/server.py`'s note on the marks).
4. **What I checked of the lookout's items** in the snapshot, at dfdfbdc8, corrects the plan's
   item 7. No item carries a latitude or longitude, and the true metres are taken out. A mark's
   bearing is served to the nearest point, 11.25°, and a sail's to a tenth of a degree. The
   distance served is the eye's estimate.
5. **The chart's own route,** `/api/chart`, states the charted places as a printed chart does.
   It is the chart pane's, not the view's, so the test does not walk it. Whether it should is
   the lead's to say.
6. **No committed test pins the bytes of a WebGL picture.** The tests pin what two systems both
   meet:
   - the depth checker's fault area under its measured bound;
   - a floor of spread;
   - the words under a set pixel;
   - the picture's own record of what it drew.

   The model's PNG, hashed on the base and on the hash, is a showing in the report only.
7. **The step's report** gives a finished frame's time on the suite's software card, for the
   fixed view and with the light and the shadows. It also names each of the pilot's switches
   that the step makes real.

### Step 2, the light and the night

Beside what V-g39's note adds to it:
- **The engine serves the true sun, moon and stars** as seen from her true place, in her frame.
  Each is given by bearing and altitude to a tenth of a degree, and the stars come from the
  almanac at her true place to the same tenth. The sun's stand-in goes.
- **The payload test passes them as seen from her.** It fails on anything that would state
  where she is.

### Next

I stop here and wait for the coordinating session's message.

## 2026-12-10: the seats' step planned at 5edfa2c, and the owner's notes placed in the steps

The lead's nudge 170 (trunk 07220321) brings one step of package 135 forward, to follow step
1: each seat's picture and chart of its own ship (the owner's note 18). It also places my share
of the owner's thirty-five notes. The owner's answers on notes 12, 2 and 31 (Part F, V-g41 to
V-g43, at 8534fd86 on the package's branch) are folded in below.

### The file

`docs/design/Plan-Package135-Seats.md`, at 5edfa2c: 75 lines and 830 words, one page, plain and
numbered, with no code. Its commit touches nothing else. It proposes a painter kept by the
server: a headless browser of its own that paints each station from its own hull's snapshot and
drawing. No page ever paints for a station.

### Found in reading for it, at the trunk's 07220321

1. **The page paints from its own state.** Every station's picture comes from the page's
   snapshot, its drawing and its zoom: those of the hull it follows. Nothing in the request
   says whose picture it is.
2. **The chart picture draws the player's pencil.** `client/map.js:1278` draws the marks in
   `_render`, for the page and the picture alike. The note on the marks in
   `freesail/ui/server.py` says a model's door does not see them. So today even a station
   aboard the player's own ship is shown the player's pencil.
3. **The asking hull is known where the picture is asked.** A station's tools read `world.own`
   as its own hull (`World.as_hull`, a stack for each thread). Built that way for two hulls
   promoted in the squadron, each hull's own snapshot took 1.6 to 2.0 ms and her drawing 7.5
   to 20 ms, each with her own reckoning.
4. **A held picture is fetched by its id with the seating's key alone**
   (`agents/remote.py`, `Desk.picture`). Nothing checks that the station asked for it.
5. **A page cannot paint for another hull.** It would have to be sent that hull's snapshot and
   drawing, which rule 5 forbids. So the painter is the server's own.
6. **The tests that stand for a page painting:**
   - `tests/messages_api.py`'s `page`, which two tests of `tests/test_api_door.py` use;
   - `tests/test_mcp_server.py`'s pictures test;
   - `tests/test_pictures.py`, with the real browser.

   The plan moves each one, declared.

### Measured for it

On a scratch tree at 07220321, with the convoy at seed 7, in headless Chromium on four cores in
software, by the page's own `FreeSailApp.picture`, eight times each, the PNG included:

| Picture | Drawn, median (most) | With the PNG out, median (most) |
|---|---|---|
| Chart, harbour span | 3.2 ms (4.5) | 15.8 ms (19.0) |
| Chart, coast span | 2.9 ms (3.4) | 12.7 ms (15.3) |
| Chart, passage span | 5.8 ms (9.3) | 18.8 ms (30.1) |
| Chart, whole | 8.2 ms (15.1) | 21.5 ms (29.4) |
| Ship's view from 90° | 29.8 ms (47.8) | 41.6 ms (58.4) |
| Ship's view from 0° | 31.4 ms (73.5) | 43.6 ms (86.1) |
| Ship's view from 225° | 31.1 ms (59.0) | 44.4 ms (72.3) |

- **The browser's start:** 0.13 s, warm.
- **The page ready:** 0.18 s.
- **The browser's memory:** 369 MB proportional set size with the whole page loaded.
- **The chart's region:** 3.9 MB in 0.23 to 0.28 s over the server's route.
- **A snapshot and the ship's drawing:** 3.5 to 6.1 ms and 4.9 to 7.4 ms over the routes.

### The owner's notes, placed in the steps

1. **Step 1:**
   - note 3 (the words under the pointer), as planned;
   - note 29: `client/instruments.js` greys the work in hand while below and asleep, then
     writes the whole list over it in the same frame. It is mended with its test, the first
     hash of mine that touches `client/`.
2. **The seats' step** follows step 1 (the plan at 5edfa2c).
3. **A hash of today's view,** proposed. Step 1 promises every pinned picture unmoved (nudge
   168, 2), so the mends that move pins go in a hash of their own. My pick is the viewer's
   branch, as package 90's next viewer hash; the other place is the head of package 135,
   before step 1. It would hold:
   - **note 12 (V-g41):** `projection.js`'s `portOpen` counts a gun off its carriage as open.
     A dismounted gun's port is to be shut once the guns are secured. The game holds no port
     lid's damage (`combat/ports.py` and `combat/guns.py` shut a lid for the sea and for a gun
     housed, and nothing shoots one away), so no lid is drawn shot away until the engine serves
     one. The pins move only for a ship with a gun dismounted,
     declared old beside new. The WebGL reads the same skeleton's ports.
   - **note 2 (V-g42), traced first:** the mizen topgallant staysail with the wind right aft,
     on every ship that sets one, then the band toward the quarter. If the cause is the served
     side of the sheet, and not the viewer's, I say so then.
   - **`harbour.js:119`** (it starts before the list loads), and today's `clockAt` clamp. Nudge
     165 kept that clamp in today's view. If it is now eased as the WebGL's clock is, that is
     the lead's word to confirm.
4. **Step 2, the light and the night:** note 4's sleep overlay, a dark starry fade while the
   player sleeps. Its drawing is one fade over the view, to be measured there; its work is the
   gate on what is shown asleep. The chart's half waits on package 99.
5. **Step 4, the guns' rounds:** note 9, the enemy's smoke left in the world's frame, not
   rising and falling with her own roll.
6. **Step 5, the cloth:** note 31 (V-g43). The cloth is drawn only, never a shape the sail
   physics does not have. It is costed there; nothing now.
7. **Step 10, the model's picture,** after the seats' step: notes 5, 6 and 8.
   - **Note 6** (focused on a mark, from the deck at head height, a glass's zoom) joins the
     arguments proposed there.
   - **Note 5** (a picture primed for a moment to come) wants a line of design: the stand-by's
     event list takes the picture at the event's tick and gives it at the next sample.
   - **Note 8** (an action camera) wants its cost in a station's context. A chart is 1,080,000
     pixels and a ship's view 691,200, so a picture every few seconds for a minute is tens of
     pictures in one conversation, with the clock held at 1x while it runs.
8. **Step 12, the orbit:** note 7's camera on the quarterdeck, with a fixed pan and the glass
   at two powers on the wheel.
9. **After package 134 has joined:** note 34's anchors, cables, mooring and kedging. The boats
   go with the boat list.

### Next

I stop here and wait for the coordinating session's message.

## 2026-12-10: the seats' step with nudge 171 folded in

The lead's nudge 171 (trunk df0cc981) lets the seats' plan at 5edfa2c stand, with six words. It
is not rewritten; the step carries the words below when it comes, after step 1 has joined.
Nothing is built.

### The six words, as the step will carry them

1. **Playwright joins the `agents` extra in this step's one hash.**
   - The download's pinned lock files (`tools/bundle/locks/`, resolved from the base, server
     and agents; the Windows lock pins 62 libraries at df0cc981) are regenerated by their own
     tool (`tools/bundle.py lock`). A generated file is regenerated, never edited.
   - Playwright's licence goes in with its hashes.
   - A download carries no browser. The painter takes the machine's Chrome or Edge, and with
     neither, its words say so.
   - **Declared:** a download on a machine with neither browser gives its stations words where
     today the player's open page painted for them. The download's page says what a station's
     pictures need.
2. **The browser starts at the first picture asked,** never at the game's start. **It is let go
   after five minutes of real time with none asked**, my proposal. A station that asks in its
   turns keeps it warm. A start costs 0.13 s warm here, and the chart's 3.9 MB once more. The
   report gives its memory held (369 MB with the whole page, measured for the plan) and let go.
   A test holds that a game with no station seated never starts it.
3. **Nothing is painted under the world's lock** (V-g39). The state is taken under it and the
   painting done outside it. That moves the plan's item 7, where the tool waited holding the
   lock.
   - Today the picture tool runs inside the door's hold of the lock. So the tool takes the
     hull's state and returns, and the door paints after letting the lock go, before it sends
     the result (`agents/remote.py`, with the picture's book completed then).
   - A test: a second station's order is taken while a picture is being painted.
4. **The painter's page reaches nothing outside the machine.** It is served by the game, over
   its own loopback, and loads nothing else. A test records every request the page makes; any
   to another host fails it. Under the console, the server of `--agents-port` serves it.
5. **The pencil:** the player's marks are never in a station's chart.
   - **A station has no marks of its own.** The only marks are the player's
     (`World.chart_marks`, laid by the page's pencil), and no tool of a station lays one.
   - **The chart tool's own words change with it.** At df0cc981, `agents/tools.py`'s `chart`
     says it draws "the player's pencil" and is "drawn by the game's open browser page", with
     no span meaning "the view the page shows".
   - **The director's chart, for the lead to rule.** Its words (`at_director`) call it "the
     player's chart as the game's open browser page draws it, for your planning", with the
     pencil. The director is aboard no hull. My proposal: the painter draws it from the
     player's ship (`world.players`), not the followed hull. Whether the director keeps the
     pencil is the lead's word; it is the only seat whose words promise it.
6. **In the step's report:** a table of each seat, before and after:
   - the player's page;
   - a station aboard the followed hull;
   - a station aboard another hull;
   - a hull that cannot be drawn;
   - no browser.

   The director's row joins it. The moved fixtures are each passed as strong by a reader who
   did not move them.

### Next

I stop here and wait for the coordinating session's message.
