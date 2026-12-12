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

---

# Package 135, the keys hash: the chart's letters go as keys (report)

The pilot's builder, 11 December 2026, for the lead. The brief is the lead's nudge 208, item 1,
on the keys page (`docs/design/Plan-Package135-Keys.md`, section 3), with the owner's word of
V-g47 and the lead's nudges 206 and 207, and nudge 210 brings it to the trunk as it now stands.
The keys page and the plan carry nudge 208's rulings on `pkg-135-plan` (section 4). This report
follows step 1's at the end of this file, so that it meets no other step's report at the file's
head (section 3).

## The hash after the page's reader (nudge 219)

The lead's nudge 219: the page's reader passes the hash with findings, and asks three things in
one commit on `pkg-135-keys`, named again.

- **The hash:** the commit that adds this section, on `pkg-135-keys`, one commit on 695a5bcb (the
  report on 65f3d4ab, below). It holds the code, its test and this report together.
- **1. The note's Escape, made true.** The note's button puts the focus in the note's words
  (`#mark-note-text`), and the page's `keydown` leaves a key typed in a field to the field, so
  Escape there did nothing, though the button's title says "(Escape puts it down)". Mended at that
  cause in `client/app.js`: Escape typed in the chart's own fields, the note's words and the
  ring's miles (`#mark-ring-nm`), puts the chart's tool down, as it does outside the boxes. The
  ring's field is in the same case when the player types miles in it, so it is mended with the
  note's. The words typed in the field stay; the list of marks stays open.
  - **Its test:** `test_escape_in_the_charts_own_field_puts_its_tool_down`, for the note (its
    button, then the letters r, l, o, n and m typed as the note's words) and for the ring (the
    list opened, the ring picked, 2 miles typed in its field). Escape puts the tool down, and the
    field keeps its words.
  - **With the mend undone,** both cases fail, and the other five tests pass.
- **2. Each test from its own start.** The browser and the game's server are still started once
  for the module, but each test now opens the page anew (a fixture of its own), and the fixture
  holds the start: no tool in hand, nothing laid, the list shut, the view at her lee side and the
  order box empty. The Escape tests pick their tool by its button from there.
  - **With `MAP_KEYS` put back** (its line and its branch in the `keydown`, as the trunk had
    them), the two cases of the letters' test fail, and the other five pass: the brackets', the
    two of Escape outside the boxes, and the two of Escape in the fields.
- **3. The sentence on g** in section 3 is set right: on this hash g is 1b's, bound only on a
  page opened with `?view=webgl`.
- **`git diff --stat 695a5bcb`** of the code:

  ```
  client/app.js           |  9 +++++++
  tests/test_page_keys.py | 71 ++++++++++++++++++++++++++++++++++++++-----------
  2 files changed, 64 insertions(+), 16 deletions(-)
  ```

  `node --check client/app.js` passes; `ruff` passes on the test file.
- **Run on it** (`python -m pytest -n 4 --slow`): the page's tests run on 65f3d4ab, with
  `tests/test_view_payload.py`. 172 passed, none failed or skipped, in 5 minutes 12 seconds:
  `tests/test_page_keys.py` (7), `test_browser_probe.py` (13), `test_harbour.py` (52),
  `test_server.py` (61), `test_ship_gl.py` (22), `test_ship_gl_depth.py` (7), `test_pictures.py`
  (2), `test_view_payload.py` (6), truth 7-448 and the director's browser test. 1b's test of g
  on the plain page and under the switch is among them, and passes.
- **Their time:** the seven keys tests took 6.7 s together on one worker, the first 1.77 s and
  each other 0.64 to 0.93 s, a page opened for each. Alone in a fresh process, the first test's
  setup took 9.76 s, the process's first world among it.
- **No harbour or browser test of the base failed** on the tree with my files.

## The one hash, with step 1b merged in (nudge 217)

The lead's nudge 217 found that fc78ef12 does not merge on step 1b, and asked for 1b merged into
this branch, the hunk resolved, and one hash named.

- **The hash:** 65f3d4ab on `pkg-135-keys`, 1b's 5d5794fa merged into this report's commit
  (31573621) as a merge commit. The report's addition here is the commit after it, and nothing
  else.
- **The hunk:** in `client/app.js` at the page's `keydown`, as section 3 below foresaw. Kept: 1b's
  branch for g, guarded by `glView.key`, with its comment. Dropped: the four lines of `MAP_KEYS`.
  The comment above the `keydown` now names g as 1b's tester's key, behind `?view=webgl` alone.
  `client/index.html` merged cleanly. `node --check client/app.js` passes.
