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
part in steps 3 to 9 by its size and its risk, and the steps as hashes. The other hand's check of
it (`docs/design/Check-Plan-Package135-Steps.md`, on `pkg-90` at 39343af1) and the lead's nudge 203
are mended here in one pass:
- every finding of the check taken;
- the two choices ruled, (A) and (B) (section 2);
- the rule the payload test keeps, stated exactly (section 2);
- the count against the pilot made a tool, `tools/pilot_count.py` (section 8);
- each step's pictures named, state by state and eye by eye (section 3).

The owner approved it at 78b3f520, with one note (Part F V-g46), and the lead's nudges 205 to 208
and 212 to 224 followed. They are mended here too:
- **the hull's two lights,** both kept through the steps, each by a switch, the pilot's the
  default; the owner chooses at the end (V-g46, nudge 205; step 3 and section 11);
- **the keys:** what is drawn is a visual setting in the harbour, what a player changes while
  looking is a control on the page, and the brackets stay (the owner's V-g47, nudges 206 and
  207). Every key the page binds is placed on a page of its own,
  `docs/design/Plan-Package135-Keys.md`. The lead's nudge 208 ruled the three things it asked:
  `\` kept, the fixed view a choice, and the harbour's visual settings a step of their own, step
  3b, right after step 3;
- **the pilot's half of each step's pictures,** taken on the pilot at 409042f and kept in
  `docs/design/pictures/package135-pilot/` (section 3, "Each step's pictures");
- **the land's heights** (nudge 212): the chart session builds them as a layer of their own
  (package 147), and step 7 serves them through its new reader; step 14 is to say what keys
  it wants of the chart;
- **nudge 222:** what the view wants of the reader where no layer is built (section 2, "Where
  no layer is built"), and where the page draws the chart's attribution (fault 98, section
  10). Nudge 215's list from 1b's readers is placed in step 2;
- **nudge 224:** the seen-from-the-water test dropped by the owner, so every land point above
  the highest tide is held; the reader's form for land with no height; and the view's line on
  a coarser grid inland (section 2, "What step 7 reads");
- **nudges 227 and 228:** the chart's sources go off the chart to one credits section out of
  the way of play, by the owner's word; where it stands is proposed at the foot (section 12),
  and the line on the chart is withdrawn (section 10). The owner has booked the eye at a
  person's own height, on deck and below, with the spaces below and their light, for after
  step 9; it is a design note only (nudge 229), kept beside step 9, and changes no step.

It is a document only, and nothing here is built. Section 9 is the list to check it against the
pilot's client, file by file.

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
   - the pilot's `client/shipgl.js` and `client/app.js` against the step's, unit by unit, by
     body: the output of `tools/pilot_count.py` (section 8), which the lead's reader runs again at
     each gate; and for each unit that differs, why;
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
| 1 | The renderer made whole | P1 | none | merged: the trunk at 53260950 (nudge 210) |
| 1b | The sail held by her masts; the key g | P6's core | none | merged: the trunk's code at ba673477, by 930d6148 (nudge 222) |
| 2 | The seats' step: each seat's picture and chart from its own ship; fault 93 and the payload test by value | nudge 170 | the server's painter; the log held to the readings' rule | planned: `Plan-Package135-Seats.md` at 5edfa2c, fault 93 at its head (47afba91) |
| 3 | The frame and the light: the pilot's eye and its sea filling the panel, the sun's light, her lanterns | P12's and P2's pilot parts | her lights served; the true sun served; her colours by the hour | |
| 3b | The harbour's visual settings: each part drawn, on or off, kept with the player's settings | the owner's V-g47; nudge 208 | none: the settings are the player's file; a route of the view table alone, under the payload test | |
| 4 | The guns' rounds and the night signals | P4's and P2's pilot parts | each gun's last fired tick and each round's moment; her signals served; a signal's guns fired by the game | |
| 5 | The cloth | P5's pilot part | none | |
| 6 | The ships in sight | P8 | the ships in sight in the snapshot, by the parity rule | |
| 7 | The coast | P9's pilot part | the chart's heights served in her frame, read by package 147's reader; the pilot's piece a test's comparison (nudge 212) | |
| 8 | The seaway as the pilot drew it | P11's pilot part | the sea's trains carried and served | |
| 9 | The model's picture at the pilot's standard | P10's pilot part | none | |

**After step 9,** every switch the owner played is drawn at least as the pilot drew it. The
owner's word on the default view is asked then, with each step's pictures beside the pilot's.

Steps 3 to 9 come as four hashes: 3; 4 and 5; 6 and 7; 8 and 9 (below, "The steps as hashes").
They stand unless the lead says otherwise at the first such gate (nudge 203). Step 3b, the
harbour's visual settings, is a small hash of its own between the first two (nudge 208).

**The two choices, ruled by the lead (nudge 203):**
- **(A) The rounds drawn on the roll (V-g29) are carried from the pilot in step 8.**
  - The wait for the roll is worked from the served state alone, so the same state gives the same
    picture.
  - It is in the drawing only: the log, the damage and what a station is told stay at the game's
    moment.
  - It is named a departure from the game's moment, by at most the roll's wait, standing until
    step 19 gives the gun captain's wait to the engine.
  - It goes to the owner with this plan.
- **(B) The view opens in the orbit, and turns with her:** the pilot's orbit as `&orbit=1` gave
  it (step 3).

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

Nudge 199 asks for this.

**The rule the payload test keeps, exactly (the lead's nudge 203):**
- **Nothing served pairs an identity the chart knows** (a mark, a port, a named point, a ship's
  name not yet made out) **with its true offset from her.**
- **An unnamed surface of land or sea, as far as it is in sight, is the picture,** and is allowed.
- Beside it stands nudge 165's rule as nudge 169 rewrote it: never her latitude or longitude, nor
  her true run from where the game began, nor a thing's latitude and longitude.

The same sentence serves each step:
- the sun is a direction, with no place (step 3);
- a ship in sight has her true bearing and distance only while she is seen, and her name only as
  far as she is made out (step 6);
- the coast is an unnamed surface, as far as it is in sight (step 7);
- the sea is an unnamed surface, carried in the water (step 8).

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
| 6 | Each ship in sight: her place in her axes (ahead and to starboard, metres) and her range; her heading against hers; her heel, rig, guns, shot holes, colours, signals as flown, lights; her length and roll period for riding the sea | Hers: a ship's place only as from her | large: the pilot's 200 lines (`ships_in_sight`, `awake_snap`, `FarCopies`, `relative_place`) moved into the snapshot's helpers; the levels of detail by distance; the parity rule's declared list | **high** (below) | every field of every ship: her bearing and distance only while she is seen; her name only as far as she is made out; no port, berth or destination paired with an offset from her; no words that name a place; no latitude or longitude (below) |
| 7 | The coast's heights, as a grid in metres north and east of her, only what can be seen from her | Hers: north and east from her, in metres | medium: the server reads the chart's heights by package 147's reader (nudge 212) and serves the piece; the pilot served 16 lines (`coast_place`) and the page held the rest | **high** (below) | the heights an unnamed surface, as far as in sight; no latitude or longitude (no box); no step in degrees; no named point of the land paired with its offset from her (below) |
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
- **Her bearing and distance only while she is seen,** within the distances at which she can be
  made out.
- **Her name only as far as she is made out.** The pilot served every ship's name
  (`snap.ship.name`). A name not yet made out, with her true place, is an identity the chart's
  lists know, paired with its offset from her.
- **No port, berth, anchorage or destination of hers** paired with an offset from her.
- **No latitude or longitude.**
- **No words that name a place.** A ship's signals are served as she flies them, and their
  meaning is not (the lead's ruling 8). The pilot served each signal's book and meaning, and a
  signal's words can name a rendezvous. The test reads every string served of her for a place's
  name.
- **No id that keys a place or a name.**
- **Only what is in sight,** each part within the distance at which it can be made out (the
  lead's rules 1, 3 and 4).
- **The parity rule's declared list** (the lead's rule 6).

**The coast (step 7).** Heights at offsets from her are what seeing land is, and the rule allows
them: an unnamed surface, as far as it is in sight. What the pilot held or served that the rule
does not allow:
- the piece's box in latitude and longitude, which with the served offset from her to its middle
  is her place by a sum;
- the grid in degrees (`step_deg`, 3 seconds of arc): its east-west step in metres against its
  north-south step is the cosine of her latitude.

So the heights are resampled by the server onto a grid in metres north and east of her, an
unnamed surface with no box and no degrees. Only what can be seen from the water within the
served visibility is served (nudge 166's rule, in full at step 14). No named point of the land (a
cape, a hill the directions name, a port) is served with its offset from her; a mark or a danger
is step 14's, under the same sentence. The test walks for each of these.

**What step 7 reads (nudge 212).** The heights are the chart's, built by the chart session in
package 147 as a layer of their own, `data/charts/heights/<level>/`. They are held in unsigned
decimetres above the chart's datum, for land above the highest tide only, with nothing clipped.
They are not in the depth tiles: land raised there moved the depths near a shore, because the
chart's reader is bilinear across the shore. So every depth tile stays byte for byte.
- **The reader:** step 7 serves from `Chart.land_height_at` and `Chart.land_heights_window`,
  both new in package 147's step 1 (Cartagena alone), on the trunk at cb4737fa (nudge 222).
  Step 7 reads them from the trunk after the chart session's next hash, which masks the
  window by the chart's water, gives the form for land with no height (below) and takes out
  today's works. It builds no seen-from-the-water test (nudge 224).
- **The pilot's piece,** `client/coast-cartagena.json`, is then a test's comparison and not the
  game's source.
- **The ground between the tides** is drawn from the depth tiles and the tide, as the game
  reads it.
- **Every land point above the highest tide is held,** in the ports and on the wide coast (the
  owner's word of 11 December, nudge 224). The seen-from-the-water test is dropped: it lost
  land that is seen, Galeras's harbour face among it. Whether the detail falls with the
  distance from the water is not yet ruled; the owner decides on the chart's sizes. The lead's
  proposal: a near band at full detail, and all the land beyond it held on the chart's coarser
  grid, nothing dropped.
- **A coarser grid inland, the view's line (nudge 224).** It helps the view's load, and it
  hurts the picture by how wide its cell looks from the water. Beyond the near band the view
  draws the high ground behind the coast, mostly as a skyline.
  - **In a port,** the 3″ grid (about 90 m) beyond a 1″ band is the wide coast's own detail,
    about half a degree a cell from 5 miles. It costs the view nothing it does not already
    accept on the wide coast.
  - **On the wide coast,** level 1's 30″ grid (0.9 km north and south, 0.6 to 0.7 km east and
    west) is about 4 to 6 degrees a cell from 5 miles, and about a degree from 20. The hills
    behind the coast would show as blocks from any nearer water.
  - **A cell held as its surface's mean,** as the 3″ layer's are, lowers each summit the offing
    sees. A coarse cell that keeps its highest point keeps the skyline's height.
  - So a coarser grid inland helps if its cells keep their highest points, if the near band is
    deep enough that a cell looks small from the nearest water, and if it meets the band over a
    short blend, as the stand-in meets a built piece. At about a degree a cell (judged), 30″
    cells want a band some 20 to 30 miles deep, and 3″ cells some 2 to 3 miles.
- **The method** is `docs/design/Method-Coastline-Heights.md`, whose newer copy, with V-g38's
  section, is on `pkg-90`.

**Where no layer is built (nudge 222).** Outside a piece with a layer, `land_height_at` falls
back to the depth tiles' smooth fill, so the land steps by up to 77 m in 30 m at a piece's
edge (Roldán's flank, at the west edge of Cartagena's box), and such edges stand until the
whole coast has its layer. What the view wants of the reader there is "land here, no height
built": an answer apart from both a height and water. The form (nudge 224; on the trunk after
the chart session's pass): NaN at the point and in the window, with a mask of the chart's land
beside the window. At a sample point the point reader gives what the window gives that cell.
Land between the chart's datum and the highest tide has no height in the layer.
- **One thing step 7 will ask of that form.** The chart's land mask is the land above the datum
  (`land_window`), so the ground between the tides is land in the mask and NaN in the window,
  the same answer as land with no height built. The view draws the first from the depth tiles
  and the tide, and the second as the stand-in. It needs to know which: where a layer is built
  beside the mask, or a mark of its own for the ground between the tides. Telling them apart by
  the depth tiles' height alone fails inside a built piece, where the depth tiles and the layer
  can put the highest tide's line in different cells.
- **Not the fill.** It is the depth tiles' surface, not the land's height. Drawn as relief, it
  shows the player hills and headlands that are not the land's, which navigation by the land
  reads (V-g26). Each would change its shape when its layer comes, and a piece's edge would
  stand as a wall.
- **Not nothing.** Land the game holds would be open sea in the picture, and a ship standing
  in would see no shore until she touched it. The view draws what is there (the owner's word
  of 10 December, in the carried list's section 7).
- **A stand-in, which the view draws.** The chart's land, which `land_window` knows
  everywhere, is raised a little above the highest tide as a low, even shore. Each feature's
  height that the lookout sights by (a cape, a hill, an island, in the features file) is
  raised as a plain rounded rise at its place. The game's sightings read those heights, not
  the fill, so the land the lookout reports in sight is land the view shows ("the visual
  conditions matching what is already simulated verbally"). The stand-in is flat-shaded, a
  shade hazier than built land, so that it reads as land without its relief.
- **At a built piece's edge** the stand-in rises to meet the built heights and falls back
  over a short band outside the piece, a judged few hundred metres, so that no wall stands.
  The built heights are never changed. Each stand-in cell gives way to its layer when that
  is built, and nothing else moves.
- **Served as the rest of the coast:** an unnamed surface in metres from her, each stand-in
  cell marked as one so that the page shades it, and no feature's name, only its height in
  the surface. The lead rules, with the chart session's proposal beside this.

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
the served sea the same in each, and no field that tracks her run over the ground. Under the
sentence, the sea is an unnamed surface, carried in the water, and nothing of it is paired with a
place.

### The steps as hashes

Seven gates would be seven cloud runs and fourteen readings. The plan proposes four, each gated
as one by the lead. Each step in a pair keeps its own part of the report: its unit count against
the pilot (section 8), its pictures beside the pilot's, and its departures named.

| Hash | Steps | Why together |
|---|---|---|
| A | 3 alone | The frame every later step is seen in: the orbit, the placing in every shader, the light, the lamps. Its engine part, the sun, needs a ruling of its own (above). |
| A2 | 3b alone | The lead's nudge 208: a step of its own, sized small, after step 3 and before the owner's word after step 9, where it is cheapest. That is here: A lays the one place where the page reads each part's switch, and 3b puts each part's setting under it. Each later step reads its part there and tests its setting beside its switch, and no step comes back (step 3b). |
| B | 4 and 5 | The cloth needs nothing of the engine. Both carry what moves in the frame loop by the game's clock: the smoke, the flashes, the signals' lights, and the flags as cloth. So both extend step 3's test of the clock's audit (V-g18), and the signals by night and the hoist of flags by day go to the owner together. |
| C | 6 and 7 | One design of "only what is in sight, served from her" and one payload test for it, read once. The pilot built them together, (e) with V-g17, on one route. The risk of the whole plan is here, so the lead reads it as one. |
| D | 8 and 9 | The model's picture needs nothing of the engine beyond step 2's painter. Its standard is the pilot's picture, which draws every part with its switch on, the seaway, the ships in sight and the coast among them (`pilotPictureGL`). So the picture comes with the last of what it draws. The owner's word on the default view follows this hash. |

Four gates are four cloud runs and eight readings, and step 3b's small gate one more, as the
lead sizes it. A fewer still, 8 and 9 with C, would make the
largest hash larger at the place of the most risk, so the plan does not propose it. Step 2, the
seats' step, stays a gate of its own before A: the payload test by value that every later hash
extends is built there.

Hash C's step 7 reads the chart's heights through package 147's new reader (nudge 212), whose
step 1 is on the trunk (nudge 222). Step 7 reads from the trunk after the chart session's
next hash, so C is named to the lead only after that hash; its step 6 can be built before.
Every land point above the highest tide is held (nudge 224), so step 7 counts on no test of
sight in the chart.

## 3. Each step

### Step 1: the renderer made whole (merged, the trunk at 53260950)

- **Carries** the pilot's renderer for her alone in the fixed view, with the sun's light and her
  shadows on herself: 54 of the pilot's 160 units as they stood, by the count (section 8). 1b
  brought six more, to 60. The other hand counted 55, reading the pilot's `SPAR_RADIUS` line as
  carried; the four `ABACK_*` names on that line came with 1b.
- **The build's own,** P1's list: the dashes; the words under the pointer (note 3); a lost
  context; the strokes instanced; her hull kept from one snapshot to the next; her hull laid from
  her stations; the depth checker and the pictures as tests; the caption in a band above the view
  (the lead's ruling 9); note 29. With them:
  - **the canvas takes the pointer:** the pilot's `pointer-events: none` is dropped, for the words
    under the pointer (note 3);
  - **the view is drawn anew on the window's resize,** so that the canvas's buffer matches the
    SVG's box at once. The pilot waited for the next snapshot or frame.
- **Departs:**
  - **The sun.** The pilot worked it from her reckoning's latitude and `ship.x`, which on the plane
    is her true run. Step 1's stand-in reads her reckoning alone (`sunStandIn`): the payload rule.
    The nearest is the same `sunAt`. The served true sun replaces it in step 3.
  - **The parts not yet drawn** were cut from the pilot's shaders and `draw` (section 8's
    nineteen). Each returns as the pilot's text in its step.
  - **Her hull's light,** unnamed in step 1's report and found by the other hand. Step 1 lights
    her side with normals smooth across her stations (`ruledNormals`). The pilot lit each hull
    figure flat by its own normal (`meshOf`: `n = how === SOLID ? out : newell(pts)`). By the
    owner's V-g46 and the lead's nudge 205, both are kept from step 3, the pilot's the default,
    and the owner chooses at the end.

### Step 1b: the sail held, and the key g (merged, the trunk's code at ba673477)

- **Carries** the pilot's `opts.aback`, always on: `sparStops`, `segmentHit`, `edgeDistance`,
  `rim` and the pilot's `ABACK_*` constants, with step 1's `sparRadii`; and `pressed`, whose body
  is the pilot's in `pressedBy` with `wide` false. The backed tint is dropped under the press, as
  the pilot dropped it (V-g22).
- **Departs, by nudge 191 (b), to mend a fault:** the press is laid again widened only where the
  pilot's leaves a mast through the cloth. That happens on a raked fore mast before a plumb course,
  and on a lateen's mast that crosses its sail on the diagonal (1b's report and TuningNotes).
  Everywhere else the cloth is the pilot's to the micrometre.
- **Departs, by nudge 191 (d):** the pilot bound g on every page. Until the default switches it is
  live only on a page opened with `?view=webgl`, so no player falls into a partial view. Then
  the view is a visual setting in the harbour's settings, joining step 3b's table, not a key
  (nudge 206; the keys page).
- **Today's view keeps its own aback and tint** (the lead's ruling 5). P6's "moved into the
  projection's belly for both views" is read that way.
- **Left for later steps:** the mizen sheet led to its held clew (step 5); `&aback=`, to turn
  the press off for a comparison, a tester's switch and not a key (step 3; nudge 206); the tops,
  crosstrees and caps
  holding the cloth once drawn, and P6's two placements at a topsail's foot (step 18).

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
- **And nudge 215's list, from 1b's two readers,** each mended or answered in this hash:
  - the report's table of the press corrected from a measure over every file: the press
    holds any sail whose cloth would pass through a spar, not only sails aback, and nine
    sails differ from the pilot's press by more than a micrometre;
  - the 5 mm bound broken where the test does not look (the razee's and the 64's
    `mizzen.royal`, 11 mm; the schooners' `main.gaff_topsail` forced aback, 17 mm): mended, or
    said why it stands, and those sails brought under the test;
  - each sail's stick named from the skeleton, not its id's prefix, and a sail with no stick
    found failing the test;
  - the held test widened to every ship file, so that it and the depth checker still bite
    together;
  - `pressedBy` returning one shape;
  - `tools/pilot_count.py` brought into the hash;
  - the three small findings of the page (a pressed lateen's stepped shading, a broken
    hairline of mast along a square sail's crease, one point of the frigate's main topsail
    leech with no word) go with step 3's small findings;
  - a lateen is never marked aback by the game's own orders: the test's pose is the pose.

### Each step's pictures

For each of steps 3 to 9 the plan names the states and the eye of each pair (the lead's nudge 203,
item 3). A pair is the pilot's picture, taken once on the pilot's branch at 409042f with the
switches named, and the step's, taken in the game in the same state from the same eye. The
pilot's half is taken once and kept with this plan; each step's report puts its own beside it.

The states are the presentation's poses (its "The poses", 6 December), scratch scenarios never
committed:
- **pose 1, the seaway off Cartagena by day:** the wind raised to sixteen knots from the north, a
  long swell from the south-west; the frigate heading east under plain sail, the French
  brig-sloop a cable and a half on her starboard beam at the start (by tick 420, about 1,700 m
  off), the merchant brig a mile to the north, the hills behind;
- **pose 2, her broadside:** pose 1 at quarters, her guns run out, a mark four cables on her
  larboard beam; "fire as they bear", then "fire on the down roll";
- **pose 3, by night:** off Cartagena at 21:50, her top lights hoisted, the British brig-sloop and
  the merchant brig in sight; her signals to reef the topsails, "enemy in sight" and "negative",
  and the brig-sloop's strange sail in sight;
- **pose 6, the ship between:** (f)'s day off Cartagena from 16:30, the wind north at eight
  knots, the British brig-sloop a cable and a half on her starboard beam: between the eye and her
  at tick 30, and clear of her by tick 330.

The eye is named by the pilot's switches, with the orbit's tilt and zoom where it is not at home.

| Step | State | The eye | The pilot's switches | The pilot's pictures |
|---|---|---|---|---|
| 3 | pose 1 without the ships, the coast or the sea: she alone, by day, at tick 420 | the orbit at home, turning with her | `?view=webgl&light=1&shadow=1&orbit=1` | `s3-1-day-orbit-home` |
| 3 | the same | the fixed view from her starboard beam | `?view=webgl&light=1&shadow=1&facing=90` | `s3-2-day-fixed-starboard-beam` |
| 3 | pose 3 without the signals: her top lights by night, at tick 300 | the orbit from her larboard quarter, tilt 7°, zoom 0.6 | `?view=webgl&light=1&shadow=1&orbit=1&facing=225` (her lights as served) | `s3-3-top-lights-orbit-larboard-quarter` |
| 4 | pose 2 without the roll (the sea off): "fire as they bear"; her first round at tick 463, and three ticks on | the orbit on her larboard beam | `?view=webgl&light=1&shadow=1&orbit=1&flash=1&smoke=1&facing=270` | `s4-1-broadside-larboard-beam-t0`, `-t3` |
| 4 | pose 3: the reef signal four and five seconds after it breaks out (its lanterns and its rocket's stars); "negative"'s false fires three and ten seconds after | the orbit at home | `?view=webgl&light=1&orbit=1&flash=1&smoke=1` | `s4-2-reef-signal-orbit-home-s4`, `-s5`; `s4-3-negative-orbit-home-s3`, `-s10` |
| 5 | pose 1 without the ships, the coast or the sea: her ensign and pendant, at tick 420 | the orbit from her starboard quarter, tilt 7°, zoom 0.5 | `?view=webgl&light=1&shadow=1&orbit=1&cloth=1&facing=135` | `s5-1-ensign-orbit-starboard-quarter` |
| 5 | the same with a hoist: "enemy in sight" by day, served as one flag at her main topgallant masthead, at tick 516 | the orbit at home; and 45° off her starboard bow, tilt 7°, zoom 0.45, where her colours do not hide it | `?view=webgl&light=1&shadow=1&orbit=1&cloth=1`, with `&facing=45` for the second | `s5-2-hoist-orbit-home`, `s5-2-hoist-orbit-starboard-bow` |
| 6 | pose 1 without the coast or the sea, at tick 420 | the orbit low on her starboard beam, tilt 3°, zoom 0.5 | `?view=webgl&light=1&shadow=1&orbit=1&ships=1&facing=90` | `s6-1-ships-orbit-starboard-beam` |
| 6 | the same | the fixed view: the scene's eye 400 m off her starboard beam | `?view=webgl&light=1&shadow=1&ships=1&facing=90` | `s6-2-ships-scene-eye` |
| 6 | pose 6, at ticks 30 and 330 | the fixed view: the scene's eye 400 m off her starboard beam, the brig-sloop between it and her at tick 30 | `?view=webgl&light=1&shadow=1&ships=1&facing=90` | `s6-3-ship-between-scene-eye-t30`, `-t330` |
| 7 | pose 1 without the ships or the sea, at tick 420 | the orbit low on her starboard beam, tilt 3°, zoom 0.5 | `?view=webgl&light=1&shadow=1&orbit=1&coast=1&facing=90` | `s7-1-coast-orbit-starboard-beam` |
| 7 | the same | the fixed view: the scene's eye 400 m off her starboard beam | `?view=webgl&light=1&shadow=1&coast=1&facing=90` | `s7-2-coast-scene-eye` |
| 8 | pose 1 whole, at ticks 420 and 423 | the orbit low on her starboard beam, tilt 3°, zoom 0.5 | `?view=webgl&light=1&shadow=1&ships=1&coast=1&orbit=1&sea=1&cloth=1&facing=90` | `s8-1-seaway-starboard-beam-a` (420), `-b` (423) |
| 8 | the same, at tick 420 | the orbit 30° off her starboard bow, tilt 7°, zoom 0.6 | the same with `&facing=30` | `s8-2-seaway-starboard-bow` |
| 8 | pose 2 with the roll: "fire on the down roll" and "fire as they bear"; the engine's first round at tick 474, drawn on the roll at 477.3; at ticks 478 and 481 | the orbit on her larboard beam | the same with `&flash=1&smoke=1&facing=270` | `s8-3-down-roll-larboard-beam-t4`, `-t7` |
| 9 | pose 1, at tick 420 | the model's picture from her lee beam | `?view=webgl&picture=pilot` and every part's switch | `s9-1-picture-lee-beam` |
| 9 | the same | the model's picture from 135° | the same | `s9-2-picture-135` |
| 9 | (f)'s broadside by night: pose 3's night, her larboard guns engaged on a mark; "fire"; her first round at tick 373, then 375 and 379 | the model's picture from her lee beam | the same | `s9-3-night-broadside-lee-beam-t0`, `-t2`, `-t6` |
| 9 | pose 6, at ticks 30 and 330 | the model's picture from her starboard beam (90) | the same | `s9-4-picture-ship-between-starboard-beam-t30`, `-t330` |

**The pilot's half is taken** (the lead's nudge 203, item 3), in
`docs/design/pictures/package135-pilot/`, each file named as in the last column, in lossless WebP.
- **The page was 1,400 by 900 pixels,** with the clock held, as the pilot's measures were. The
  view's pictures are its panel (`#ship-view`, 914 by 435); the model's are its own, 960 by 720.
