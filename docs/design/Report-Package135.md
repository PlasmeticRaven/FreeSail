# Package 135, step 1b: a sail held by her masts, the key, and the page's notices (report)

The pilot's builder, 11 December 2026, for the lead. The brief is the lead's nudge 191 (b) and
(d), with nudge 193's gathered list for step 1b and the owner's word of V-g45 (as the pilot was,
wherever possible). Nudge 210 brings it to the trunk as it now stands, step 1 having joined it at
53260950. Step 1's report follows this one in the same file, unchanged.

## 0. The hash and the gate

- **The hash:** 5d5794fa on `pkg-135-step1b`, the trunk at 35387758 merged into 1b's 54731515 as a
  merge commit (nudge 210). The trunk since step 1's report changed documents only, and the merge
  met nothing.
  - **1b itself:** the branch was made from step 1's hash 0a384ff6 and fast-forwarded to step 1's
    report (8baf3b1e), so that this report extends that file. 54731515 is one commit on that.
  - **This report** is the commit after 5d5794fa, and nothing else.
- **`core.world.fingerprint_of`:** cb40e7e5f208a654 on the trunk at 35387758 and on the hash
  (and on 1b's first base, the trunk at b37b133a). Equal.
- **`git diff --stat 35387758 5d5794fa`** names only `client/`, `tests/` and `docs/`, the same
  eight files as 1b's own commit (`8baf3b1e..54731515`):

  ```
  client/app.js               |  53 +++--
  client/index.html           |   1 +
  client/shipgl.js            | 474 ++++++++++++++++++++++++++++++++++++++++++--
  client/style.css            |   2 +
  docs/dev/TuningNotes.md     | 128 ++++++++++++
  tests/test_ship_gl.py       | 327 ++++++++++++++++++++++++++++--
  tests/test_ship_gl_depth.py |  40 +++-
  tests/test_view_payload.py  |   7 +-
  8 files changed, 978 insertions(+), 54 deletions(-)
  ```

  Every file is one step 1 changed. None outside them was needed.
- **Both tiers whole on the hash:** yes, on 5d5794fa with its tree clean, after the merge.
  - **Fast tier** (`python -m pytest -n 4`, in chunks of 13 files): 10,593 tests, 10,592 passed
    and 1 xfailed, none skipped, none failed, every chunk's exit 0, in about 65 minutes. The
    xfail is the base's mark, in `tests/test_agents.py`. The 8 hull tests that step 1's hash
    skipped now run and pass: this clone holds f5be9110.
  - **Slow tier** (`-m slow --slow`, file by file, each of the 85 files with `-n 4`): 794 tests,
    785 passed and 9 xfailed, none skipped, none failed, every file's exit 0, in 2 hours 35
    minutes. The 9 are the base's marks, 8 in `tests/test_known_truths.py` and 1 in
    `tests/test_catalogue.py`, files 1b does not touch. `tests/test_known_truths.py` ran whole in
    34 minutes, its exit code kept this time.
  - **Against step 1's counts** (10,590 and 793), 3 tests more in the fast tier and 1 more in the
    slow. They are 1b's: outside `docs/`, the hash differs from step 1's report only in 1b's
    seven files of `client/` and `tests/`.
  - **No harbour or browser test of the base failed** on the tree with my files.
  - **The push check** (six jobs) ran on 54731515 and passed. The merge's push changed documents
    only against it, so it started none.
- **The owner's word to this session.** The owner wrote here directly while 1b was being built:
  "the pilot viewer you built was basically perfect, and one of if not the best features added
  to the game yet", and encouraged me "to lean on it for your basic implementations". I have
  taken it with V-g45: the pilot's code is the base, and a departure needs a measure.

## 1. The sail held by her masts (nudge 191 (b))

The pilot's press (`opts.aback`) is carried into the view, always on. Its functions are carried
from the pilot's `client/shipgl.js` (409042f) as they stood: `sparStops`, `segmentHit`,
`edgeDistance`, `rim`, and `pressed` with its `across` and `runDown`. Its constants keep their
values (`ABACK_ALONG`, `ABACK_CLEAR`, `ABACK_DRAPE`, `ABACK_PASSES`, `ABACK_SHIFT`, and the spar's
radius, 1/72 of the stick's run). Its sails lay as the pilot's `meshOf` laid them. A sail aback
takes the plain canvas, as the pilot's did with the sails held (V-g22.2).

**The pilot's press is tried first, and kept wherever it holds the cloth.** Where it leaves a
holding mast through the cloth, or the cloth within a mast by more than 5 mm (`ABACK_WITHIN`),
the press is laid again widened. This is the step's one departure from the pilot's code, with
its reason measured (TuningNotes, "Package 135, step 1b"):
- **The hermaphrodite brig's fore mast** rakes before the corners of her fore course, which
  hangs plumb (1.45 m at her course's foot). The pilot measured the cloth's distance from the
  mast along the sail's normal, not square to the mast, and left the course's lower cloth
  0.228 m inside her fore mast. Widened, each point is held square to the mast.
- **A lateen** has its mast crossing the sail from its yard to its clew at the mast's foot. The
  pilot ran one column of the cloth down a mast's place, and that cannot follow a diagonal one:
  the tartane's main mast stood through her main lateen 0.73 and 0.84 m within its edge, her
  mizen mast through her mizen lateen. Widened, the place is run down row by row, and a cell the
  axis still passes through is held at the mast's face.

Beside the pilot's own press, over the depth checker's seven poses and the test's three, the
drawn cloth is the pilot's to the micrometre everywhere but the brig's fore course (0.232 m) and
the tartane's two lateens (1.022 and 0.617 m). A first form widened every sail's press and moved
sails the pilot holds rightly (the frigate hove to: her main topsail by 0.566 m). It was not
kept.

**The test by state:** `test_a_sail_aback_is_held_by_her_masts` in `tests/test_ship_gl.py`, in
the fast tier (6 s for its three poses). For each sail the game has aback, as the view draws it:
- no mast, topmast, bowsprit or jib boom through its cloth farther than its radius from the edge;
- none of the cloth within its own stick's masts' round;
- a square sail resting on its mast.

The poses:
- **The frigate hove to by the game:** plain sail ten minutes, then "heave to" and a minute.
  Her main topsail and main topgallant are aback.
- **A square rig: the hermaphrodite brig in working sail, her yards square**, the wind 60
  degrees on her starboard bow. Her fore course, topsail and topgallant and her main topgallant
  are aback.
- **A lateen rig: the tartane under plain sail, her lateens held to starboard.** Her main lateen,
  main topsail and mizen lateen are aback. The main lateen's yard is on the far side of her
  mast from the wind, the mizen's on the near.

Shown failing on step 1's renderer in all three, and on the pilot's press in the brig's and the
tartane's (the measures are in TuningNotes).

**The depth checker** judged each sail on the Coons patch of its outline. A held sail is no
longer laid there, and step 1's checker on 1b's renderer finds 15.9, 9.7 and 8.2 m² in three
working poses. Mended, as step 1's two mends were (a fault of the checker's, not of the view): a
held sail is judged on the patch and outline the view lays (`ShipGL.pressedOf`, a hook for the
checker). The worst views are step 1's again (0.045 m² at most), and the bounds stand.

## 2. The key g (nudge 191 (d)): bound only where the page was opened with `?view=webgl`

My choice is to keep it, there only. On the plain page g does nothing, so nobody falls into the
view by a keypress until the default is switched. On a page opened with `?view=webgl` it turns
the view off and on. That is the one quick way to set the new view beside the old on the same
moment, which the owner's comparisons with the pilot want. The test: on the plain page g and then
`]` (which draws her anew) leave the SVG drawing her and no canvas; on the switched page g turns
the view off (the SVG drawing her, the caption in it) and on again.

**After it, by the owner's V-g47 and the lead's nudge 206:** g stays a tester's key behind
`?view=webgl` until the default switches. Then the view becomes a visual setting in the
harbour's settings, not a key. The plan's keys page places every key the page binds.

## 3. Nudge 193's list for step 1b, item by item

1. **The payload test by value, with fault 93's mend: named for step 2** (nudge 210). Not in 1b:
   the mend is the server's (`freesail/`), outside 1b's files. It lands with fault 93 in step 2
   (the seats' step), where the payload test's walk is widened to the log and catches a mark's
   true distance and bearing anywhere the page is sent.
2. **The sun's guard bites on value: 1b's, mended.**
   `test_a_true_place_planted_in_the_snapshot_does_not_move_the_sun` (tests/test_ship_gl.py)
   reads the light the page hands the view in three cases:
   - the snapshot as served;
   - the snapshot with a true place planted, on the plane and on the sphere: the light is
     unchanged to the bit;
   - her reckoning moved 20 degrees: the light moves.

   A fault planted in `sunStandIn` fails it. The two-word search stays as a tripwire, and its
   docstring now says the true guard is the server's and names the test by value.
3. **The sail aback: 1b's, mended.** The frigate hove to shows her sails held: a pose of the test
   (section 1), and a pose for the pictures (section 5).
4. **The key g: 1b's, mended:** section 2.
5. **The log notes: 1b's, mended.** A browser's failing is said on the ship panel, in plain words,
   not in the log. A notice under the caption's band (`#ship-notice`, `role="status"`), shown while
   the view is asked for and not drawn:
   - "This browser cannot draw the new view of the ship, so she is drawn as before."
   - "The browser has stopped drawing the new view of the ship for now; she is drawn as before
     until it starts again."

   The log no longer carries "WebGL" (the tests assert it). The notice goes when the context
   comes back or the view is turned off.
6. **Falling back once: 1b's, mended.** With no WebGL2 the view falls back once. The first failure
   marks the page (`none`), and no later draw builds her skeleton for the view, lays her mesh or
   tries the canvas. The test wraps `meshOf` and `render` over three more draws: neither is called.
7. **Note 29 is a change every player sees, with the switch off.** It joined the trunk with
   step 1 (53260950), and is said here again for the record: below and asleep, the instrument panel
   no longer lists the work in hand, and greys those rows with the rest ("not to be had in the
   cabin"). Step 1's report, section 5, has the whole.
8. **The small findings of the page** (measured in TuningNotes):
   - **The word under the pointer at the jib and the fore topmast staysail: named for step 3.** The
     picture is antialiased, four samples a pixel, while the pointer reads the figures' pass at the
     pixel's centre. From 120° the frigate's jib and fore topmast staysail cross each other in depth
     (126 of the 426 pixel pairs where they meet lie within 2 cm), and on that line the picture
     blends the two. The one disagreement in 400 points is of this kind. Not mended: the pass cannot
     be read multisampled. The plan weighs drawing the figures' pass at the picture's samples in its
     step 3.
   - **The tartane's seams and notch: named for step 3.** They are the shadow map's own error where
     her strips meet at an angle: both go with the light off, and a bigger lift of the shadow's
     sample shrinks them. The pilot's renderer draws both the same, given its shadows. I left the
     light as the pilot's. The mend (a lift that grows as her face turns from the sun) belongs to
     the light's step, the plan's step 3, with its picture beside the pilot's.
   - **The driver's warning of a stall (the pixel read): named, its cause left open, looked at
     again in step 3.** It is made by no call of the page's. Instrumented, the page
     reads no pixels when nothing is hovered (`figureAt` reads one pixel on a hover). The warning
     comes once a snapshot, only with the view on, and stops when the canvas is hidden from
     view. Most likely it is the browser reading each new frame of the canvas back to show it,
     in a browser with no graphics card, but that is not proven: the renderer alone on a blank
     page gave none in six frames, so what in the page sets the browser on it is left open. It
     is said here as found, and looked at again with the plan's step 3, whose frame loop draws a
     frame for each thing that moves.
9. **One cheap test of the switch in the fast tier: named for step 2.** Yes, I think it belongs.
   Every player meets the plain page, and the two things to hold there are that the canvas is hidden
   and g is dead. The key test needs the game served, which by the conftest's rule puts it in the
   slow tier. The cheapest place is `tests/test_pictures.py`'s served game, which is already in the
   fast tier: two assertions on the plain page it opens. That file is outside 1b's files, so I have
   not touched it. It is for the lead to rule; the plan puts it in step 2, the seats' step, which
   moves that file.

## 4. Open, and for the plan

- **The tartane's mizen clew** is held at her mast's face by the widened press, 0.276 m from its
  filed place. Her sheet is still drawn to the filed place. Following the held clew with the
  sheet is the WebGL view's own, since today's view keeps its sail and sheet as they are (the
  lead's ruling 5). The plan puts it in its step 5, with the cloth.
- **The plan of the steps** (nudges 191 (a), 192 and 194, and the owner's V-g45) is written:
  `docs/design/Plan-Package135-Steps.md` on `pkg-135-plan`. The owner approved it at 78b3f520
  (Part F V-g46), and it stands at 22717730 with the lead's nudges 205 to 208 and 212: the hull's
  two lights kept to the end, the keys on a page of their own with nudge 208's rulings (the
  harbour's visual settings as step 3b, right after step 3), the pilot's half of each step's
  pictures, and step 7 reading the land's heights that package 147 builds.
  Its section 8 counts the pilot's `client/shipgl.js` against 1b's with
  `tools/pilot_count.py 409042f 54731515` (1b's `client/shipgl.js`, the same at 5d5794fa). Of the
  pilot's 163 units (the 160 functions, shaders
  and lines of constants counted before, the `use strict` directive, `Grow.prototype.push` and
  the export table):
  - 62 as the pilot (60 of the 160);
  - 21 changed: `pressed`, with its one measured departure (section 1), the export table, and the
    19 step 1 rewrote, each to come back as the pilot's text in its step;
  - 80 still to come, each placed in its step;
  - and 26 of the real build's own.

  Its step 3 brings nudge 194's whole panel: the pilot's orbit, whose lens and sea filled the
  panel as the owner played it.
- **The keys hash** (nudge 208), today's view's small hash on `pkg-135-keys`, meets 1b at one
  hunk of `client/app.js`. 1b's branch for g sits right after the chart's letters, which that
  hash takes out. The mend keeps 1b's g and drops the four lines of the letters. Tried on 1b in a
  scratch tree, the keys' five tests and 1b's two tests that press g pass (that hash's report).

## 5. Poses for the pictures

Taken from the game at `?view=webgl`, each beside the pilot's picture of the same state (the
pilot's `&aback=1`):
- **The frigate hove to:** plain sail ten minutes, then "heave to". Her main topsail and
  topgallant aback against her main topmast and topgallant mast, from her lee beam and from
  ahead.
- **The hermaphrodite brig in working sail with her yards square to a wind on her bow:** her fore
  course on her raked fore mast, the case the pilot's press left within the mast.
- **The tartane with both lateens aback:** her main lateen pressed on her mast from its yard to
  its clew, and her mizen.

---

# Package 135, step 1: the ship drawn through WebGL2 behind a switch (report)

The pilot's builder, 10 and 11 December 2026, for the lead. The brief is
`docs/design/Plan-Package135-Step1.md` (on the pilot's branch), as the lead's nudges 165, 168,
169 and 170 amend it. The pilot's branch was read anew, file by file, and is not merged.

## 0. The hash and the gate

- **The hash:** 0a384ff6 on this branch, made from the trunk at b37b133a, one commit standing alone
  on it. This report is the commit after it, and nothing else.
- **`core.world.fingerprint_of`:** cb40e7e5f208a654 on the base (the trunk at b37b133a) and
  cb40e7e5f208a654 on the hash. Equal.
- **`git diff --stat b37b133a 0a384ff6`** names only `client/`, `tests/` and `docs/`:

  ```
  client/app.js                  |  160 +++-
  client/index.html              |    3 +
  client/instruments.js          |    9 +-
  client/projection.js           |    3 +
  client/shipgl.js               | 1592 ++++++++++++++++++++++++++++++++++++++++
  client/style.css               |    6 +
  docs/dev/TuningNotes.md        |  130 ++++
  tests/conftest.py              |    9 +
  tests/test_instrument_panel.py |  114 +++
  tests/test_ship_gl.py          |  564 ++++++++++++++
  tests/test_ship_gl_depth.py    |  697 ++++++++++++++++++
  tests/test_view_payload.py     |  352 +++++++++
  12 files changed, 3635 insertions(+), 4 deletions(-)
  ```

- **Both tiers whole on the hash:** yes, on 0a384ff with its tree clean.
  - **Fast tier** (`python -m pytest -n 4`): 10,581 passed, 8 skipped, 1 xfailed, none failed,
    exit 0, in about 75 minutes. The 8 skipped are the hull tests that read commit f5be9110,
    which this clone does not hold; the base skips the same 8. The xfail is a mark of the base's.
  - **Slow tier** (`-m slow`, 793 tests): 784 passed, 9 xfailed, none skipped, none failed. The
    9 are the base's marks, 8 in `tests/test_known_truths.py` and 1 in
    `tests/test_catalogue.py`, files this step does not touch.
  - **How the slow tier ran.** The container restarted twice while the slow tier ran whole, in
    its 12th minute and its 40th; the cause is not known to me. The third run went file by file,
    each of the 85 files with `-n 4 -m slow`, so that a restart would lose one file only; none
    came. Each file's count of tests matches the collection's. For `tests/test_known_truths.py`
    I lifted, at its 28th minute, the 50 minutes I had allowed a file, thinking it would run past
    them; it ran to its end in 33 minutes, 279 passed and 8 xfailed. Its exit code was lost with
    the limit, so its count is read from its log, which names no failure and no error.
  - **No harbour or browser test of the base failed** on the tree with my files. The new tests
    skip on a machine with no Playwright or no WebGL2 by the base's own guards (as
    `tests/test_harbour.py` and `tests/test_pictures.py` have them); none fired here.
- **Pins moved:** none. No assertion of an existing test changes; the SVG's tests and its pinned
  pictures pass as they stand. The new tests' bounds are measured, each in
  `docs/dev/TuningNotes.md` ("Package 135, step 1").
- **Nothing under `freesail/` or `data/`.** No model or its maker is named in any file or in the
  commit's words.
- **The trunk since the base.** The trunk stands at 3cf4054b now, 35 commits on from b37b133a,
  every one under `docs/design/` or `docs/dev/`. The hash merges onto it with no conflict
  (`git merge-tree`). I have read the owner's standing word of 11 December there; it changes
  nothing in this step, whose bounds stand as briefed.

## 1. What is built

- **`client/shipgl.js`, new.** The pilot's renderer made whole, read anew from the pilot's
  branch file by file: the depth buffer in place of the painter's order; a sail of three or four
  edges as the Coons patch of its curved edges; her side laid as `freesail/ship/form.py` lays it
  (at each height straight from station to station); the strokes and their dashes as the
  stylesheet has them, one instance a segment; a pass that numbers each figure, for the words
  under the pointer and for the tests (`ShipGL.passes`, the hook); her hull's vertices kept on
  the card from one snapshot to the next while her hull's figures are the same objects; a lost
  context let go and taken up again; the sun's light and the shadows of her hull, masts, spars
  and sails on herself.
- **`client/app.js`:** the switch, the fallback, the caption's band, the words under the pointer,
  and the sun's stand-in (2). The SVG view is the default.
- **`client/index.html`:** the canvas, the caption's band and one script tag.
  **`client/style.css`:** the canvas over the SVG and the band.
- **`client/projection.js`:** the pilot's three lines, a sail cut at its mast keeping its whole
  path on its piece (`piece.whole`), which the SVG reads none of. The model's picture, the
  SVG's own, is byte for byte the base's (4).
- **`client/instruments.js`:** note 29 (5).
- **Tests:** `tests/test_ship_gl_depth.py` (the depth checker), `tests/test_ship_gl.py` (the
  pictures and the page), `tests/test_view_payload.py` (the payload, 3) and
  `tests/test_instrument_panel.py` (note 29). `tests/conftest.py`: five names in its lists, by
  its own rule (TuningNotes).

### 1.1 The pilot's switches the step makes real, by name

- **`?view=webgl` and the key g:** the WebGL view over the SVG's, and back. Off by default.
- **`&light=1` and the key u:** the sun's light, now always on in the WebGL view, from the sun's
  stand-in (2). By night the sky's light and the sea's colour are the night's.
- **`&shadow=1` and the key h:** her shadows, now always on with the light by day: her hull's,
  her masts', spars' and sails' on herself. None by night.
- **The pilot's words under the pointer and its passes for the tests,** made the step's
  (`ShipGL.figureAt`, `ShipGL.passes`).

Not made real, and still the pilot's branch's alone: `&orbit=1` (the key O) and `&orbit=world`
(w), `&flash=1` (f), `&sea=1` (v), `&lanterns=` (y), `&scene=1` (k), `&coast=1` (c), `&ships=1`
(e), `&smoke=1` (s), `&aback=1` (a), `&cloth=1` (b) and `&picture=pilot`. In the WebGL view the
guns' flashes and smoke stay the SVG's, drawn under the canvas.

## 2. The sun: a stand-in, named so

The sun for the light is worked in the page (`sunStandIn` in `client/app.js`, `ShipGL.sunAt`),
named a STAND-IN in the code: nothing is served for it. It reads the ship's clock
(`ship_time`), her reckoning's latitude (the snapshot's `reckoning`, her account and never her
truth) and her heading; on the plane, which serves no reckoning, a declared latitude
(`PLANE_LATITUDE_DEG`, 50°, the engine's own default). It never reads `ship.x` or `ship.y`
(asserted, 3). Its errors against the true sun:

- **Her reckoning's error in latitude:** a minute of arc of the sun's altitude at most for each
  mile her account is out north or south.
- **The longitude she has made since the start:** the clock is taken as her own meridian's, and
  the meridian the clock keeps is not served, so the sun's hour angle is out by a degree for
  each degree of longitude made (four minutes of time).
- **The working itself** is `freesail.core.sun`'s (Spencer's series as NOAA gives them), the
  engine's own; the page adds the azimuth, which that module does not need.

The true sun waits for step 2, as nudge 169 has it.

## 3. The payload test: no stated place on the globe

`tests/test_view_payload.py` plays three worlds through the page's own socket and doors and walks
every key of what the view is served: the hello's ship and snapshot, the snapshot a tick sends,
`/api/state` and `/api/ship`.

- **On the sphere** (the encounter), her account is set a mile north-east of her truth at the
  departure (the account, its track, its noon mark and the master's slate together), and ten
  minutes sailed. Each key whose name bears on a place is held to a declared reason (`SPHERE`):
  the account's latitude, longitude, track and doubt; the run since noon by the account's
  speeds; a mark the lookout has in sight by the point it is said by and the eye's estimate; a
  stranger's bearing and the eye's estimate of her distance (a sight she is owed); where aboard
  a person, a boat or a flag is, in words. `ship.x` and `ship.y` are None. No number anywhere is
  within a tenth of a mile of her true latitude or longitude, or within a metre of her true run
  from the start, and no words are her true place.
- **On the plane**, `ship.x` and `ship.y` are her run from the start: exempt, declared. The
  ground is asserted: the plane world carries no reckoning, no latitude or longitude anywhere,
  and no chart (`/api/chart` is refused), so there is no point whose place the page holds.
- **The observer's** reckoning is the view's own place by design (`view: true`), with no doubt
  and no hull followed: declared, and asserted to be so.
- **`/api/ship`** is her parts, their sizes and places in her own frame, and her gear's states:
  no key names the globe, and eleven minutes' sailing on, every leaf but a sail's state, a line's
  haul and a yard's brace is as it was at the start.
- **The view reads no `ship.x`:** neither `client/shipgl.js` nor `client/app.js` reads `ship.x`
  or `ship.y` (their code without comments), and `shipgl.js` reads no snapshot at all.

**It fails where it should.** Two plantings in the engine's files of the working tree, each put back
byte for byte before the commit (`cmp`, and `git status` clean): `ship.x` served on the sphere (the
test fails: her run, -378.4 m, not None), and the lookout's true distance put back into the
lookout's readings, as before package 37j (the test fails on the undeclared
`snapshot.lookout.items[].distance_m`, and the marks' test on the Lizard's).

## 4. A finding for the lead: the log's lookout lines

**The log's lines carry a mark's true distance and bearing, and with the chart's places they give
her true place to within a few metres.** `freesail/world/lookout.py`, `_line_data`, keeps a mark's
true `distance_m` and its bearing to a tenth of a degree in the data of the log's line, "for the
record (the log is the author's and the tests')". The page is sent the log: the hello's `log`
(`Driver.shown_log`), each event message and `/api/log` carry every line's data. `/api/chart` serves
every mark's place. Measured on the encounter after ten minutes, her truth 49.8501° N, 5.2000° W:

| Mark | Its place on the chart | Bearing | `distance_m` | Her place from it |
|---|---|---|---|---|
| The Lizard | 49.9594, -5.2067 | 357.7° | 12,166 | 49.8501, -5.1999 |
| The Beast | 49.9624, -5.1869 | 4.3° | 12,530 | 49.8501, -5.2000 |
| Rill Point | 49.9780, -5.2430 | 347.8° | 14,552 | 49.8501, -5.2000 |
| Cadgwith Cove | 49.9890, -5.1770 | 6.1° | 15,533 | 49.8501, -5.2001 |
| Penzance | 50.1180, -5.5330 | 322.0° | 37,898 | 49.8494, -5.2058 |

It is the leak package 37j took out of the readings (`_data`'s own words: "the true distance and
bearing of every landmark in sight, which with the chart's own places is the true position"),
still in the log's line. By nudge 169's words it is a stated place: an offset from a point whose
place the page holds. No page script reads a line's data but a block's lines and a roll-up's
ticks, and the lines' words give the eye's estimate and the point; but the data are in the
messages all the same, for the browser's own tools or any client of the socket or `/api/log`.

**Not mended here.** The mend lives in the engine (`_line_data`, or the log's way to the page),
outside step 1 (client/ and tests/ only; the fingerprint equal); by the stop rule that file is
not edited. **The payload test does not walk the log:** the plan's section 7 names what the view
reads (the hello's snapshot and `/api/ship`), and the log's lines are not the view's payload.
Walked over the log as well, the test fails on this hash on `log[].data.distance_m` of the
lookout's marks. The lead's ruling is owed: whether the log is held to the same rule, and then
the engine's mend and the walk widened.

## 5. Note 29

`client/instruments.js`: the work in hand (the evolutions) is drawn by its own part
(`renderEvolutions`), and the knowledge's greying last (`renderKnowledge`), so that below and asleep
the panel's rows not to be had where the player's person is are greyed with the rest and none is
listed: "not to be had in the cabin". On deck every evolution is listed. The test
(`tests/test_instrument_panel.py`) runs the panel's script under node with a stand-in page over the
game's own snapshots, on deck and below. The engine still serves the evolutions while the player's
person is below (`queries.py`, package 99's): the page no longer shows them; whether it should serve
them is the engine's matter.

## 6. Where the step differs from the plan

- **Her shadow on the sea is not seen.** The plan has her shadows on herself and the sea. In the
  level orthographic view the sea is seen edge on, so its band is drawn flat, under everything
  and written to no depth, and takes no shadow. A shadow on the sea waits for a view that looks
  down on it (the pilot's orbit, not made real).
- **Her hull is kept from her third snapshot, not her second.** Her hull's vertices are kept while
  the same figures come again (the hull's form is cached by the projection). Her port lids are
  made anew each snapshot (the action's figures), so the second snapshot finds them new; from it
  on they go with the rest, and the hull is kept from the third. The numbers of a kept hull's
  figures are shifted to the skeleton's now in the shaders (`uNumShift`), so a rig whose figures
  change before the hull keeps it.
- **The depth checker's two mends** (TuningNotes): a sail cut at its mast judged on its whole sail's
  surface, and a strip of her side cut as the form cuts it. Each was a fault of V-d's checker, not
  of the view: on the same views V-d's checker found 3.449 m² at the worst (the tartane's), and
  3.108 m² for the 74 from dead astern.
- **The caption wraps** past its least size (9 px) at a window too narrow for it, where the plan
  said fitted to the width.
- **The tiers.** The plan put the pictures "in the slow tier as `tests/test_pictures.py` is";
  that file's two tests are in the fast tier. The poses' pictures are in the slow tier as the
  plan says, the depth checker and the tests that serve a game and the payload's two scenario
  worlds by the conftest's own rule; the dashes, the figures' words, the kept hull, the plane's
  payload and the static check are in the fast tier.
- **The dashes** are measured on the fore topsail drawn alone: among her other sails, from her
  beam, the sails before it cover its outline.

## 7. Measures

- **The model's picture** (`FreeSailApp.picture('ship', …)`, the SVG's, as the model captains
  are given it), the frigate off Falmouth (`tests/test_pictures.py`'s game), held, 960 by 720, on
  the base and on the hash. A showing, not a test:

  | Facing | Base | Hash |
  |---|---|---|
  | Her leeward (90°) | aa176b538e25349c, 127,697 bytes | aa176b538e25349c, 127,697 bytes |
  | 90° | aa176b538e25349c | aa176b538e25349c |
  | 200° | 9ed6a4211eb91c48, 135,224 bytes | 9ed6a4211eb91c48, 135,224 bytes |
  | 315° | e9c64f5e432703ab, 152,989 bytes | e9c64f5e432703ab, 152,989 bytes |

  (The first sixteen hex digits of each PNG's SHA-256.)
- **Frame times** on the suite's software card (SwiftShader), the fixed view and with light and
  shadows: TuningNotes has the table. In short, a turn of the view takes 7.5 to 23.5 ms fixed and
  13.6 to 46.6 ms lit, and a new snapshot 9.2 to 36.6 ms fixed and 23.9 to 77.6 ms lit (medians, the
  tartane to the three-decker and the 74).
- **The depth checker:** on the 118 views, the worst 0.045 m² (the bound 0.1) and the least cover
  0.9944 (the floor 0.99), against the painter's 0.00 to 137.81 m² on the same views.

## 8. Poses for the pictures

The pictures are the coordinating session's. The poses worth looking at, each at `?view=webgl`
or in the depth checker's page (`tests/test_ship_gl_depth.py`, `POSES`):

- The three-decker in light airs from 315°, heeled: the depth buffer against the painter's
  worst (137.8 m² for the painter).
- The tartane with her bouffette from 80°: V-d's figure eight, drawn whole.
- The hermaphrodite brig in light airs from 315°, heeled: the step's worst view (0.045 m², her
  fore lower studding sail by her head).
- Any pose by night (`NIGHT_SUN` in `tests/test_ship_gl.py`): the sun 20° below, no shadows.
- The frigate off Falmouth at a window of 560 px: the caption's band fitted.
- The fore topsail blown out: dashed as the stylesheet has it.

## 9. Carried to the plan of the steps

This step builds none of these. I write each into the plan of the steps the next time it is
written:
- **Fault 86** (the lead's nudge 179): the xebec's bow drawn as her sheet has it.
  - The view closes a head whose top stands under the rail at the stem as a knee, level back to
    the stem. That is right for the tartane's beak and stands above the xebec's rising beak, whose
    `head_m` is filed as the beak's upper edge.
  - When the package draws the ships from their files, her bow is one of the pictures put to the
    owner. The pose: her bow abeam to leeward, unheeled, under plain sail.
  - The measures are in the viewer's report, 2026-12-10, on the viewer's xebec branch (5191ea4).
- **Nudge 184, beside fault 86:** when the view draws the ships from their files, the owner is
  shown three things together:
  - the xebec's bow;
  - the polacre's bow: her bowsprit heeled on deck at the fore mast, steeved 15 degrees, and her
    three head stays to it;
  - the polacre's wale at a carried depth, the owner's to choose from the picture.

  The measures of her bow are in the viewer's report on the viewer's polacre branch.
- **Nudges 173 to 175:** the smoke, for step 4.
- **Nudge 176:** the page "the damage drawn", a document on the pilot's branch.
