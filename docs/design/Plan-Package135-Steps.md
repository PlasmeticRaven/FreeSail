# Package 135: the plan of the steps, written against the pilot

The pilot's builder, 11 December 2026, for the lead and then the owner. The brief is the lead's
nudge 191 (a), nudges 192 and 194, and the owner's word V-g45 (Part F, at 91ee8712 on the
package's branch): "I want to make sure they have every indication to, where possible in the
plan, implement exactly as the pilot was, or, at least, to suggest an implementation that as
closely matches the pilot as possible."

It is read against:
- **the pilot** at 409042f on `pkg-90-webgl-pilot`, never merged: the page the owner played with
  every switch on (V-g34);
- **its presentation's steps,** "For the real build, in steps for the lead to size", in
  `docs/design/Report-Package90-Viewer.md` on the pilot's branch, with the notes under it (V-g39,
  nudges 166 to 171, "the owner's notes, placed in the steps");
- **step 1** at 0a384ff6 (at the gate) and **step 1b** at 54731515;
- **the trunk** at 00b1792, with the lead's rulings on the pilot's nine.

The lead's first word on it (nudge 199) asked for two additions, made in section 2: the engine's
part in steps 3 to 9 by its size and its risk, and the steps as hashes.

It is a document only, and nothing here is built. The lead checks it against the pilot's client
file by file (section 9 is the list to check). It then goes to the owner, before any step after
1b is built.

## 0. The rule the plan keeps

1. **The pilot's code is carried as it stands.** Each step copies its part from the pilot's files
   at 409042f: the functions, shaders, constants and figures, the camera, the light, the sea, the
   orbit, the cloth. It changes only what the real build needs:
   - tests;
   - served data in place of the pilot's own routes (`/api/pilot/ships`, the coast's file);
   - the switch, while today's view is the default.
2. **A departure is named where it is made,** with its reason and the nearest form to the pilot.
   The reasons the plan allows:
   - the true-position rule and the payload test (the lead's rules 1 to 4; the owner's V-g16 and
     V-g17);
   - the engine serving what the pilot worked in the page;
   - a ruling of the lead's or the owner's that names the change;
   - a cost measured in that step and shown.

   A departure with none of these goes back to the pilot's form.
3. **Each step's report shows it:**
   - the pilot's `client/shipgl.js` against the step's, unit by unit (section 8's count, run
     again): how many stand as the pilot's, and which differ and why;
   - its pictures from the game beside the pilot's pictures of the same state, taken on the
     pilot's branch. The poses are a ship sailing, her yards trimmed by her own orders (nudges 192
     and 193). Each picture is said plainly to be that step's, with what the pilot had that it
     has not yet.
   - Nothing short of the pilot is called ready.
4. **The default view** switches when the whole is at least the pilot, on the owner's word then
   (nudge 191 (c)). Section 2 names the step after which it can be asked.

## 1. The words used

- **As the pilot:** the pilot's code carried; it draws the same in the same state.
- **Departs:** not the pilot's form. The reason and the nearest form follow.
- **The build's own:** not in the pilot. A test, a fallback, or a later word of the owner's.
- **The steps' numbers.** Steps 1, 1b and 2 are the lead's (step 2 is the seats' step: nudges
  170, 171 and 189). From step 3 on, the numbers are this plan's order of building. The
  presentation's own number is given beside each as P1 to P13 (P6 is "the sails held", P12 "the
  orbit"), since the nudges cite them so.

## 2. The steps in order

### To the pilot

| Step | What | The presentation's | The engine's part | State |
|---|---|---|---|---|
| 1 | The renderer made whole | P1 | none | at the gate, 0a384ff6 |
| 1b | The sail held by her masts; the key g | P6's core | none | built, 54731515 |
| 2 | The seats' step: each seat's picture and chart from its own ship; fault 93 and the payload test by value | nudge 170 | the server's painter; the log held to the readings' rule | planned: `Plan-Package135-Seats.md` at 5edfa2c, fault 93 at its head (47afba91) |
| 3 | The frame and the light: the pilot's eye and its sea filling the panel, the sun's light, her lanterns | P12's and P2's pilot parts | her lights served; the true sun served; her colours by the hour | |
| 4 | The guns' rounds and the night signals | P4's and P2's pilot parts | each gun's last fired tick and each round's moment; her signals served; a signal's guns fired by the game | |
| 5 | The cloth | P5's pilot part | none | |
| 6 | The ships in sight | P8 | the ships in sight in the snapshot, by the parity rule | |
| 7 | The coast | P9's pilot part | the pilot's piece served in her frame | |
| 8 | The seaway as the pilot drew it | P11's pilot part | the sea's trains carried and served | |
| 9 | The model's picture at the pilot's standard | P10's pilot part | none | |

**After step 9,** every switch the owner played is drawn at least as the pilot drew it. The
owner's word on the default view is asked then, with each step's pictures beside the pilot's.

Steps 3 to 9 come as four hashes: 3; 4 and 5; 6 and 7; 8 and 9 (below, "The steps as hashes").

### Beyond the pilot

| Step | What | The presentation's, and the words | The engine's part |
|---|---|---|---|
| 10 | The sky: the moon and the stars, the night eye, the clouds and the weather, the sleep's fade | P2's rest; nudges 166 and 169; note 4 | the moon and stars served; the night book in full |
| 11 | The smoke's standard: the bank, its life by the wind | P4's rest; nudges 173 to 175 | none (the game holding the smoke is booked later, nudge 175) |
| 12 | The shadows, grander: the smoke and the ships in sight casting; two depth passes | P3 | none |
| 13 | The damage drawn; the cloth, grander | nudge 176's page; P5's rest; V-g43 | what the page finds the state too coarse for, to the lead |
| 14 | The dangers and the marks; the land seen from the water | P9's rest; nudges 166 and 167 | the dangers and marks served in her frame |
| 15 | The picture's record and its arguments; the words for a station that reads none | P10's rest; notes 5, 6 and 8; V-g26, V-g33 | the record with the tool's words |
| 16 | The orbit, grander: touch, the eye kept out of her hull, the quarterdeck's eye and the glass | P12's rest; note 7 | none |
| 17 | The sea, grander: the near water in every view, her pitch, the spray, her wake | P11's rest | the ships in sight's motion |
| 18 | The spars' own diameters | P7; V-g23 | a field in the ship files, written by the generator |
| 19 | The roll's phase kept by the engine, and the gun captain's wait | P11's engine part; V-g29 | physics and combat: to the lead and the owner before a line is built |
| later | WebGPU's compute, where WebGL2 strains | P13 | |

**Why this order and not the presentation's:**
- **The pilot's part of each step comes first,** to reach the pilot soonest. The owner, V-g44b: "I
  will only make a final judgement when the intent is that it is up to the standard of the
  pilot."
- **P6's core was built as 1b** (nudge 191 (b)).
- **P12's pilot part, the orbit, moves to step 3.** Nudge 194's whole panel and the owner's
  "perspective" are the orbit's (sections 6 and 7).
- **Steps 18 and 19 are last** by the lead's rulings 6 and 4.

The order beyond the pilot is a proposal; the lead sizes it.

### The engine's part in steps 3 to 9: its size, and its risk under the true-position rule

Nudge 199 asks for this. "The rule" is nudge 165's as nudge 169 rewrote it: what is seen is
served in her frame (a bearing, a distance, an altitude from her). Never a stated place on the
globe: not her latitude or longitude, not her true run from where the game began, not a thing's
latitude and longitude, nor an offset from a point whose place the page holds.

Sizes are the plan's judgement against the pilot's own server code (`freesail/ui/pilot_ships.py`
at 409042f):
- **small:** under a hundred lines of the engine;
- **medium:** a few hundred;
- **large:** more, or a change to how the snapshot is built.

