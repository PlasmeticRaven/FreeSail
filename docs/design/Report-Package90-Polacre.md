# Report: package 90, the polacre's two ship files (her builder)

The polacre's builder's report to the coordinating session. Her design is
`docs/design/Design-Ship-Polacre.md` (Pol-D), with her step 1's notes
`docs/design/ships-design/pages-polacre.md` (PP) and `design-changes-polacre-step1.md` (DCP); her
plan is `docs/design/Plan-Package90.md` §8.0 and §8.2. The owner's rows are Part F of
`docs/design/Decisions-Package90-2026-11.md`. This file is the builder's only way to reach the
coordinating session: each question, stop, hold or finished step is a new dated heading at the
end, committed and pushed.

## 1. 2026-12-10: her branch, her base, and two questions before her files

### 1.1 Her branch

- `claude/pkg-90-polacre`, cut at b37b133a (the trunk at nudge 172), then fast-forwarded to the
  trunk at 136f2924, which holds the ship documents (`claude/pkg-90-shipdocs` at acdaa1e3, merged
  by the lead). Her design is read there. Nothing rebased or forced.
- **The base:** the fast tier whole on b37b133a, with `--junitxml`, in a separate worktree of this
  container. Its result is reported when it ends.

### 1.2 Question 1: the second file's name

The brief asks me to ask it. **Plan §13.1 item 5 records the lead's ruling of the lean on nudge 18:
`polacre-of-war.yaml`** (with `coastguard-tartane.yaml`, `merchant-xebec.yaml`, `corvette-20.yaml`
and `three-decker.yaml`). I build on `data/ships/polacre-of-war.yaml` and its people file
`data/people/polacre-of-war.yaml`, and rename both if the lead gives another name.

### 1.3 Question 2: her corsair fit, with no `corsair` role on the trunk

Pol-D decision 11 gives the polacre of war's file two fits, `spanish navy 1800` (the default) and
`corsair` (the regency's cruiser, fourteen small guns), the second under a new role `corsair` with
its own doctrine book, `data/captains/corsair.yaml` (the plan's N2). **N2 stopped and was never
built** (`docs/design/Report-Package90-N1-N3.md` §3: `ROLES` needs `freesail/world/service.py`
and other files outside that row). The trunk has no `corsair` role and no such book, and both are
outside my §7.1 row.

What I do unless told otherwise:
- **The `corsair` fit is not written** in her file. Her design's figures for it (fourteen guns,
  seven a side, "probably 4-pounders", James vol. 3 p. 160; her 80 filed at 71) are kept in her
  module as data, unused, with the reason in its comment and in this report.
- **Her hull is still pierced for it**, seven a side with chase ports, by the lead's ruling of the
  lean (Plan §13.1 item 4): one hull for every fit.
- When N2 lands, the fit is a few lines of her module and a regeneration.

The other way, a `corsair` fit under an existing role (`privateer` or `cruiser`), would give the
regency's cruiser a King's or a privateer's doctrine, which her design does not want. I do not
take it.

## 2. 2026-12-10: her module, her two files and her rows (7beee92)

The coordinating session's message answered §1: `polacre-of-war.yaml` is the second file's name,
the corsair fit waits for N2 (not written, its figures held in her module, her hull pierced for
it), and her branch on the trunk at 136f2924 is right. Done as it says.

### 2.1 What the commit holds

- `tools/ships/polacre.py`, on the tartane's model, writes `data/ships/polacre.yaml` (the trader
  *San Antonio*, sixteen, `unarmed` by default and the `armed trader` fit) and
  `data/ships/polacre-of-war.yaml` (the navy's *Angel de la Guarda*, seventy-one,
  `spanish navy 1800` by default and `spanish navy 1818` beside it). One hull for both files,
  pierced seven a side, with a bow and a stern chase port a side.
- Her people files, `data/people/polacre.yaml` (the master, the mate and a boy, the bilander's
  form) and `data/people/polacre-of-war.yaml` (the captain, an alférez de fragata; a first
  lieutenant; the pilot as master; a boy and the sergeant of her soldiers drawn).
- Her rows: `DESCRIPTIONS` "polacre", "armed polacre" and "polacre of war" in
  `freesail/world/ships.py` with her words; `SIZE_RANK` "armed polacre" and "polacre of war", 2,
  in `freesail/world/captains.py` (the tartane's precedent for a sub-type's row); `MODULE_FILES`
  in `tests/test_profile.py`.
