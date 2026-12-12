# Package 135, step 3: the frame and the light (report)

The pilot's builder, 12 December 2026, for the lead. The brief is the plan's step 3
(`docs/design/Plan-Package135-Steps.md`, on the package's plan branch), with the lead's rulings of
nudges 205 to 208, the sun's rule of nudge 237, and the coordinating session's words after nudge
236. Step 2's own report is still to come, when its tiers are whole; it goes on step 2's branch,
and this branch takes it in after.

## In a line (nudge 236)

**Step 3 is built, its own tests pass, and its pins are moved; its tiers are owed,** after step 2's
(the machine runs the credits hash's, then step 2's, then this). Seen now that could hold up B, C
or D:
- **B (steps 4 and 5):** her colours by the hour make a shot by night a pirate's act unless an
  order hoisted them first (section 3). Step 4 fires the signal's guns and serves each round, so
  the lead's word on section 3 is wanted before B's hash. The lights' order cannot give the top
  lights (section 4, a fault of the engine before this step); step 4 draws her night signals and
  would show it.
- **C (steps 6 and 7):** none beyond the plan's. Step 7 reads channel-west's heights when the
  chart session has built them, every region at full detail and only the piece in sight (n237).
- **D (steps 8 and 9):** none. Step 9 paints with step 2's painter.

## 0. The hash and the gate

- **The hash:** 44d95e36 on `pkg-135-frame`, one commit on step 2 (0e7c5565) and the early word on
  the sun (27b51b3c, on step 2's branch). This report is the commit after it, and nothing else.
- **The trunk:** step 2 stands on the trunk at 70dd81c0, and so does this. The trunk has moved
  since (9271cbef here, three files of its own, none of this step's), and is not merged.
- **It touches the engine, and moves the rules' fingerprint.** `core.world.fingerprint_of`:
  dfe98f0968a3a8eb on step 2, 4ad727cc496dd152 on the hash. Its five files of `freesail/` are
  the sun (`core/sun.py`), the World's tick of it (`core/world.py`), her colours by the hour
  (`world/signals.py`), and the snapshot's sun, lights and night signals (`api/queries.py`,
  `api/viewer_flags.py`). Nothing under `data/` changes.
- **`git diff --stat 27b51b3c 44d95e36`:**

  ```
   client/app.js                                                | 385 ++++++++++++++--
   client/index.html                                            |   3 +-
   client/shipgl.js                                             | 627 +++++++++++++++++++++++----
   client/style.css                                             |   4 +
   .../package135-step3/s3-1-day-orbit-home-smooth.webp         | Bin 0 -> 43024 bytes
   .../pictures/package135-step3/s3-1-day-orbit-home.webp       | Bin 0 -> 42974 bytes
   .../s3-2-day-fixed-starboard-beam-smooth.webp                | Bin 0 -> 28718 bytes
   .../package135-step3/s3-2-day-fixed-starboard-beam.webp      | Bin 0 -> 28602 bytes
   .../s3-3-top-lights-orbit-larboard-quarter-smooth.webp       | Bin 0 -> 23822 bytes
   .../s3-3-top-lights-orbit-larboard-quarter.webp              | Bin 0 -> 23734 bytes
   .../s3-fault86-bows-and-the-polacres-side.webp               | Bin 0 -> 116326 bytes
   .../pictures/package135-step3/s3-sun-low-a-whole-degree.webp | Bin 0 -> 73850 bytes
   .../s3-tartane-seams-before-after-pilot.webp                 | Bin 0 -> 209404 bytes
   docs/dev/TuningNotes.md                                      | 132 ++++++
   freesail/api/queries.py                                      |   7 +
   freesail/api/viewer_flags.py                                 |  47 ++
   freesail/core/sun.py                                         |  54 +++
   freesail/core/world.py                                       |  35 +-
   freesail/world/signals.py                                    |  32 ++
   tests/conftest.py                                            |   5 +
   tests/test_captain_trials.py                                 |  12 +-
   tests/test_known_truths.py                                   |   7 +-
   tests/test_ship_gl.py                                        |  68 ++-
   tests/test_ship_gl_frame.py                                  | 374 ++++++++++++++++
   tests/test_signals.py                                        |  54 +++
   tests/test_view_payload.py                                   |  88 ++++
   26 files changed, 1797 insertions(+), 137 deletions(-)
  ```

- **Both tiers whole on the hash:** owed, after step 2's (above). The tests this step touches,
  and every pinned long day, were run here (section 9).
- **Every pinned long day, step 2 beside the hash:** section 9, and the tiers' list when they are
  run.

## 1. What is carried, and how the view opens

Everything on the card's two lists is carried from the pilot at 409042f, as its text, with step 1's
instanced segments, dashes and `uNumShift` kept:
- **`client/shipgl.js`:** the eye (`orbitOf`, `ORBIT_FOV`, `ORBIT_LOW_M`, `ORBIT_NEAR_M`); the
  orbit's sea whole (`ORBIT_SEA_VS`, `ORBIT_SEA_FS`: the sky by Fresnel's rule, the glitter by
  the wind's slopes with its disc and aureole, the haze, her lamps on the water, her shadow); the
  placing in every shader back to the pilot's text (`COMMON`, `FILL_VS`, `SHADOW_VS`, and the
  placing in `STROKE_VS` and `ROD_VS`); the eye's side of a face (`uOrbit`, `uEyeW`); her
  lanterns (`lanternsOf`, `rigOf`, `LAMP_VS`, `LAMP_FS`, their constants, the glow in `draw`);
  the constants the later steps' terms read (`FLASH_K`, `FALSE_FIRE_K`, `MAX_WAVES`,
  `SEA_MARCH`, standing idle); and `draw`'s and `render`'s branches for all of it.
