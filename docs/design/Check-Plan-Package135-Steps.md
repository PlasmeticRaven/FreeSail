# Package 135's plan of the steps, checked against the pilot (the other hand, nudge 191 (a))

The coordinating session, 11 December 2026. An independent reader, apart from the plan's builder,
checked `docs/design/Plan-Package135-Steps.md` on `claude/pkg-135-plan` at 5dd24fa7. It read the
plan against:
- the pilot at 409042f1 on `claude/pkg-90-webgl-pilot`;
- step 1 at 0a384ff6 (its report 8baf3b1e);
- step 1b at 54731515.

Each of the pilot's top-level units in `client/shipgl.js` and `client/app.js` was compared by body
against step 1 and 1b, ignoring comments. Three of the findings were confirmed here by hand:
- the pilot's flat hull normal (`meshOf`, `n = how === SOLID ? out : newell(pts)`, shipgl.js 900)
  against step 1's `ruledNormals`;
- the orbit hiding the SVG's `.sky, .sea, .sea-line, .effects` (app.js 852 to 860);
- the rounds on the roll held to step 19.

The plan's base: the merge-base with the trunk is 83c6ac9c, not ebba8e5c. ebba8e5c is the
merge-base with `claude/pkg-90`. The two commits between touch only two lines of the decisions
document, so the base is right for code.

## Holes: the pilot has it, the plan does not place it

1. **The cloth's drawing and shadow branches have no step.**
   - Where: `shipgl.js` `draw` (`clothPass` 2126, `otherCloth` 2143); `shadowPass`'s cloth fills
     (2263) and the `sent`/`clothUp` return (1950); `render` 3156 and 3213, with `clothMoves` in
     the shadow key (3220); `contextOf`'s `c.clothParts` (1865).
   - §8's `draw` row names steps 3, 4, 6, 7 and 8, not 5. Its `shadowPass` and `LAYOUT` rows give
     steps 4 and 6 only.
   - Without these, the flags as cloth would not be drawn, nor cast or take shadow.
2. **The rounds on the named roll (V-g29) wait for step 19.** But §2 says that after step 9
   "every switch the owner played is drawn at least as the pilot drew it". The owner played `sea`
   with this timing and approved it. Either the step-9 claim or the deferral changes, by a ruling.
3. **Opening in the orbit hides all gunfire from step 3 until step 4** (`app.js` 857). In the
   orbit, the pilot's `drawShipGL` hides the SVG's `.sky, .sea, .sea-line, .effects`. With the
   orbit the default from step 3, the SVG's flashes and smoke go, and the WebGL's arrive only in
   step 4. The plan does not say what is drawn meanwhile.
4. **The orbit's eye vector in the fragment shaders is not placed** (`FS` 1086, 1099, 1108;
   `SMOKE_FS` 1323, 1333). §8's `FS` row lists only the lamps, the flashes and the haze. Without
   `uOrbit` and `uEyeW`, two-sided faces and cloth seen from behind are lit from the wrong side in
   the orbit. This is "lighting".
5. **The 400 m scene eye is placed thinly** (`SCENE_EYE_M`, `view.eye`; `app.js` 370 and 788 to
   797; the picture at 1395). It appears only in §9's constants row ("6 and 7 (the eye)"), not in
   the bodies of steps 6, 7 or 9, nor in §4's `e`/`c` rows. It is the perspective camera with
   ships or coast and the orbit off (V-g8's "evocative" scene), and the model picture's camera.
6. **The key `a` and `&aback=` never return.** §4 says each switch and key stays for comparison;
   1b has neither, and no step gives them back.
7. **Constants on lines placed in later steps are needed earlier.**
   - Step 3's `ORBIT_SEA_FS` reads `MAX_FLASHES` (step 4's line), and `MAX_WAVES`, `SEA_MARCH`
     and `WHITECAP_ABOVE` (step 8's lines).
   - `draw`'s orbit-sea branch reads `WHITECAP_MS`.
   - Step 3's lanterns in `render` read `MAX_GLOWS`, on step 4's `FALSE_FIRE_K` line.
   - So these units cannot come back whole as the pilot's text in the step §8 counts them in.
8. **The export tables are not named:**
   - `root.ShipGL`: the seaway functions, `ROCKET_S`, `FALSE_FIRE_S`, `coons`, `earClip`;
   - the extra `FreeSailApp` fields: `glView`, `pilotShips`, `flagsDrawn`, `seaView`,
     `rollShare`.
   The pilot's tools, which steps 5 and 8 make committed tests, read them.
9. **The sea's easing on the server is not named** (`pilot_ships.py` `SEA_EASE_S` 180,
   `CROSS_SEA_RAD` 181). V-g36's "no jump" comes from easing each train over 20 s. Step 8's
   "served as phases" must keep it.