- **A held clock stops at a whole tick** (the pilot's `gameNow`), so a round's pictures are named
  by their ticks, not by a fraction of a second after it.
- **Pose 6 is taken from the scene's eye,** not the orbit's. At home the orbit's eye stands nearer
  her than the brig-sloop's cable and a half, so nothing comes between. The presentation's pose 6
  was the model's picture, which is step 9's fourth row.
- **The hoist is where the game serves it.** "Enemy in sight" by day is one flag at her main
  topgallant masthead, not at her mizen peak as this table first said.

### Step 3: the frame and the light

This is the step that brings nudge 194's whole panel and the owner's "perspective" (sections 6 and
7).
- **Carries from the pilot's `client/shipgl.js`:**
  - **the eye:** `orbitOf` and the lines of `ORBIT_FOV`, `ORBIT_LOW_M` and `ORBIT_NEAR_M`;
  - **the orbit's sea:** `ORBIT_SEA_VS`, and `ORBIT_SEA_FS` whole. That is the sky's reflection on
    the water by Fresnel's rule, the sun's glitter by the wind's slopes (`SLOPE2`) with its disc
    and its aureole, the haze, her lamps on the water, and her shadow on it (`SEA_SHADE`). Its
    terms for the waves and the flashes stand idle until steps 8 and 4 serve them;
  - **the placing in every shader, back to the pilot's text:** `COMMON` (`world`, `turned`,
    `onEye`, the eye's `place` and `culled`), `FILL_VS`, `SHADOW_VS`, and the placing in
    `STROKE_VS` and `ROD_VS`. Step 1's instanced segments, dashes and `uNumShift` are kept;
  - **the eye's side of a face in the orbit:** `uOrbit` and `uEyeW` in `FS`, so that a two-sided
    face, and the cloth seen from behind, is lit from the side the eye sees;
  - **her hull's two lights, both kept** (the owner's V-g46 and the lead's nudge 205, in place
    of nudge 203's return to the pilot's alone):
    - the pilot's: each of her hull's figures lit flat by its own normal (`meshOf`: `out`, or
      `newell` of its outline), given to the triangles that step 1 lays from her stations within
      it. **It is the default meanwhile,** so that each step's pictures compare like with like;
    - step 1's: smooth across her stations (`ruledNormals`), drawn with a tester's switch in the
      address, `&hull=smooth`, not a key;
    - **each step's light tests run under both;**
    - **at the end,** when the whole is put forward as meeting the pilot, the two are shown side by
      side in the whole view, in the same states. The owner chooses, and the other goes;
  - **her lanterns:** `lanternsOf`, `rigOf`, `LAMP_VS`, `LAMP_FS`, and the lines of
    `LANTERN_ABOVE_RAIL_M`, `LAMP_K` and `LAMP_COLOUR`; `lightOf`'s lamps; the lamps and the haze
    in `FS`, `SEA_VS` and `SEA_FS`; and the lamps' glow in `draw`, 8 + 40 × night pixels across,
    with its core;
  - **the lines of constants it reads that the count places in later steps,** whole as the
    pilot's: `FLASH_K`'s (with `MAX_FLASHES`), `FALSE_FIRE_K`'s (with `MAX_GLOWS`), `MAX_WAVES`'s,
    and `SEA_MARCH`'s (with `WHITECAP_MS` and `WHITECAP_ABOVE`). `ORBIT_SEA_FS`, `draw`'s orbit
    sea and `render`'s lanterns read them;
  - **`draw`'s and `render`'s branches** for the orbit, its sea, the lamps and the haze, as the
    pilot's text.
