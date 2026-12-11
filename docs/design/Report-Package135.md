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