- **Her hull's two lights, both kept** (V-g46, nudge 205): the pilot's, flat by figure, is the
  default; step 1's smooth light is `&hull=smooth`. Each light test runs under both, and each
  picture is taken under both (section 7).
- **`client/app.js`:** `orbitHome`, `holdBearing`, `orbitControls` (the drag, the wheel, the
  double-click) and `ORBIT_TILT`; `drawShipGL`'s orbit (the SVG's sky, sea, sea line and
  effects hidden); `sunOf` (`&sun=`), `herLanterns` (`&lanterns=`) and `hazeOf`; `gameNow`,
  `pageClock`, `CLOCK_LAG_S` and the frame loop (`clothFrame`, `startCloth`); and the testers'
  switches `&light=`, `&shadow=` and `&aback=`, read in one place (`readSwitches`), where step
  3b puts each part's setting.
- **The view opens in the orbit at home** and turns with her (ruling B). Two controls on the
  view's panel head give the fixed view and back, and lock the orbit's bearing to the world or
  turn it with her again, where the pilot's keys O and w did. No letter is bound (V-g47, nudges
  206 and 207); the brackets still turn the view a point at a time in both views.
- **The orbit's words** (how to drag, turn the wheel and double-click) are a notice laid over the
  foot of the view, gone at the eye's first move. They are not a line of the log (nudge 193,
  item 5). They lie over the view so that its size does not change when they go.
- **The fixed view's sea runs the panel's whole width** (nudge 194).
- **Gunfire until step 4:** in the orbit the SVG's effects are hidden, as the pilot hid them, and
  this step draws none of its own. So in the orbit no flash or smoke is drawn until step 4. The
  fixed view keeps the SVG's under the canvas. Only a page opened with `?view=webgl` sees this.

## 2. The sun served (the lead's ruling, nudge 237)

**What is served.** The snapshot's `sun` is `{bearing_deg, altitude_deg}` and nothing else of the
sun: its true bearing from her to a whole degree and its altitude to a tenth, as of the clock's
last whole minute. The World works it on the tick its minute begins, from her true place on that
tick, and keeps it with the minute it stands for (`World.sun_served`, `_tick_sun`). The figures
are named constants in `freesail/core/sun.py`, so that the owner may overturn them:
`SERVED_ALTITUDE_STEP_DEG = 0.1`, `SERVED_BEARING_STEP_DEG = 1.0`, `SERVED_EVERY_S = 60`. The
bearing is worked by `Sun.azimuth_deg`, from the same declination and hour angle as the
elevation. The stand-in of step 1 is gone; the pilot's `sunAt` stays, for the tests' days.

**How the view eases, and never extrapolates** (`client/app.js`, `takeSun`, `sunDrawn`,
`SUN_EASE_S = 60`):
- A sun served for the minute after the last is eased to from the sun drawn at that moment,
  linearly in altitude and in bearing (the short way round), over 60 s of the game's clock from
  the minute's own tick.