- **Carries from the pilot's `client/app.js`:**
  - `orbitHome`, `holdBearing`, `orbitControls` (the drag, the wheel, the double-click), and the
    line of `ORBIT_TILT`. The pilot's keys O and w become controls on the page (below);
  - `drawShipGL`'s orbit: the SVG's sky, sea, sea line and effects hidden, and the SVG's
    background let through, as the pilot's;
  - `sunOf` (`&sun=`), `herLanterns` and `&lanterns=`, and `hazeOf`. The key y is not carried;
  - `gameNow`, `pageClock` and the line of `CLOCK_LAG_S`, and the frame loop for what moves
    (`clothFrame`, `startCloth`);
  - the switches `&light=` and `&shadow=`, and `&aback=`, which 1b left out, for testers. The
    pilot's keys u, h and a are not carried (below). With the press off, her sails are drawn as
    step 1 drew them, the backed tint with them, as the pilot's a did.
- **The eye when the view opens, by the lead's ruling (B):** the view opens in the orbit at home
  and turns with her, the pilot's orbit as `&orbit=1` gave it. The pilot opened in the fixed view
  unless `&orbit=1` was given. The fixed view stays a choice (the lead's nudge 208): a control on
  the page beside the orbit's lock gives it and back, where the pilot's key O did. The lock holds
  the orbit's bearing to the world or turns it with her again, where the pilot's w did.
- **Departs, by the owner's V-g47 and the lead's nudges 206 and 207: no key for what is drawn.**
  - The pilot's letters are not carried. The game is typed, and a key pressed outside the order
    box must not change what the player sees or does.
  - The orbit's lock, and the fixed view and back, are controls on the view's panel head, seen
    and clicked. The drag, the wheel and the double-click stay, as the pilot's.
  - Each part's address switch stays for testers, as the pilot had it, read in one place, under
    which step 3b puts each part's setting.
  - The brackets keep turning the view a point at a time, in both views (nudge 207).
  - What is drawn becomes a visual setting in the harbour's settings, in step 3b, the next hash
    (nudge 208).
  - The keys page (`docs/design/Plan-Package135-Keys.md`) places every key the page binds.
- **Departs, by nudge 194: the fixed view's sea** runs the panel's whole width, as the pilot's
  scene drew it with an eye. The pilot's fixed view drew its band to the box's width alone.
- **Gunfire until step 4.** In the orbit, the pilot hid the SVG's effects (`.effects`), its
  flashes and smoke among them, and drew its own. Step 3 hides them as the pilot did, and has none
  of its own yet. So in the orbit no flash or smoke is drawn until step 4 (hash B). The fixed
  view keeps the SVG's flashes and smoke under the canvas, as step 1 does. Only a page
  opened with `?view=webgl` sees this, and step 3's report says so.
- **Departs: the orbit's words** (how to drag, turn the wheel and double-click) are a notice on
  the panel, not a line in the ship's log. The pilot wrote them to the log (`note`, in
  `drawShipGL`), and by nudge 193 item 5 the log is the world's.
