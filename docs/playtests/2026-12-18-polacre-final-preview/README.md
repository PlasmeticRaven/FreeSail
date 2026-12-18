# The polacre's named hash, in pictures (18 December 2026)

Her testing report (`docs/design/Report-Package90-Polacre.md` §25.3, on `claude/pkg-90-polacre`)
leaves her pictures to the coordinating session. These are they: both her files at her named
hash, `3a761e24`, in a scratch worktree on the coordinating machine, never pushed. Each game
began at seed 7, the wind N at 12 kn, heading WNW (292°), from rest with all sail furled.

**How they were taken.** The ship's own view (the plain view, the game's default), drawn by the
game's page in a headless browser at 1600 × 1000 and twice that density, its element saved
whole. Every order was given at the page's order line in its own words; no state was set by
hand. Each state's orders are listed with its pictures. The caption in each is the view's own:
her name, the side she is seen from and her heel.

## The trader, *San Antonio* (`data/ships/polacre.yaml`)

Under plain sail, trimmed by `trim sails`, full and by on the starboard tack at 3.8 kn:

1. `01-plain-sail-leeward-beam.jpg`: from her lee beam. Her wale (the owner's P-8) runs along
   her side below the ports.
2. `02-plain-sail-leeward-quarter.jpg`: from 135° off her bow.
3. `03-plain-sail-astern.jpg` and `04-plain-sail-ahead.jpg`: right astern and right ahead.
4. `05-plain-sail-lee-bow.jpg`: from 45° off her bow; the fore's rake and her great lateen.

Her own states, each given by its order:

5. `06-hove-to-leeward-beam.jpg` and `07-hove-to-leeward-quarter.jpg`: after `heave to`. The
   game said, at 4,398 s: "Hove to on the starboard tack, main topsail close reefed to the mast,
   foresail reefed, main staysail set, helm a-lee." Her main topsail is drawn aback and close
   reefed, her courses hauled up, her main staysail set.
6. `08-main-topsail-en-paquet.jpg` and `09-en-paquet-lee-bow.jpg`: after `take in the main
   topsail`: "Lowered the main topsail down onto the yard below and clewed it up there."
7. `10-lateens-on-the-bad-hand-leeward-beam.jpg` and `11-bad-hand-leeward-quarter.jpg`: after
   `set plain sail` and `trim sails` again (her main topsail and course set once more after
   picture 09), then `tack ship and leave the lateens`: "Tacked; braced up on the larboard tack,
   heading ENE (72°), the lateens on their masts."
8. `12-furled-leeward-beam.jpg` and `13-furled-lee-bow.jpg`: after `furl all`: her lateen yards
   along their masts with their sails furled on them.

## The polacre of war, *Angel de la Guarda* (`data/ships/polacre-of-war.yaml`)

9. `14-war-plain-sail-leeward-beam.jpg` and `15-war-plain-sail-lee-bow.jpg`: under plain sail,
   trimmed, as the trader above.

## Beside the merchant brig

10. `16-merchant-brig-leeward-beam.jpg`: the merchant brig *Industry* on the same road, the same
    hash.
11. `17-beside-the-merchant-brig-one-scale.jpg`: the polacre of war and the brig from their lee
    beams, each picture sized by its own drawing's metres (its view box) so that the two stand at
    one scale on one waterline.

## Seen, for the view's builder (not the polacre's file)

- **Her fore lateen is drawn full-size when hove to,** though the game has it reefed by her
  canvas's rule ("foresail reefed"). The plain view draws no reef on a lateen. With the bows
  (V-g48) after both ships join, or carried.
- **Her colours** are drawn as a plain red flag in the plain view, as other nations' are there;
  the WebGL view draws flags as cloth (package 135, step 5).

Nothing else seen differs from her file or her report.