- The fraction is held at 1, so the drawn sun never passes the last served value. It reaches each
  value a minute after it is served: the drawn sun runs up to a minute behind, as ruled.
- A fresh page, or a clock moved on by more than a minute, or back, draws the served sun at once.
- With the clock held, the drawn sun stands, because it is eased on the game's clock and not the
  page's.

**How it behaves when the bearing steps a degree and holds** (n236b). Measured with the engine's
own sun over whole days (TuningNotes, step 3): with the sun under 10°, the served bearing holds
four to seven minutes between steps (means 4.9 to 6.5 min at 37.5° and 50° N); between 10° and
40°, four to eight (means 4.3 to 7.2); near noon high in summer, one to seven (means 2.5 and 2.8).
So at a low sun the drawn sun, and her shadows with it, creep for one minute after each step and
then stand for four to seven. The altitude's tenth moves most minutes meanwhile.

**What I would change: nothing within the ruling.** Easing over the last hold's length would
make the creep a steady turn, but the drawn sun would then run up to seven minutes behind,
against the ruling's minute. Smoother is had only by a finer bearing.

**The picture check: a degree shows** (n236b, n237).
- The view draws no land and no other ship until steps 6 and 7, so the check is her own rig and
  her long shadow on the water at a low sun (steps 6 and 7 look again).
- The sun at 2°, at bearings of 300.0°, 300.1° and 301.0°, in the fixed view and in the orbit: a
  tenth changes 245 and 1,038 pixels, a degree 1,319 and 4,229.
- The long shadows' edges on the water move 2 to 6 px for a degree at the view's edge, and a pixel
  or less for a tenth.
- So the degree's step is seen, as a small creep of the long shadows a minute long. By the
  ruling's own word it is brought back, and (b') (the bearing to a tenth) is to be weighed
  again. The picture: `s3-sun-low-a-whole-degree.webp`, the pixels a degree changes in red.

## 3. Her colours by the hour (the lead's ruling 3): built, and a consequence to rule

**Built** (`freesail/world/signals.py`, `colours_by_the_hour`; `World._tick_sun`):
- At the sun's crossing her own colours, where they fly, are hauled down at sunset. They are
  hoisted again at sunrise where the sun hauled them down and no order has moved them since.
- False colours, the ensign union down, a flag of truce and colours struck are each an order's or
  the action's, and stand; so do colours hoisted by order in the night.
- The log has one ROUTINE line each time (`colours.hour`). `Colours.by_hour` keeps the tick the
  sun hauled them down. A checkpoint from before loads with it None, the class's default.
- By the code, every crewed hull's World ticks the sun as hers does (`world/crews.py`). So a
  station's, a prize's or a promoted stranger's colours come down at her own sunset too; no
  test here meets one. The view draws what is served, as the pilot did.
- **The pins:** every pinned long day is step 2's log line for line, data and all, with the
  colours' lines alone added (section 9).

