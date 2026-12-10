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

## 3. 2026-12-10: her handling, her truths and the guards that count files (78f030c)

### 3.1 What the commit holds

- **Her balance tuned:** `clr_x_m` 1.0 m before the middle (old 0.5), so that she heaves to inside
  truth 12's band. The sweep, the heave-to rows and her polar beside the merchant brig's are in
  `docs/dev/TuningNotes.md`, "Package 90, the polacre".
- **A fault of 7beee92 mended at its cause:** her stern's `knuckle_z_m` and `transom_hb_m` had no
  mark (`test_profiles.py::test_a_mark_on_every_shape_line_of_every_file`). Both are now
  `judged` in her `MARKS`, and her two files are regenerated. The guard reads every file, so no
  other module lacks one.
- **Her file has no `helm` key.** A wheel ship files none (`tests/test_helm_kind.py`); her rudder
  note says wheel.
- **`tests/test_polacre.py`, her truths:**
  - 7-720 (P1) and 7-725 (P6), as before;
  - 7-722 (P3), hove to, the trader in 8, 15 and 25 kn and the polacre of war in 15 and 25;
  - 7-723 (P4), "amener en paquet";
  - 7-724 (P5) for her wear, her lateens shifted and left, on both files.

  7-721 (P2) waits on A8, as the tartane's 7-682 does, and her polar is recorded, not pinned.
  **7-724's tack is not written:** see 3.3.
