# Package 135, step 1: the plan

The pilot's builder, 10 December 2026, for the lead (nudge 165, (ii); nudge 166 read). Nothing
here is begun. Facts are the trunk's at 6040f374.

1. **Base.** A branch from the trunk after the tartane joins, from no branch holding b5d60d36;
   ONE hash at the gate. The pilot's parts are read anew file by file; its branch is never
   merged.

2. **What it builds.** The renderer made whole: the dashes; the words under the pointer from a
   pass that numbers each figure; a lost context restored, and today's SVG taken up where
   WebGL2 is missing or lost; vertices kept and strokes instanced; the hull from her stations
   (served already, stage 0H); the caption in its own band, fitted to the width. Then the
   sun's light by the hour, and the shadows of hull, masts, spars and sails on herself and the
   sea. Today's view stays the default until the owner's word. What a player and a seat are
   served differently: in step 1, nothing new to either.

3. **Scope by file.** `client/shipgl.js`, new: the renderer, with a hook handing the tests its
   two passes. `client/app.js`: the switch (`?view=webgl`, the key g), the fallback, the sun.
   `client/index.html`: one script tag. `client/style.css`: the canvas, the caption band.
   `client/projection.js`: at most the pilot's three lines, a sail's whole path kept on its
   piece, which the SVG never reads (or, if the lead would have the file byte for byte,
   `shipgl.js` takes the path itself). Three new test files; the bounds in
   `docs/dev/TuningNotes.md`; the report. Nothing under `freesail/` or `data/`.

4. **Tests.**
   - **The depth checker,** committed: V-d's method in Python and numpy over the two passes
     read back from the suite's Chromium. A fault is a pixel showing a farther figure beyond
     0.3 m, its four neighbours faults too. The three-decker, the 74 and the hermaphrodite
     brig at 60° and 135°, 16 views each; the tartane's 22. The pilot had 0.00 to 0.41 m² a
     view against the painter's 2.4 to 51.5; the bound is measured on the hash and written
     in TuningNotes.
   - **The pictures,** in the slow tier as `tests/test_pictures.py` is: each pose over the
     day's floors; the words under the pointer right at set pixels; a context lost and
     regained; a page refused WebGL2 drawing today's SVG.
   - **The payload test** (item 7). **The SVG's tests** untouched, passing as they stand.

5. **Not moved.** The model's picture: its PNG for set poses hashed on base and hash, one
   machine, equal, until its own step. Every pinned picture and pin. Today's view with its
   clock's clamp, its tint and its sail aback; the eased clock waits for the first step that
   draws motion between snapshots.

6. **The rules untouched.** `core.world.fingerprint_of` on the base's tree and the hash's, both
   values in the report, equal. It reads only `freesail/**/*.py` and `data/` (less the tiles);
   `git diff --stat` from the base names only `client/`, `tests/` and `docs/`.

7. **The payload test.** Step 1 adds no route: the view reads the socket's hello and snapshots
   and `/api/ship`. The test plays a world on the sphere, one on the plane and an observer's
   view, her reckoning a mile off her truth, walks every key, and holds each value bearing on
   a place to a declared reason; it fails on her true latitude, longitude or run, and on any
   served place plus served offset nearer her truth than her reckoning. Today it would find:
   - the sphere: `ship.x`, `ship.y` None; the reckoning her account; strangers and sightings
     a true bearing with the eye's estimate of distance, a fifth either way: a sight she is
     owed, so declared.
   - the plane: `ship.x`, `ship.y` her true run from the start, and no reckoning. The lead
     rules whether the plane, with no globe to add it to, is exempt; step 1's sun reads none.
   - the observer's view: the reckoning block is the truth by design, no hull followed;
     declared as its exception. `/api/ship`: parts and sizes, no place.

8. **The sun.** Proposed: worked in the page from the ship's time and the reckoning's latitude
   and longitude, nothing served; on the plane a declared latitude (the pilot's 50° N). It is
   off the true sun by her reckoning's error, a minute of arc a mile against the sun's
   thirty-two, its setting a few seconds a mile. The true sun's bearing and altitude served
   would be a sight without a sextant, two of them a fix. If the owner wants it, the engine
   serves it in step 2, in her frame and rounded, under the payload test, with the almanac.

9. **Not in step 1:** her lights, the night eye, clouds, weather, stars and moon (step 2); guns'
   flashes and smoke; cloth; ships in sight; the coast with heights for what is seen from the
   water, dangers first, and marks (step 9); the model's picture; the seaway.