**The consequence, for the lead before B** (found reading the action's code; no test meets it).
- `combat.action._recognition` holds a ship's first shot under her own false or no colours to be
  a pirate's act. Before this step her colours flew all night, so a shot by night was under her
  colours. Now, unless an order hoisted them, a shot by night is under none: "a pirate's act by
  the law of nations", the ports' stance turned.
- The same for a crewed stranger at her own sunset. Her colours down, the player's lookout reads
  her by night as "a stranger, her colours not made out". A shot at her is then judged
  unrecognised, unless the signal, the hail or her own fire made her out.
- **Proposed** (the lead's to rule; not built, since `freesail/combat/action.py` is not in this
  step's row): a ship opening fire by night with her colours down by the hour hoists them for
  the action, one line in the log, as a ship going into action did. Or: the law of nations' rule
  reads colours hauled down by the hour as not a ruse. Either is a few lines and moves the long
  days that fight at night; neither is built here.
- **A start by night:** the colours stand as the scenario leaves them until the first sunset. So
  a game begun at night flies them (step 3's third picture). Whether a start by night should
  begin with them down is the lead's; the days begun at night would move.
- No period source is quoted for the hour beyond the ruling's own words.

## 4. Her lights and night signals served (the lead's ruling 4), and a fault of the engine

- **Served** in the snapshot's own entries, beside her flags (`api/viewer_flags.py`, `lights`
  and `night_signals`, moved from the pilot's route `own_lights`): her lights as her locker
  holds them, in the order's words (`stern lantern`, `top lights`, `a lantern at her nets`, or
  `none`); and her night signals made and not hauled down, each with its words, book, meaning
  and ticks. A private signal or its reply is served here only when shown by lights or fire; by
  day it is flags, served as `hoists`. Step 4 draws the signals.
- **The view draws each served light and none other** (the test of section 8).
- **A fault of the engine, before this step, not mended here** (`freesail/orders/signals.py` is
  not in the row). "Hoist the top lights" hoists a stern lantern. The order's verb is read
  right, but its words are matched against `_FORMS[10]`, which is "haul down the signal";
  "hoist the lights" is `_FORMS[11]`. The match fails, and the lights fall to the default, a
  stern lantern. The pilot's third picture shows the same single lantern, so the pilot had the
  fault too. **Proposed:** look the form up by its verb, not its place. It moves every long day
  that hoists the top lights.

## 5. 1b's findings, mended or weighed

- **The seams in her shadow, mended at the cause.** The shadow's lift along the face's normal
  was a fixed 1.5 texels, too little where her face turns from the sun. It is now 1.5 texels
  over the cosine, to at most `SHADOW_LIFT_MOST = 8` (`client/shipgl.js`, `SHADOWED`). On the
  tartane with her bouffette at eight facings, the pixels apart from a lift that clears every
  seam fall from 134,587 to 28,481; the sails' true shadows stand. The picture, old and new
  beside the pilot's: `s3-tartane-seams-before-after-pilot.webp`. The figures: TuningNotes.
- **The figures' pass at the picture's samples: weighed, not built.** Four samples a pixel
  against its centre, on the frigate under working sail at four facings: the centre is not the
  majority in 325 to 502 pixels (of 113,155 drawn at 120°), 54 to 64% of them the jib's or the
  fore topmast staysail's, where the two overlap. The pass's time goes from 3.5 to 3.8 ms to 6.0 to
  7.1 ms. The lead's to weigh. Seen with it: the words name "fore topmast_staysail", the key's
  underscore unturned (before this step).
- **The driver's stall:** the browser's "GPU stall due to ReadPixels" is given four times by each
  fresh browser, in every view, and the page calls `readPixels` no time. The frame loop adds no
  read; the warning is the browser's own.

## 6. Fault 86's bows and the polacre's side (nudge 184), for the owner

The xebec's and the polacre's files are not on the trunk nor on step 2. They were drawn from their
viewer branches' trees with this step's `client/shipgl.js`, in both views, with the SVG beside:
`s3-fault86-bows-and-the-polacres-side.webp`. The polacre's carried wale is in neither her file
nor her viewer (no `wales_m`), so her side is drawn as it stands; the wale is the owner's proposal
to choose. A mend, if the owner's choice needs one, is a hash of today's view.

## 7. The pictures

In `docs/design/pictures/package135-step3/`, named as the pilot's on the plan branch
(`docs/design/pictures/package135-pilot/`, not on the trunk), each under the pilot's flat light
(the default) and again with `-smooth`:
- `s3-1-day-orbit-home`: matches the pilot's closely, the same tick (420) and the sun served at
  286° and 18.2°.
- `s3-2-day-fixed-starboard-beam`: the same; the sea runs the panel's whole width (nudge 194),
  where the pilot's ran to the box's.
- `s3-3-top-lights-orbit-larboard-quarter`: a single stern lantern, as the pilot's, by the fault
  of section 4. Her colours fly, the game begun after sunset (section 3).
- The view is 914 by 411 here against the pilot's 914 by 435, the caption's band outside it.
- Beside them: the low sun (section 2), the seams (section 5) and fault 86's (section 6).

## 8. The tests

- **New, `tests/test_ship_gl_frame.py`:** the sea and the sky reach the canvas's edges at three
  panel shapes; her lanterns drawn as served and none other; the testers' switches set her hull's
  light, the press, the light and the shadows; the orbit's controls on the panel, and its eye
  moved by the drag, the wheel and the double-click; no letter typed outside the order box
  changes the view; the sun drawn holds with the clock held and runs between the suns served
  (slow, in `SLOW_TESTS`). Its page is its own module fixture (`DAY_FIXTURES`), built by the
  same code as `tests/test_ship_gl.py`'s.
- **Moved, `tests/test_ship_gl.py`:** its browser and held game became plain generators
  (`chromium`, `held_game`) for both files' fixtures; the pose test runs under both hull lights;
  the stand-in's sun test is rewritten as "the sun drawn is the sun served, and no true place
  moves it".
- **New in `tests/test_signals.py`:** her colours down at sunset and up at sunrise unless an order
  moved them.
- **New in `tests/test_view_payload.py`:** the sun served as a bearing and an altitude and
  nothing else, by value; it holds through its minute and moves only on the minute; her lights
  and night signals served as her locker's words. The pattern that finds a word of the sun in a
  field was narrowed: "angle" alone is a sail's or a brace's.
- **`tests/conftest.py`:** the new file's fixture in `DAY_FIXTURES`, and its slow test in
  `SLOW_TESTS`.

## 9. Pins moved, old beside new

Each long day pinned in the tests was run on step 2 and on step 3, and its whole log read event by
event. On step 3 each is step 2's, with the colours' lines alone added:

| The day | Step 2 | Step 3 | Added |
|---|---|---|---|
| `GATE_5A_DAY` | 683, 1ff738c8bf48ed2d | 685, e51b6cee436d8eae | down 56986, up 85195 |
| `TRIAL_STATION_STRANGER` | 818, 44c4e7636c10355d | 819, 843b7eacc0707614 | down 57697 |
| `TRIAL_STATION_LEE_SHORE` | 1591, ed2d603670162bf4 | 1592, f2bcbafd225aaca0 | down 57651 |
| `GATE_5B_THICK` | 474, 631bf1138e0f502e | the same | none |

- The lee shore's digest is not asserted (the lead at package 88). Its pinned comment's
  6e88e97cbdffac7b was already stale on step 2 here; its line count is pinned, and moves.
- The old letters' save and the officer's brief pass unmoved.
- Every moved pin has its old figure beside it in the test's comment, and in TuningNotes.
- Run here on the hash's tree, with `--slow`: the moved pins, the gale's replay,
  `tests/test_sun.py`, `tests/test_signals.py`, `tests/test_view_payload.py` and
  `tests/test_conftest_lists.py`, 65 passed; `tests/test_ship_gl.py`,
  `tests/test_ship_gl_frame.py`, `tests/test_ship_gl_depth.py` and `tests/test_page_keys.py`, 77
  passed. Before the pins moved, `tests/test_letters.py`'s old save and `tests/test_officer.py`
  passed beside them (78 passed, the three pins failed).
- The tiers' list of every long day, step 2 beside the hash, is owed with the tiers.

## 10. Files the step's row does not name

The card names `client/shipgl.js`, `client/app.js` and the engine's part. Each other file is one
the work could not do without:
- `freesail/world/signals.py` and `freesail/core/world.py`: her colours by the hour, and the sun's
  minute.
- `freesail/api/viewer_flags.py` and `freesail/api/queries.py`: the snapshot's sun, lights and
  night signals.
- `client/index.html` and `client/style.css`: the view's two controls, and the orbit's words laid
  over the view.
- `tests/conftest.py`, `tests/test_ship_gl.py`, `tests/test_signals.py`,
  `tests/test_view_payload.py`, `tests/test_known_truths.py`, `tests/test_captain_trials.py`, and
  the new `tests/test_ship_gl_frame.py`.
- `docs/design/pictures/package135-step3/`, `docs/dev/TuningNotes.md` and this report.

Two files outside the row are not edited, each with its proposal: `freesail/combat/action.py`
(section 3) and `freesail/orders/signals.py` (section 4).

## 11. The count against the pilot (`tools/pilot_count.py 409042f1 .`)

| File | The pilot's units | The step's | As the pilot | Changed | To come | Own |
|---|---|---|---|---|---|---|
| `client/shipgl.js` | 163 | 127 | 84 | 17 | 62 | 27 |
| `client/app.js` | 112 | 78 | 44 | 15 | 53 | 18 |

At step 3's start `client/shipgl.js` stood at 62 as the pilot, 21 changed, 80 to come and 26 own.

# Package 135, step 3 begun: the sun's question for the lead, brought early (report)

The pilot's builder, 12 December 2026, for the lead. After nudge 236 the coordinating session
asked for step 3 to be begun on step 2 while step 2's tiers run, and for the sun's question to be
brought early, so that it does not wait at the end. This is that question, with the line it asked
for. Step 2's own report comes when its tiers are whole. Step 2's code is still 0e7c5565; this
commit changes this file alone.

## In a line

Step 3 is begun on step 2's hash, on a branch of its own not yet pushed. The plan's carry list is
read against the pilot at 409042f, and the engine's sun is measured below; no code is written
yet. Seen now that could hold up B, C or D:
- **B (steps 4 and 5):** step 4 has the game fire a signal's guns and serve each round's moment.
  Both move the rules' fingerprint, and may move the pinned long days that fire or make signals.
  They are measured old beside new before the hash. Nothing waits on another session.
- **C (steps 6 and 7):** step 7 waits on the chart session's second pass (`LandHeights`, at the
  lead's gate at 3c921dcb) reaching the trunk, and on channel-west's heights for its second
  trial. Step 6 can be built before both.
- **D (steps 8 and 9):** step 9 paints with step 2's painter, so it waits on step 2's gate.
  Step 8 needs no other session.
- **Every hash:** step 3's own engine part, her colours by the hour, may move pinned long days
  too. Each is measured old beside new at its hash, as step 2's are.

## The sun's question

**What the plan has** (step 3, "The engine's part", and section 2, "The sun"):
- the true sun is served: its bearing and altitude from her true place, to a tenth of a degree
  (nudge 169);
- the plan proposes, and nobody has yet ruled, that it is served anew once a game minute, on the
  minute.

**Measured** with the engine's own declination and equation of time (`freesail/core/sun.py`). The
rates are for ten minutes after sunrise and for local noon:

| Where, and the day | The altitude after sunrise | A tenth of it lasts | The bearing at noon | A tenth of it lasts |
|---|---|---|---|---|
| Cartagena (37.6° N), 21 June | 0.17° a minute | 35 s | 0.94° a minute | 6 s |
| Cartagena, 21 March | 0.20° a minute | 30 s | 0.41° a minute | 15 s |
| Cartagena, 21 December | 0.17° a minute | 35 s | 0.26° a minute | 23 s |
| The Channel (50° N), 21 June | 0.13° a minute | 47 s | 0.51° a minute | 12 s |
| The Channel, 21 December | 0.13° a minute | 48 s | 0.24° a minute | 25 s |

**What it shows:**
1. **The altitude: once a minute keeps the lead's purpose,** as the plan said.
   - Served each tick, the tick on which its tenth turns gives the altitude to a fifth of a
     minute of arc.
   - Served once a minute, it gives the altitude only to within three minutes of arc, half a
     tenth either way. That is coarser than her sextant.
2. **The bearing, which the plan did not weigh: once a minute does not keep it.**
   - The sun's bearing turns fastest at noon: 0.94° a minute at Cartagena at midsummer.
   - Two bearings to a tenth, served a minute apart on either side of noon, give the moment of
     noon to about 3 s by the line between them, however often they are served.
   - Local noon to 3 s is her longitude to under a minute of arc. No eye takes the sun's bearing
     so finely.
3. **Already served, for the weighing:**
   - The log's "Sunrise." and "Sunset." are recorded on the tick the sun's upper limb crosses
     the horizon (`freesail/core/world.py`, where the phase crosses). That is a thing seen, at
     the horizon.
   - The summary's line gives the day's sunrise and sunset to the minute, worked from her true
     place. That is the plan's section 10 finding, the lead's to weigh.
4. **Neither the cadence nor the rounding holds against patience.** Many served values over an
   hour, fitted to the sun's known path, give her place finer than any one value does. Both only
   make that work longer. The game's own sights, taken many times and averaged, do the same.

**Proposed** (the lead's and the owner's to rule):
- **(a) Served anew once a game minute, on the minute, its altitude to a tenth,** as the plan
  proposed.
- **(b) Its bearing to a whole degree.**
  - The drawn sun's disc is half a degree across, and the page eases between the served values.
    So a bearing within half a degree is not seen against a sea with no mark, nor in her shadows
    or the glitter (judgement; the step's pictures show it).
  - A whole degree at noon gives the moment of noon to about 30 s at Cartagena at midsummer, her
    longitude to about 8 minutes of arc, and less finely elsewhere.
- **Or (b'): the bearing to a tenth, as ruled,** taking point 2 as what is seen. Then (a) keeps
  the altitude, and the bearing stays as the lead's rule has it.

**Nothing else of step 3 waits on it.** The page eases between served values either way. The
test steps the clock a second at a time through a minute and finds the served sun unchanged
within it, under whichever is ruled.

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