- **`git diff --stat 5d5794fa 65f3d4ab -- client tests`** names this hash's three files, and the
  rest of the difference is this report:

  ```
  client/app.js           |  25 ++++---
  client/index.html       |  13 ++--
  tests/test_page_keys.py | 194 ++++++++++++++++++++++++++++++++++++++++++++++++
  3 files changed, 215 insertions(+), 17 deletions(-)
  ```

- **`core.world.fingerprint_of`:** cb40e7e5f208a654, the trunk's at 35387758, the same as 1b's
  and fc78ef12's.
- **Run on it, as nudge 217 asks** (`python -m pytest -n 4 --slow`, the same files as on
  fc78ef12):
  - **`tests/test_page_keys.py`:** its five tests pass. The letters typed outside the order box
    change nothing, the brackets and `\` turn the view and bring it back, and Escape puts the
    chart's tool down.
  - **1b's test of g,**
    `test_the_svg_is_the_default_and_the_webgl_view_is_behind_its_switch`: passes. On the plain
    page g and `]` leave the SVG drawing her and no canvas; under the switch g turns the view off
    and on. 1b's other test that presses g, `test_the_words_under_the_pointer_are_the_svgs`,
    passes too.
  - **The page's tests run on fc78ef12, now 164 with 1b's four:** 164 passed, none failed or
    skipped, in 5 minutes 22 seconds. The 164 are `tests/test_browser_probe.py` (13),
    `test_harbour.py` (52), `test_server.py` (61), `test_page_keys.py` (5), `test_ship_gl.py`
    (22), `test_ship_gl_depth.py` (7) and `test_pictures.py` (2), with truth 7-448 in
    `tests/test_known_truths.py` and the browser's test in `tests/test_director.py`.
  - **And `tests/test_view_payload.py`,** which reads `client/app.js` and which 1b changed: 6
    passed.
- **Not run:** the slow tier whole, not asked of this hash (nudge 217), and the fast tier whole,
  which ran on fc78ef12 (section 0 below) and is the cloud's on the staged tree.
- **No harbour or browser test of the base failed** on the tree with my files.
- **The stand-by test** that failed in fc78ef12's fast tier (section 0 below) is package 128's,
  its third step's line 3 (nudge 217).

## 0. The hash before nudge 217 (fc78ef12), and its tiers

- **The hash:** fc78ef12 on `pkg-135-keys`, the trunk at 35387758 merged into the keys commit
  9e9f0f1d as a merge commit (nudge 210). 9e9f0f1d is one commit on the trunk at 77ad9770. This
  report is the commit after fc78ef12, and nothing else. The trunk since 35387758 (at 9fcb4736
  now) has changed documents only.
- **`core.world.fingerprint_of`:** cb40e7e5f208a654 on the trunk at 35387758 and on the hash (and
  on the trunk at 77ad9770). Equal.
- **`git diff --stat 35387758 fc78ef12`** names only `client/` and `tests/`, the same three files
  as the keys commit's own (`77ad9770..9e9f0f1d`):

  ```
  client/app.js           |  24 +++---
  client/index.html       |  13 ++--
  tests/test_page_keys.py | 194 ++++++++++++++++++++++++++++++++++++++++++++++++
  3 files changed, 214 insertions(+), 17 deletions(-)
  ```

  Nothing of the WebGL view: `client/shipgl.js` is untouched, and in `client/app.js` the branch
  for g is step 1's, as the trunk has it. No ship file, and nothing under `docs/agents/consent/`.
- **The tiers on the hash,** on fc78ef12 with its tree clean:
  - **Fast tier** (`python -m pytest -n 4`, in chunks of 13 files): 10,595 tests, 10,593 passed,
    1 failed and 1 xfailed, none skipped, in about 67 minutes. The xfail is the base's mark, in
    `tests/test_agents.py`. Against step 1's 10,590, the 5 more are this hash's.
  - **The one failure is the base's, and is said here as the brief asks:**
    `test_a_continued_stand_by_shows_since_when_and_the_notable_lines_and_a_say_ends_it` in
    `tests/test_mcp_server.py`.
    - **What it pins:** the words "this call waited 0 seconds", for a stand-by whose bridge waits
      0.4 s (`wait=0.4`, `slice_s=0.2`). The server words the seconds a call waited rounded to
      the whole second (`_seconds_words`), so the words turn to "a second" at 0.5 s.
    - **Measured** by logging each figure the server words, in twelve runs of the test alone:
      the call waited 0.429 to 0.552 s, the game's last poll running past the 0.4 s by up to
      0.15 s. Every run over 0.5 s failed, and every run under it passed.
    - **On both trees:** alone, with the machine quiet, it failed 5 runs in 10 on this hash and
      4 in 10 on the trunk at 35387758, which has none of this hash's files. Under the tier's
      load it failed 7 in 16 on the trunk. It passed in 1b's fast tier this morning, and in the
      push check's six jobs on this hash.
    - **Not this hash's to touch:** neither the test nor `freesail/agents/mcp_server.py` has
      changed since 17 November, and both are outside the card (`client/` and its tests).
    - **What it needs:** the test to hold the clock the server reads (`time.monotonic` in the
      bridge's `_wait`), so the words are exact whatever the poll's overrun. Loosening it to take
      either word would not do. The lead's to place.
  - **The page's tests with `--slow`, not the slow tier whole:** each of these files whole, its
    fast and its slow tests: `tests/test_browser_probe.py`, `test_harbour.py`, `test_server.py`,
    `test_page_keys.py`, `test_ship_gl.py`, `test_ship_gl_depth.py` and `test_pictures.py`, with
    the page's test in `tests/test_known_truths.py` (truth 7-448) and the browser's in
    `tests/test_director.py`. 160 tests, 39 of them in the slow tier only: 160 passed, in 5
    minutes.
  - **Why not the slow tier whole:** it takes 2 hours 35 minutes here, and this hash changes nothing
    the rest of it reads. Its files are `client/` and one test file, and its world fingerprint is
    the trunk's. A search of the slow tier's 85 files for a test that opens the page or reads
    `client/` found these; the others it found read files of `client/` this hash does not change, or
    are in the fast tier, which ran whole. The slow tier ran whole this morning on 1b's 5d5794fa,
    whose `freesail/`, `data/` and `tools/` are the same as this hash's. If the lead wants it whole
    on this hash, it runs on the lead's word.
  - **No harbour or browser test of the base failed** on the tree with my files.
  - **The push check** (six jobs) on fc78ef12 passed.

## 1. What changed in today's view

**The finding** (the keys page, section 1). `client/index.html` said "the keys work while the
chart has the focus", but `client/app.js` bound the chart's letters on the whole page: anywhere
outside the order box and the other boxes, without Ctrl, Meta or Alt. A letter typed after a
click on the chart, the ship's view, the log or a button changed the chart's tool. The lead's
nudge 208 calls it "the accident the owner names".

- **`client/app.js`:** `MAP_KEYS` and its branch in the page's keydown are gone. The chart's
  buttons call `mapTool` as before. Package 37n's head comment and the chart tools' comment no
  longer name the letters, and a comment above the page's keydown says which keys stay and why.
- **`client/index.html`:** the chart's five buttons lose "(r)", "(l)", "(o)", "(n)" and "(m)"
  from their titles. The three that lay a mark (line, ring and note) say "(Escape puts it
  down)". The comment says the tools are their buttons and Escape puts one down.
- **What stays, each never typed in an order:**
  - Escape puts the chart's tool down;
  - `[` and `]` turn the ship's view a point at a time, in today's view (the owner's word,
    nudge 207);
  - `\` brings it back to her lee side. It is kept by the lead's ruling (nudge 208), told to the
    owner and the owner's to overturn. If it is overturned, three things go together: the
    branch for `\` in the page's keydown, the words "\ returns to leeward" in the ship's panel
    head, and the backslash's half of the brackets' test.

  The panel head's words, "[ and ] turn the view; \ returns to leeward", are unchanged.
- **Escape in the chart's own fields** (nudge 219): typed in the note's words or the ring's
  miles, it puts the chart's tool down, as the buttons' titles say.
- **The boxes' own keys are untouched:** the order box's Tab, Escape, Enter and arrows, and the
  harbour door's Enter.

## 2. The tests (`tests/test_page_keys.py`, new)

The game's own server runs on a free port with the frigate off Falmouth (`lesson-falmouth`,
begun, the clock held). Its page is opened in the Chromium that Playwright finds, as the
pictures' test finds it. The tests skip cleanly where Playwright or the browser is missing.
- **`test_the_charts_letters_typed_outside_the_order_box_change_nothing`,** with the focus on the
  chart and then on nothing. Pressing r, l, o, n and m changes none of these: the chart's tools,
  its laying, the list of marks, the ship's view's bearing, or its caption. Typed in the order
  box, they are the order's letters and nothing else.
- **`test_the_brackets_turn_the_ships_view_a_point_at_a_time_and_the_backslash_brings_it_back`:**
  - the panel head says the keys;
  - `]` turns the view;
  - `[` twice turns it two points back (π/16 each);
  - `\` brings back the first view, caption and all.
- **`test_escape_outside_the_order_box_puts_the_charts_tool_down`,** for the line and the ring:
  the tool is taken by its button, and Escape, with the focus on the button, puts it down.
- **`test_escape_in_the_charts_own_field_puts_its_tool_down`** (nudge 219), for the note and the
  ring: Escape typed in the field puts the tool down, and the field keeps its words.

Each test opens the page anew, from the start its fixture holds (nudge 219).

**Against the trunk's page:** the trunk's `client/` with this test file, each test in a process of
its own, at 77ad9770 and again at 35387758 (step 1 joined). The same at both:
- **The letters' test fails, with the focus in both places.** The rose, the note and the list of
  marks are left open:
  `{'active': ['#btn-map-rose', '#btn-map-note', '#btn-map-marks']} != {'active': []}` and
  `{'marksHidden': False} != {'marksHidden': True}`.
- **The brackets' and Escape's tests pass** on the trunk and on the hash. They pin what is kept.

**Their time.** On fc78ef12 the page was built once for the module; since nudge 219 the server
and the browser are, and each test opens the page anew (the time on the hash is above).
- **Alone in a fresh process,** its setup took 6.08 s. In a run timed part by part, the
  process's first world took 3.77 s (a later world in the same process takes about 0.4 s), the
  server 0.35 s, the browser 0.67 s and the page 1.44 s.
- **In the fast tier:** the five took 5.53 s together, on one worker by the conftest's
  group: the first 4.16 s, the page built in it, and each other 0.12 to 0.53 s. None passes the
  conftest's 5 s in the tier, though the module's setup alone in a fresh process does (6.08 s).
  The trunk's `tests/test_pictures.py`, a browser module like this one, stands in the fast tier
  with its first test at 11.77 s in this tier. `tests/conftest.py` is outside this hash's card,
  so the module is not listed among the slow tests; the lead's to rule.

## 3. Joining the trunk, and 1b

- **The trunk's merge (fc78ef12) met one hunk of `client/app.js`.**
  - **What met:** step 1 put the key g in the page's keydown right after the chart's letters, and
    this hash takes the letters out.
  - **The mend:** step 1's branch for g kept, and the four lines of `MAP_KEYS` dropped.
    `client/index.html` merged cleanly.
  - **On fc78ef12:** `node --check` passes. The five tests here pass, and so do the two tests of
    the trunk's that press g (`test_the_svg_is_the_default_and_the_webgl_view_is_behind_its_switch`
    and `test_the_words_under_the_pointer_are_the_svgs`).
- **1b meets this hash at the same hunk.** `git merge-tree` of fc78ef12 with 1b's 5d5794fa (1b with
  the trunk merged in; its report is 930d6148) names `client/app.js` alone. 1b changes the line for
  g and its comment, next to the four lines this hash takes out. Whichever of the two joins second
  takes the same mend: 1b's branch for g, and no line of `MAP_KEYS`. Tried before the trunk's merge,
  on 1b's 54731515 with this hash's diff applied and the hunk so mended, in a scratch tree with
  nothing committed: `node --check` passes, and the five tests here and 1b's two tests that press g
  pass.
- **g on this hash is 1b's** (nudge 217's merge): bound only on a page opened with
  `?view=webgl` (nudge 191 (d)), and dead on the plain page, as 1b's test holds. The trunk binds
  it on every page (step 1's) until 1b joins it. So on this hash no letter typed outside the
  order box does anything on the plain page.
- **This file, `docs/design/Report-Package135.md`:** 1b's report goes at the file's head, before
  step 1's. This one goes at its end, after step 1's, so the two meet nothing in this file,
  whichever joins first.

## 4. The plan

The keys page and the plan carry nudge 208's rulings on `pkg-135-plan`, at 8c8253b9 and since at
22717730, which adds nudge 212's land heights to the plan's steps 7 and 14:
- `\` kept by the lead's ruling;
- the fixed view a choice, a control on the page beside the orbit's lock;
- the harbour's visual settings as step 3b, a small hash of its own right after step 3, under the
  three conditions. Step 3 lays the one place where the page reads each part's switch. Each later
  step reads its part's setting there, beside its switch, and no step comes back. Placed after
  step 9 instead, the step would reopen six parts and stand before the owner's word on the
  default view.

# Package 135, the credits hash's second pass: the chart's words from the harbour's state (report)

The pilot's builder, 12 December 2026, for the lead. The brief is the lead's nudge 241, one
list for the tab at fa7cf2c6, with nudges 242 and 243 on the game's own licence. Step 2's tiers
run undisturbed meanwhile, and step 3's rulings come first; the tab's tiers come last (section
0). The credits hash's first report follows this one, unchanged.

## 0. The hash, and what is owed

- **The commits on `pkg-135-credits`,** on the first pass's report (0902552a):
  - e7205529: nudge 241's mends, A1 to B4, with their tests;
  - 526c1eaa: the trunk at 9ea0942e merged in, as nudge 243 asks: the game's `LICENSE`, the
    README's section on it and `pyproject.toml`'s licence came in, and nothing met;
  - 068bf3b5: the game's own licence in the tab and the download (nudges 242 and 243);
  - this report is the commit after 068bf3b5, and nothing else.
- **`git diff --stat 9ea0942e 068bf3b5`** names the first pass's files and three more, each ruled
  in by name: `freesail/ui/harbour.py` (B2's one field), `tools/bundle.py` and
  `tests/test_downloads.py` (A3, and nudge 243 with them).

  ```
  README.md                        |   2 +-
  client/harbour.html              |  23 ++++
  client/harbour.js                |  44 ++++++++
  client/style.css                 |   5 +
  docs/design/Report-Package135.md | 135 +++++++++++++++++++++++
  docs/primer/01-the-ship.md       |   2 +-
  freesail/ui/harbour.py           |   5 +
  tests/conftest.py                |   6 +
  tests/test_downloads.py          |  59 +++++++++-
  tests/test_harbour.py            |   2 +-
  tests/test_page_credits.py       | 331 ++++++++++++++++++++++++++++++++++++++++++++++
  tools/bundle.py                  |  29 +++--
  12 files changed, 627 insertions(+), 16 deletions(-)
  ```

- **The rules' fingerprint moves:** 381903ddecbc68dc on the trunk at 9ea0942e, 8b4251fcd86eeadf
  on 068bf3b5. It hashes every module under `freesail/`, and `freesail/ui/harbour.py` gains the
  one field. No rule of play changes: a save made on the trunk loads here, its stamp told apart.
- **Tiers: owed, and not run here yet.** By the order of nudges 241 and 243 they come after step
  3's, by themselves unless 3b is ready by then. This push is a safe copy, its cloud run
  cancelled. What has run, by the file, is in section 6.

## 1. A1 and B2: the chart's words from the harbour's own state

- **The field:** `Harbour.game_state` (`freesail/ui/harbour.py`) gains `chart_sources`: the words
  the chart names its sources by (the manifest's `attribution`, as `/api/chart` serves it), or
  None where the world has no chart. Whether there is a chart is the world's own to say.
- **The tab** reads that field from `/api/harbour/state`, which the page already reads every 1.5
  s. It asks for neither `/api/state` nor `/api/chart`.
  - On fa7cf2c6 it asked `/api/state` and then, where the state had a reckoning, `/api/chart`:
    4,313,883 bytes as JSON on Falmouth, for 835 bytes of words.
  - The field is those 835 bytes in each reading of the harbour's state.
- **A1:** a world with a position and no chart region has a reckoning and no chart. On
  fa7cf2c6 the tab took the reckoning for a chart, asked for it, was answered 404 and showed "The
  chart's sources could not be read: ...". It now says the game has no chart.
- **The words with no chart** were "This game has no chart: she sails the open plane, so no
  chart's data are shown in it and no chart's sources are named." A position alone is not the
  open plane, so they are now "This game has no chart, so it shows no chart's data and names no
  chart's sources."
- **The pins B2 moves** are all in `tests/test_page_credits.py`, old beside new:

| The pin | fa7cf2c6 | Now |
|---|---|---|
| what the tab asks for | `len(asked) == 1`: `/api/chart`, once | `asked == []`: neither `/api/chart` nor `/api/state` |
| where markup is planted | `/api/chart`'s `attribution` | `/api/harbour/state`'s `game.chart_sources` |
| a world with no chart | started=False, a plain world, one case | three cases, below; the same name |

## 2. A2: a failure said in the game's words

- On fa7cf2c6 a failure showed the machine's words after "The chart's sources could not be
  read: ", such as "Failed to fetch" and "Unexpected token '<', "<html>Bad "... is not valid JSON".
- Now it says "The chart's sources couldn't be read just now. Open the tab again to ask for them
  once more." Choosing the tab again asks again.
- Once refused, the tab does not fill itself from the next reading of the state. The words say to
  open it again, so that is the road, as the order has it.

## 3. A3, and the game's own licence (nudges 241, 242 and 243)

- **The licences' texts go with the download by that folder:** `GAME_DIRS` gains
  `docs/references/licences` (six files). The download carries them at
  `game/docs/references/licences/`.
  - The chart's manifest already names each text by that path (`licence_text`), and the tides'
    file names its own the same way, so the manifest's word is now true in the download too.
- **The tab's sentence** names one place, true in both: "each licence's own text is kept among
  the game's files, in docs/references/licences: in the game's repository, and in the download's
  game folder."
- **The game's own** (nudge 243): the tab now says "FreeSail is free to play, study, change and
  share for any purpose that is not commercial, under the PolyForm Noncommercial License 1.0.0.
  Its terms, and the notice that goes with them, are in the file LICENSE that comes with the
  game. It is not to be sold or used commercially without the leave of the FreeSail authors."
  There is nothing of MIT and nothing of `pyproject.toml`.
- **The download** carries `LICENSE` among the game's files, beside the README
  (`GAME_FILES`). Its `LICENCES.txt` says "FreeSail itself: the game in game/, under the PolyForm
  Noncommercial License 1.0.0. Its terms and its notice are the file LICENSE beside the game's
  README, in game/." That replaces "under the MIT licence its pyproject.toml names".
  - Its head now says that the game's own licence, and the chart's and the tides' sources', go
    with the game, not in `licences/`.
- **No file gains a licence header,** and `pyproject.toml` is the trunk's.

## 4. B1, B3 and B4

- **B1:** with no game in play the tab says "No game is in play. Begin one, and the sources of
  its chart are named here."
- **B3:** the note at the head is "The sources the game is built from. They're named here so that
  they stay out of the way of play." The fonts' sentence is "The letters are drawn in your
  computer's own fonts."
- **B4, whether the words follow a game changed with the tab left open:**
  - on fa7cf2c6, no: they were asked once when the tab was opened and kept until it was opened
    again;
  - now, yes: while the tab is open and read, each reading of the harbour's state sets its words
    again. A game begun or ended under it is said within one reading, 1.5 s. The test below
    begins one and ends one with the tab left open.

## 5. Fault 114 is not this hash's

The arrow keys between the tabs, and saying to a screen reader which tab is chosen, are for the
next hash that touches the harbour's head, likely 3b. They are planned there and not built here.

## 6. The tests, old beside new

- **`tests/test_page_credits.py`,** seven tests, run whole here with `--slow`:
  - the tab read by the keyboard, as served: the words whole, nothing asked of the chart or of
    the game page's state, and the notices' new words (MIT and `pyproject` absent);
  - markup planted in the state's words is shown as text;
  - a world with no chart says so and asks for none, in three cases. Each case then changes the
    game with the tab left open (B4):
    - no game in play: begin a bare cutter, and the words follow to "has no chart";
    - a game on the open plane: end it, and they follow to "No game is in play.";
    - a game with a position alone (A1): the same;
  - a failure to read the words, in two cases (A2): no answer at all, and an answer of HTML, not
    JSON. Each is said in the game's words, then read once the tab is chosen again.
- **On the new tree:** 7 passed. The three no-chart cases take 5.4 to 5.7 s each and are already
  in the slow tier by their name's listing in `tests/conftest.py`. The failure's two use
  `charted`, slow by its fixture. `tests/conftest.py` does not change.
- **On fa7cf2c6's `client/harbour.js`, `client/harbour.html` and `freesail/ui/harbour.py`, with
  these tests:** all 7 fail, each for its item:
  - the tab read by the keyboard: `pyproject` among the notices;
  - planted markup: the words are the chart's, unplanted, because the tab read `/api/chart`;
  - no game in play: "No game is in play." is not in the old words;
  - the open plane: the words did not follow the ended game in 20 s;
  - a position alone: refused, after asking `/api/chart` and being answered 404;
  - no answer: "The chart's sources could not be read: Failed to fetch";
  - an answer of HTML: "...: Unexpected token '<', "<html>Bad "... is not valid JSON".
- **`tests/test_downloads.py`, truth 7-801,** two tests:
  - the download ships the game by its rule: every licence text that the chart's manifest and
    the tides name, by that name, is among its files; and its `LICENCES.txt` names the folder,
    the game's licence and the file;
  - new: the game's own licence ships, and nothing of the game says MIT. `LICENSE` is in the
    bundle's list, and the trunk's file is the PolyForm licence. No text of the game a download
    ships (the served pages among them), no start page or launcher at its top, and not its
    `LICENCES.txt` says MIT as a word.
    - The libraries' own notices are their files, copied whole into the download's
      `licences/` at the build. They are not among these, and the test leaves them alone.
  - Both pass. Run against older bundlers:
    - fa7cf2c6's: the first fails, because five of the named texts are not among the files;
    - e7205529's (A3 built, before nudge 243): the first fails on `LICENCES.txt`'s words, and
      the second on `LICENSE` missing;
    - with `LICENSE` alone taken out of `GAME_FILES`: the second fails on it.

# Package 135, the credits hash: the chart's sources in a tab of the harbour (report)

The pilot's builder, 11 December 2026, for the lead. The brief is the lead's nudge 230: the tab
ruled as the plan proposed it (`pkg-135-plan` at 7470f528, section 12), after the owner's word in
nudge 228 that the chart's sources go off the chart. The line on the chart (`pkg-135-attribution`
at 97d17b2d) is neither merged nor reworked. This report follows the keys hash's, at the end of
this file.

## 0. The three files the card did not name, ruled in

- **Stopped at 84b6ded6, and ruled in since.** A sixth tab fails a test of the trunk's:
  `test_the_primer_and_the_readme_name_the_tabs_and_the_first_game_the_page_has` in
  `tests/test_harbour.py` (package 96b, step 11) asserts the page's tab buttons are the five and
  that `README.md` and `docs/primer/01-the-ship.md` name each tab in bold. The lead ruled the
  three in by name in nudge 233, as asked, and no wider. This hash changes them so:
  - `tests/test_harbour.py`: that test's list of tabs gains `"credits"`, and nothing else in the
    file moves. The pin moves with the page, and nothing is loosened;
  - `README.md`: one clause after **settings**: "**credits**, the chart's sources and the
    game's notices, kept out of the way of play";
  - `docs/primer/01-the-ship.md`: one sentence after the settings tab's: "**credits** names
    what the chart is built from and the game's notices, out of the way of play".
- **Both files keep their own form.** Each harbour paragraph there is one long line already, and
  the clause and the sentence go into it as the other tabs' do. They are not rewrapped.

## 1. What the tab is, as built

- **A sixth tab, `credits`, after `settings`,** a button as the other five are, reached by the
  keyboard the same way (Tab to it, Enter to open). Nothing new on the game's page; its header's
  `harbour` link already opens the harbour.
- **The focus that can be seen is the browser's own ring,** as the other five tabs have it. No
  rule of `client/style.css` was added for it: measured in Chromium, the credits button has an
  outline of 1 px or more (not `none`) when it is reached by Tab. The test asserts it.
- **The chart's sources, whole, as `/api/chart` serves them,** set as text (`textContent`), never
  as markup, and never copied into the page. The tab follows the served words, so the chart
  session's word on the licences comes with no change here.
- **When it asks.** The tab asks when it is opened, and again when it is opened after the game
  in play has changed. It asks `/api/chart` only when the game's state has a reckoning, as the
  game's page asks (`client/map.js`, `askChart`). A world without a chart answers that route
  with a 404, which Chromium writes to the console as an error. Every scenario of the game has
  both a reckoning and a chart, or neither: measured over all 49 files of `data/scenarios` (46
  with both, 3 with neither). A world with a position given and no chart named would have the
  one without the other; the game's page would ask in vain then, as the tab would. That is the
  trunk's, and no scenario is such.
- **A game with no chart** opens the tab and says so: she sails the open plane, so no chart's
  data are shown and no chart's sources are named. The licences' place and the game's own
  notices stand either way.
- **The page's style:** `.harbour .credits` and its headings and paragraphs, and the served
  words kept as they are written (`white-space: pre-wrap`, `overflow-wrap: anywhere`, so a long
  address breaks at the panel's edge).

## 2. The game's other notices: which the game has, and where I looked

- **The game's own licence: MIT.** `pyproject.toml` says `license = { text = "MIT" }`. The tab
  says so. The download says the same in its `LICENCES.txt` (`tools/bundle.py`, package 130).
- **No licence file in the repository.** There is no `LICENSE`, `COPYING` or `NOTICE` file at
  the root or elsewhere. The MIT licence asks that its notice, with the holder's name, go with
  every copy. Whose name and which year are the owner's to say, and no file of mine.
- **Third-party code or fonts on the pages: none.** `client/` is 16 files, all the game's own.
  None names a licence or a copyright; none has an `@font-face` rule; no file is fetched from
  another server (the client's own rule: no `https://`, no `cdn`). The type is the reader's
  system fonts. The tab says so.
- **What the download carries:** Python (python-build-standalone) and the libraries the game
  runs on, each with its licence, in the download's `licences/` folder, listed in its
  `LICENCES.txt` (`tools/bundle.py`). The tab says so and does not copy them: they are the
  download's, and the game's page from the repository carries none of them.
- **The licences' texts in the repository:** `docs/references/licences` holds `cc-by-4.0.txt`,
  `gebco-terms-of-use.md`, `licence-ouverte-2.0.md`, `ogl-3.0.md` and `shom-ign-histolitt.md`.
  The tab names the folder and the manifest's sources, where each source's licence is named.

## 3. Each licence named in the served words: owed after the chart's merge

- **On the trunk today the served words name no licence.** They name GEBCO's grid and
  EMODnet's DTM, with no licence beside either.
- **Measured on the chart session's manifest (its hash eb163ca7):** with its
  `data/charts/manifest.yaml` put in this tree for the run and taken out after, the three tests
  pass, and the tab shows its words whole. By source, from that manifest's `sources`:

| Source | Its licence (the manifest's `licence_name`) | Named in the served words? |
|---|---|---|
| GEBCO_2025 Grid | public domain | **No**: the citation only |
| EMODnet DTM 2024 | Creative Commons Attribution 4.0 International | Yes, with the change made |
| Copernicus DEM GLO-30 | COP-DEM-GLO-30-F, Full, Free & Open | **No**: its notice only |
| SHOM HOMONIM | Licence Ouverte 2.0 | Not used: "not fetched in this build" |
| SHOM-IGN Histolitt | per-source permission | Not used: "not fetched in this build" |

- **So two sources in use go with their licence unnamed: GEBCO's and the Copernicus DEM's.**
  The two SHOM sources are not in the tiles, so their absence is right. Each name is one clause
  in the manifest's `attribution`, the chart session's; this tab shows it when it is there.
- **Owed:** the check on the trunk once the chart's hash is merged, as the lead's word says. It
  needs no change here, since the tab shows whatever `/api/chart` serves.

## 4. The gate, item by item

- **The words set as text, with a test planting a tag.**
  `test_markup_in_the_served_words_is_shown_as_text_and_never_made_or_run` routes `/api/chart`
  and puts before its words a bold tag with an id, an image with an `onerror`, a closing tag
  and a script. The tab shows those very characters, makes no element, and no `#planted` is in
  the page. With `innerHTML` put for `textContent`, the test fails: measured, then restored.
- **A harbour whose world has no chart:**
  `test_a_harbour_whose_world_has_no_chart_says_so_and_asks_for_none` serves the harbour's own
  no-game world (the plane). The tab opens, says so, names the game's notices, asks
  `/api/chart` nothing, and the console has no error. With the reckoning's check taken out, the
  test fails: the tab asks the chart, the route answers 404, and the tab is refused. Measured,
  then restored.
- **No sleep in a test.** The tests wait on the page's own signs by `wait_for_function`: the
  harbour's `ready`, then the tab's state (`harbour.credits`: "asking", then "read" or
  "refused"). The first build of the tests waited for the server's start with a sleep in a
  loop, as `tests/test_harbour.py` and `tests/test_pictures.py` do; that is mended at its
  cause in this hash (fa7cf2c6). The test binds the socket and listens before the server's
  thread starts, and hands it to the server (`uvicorn.Server.run(sockets=...)`), so the
  browser's first request waits in the socket's queue until the server takes it. Nothing
  waits for the start, and the port is no longer found free and bound again. The three tests
  ran three times on it, all passing (the keyboard's test 6.4 to 6.6 s, its fixture 5.2 to
  5.6 s, the no-chart test 2.7 to 3.9 s, the markup test 2.1 to 2.3 s). Both mutations above
  were measured again on it.
- **Reached by the keyboard, with a visible focus.**
  `test_the_credits_set_down_the_charts_sources_as_served_reached_by_the_keyboard` puts the
  focus on settings, presses Tab and Enter, and asserts the credits button has the focus, a
  visible outline, and its page open; the words are the served words whole, no element among
  them, one request of `/api/chart`, and no console error.
- **The browser tests in the slow list by `tests/conftest.py`:** the Falmouth harbour's
  fixture (`charted`, 5.2 to 6.1 s to build) in `DAY_FIXTURES`, so its two tests go slow with
  it; the no-chart test (2.7 to 3.9 s alone) in `SLOW_TESTS` by name, placed with the tab's
  other two by the lead's ruling. `tests/test_conftest_lists.py` passes. The fast tier leaves
  the three out, and `-m slow --slow` runs them.
- **Both tiers whole on the hash itself** (fa7cf2c6), run here:
  - the fast tier, every test file in 17 runs of 13 files: 10,631 tests, 10,630 passed and 1
    xfailed, the trunk's own mark (`test_agents`, an empty reply at an urgent event);
  - the slow tier, `-m slow --slow`, file by file: 837 tests, 828 passed and 9 xfailed, each
    the trunk's own mark (the catalogue's backing and filling, and eight of the known truths);
  - then every test that opens Chromium, collected and run together: 55 of 55 passed;
  - no test failed, erred or was skipped. The container restarted once while they ran: the
    slow file in hand, `tests/test_range_audit.py`, was cut off and run again whole. No file
    was run again after a failure.
