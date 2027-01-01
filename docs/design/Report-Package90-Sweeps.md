# Report: package 90, a ship's own sweeps (step A7)

Branch `claude/pkg-90-sweeps`, cut from the trunk at 81df5379 (its code is be0302cb0's). The card is nudge 888. The newest section is at the bottom.

## The card read: what today's code contradicts, and the order of work (2027-01-01, 02:49 UTC)

**Nothing stops the work. Two things want the lead's word, and I go on meanwhile.**

### What does not agree with the card

1. **A far ship in a calm makes 3 to 5 knots, not one.** Her polar is drawn for winds of 8, 15 and 25 knots, and under 8 it gives her the speed she has in 8 (`world/ships.py`, `_interp`). Tried in a game with no wind: a far brig bound somewhere ran 4.45 miles in an hour with the air on her beam and 2.28 with it aft, while the xebec herself lay at 0.09 knots. `VESSEL_MIN_SPEED_KN` is hardly ever what moves her.
   - **So taking the knot away alone changes nothing,** and a xebec at her sweeps, at two and a half knots, would be left behind by a becalmed prize.
   - **My pick:** the polar drawn at lighter winds too, by the same arithmetic and no new figure, falling to nothing in no wind; the floor goes with it. It slows every far ship in less than 8 knots of wind, so I expect many pinned days to move. It is a commit of its own, every move old beside new. **I build it so unless the lead says otherwise.**
2. **The owner has once said no for the *Prince de Neufchatel*.** D11 of `Decisions-ShipsRound2-2026-10.md` was settled as (a), "leave them out, and record the sweep ports in her notes", because rowing was not in the game and no account shows her sweeping. Point 6 reopens it. **I put her in the table and change nothing of hers till the lead says that the owner's word of 1 January covers her.**
3. **Her quarter bill has no post at the sweeps.** Her file says her soldiers are at the sweeps "by the bill", in a note; no such post is filed. Counted aboard her: 57 hands free in her watch, 106 with all hands, and 38 when her guns are manned, where the sixteen want 48. So at quarters she can man twelve of the sixteen from the hands that the guns leave, soldiers among them. That is the design's own rule (§6, "her hands"), and needs no change to the bill.
4. **X5 wants a brig at her own sweeps** to draw away from, and no brig carries any. The brig's plan has sweep ports (ZAZ4491, measured). She comes in the table.

### How I mean to build it

- **One law:** `physics/oars.py`'s `Oars` and `oar_thrust`, unchanged, a sweep being an oar with `men_each` men's pull and power. Kept in `ship.extra["sweeps"]`, added in the substep where the boat's is. Never `oars:`.
- **The men held as the pumps' are,** by the hands' own pool, so that sail work and the guns go short of them and say so; `out sweeps` an evolution that takes time and calls all hands where the watch is too few.
- **The words:** `out sweeps`, `in sweeps`, `give way`, `easy all`, `lie on your sweeps`; and `ship the sweeps`, which a player would say and the game does not know.
- **Served in the boats' shape** (number, out, manned, stroke, hours), under a name of its own, for the ships session to draw.

### Order of work

1. The table of ships with a source for each, before any file is changed.
2. The engine, and X5 on the xebec.
3. Played as a player would: a calm, an enemy in it, sweeps out, guns wanted.
4. The far ships in a calm, apart.
5. The ships of the table, once passed; the primer; the known truths whole; the name.

Then A8, a hash of its own.
