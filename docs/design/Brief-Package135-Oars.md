# Brief: the oars and the sweeps move

Read first: `Brief-Package135-Night.md` (what holds for all).

**Goal.** The owner (V-g101): "do the sweeps move at all? If not, they should be animated for ships and boats
eventually". Today a boat's oars are drawn still, one line an oar, and a ship's own sweeps are not drawn at all.

**What there is.** `client/projection.js`, from "a boat's oars, drawn from her thwarts": the snapshot's `oars`
(`number`, `out`, `manned`, `stroke`). A ship's `sweeps` are served in the same shape, hers and other ships'
(`freesail/api/queries.py`, `sweeps_block`; `viewer_ships.py`). Their law is `freesail/physics/oars.py`; what a
player orders is chapter 26 of the primer. Who carries them is the table there; her sweep ports are between her
gun ports where her file or her design says so (`Design-Ship-Xebec.md`, X-7).

**What to make.**
1. One stroke for both, in one new file `client/oars.js`: catch, pull, feather, return. In time with the
   game's own clock, slower for a sweep than for an oar, and slower at `easy all`. All the blades on a side
   together. It speeds with the clock, as the wake does (the owner, of the roll: "it gives a true sense of just
   how much faster the clock is going").
2. **What is drawn is what is true:** no stroke when she is not pulled; blades held out and level when the men
   lie on them; only as many pulling as are manned; none when they are laid in; the blade in the water where the
   water is, as she heels and heaves.
3. A sweep and an oar as a thing with a loom, a shaft and a blade, and not a line. The men at a ship's sweeps
   are not asked for. In a boat, the men who are drawn today must go with their oars.
4. Hers, a boat's, and another ship's in sight. In a model's still picture, one moment of the stroke.

**Tests:** the stroke is where the clock says; each of the five states in 2; the views that draw a boat and a ship
at sea. No file of a ship changes.

**The owner's page** wants moving pictures or a strip of six moments: the xebec or the brig swept in a calm,
a cutter pulled, and another ship at her sweeps. Taste: how fast the stroke is, how deep, how large the blades.