10. **The orbit's instructions go into the ship's log** (`app.js` 854). By nudge 193 item 5 the
    log is the world's, so this wants a panel notice. Minor.

## Misstatements

1. **Units step 5 calls "as the pilot" don't fit step 1's stroke layout.**
   - `laidStroke` (1549), `clothOf`'s stroke writes (1782 to 1785), `coastMeshOf` (2402) and
     `draw`'s cloth counts write the pilot's 6-vertex, 20-float stroke (`STROKE_FLOATS`,
     `LAYOUT.stroke`).
   - Step 1 replaced that with instanced segments (`SEG_FLOATS = 22`, `SEG_IN`).
   - So `laidStroke` and `clothOf` (step 5) and `coastMeshOf` (step 7) are rewritten, not
     carried. §8's `FILL_FLOATS`/`LAYOUT` row ("they stay") hides this.
2. **The `shadowPass` row is wrong.** It says this in §8, and again in §3's step 4 ("shadowPass's
   shadows on the smoke") and step 6 ("ships in sight in … shadowPass").
   - The pilot's `shadowPass` draws neither: the smoke takes shadow in `SMOKE_FS`, and the ships
     in sight never cast (only `ships[0]`).
   - What step 1 cut is the cloth fills casting and the world placing (`uTurn`, `uAt`, `uCurve`).
3. **Step 1's count.** §3 says step 1 carries "60 of the pilot's units as they stood". At 0a384ff6
   it is 55: `sparStops`, `segmentHit`, `edgeDistance`, `rim` and the `ABACK_*` line arrive with
   1b. The 60 holds at 1b.
4. **Step 1 already redraws on resize.** §5 and §7 call the resize redraw step 3's own and step
   1's canvas "as the pilot". Step 1 and 1b already redraw on window resize (`if (glView.on)
   drawShip()` in `init`). The pilot did not.
5. **Step 7's coast placing.** The plan says the pilot placed the coast "from her reckoning
   (`coastPlace(here)`)". With the pilot's server running, as played, it used the served offset
   (`coast_place`, then `from`, `coastOf` 411 to 416); the reckoning was only the fallback.
6. **Step 6's lanterns.** "Their lanterns in `lightOf`": the ships in sight's lanterns are added in
   `render` (3186 to 3192, through `intoHers`); `lightOf` returns an empty `lamps`.
7. **Small ones:**
   - `styleOf` gained about eight lines, not two;
   - "1b moved three constants": `ROD_RADIUS` and `ROD_NUDGE` moved onto the `SPAR_RADIUS`
     line, and the four `ABACK_*` moved onto `ABACK_SHIFT`'s line, values unchanged;
   - §9's "0.7 of the reach" for `ORBIT_TILT` is another quantity in `orbitOf` (§6 has it right).

## Departures without one of the four reasons, or not labelled

1. **The rounds on the roll held back (step 8).** The reason given, "the picture and the game must
   not part", is not one of the four. Ruling 4 puts the engine's roll phase last but does not
   forbid the pilot's page-side timing, which the owner approved (V-g29). It wants a named ruling
   or the owner's word (hole 2).
2. **The hull's shading departs, unnamed.**
   - Step 1 lights her side with smooth normals across stations (`ruledNormals`).
   - The pilot lit each hull figure flat by its outward normal (`meshOf` 900).
   - P1 covers laying the hull from her stations, not this change of light, and "lighting" is the
     owner's complaint.
   - Show it beside the pilot's, or carry the pilot's.
3. **Opening in the orbit (step 3).** The reason is the plan's reading of nudges 191 and 194, not a
   ruling that names it. It also leaves open whether the orbit turns with her (the pilot's
   default) or holds its bearing to the world.
4. **The fixed view's sea at full width (step 3).** This departs from the pilot's fixed view,
   whose band was the box's width, but §5 calls it "as the pilot". Its reason (nudge 194) exists;
   label it a departure.
5. **1b's widened press,** labelled "departs, measured". It mends a fault, not a measured cost; its
   reason is nudge 191 (b).
6. **`sketchOf` dropped as "a pose tool".** That is not one of the four. The lead's rule 1, or
   V-g40, would serve: it draws a ship that is not there.
7. **The ships in sight's detail distances** (`SHIPS_MAX` line 438: at most 4 ships, lines within
   1,500 m, cloth within 1,000 m) are replaced by "the lead's distances". Ruling 8 covers flags
   only.
8. **Unlabelled in step 1:**
   - the canvas's `pointer-events: none` dropped (for the words under the pointer);
   - the redraw on resize (misstatement 4).

## The look (§6 and §7)

**Traced right:**
- the lens (`ORBIT_FOV`, `ORBIT_TILT`/`ORBIT_HOME_ZOOM`, `orbitOf`) and the earth's curve;
- the sea (`ORBIT_SEA_FS`, `SLOPE2`, `SUN_RADIUS`, whitecaps at 5.5 m/s);
- the sun and light (`sunAt`, `lightOf`, `TRANSMIT`), the 2,048-pixel shadow map;
- lanterns, cloth, flashes, smoke, ships and coast;
- the whole panel (`#ship-view` `flex: 1`, the canvas sized at the pixel ratio in
  `drawShipGL`, no redraw on resize in the pilot).