- Checks at the step's end: `python tools/gen_ships.py <scratch>`, every other committed ship
  file byte for byte (`cmp`); `load_spec` and `load_ship` on her two files; and
  `tools/check_viewer_guns.py` on them: **clean**.

### 2.2 Her figures, as her generator reports them

| Figure | Hers | Target or source |
|---|---|---|
| displacement as drawn | 322 t, filed 322 t (+0%) | Chapman's pinks' block, 321 t (PP §3.3) |
| waterline Cw | 0.804 | 0.80 |
| midship Cm to the rabbet | 0.769 | 0.77 |
| lateral plane | 80.9 m², centroid x −0.55 | computed |
| burthen (old measure) | 218 tons | computed |
| fore lateen | 63.9 m² | Forfait's yard 0.915 L at 70° |
| mizen lateen | 25.6 m² | its clew on the taffrail |
| main course, topsail, topgallant | 55.2, 89.1, 31.9 m² | the merchant brig's cut |
| mizen topsail | 21.0 m², its foot 0.97 m over the mizen lateen's slings | A5's topsail over a lateen |
| fore staysail, jib, outer jib | 26.4, 33.9, 41.9 m² | Fincham art. 87 on each stay |
| plain sail as filed | 289 m² | |
| men at the guns, a crew to a pair | armed trader 15; 1800 46; 1818 31 | Falconer's crews |

Every port triple's half-breadth is from her own lines (her side straight from the main breadth
to the rail), never from the drawing, within 0.02 m of the drawn side.

### 2.3 Departures and judgements to look at (each in her file's notes)

1. **The bowsprit is 8.01 m outboard, not "about 6 m".** Forfait's whole length (1.366 B) with
   its heel against the fore mast leaves 8.0 m beyond the stem. Her fore stands 0.407 L before
   the middle, so 6 m outboard would put the heel abaft the fore mast.
2. **The outer jib is the largest of the three headsails** (41.9 m²), by its longer stay under
   the same rule.
3. **The fore lateen is small for its yard** (63.9 m²). The fore is raked forward 7.1° and the
   yard peaked at 70°, with its clew at the foot of the mast by the tartane's road.
4. **The mizen lateen's clew is on the taffrail**, its sheet to the end of a short boom 3.8 m
   over the transom (the owner's reading of the print). With its clew at the foot of its mast,
   as the fore's, it would have about 9 m².
5. **Her floor rises 28°** to meet Chapman's Cm 0.77 on her broad beam. Steel says pinks are "not
   sharp in the bottom"; plainly, the two sources pull apart here.
6. **The beak is filed as `knee`**: the schema's head words have no "beak".
7. **Her watches are six and six, not "seven and six".** Pol-D §7.1's table, with the carpenter
   and the cook as idlers, leaves twelve to stand watches. The muster splits each station of
   four two a side: six a watch, seven with its post.
8. **No "lateens" group** (truth 7-625 and `SAIL_FAMILIES`, the tartane's precedent). Plain sail
   carries no topgallant, as Pol-D §4.6 has it.
9. **The keel is filed inclined** by Chapman's drag (Pol-D §17.2 item 9, open for the lead).
10. **Her names**, *San Antonio* and *Angel de la Guarda*, are JUDGEMENT. The second is her row's
    own ship's.
11. **The idlers in the engine's trades.** The engine knows no trade "carpenter" (a post), so
    the trader's carpenter is `carpenter's crew: 1`. The navy's file has no warrant carpenter:
    `carpenter's crew: 2` (the carpenter and their mate).
12. **`spanish navy 1818`** (her own ten: one 12 and four 8s a side) is written beside the 1800
    default, as Pol-D §6.1's pick for the lead. Say if it should go.

### 2.4 Outside my row: held, not edited

- **`freesail/world/lookout.py`'s `_RIG_WORDS["polacre"]`** (Pol-D §9) is not in my §7.1 row,
  and the tartane and the bilander have no row there either. Not edited. If the lead wants it,
  it is one line in that file, and it is not mine to write.

### 2.5 Next

Package 116's evolutions on her files; the pins her two files move (each recorded in
`docs/dev/TuningNotes.md`, "Package 90, the polacre"); then her tests. The base's fast tier is
still running (about 8% done), because the tier is slow on this container's four workers.