- **The guards that count ship files, moved by name** (the plan's §10.4, "each hull"). Each is
  old beside new in the notes:
  - `test_lateen_whole.py`'s `WHOLE_LATEENS_OF` (nine guards follow from it);
  - `test_probes_90.py`'s `dipping` row and `FILLED`;
  - `test_boat_towed.py`'s `TOWED_BY`;
  - `test_pole_mast.py`'s poles;
  - `test_schooner_mast.py`'s count, renamed 22 to 24, as each hull before her renamed it;
  - `test_neufchatel.py`'s `ROLE_BY_INTENT` and own-file map;
  - `test_profiles.py`'s `SAME_HULL_BY_INTENT`;
  - truth 7-190's table (`test_lee_ports.py`'s `LOWEST_LEE_PORT`, the polacre of war's row) and
    its count, 12 to 13 (`test_known_truths.py`);
  - truth 7-700's `_MUSTERED_AFTER_119`.

### 3.2 Her handling, measured (seed 7, by the wind on the starboard tack, plain sail, all hands)

| | The trader | The polacre of war | The merchant brig |
|---|---|---|---|
| hove to, 15 kn: speed at +300 s; off the wind | 0.87 kn; 58.7–60.4° | 0.88 kn; 58.9–60.4° | |
| hove to, 8 to 30 kn | 0.43 to 1.20 kn; 54.5–62.0° | 0.43 to 1.26 kn; 54.5–62.0° | |
| en paquet, 12 kn (both ordered at once) | 145 s | 72 s | 230 s of work, 394 s from the order |
| wear, 15 kn, lateens shifted | 489 s (fore 71–316 s, then mizen 316–444 s) | 490 s (both together) | 722 s (240 s waiting on her hands) |
| wear, 15 kn, lateens left | 489 s | 489 s | |
| tack, 15 kn, lateens shifted | **missed stays**, 533 s | "Tacked" 440 s, round by the stern | 565 s |
| tack, 15 kn, lateens left | "Tacked" 457 s, round by the stern | 457 s, round by the stern | |

Her heave-to has her main topsail to the mast, her course in the gear, and her lateens, mizen
topsail and jib set. She is never aback.

### 3.3 Held on the engine: her tack (for the lead)

**What she does.** Her head comes to the wind in 60 s at 1.4 kn and crosses it by under a
degree. She hangs there and gathers sternway (−1.2 kn), then falls back on the old tack by 120 s.
With her lateens shifted she misses stays at 533 s. Left, she falls round before the wind and
comes to the new tack by the stern: the log says "Tacked" though she has worn.

**Why (traced, every sail's turning moment each 10 s).**
- **Her head yards are her main's.** `scripts.head_and_after_yards` takes the foremost mast with
  braced yards, and her lateen yards are no braced yards, so her main's three yards are her head
  yards. Pol-D §5.4's table has the same. Her main stands at x −1.1, **abaft** her centre of
  lateral resistance (1.0).
- **Her mizen topsail yard is her after yard.** Its swing at "Main-topsail haul" (46 to 101 s)
  holds back "let go and haul". By then she has crossed the wind, at 60 s.
- **For those 40 s her main's square sails lie aback.** Being abaft her pivot, they turn her head
  back across the wind (−4 to −10 kN·m). Her head sails are let fly and push nothing.
- **Then her head sheets are drawn on the new side** at 101 s, by which time she has fallen back,
  and they box her off on the old tack (−35 kN·m).

The lead's probe (`rig_fixtures.polacre_probe_doc`) has no after yard. It hauls the moment it is
through, and it tacks in 164 s.

**Measured in scratch; none of these moves it:**
- her `clr_x_m` at 0.5, 0.75 and 1.0;
- her fore lateen at 139 or 183 m² (its clew led aft);
- `slack_in_stays` (she keeps half her way at the point);
- her mizen topsail taken in first. Its yard still swings.

**In process only (a monkeypatch in scratch; nothing in the tree changed).** Pol-D §5.4's text,
"the mizen topsail is handled with the main's yards at 'mainsail haul', a ship's way", reads all
her yards as after yards, swung together a point off the wind, with no head yard held aback. On
that reading she comes through and pays off:
- **"Tacked" in 252 s with her lateens left**;
- 479 s with them shifted, lying 50–55° off at 0.6 kn while her small company passes the yards.

Reading every yard as a head yard does not save her.

**What it needs.** A reading in `freesail/evolutions/scripts.py` (the engine track's, not my
row), so I have not edited it. One example: where the foremost mast with braced yards stands
abaft the centre of lateral resistance, its yards swing with the after yards at "mainsail haul",
and the head sails do the boxing off. Which reading is the lead's. Pol-D §5.4's table and its
text disagree on it. My test pins the table's classing
(`test_her_classing_a_square_pole_main_and_a_mizen_topsail_over_her_lateen`). A change to the
tack's yards need not move it: classing and the tack's swing could be read apart. Until then her
tack is unpinned and her truth 7-724 holds her wear alone.

### 3.4 Open questions

1. **Her tack** (3.3), for the lead.
2. **Her fore lateen's clew.** At the foot of its mast (the tartane's reading of Forfait p. 121,
   made for the tartane's plate), it gives 64 m². Her plain sail is 289 m², and her polar is
   under the merchant brig's at every angle. Led 7 m aft (x +3) it would be about 139 m²; at the
   main's foot about 183 m². Pol-D §4.3 says only "the clew aft". Forfait's Table IV column 3
   gives the *Caméléon*'s sail as 10,252 square pieds; scaled to her it is well over her 287 m²
   (by length squared about 463 m²), though which sails it counts is not read. Is her clew to
   stay as filed until A8, or to be led aft now?
3. **`freesail/world/lookout.py`'s `_RIG_WORDS["polacre"]`:** still held, as in 2.4.
4. **`tests/conftest.py`, not my row:**
   - her handling truths run in the fast tier, since `SLOW_TESTS` is not mine. Their times are
     in the testing report, for the lead to place;
   - two guard names say the tartanes alone and are kept, because conftest's lists hold them:
     `test_lateen_whole.py::test_the_committed_files_with_a_whole_lateen_are_the_tartanes_and_no_other`
     and `test_pole_mast.py::test_the_smacks_main_and_the_tartanes_are_the_committed_poles`.
     Renaming them is a conftest edit.
5. **The polacre of war's lee guns shut early.** Her lowest lee port with a gun in it shuts at
   8.36° of heel (truth 7-190's row). Her deck is 0.42 m over her water and her sills 0.40 m
   above it, a deep-laden trader's hull pierced. The table's least before her was the 74's lower
   deck, at 10.35°. Say if her war file should float lighter.
6. **The heave-to's words** say "Hands to the after braces; heave to." while bracing her main
   topsail, a head yard by the engine's rule, to the mast. They are the engine's words, and the
   figures are right.
7. **`spanish navy 1818`**: keep it or drop it (2.3 item 12).
8. **The corsair's fit** waits on N2's `corsair` role (1.3).

### 3.5 Next

- The guards' run of 78f030c, and `--slow -m every_hull`, to find the rest of the tables by
  file (among them the berths of `tests/test_laid_afloat.py`). What is mine moves by name; what
  is the viewer's (`tests/test_view_geometry.py`) or conftest's comes here with its figures.
- Then her fast tier whole with its junit beside the base's (the base still running, about a
  fifth done), the slow tier and the testing report, pushed last.
