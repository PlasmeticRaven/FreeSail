# Plan: the guns and their carriages drawn in their true shape, and the frigate's quarterdeck

The owner's word is V-g51 of `docs/design/Decisions-Package90-2026-11.md` (on `claude/pkg-90`),
with V-g50, V-g53 and V-g73 to V-g76. Two pieces, each its own named commit, on
`claude/ships-guns`: **A**, how every ship's guns are drawn; **B**, the 36-gun frigate's quarterdeck
guns put right to their source. A is drafted and shown here. Nothing is named yet.

## 1. To look at

Each picture has the same eye, the same light and the same state of the guns on both sides: as
they are on the left, as drafted on the right.

| The pose | The picture |
|---|---|
| The frigate's guns through their ports | `pictures/ships-guns/frigate-ports.webp` |
| The frigate's quarterdeck, from where a player stands | `pictures/ships-guns/frigate-quarterdeck.webp` |
| One of her 18-pounders, close | `pictures/ships-guns/frigate-one-gun.webp` |
| The privateer schooner's side | `pictures/ships-guns/schooner-ports.webp` |
| Her deck: carronades, swivels and the long 12 | `pictures/ships-guns/schooner-deck.webp` |
| The long 12 on its pivot, close | `pictures/ships-guns/schooner-pivot.webp` |
| A long gun and a carronade secured, run in, run out and off the carriage (drafted) | `pictures/ships-guns/states.webp` |

**The carriages' colour is decided (V-g80)**: a set of guns a navy supplied is red-carriaged, every
other has plain wood. `pictures/ships-guns/carriages-by-supplier.webp` has the frigate, the merchant
brig and the privateer side by side. The "as drafted" pictures above are taken again with it.

## 2. What is drawn

One plain style for every ship: flat blocks, round barrels, three materials (iron, wood, rope), no
texture.

- **A long gun**: the button and its neck, the base ring, two reinforces each ended by a ring, the
  chase tapering to the neck, the swell of the muzzle, the bore seen dark in it.
- **Its truck carriage**: two stepped cheeks, the transom between them, two axletrees on four
  trucks, the bed and the quoin under the breech, the trunnions under their cap-squares.
- **A carronade**: short and thick, no trunnions; the loop under it bolted to its bed, the screw at
  its breech; the bed on a slide of two planks, chocked under the port and on two small trucks inboard.
- **A pivot gun**: the same cheeks on a long slide, on a turning block and four rollers.
- **A swivel**: its iron crutch on a wooden stock on the rail, and the bar it is pointed by.
- **Ropes**: a breeching and two side tackles to each gun, as lines. The breeching lies slack on
  the deck with the gun run out and comes straight as it runs in.
- **A port's lid hauled up**: a plank with a thickness, on two lanyards, and high enough to clear its
  gun.

Each gun's length, bore and breadths are those the game already serves; the carriages' proportions
are the period's common ones, read off no one drawing (judgement). The *Hermione* photograph and the
Greenwich model were looked at for the look of cheeks, trucks and breeching.

**What moves still moves (V-g53).** The solid stands by the same muzzle and trunnions as the plates
did, so a gun is secured, run in, run out, recoils and trains exactly as before, its carriage with
it; a carronade slides on its slide, which stays. Two things are new in what is *shown*, neither in
where a gun in service stands: a gun off its carriage has its empty carriage beside it; and a
carronade or a pivot gun off it lies beside its slide, a swivel on the deck, where it hung in the
air beside the rail.

**The plain view** (the one without the new drawing) keeps its simple plates, mended as in section 3.

## 3. Carried fault 466: mended at its cause

A carriage was cut off at the ship's breadth at the height of the *bore*, and she is narrower at the
carriage's foot. Every carriage, slide, bed and plate now stops 6 cm inside her drawn side over its
whole height and breadth. Measured over the fourteen armed ships, both sides, secured, run in, run
out and half way through the recoil; centimetres through the side at the worst:

| Ship | Before | Now |
|---|---|---|
| corvette | 24.3 | 5.9 inside |
| privateer schooner | 11.1 | 6.0 inside |
| hermaphrodite brig | 7.4, and 10.8 at her bow chasers run out | 6.0 inside |
| razee | 1.5, and 32.7 run out | 6.0 inside |
| brig | 2.6 | 6.0 inside |
| polacre of war | 1.6 | 6.0 inside |
| **frigate** | **18 secured, 59 run out** | 6.0 inside |
| **seventy-four** | **17 secured, 58 run out** | 6.0 inside |
| **sixty-four** | **32 run out** | 6.0 inside |

