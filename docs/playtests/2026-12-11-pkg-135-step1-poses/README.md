# Package 135, step 1: the set poses drawn through WebGL2, by day and by night (11 December 2026)

The step's hash is 0a384ff6 on `claude/pkg-135-step1` (its report at 8baf3b1e,
`docs/design/Report-Package135.md`). Its report leaves the pictures to the coordinating session.
These were drawn on the coordinating machine from a worktree of that branch. Nothing of the
branch was changed.

## How they were drawn

They come from the step's own harness page (`tests/test_ship_gl.py`'s `HARNESS` and `DRAW`): a
blank page with the stylesheet and the view's four scripts, a 960 by 600 canvas, and each pose
built as `tests/test_ship_gl_depth.py`'s `POSES` builds it. That is the graph and snapshot of a
bare ship, with her sails set as the pose names them and her heel at 0.1 rad.
- **The sun:** the test's own. By day it is `DAY_SUN`, abaft her starboard beam and 35° up, with
  her shadows on. By night it is `NIGHT_SUN`, 20° below on her beam, with no shadows.
- **The sky:** the canvas's picture laid over the sky colour the renderer reports.
- **The browser:** the machine's installed Chrome, through Playwright, drawing by software
  (SwiftShader), as the suite's browser does. No browser was downloaded.
- **The script** is a scratch file, never committed.

These pictures are a showing, not a pin. No committed test pins the bytes of a WebGL picture
(the lead's nudge 168, point 5).

## Read this first: these are depth poses, not a ship sailing

The poses were built to try the depth buffer, not to show a ship as she sails. Each bare ship is loaded with her sails set and **every yard left square (0°)**. In the working poses the wind is 60° on her starboard bow, so the wind is on the fore side of every square sail: **every square sail is aback**, though no sail is flagged `backed`. Step 1 has no piece to lay a sail aback against its mast (the pilot's `aback`, step 1b's by the lead's nudge 191), so each belly is drawn aft through its mast. That is what the owner saw as masts through the sails (Part F, V-g44 and V-g44a; the lead's nudge 193).

Pictures for the owner are taken from the game from now on: a ship sailing, her yards trimmed by her own orders, and beside each the pilot's picture of the same state.

## The pictures

`facing` is the bearing the view is taken from, from her head toward her starboard side.

| File | Pose | What it shows |
|---|---|---|
| `three-decker-light-day-315.png` | the three-decker with her light sails, from 315°, heeled | the depth buffer at the painter's worst view (137.8 m² wrong for the painter) |
| `three-decker-working-day-135.png` | the three-decker under working sail, from 135° | her sails' shading and shadows from abaft her beam |
| `74-working-day-45.png` | the 74 under working sail, from 45° | from forward of her beam |
| `74-working-night-135.png` | the 74 under working sail by night | the night's light: no shadows, the dark sky |
| `hermaphrodite-brig-light-day-315.png` | the hermaphrodite brig with her light sails, from 315° | the step's worst view (0.045 m², her fore lower studding sail by her head) |
| `hermaphrodite-brig-working-day-135.png` | the hermaphrodite brig under working sail, from 135° | her fore-and-aft main and square fore |
| `tartane-with-her-bouffette-day-45.png` | the tartane with her bouffette, from 45° | V-d's figure eight, drawn whole |
| `tartane-with-her-bouffette-night-135.png` | the tartane by night | the night's light on a small hull |

The other 27 drawn (each pose from 45°, 135°, 225° and 315° by day, and from 135° by night) were
kept on the coordinating machine.

## Not shown here

- **The game's own page** at `?view=webgl` (the key g), with the caption's band and the words
  under the pointer. Its ship pane is small in the preview pane, so the owner's own browser is
  the place to see it.
- **The sun** in these pictures is the test's set sun. In the game, the step works it from the
  ship's clock and her reckoning, as a named stand-in. The true sun is step 2's.
