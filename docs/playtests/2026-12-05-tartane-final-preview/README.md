# The tartane's reported hash, in a live preview (5 December 2026)

The owner sailed the trader *Saint-Pierre* (`data/ships/tartane.yaml`) in a browser preview of
her reported hash, `claude/pkg-90-tartane` at b00323a2. It ran in a scratch worktree on the
coordinating machine, never pushed. The game was started at seed 7, the wind N at 12 kn, heading
S from rest.

## The owner's note (a note, not a ruling)

Verbatim, recorded in `docs/design/Decisions-Package90-2026-11.md` Part F, row T-v4:

> "My main visual note is that the Tartane is solid, and I like that the lateens press against the
> mast visually when on the incorrect side. The lateens also pinch towards the mast at the center
> when on the correct tack, though, whereas they should fill to their normal shape when on the
> correct side of the mast."

And the owner's guess at the cause, the same day:

> "If I had to guess, it is something relating to how the sail is rendered to press against the
> mast on the wrong tack, as it appears correctly when on the wrong side, it just doesn't fill out
> fully as most of the sails do when on the correct side, visually."

## The pictures

1. **The bad hand, on the beam** (`pictures/1-bad-hand-on-the-beam.jpg`), 04:17: on the starboard
   tack heading W after `steer 270`, her lateens lying on their masts. This is the look the owner
   likes.
2. **Aback after `trim sails`** (`pictures/2-aback-after-trim-sails.jpg`), 04:22. See the finding
   below.
3. **Boxed off** (`pictures/3-boxed-off-full-and-by.jpg`), 04:37: after `box her off`, full and by
   on the larboard tack.
4. **The good hand, from the quarter** (`pictures/4-good-hand-from-the-quarter.jpg`), 05:13: on the
   starboard tack heading WNW, both lateens shifted by the owner to leeward of their masts. This
   is the view the owner had when giving the note.
5. **The good hand, close up** (`pictures/5-good-hand-the-pinch-close-up.jpg`): the same moment from
   the larboard beam (her lee side). It is the ship view's own drawing, set large in the browser
   for the picture (no game state changed). The great lateen's leech bows in toward the foot of
   its mast, and the mizen's likewise.

## What the drawing does there (`client/projection.js` at b00323a2)

- **The same on both hands.** `lateenCut` lays a whole lateen as a flat cloth swung about its
  slings by its sheet's angle. The slings are at the mast, so the cloth passes through the mast
  at the yard. The hand (`lug_side`) moves it only a mast's half-diameter (`LUG_LEE_OF_MAST_OF_BEAM`)
  to the side its yard hangs. Nothing else in the drawing differs between the hands. So on the
  good hand the cloth is drawn as it is on the bad hand: against its mast, the owner's guess.
- **The leech bowed in.** `quadSail` bellies each edge along the cloth's normal, away from the
  wind (`edgeControl`). Sheeted off (0.56 rad on the great lateen here), that normal points to
  leeward and forward, about 0.53 of it forward. Seen from the side, the leech's middle is drawn
  toward the mast, about 40 of the picture's pixels off the straight line from peak to clew.
  The great lateen's clew is on deck at the foot of its mast by her file (Forfait p. 121, as her
  design reads it), so the bowed leech meets the mast there and the cloth looks pinched.
- **What is wanted.** On the good hand the cloth stands clear of its mast to leeward and fills to
  its cut, as the other fore-and-aft sails do. On the bad hand it stays pressed on the mast as now.

**Sent to the viewer's builder** to mend at the cause, and to look for it in the lugs and the
settees, which are drawn the same way (`lugCut`).

## Corrected: why only the great lateen pinches (the owner's comparison)

The owner then compared her three whole lateens on both hands, verbatim (Part F, row T-v4b):

> "I compared the bouffette and the main lateen again, and the mizzen, and only the main seems to
> have this noticeable pinch on the correct tack. The mizzen appears correctly on both tacks. The
> bouffette appears correct on the correct tack, and still filled on the incorrect tack, rather
> than pressing against the mast."

So the edge belly above is not the cause, or not the chief one. The cause is where each clew sits
against the drawing's swing:
- **The swing.** `lateenCut` swings the whole cut rigidly about the vertical through its slings,
  by the sheet's angle.
- **The great lateen.** Its clew is on deck at the foot of her upright main (her file, Forfait
  p. 121), directly under the slings (dx 0.00 m). So it never moves while the peak swings to
  leeward, and the cloth converges on the mast's foot on either hand.