- **Step 1's redraw on the window's resize stays** (the build's own, from step 1).
- **The engine's part,** each under the payload test by value:
  - **her lights served in the snapshot** beside her flags (the lead's ruling 4), in place of the
    pilot's route (`own_lights` in `freesail/ui/pilot_ships.py`);
  - **her colours** hauled down at sunset and hoisted at sunrise, shown by night only by order (the
    lead's ruling 3). The view draws what is served, as the pilot did;
  - **the true sun served:** its bearing and altitude from her true place, in her frame, to a
    tenth of a degree (nudge 169, V-g40), a direction with no place. The stand-in goes. The
    pilot's `sunAt` stays, as it stood, for the tests' days;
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
  - her hull lit flat by figure, as the pilot's, by default, and smooth with `&hull=smooth`;
    each light test run under both (nudge 205);
  - the orbit's controls on the page (its lock, and the fixed view and back), the drag, the wheel
    and the double-click; and no letter typed outside the order box changes the view (nudge 206);
  - what moves steps by the game's clock and stands still while the clock is held (V-g18's
    audit, as a test);
  - the payload test.
- **Its pictures:** the three pairs named for step 3 above, under the pilot's flat light, the
  default.

### Step 3b: the harbour's visual settings

A step of its own by the lead's nudge 208, sized small, and placed right after step 3, where it
is cheapest.
- **Why here:** step 3 lays the one place where the page reads each part's address switch, and
  the page's controls. Step 3b puts each part's setting under its switch there. Each later step
  reads its part from that place as it reads its switch anyway, so its setting holds from the hash
  it is built in, its test turns the part off by the setting beside the switch, and no step comes
  back. Placed after step 9, the same step would reopen six parts built since, with their tests,
  and stand between hash D and the owner's word on the default view.
- **The view table,** in `freesail/settings.py`'s `DEFAULTS`, an entry for each part drawn: the
  light, the shadows, her lanterns, the flashes, the smoke, the flags as cloth, the sails held by
  her masts, the ships in sight, the coast and the seaway; and the hull's two lights, the pilot's
  flat light by default, until the owner chooses (nudge 205). **Every part on by default,** as the
  owner played the pilot (the first condition).
- **A setting for a part not yet built is read and ignored** (nudge 208). The table is whole from
  this step, and the page heeds a part's setting once the part is drawn.
- **The view itself** (today's or the WebGL's) joins the table only when the owner switches the
  default. Until then 1b's g stays a tester's key behind `?view=webgl` (nudge 206).
- **The harbour's form:** a group for the view in `client/harbour.html`, a box for each part and
  the hull's two lights, in the form's `data-set` fields, read and written by `client/harbour.js`
  as the form's other settings are (`fillSettings`, and its save).
- **The route:** the harbour's settings route (`GET /api/harbour/settings`) serves the settings
  file's place and the game's folders with the settings, so the page does not read it. A route of
  the view table alone, beside it in `freesail/ui/harbour.py`, serves the page. **A setting names
  no place, and the payload test covers the route** (the second condition): its fields are each
  part's name, on or off, and the hull light's word.
- **The page's read,** in `client/app.js`, when it opens: a part is drawn as its address switch
  says; with no switch in the address, as its setting says; with neither, on. **An address switch
  wins over the setting for that page** (the third condition).
- **Not settings:** the brackets and `\` (keys never typed in an order), the orbit's lock and the
  fixed view and back (controls on the page), and the drag, the wheel and the double-click.
- **Its files:** `freesail/settings.py`, `client/harbour.html`, `client/harbour.js`,
  `freesail/ui/harbour.py`, `client/app.js`, `tests/test_settings.py`, and a browser test.
- **Its tests:**
  - the view table's defaults, every part on; a settings file without the table read as every
    part on; a box saved by the harbour's form and read back;
  - the payload test over the route;
  - on the page: a part step 3 built (the light, the shadows, her lanterns) turned off by its
    setting; its address switch winning over the setting, on over off and off over on;
  - a setting for a part not yet built read, and changing nothing;
  - each later step adds its part to this test's list of the parts built.
- **Its pictures:** none. With every part on, nothing drawn changes.
- **Its gate:** a small hash of its own between hashes A and B, as the lead sizes it.

### Step 4: the guns' rounds and the night signals

- **Carries from the pilot's `client/shipgl.js`:**
  - **the rounds:** `smokeOf`, `packed`, `SMOKE_VS`, `SMOKE_FS` (with its `uOrbit` and `uEyeW`,
    and the smoke taking her shadow), the lines of `FLASH_COLOUR`, `SMOKE_PER_ROUND`,
    `SMOKE_RISE`, `SMOKE_SWELL_M` and `SMOKE_ALPHA`, the flashes in `FS`, and `draw`'s smoke and
    flashes. `FLASH_K`'s line came in step 3. The pilot's `shadowPass` draws no smoke: the smoke
    takes her shadow in `SMOKE_FS`, and casts none;
  - **the night signals:** `nightShow`, `signalPlaceOf`, `signalLampsOf`, `quarterOf`, `hashOf`,
    `signalFlashesOf`, `signalSmokeOf`, and the lines from `SIGNAL_GUN_S` to `ROCKET_COLOUR` but
    `FALSE_FIRE_K`'s, which came in step 3.
- **Carries from the pilot's `client/app.js`:** `ripple`, the line of `RIPPLE_S`, `flashesOf`,
  `airDrift`, `smokeIn`, and her own `flashesFor`, `roundsFor`, `nightOfShip`, `nightIn` and
  `nightKept`; the pilot's changes to `noteAction` and `actionFrame`; `&flash=` and `&smoke=`
  (the keys f and s not carried, nudge 206). In the
  orbit, the WebGL's flashes and smoke take the place of the SVG's, which step 3 hid.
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
- **Its pictures:** the two pairs named for step 4 above.

### Step 5: the cloth

- **Carries from the pilot's `client/shipgl.js`:**
  - `clothTemplate`, `laidFill`, `laidStroke`, `onCloth`, `clipToCell`, `splitAtCells`,
    `clothNew`, `clothStep`, `clothOf`, the lines of `CLOTH_CELLS`, `CLOTH_KG_M2` and
    `CLOTH_WAVES`, and `meshOf`'s `noFlags`;
  - **the cloth's branches,** which section 8 first left out: in `draw`, her cloth's pass
    (`clothPass`); in `contextOf`, the cloth's parts (`c.clothParts`); in `shadowPass`, the
    cloth's fills cast, with its `clothUp` return; in `render`, her cloth, with `clothMoves` in
    the shadow's key. Without them the flags as cloth would not be drawn, nor cast or take a
    shadow.
- **Carries from the pilot's `client/app.js`:** `clothIn`, the frame loop's cloth, and
  `&cloth=` (the key b not carried, nudge 206).
- **As the pilot,** on the game's clock (V-g18).
- **A rewrite, and its reason: the cloth's strokes.** `laidStroke`, `clothOf`'s stroke writes and
  `draw`'s cloth counts write the pilot's stroke of six vertices (`STROKE_FLOATS`, `LAYOUT.stroke`).
  Step 1 draws every stroke as one instance a segment (`SEG_FLOATS`, 22 floats; `SEG_IN`), for the
  cost the pilot's own presentation measured: "The cost is the mesh: 16 ms" a new snapshot, and
  "draw a stroke as one instance, not six vertices" (`docs/design/Report-Package90-Viewer.md` on the
  pilot's branch, its measures of the frame). So those writes are rewritten to step 1's segment, and
  the rest of each unit is the pilot's text. Step 5's report measures a frame of moving cloth both
  ways and shows it beside the pilot's picture. If the segments are not the cheaper for the cloth,
  the pilot's stroke comes back for it, and the count says so.
- **The mizen sheet** is led to its held clew (1b's open item), in the WebGL view alone.
- **Its tests:**
  - the pilot's V-g24 check (`tools/pilot_flags_check.py`: her served flags drawn under every
    combination of the parts), made a committed test;
  - the cloth casting its shadow and taking hers;
  - the cloth stands still while the clock is held.
- **Its pictures:** the two pairs named for step 5 above.

### Step 6: the ships in sight

- **Carries from the pilot's `client/shipgl.js`:** `intoHers` and `spanOf`; the ships in sight in
  `draw` and `render`; their cloth (`otherCloth` in `draw`, `otherCloths` in `render`); their
  lanterns, added in `render` through `intoHers` (`lightOf` gives none of theirs). In the pilot
  they cast no shadow: `shadowPass` draws her alone (`ships[0]`). Their shadows are step 12's.
- **Carries from the pilot's `client/app.js`:** `shipsIn`, `othersFlashes`, `othersRounds` and
  `othersAlive`; `flashesFor`, `roundsFor` and `nightOfShip` for a ship in sight; `&ships=` (the
  key e not carried, nudge 206); and
  the line of `SHIPS_MAX` as it stands: at most four ships drawn, their lines within 1,500 m,
  their flags within 4,000 m and their cloth within 1,000 m (the lead's nudge 203: the pilot's
  distances; ruling 8 is what a flag may be read as, not how far it is drawn).
- **The scene's eye, as the pilot:** with the ships in sight or the coast on and the orbit off, the
  fixed view is drawn in perspective from an eye 400 m beyond her middle, the air hazing what lies
  beyond her by the served visibility (`SCENE_EYE_M`'s line, `view.eye`, in `drawShipGL`).
- **Departs: served in the game's snapshot,** not on the pilot's route (`askShips` and `takeShips`
  then ask nothing):
  - only what is in sight, as far as it is in sight (the lead's rules 1, 3 and 4);
  - the parity rule: the captains are given what the view shows, or the parity test takes a
    declared list of what the view alone shows (the lead's rule 6);
  - the pilot's reading of each ship (`ships_in_sight`, `awake_snap`, `FarCopies`) moved into the
    snapshot's helpers or `queries`.
- **Departs: her name and her signals' meaning.** A ship in sight's name is served only as far as
  she is made out: the pilot served every ship's name. Her flags and signals are drawn as she
  flies them, within the distance at which they can be made out. Their meaning is not served (the
  lead's ruling 8); the pilot served each signal's book and meaning.
- **Departs: the scene's stand-ins** (`strangersOf`, `&scene=1`, the key k). A far sail is drawn
  as herself at her true place, not as her own hull at the lookout's estimate (the lead's rule 1).
  The nearest is the scene's far, hazed hull.
- **Not carried: `sketchOf`** (`&sketch=`), a copy of her at a set place: a builder's pose tool,
  which the owner did not play (the lead's nudge 203). The step's test poses take its place.
- **The owner's note 9** (nudge 173): every ship's smoke in the world's frame. A test holds that a
  ship in sight's smoke does not move when she rolls.
- **Its tests:** a ship made out is drawn where she truly lies; one not in sight is not served; her
  name only as far as she is made out; the payload test by value.
- **Its pictures:** the three pairs named for step 6 above.

### Step 7: the coast

- **Carries from the pilot's `client/shipgl.js`:** `coastMeshOf`, `coastPlace`, the lines of
  `LAND_COLOUR` and `EARTH_R_M` (the earth's curve and the navigator's refraction), and the coast
  in `draw`. From `client/app.js`: `coastOf` and `&coast=` (the key c not carried, nudge 206).
  The scene's eye (step 6) serves the coast in the fixed view.
- **Reads the chart's heights (nudge 212):** what is served is read through package 147's
  `Chart.land_height_at` and `Chart.land_heights_window` (section 2, "The coast"). The step
  is built from the trunk after the chart session's next hash (nudge 222).
  - **Every land point above the highest tide is held** (nudge 224); any coarser grid
    inland is the owner's to rule on the chart's sizes (section 2, the view's line).
  - **Where no layer is built,** the stand-in (section 2, "Where no layer is built"), as
    the lead rules.
  - **The pilot's piece off Cartagena** (`client/coast-cartagena.json`) is not carried as the
    game's source. It goes beside the step's test as its comparison.
  - **The ground between the tides** is drawn from the depth tiles and the tide, as the game
    reads it.
- **Departs: served in her frame.** The pilot's page held the piece's box in latitude and
  longitude, and its heights on a grid in degrees. With the pilot's server running, as the owner
  played it, the page placed it by the served offset from her true place to the box's middle
  (`coast_place`, then `coastOf`); her reckoning (`coastPlace(here)`) was only the fallback. The
  box with that offset is her place by a sum, and the grid's steps in degrees give her latitude.
  The piece's heights are served on a grid in metres north and east of her, an unnamed surface,
  only as far as they are in sight (section 2, "The coast"). The nearest is the same mesh and the
  same drawing.
- **A rewrite, and its reason: the coast's strokes.** `coastMeshOf` writes the pilot's stroke of
  six vertices. It is rewritten to step 1's segment, for the reason step 5 gives, and its report
  says so. If step 5 brings the pilot's stroke back, the coast's comes back with it.
- **The source's licence:** its notice in the chart's manifest and the about text are package
  147's, in its step 1 (its brief's ruling 1, after the lead's ruling 7). The pilot's licence
  file goes beside the comparison it covers. The heights' notice stands with the chart's
  sources in the credits section (fault 98; nudge 228; section 12), never on the page in play.
- **Its tests:** the coast at its true place from her; the served heights against the pilot's
  piece; a stand-in where the chart has land and no layer, and none where it has water; the
  payload test: no latitude or longitude, no step in degrees, and no named point of
  the land with its offset from her.
- **Its pictures:** the two pairs named for step 7 above.

### Step 8: the seaway as the pilot drew it

- **Carries from the pilot's `client/shipgl.js`:** `wavesOf`, `responseOf`, `sigOf`, `seawayOf`,
  `trainsAt`, `motionServedAt`, `stateAt`, `motionAt`, `herAt`, `seawayAt`, `ridingAt`,
  `nextRoll`; the lines of `SEA_N`, `SWELL_N`, `SEA_NODES`, `SEA_WEIGHTS`, `ROLL_DAMPING` and
  `ROLL_NAMED_SHARE` (`MAX_WAVES`'s and `SEA_MARCH`'s came in step 3); and the waves fed to
  `ORBIT_SEA_FS`, whose terms for them stood idle since step 3.
- **Carries from the pilot's `client/app.js`:** `seawayOf`, `seawayNow`, `ridden`, `rollOrderOf`,
  `sideOf`, `seaView` and `SEA_LOG_MAX`, the pilot's changes to `onSnapshot`, and `&sea=` (the
  key v not carried, nudge 206).
- **Carries from the pilot's server:** each train eased toward the served over 20 s of the game's
  time (`SEA_EASE_S`), and the crossing rule (`CROSS_SEA_RAD`). V-g36's "no jump" comes from them,
  and the served phases keep them.
- **Departs: the trains served as phases.** The pilot carried the trains on its own route
  (`SeaCarry`). That carry moves into the engine's serving, and each train is served by its phase
  at her middle, modulo a turn. The pilot's sums along her way (`p`, `q`) gave her run by a sum (the
  presentation's P8; the lead's rule 3). The nearest is the same waves, fixed in the water as she
  sails through them.
- **Departs: carried by her way through the water,** not over the ground. Her way over the ground
  (`run_ms`, `_ground_way`) is not served: summed, it is her true run, and it gives the stream's
  set. The waves ride the water, so the drawn sea passes her at her way through it, which the
  snapshot serves already (section 2, "The sea"). The pilot's waves slid by the stream's set.
- **The rounds on the named roll, carried, by the lead's ruling (A):** `rolledTick`,
  `placeAgain`, `rolled` and `rollShare`, as the pilot drew them for V-g29.
  - The wait for the named roll is worked from the served state alone, so the same state gives
    the same picture.
  - It is in the drawing only: the log, the damage and what a station is told stay at the game's
    moment.
  - **Departs from the game's moment** by at most the roll's wait, a round drawn up to that much
    later than the game fired it. It stands until step 19 gives the gun captain's wait to the
    engine, when the drawing and the game fire together.
- **Its tests:**
  - the pilot's sea check (`tools/pilot_sea_check.py` and `.js`: no jump between askings, V-g36),
    made a committed test;
  - the same sea served in a stream and in none;
  - a round drawn on the named roll no later than the roll's wait after its served moment, and
    the same on a fresh page;
  - the payload test.
- **Its pictures:** the three pairs named for step 8 above.

### Step 9: the model's picture at the pilot's standard

- **Carries from the pilot's `client/app.js`:** `pilotPictureGL`, `rippledOf`,
  `pilotPictureDrawn` and `composedPicture`, with the line of `PICTURE_SS`; the pilot's changes to
  `shipPicture` and `picture`; `&picture=pilot`, `&pss=` and `&pshadow=`. Its camera is the
  scene's eye, 400 m off (`SCENE_EYE_M`), as the pilot's picture took it.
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
- **Its pictures:** the three pairs named for step 9 above.
- **Then the owner's word on the default view** (section 2).

### Beside step 9: the eye at a person's height, on deck and below (nudges 227 and 228)

**A note only (nudge 229):** the owner keeps the spaces below as a design note, taken up on the
owner's word. Nothing below is asked of any step, and the steps go on as planned.

The owner has booked one package after the judgement at step 9: an eye at a person's own height
where that person stands, on deck or below, turned about and no more, moved by pointing and
choosing; below, stand-in rooms of their true dimensions and openings, a feature or two each, lit
through the openings and by a lantern. Nothing of it is built now. What it wants of the steps not
yet built, so that none forecloses it:
- **Where the eye stands, and what clips it.**
  - At a place the game names (below), a person's height above that deck (1.6 m, judgement), at
    a spot the page chooses in the room's own box. It turns there, and is never carried through
    a side, a deck or a bulkhead.
  - Step 3 is not to fit the eye's planes to the orbit's eye alone. Inside, the near plane comes
    in to a few centimetres, which one depth buffer to the horizon cannot share without loss:
    keep room for a second pass of the near things, or a reversed depth.
  - What clips the eye is her own faces: her side and decks drawn to be seen from within, each
    deck a surface from side to side at its line at the side, a room closed by its bulkheads.
    Step 3's light of a face from the side the eye sees (`uEyeW`) is the start; step 13's
    damage keeps the inside face.
  - The frigate's file puts her upper deck 1.88 m above the lower at the side amidships. The
    beams under each deck, which take the headroom, are in no file.
- **What the page is told of a person's place, and the payload.**
  - The snapshot's `knowledge` carries today the place in words, whether the deck's things are
    seen (`deck`), and the rows not to be had there. The place is one of the game's named
    places (`freesail/world/places.py`: the quarterdeck, the deck, the tops, the cabin, the
    gunroom, the sail room, the hold, the cockpit, the sick berth, the galley), and a place has
    no layout: no spot within it is kept. The eye needs no more than the place's name and the
    room's box in her frame, from her own file.
  - The payload can carry it without telling what the person could not see, if what is served
    keys on the place's sight and not on the view being open. Below, the page is sent the room,
    the hour's light (the opening tells day from night) and her motion, which is felt; not the
    ships in sight, the coast or the sails, which steps 6 and 7 serve by the deck's sight. So
    steps 6 and 7 key what they serve on `knowledge`, and the payload test gains a state below.
  - The cabin's stern windows show the sea astern, and a ship there: a sight line of the place's
    own, to be ruled when the package is written.
- **What the ships' files hold of her decks and rooms, and what they lack.**
  - They hold each deck at the side by station (`hull.profile.decks_m`: the frigate's lower,
    upper, quarterdeck and forecastle; the three-decker's six; a brig's, a schooner's and the
    boats' the upper alone), her half-breadths and sections, and the hold's tons
    (`hold.capacity_tons`).
  - They lack every room's extent: where the cabin, the gunroom, the sail room, the cockpit and
    the hold begin and end, their bulkheads, an orlop or platforms (no file has one), the beams,
    the ladders, and the hold's depth to its ceiling. Each comes through the ships' generator
    with its source, as every figure of a hull does.
- **Her openings.**
  - The files hold her gun ports: each port's place and sill (`ports_m`, for every deck that
    has ports) and their size (`port_size_m`).
  - They lack the hatches and their gratings (place and size), the scuttles, the companion, the
    cabin's skylight, the stern windows and the quarter galleries (the frigate's stern line
    leaves the gallery out), and whether a port's lid is open. A stand-in room needs each
    opening into it, with its place and size.
- **The light by the hour, through an opening and from a lantern.**
  - Step 3 serves the true sun and her colours by the hour, and casts the sun's shadow. Below,
    the day's light is the openings': the sun's shaft through a grating falls where the sun puts
    it, and the sky's light comes in by the openings' area against the room's. So step 3's
    shadow is to be fitted to her whole hull, inside too, her decks and side among its casters,
    and a deck's surface is broken at each opening.
  - With no opening, and by night, a room is lit by its lantern: a point of light with its fall
    off, one or two to a room. Step 3 carries her lanterns from the pilot (`lanternsOf`,
    `LAMP_K`), few and outside; their number is to be a limit the rooms can share, not fixed at
    her rail's. A lantern below is the game's (whose, and where), served as her lights are. Its
    own shadow, a cube's six passes, is a cost to measure then.
  - At night the opening works the other way: a lit grating shows from the deck.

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
  - the land's heights built for what can be seen from the water: package 147's, by the chart
    session, a layer of their own with Teide whole (nudge 212), drawn in step 7.
- **What the chart holds (nudge 212),** in the chart session's count (its report's section 6):
  - **the dangers:** 151 rocks, 75 ledges, 18 drying grounds, 24 banks and 57 shoals; no wrecks
    and no buoys;
  - **the marks:** 131 lights, each with its character, 53 towers, 3 beacons, 36 churches,
    129 castles, 1 mill and 10 marks.
- **The keys it wants of the chart:** the chart lacks a form, whether the sea breaks, and a
  mark's height above its own ground. When the step is written, it names the keys it would
  want of the chart for each; the lead rules, and the chart session adds them.
- **Served in her frame,** only what is in sight.

### Step 15: the picture's record and its arguments

- The record of what it drew, returned with the tool's words. The night test is on that record
  (the lead's ruling 3).
- The arguments: a facing, a height, a zoom, the coast and the ships shown, and the light a choice
  as the light's setting is (V-g33).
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
- Then the gun captain waits for the roll in the engine, and the drawing's own wait, carried from
  the pilot in step 8 (the lead's ruling (A)), gives way to it: the round is drawn at the moment
  the game fires it, which is then the roll's moment.

### Later: WebGPU

- P13: the smoke's sort, the cloth's steps and collisions, many lights, the FFT sea, and draws
  made on the card, where WebGL2 strains.

## 4. Switch by switch

Every part is on in the view, as the owner played the pilot with every switch on. The pilot's
switch for a part stays, for testers, to turn it off and on for a comparison; `&aback=`, which 1b
left out, comes back in step 3. **The pilot's key for a part is not carried** (the owner's V-g47,
the lead's nudge 206): what is drawn is a visual setting in the harbour's settings (step 3b), read
by the page when it opens, and a switch in the address wins over it for that page. The orbit's
lock, and the fixed view and back, which stays a choice (nudge 208), are controls on the page. The
brackets stay (nudge 207), `\` with them by the lead's ruling (nudge 208), and 1b's g stays a
tester's key behind `?view=webgl` until the default switches. The column's keys are the pilot's;
the keys page (`docs/design/Plan-Package135-Keys.md`) says where each goes.

| Switch (the pilot's key) | The pilot's (file: units) | As the pilot, or departs | Step | The owner's later words |
|---|---|---|---|---|
| `?view=webgl` (g) | `app.js`: `drawShipGL`, `init`, `drawShip`; `shipgl.js`: `render`, `draw`, `meshOf` | as the pilot, made whole; g departs until the default switches (nudge 191 (d)), and is then a harbour setting, not a key (nudge 206) | 1, 1b | the default on the owner's word (191 (c)) |
| `&light=1` (u) | `shipgl.js`: `sunAt`, `lightOf`, `FS`, `SEA_FS`; `app.js`: `sunVector` | as the pilot; the sun departs, a stand-in (step 1) then served (step 3); a harbour setting, not u (nudge 206) | 1, 3 | the true sun (V-g40, step 3); the moon, the stars, the night eye, the sky (step 10) |
| `&sun=AZ,ALT` | `app.js`: `sunOf` | as the pilot, for poses | 3 | |
| `&lanterns=` (y) | `shipgl.js`: `lanternsOf`, `rigOf`, the lamps; `app.js`: `herLanterns` | as the pilot; her lights served in the snapshot, not on the pilot's route; drawn as served a harbour setting, the words a tester's switch, not y (nudge 206) | 3 | a mark's light (steps 10 and 14) |
| `&shadow=1` (h) | `shipgl.js`: `shadowPass`, `shadowOf`, `shadowUniforms`, `rodQuads`, `SHADOWED`, `SHADOW_VS`, `SHADOW_FS` | as the pilot: on herself (step 1), on the orbit's sea (step 3), on the smoke (step 4); a harbour setting, not h (nudge 206); the acne mended in step 3 | 1, 3, 4 | grander (step 12) |
| `&orbit=1`, `&orbit=world` (O; w) | `shipgl.js`: `orbitOf`, the `ORBIT_*` lines, `ORBIT_SEA_VS`, `ORBIT_SEA_FS`, `COMMON`, `uOrbit` and `uEyeW` in `FS` and `SMOKE_FS`; `app.js`: `orbitHome`, `holdBearing`, `orbitControls`, `drawShipGL`'s orbit | as the pilot; on when the view opens, turning with her, by the lead's ruling (B); its words a notice, not a line in the log; O and w controls on the page (nudge 206), the fixed view staying a choice (nudge 208) | 3 | the whole panel (nudge 194); perspective (nudge 192); touch and the quarterdeck's eye (step 16) |
| `&ships=1` (e) | `shipgl.js`: `intoHers`, `spanOf`, the others in `draw` and `render`, `otherCloth`; `app.js`: `askShips`, `takeShips`, `shipsIn`, `othersFlashes`, `othersRounds`, `othersAlive`, `SHIPS_MAX`'s line, the scene's eye (`SCENE_EYE_M`); `freesail/ui/pilot_ships.py` | as the pilot: the pilot's distances, and the scene's eye 400 m off with the orbit off; departs: served in the snapshot, in sight only, by the parity rule; her name as far as made out; a signal's meaning not served | 6 | note 9; their damage (step 13) |
| `&scene=1` (k) | `app.js`: `strangersOf` | departs: not carried; a far sail drawn as herself at her true place, the scene's hull the farthest level | 6 | |
| `&sketch=` | `app.js`: `sketchOf` | not carried: a builder's pose tool the owner did not play (nudge 203); the step's test poses take its place | 6 | |
| `&coast=1` (c) | `shipgl.js`: `coastMeshOf`, `coastPlace`, `LAND_COLOUR`, `EARTH_R_M`; `app.js`: `coastOf`, the scene's eye; `client/coast-cartagena.json` | departs: served in her frame, an unnamed surface, from the chart's heights by package 147's reader, the pilot's piece a test's comparison (nudge 212); its strokes as step 1's segments (step 5's reason) | 7 | the dangers and the marks (step 14) |
| `&flash=1` (f) | `shipgl.js`: the `FLASH_*` lines, the flashes in `FS`; `app.js`: `flashesOf`, `ripple`, `noteAction`, `actionFrame` | as the pilot; each round at its served moment; `FLASH_K`'s line in step 3 | 4 | |
| `&smoke=1` (s) | `shipgl.js`: the `SMOKE_*` lines, `smokeOf`, `packed`, `SMOKE_VS`, `SMOKE_FS`; `app.js`: `smokeIn`, `airDrift` | as the pilot | 4 | the smoke's standard (step 11); note 9 (step 6) |
| `&cloth=1` (b) | `shipgl.js`: `clothTemplate`, `clothNew`, `clothStep`, `clothOf`, `laidFill`, `laidStroke`, `onCloth`, `clipToCell`, `splitAtCells`, the cloth's branches in `draw`, `contextOf`, `shadowPass` and `render`; `app.js`: `clothIn`, `clothFrame`, `startCloth`, `gameNow` | as the pilot; its strokes rewritten to step 1's segments, for the pilot's measured cost, and measured again in step 5 | 5 (the loop and the clock in step 3) | V-g43; grander (step 13) |
| `&aback=1` (a) | `shipgl.js`: `sparStops`, `sparRadii`, `pressed`, the `ABACK_*` constants | as the pilot, always on; widened only where the pilot's press fails (nudge 191 (b)); `&aback=0` back for a comparison in step 3, not a (nudge 206) | 1b, 3 | |
| `&sea=1` (v) | `shipgl.js`: `seawayOf`, `wavesOf` and the seaway's units; `app.js`: `seawayOf`, `seawayNow`, `ridden`, `rollOrderOf`, `sideOf`, `rolledTick`, `placeAgain`, `rolled`, `rollShare` | as the pilot, the trains served as phases carried in the water; the rounds on the roll carried by the lead's ruling (A), a departure from the game's moment by at most the roll's wait until step 19 | 8 | grander (step 17) |
| `&picture=pilot` (`&pss=`, `&pshadow=`) | `app.js`: `pilotPictureGL`, `rippledOf`, `pilotPictureDrawn`, `composedPicture`, `shipPicture`, `picture` | as the pilot's camera, the scene's eye; departs: the server's painter; the frame by the lead's ruling 9 | 9 | the record and the arguments (step 15); notes 5, 6 and 8 |
| `&facing=` ([, ], \\) | today's view's own | as the pilot; the brackets kept, in both views (the owner's word, nudge 207); `\` kept by the lead's ruling (nudge 208), the owner's to overturn | 1 | |
| `&hull=smooth` (none) | `shipgl.js`: `meshOf`'s normal, the pilot's flat light; step 1's `ruledNormals` | both kept to the end, the pilot's the default and step 1's by the switch; each light test under both; the owner chooses at the end (nudge 205) | 3 | V-g46 |

## 5. What the pilot drew with no switch

| What the pilot drew | Its code | As the pilot, or departs | Step |
|---|---|---|---|
| The depth buffer in place of the painter's order | `shipgl.js`: `render`, `draw`, `compile`, `depthTexture` | as the pilot | 1 |
| A sail as the Coons patch of its curved edges | `coons`, `sampled`, `edgesOf`, `onEdge`, `trianglesOf`, `gridNormal`, `newell` | as the pilot | 1 |
| Her hull from her strips' outlines | `meshOf`, `earClip`, `clipFlat`, `simple`, `unfolded` | departs, by P1: her side laid from her stations as `freesail/ship/form.py` lays it; the pilot's for her flat figures | 1 |
| Her hull lit flat, figure by figure | `meshOf`: `n = how === SOLID ? out : newell(pts)` | departed in step 1, unnamed (`ruledNormals`, smooth across her stations); both kept from step 3, the pilot's the default and step 1's by `&hull=smooth`, until the owner chooses at the end (V-g46, nudge 205) | 1, 3 |
| A face lit from the side the eye sees, in the orbit | `uOrbit`, `uEyeW` in `FS` and `SMOKE_FS` | as the pilot | 3, 4 |
| Her masts and spars as rods at their widths | `ROD_VS`, `rodQuads`, `sparRadii` | as the pilot; instanced (P1) | 1 |
| Her lines as strokes | `STROKE_VS` | departs, by P1: one instance a segment, with the stylesheet's dashes | 1 |
| Her flags flat, with the cloth off | `meshOf` | as the pilot | 1 |
| The figures' numbers in a pass of their own | `draw` | the build's own (P1, note 3): for the words under the pointer and the tests | 1 |
| The caption, the SVG's under the canvas | `app.js`: `drawShipGL` | departs, by the lead's ruling 9: a band of its own above the view | 1 |
| The SVG's sky and sea under the canvas | `app.js`; `client/shipview.js` | as the pilot in the fixed view (step 1); departs in step 3, by nudge 194: the sea's band the panel's width | 1, 3 |
| The SVG's sky, sea and effects hidden in the orbit, its background let through | `app.js`: `drawShipGL` | as the pilot | 3 |
| The canvas over the SVG's box at the pixel ratio | `app.js`: `drawShipGL` | as the pilot; the build's own from step 1: drawn anew on the window's resize, and the canvas taking the pointer (`pointer-events: none` dropped, note 3) | 1 |
| The SVG's flashes and smoke under the canvas, with f and s off | `app.js` | as the pilot until step 4; in the orbit hidden with the SVG's effects from step 3, so no gunfire is drawn there until step 4 | 1, 3 |
| The eye 400 m off with the ships or the coast, the orbit off | `app.js`: `drawShipGL`, `SCENE_EYE_M`'s line | as the pilot | 6, 7 |
| The lamps' glow by night | `shipgl.js`: `draw` (8 + 40 × night pixels) | as the pilot | 3 |
| The rounds' ripple, kept whatever the switches, for the picture | `app.js`: `ripple`, `noteAction` | as the pilot | 4 |
| The page's clock eased in the WebGL view, today's view keeping its clamp | `app.js`: `gameNow` | as the pilot (the lead's (b)) | 3 |
| The night signals, with the light, the flashes or the smoke on | `shipgl.js`: `nightShow` and its fellows; `app.js`: `nightIn` | as the pilot; the signal's guns as the game fires them | 4 |
| The backed tint dropped under the press | `meshOf`'s styles | as the pilot | 1b |
| The sky by the hour behind the picture | `app.js`: `composedPicture` | as the pilot | 9 |

## 6. "Evocative detail, lighting, and perspective" (nudge 192)

- **Perspective.** In the pilot this was the orbit's lens: 40° of view, the eye on the view's
  bearing and raised 4° above the level of her middle, at 0.7 of the distance at which she fills
  the view from any bearing. With the coast drawn, far things lay on the earth's curve with the
  navigator's refraction (`uCurve`, `EARTH_R_M`). With the ships in sight or the coast and the
  orbit off, the fixed view took an eye 400 m beyond her middle, in perspective and hazed by the
  served visibility (`SCENE_EYE_M`); the model's picture took the same eye. Step 1's view is the
  fixed, level, orthographic one. **Brought by step 3** (the lens), step 6 (the scene's eye),
  step 7 (the curve, with the coast) and step 9 (the picture's eye).
- **The sea.** In the pilot this was the orbit's sea (`ORBIT_SEA_FS`):
  - the sea to the horizon;
  - the sky on the water by Fresnel's rule;
  - the sun's glitter spread by the wind's slopes (Cox and Munk), the sun's disc and its aureole;
  - the haze toward the horizon by the served visibility;
  - her lanterns on the water, and her shadow on it;
  - with `&sea=1`, the served waves, whitecaps on their crests from 5.5 m/s of wind, and her roll
    and heave on them.

  Step 1 has the SVG's flat band. **Brought by step 3** (the orbit's sea) and step 8 (the waves).
- **The light and the shadows.** In the pilot:
  - the sun by her clock, and the sky and the sea by its height (`sunAt`, `lightOf`);
  - her faces lit, and the sun through her cloth (`TRANSMIT`);
  - her hull lit flat, figure by figure (`meshOf`), which step 1 departed from;
  - in the orbit, each face lit from the side the eye sees (`uOrbit`, `uEyeW` in `FS` and
    `SMOKE_FS`);
  - the shadows of her hull, masts, spars and sails on one another (a 2,048-pixel map), on the
    smoke and on the orbit's sea;
  - her lanterns by night, each glowing 8 + 40 × night pixels across.

  Step 1 carries the sun's light and her shadows on herself as the pilot's. **The rest is brought
  by step 3** (her hull's flat light, the default beside step 1's, the eye's side, her lanterns
  and their glow, the haze, her
  shadow on the sea), step 4 (the flashes lighting her, the smoke, the night signals) and step 5
  (the cloth casting and taking shadow).
- **The cloth.** In the pilot, her flags as cloth in the apparent wind on the game's clock,
  casting and taking shadow, and her sails held. 1b brought the sails held; step 5 brings the
  flags, with their shadows.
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
- the view opens in the pilot's orbit at home, turning with her (the lead's ruling (B)), and a
  control on the page beside the orbit's lock gives the fixed view and back (nudges 206 and
  208);
- departing by nudge 194, the fixed view's sea runs the panel's whole width, as the pilot's scene
  drew it;
- the view is drawn anew on the window's resize, as step 1 already does (the build's own);
- a test holds sea and sky to the canvas's edges at three panel shapes (wide, square and tall),
  with her bounds inside the frame at each.

## 8. Step 1's `client/shipgl.js` against the pilot's, unit by unit (V-g45, item 3)

**The count is a tool** (the lead's nudge 203): `tools/pilot_count.py`, committed with this plan.
It reads the pilot's `client/shipgl.js` and `client/app.js` and a step's, unit by unit, by body:
- a unit is a top-level statement: a function, a line of constants named by its first, a shader,
  or an export;
- bodies are compared with comments and blank lines taken out and spaces closed up;
- a line of constants is carried when every name on it is in the step with the same value, on
  whatever line;
- a unit is "as the pilot", "changed" (its name kept, its body not), "to come" (its name not in
  the step), or the build's "own".

Each step's report gives its output, and the lead's reader runs it at each gate:

```
python3 tools/pilot_count.py 409042f 54731515
```

Its output at 1b (54731515), against the pilot (409042f):

| | `client/shipgl.js` | `client/app.js` |
|---|---|---|
| The pilot's units | 163 | 112 |
| As the pilot | 62 | 44 |
| Changed | 21 | 10 |
| To come | 80 | 58 |
| The build's own | 26 | 10 |

At step 1 (0a384ff6), `client/shipgl.js` read 56 as the pilot, 21 changed, 86 to come and 21 of
the build's own.

**Read against the earlier count of 160 units in `client/shipgl.js`:** the tool counts three more,
all statements the earlier count passed over. The directive `use strict` and `Grow.prototype.push`
are as the pilot. The export table `root.ShipGL` is changed: each step adds its names to it. So:
- **as the pilot:** 60 of the 160 at 1b, and 54 at step 1. The other hand counted 55 at step 1,
  reading the pilot's `SPAR_RADIUS` line as carried; its four `ABACK_*` names came with 1b. The
  plan's first text said 60 at step 1, which was 1b's count;
- **changed:** `pressed` (1b), the export table, and the 19 step 1 rewrote (below);
- **to come:** the 79 below, and the pilot's `LAYOUT`, whose name step 1 gave up (below).

1b moved the pilot's constants between lines, with their values as they stood: `ROD_RADIUS` and
`ROD_NUDGE` onto `SPAR_RADIUS`'s line, and the four `ABACK_*` of that line onto `ABACK_SHIFT`'s.
The tool counts them carried.

**`client/app.js` at 1b:**
- as the pilot, the 44 units of the base the pilot left;
- changed, the base's `init`, `drawShip`, `onSnapshot`, `noteAction`, `actionFrame`,
  `shipPicture`, `picture` and `root.FreeSailApp`, and the pilot's `glView` and `drawShipGL`;
- to come, the pilot's other 58 (section 9);
- the build's own: `GL_NONE_WORDS`, `GL_LOST_WORDS`, `PLANE_LATITUDE_DEG`, `CAPTION_LEAST_PX`,
  `sunStandIn`, `captionIn`, `hideGL`, `noticeGL`, `hoverGL`, `watchGL`.

**Carried as they stood (60 of the 160):** `NS`, `GRID`, `SPAR_RADIUS` (with the `ABACK_*` line),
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

**Changed by step 1 (19, with the pilot's `LAYOUT`, which the tool reads as to come): why, and
when each goes back:**

| Unit | Why step 1 rewrote it | Back to the pilot's form |
|---|---|---|
| `COMMON` | cut to the fixed view: the orbit's, the scene's and the other ships' placing (`world`, `turned`, `onEye`, the eye's divide, `uFrom`, `uUp`, `uClip`, `uCurve`, `uTurn`, `uAt`) not drawn; `uNumShift` (her kept hull) and `uPxPerM` (the dashes) added | the pilot's text whole in step 3, with step 1's two uniforms |
| `FILL_VS`, `SHADOW_VS` | `heelP` for `world`, with `COMMON`; `FILL_VS`'s outputs shared with the dashes (`VARYINGS`) | step 3 |
| `STROKE_VS`, `ROD_VS` | one instance a segment, with its dash (P1) | their placing in step 3; the instancing stays, P1's |
| `FS` | the lamps', the flashes' and the haze's terms, and the eye's side in the orbit (`uOrbit`, `uEyeW`), not drawn | the lamps, the haze and the eye's side in step 3, the flashes in step 4 |
| `SEA_VS`, `SEA_FS` | her lamps on the sea's band, and the haze, not drawn | step 3 |
| `lightOf` | its `lamps` | step 3 |
| `SHADOW_PX` | its line's `SEA_SHADE` (her shadow on the orbit's sea) | step 3 |
| `contextOf` | the lamps', the smoke's and the orbit sea's programs, and the cloth's parts (`c.clothParts`), not made; a lost context let go and taken up again (P1) | each program in its step, the cloth's parts in step 5; the lost context stays |
| `LAYOUT`, `bind`, `uploaded`, `FILL_FLOATS` | the strokes' and rods' instanced layouts (P1): `LAYOUT` given up for `FILL_LAYOUT`, `SEG_LAYOUT` and `ROD_LAYOUT`, and the pilot's stroke of six vertices (`STROKE_FLOATS`, `LAYOUT.stroke`) for one instance a segment (`SEG_FLOATS`), for the cost the pilot's presentation measured | they stay. The units that write the pilot's stroke (`laidStroke`, `clothOf`, `draw`'s cloth counts in step 5; `coastMeshOf` in step 7) are rewritten to the segment, said so in their steps, and measured again in step 5. The smoke's buffers in step 4 |
| `meshOf` | her hull laid from her stations and kept from one snapshot to the next, the strokes instanced (P1); her sails and flags laid as the pilot's (`laid`) | `noFlags` (the cloth) in step 5; the rest stays P1's |
| `styleOf` | the stylesheet's dashes read (P1): about eight lines added to the pilot's body | it stays |
| `draw` | her alone in the fixed view: the ships in sight, the coast, the orbit and its sea, the lamps and their glow, the flashes, the smoke and the cloth not drawn | each branch as the pilot's text in its step: 3 (the orbit and its sea, the lamps), 4 (the flashes, the smoke, the night signals), 5 (her cloth, `clothPass`), 6 (the ships in sight and their cloth, `otherCloth`), 7 (the coast) and 8 (the waves) |
| `shadowPass` | her cloth's fills not cast (with its `clothUp` return), and the world's placing (`uTurn`, `uAt`, `uCurve`) not drawn | the placing in step 3, the cloth's fills in step 5. The pilot's `shadowPass` draws no smoke and no other ship: the smoke takes her shadow in `SMOKE_FS` (step 4), and only she casts (`ships[0]`) |
| `render` | its options for each part not taken | each in its step: her cloth and `clothMoves` in the shadow's key in step 5, the others' cloth (`otherCloths`) and lanterns in step 6 |
| `root.ShipGL` | the export table: step 1's names | each step adds the pilot's names it brings (section 9) |

**Still to come (79), by step:**
- **Step 3 (18):** the lines of `ORBIT_FOV`, `ORBIT_LOW_M`, `ORBIT_NEAR_M`, `SLOPE2`,
  `LANTERN_ABOVE_RAIL_M`, `LAMP_K` and `LAMP_COLOUR`; `ORBIT_SEA_VS`, `ORBIT_SEA_FS`, `LAMP_VS`,
  `LAMP_FS`, `orbitOf`, `lanternsOf`, `rigOf`; and four lines of later steps' constants that step
  3's units read (the other hand's hole 7): `FLASH_K`'s (with `MAX_FLASHES`), `FALSE_FIRE_K`'s
  (with `MAX_GLOWS`), `MAX_WAVES`'s, and `SEA_MARCH`'s (with `WHITECAP_MS` and
  `WHITECAP_ABOVE`).
- **Step 4 (25):** the lines of `FLASH_COLOUR`, `SMOKE_PER_ROUND`, `SMOKE_RISE`, `SMOKE_SWELL_M`,
  `SMOKE_ALPHA`, `SIGNAL_GUN_S`, `FALSE_FIRE_S`, `NUMBER_WORDS`, `NW`, `SIGNAL_PLACES`,
  `SIGNAL_GAP_M`, `ROCKET_STAR_MS`, `ROCKET_BURST_S` and `ROCKET_COLOUR`; `SMOKE_VS`, `SMOKE_FS`,
  `smokeOf`, `packed`, `nightShow`, `signalPlaceOf`, `signalLampsOf`, `quarterOf`, `hashOf`,
  `signalFlashesOf`, `signalSmokeOf`.
- **Step 5 (12):** the lines of `CLOTH_CELLS`, `CLOTH_KG_M2` and `CLOTH_WAVES`; `clothTemplate`,
  `laidFill`, `laidStroke`, `onCloth`, `clipToCell`, `splitAtCells`, `clothNew`, `clothStep`,
  `clothOf`. `laidStroke` and `clothOf` come with their stroke writes rewritten (step 5), and the
  count reads them as changed.
- **Step 6 (2):** `intoHers`, `spanOf`.
- **Step 7 (4):** the lines of `LAND_COLOUR` and `EARTH_R_M`; `coastMeshOf`, `coastPlace`.
  `coastMeshOf` comes with its strokes rewritten (step 7).
- **Step 8 (18):** the lines of `SEA_N`, `SWELL_N`, `SEA_NODES`, `SEA_WEIGHTS`, `ROLL_DAMPING` and
  `ROLL_NAMED_SHARE`; `wavesOf`, `responseOf`, `sigOf`,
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

This is for the other hand (nudge 191 (a)): every file the pilot changed or added against its base,
and where each piece is in this plan. A piece this list misses is a hole in the plan. The base is
ebba8e5c, the pilot's merge-base with `pkg-90`. Its merge-base with the trunk is 83c6ac9c; the two
commits between touch only two lines of the decisions document, so the base is right for code.

### `client/shipgl.js` (new; 3,267 lines)

All 160 units are placed in section 8.

### `client/app.js` (2,205 lines against its base's 863)

**The switches in `init`, and the keys:** section 4, and the keys page.

**The base's functions the pilot changed:**

| Function | The pilot's change | Step |
|---|---|---|
| `init` | the switches, the keys, `orbitControls`, `startCloth` | 1 and 1b (the view and g); each part's switch in its step; of the keys, the brackets and `\` alone (nudges 206 to 208; the keys page); each part's setting under its switch (step 3b) |
| `drawShip` | the WebGL view first, the SVG as the fallback | 1 |
| `onSnapshot` | `holdBearing`; asking the pilot's route | 3 (`holdBearing`); 6 (the ships in sight served) |
| `noteAction` | each fresh round through `ripple` and `rolled` | 4 (`ripple`); 19 (`rolled`) |
| `actionFrame` | frames while the WebGL's flashes or smoke are alive | 4 |
| `shipPicture`, `picture` | `&picture=pilot` | 9 |

**The pilot's new functions (43):**

| Function | What it does | Step |
|---|---|---|
| `drawShipGL` | the WebGL view's draw | 1 (rewritten); its branches back in steps 3 (the orbit, the SVG's layers hidden, its words as a notice), 4, 6 (the scene's eye), 7 and 8 |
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
| `sketchOf` | `&sketch=` | 6, not carried: a builder's pose tool the owner did not play (nudge 203) |
| `coastOf` | the coast's file and its place | 7, departs: served in her frame |
| `seawayOf`, `seawayNow` | the seaway from the served sea | 8 |
| `ridden` | the ships in sight riding the seaway | 8 |
| `rollOrderOf`, `sideOf` | the order to fire on the roll; a gun's side | 8 |
| `rolledTick`, `placeAgain`, `rolled`, `rollShare` | her rounds drawn on the named roll, and its measure | 8, by the lead's ruling (A) |
| `pilotPictureGL`, `rippledOf`, `pilotPictureDrawn`, `composedPicture` | the pilot's picture | 9 |
| `flagsDrawn` | V-g24's check of her flags under every combination | 5, as a committed test |

**The pilot's new constants and state:**

| Name | What it holds | Step |
|---|---|---|
| `glView` | the view's state: each part's switch and what it keeps between draws | 1; each part's fields in its step |
| `ORBIT_TILT`'s line | the orbit at home: 4° up, at 0.7 of the distance at which she fills the view (`ORBIT_HOME_ZOOM`); its turn, 0.4° a pixel, and its zoom's step | 3 |
| `CLOCK_LAG_S`'s line, `pageClock` | the game's clock as drawn, eased | 3 |
| `LANTERN_WORDS`, `LANTERN_TURN` | `&lanterns=` (the key y's turn not carried) | 3 |
| `SCENE_EYE_M`'s line | the eye 400 m off with the ships or the coast and the orbit off, the visibility when none is served, the stand-ins' count | 3 (the visibility, for the haze); 6 and 7 (the scene's eye); 9 (the picture's eye); the stand-ins' count not carried |
| `RIPPLE_S` | a broadside's ripple | 4 |
| `nightKept` | the night signals' kept state | 4 |
| `CHECK_SWITCHES`, `CHECK_DIFFER` | V-g24's check | 5, as a committed test |
| `SHIPS_MAX`'s line | the ships in sight drawn (four), and the distances within which their lines (1,500 m), flags (4,000 m) and cloth (1,000 m) are drawn | 6, as the pilot's (nudge 203) |
| `pilotShips` | the pilot's route's answers and the ships' drawings | 6, departs: served in the snapshot |
| `COAST_FILE` | the pilot's piece's address | 7, departs: served in her frame |
| `seaView`, `SEA_LOG_MAX` | the seaway made, and the named roll's log for its measure | 8 |
| `PICTURE_SS`'s line | the picture's supersampling and its shadow map | 9 |

**The export tables** (the other hand's hole 8). The pilot's tools, made committed tests in steps 5
and 8, read them:
- `root.ShipGL` gains, each in its step: `lanternsOf`, with `coons` and `earClip` (3; the pilot
  exported those two from its first frame, and no file reads them); `nightShow`, `ROCKET_S`,
  `FALSE_FIRE_S`, `signalLampsOf`, `signalFlashesOf` and `signalSmokeOf` (4); `intoHers` (6);
  `coastMeshOf` (7); `wavesOf`, `seawayOf`, `seawayAt`, `ridingAt`, `nextRoll`, `trainsAt`,
  `stateAt` and `motionServedAt` (8);
- `FreeSailApp` gains `glView` (3), `flagsDrawn` (5), `pilotShips` (6, as the served ships),
  `seaView` and `rollShare` (8).

### The other client files

| File | The pilot's change | Step |
|---|---|---|
| `client/index.html` | the canvas and the script's tag | 1 |
| `client/style.css` | the canvas over the SVG view (three lines) | 1 |
| `client/projection.js` | the whole sail's path kept on a cut piece (`piece.whole`, three lines) | 1 |
| `client/coast-cartagena.json` | the pilot's piece of coast, with its latitudes and longitudes | 7, departs: served in her frame from the chart's heights (package 147); the file a test's comparison, not the game's source (nudge 212) |
| `client/coast-cartagena.licence.txt` | its source's licence | 7: beside the comparison it covers; the source's notice in the chart's manifest and the about text are package 147's step 1 |

### Beside the client: the pilot's server and tools

| File | What | Step |
|---|---|---|
| `freesail/ui/pilot_ships.py`: `own_lights`, `night_signals`, `_locker` | her lights and night signals, which the snapshot left out | 3 (her lights), 4 (her signals): in the snapshot |
| `freesail/ui/pilot_ships.py`: `ships_in_sight`, `awake_snap`, `_sails`, `_rig`, `FarCopies`, `ship_graph_of`, `relative_place`, `_heading_rad`, `_bearing_between` | the ships in sight and their drawings | 6: in the snapshot and the game's routes |
| `freesail/ui/pilot_ships.py`: `coast_place` | the coast's offset from her | 7: the piece served in her frame |
| `freesail/ui/pilot_ships.py`: `own_sea`, `SeaCarry`, `train_carried`, `_train_targets`, `_ground_way`, and the lines of `SEA_EASE_S`, `CROSS_SEA_RAD`, `SEA_TRAINS`, `SEA_PERIOD_S`, `SEA_MOTION`, `SEA_NODES` and `SEA_WEIGHTS` | the sea and her motion, carried and eased | 8: in the engine's serving, as phases carried in the water, eased as the pilot's (20 s); `_ground_way` not served |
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
- **Fault 98, the chart's sources (nudges 222, 227 and 228):** the line at the chart's foot was
  built (`pkg-135-attribution`, 97d17b2d) and is withdrawn by the owner's word, unmerged: no
  word of today stands on the page in play. The sources go to one credits section out of the
  way of play, a small hash of its own (`pkg-135-credits`), whose place is proposed in section
  12. The chart's words crowding at its foot in a small panel (carried fault 105) are the
  trunk's again: a small mend of its own, or with the next step that touches the chart's panel.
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
- **The lead's ruling (A),** the rounds drawn on the roll carried in step 8 as a departure from
  the game's moment by at most the roll's wait, told to the owner with this plan.
- **Her hull's two lights** (the owner's V-g46, the lead's nudge 205): both kept through the
  steps, the pilot's flat light the default and step 1's smooth light by a tester's switch. At the
  end, when the whole is put forward as meeting the pilot, both side by side in the whole view, in
  the same states. The owner chooses, and the other goes.
- **The page's keys** (the owner's V-g47; the keys page; the lead's nudge 208): today's view's
  small hash goes to the lead first, built on `pkg-135-keys`; `\` is kept by the lead's ruling,
  told to the owner and the owner's to overturn, the key and its words going together if it is;
  the harbour's visual settings go to the owner with step 3b.
- **The sun served once a game minute** (section 2, "The sun"), with step 3, the owner's to rule
  beside the lead.
- **The default view,** asked after step 9.
- **The spars' sources** (step 18) and **step 19's physics,** each before its step is built.
- **"The damage drawn"** (nudge 176), before step 13 is planned.
\n
## 12. Where the credits stand (nudge 228), proposed

- **In the harbour, a sixth tab, `credits`, after `settings`:** the chart's sources whole as
  `/api/chart` serves them, set as text, with each licence named and the game's other notices;
  nothing on the game's page, whose header's `harbour` link already opens it.