**Unassigned or only implied:**
- the orbit's eye vector in `FS` and `SMOKE_FS` (hole 4);
- the hull's flat against smooth light (departure 2);
- the Fresnel sky on the water and the sun's aureole: carried inside `ORBIT_SEA_FS`, not named;
- the lamps' glow size and halo by night (`draw`, 8 + 40 × night px);
- the SVG's layers hidden and the SVG lifted over the canvas in the orbit (hole 3);
- the 400 m eye's perspective and haze (hole 5);
- the cloth's shadows (hole 1).

## Spot-checks that held (over 25)

- 160 units in 3,267 lines; 1b at 2,038 lines, step 1 at 1,592.
- **The counts:** 60 (at 1b), 1, 20, 79 and 26, with every name in the 79 and the 26.
- **The constants' lines:**
  - `ORBIT_TILT`: 4°, 0.7, 0.4° a pixel, the zoom step;
  - `SCENE_EYE_M`: 400 m, 10 nm, 4 ships;
  - `SHIPS_MAX`; `PICTURE_SS` (2 and 2048); `CLOCK_LAG_S`.
- `SEA_SHADE` on `SHADOW_PX`'s line, which step 1 dropped.
- **What step 1 took from the pilot's units:**
  - `lightOf` lost only `lamps`;
  - `SEA_VS`/`SEA_FS` lost only the lamps and the haze;
  - `COMMON`'s removed uniforms are as listed.
- `sunVector` reads the reckoning plus `ship.x`; `sunStandIn` reads `east = 0`.
- **Identical to the pilot's:** `parseColour`, `clipFlat`, `uprightAt`, `depthTexture`,
  `release`, `sunAt`, `shadowSerial` and `SHADOW_FS`.
- `pressedBy(..., false)` is the pilot's `pressed` exactly.
- §9's 43 app.js functions, 17 constants, and the changes to `drawShip`, `onSnapshot`,
  `noteAction`, `actionFrame`, `shipPicture` and `picture`.
- The three-line changes to `style.css`, `projection.js` and `index.html`.
- §9's `pilot_ships.py` list and §4's switches.

## Verdict

At the level of names the plan is complete and accurate. Every one of the pilot's units,
functions, constants, switches, routes and tools has a step, and the "carried as they stood"
claims hold when the code is diffed.

It is not yet ready for the owner. These want mending first:
- the cloth's drawing and shadow branches;
- the stroke layout (`laidStroke`, `clothOf` and `coastMeshOf` are rewrites);
- the `shadowPass` row;
- the constants that `ORBIT_SEA_FS` and `FS` need in step 3;
- the orbit's eye vector in the shaders;
- what step 3 draws of gunfire before step 4;
- the step-9 promise against V-g29's roll held to step 19.

These are targeted edits, not a rewrite. Two choices go to the lead or the owner as named
choices:
- V-g29's deferral;
- opening in the orbit (and whether it turns with her or holds to the world).

The hull's changed light is shown beside the pilot's.