- **The mizen** is 0.85 m forward of its slings (its mast raked aft 10°), and **the bouffette**
  1.20 m. Both swing.
- **The press the owner likes** on the bad hand comes from the same geometry, on the great lateen
  and the mizen. The bouffette has none.

**What is wanted:**
- on the good hand, each whole lateen fills as the mizen does, its clew going out with its sheet;
- on the bad hand, each presses on its mast as the great lateen and the mizen do now, the
  bouffette too.

## A finding on her handling (to her builder, to be read and diagnosed)

- **The run:** from rest heading S, `set plain sail`, then `steer 270` (W, the wind on the beam).
  Her lateens stood on the bad hand: the game said so and told the player to shift them.
- **The spin:** `trim sails` braced the topsail yard to the wind and trimmed the sheets. At 04:18
  she was taken aback ("the sails pressed against the masts"), spun through the wind and fell off
  on the larboard tack.
- **The silence:** nothing was said while she lay aback from 04:24 to 04:32. That is carried
  fault 76's silence, already known.
- **The way out:** `box her off` served her, full and by at 2.6 kn within a minute.
- **New:** the spin from a single trim on a beam reach with the lateens on the bad hand. Whether
  her own file reaches it, or the engine's trim of a whole lateen on the bad hand, is for her
  builder to read before the owner rules on it.

## The topsail over the tréou (the owner's second note)

The owner set the tréou and asked whether the change to the topsail was intended. Then, verbatim
(Part F, row T-v5):

> "I like the idea of sheeting it to the treou yard, it may just need some adjustment of how the
> drawing changes. You can get a picture with the topsail currently set alone to see the
> difference, I think if the upper part of the sail did not become narrower, and the sheeting to
> the yard was a bit less extreme, it might be right."

Both pictures are the ship view's own drawing, set large, from larboard 101° from the bow, on the
larboard tack:
6. **The tréou set** (`pictures/6-topsail-over-the-treou-set.jpg`), 05:46. The topsail's head is
   about half its yard. Its clews are at the tréou yard's arms, the sail a tall trapezoid.
7. **The topsail alone** (`pictures/7-topsail-alone.jpg`), the tréou taken in. Head and foot are
   0.9 of its yard (9.04 m of 10.05 m, measured on the drawing's paths), 6.2 m deep.

**What the drawing does** (`squareCut` in `client/projection.js`):
- **The clews:** with a standing yard below, it hangs the clews at `CLEW_SPREAD` (0.9) of that
  yard, 12.0 m on the tréou's 13.32 m yard.
- **The head:** it solves the head from the sail's area over the gap between the yards. That is
  2 × 58 / 7.8 − 12.0, about 2.9 m, clamped to half her topsail yard, 5.2 m. So the head narrows
  from 9.35 m to 5.2 m.
- **Why her topsail alone:** she is cut loose-footed, 0.9 of her own yard, for flying with no
  yard below (decision 8). Her report found her topsail the one square sail over a flying yard,
  with the coastguard's. Whether any other ship's square sail has its head clamped this way is
  the viewer's to check.

**Sent to the viewer** with the good-hand mend, in the same hash, which her hash waits for: keep
the head as cut when the tréou is set, and sheet the clews to the tréou yard less widely.

## The viewer's hash a1f9330 seen live (T-v4b and T-v5 mended)

**The tree:** a scratch tree, never pushed: her branch at a3e3644 with the viewer's hash a1f9330
merged in, her two files regenerated byte for byte. The game was started at seed 7, the wind N at
12 kn, heading 292. Then `set plain sail`, `steer 290` and `trim sails`; at 20 minutes she was on
the starboard tack, both lateens on the good hand.

8. **From her lee beam** (`pictures/8-viewer-a1f9330-good-hand-lee-beam.jpg`). Square on her beam
   the great lateen's clew still stands over her main's foot: it goes out toward the eye there,
   and its place fore and aft is her file's (the viewer's report).
9. **From her lee quarter, 146° from the bow** (`pictures/9-viewer-a1f9330-good-hand-lee-quarter.jpg`),
   as picture 4. Both lateens fill clear of their masts, the great lateen's clew well out from
   the mast's foot.

**The owner's word**, verbatim (Part F, row T-v6): "Much better, and good to merge by me."