The last three were not on the fault's list. The frigate's and the seventy-four's are guns that fire
*over* the rail, which were never cut off at all; the sixty-four's is a lower-deck gun near her end,
of the fault's own cause, and shows only with the gun run out.

## 4. What it costs

The frame's time with twelve ships drawn, four of the eleven others within 300 m, in milliseconds,
the middle of twelve to sixteen frames, on the building machine's software drawing (no graphics card,
so a player's machine is far quicker; what counts is the one against the other):

| | The eye turning | A new snapshot | A broadside recoiling |
|---|---|---|---|
| In the frigate, before | 116 | 139 | 136 |
| as drafted | 139 | 177 | 185 |
| In the seventy-four, before | 129 | 164 | 160 |
| as drafted | 167 | 214 | 224 |

Kept down by: the fine shape for the player's own ship and for ships within 300 m, a plainer one
with no ropes beyond; a gun on a deck closed over from end to end (a seventy-four's lower deck)
drawn simpler behind its trunnions; and a gun's triangles kept while it stands still. A gun under a
quarterdeck or a forecastle is drawn whole, for the decks the viewer's builder is opening (V-g78).

## 5. What is changed, by function

For the viewer's builder, so that the two pieces of work can be joined without guessing.

- `client/shipgl.js`: **one line in `laid`** (`if (f.solid && solidly(...)) return;`, before a flat
  figure is laid), and **one new block** just above `laid`: `solidsLaid`, `solidInto`, `solidly`.
  No other function is touched, no shader, nothing in `draw`.
- `client/projection.js`: `portFigures` (an open lid carries its solid) and `gunFiguresAt` (its
  figures carry theirs; the plate's cut; the gun off its carriage) are changed. New, between them:
  `lidSolid`, `Shape`, `longProfile`, `carronadeProfile`, `muzzleOf`, `truckCarriage`,
  `carronadeBed`, `slideOf`, `pivotSlide`, `swivelMount`, `solidsKept`, `solidOf`, `closedOver`,
  `withinSide`, `withinHers`, `heights`, `posed`, `thrownOver`, `gunSolid`. `gunState` carries the
  carriages' colour. `deckEndFigures` is as it was, and so is the port's own dark face.
- **Outside the two files**: `client/scene.js`, `shipsIn` and one constant (`SHIPS_GUNS_M`), which
  tells a ship in sight's guns to be drawn fine or plain by her distance; `client/style.css`, the
  iron a shade lighter so that a barrel's rings show, the ropes' colour and the carriages' red.
- **The colour's own road** (V-g80): `freesail/ship/schema.py` (`FitSpec.carriages`),
  `tools/gen_ships.py` (`NAVY_SUPPLIED`), `freesail/core/gained.py`, `freesail/api/viewer_guns.py`
  (`carriages`), `queries.py` and `viewer_ships.py` (one line each), and twelve ship files.

**Piece B, when it comes, touches two functions of the viewer's builder's**: one line in each of
`profileHullFigures` and `formHullFigures` of `client/projection.js`, where a deck's painted strake is
laid, to run it by the long guns' sills past a carronade's lower port, with one new function beside them
(`portsOfItsSize`); and `askGraphs` in `client/app.js`, which asks for a ship's drawing once more as she
comes near.

Two things seen beside the work, not built: an open port is a dark face from inside the ship too,
where daylight would show; and the bulkhead at the break of the frigate's quarterdeck stands across a
gun, whose trucks come out of the boards (the ships session has it: V-g78).

## 6. What is next

1. A's browser tests, slow tests and the three Linux shards on one hash, and A named once the boat's
   view is on the trunk.
2. **B, the frigate's quarterdeck**, to Winfield 1793-1817, p. 143: eight 9-pounders and six
   32-pounder carronades, seven places a side where her file has five. Her places are being read from
   her own Greenwich sheets (ZAZ2561, ZAZ2564, ZAZ2565). Before it is named the owner is given her
   broadside, her gun crews, her powder and shot and every truth that moves, old beside new. Its pins
   wait for the sweeps and fault 613's mend to reach the trunk.