| Step | What the server newly serves | In whose frame | Size | Risk | What the payload test by value must then walk |
|---|---|---|---|---|---|
| 3 | Her lights and night signals as her locker holds them (the pilot's `own_lights`, `night_signals`, `_locker`). Her colours hauled down at sunset and hoisted at sunrise, served as the flags already are. The true sun's bearing and altitude. | Her own: words of her locker. The sun in her sky, from her true place. | small: the pilot's 80 lines moved into the snapshot; the sun's bearing worked beside `core/sun.py`'s elevation, at her true place | low for her lights and colours; **the sun: high** (below) | the lights' and signals' fields are words and her own flags; the sun's fields are a bearing and an altitude to a tenth, and nothing else of the sun (below) |
| 4 | Each gun's last fired tick and each round's moment in a broadside. A signal's guns as the game fired them (an engine change: the game fires them). | Her own: a tick, a gun's id, words. | medium: the round's moment kept by the battery; a signal's guns fired by the game, with the rules' tests | low | every new field is a tick, a gun's id or words; no place and no offset |
| 5 | Nothing | | none | none | step 2's test, as it stands |
| 6 | Each ship in sight: her place in her axes (ahead and to starboard, metres) and her range; her heading against hers; her heel, rig, guns, shot holes, colours, signals as flown, lights; her length and roll period for riding the sea | Hers: a ship's place only as from her | large: the pilot's 200 lines (`ships_in_sight`, `awake_snap`, `FarCopies`, `relative_place`) moved into the snapshot's helpers; the levels of detail by distance; the parity rule's declared list | **high** (below) | every field of every ship, for a latitude or longitude, a true run, an offset from a point the page holds, or words that name a place (below) |
| 7 | The coast's heights, as a grid in metres north and east of her, only what can be seen from her | Hers: north and east from her, in metres | medium: the server reads the source and serves the piece; the pilot served 16 lines (`coast_place`) and the page held the rest | **high** (below) | no latitude or longitude, no box, no step in degrees, no offset from a point the page holds (below) |
| 8 | Each train's height, period and bearing; her roll, heave and roll period; each train's phase at her middle, modulo a turn | Hers, and the water's: the phase by her way through the water | medium: the pilot's 170 lines (`SeaCarry`, `train_carried`, `own_sea`) moved into the engine's serving | **medium** (below) | no way over the ground, no run, no unwrapped phase; the same sea with a stream and without (below) |
| 9 | Nothing to the page. The painter (step 2) reads each hull's snapshot, which is a station's view | A station's: her own | none beyond step 2's painter | low | the painter's inputs, walked as a station's by step 2's test |

**The sun (step 3).** The owner's ruling stands: the sun is drawn truly (nudge 169, V-g40). The
lead's rule of precision is a bearing and altitude to a tenth of a degree, "so the picture is no
finer an instrument than her sextant". Two ways a place could still be given away:
- **A field worked from her true place that is not seen:** a clock time of the day's sunrise or
  sunset, local noon, an hour angle, or a sun worked in the page from a served latitude. Only the
  bearing and the altitude are served. The test fails on any other field of the sun.
- **The moment the served tenth changes.** The page holds the ship's time to the second
  (`ship_time`, the start meridian's mean time; the clock is `start + tick`, with no error). If
  the sun were served anew each tick, the tick on which the altitude turns from one tenth to the
  next marks the true altitude at the half-tenth, to the second. The sun climbs at most a quarter
  of a degree a minute, which is a quarter of a minute of arc a second. So the moment gives the
  altitude to under a minute of arc, finer than her sextant reads. Rounding alone does not keep
  the lead's purpose.

  The plan proposes that the sun is served anew once a game minute, on the minute. In a minute it
  moves no more than half its disc. The page eases between from the served values alone. A change
  then says only the minute. The lead's and the owner's to rule; nothing else of step 3 waits on
  it.

  The test steps the clock a second at a time through a minute and finds the served sun
  unchanged within it.

**Found while sizing the sun, not package 135's.** The summary's line "Sunrise 06:12, sunset
17:48" (`World.summary_lines` and `sun_times`, `freesail/core/world.py`) is worked at her true
latitude and easting. It is served to the player (`freesail/ui/server.py`) and to the model
captains (`freesail/agents/tools.py`). The middle of the two times is her local noon to half a
minute, which is her longitude to an eighth of a degree, before any sight is taken. It is a
forecast, not a thing seen, so under the rule as rewritten it states her place. It is the lead's
to weigh (section 10).

**The ships in sight (step 6).** Each is served at her true place from her, which the rule allows:
a ship seen is seen. The pilot's route served nothing else of a ship's place, but the snapshot's
helpers will reach further into the game, so the test walks every field:
- **No latitude or longitude.**
- **No offset from a point the page holds:** a ship's berth, port or anchorage, her destination,
  her route.
- **No words that name a place.** A ship's signals are served as she flies them, and their
  meaning is not (the lead's ruling 8). The pilot served each signal's book and meaning, and a
  signal's words can name a rendezvous. The test reads every string served of her for a place's
  name.
- **No id that keys a place.**
- **Only what is in sight,** within the distances at which each part can be made out (the lead's
  rules 1, 3 and 4).
- **The parity rule's declared list** (the lead's rule 6).

**The coast (step 7).** The pilot's page held the piece's box in latitude and longitude, and its
heights on a grid of a step in degrees (`step_deg`, 3 seconds of arc). The server served the
offset from her to its middle. Each of those gives her place:
- the box with the offset, by a sum;
- the grid in degrees alone: its east-west step in metres against its north-south step is the
  cosine of her latitude.

So the heights are resampled by the server onto a grid in metres, north and east of her, with no
box, no degrees and no point of the globe. Only what can be seen from the water within the served
visibility is served (nudge 166's rule, in full at step 14). The test walks for each of these.

Matching the land to the chart is navigation by the land. It is the player's to do (the rule's
point 2; V-g26).

**The sea (step 8).** The pilot served two things that give a place by a sum:
- **Her way over the ground** (`run_ms`, `_ground_way`): her headway and leeway with the
  stream's set. Summed, it is her true run, and it gives the set and drift that her reckoning
  lacks.
- **The trains' sums** `p` and `q` along that way: unwrapped, they are her run along each train's
  bearing.

The step serves neither. Each train's phase at her middle is served modulo a turn. It is carried
by her way through the water, not over the ground. A phase served modulo a turn is still
unwrapped by a page that asks often, so what it is carried by matters.

The waves ride the water, as a stream carries them. So the drawn sea passes her at her way
through the water, which the snapshot already serves (`speed_through_water`, `leeway`, with her
heading). The served phases then hold nothing the page could not sum for itself. This departs from
the pilot's `_ground_way`, and is truer: the pilot's waves slid by the stream's set.

The test runs the same ship twice, in a stream of a knot and in none. At the same tick it finds
the served sea the same in each, and no field that tracks her run over the ground.

### The steps as hashes

Seven gates would be seven cloud runs and fourteen readings. The plan proposes four, each gated
as one by the lead. Each step in a pair keeps its own part of the report: its unit count against
the pilot (section 8), its pictures beside the pilot's, and its departures named.

| Hash | Steps | Why together |
|---|---|---|
| A | 3 alone | The frame every later step is seen in: the orbit, the placing in every shader, the light, the lamps. Its engine part, the sun, needs a ruling of its own (above). |
| B | 4 and 5 | The cloth needs nothing of the engine. Both carry what moves in the frame loop by the game's clock: the smoke, the flashes, the signals' lights, and the flags as cloth. So both extend step 3's test of the clock's audit (V-g18), and the signals by night and the hoist of flags by day go to the owner together. |
| C | 6 and 7 | One design of "only what is in sight, served from her" and one payload test for it, read once. The pilot built them together, (e) with V-g17, on one route. The risk of the whole plan is here, so the lead reads it as one. |
| D | 8 and 9 | The model's picture needs nothing of the engine beyond step 2's painter. Its standard is the pilot's picture, which draws every part with its switch on, the seaway, the ships in sight and the coast among them (`pilotPictureGL`). So the picture comes with the last of what it draws. The owner's word on the default view follows this hash. |

Four gates are four cloud runs and eight readings. A fewer still, 8 and 9 with C, would make the
largest hash larger at the place of the most risk, so the plan does not propose it. Step 2, the
seats' step, stays a gate of its own before A: the payload test by value that every later hash
extends is built there.

## 3. Each step

### Step 1: the renderer made whole (at the gate)

- **Carries** the pilot's renderer for her alone in the fixed view, with the sun's light and her
  shadows on herself: 60 of the pilot's units as they stood (section 8).
- **The build's own,** P1's list: the dashes; the words under the pointer (note 3); a lost
  context; the strokes instanced; her hull kept from one snapshot to the next; her hull laid from
  her stations; the depth checker and the pictures as tests; the caption in a band above the view
  (the lead's ruling 9); note 29.
- **Departs:**
  - **The sun.** The pilot worked it from her reckoning's latitude and `ship.x`, which on the plane
    is her true run. Step 1's stand-in reads her reckoning alone (`sunStandIn`): the payload rule.
    The nearest is the same `sunAt`. The served true sun replaces it in step 3.
  - **The parts not yet drawn** were cut from the pilot's shaders and `draw` (section 8's twenty).
    Each returns as the pilot's text in its step.

### Step 1b: the sail held, and the key g (built)

- **Carries** the pilot's `opts.aback`, always on: `sparStops`, `sparRadii`, `segmentHit`,
  `edgeDistance`, `rim`, and `pressed`, whose body is the pilot's in `pressedBy` with `wide`
  false. The backed tint is dropped under the press, as the pilot dropped it (V-g22).
- **Departs, measured:** the press is laid again widened only where the pilot's leaves a mast
  through the cloth. That happens on a raked fore mast before a plumb course, and on a lateen's
  mast that crosses its sail on the diagonal (1b's report and TuningNotes). Everywhere else the
  cloth is the pilot's to the micrometre.
- **Departs, by nudge 191 (d):** the pilot bound g on every page. Until the default switches it is
  live only on a page opened with `?view=webgl`, so no player falls into a partial view. Then it
  is as the pilot.
- **Today's view keeps its own aback and tint** (the lead's ruling 5). P6's "moved into the
  projection's belly for both views" is read that way.
- **Left for later steps:** the mizen sheet led to its held clew (step 5); the tops, crosstrees
  and caps holding the cloth once drawn, and P6's two placements at a topsail's foot (step 18).

### Step 2: the seats' step (the lead's)

- **Its plan** is `docs/design/Plan-Package135-Seats.md` at 5edfa2c on the pilot's branch, with
  nudge 171's six words and fault 93 at its head (47afba91, on the package's branch).
- **The pilot has no part in it.** The pilot painted every picture in the player's page. The
  server's painter is the build's own (nudge 171), and step 9's picture is painted in it.
- **With it, fault 93 and the payload test by value** (nudges 189 and 193, item 1): the log held
  to the readings' rule. The test catches a mark's true distance and bearing anywhere the page is
  sent (the hello's log and marks, `/api/log`, any message), against the truth the test computes,
  not by a key's name. Each later step's served fields join that test.
- **And nudge 193's item 9:** two assertions on the plain page (the canvas hidden, g dead) in
  `tests/test_pictures.py`'s served game, in the fast tier. This step moves that file anyway.

### Step 3: the frame and the light

This is the step that brings nudge 194's whole panel and the owner's "perspective" (sections 6 and
7).
- **Carries from the pilot's `client/shipgl.js`:**
  - **the eye:** `orbitOf` and the lines of `ORBIT_FOV`, `ORBIT_LOW_M` and `ORBIT_NEAR_M`;
  - **the orbit's sea:** `ORBIT_SEA_VS`, `ORBIT_SEA_FS`, `SLOPE2` (the sun's glitter by the wind,
    and its disc), and `SEA_SHADE` (her shadow on the sea);
  - **the placing in every shader, back to the pilot's text:** `COMMON` (`world`, `turned`,
    `onEye`, the eye's `place` and `culled`), `FILL_VS`, `SHADOW_VS`, and the placing in
    `STROKE_VS` and `ROD_VS`. Step 1's instanced segments, dashes and `uNumShift` are kept;
  - **her lanterns:** `lanternsOf`, `rigOf`, `LAMP_VS`, `LAMP_FS`, and the lines of
    `LANTERN_ABOVE_RAIL_M`, `LAMP_K` and `LAMP_COLOUR`; with `lightOf`'s lamps, and the lamps and
    haze in `FS`, `SEA_VS` and `SEA_FS`;
  - **`draw`'s and `render`'s branches** for the orbit, its sea, the lamps and the haze, as the
    pilot's text.
- **Carries from the pilot's `client/app.js`:**
  - `orbitHome`, `holdBearing`, `orbitControls` (the drag, the wheel, the double-click) and the
    keys O and w;
  - `sunOf` (`&sun=`), `herLanterns` and `&lanterns=` with the key y, and `hazeOf`;
  - `gameNow` and the frame loop for what moves (`clothFrame`, `startCloth`);
  - the keys u and h.
- **The eye when the view opens departs, in its default only.** The pilot opened in the fixed
  view unless `&orbit=1` was given. The owner played it on, and nudge 194 asks for the frame it
  gave. So the view opens in the pilot's orbit at home, and the key O gives the fixed view and
  back, as the pilot's O did.
- **The fixed view's sea** runs the panel's whole width, as the pilot's scene drew it with an eye
  (`view.eye`), not the box's width alone.
- **The build's own:** the view is drawn anew when the panel's size changes. The pilot waited for
  the next tick or frame.
- **The engine's part,** each under the payload test by value:
  - **her lights served in the snapshot** beside her flags (the lead's ruling 4), in place of the
    pilot's route (`own_lights` in `freesail/ui/pilot_ships.py`);
  - **her colours** hauled down at sunset and hoisted at sunrise, shown by night only by order (the
    lead's ruling 3). The view draws what is served, as the pilot did;
  - **the true sun served:** its bearing and altitude from her true place, in her frame, to a
    tenth of a degree (nudge 169, V-g40). The stand-in goes. The pilot's `sunAt` stays, as it
    stood, for the tests' days;
  - **served anew once a game minute,** if the lead and the owner rule it: the moment a tenth
    changes would otherwise give the sun's altitude finer than her sextant (section 2, "The
    sun").
- **Mended with it** (1b's findings):
  - the shadow's acne where her strips meet: a lift that grows as her face turns from the sun,
    its picture beside the pilot's;
  - the figures' pass read at the picture's samples, weighed and its cost measured (the jib and
    the fore topmast staysail).
- **Fault 86's bows and the polacre's wale** (nudge 184): their pictures go to the owner with this
  step's, in both views, since this is the first frame like the pilot's. A mend, if the owner's
  choice needs one, is a hash of today's view (section 10).
- **Its tests:**
  - sea and sky to the canvas's edges at three panel shapes;
  - her lanterns as served: each served light drawn, and none other;
  - the orbit's controls;
  - what moves steps by the game's clock and stands still while the clock is held (V-g18's
    audit, as a test);
  - the payload test.
- **Its pictures:** the frigate under plain sail by day, the orbit low on her beam; the same at
  dusk; and by night with her top lights.

### Step 4: the guns' rounds and the night signals

- **Carries from the pilot's `client/shipgl.js`:**
  - **the rounds:** `smokeOf`, `packed`, `SMOKE_VS`, `SMOKE_FS`, the lines of `FLASH_K`,
    `FLASH_COLOUR`, `SMOKE_PER_ROUND`, `SMOKE_RISE`, `SMOKE_SWELL_M` and `SMOKE_ALPHA`, the
    flashes in `FS`, `draw`'s smoke and flashes, and `shadowPass`'s shadows on the smoke;
  - **the night signals:** `nightShow`, `signalPlaceOf`, `signalLampsOf`, `quarterOf`, `hashOf`,
    `signalFlashesOf`, `signalSmokeOf`, and the lines from `SIGNAL_GUN_S` to `ROCKET_COLOUR`.
- **Carries from the pilot's `client/app.js`:** `ripple`, `flashesOf`, `airDrift`, `smokeIn`, and
  her own `flashesFor`, `roundsFor`, `nightOfShip` and `nightIn`; the pilot's changes to
  `noteAction` and `actionFrame`; the keys f and s.
- **Departs: each round from the state.** The pilot knew her rounds by the page's watching, so a
  fresh page drew none of a broadside. Each gun's last fired tick and each round's moment are
  served (the lead's ruling 4). The nearest is the same ripple, each round at its served moment.
- **Departs: a signal's guns.** The pilot drew them from the signal's words. The game fires them
  (the lead's ruling 4), and what is drawn is what the game fired. Her night signals are served in
  the snapshot, in place of the pilot's route.
- **Her smoke stays in the world's frame,** as the pilot's did. Note 9, for the ships in sight, is
  step 6's.
- **Its tests:** a round's flash and smoke from the state alone on a fresh page; a signal's
  lanterns, rocket and false fire from the served signal; the payload test.
- **Its pictures:** the presentation's pose 2, her broadside (without the roll), and pose 3, her
  signals by night.

### Step 5: the cloth

- **Carries from the pilot's `client/shipgl.js`:** `clothTemplate`, `laidFill`, `laidStroke`,
  `onCloth`, `clipToCell`, `splitAtCells`, `clothNew`, `clothStep`, `clothOf`, the lines of
  `CLOTH_CELLS`, `CLOTH_KG_M2` and `CLOTH_WAVES`, and `meshOf`'s `noFlags`.
- **Carries from the pilot's `client/app.js`:** `clothIn`, the frame loop's cloth, and the key b.
- **As the pilot,** on the game's clock (V-g18).
- **The mizen sheet** is led to its held clew (1b's open item), in the WebGL view alone.
- **Its tests:**
  - the pilot's V-g24 check (`tools/pilot_flags_check.py`: her served flags drawn under every
    combination of the parts), made a committed test;
  - the cloth stands still while the clock is held.
- **Its pictures:** her ensign and pendant in a breeze from her quarter; a hoist of signal flags.

### Step 6: the ships in sight

- **Carries from the pilot's `client/shipgl.js`:** `intoHers` and `spanOf`; the ships in sight in
  `draw`, `render` and `shadowPass`; their lanterns in `lightOf`.
- **Carries from the pilot's `client/app.js`:** `shipsIn`, `othersFlashes`, `othersRounds` and
  `othersAlive`; `flashesFor`, `roundsFor` and `nightOfShip` for a ship in sight; the key e.
- **Departs: served in the game's snapshot,** not on the pilot's route (`askShips` and `takeShips`
  then ask nothing):
  - only what is in sight, as far as it is in sight (the lead's rules 1, 3 and 4);
  - the parity rule: the captains are given what the view shows, or the parity test takes a
    declared list of what the view alone shows (the lead's rule 6);
  - the pilot's reading of each ship (`ships_in_sight`, `awake_snap`, `FarCopies`) moved into the
    snapshot's helpers or `queries`.
- **Departs: her signals' meaning.** A ship in sight's flags and signals are drawn as she flies
  them, within the distance at which they can be made out. Their meaning is not served (the lead's
  ruling 8); the pilot served each signal's book and meaning.
- **Departs: the scene's stand-ins** (`strangersOf`, `&scene=1`, the key k). A far sail is drawn
  as herself at her true place, with a level of detail by distance, not as her own hull at the
  lookout's estimate (the lead's rule 1). The nearest is the scene's far, hazed hull, as the
  farthest level.
- **Not carried: `sketchOf`** (`&sketch=`), a copy of her at a set place, the second experiment's
  pose tool. The step's test poses take its place.
- **The owner's note 9** (nudge 173): every ship's smoke in the world's frame. A test holds that a
  ship in sight's smoke does not move when she rolls.
- **Its tests:** a ship made out is drawn where she truly lies; one not in sight is not served; the
  payload test by value.
- **Its pictures:** the presentation's pose 1, with the brig-sloop on her beam and the merchant
  brig a mile off; pose 6, a ship between the eye and her.

### Step 7: the coast

- **Carries from the pilot's `client/shipgl.js`:** `coastMeshOf`, `coastPlace`, the lines of
  `LAND_COLOUR` and `EARTH_R_M` (the earth's curve and the navigator's refraction), and the coast
  in `draw`. From `client/app.js`: `coastOf` and the key c. The pilot's piece off Cartagena.
- **Departs: served in her frame.** The pilot's page held the piece's box in latitude and
  longitude and placed it from her reckoning (`coastPlace(here)`). That is a place had by a sum
  (the lead's rule 3). The piece's heights are served on a grid in metres north and east of
  her, with no latitude or longitude, and only as far as they are in sight. The pilot's grid in
  degrees is not served: its east-west step against its north-south gives her latitude (section
  2, "The coast"). The nearest is the same mesh and the same drawing.
- **The source's licence** goes with its notice into the chart's manifest and the about text (the
  lead's ruling 7).
- **Its tests:** the coast at its true place from her; the payload test, with no offset from a
  point whose place the page holds.
- **Its pictures:** the presentation's pose 1, the hills behind her.

### Step 8: the seaway as the pilot drew it

- **Carries from the pilot's `client/shipgl.js`:** `wavesOf`, `responseOf`, `sigOf`, `seawayOf`,
  `trainsAt`, `motionServedAt`, `stateAt`, `motionAt`, `herAt`, `seawayAt`, `ridingAt`,
  `nextRoll`, the lines from `SEA_N` to `SEA_MARCH`, and the waves in `ORBIT_SEA_FS`.
- **Carries from the pilot's `client/app.js`:** `seawayOf`, `seawayNow`, `ridden`, `rollOrderOf`,
  `sideOf`, the pilot's changes to `onSnapshot`, and the key v.
- **Departs: the trains served as phases.** The pilot carried the trains on its own route
  (`SeaCarry`). That carry moves into the engine's serving, and each train is served by its phase
  at her middle, modulo a turn. The pilot's sums along her way (`p`, `q`) gave her run by a sum (the
  presentation's P8; the lead's rule 3). The nearest is the same waves, fixed in the water as she
  sails through them.
- **Departs: carried by her way through the water,** not over the ground. Her way over the ground
  (`run_ms`, `_ground_way`) is not served: summed, it is her true run, and it gives the stream's
  set. The waves ride the water, so the drawn sea passes her at her way through it, which the
  snapshot serves already (section 2, "The sea"). The pilot's waves slid by the stream's set.
- **Departs: her rounds on the named roll** (`rolledTick`, `placeAgain`, `rolled`, `rollShare`).
  The pilot drew a round later than the game fired it, to show V-g29. The picture and the game
  must not part, so a round is drawn at its served moment until step 19 makes the gun captain
  wait. The nearest is the drawn roll, as the pilot's.
- **Its tests:**
  - the pilot's sea check (`tools/pilot_sea_check.py` and `.js`: no jump between askings, V-g36),
    made a committed test;
  - the same sea served in a stream and in none;
  - the payload test.
- **Its pictures:** the presentation's pose 1, whole.

### Step 9: the model's picture at the pilot's standard

- **Carries from the pilot's `client/app.js`:** `pilotPictureGL`, `rippledOf`,
  `pilotPictureDrawn` and `composedPicture`, with `PICTURE_SS` and `PICTURE_SHADOW_PX`; the
  pilot's changes to `shipPicture` and `picture`; `&picture=pilot`, `&pss=` and `&pshadow=`.
- **Departs: painted by the server's painter** (step 2) from each hull's own snapshot, not in the
  player's page (nudge 171; the lead's rule 5). The painter is given what it draws with the request
  and asks no route under the door's lock (V-g39). The nearest is the same drawing code in the
  painter's page.
- **Departs: its frame, by the lead's ruling 9:**
  - a signal still alive is taken into the frame in one step and held until its last star is out;
  - a ship between the eye and her is drawn where she is, and the caption says she lies between;
  - the caption has its own band, as step 1's has.
- **Today's picture stays the fallback** (the lead's ruling 1).
- **Its tests:**
  - the same state gives the same bytes on a fresh painter (the pilot's measures of (f), as
    tests);
  - the day's and dusk's floors (the lead's ruling 3);
  - within V-g28's budget, 1.5 s.
- **Then the owner's word on the default view** (section 2).

### Step 10: the sky

- **The moon and the stars** from the almanac at her true place, served in her frame to a tenth of
  a degree (nudge 169).
- **The night eye** (V-g32), in the view and the picture alike.
- **The twilight's light** down to 18° below (P2; the pilot's ends at 7°).
- **The sky from the simulation** (nudge 166, 4): the clouds from the weather the game holds, and
  rain, haze, fog and a squall coming, as the log says them.
- **Each light's own colour** on the faces.
- **The night book in full:** the 1799 book's figures, the places each book gives its lights, the
  lanterns hoisted in the time the game gives a hoist, the fog signals kept and served, and a
  rocket's true height.
- **Note 4's sleep fade:** a dark starry fade while the player sleeps.
- A mark's light by night comes with step 14's marks.

### Step 11: the smoke's standard

- **Nudges 174 and 175.** Step 4's smoke, the pilot's, is its floor. Each gun's smoke hangs where
  it was made and thins by the wind; many rounds gather into a bank that hides what is behind it
  by its thickness. The picture alone tells a light-air action from a working breeze's. Its cost
  is measured at a long action's worst.
- **The drawing alone:** its report names where the smoke hides what the game still sees.
- **With P4's rest:** the puffs placed on the card and left in the world's frame as she turns; a
  false fire's smoke as one stream.

### Step 12: the shadows, grander

- P3: the smoke and the ships in sight casting, and the far and the near in two depth passes.

### Step 13: the damage drawn, and the cloth, grander

- **The page first:** "the damage drawn" (nudge 176), a document on the pilot's branch, written
  before this step is planned. It gives the damage state by part, the drawing proposed from the
  state alone, where the state is too coarse, the ships in sight's damage, and the cost.
- **The cloth, grander** (P5): its collisions with its staff and the rigging, its weight down the
  true vertical as she heels, and its steps in a worker.
- **A sail flapping** only from a state the game holds (V-g43).

### Step 14: the dangers and the marks

- **Nudges 166 and 167:**
  - the dangers first (a rock awash, a rock above water, a reef or ledge breaking, a bank that
    dries, a wreck), with water breaking where the game has it so;
  - the marks as stand-ins, each of its kind, at its true place and height, a mark's light by
    night with them;
  - the land's heights built for what can be seen from the water.
- **The format owed to the chart session,** in the report as soon as the step fixes it; with it,
  the proposal for a land cell that holds Teide (the lead's ruling 7).
- **Served in her frame,** only what is in sight.

### Step 15: the picture's record and its arguments

- The record of what it drew, returned with the tool's words. The night test is on that record
  (the lead's ruling 3).
- The arguments: a facing, a height, a zoom, the coast and the ships shown, and the light a choice
  as the key u is (V-g33).
- Note 6 (a mark from the deck at head height, at a glass's zoom), note 5 (a picture primed for a
  moment to come) and note 8 (an action camera, costed in a station's context).
- The words for a station that reads no pictures (the lead's rule 6, V-g26), with the owner.

### Step 16: the orbit, grander

- Touch: a pinch, and a drag with two fingers.
- Her hull and rig kept out of the eye's way when it comes close.
- Note 7: the eye on the quarterdeck with a fixed pan, and the glass at two powers on the wheel.

### Step 17: the sea, grander

- An FFT ocean or a baked tile of heights and normals; Gerstner's sharper crests.
- The fixed view drawing the near water, so her heave and waterline are drawn in every view.
- Her pitch through the shaders, the bounds and the shadows.
- The bow spray, her wake from her track, and a foam line at the hull.
- The ships in sight's motion served as hers is, and her boat in tow by its own table.

### Step 18: the spars' own diameters

- As P7: the sources chosen with the owner (V-g23), a field the loader reads and the generator
  writes, every generated file regenerated byte for byte, and the pilot's rule where none is
  given.
- With it: the tops, crosstrees and caps holding the cloth, and P6's two placements at a
  topsail's foot looked at again.

### Step 19: the roll's phase and the gun captain's wait

- Physics and combat (the lead's ruling 4). The step's builder states first the equation and its
  source, its cost a tick, and what it does to a round's aim. The lead brings that to the owner
  before a line is built.
- Then her rounds are drawn on the named roll as the pilot drew them (`rolledTick` and its fellows,
  held since step 8).

### Later: WebGPU

- P13: the smoke's sort, the cloth's steps and collisions, many lights, the FFT sea, and draws
  made on the card, where WebGL2 strains.

## 4. Switch by switch

Every part is on in the view, as the owner played the pilot with every switch on. The pilot's
switch and key for a part stay, to turn it off and on for a comparison. Like g, they are live only
on a page opened with `?view=webgl` until the default switches. Whether testers keep them after
that is the lead's to rule.

| Switch (key) | The pilot's (file: units) | As the pilot, or departs | Step | The owner's later words |
|---|---|---|---|---|
| `?view=webgl` (g) | `app.js`: `drawShipGL`, `init`, `drawShip`; `shipgl.js`: `render`, `draw`, `meshOf` | as the pilot, made whole; g departs until the default switches (nudge 191 (d)) | 1, 1b | the default on the owner's word (191 (c)) |
| `&light=1` (u) | `shipgl.js`: `sunAt`, `lightOf`, `FS`, `SEA_FS`; `app.js`: `sunVector` | as the pilot; the sun departs, a stand-in (step 1) then served (step 3); u returns in step 3 | 1, 3 | the true sun (V-g40, step 3); the moon, the stars, the night eye, the sky (step 10) |
| `&sun=AZ,ALT` | `app.js`: `sunOf` | as the pilot, for poses | 3 | |
| `&lanterns=` (y) | `shipgl.js`: `lanternsOf`, `rigOf`, the lamps; `app.js`: `herLanterns` | as the pilot; her lights served in the snapshot, not on the pilot's route | 3 | a mark's light (steps 10 and 14) |
| `&shadow=1` (h) | `shipgl.js`: `shadowPass`, `shadowOf`, `shadowUniforms`, `rodQuads`, `SHADOWED`, `SHADOW_VS`, `SHADOW_FS` | as the pilot: on herself (step 1), on the orbit's sea (step 3), on the smoke (step 4); h returns in step 3; the acne mended in step 3 | 1, 3, 4 | grander (step 12) |
| `&orbit=1`, `&orbit=world` (O; w) | `shipgl.js`: `orbitOf`, the `ORBIT_*` lines, `ORBIT_SEA_VS`, `ORBIT_SEA_FS`, `COMMON`; `app.js`: `orbitHome`, `holdBearing`, `orbitControls` | as the pilot; departs in its default: on when the view opens | 3 | the whole panel (nudge 194); perspective (nudge 192); touch and the quarterdeck's eye (step 16) |
| `&ships=1` (e) | `shipgl.js`: `intoHers`, `spanOf`, the others in `draw`; `app.js`: `askShips`, `takeShips`, `shipsIn`, `othersFlashes`, `othersRounds`, `othersAlive`; `freesail/ui/pilot_ships.py` | departs: served in the snapshot, in sight only, by the parity rule; a signal's meaning not served | 6 | note 9; their damage (step 13) |
| `&scene=1` (k) | `app.js`: `strangersOf` | departs: not carried; a far sail drawn as herself at her true place, the scene's hull the farthest level | 6 | |
| `&sketch=` | `app.js`: `sketchOf` | not carried: a pose tool, replaced by the step's test poses | 6 | |
| `&coast=1` (c) | `shipgl.js`: `coastMeshOf`, `coastPlace`, `LAND_COLOUR`, `EARTH_R_M`; `app.js`: `coastOf`; `client/coast-cartagena.json` | departs: served in her frame | 7 | the dangers and the marks (step 14) |
| `&flash=1` (f) | `shipgl.js`: the `FLASH_*` lines, the flashes in `FS`; `app.js`: `flashesOf`, `ripple`, `noteAction`, `actionFrame` | as the pilot; each round at its served moment | 4 | |
| `&smoke=1` (s) | `shipgl.js`: the `SMOKE_*` lines, `smokeOf`, `packed`, `SMOKE_VS`, `SMOKE_FS`; `app.js`: `smokeIn`, `airDrift` | as the pilot | 4 | the smoke's standard (step 11); note 9 (step 6) |
| `&cloth=1` (b) | `shipgl.js`: `clothTemplate`, `clothNew`, `clothStep`, `clothOf`, `laidFill`, `laidStroke`, `onCloth`, `clipToCell`, `splitAtCells`; `app.js`: `clothIn`, `clothFrame`, `startCloth`, `gameNow` | as the pilot | 5 (the loop and the clock in step 3) | V-g43; grander (step 13) |
| `&aback=1` (a) | `shipgl.js`: `sparStops`, `sparRadii`, `pressed`, the `ABACK_*` constants | as the pilot, always on; widened only where the pilot's press fails | 1b | |
| `&sea=1` (v) | `shipgl.js`: `seawayOf`, `wavesOf` and the seaway's units; `app.js`: `seawayOf`, `seawayNow`, `ridden`, `rollOrderOf`, `sideOf`, `rolledTick`, `placeAgain`, `rolled`, `rollShare` | as the pilot, the trains served as phases; the rounds on the roll wait for step 19 | 8, 19 | grander (step 17) |
| `&picture=pilot` (`&pss=`, `&pshadow=`) | `app.js`: `pilotPictureGL`, `rippledOf`, `pilotPictureDrawn`, `composedPicture`, `shipPicture`, `picture` | departs: the server's painter; the frame by the lead's ruling 9 | 9 | the record and the arguments (step 15); notes 5, 6 and 8 |
| `&facing=` ([, ], \\) | today's view's own | as the pilot | 1 | |

## 5. What the pilot drew with no switch

| What the pilot drew | Its code | As the pilot, or departs | Step |
|---|---|---|---|
| The depth buffer in place of the painter's order | `shipgl.js`: `render`, `draw`, `compile`, `depthTexture` | as the pilot | 1 |
| A sail as the Coons patch of its curved edges | `coons`, `sampled`, `edgesOf`, `onEdge`, `trianglesOf`, `gridNormal`, `newell` | as the pilot | 1 |
| Her hull from her strips' outlines | `meshOf`, `earClip`, `clipFlat`, `simple`, `unfolded` | departs, by P1: her side laid from her stations as `freesail/ship/form.py` lays it; the pilot's for her flat figures | 1 |
| Her masts and spars as rods at their widths | `ROD_VS`, `rodQuads`, `sparRadii` | as the pilot; instanced (P1) | 1 |
| Her lines as strokes | `STROKE_VS` | departs, by P1: one instance a segment, with the stylesheet's dashes | 1 |
| Her flags flat, with the cloth off | `meshOf` | as the pilot | 1 |
| The figures' numbers in a pass of their own | `draw` | as the pilot; read for the words under the pointer (note 3) | 1 |
| The caption, the SVG's under the canvas | `app.js`: `drawShipGL` | departs, by the lead's ruling 9: a band of its own above the view | 1 |
| The SVG's sky and sea under the canvas | `app.js`; `client/shipview.js` | as the pilot in the fixed view; the sea's band the panel's width in step 3 | 1, 3 |
| The canvas over the SVG's box at the pixel ratio | `app.js`: `drawShipGL` | as the pilot; drawn anew on a resize in step 3 | 1, 3 |
| The SVG's flashes and smoke under the canvas, with f and s off | `app.js` | as the pilot until step 4 | 1 |
| The rounds' ripple, kept whatever the switches, for the picture | `app.js`: `ripple`, `noteAction` | as the pilot | 4 |
| The page's clock eased in the WebGL view, today's view keeping its clamp | `app.js`: `gameNow` | as the pilot (the lead's (b)) | 3 |
| The night signals, with the light, the flashes or the smoke on | `shipgl.js`: `nightShow` and its fellows; `app.js`: `nightIn` | as the pilot; the signal's guns as the game fires them | 4 |
| The backed tint dropped under the press | `meshOf`'s styles | as the pilot | 1b |
| The sky by the hour behind the picture | `app.js`: `composedPicture` | as the pilot | 9 |

## 6. "Evocative detail, lighting, and perspective" (nudge 192)

- **Perspective.** In the pilot this was the orbit's lens: 40° of view, the eye on the view's
  bearing and raised 4° above the level of her middle, at 0.7 of the distance at which she fills
  the view from any bearing. With the coast drawn, far things lay on the earth's curve with the
  navigator's refraction (`uCurve`, `EARTH_R_M`); the scene had an eye 400 m off. Step 1's view
  is the fixed, level, orthographic one. **Brought by step 3** (the lens) and step 7 (the curve,
  with the coast).
- **The sea.** In the pilot this was the orbit's sea (`ORBIT_SEA_FS`):
  - the sea to the horizon;
  - the sun's glitter spread by the wind's slopes (Cox and Munk), and the sun's disc;
  - the haze toward the horizon by the served visibility;
  - her lanterns on the water, and her shadow on it;
  - with `&sea=1`, the served waves, whitecaps on their crests from 5.5 m/s of wind, and her roll
    and heave on them.

  Step 1 has the SVG's flat band. **Brought by step 3** (the orbit's sea) and step 8 (the waves).
- **The light and the shadows.** In the pilot:
  - the sun by her clock, and the sky and the sea by its height (`sunAt`, `lightOf`);
  - her faces lit, and the sun through her cloth (`TRANSMIT`);
  - the shadows of her hull, masts, spars and sails on one another (a 2,048-pixel map), on the
    smoke and on the orbit's sea;
  - her lanterns by night.

  Step 1 carries the sun's light and her shadows on herself as the pilot's. **The rest is brought
  by step 3** (her lanterns, the haze, her shadow on the sea) and step 4 (the flashes lighting
  her, the smoke, the night signals).
- **The cloth.** In the pilot, her flags as cloth in the apparent wind on the game's clock, and her
  sails held. 1b brought the sails held; step 5 brings the flags.
- **Detail:** the ships in sight as themselves (step 6), the coast with its heights (step 7), the
  flashes and the smoke, and the night signals (step 4).

## 7. The whole panel (nudge 194)

**What the pilot did:**
- **Its canvas lay over the SVG view's box,** which fills the panel below its head (`#ship-view`:
  `flex: 1`, the panel's width and height). Its buffer was that box at the pixel ratio, set at
  each draw and made anew only when the size changed (`drawShipGL`).
- **It drew nothing anew on the window's resize.** The next snapshot or the next frame of what
  moved (the orbit, the cloth, the night signals, the seaway) took the new size.
- **In the fixed view** (no orbit and no scene) it fitted her to the box as the SVG does: the
  lesser of the two scales, centred. The sea's band was the box's width alone (`draw`, the sea's
  `uRect`), with the SVG's sky behind. That is step 1's look: in a wide panel she is small, and the
  sea a band in the middle.
- **In the orbit,** as the owner played it, the frame was the lens's: the sea to the horizon across
  the whole canvas, the sky above it, and she filling the frame at home.
- **In the scene** (an eye 400 m off), the sea's band ran the canvas's whole width.

**So the whole panel is the orbit's, and it comes in step 3:**
- the view opens in the pilot's orbit at home, and the key O gives the fixed view and back;
- the fixed view's sea runs the panel's whole width, as the pilot's scene drew it;
- the view is drawn anew when the panel's size changes (the build's own);
- a test holds sea and sky to the canvas's edges at three panel shapes (wide, square and tall),
  with her bounds inside the frame at each.

## 8. Step 1's `client/shipgl.js` against the pilot's, unit by unit (V-g45, item 3)

Counted at 1b (54731515) against the pilot (409042f), by each file's top-level units: a function,
a shader, or a line of constants named by its first. The pilot's file has 160 units in 3,267
lines; 1b's has 2,038 lines (step 1's 1,592).

| | Units |
|---|---|
| Carried as they stood | 60 |
| Carried with its one measured departure (`pressed`, 1b) | 1 |
| Rewritten by step 1; each part comes back as the pilot's text in its step | 20 |
| Still to come, by step | 79 |
| The real build's own, not in the pilot | 26 |

1b moved three of the pilot's constants between lines (`ABACK_SHIFT` and `ROD_RADIUS` beside
`ABACK_ALONG` and `SPAR_RADIUS`), with their values as they stood. A count by line names alone
reads those as changed or missing; this count reads them as carried.

**Carried as they stood (60):** `NS`, `GRID`, `SPAR_RADIUS` (with the `ABACK_*` line),
`ABACK_SHIFT`, `ROD_RADIUS`, `MAST_RUNS`, `LAYER_M`, `HULL_LAYER`, `OUTLINE_LAYER`, `SPAR_LAYER`,
`FLAG_LAYER`, `SOLID`, `TRANSMIT`, `SHADOW_UNIT`, `P`, `styleCache`, `probe`, `parseColour`,
`classOf`, `sub`, `cross`, `edgesOf`, `onEdge`, `sampled`, `coons`, `earClip`, `areaOf`, `dot`,
`unfolded`, `simple`, `clipFlat`, `clipped`, `trianglesOf`, `newell`, `gridNormal`, `sparStops`,
`sparRadii`, `segmentHit`, `edgeDistance`, `rim`, `Grow`, `uprightAt`, `heeled`, `boundsOf`,
`viewBox`, `SHADOWED`, `SHADOW_FS`, `compile`, `depthTexture`, `release`, `rodQuads`,
`shadowUniforms`, `shadowOf`, `now`, `smooth`, `mix3`, `scale3`, `sunAt`, `shadowSerial`,
`available`.

**`pressed`:** the pilot's body is `pressedBy` with `wide` false, run first, and widened only where
`pressedShort` finds it short (step 1b).

**Rewritten by step 1 (20): why, and when each goes back:**

| Unit | Why step 1 rewrote it | Back to the pilot's form |
|---|---|---|
| `COMMON` | cut to the fixed view: the orbit's, the scene's and the other ships' placing (`world`, `turned`, `onEye`, the eye's divide, `uFrom`, `uUp`, `uClip`, `uCurve`, `uTurn`, `uAt`) not drawn; `uNumShift` (her kept hull) and `uPxPerM` (the dashes) added | the pilot's text whole in step 3, with step 1's two uniforms |
| `FILL_VS`, `SHADOW_VS` | `heelP` for `world`, with `COMMON`; `FILL_VS`'s outputs shared with the dashes (`VARYINGS`) | step 3 |
| `STROKE_VS`, `ROD_VS` | one instance a segment, with its dash (P1) | their placing in step 3; the instancing stays, P1's |
| `FS` | the lamps', the flashes' and the haze's terms not drawn | the lamps and the haze in step 3, the flashes in step 4 |
| `SEA_VS`, `SEA_FS` | her lamps on the sea's band, and the haze, not drawn | step 3 |
| `lightOf` | its `lamps` | step 3 |
| `SHADOW_PX` | its line's `SEA_SHADE` (her shadow on the orbit's sea) | step 3 |
| `contextOf` | the lamps', the smoke's and the orbit sea's programs not made; a lost context let go and taken up again (P1) | each program in its step; the lost context stays |
| `LAYOUT`, `bind`, `uploaded`, `FILL_FLOATS` | the strokes' and rods' instanced layouts (P1) | they stay; the pilot's buffers for the smoke and the ships in sight in steps 4 and 6 |
| `meshOf` | her hull laid from her stations and kept from one snapshot to the next, the strokes instanced (P1); her sails and flags laid as the pilot's (`laid`) | `noFlags` (the cloth) in step 5; the rest stays P1's |
| `styleOf` | the stylesheet's dashes read (P1): two lines added to the pilot's body | it stays |
| `draw` | her alone in the fixed view: the ships in sight, the coast, the orbit and its sea, the lamps, the flashes and the smoke not drawn | each branch as the pilot's text in its step: 3, 4, 6, 7 and 8 |
| `shadowPass` | her alone casting and taking | the smoke taking in step 4, the ships in sight in step 6 |
| `render` | its options for each part not taken | each in its step |

**Still to come (79), by step:**
- **Step 3 (14):** the lines of `ORBIT_FOV`, `ORBIT_LOW_M`, `ORBIT_NEAR_M`, `SLOPE2`,
  `LANTERN_ABOVE_RAIL_M`, `LAMP_K` and `LAMP_COLOUR`; `ORBIT_SEA_VS`, `ORBIT_SEA_FS`, `LAMP_VS`,
  `LAMP_FS`, `orbitOf`, `lanternsOf`, `rigOf`.
- **Step 4 (27):** the lines of `FLASH_K`, `FLASH_COLOUR`, `SMOKE_PER_ROUND`, `SMOKE_RISE`,
  `SMOKE_SWELL_M`, `SMOKE_ALPHA`, `SIGNAL_GUN_S`, `FALSE_FIRE_S`, `NUMBER_WORDS`, `NW`,
  `SIGNAL_PLACES`, `SIGNAL_GAP_M`, `ROCKET_STAR_MS`, `ROCKET_BURST_S`, `FALSE_FIRE_K` and
  `ROCKET_COLOUR`; `SMOKE_VS`, `SMOKE_FS`, `smokeOf`, `packed`, `nightShow`, `signalPlaceOf`,
  `signalLampsOf`, `quarterOf`, `hashOf`, `signalFlashesOf`, `signalSmokeOf`.
- **Step 5 (12):** the lines of `CLOTH_CELLS`, `CLOTH_KG_M2` and `CLOTH_WAVES`; `clothTemplate`,
  `laidFill`, `laidStroke`, `onCloth`, `clipToCell`, `splitAtCells`, `clothNew`, `clothStep`,
  `clothOf`.
- **Step 6 (2):** `intoHers`, `spanOf`.
- **Step 7 (4):** the lines of `LAND_COLOUR` and `EARTH_R_M`; `coastMeshOf`, `coastPlace`.
- **Step 8 (20):** the lines of `SEA_N`, `SWELL_N`, `MAX_WAVES`, `SEA_NODES`, `SEA_WEIGHTS`,
  `ROLL_DAMPING`, `ROLL_NAMED_SHARE` and `SEA_MARCH`; `wavesOf`, `responseOf`, `sigOf`,
  `seawayOf`, `trainsAt`, `motionServedAt`, `stateAt`, `motionAt`, `herAt`, `seawayAt`,
  `ridingAt`, `nextRoll`.

**The real build's own (26):**
- **her hull from her stations** (P1): `ruled`, `ruledTriangles`, `ruledKept`, `ruledOf`,
  `ruledNormals`;
- **the strokes instanced, with their dashes** (P1): `CORNERS`, `SEG_IN`, `SEG_BODY`, `VARYINGS`,
  `FILL_LAYOUT`, `SEG_LAYOUT`, `ROD_LAYOUT`;
- **the words under the pointer and the tests' passes** (P1, note 3): `wordsOf`, `HULL_WORDS`,
  `figureAt`, `passes`, `target`, `lastPass`, `viewOf`;
- **a lost context** (P1): `contexts`;
- **her sails and flags laid apart from her kept hull:** `laid`, the pilot's own lines from
  `meshOf`, laying the same triangles in the pilot's order;
- **the sail held** (1b): `pressedBy`, `pressedShort`, `ABACK_WITHIN`, `sailPatchOf`, `pressedOf`.

## 9. The pilot's client, file by file, against this plan

This is for the other hand (nudge 191 (a)): every file the pilot changed or added against its base
(ebba8e5c), and where each piece is in this plan. A piece this list misses is a hole in the plan.

### `client/shipgl.js` (new; 3,267 lines)

All 160 units are placed in section 8.

### `client/app.js` (2,205 lines against its base's 863)

**The switches in `init`, and the keys:** section 4.

**The base's functions the pilot changed:**

| Function | The pilot's change | Step |
|---|---|---|
| `init` | the switches, the keys, `orbitControls`, `startCloth` | 1 and 1b (the view and g); each part's switch and key in its step |
| `drawShip` | the WebGL view first, the SVG as the fallback | 1 |
| `onSnapshot` | `holdBearing`; asking the pilot's route | 3 (`holdBearing`); 6 (the ships in sight served) |
| `noteAction` | each fresh round through `ripple` and `rolled` | 4 (`ripple`); 19 (`rolled`) |
| `actionFrame` | frames while the WebGL's flashes or smoke are alive | 4 |
| `shipPicture`, `picture` | `&picture=pilot` | 9 |

**The pilot's new functions (43):**

| Function | What it does | Step |
|---|---|---|
| `drawShipGL` | the WebGL view's draw | 1 (rewritten); its branches back in steps 3, 4, 6, 7 and 8 |
| `sunVector` | the sun in her axes, from her reckoning and `ship.x` | 1, departs (`sunStandIn`); 3, the served sun |
| `sunOf` | `&sun=` | 3 |
| `herLanterns` | her lanterns' words: the override, else her served lights | 3 |
| `hazeOf` | the haze's reach by the served visibility | 3 |
| `orbitHome`, `holdBearing`, `orbitControls` | the orbit at home; held to the world (w); its drag, wheel and double-click | 3 |
| `gameNow` | the game's clock as drawn | 3 |
| `clothFrame`, `startCloth` | the frame loop for what moves: the cloth, the night signals, the sea | 3 (the loop); 5 (the cloth) |
| `ripple` | each round's time within the ripple, kept whatever the switches | 4 |
| `flashesOf` | the flashes alive now | 4 |
| `airDrift`, `smokeIn` | the rounds whose smoke may be alive, and the air's drift | 4 |
| `flashesFor`, `roundsFor` | a ship's flashes and rounds, hers or a ship in sight's | 4 (hers); 6 (the others') |
| `nightOfShip`, `nightIn` | the night signals now | 4 (hers); 6 (the others') |
| `clothIn` | the cloth's wind and clock | 5 |
| `askShips`, `takeShips` | the ships in sight asked of the pilot's route | 6, departs: served in the snapshot |
| `shipsIn` | each ship in sight's skeleton and mesh | 6 |
| `othersFlashes`, `othersRounds`, `othersAlive` | the ships in sight's rounds | 6 |
| `strangersOf` | the scene's stand-ins | 6, not carried (section 4) |
| `sketchOf` | `&sketch=` | 6, not carried (section 4) |
| `coastOf` | the coast's file and its place | 7, departs: served in her frame |
| `seawayOf`, `seawayNow` | the seaway from the served sea | 8 |
| `ridden` | the ships in sight riding the seaway | 8 |
| `rollOrderOf`, `sideOf` | the order to fire on the roll; a gun's side | 8 |
| `rolledTick`, `placeAgain`, `rolled`, `rollShare` | her rounds drawn on the named roll, and its measure | 19 (held from step 8) |
| `pilotPictureGL`, `rippledOf`, `pilotPictureDrawn`, `composedPicture` | the pilot's picture | 9 |
| `flagsDrawn` | V-g24's check of her flags under every combination | 5, as a committed test |

**The pilot's new constants and state:**

| Name | What it holds | Step |
|---|---|---|
| `glView` | the view's state: each part's switch and what it keeps between draws | 1; each part's fields in its step |
| `ORBIT_TILT`'s line | the orbit at home (4° up, 0.7 of the reach), and its turn and zoom per pixel | 3 |
| `CLOCK_LAG_S`'s line, `pageClock` | the game's clock as drawn, eased | 3 |
| `LANTERN_WORDS`, `LANTERN_TURN` | `&lanterns=` and the key y's turn | 3 |
| `SCENE_EYE_M`'s line | the eye 400 m off with the ships or the coast, the visibility when none is served, the stand-ins' count | 3 (the visibility, for the haze); 6 and 7 (the eye) |
| `RIPPLE_S` | a broadside's ripple | 4 |
| `nightKept` | the night signals' kept state | 4 |
| `CHECK_SWITCHES`, `CHECK_DIFFER` | V-g24's check | 5, as a committed test |
| `SHIPS_MAX`'s line | the ships in sight drawn, and the distances within which their lines, flags and cloth are drawn | 6, within the lead's distances at which each can be made out |
| `pilotShips` | the pilot's route's answers and the ships' drawings | 6, departs: served in the snapshot |
| `COAST_FILE` | the pilot's piece's address | 7, departs: served in her frame |
| `seaView`, `SEA_LOG_MAX` | the seaway made, and the named roll's log for its measure | 8 (the seaway); 19 (the log) |
| `PICTURE_SS`'s line | the picture's supersampling and its shadow map | 9 |

### The other client files

| File | The pilot's change | Step |
|---|---|---|
| `client/index.html` | the canvas and the script's tag | 1 |
| `client/style.css` | the canvas over the SVG view (three lines) | 1 |
| `client/projection.js` | the whole sail's path kept on a cut piece (`piece.whole`, three lines) | 1 |
| `client/coast-cartagena.json` | the pilot's piece of coast, with its latitudes and longitudes | 7, departs: served in her frame |
| `client/coast-cartagena.licence.txt` | its source's licence | 7: its notice in the chart's manifest and the about text |

### Beside the client: the pilot's server and tools

| File | What | Step |
|---|---|---|
| `freesail/ui/pilot_ships.py`: `own_lights`, `night_signals`, `_locker` | her lights and night signals, which the snapshot left out | 3 (her lights), 4 (her signals): in the snapshot |
| `freesail/ui/pilot_ships.py`: `ships_in_sight`, `awake_snap`, `_sails`, `_rig`, `FarCopies`, `ship_graph_of`, `relative_place`, `_heading_rad`, `_bearing_between` | the ships in sight and their drawings | 6: in the snapshot and the game's routes |
| `freesail/ui/pilot_ships.py`: `coast_place` | the coast's offset from her | 7: the piece served in her frame |
| `freesail/ui/pilot_ships.py`: `own_sea`, `SeaCarry`, `train_carried`, `_train_targets`, `_ground_way` | the sea and her motion, carried | 8: in the engine's serving, as phases |
| `freesail/ui/pilot_ships.py`: `main`, `ships_routes`, `--pilot-ships` | the server with the pilot's routes | not carried: the game's own server serves each part |
| `tools/pilot_flags_check.py` | V-g24's check | 5: a committed test |
| `tools/pilot_sea_check.py`, `tools/pilot_sea_check.js` | V-g36's check of the seaway's jumps | 8: a committed test |

## 10. Beside the steps

- **Fault 86 and nudge 184:** the xebec's bow and the polacre's bow and wale, put to the owner in
  both views with step 3's pictures. A mend the owner's choice needs is to the skeleton both views
  read, so it moves today's pinned pictures. It goes in a hash of today's view of its own, old
  beside new.
- **The hash of today's view** proposed with the seats' plan (V-g41's note 12, V-g42's note 2,
  `harbour.js:119`, the clock's clamp) is not a step of this package's; the lead places it.
- **Note 34's anchors, cables, mooring and kedging** follow package 134; the boats go with the boat
  list.
- **The summary's sunrise and sunset,** worked at her true place (section 2, "The sun"): found
  while sizing step 3, not package 135's. The lead's to weigh.
- **1b's open items, placed:**
  - the mizen sheet led to its held clew (step 5);
  - the figures' pass read at the picture's samples (step 3);
  - one fast test of the switch on the plain page (step 2);
  - the shadow's acne (step 3);
  - the driver's warning of a stall, its cause left open in 1b, looked at again with step 3's
    frame loop, which draws a frame for each thing that moves.

## 11. What goes to the owner, and when

- **This plan,** after the lead's check against the pilot.
- **Each step's pictures,** from the game, beside the pilot's of the same state, each said to be
  that step's and what it still lacks (nudge 192).
- **Fault 86's bows and the polacre's wale,** with step 3's pictures, for the owner's choice.
- **The sun served once a game minute** (section 2, "The sun"), with step 3, the owner's to rule
  beside the lead.
- **The default view,** asked after step 9.
- **The spars' sources** (step 18) and **step 19's physics,** each before its step is built.
- **"The damage drawn"** (nudge 176), before step 13 is planned.
