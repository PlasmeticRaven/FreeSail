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

## 4. 2026-12-10: the owner's P-5 and P-6 built; her heave-to held; the lead's grants (bc352c0)

### 4.1 What the commit holds

- **P-5, her fore lateen's clew led aft.** It stands on her deck 7 m abaft the foot of the fore
  mast, at x +3.21 (JUDGEMENT on the 7 m). The sail is 141 m² (old 64) and her plain sail 366 m²
  (old 289). The question's "about 139" was a rough figure: cut on her module, x +3.0 gives 143.6
  m² and the 7 m 141.4. Forfait's *Caméléon* figure is context only, in her module's words.
- **P-6, the polacre of war floating lighter.** Her load is filed term by term in her module, each
  term read from the files or a named figure, and her test re-reads each from the files:

  | the laden trader | her cargo out | water | provisions | men | guns | shot and powder | her load |
  |---|---|---|---|---|---|---|---|
  | +321.5 t | −109.0 | +15.3 | +10.9 | +8.1 | +24.7 | +7.9 | **279.4 t** |

  She floats **0.28 m higher** on the trader's hull. The rise is found from the trader's own drawn
  waterplanes. Her figures, old beside new:
  - draught 3.14 m (3.42);
  - deck 0.70 m over her water (0.42);
  - waterline 24.78 m (24.9);
  - lateral plane 74.0 m² (80.9);
  - rudder 2.5 m² on a span of 3.0 m (2.7 and 3.3);
  - her drawn hull 279 t against the filed 279.

  JUDGEMENTs: carriages a quarter of their pieces, 2.0 kg of provisions a man a day, no ballast,
  her GM and balance the trader's.
- **Truth 7-190's row moved:** her lowest lee port with a gun shuts at **12.80°** of heel (old
  8.36), Nos. 3 and 5 within the next degree as before.
- **Her rows moved by both**, each old beside new in `docs/dev/TuningNotes.md` ("The owner's P-5
  and P-6"):
  - her polar;
  - her balance figures;
  - the wear's pins for the polacre of war (490 to 492, 489 to 492);
  - her place by draught in `tests/test_laid_afloat.py`. She is moved at the same four ports,
    643, 50, 115 and 613 m from the mark (old 654, 60, 115, 621); `TRUTH_CASES` holds the same 31.
- **The lead's nudge 177, written:**
  - `_RIG_WORDS["polacre"]`, one line, with its test;
  - her handling truths in `SLOW_TESTS` after the tartane's;
  - the two guards renamed to names that list no hull, conftest's entries moved by name in the
    same commit:
    - `test_each_committed_files_whole_lateens_are_its_row_and_no_other`;
    - `test_each_committed_files_poles_and_the_sails_on_them_are_its_row`.
  - Kept as ruled: `spanish navy 1800` and `1818`, the heave-to's words, the classing test.
- **The guards' moves for her files** (diana, the ship herself, laid afloat and yard level),
  found by `--slow -m every_hull` on 2f23816 and measured on her files. On bc352c0's files,
  `--slow -m every_hull` over those four and the two renamed guards: 235 passed, none failed.
- **Her focused run on bc352c0's files** (`--slow`: her tests, the ports, the marks, truth 7-190
  and the viewer's guards that name her): 2168 passed, 8 xfailed. 41 failed: her four 7-722
  rows (4.3) and 37 in the viewer's test (4.4).

### 4.2 Faults found and mended at their cause

1. **Her main staysail's centre on the war file** was written from the trader's datum: 6.1 m
   against its corners' 6.4. The cause: `g.staysail_from_cut` was handed the module's `DATUM`
   where it wants the file's deck height. Mended there; no other height of hers is written from
   the datum (read: the rest are above the datum, or pass the rise). New test: every sail's centre
   against its corners on both files.
2. **Truth 7-723's clock** started the brig at her first evolution of any kind, her spanker's
   sheet at 23 s, not at her first hand on the two sails. Mended in the helper. Her first commit's
   figures (the trader 145 s, the brig 230 s from 164 s) came from a scratch settle the test never
   reads. Now: the trader 116 s from the order, before P-5 as after; the polacre of war 73 (old
   72); the brig 264 s from her first hand on them, at 104 s.
3. **Her square stern filed no round-up** (`round_up_m`). The viewer's transom guard caught it on
   both files: "a square stern files its round-up, or is named with its reason". Her print reads
   none. Filed now as a JUDGEMENT, marked `judged`: the brigs' sourced 5 in on their wing transom
   (2.93 m half-breadth at the knuckle), carried by her 1.80 m to **0.08 m**. This follows the
   xebec's way in nudge 178. It stands above her water, so her drawn displacement is unmoved.
4. **Her transom flared:** 2.00 m at the taffrail over 1.80 m at the knuckle. With the round-up
   filed, the same guard caught it next. The house's rule is that every transom is widest at its
   knuckle (your ruling of 2026-11-07, package 75's B2b; `FLARED_TRANSOM` is empty). The cause was
   my judgement, two shares of the breadth taken without reading that rule. Mended in her module:
   the knuckle keeps 1.80 m, and the transom tumbles home above it as her side does amidships, by
   her 0.20 m, to **1.60 m** at the taffrail (top over knuckle 0.89; the fleet's square sterns run
   0.67 to 0.99). Only her rail aft moves, and the port triples there follow the drawn side
   (quarterdeck 2.10 and 3.20 to 2.04 and 3.16). Her guns, water, displacements and lateral plane
   are unmoved. No other file flares.
5. **Found, not mine to mend:** a headsail cut by the cutter's rule files the area of its three
   lengths, not of its drawn corners: her fore staysail 26 m² against 32.5. The tartane's jib is
   the same, 34 against 27 (`tools/ships/tartane.py`, `jib_cut`). Her module follows the
   tartane's rule as written. Say if either should file the corners' area.

### 4.3 Held for the lead: her heave-to after P-5 (truth 7-722)

**Stop.** With the clew led aft her heave-to leaves truth 12's band in 15 and 25 kn on both
files. Her test is unchanged (never loosened): its rows at 15 and 25 kn fail, 4 of its 5, until
you rule. Figures (seed 7, her speed at +300 s and its most over the ten minutes after, her head
off the wind over them; the band is under 1.6 kn and 45 to 65°):

| `clr_x_m` | 8 kn | 15 kn | 25 kn |
|---|---|---|---|
| 0.5 | 1.03/1.24, 56.7–62.9° | 2.19/2.27, 56.8–62.0° | 3.38/3.51 |
| **1.0, filed** | **0.85/1.12, 57.0–62.7°** | **1.74/1.96, 55.0–60.8°** | **2.96, 55.3–56.6°** |
| 1.25 | 0.67/1.05, 53.7–63.7° | 1.52/1.81 | 2.73 |
| 1.5 | 44–69° | 1.24/1.70 | 2.53 |
| 2.0 | 27–65° | 1.21/1.46, 29–70° | 1.87/2.07 |
| 3.0 | 3–58°, sternway | 33–66° | 35–69° |
| the polacre of war, 1.0 | 0.97/1.20, 57.4–61.8° | 1.98/2.08 | 3.03 |
| old (64 m²), 1.0 | 0.43 | 0.87 | 1.18 |

- **No figure of hers brings her within the band** in all three winds. Her fore lateen, left set
  as the heave-to leaves it (Pol-D §5.2), drives her ahead.
- **Taken in first** ("take in the fore lateen", then "heave to") she falls off: 80–85° in 15 kn
  and 87° in 25.
- **Led less far aft** (scratch, at 1.0):
  - at 3.5 m (103 m²) she holds 15 kn (1.25/1.37), lies to 65.4° in 8 kn (just over the band)
    and fails 25 kn (2.16);
  - at 5.0 m (120 m²) she holds 8 kn only.

  Only the old clew held all three.
- **Her balance** moved with it. At 1.0 she has 5.36° of lee helm close-hauled and 0.76° of
  weather helm abeam (old 1.76 lee and 2.17 weather). A little weather helm close-hauled wants
  about +2.75, where she will not heave to at all. I keep 1.0 (no pin moved) until the heave-to
  is ruled.

**The lever, as her design names it:** "the fore lateen's sheet or trim hove to (eased, it draws
less)" (Pol-D §5.2). That is the heave-to's (`freesail/evolutions/scripts.py`, the engine's), not
her file's: her file has no trim to give. Three readings, each yours or the owner's:
- **(a)** the engine eases a whole lateen's sheet hove to (perhaps beside the tack-reading hash's
  mizen ease);
- **(b)** the owner takes a shorter lead, trading sail for the heave-to (the figures above);
- **(c)** truth 12's band is read otherwise for a lateen ship (the owner's "good enough").

### 4.4 The viewer's test: her rows or the viewer's (a question)

On her files `tests/test_view_geometry.py` fails 37 of its tests: 18 on each file (three of them
on each tack) and one over every file. The two files fail alike, before P-6 and after. Nudge 178 (item 3, for the xebec)
rules a ship's rows in that file hers and its rules the viewer's. My §7.1 row names the file as
the viewer's.

**May I write her rows?** Each would be measured by the viewer's own probes. Until you say, I
leave the file as it stands. By kind:

- **Rows: a table by file with no row of hers (`KeyError`), or a list she belongs on:**
  - the bowsprit stands from the stem head (`BOWSPRIT_DRAWN`);
  - each tier of ports drawn as a band (`TIERS_IN_THE_SIDE`: her upper and quarterdeck);
  - a band follows the drawn side (`CHORD_OFF_THE_SIDE_M`);
  - each line ends on her drawn rail, both tacks (`LINES_ON_THE_RAIL`);
  - the lines as the game serves her;
  - with no profile, the lines as before, both tacks;
  - a stay to the stem, both tacks: the table first, then the rule below;
  - `RIGHTLY_WITHOUT`, three tests. Her design gives her no gallery, lights or wale:
    - a closed hull with no NaN ("gallery");
    - each gallery and band of lights ("galleries_m");
    - the stern lights seen only from abaft ("lights_m");
  - the lists of files with a boom or a sheet across her, two tests (`NO_BOOM` and the boomed
    files). Her mizen's sheet goes to a short boom over her transom, the tartane's outrigger:
    - every boom topped up to clear her taffrail;
    - every other gaff sail keeps its foot.
  - the files whose yards the engine takes on a pole (`[files]`, a guard that counts files: "old:
    the smack's alone; with the tartane's two files"). On both of hers, measured with
    `Ship.on_pole`: `main.topsail.yard`, `main.topgallant.yard` and `mizzen.topsail.yard`. The
    viewer already draws her poles as the engine hands them; only the list wants her two files.

  Before P-6 I measured on both files: `BOWSPRIT_DRAWN` (1.170, 4.08°); `CHORD_OFF_THE_SIDE_M`
  0.0003; the lines on her rail as listed in 3.4's run. The polacre of war's will be measured
  again on her raised profile.
- **Rules: the viewer's.** Nothing is invented in her file:
  - **STEM_TACKED:** her three head stays are each `of: fore.mast`, level 0 on her pole fore, so
    the viewer lands all three on her stem head. Her head sails' tacks are on her bowsprit, as
    her file's corners put them: the fore staysail at x 16.95 and the jib at 18.66. The viewer's
    stay-landing rule reads a stay's level from its spar's class, as A5 read yards.
  - **The courses' sheet guard:** her taffrail x −12.93 lies 0.018 m from 0.52 × 24.9 on the
    trader. On the polacre of war it is 0.044 m, from 0.52 × 24.78. Either way the guard cannot
    tell it from a stern drawn without a profile. The sheet does reach her taffrail.
  - **The lower mast's foot guard:** her fore mast's foot stands on a deck strip whose sheer
    rises 0.257 m across it, beyond the guard's 5 cm filter.
  - **The yards hang from the bowsprit:** `KeyError: 'jib_boom'`. It wants a jib boom she has
    not got, as the xebec's ruling names for hers.
- **Her bowsprit, a question:** her module heels it on the deck at the fore mast, steeved 15°.
  It crosses the stem's fore face about 2.3 m over the trader's water, 1.55 m under her stem
  head, where the viewer roots the drawn spar.
- **Her file's, mended:** the transom's round-up and its flare (4.2 items 3 and 4).

### 4.5 Read on the trunk, and one thing for her gate's words

- **Nudges 179 and 180** are on her branch, merged as a merge commit (aae80da); both touch docs
  only. Nothing in them is asked of her, and her gate does not wait on the xebec's words.
- **Nudge 180's `reduce sail`, on her today** (seed 7, the trader settled by the wind under
  plain sail in 35 kn, each order given when the last was done, 700 s apart):
  - The first three orders reef her main topsail to one, two and three reefs. The first also
    hauls down her jib (it was loaded), and each says "Not done" for her mizen topsail (no reef
    bands) and her topgallant (already furled).
  - The fourth is refused: "Could not shorten sail: 'take in the topgallants': The main
    topgallant is already furled; 'reef the topsails, one reef': ...".
  - She is left at 8.7 kn under her fore lateen (141 m², now her largest sail), her course, her
    close-reefed main topsail, her mizen lateen and her mizen topsail. No `shorten sail` touches
    a lateen or her course.
  - **`take in the fore lateen` serves:** it is accepted, waits for the hands at the topsail,
    and brails her fore lateen up 137 s after they go to it. With it in she comes up: her sails
    lift with the wind 45° on her bow, her leeway reaches 41°, and she carries 2.1 kn.
  - The polacre of war, probed once in 25 kn, reefs her main topsail and keeps both lateens set
    alike.
  - In my first probe I gave the orders 300 s apart, while the first reef was still being
    taken: the later orders reefed nothing. That probe is not the measure above.

  The list is the vocabulary's and the engine's, not her file's. My testing report will give
  it as what a player meets today, with the order that serves meanwhile, as nudge 178 asks.

### 4.6 Next

- **Your rulings on 4.3 and 4.4**; the tack when the engine's hash is on the trunk (merged as a
  merge commit, never a rebase), pinned in truth 7-724.
- **Then her hash:**
  - her fast tier whole with its junit beside the base's (base 10573 passed, 8 skipped,
    1 xfailed);
  - the slow tier;
  - `--slow -m every_hull`;
  - the testing report, pushed last.

## 5. 2026-12-10: her rows in the viewer's test; her wale, a question (59a358c)

Read: the lead's nudge 182 (trunk e2ef5596), through your message. Kept as ruled: `clr_x_m` at
1.0; truth 7-722 as it stands until the engine's ease is on the tack-reading hash; the headsail's
filed area as it is (fault 87).

### 5.1 Her rows, by the viewer's own probes (42e27dc, 59a358c)

Written in `tests/test_view_geometry.py`, on both files alike. Each is new (old: no row) but
the pole list, and each is in `docs/dev/TuningNotes.md` ("The lead's nudge 182"):

- `POLACRE`, `POLACRE_OF_WAR`, `POLACRES`.
- **`BOWSPRIT_DRAWN` (1.170, 4.08), the named stand-in** as ruled. The drawn spar is rooted on her
  stem head at x +12.75, 3.85 m over the trader's water (4.13 the polacre of war's), and runs its
  8.01 m up to her end's height, 4.08°. Its words: her file heels the spar on deck at the fore
  mast, steeved 15°, crossing the stem's fore face 1.55 m under the stem head. Her bow drawn as
  filed waits on fault 86.
- **`TIERS_IN_THE_SIDE`:** `upper` and `quarterdeck`, each port's middle 0.87 and 1.00 m under her
  rail.
- **`CHORD_OFF_THE_SIDE_M`:** 0.000 (0.0002 m).
- **`LINES_ON_THE_RAIL`:** each lateen's one sheet, and both sides of her three head sails'
  sheets, her main course's, her mizen topsail's and its yard's braces, on both tacks.
- **`STEM_TACKED`:** none. Her head sails are cut from her file's corners.
- **`UNGALLERIED_POLACRES`** in `RIGHTLY_WITHOUT`'s gallery and light: none is read on her.
- **`NO_BOOM`:** her mizen's outrigger is filed as no spar, as the tartane's.
- **`WALE_UNREAD`:** see 5.2.
- **The pole list, moved:** old the coastguard tartane, the smack and the tartane; new with her two
  files between them. `Ship.on_pole` takes her main topsail's, main topgallant's and mizen
  topsail's yards. The viewer already drew them as the engine hands them.

On 59a358c the viewer's tests that name her run **113 passed, 6 failed**. The six are the
viewer's rules on each file, waiting on `claude/pkg-90-viewer-polacre`:
- the courses' sheet at the taffrail (0.018 m on the trader, 0.044 on the polacre of war);
- the lower mast's foot over a deck strip that rises (her fore mast, "to leeward");
- the yards under the bowsprit (`KeyError: 'jib_boom'`).

The stay-to-the-stem test passes with her row: the viewer lands her three head stays on her stem
head. Whether that is where a stay to her bowsprit should land is the viewer's fourth rule.

### 5.2 Her wale: a question

The closed-hull test found that her files file no `wales_m`. Every file must file one or be
named with its reason.
- **Read:** Steel's rule for a merchantman gives the wale's lower edge with the lower height of
  breadth, at about the load line amidships, lifted to the hawse holes forward and a little above
  the wing transom aft (pages-polacre.md §2.2). That is her `breadth_line_m`, already filed.
- **Not read:** no depth. No plate of her lines is in the tree.
- **Judged, not filed:** the merchant brig's sourced 2 ft 1 in (0.64 m, her nearest hull in
  size), carried by her breadth, would be 0.56 m. At x −12.0 it would stand 1.70 to 2.26 m over
  the trader's water and run through her stern chase ports, whose sill is 1.98 m. The tartane's
  0.26 m (her plate), carried, would be 0.30 m and stand 2 cm over that sill.

I have named her in `WALE_UNREAD` beside the *Neufchatel*, with that reason in words. I have
invented nothing in her file. **Your choice:**
- **(a)** she stays in the set until a depth is read;
- **(b)** her module files the wale on her breadth line at a depth you name, and her stern chase
  ports move up or the wale runs under them;
- **(c)** another depth by rule.

### 5.3 Next

- When you say they are there, merge `claude/pkg-90-tack-reading` and
  `claude/pkg-90-viewer-polacre` as merge commits. Then pin her tack in 7-724, old beside new;
  her heave-to's rows should pass with the engine's ease.
- Her fast tier on e9ea783's files is running against the base. It will be run again whole on
  her hash, with the slow tier and `every_hull`, and the testing report goes last.

## 6. 2026-12-11: the viewer's branch merged; her viewer tests whole (d016f94)

Read: the lead's nudge 184 (her wale stays in `WALE_UNREAD`, its words now naming that ruling:
222eb6a), and your two messages on `claude/pkg-90-viewer-polacre`.

- **Merged, each as a merge commit:**
  - the trunk at 898fedd (55ebba2; docs only);
  - the viewer's branch at b9e4d0c (57372cc);
  - the viewer's branch again at its report, 7ea2f7a (d016f94; only its own report file).
- **`ONE_PIECE_BOWSPRIT`, her rows (56d3d13):** both files. Her three head sails and her storm
  staysail are cut from her file's corners and tacked at x +16.95, +18.66 and +20.37. The outer
  jib's tack is 0.37 m inside the drawn end at +20.74.
- **The viewer's tests that name her: 117 passed, none failed** (her six failures of section 5
  gone). **The viewer's whole test over every file: 1587 passed, none failed** (on 56d3d13; the
  next commit changes words only).
- **Her bowsprit's stand-in, mended (994fb9d):** the gap is **1.50 m at x +12.63**, the viewer's
  measure. Her file's spar leaves the stem's fore face there, at its `x_m`, 4.42 − 8.01 sin 15° =
  2.35 m over the trader's water (2.63 on the polacre of war), under the drawn root's 3.85
  (4.13). My 1.55 (sections 4.4 and 5.1) came from rounding that crossing to "about 2.3 m". The
  row's words now say 1.50.
- **From the viewer's report, in her row's words:** her three head stays are drawn from her fore
  masthead to the stem head, where her file leads them to her bowsprit. Each tack stands off its
  drawn stay by 4.17 m (fore staysail), 5.90 (jib) and 7.64 (outer jib). The drawn spar stands
  0.64 m over the fore staysail's tack and 0.31 over the jib's, and passes through the outer
  jib's at its end. Drawing them as her file has them is package 135's, with fault 86.

**Next:** the tack-reading hash when you say it is there, merged as a merge commit. Then her
tack pinned in 7-724 and her heave-to's rows run, then both tiers whole on her hash and the
testing report last.

## 7. 2026-12-11: her fast tier whole against the base; nudge 187 read (ce38e88)

- **The fast tier on 7477e40, the whole of it, against `base-fast.xml`: no test changed its
  outcome.** Hers: 10,764 passed, 8 skipped, 1 xfailed, in six chunks of 18:14, 7:20, 8:57,
  9:49, 9:31 and 10:27 (each chunk its own junit, so that a restart of my container loses one
  chunk and not the run). The base's: 10,573 passed, 8 skipped, 1 xfailed.
  - **215 tests are new, and all pass.** They are her own tests (21 in this tier), her two
    files' rows in the tests that run over every file, and the viewer's rows and rules merged in
    section 6.
  - **24 of the base's tests are gone by name.** All are the two guards renamed by your grant of
    nudge 177: the pole-mast guard (22 rows, now 24 under its new name) and the schooner-mast
    guard ("twenty-two files", now "twenty-four"). Each passes under its new name.
  - None of her tests takes over 5 s in the fast tier.
- **Merged, as a merge commit:** the trunk at d7a3a18 (ce38e88; docs only).
- **Nudge 187 read.** It is the engine's, in the tack-reading hash or its own small one. Nothing
  of mine moves for it. For the engine's builder, what her two files carry for it, alike in
  both:
  - **`main.staysail`**, her lying-to staysail (Pol-D §4.5, JUDGEMENT): 48 m² on the main stay,
    which runs from the main's lower eye to the fore mast a metre above its deck. It has
    `main.staysail.halyard`, `main.staysail.sheet.starboard` and `.larboard`, and
    `main.staysail.downhaul`. Canvas No. 2.
  - **`fore.lateen`** (P-5's, its clew led aft) and **`mizzen.lateen`**, each a whole lateen;
    `main.topsail` on her pole main is the square sail to lay to the mast.
  - If the rule wants a word in her file, as `slack_in_stays` is said, it is in my row: say so
    and I write it through her module.
- **Running now:** the slow tier alone (`--slow -m slow`), chunked, on ce38e88, so that a fault
  in it is found before the tack-reading hash comes.

**Next:** unchanged. The tack-reading hash (or the heave-to's own hash beside it) when you say
it is there, merged as a merge commit. Then her tack pinned in 7-724, her heave-to's rows (7-722)
run, both tiers whole on her hash, `every_hull`, and the testing report last.

## 8. 2026-12-11: the slow tier on her hash; the ranges audit asks three files outside my row

The slow tier alone (`--slow -m slow`) on ce38e88, chunked: 767 passed, 9 xfailed, **7 failed**.

- **Four are her heave-to's rows (7-722)**, the trader and the polacre of war at 15 and 25 kn, as
  held since section 4.3. They wait on `claude/pkg-90-heave-to` (nudge 188).
- **Three are the ranges audit's**, all one cause, and new to you:
  - `tests/test_range_audit.py`, the sampled sweep and the full sweep;
  - `tests/test_known_truths.py`, truth 7-590.

  **They need `tools/range/audit-known.yaml`, and two counts in those two tests. None of the
  three files is in my row, so I stop here and ask** (the tartane's builder asked the same, and
  nudge 132 opened the known list for the u-ships line alone).

### 8.1 What her two files make, measured

I ran the audit's three roads (the full sweep, the sampled sweep and 7-590's) on her tree,
against the trunk's known list and against a scratch copy holding her entry and `u-ships` at 24
(section 8.3). Nothing in the tree moved. The three roads agree.

| | the trunk's list | the scratch copy |
|---|---|---|
| a finding the list lacks | `v-fit-ahead:polacre-of-war:spanish navy 1800`, 1792-1799, 1 | none |
| over its ceiling | `u-ships` 24 > 22; `x-words:ship-words` 21 > 19 | `x-words:ship-words` 21 > 19 (section 8.2) |
| a listed finding no longer made | none | none |
| 7-590's mechanical findings | 63 (the test says 62) | 63 |
| the full sweep: a finding's years not its entry's | none | none (hers 1792-1799) |

- **`v-fit-ahead`**: her war file's default fit is the San Josef's of 1800 (James vol. 3 p. 33),
  so on a day before 1800 she sails a fit of a later year. The finding is true and of the
  Diana's and the Concepción's kind: an earlier fit would clear it, and none is sourced; a fit
  chosen by the day wants a reader first (u-ships). The trader's file names no year in a fit.
- **`u-ships`** counts every ship file: her two make it 24.
- **`x-words:ship-words`** counts the files whose era notes (served to a player by the reading of
  her particulars) name a year later than the day. Both of hers do:
  - the trader's cites "Winfield et al. 2023, pp. 1083-1086" for her row;
  - the war file's cites the same and names her two fits, the San Josef's guns "of 1800" and her
    own "of 1818".

  The 19 files counted today are every committed file but the two tartanes and the merchant
  brig, most for a later work cited the same way (the corvette's and the three-decker's 2023;
  the bilander's, the 64's, the 74's and the privateer schooner's 2026; the boats' 1866). That
  is the list's "data fault for milestone 7c", not mine to mend.

### 8.2 The question: her era notes (my pick first)

- **(a) Her notes without the modern citation; the ceiling 19 to 20.** The source is in her
  module, where each note already points ("See tools/ships/polacre.py for every figure's
  source"). The trader's note then names no year after Forfait's 1788 and leaves the count. The
  war file's still names her fits of 1800 and 1818, as the Concepción's notes date her two fits.
  It is in my row (`era_notes` in her module, the files regenerated); no test reads the words.
- **(b) Her notes as they are; the ceiling 19 to 21**, the Diana's and the Concepción's road.
- **(c) Her fits' years also taken out of the war file's note; the ceiling unmoved.** A player
  of 1818 would then not be told which of her two fits she carries.

### 8.3 What I ask you to open, each old beside new in `docs/dev/TuningNotes.md`

1. **`tools/range/audit-known.yaml`:**
   - her entry after the Concepción's, in its form:
     ```yaml
     - key: v-fit-ahead:polacre-of-war:spanish navy 1800
       what: a polacre of war sails the fit 'spanish navy 1800' on days before 1800 (a scenario may name her)
       years: 1792-1799
       basis: mechanical
       owner: a data fault for milestone 7c
       reason: the description's default fit is of a later year than the day (package 90, the polacre; her file's other fit, of 1818, is later still). An earlier fit, or an earlier class, for that description clears it by today's readers; a fit chosen by the day would want a reader first (u-ships)
       most: 1
     ```
   - `u-ships`: `most` 22 to 24, its reason carried on ("22 before the polacre's two (package
     90), the twenty-third and twenty-fourth");
   - `x-words:ship-words`: `most` 19 to 20 under (a), 21 under (b), its reason carried on.
2. **`tests/test_range_audit.py`**, `test_the_known_list_holds_each_finding_owned`: the data's
   entries 30 to 31, its comment carried on as the Concepción's builder did.
3. **`tests/test_known_truths.py`**, truth 7-590: mechanical 62 to 63, its docstring and comment
   carried on.

The rest of the slow tier passed, her own slow tests and the viewer's among them.

**Next:** your word on 8.2 and 8.3. Then the heave-to and tack-reading hashes when you say they
are there, and her gate as before.

## 9. 2026-12-11: nudge 190 built; the ranges audit owns her files (b17775a)

Read: the lead's nudge 190, item 2, and your message on it. Merged, as a merge commit: the trunk
at f4d7245 (4b0c41b; docs and package 146's brief only).

- **Her era notes, (a):** each note is served, so it names no later book (the xebec's choice 5).
  - Both files drop "(Winfield et al. 2023, pp. 1083-1086)", her row's source.
  - The war file also drops "(James vol. 3 p. 33)", the San Josef's. James wrote in the 1820s,
    so the same rule reaches it, though the audit reads no year there.
  - Both sources stand in her module, where each note points (`era_notes`, its docstring
    naming your ruling). The war file's note still dates her two fits, of 1800 and 1818.
  - Both files regenerated; only their era notes moved. The other 22 files are byte for byte.
    Both load with `-W error`; the gun checker is clean on both.
- **The three opened files, her rows alone,** each old beside new in `docs/dev/TuningNotes.md`
  ("The lead's nudge 190"):
  - `tools/range/audit-known.yaml`: her `v-fit-ahead:polacre-of-war:spanish navy 1800`, 1792-1799,
    after the Concepción's in its form; `u-ships` 22 to 24; `x-words:ship-words` 19 to 20 (the
    trader's note now names no year after Forfait's 1788; the war file's is counted for her
    fits). Each reason carried on.
  - `tests/test_range_audit.py`: the data's entries 30 to 31.
  - `tests/test_known_truths.py`: truth 7-590's mechanical findings 62 to 63.
- **Run on b17775a (`--slow`): 267 passed, none failed.** That is the whole of
  `tests/test_range_audit.py` (its full and sampled sweeps among them), truth 7-590, every test
  of hers but the 7-722 rows, and the tests that read era notes or particulars (`test_ships`,
  `test_the_ship_herself`, `test_hull_form`, `test_readings`). Ruff clean; LF only.
- **For the xebec's builder, who joins second or first:** `u-ships` is 24 here. Whichever of us
  merges the other's count moves it by name: 26 with her two files.

**Next:** unchanged. The heave-to and tack-reading hashes when you say they are there, each
merged as a merge commit. Then her tack pinned in 7-724, her heave-to's rows (7-722) run, both
tiers whole on her hash, `every_hull`, and the testing report last.

## 10. 2026-12-11: the tack-reading hash merged; her tack table for nudge 195 (4ae970a)

Read: your two messages on the tack-reading hash and the lead's nudge 195. **Merged, as a merge
commit:** `claude/pkg-90-tack-reading` at 994356c, its hash 0d34916 and its report (9d1e8d0).
- The one conflict was in `docs/dev/TuningNotes.md`: both branches added a section at its end.
  Both are kept whole, hers first, and no line of either side is lost.
- `tests/conftest.py` and `tests/test_lateen_whole.py` merged without a conflict. Her renamed
  guard and the engine's moved pins stand side by side.

**Her tests and the engine's on the merge** (`--slow`: `test_tack_reading.py`,
`test_lateen_whole.py`, `test_polacre.py`): 693 passed, 5 failed.
- **Four are her heave-to's rows (7-722)**, with the same figures as before the merge. They wait
  on `claude/pkg-90-heave-to`.
- **The fifth was the engine's guard**,
  `test_the_reading_holds_for_the_polacre_probes_and_for_no_committed_ship_file`. It reads her
  two files, as its docstring foresaw, and asks the builder to name them. **Named (4ae970a):**
  `["polacre-of-war", "polacre"]` (old: none), old beside new in the notes. It passes.
- **Asked: its name.** It still says "for no committed ship file", and it stands by that name
  in `tests/conftest.py`'s `EVERY_HULL_TESTS`. A name that lists no file would be true, for
  instance `test_the_reading_holds_for_the_polacre_probes_and_for_the_committed_files_named`.
  The rename moves `conftest.py`'s entry by name, so I have not made it. Say whether I should, or
  whether the engine does it on its branch.
- Her wear rows (7-724) pass as pinned: the wear's limit and the eased mizen move none of them.

### 10.1 Her tack, 40 seeds a wind, in 8, 15, 20, 22 and 25 kn

**The harness** is the lead's probe's (`test_lateen_whole._polacre_tack`), with her own files:
- **Settled close-hauled:** her head 292.5°, the wind from the north, gusts and shifts as the
  scenario's defaults, `set plain sail`, then `trim sails` every 120 s after 240 s.
- **Settled for** 900 s (the polacre of war) and 2,400 s (the merchant polacre, as the engine
  settled her, her sixteen hands being slow to set her sail).
- **Then `tack ship`**, her lateens shifted in stays as it orders.
- **The two sides:**
  - **the hash**, the reading as built;
  - **the reading taken away**, `head_yards_abaft_a_bare_mast` monkeypatched to False as the
    engine's own tests do it: the trunk's tack, with fault 85's words.

**Each tack is measured from "Ready about", over 900 s.**
- The merchant polacre's tack waits behind the trimming her watch of sixteen is still at, and
  the log says so ("'Tack ship' will follow 'trim the foresail', which the hands are still
  at."). The mean wait is 63 s in 8 kn, then 504, 921, 1,122 and 1,432 s in 15 to 25 kn.
- From the order itself, many of her tacks had not ended in 900 s.
- The polacre of war waits 9 to 273 s.

**The merchant polacre** (the hash / the reading taken away; "worn round" is fault 85's "Missed
stays and wore round", by the stern):

| wind | through | hung (of them through) | fell off on the old tack | their mean ground lost | worn round | refused, no way | ground in 900 s, mean |
|---|---|---|---|---|---|---|---|
| 8 kn | 39 / 39 | 11 (11) / 3 (3) | 0 / 0 | - | 0 / 0 | 1 / 1 | +208 / +165 m |
| 15 kn | 40 / 4 | 10 (10) / 2 (1) | 0 / 6 | - / 213 m | 0 / 30 | 0 / 0 | +302 / -10 m |
| 20 kn | 37 / 3 | 17 (14) / 3 (3) | 3 / 0 | 845 m / - | 0 / 37 | 0 / 0 | +299 / +259 m |
| 22 kn | 32 / 2 | 14 (6) / 2 (2) | 8 / 0 | 809 m / - | 0 / 38 | 0 / 0 | +220 / +413 m |
| 25 kn | 23 / 2 | 23 (6) / 2 (2) | 17 / 0 | 899 m / - | 0 / 38 | 0 / 0 | -59 / +568 m |

**The polacre of war:**

| wind | through | hung (of them through) | fell off on the old tack | their mean ground lost | worn round | refused, no way | ground in 900 s, mean |
|---|---|---|---|---|---|---|---|
| 8 kn | 39 / 39 | 26 (26) / 7 (7) | 0 / 0 | - | 0 / 0 | 1 / 1 | +177 / +134 m |
| 15 kn | 40 / 4 | 32 (32) / 8 (4) | 0 / 1 | - / 328 m | 0 / 35 | 0 / 0 | +295 / +218 m |
| 20 kn | 27 / 8 | 38 (25) / 11 (8) | 13 / 0 | 827 m / - | 0 / 32 | 0 / 0 | +7 / +437 m |
| 22 kn | 13 / 15 | 35 (9) / 15 (15) | 26 / 0 | 841 m / - | 1 / 25 | 0 / 0 | -395 / +483 m |
| 25 kn | 3 / 21 | 39 (2) / 23 (21) | 37 / 1 | 937 m / 887 m | 0 / 18 | 0 / 0 | -841 / +506 m |

- **"Refused, no way"** is the game's own check, the same seed on both sides: the merchant
  polacre's seed 1 in 8 kn ("Could not go about: she has not way enough on her to stay: 1.6 kn
  through the water.", as her tack began), and the polacre of war's seed 39 in 8 kn (refused at
  the order at 1.7 kn).
- **The hung tacks** include those that hang and come round.

**What her files do, put plainly:**
- **In 8 and 15 kn the hash is better on both files.** Every tack comes round by the head. With
  the reading taken away, 30 and 35 of 40 in 15 kn came round only by the stern.
- **From 20 kn the hash costs her, and the polacre of war more than the trader.** On the hash
  she hangs, and many fall off on the old tack, losing 800 to 940 m to leeward in 900 s:
  - the polacre of war 13 of 40 in 20 kn, under the lateen's tack line, 26 in 22 kn and 37 in
    25 kn;
  - the merchant polacre 3, 8 and 17.

  With the reading taken away, nearly all of them come round by the stern instead and make
  ground to windward (+259 to +568 m).
- So on her files the cost the engine found on the lead's probe in 25 kn begins at 20 kn, for
  the polacre of war one tack in three. Under the tack line, a player who tacks her in a fresh
  breeze will see her miss stays.
- **The variant** (the haul at her head through the wind, waiting on no other yard) is the
  engine's; I have not built or measured it. This table is the cross-check on the hash. If the
  engine's variant is on a branch, I run the same 800 tacks on it as soon as I am told.

**Her own truth's settle** (7-724's, seed 7, by the wind on the starboard tack), in 10, 15 and
20 kn, both orders, the hash / the reading taken away:
- **The hash:** every tack "Tacked" by the head, lying 67.5° off on her new tack 300 s on. In
  15 kn:
  - the merchant polacre 476 s with her lateens shifted, 181 s with them left;
  - the polacre of war 369 s and 166 s, hanging in stays first, in 15 and 20 kn.
- **The reading taken away:** in 15 kn the merchant polacre missed stays (529 s) with her
  lateens shifted and wore round with them left (418 s); the polacre of war wore round both
  ways (453 and 403 s). In 20 kn, every one of the four wore round.

**Not pinned:** 7-724's tack waits on the lead's choice between the hash and the variant (nudge
195), so that I pin the reading that stands.

**Next:** the lead's choice, then her tack pinned in 7-724, old beside new. The heave-to hash
when you say it is there. Then both tiers whole on her hash, `every_hull`, and the testing
report last.

## 11. 2026-12-11: the variant measured beside the hash; the heave-to hash merged

### 11.1 Nudge 195's variant on her 400 tacks (nudge 198's three counts)

**The variant** is `claude/pkg-90-tack-variant` at c908859, merged in a scratch worktree of her
branch at 9d163f1, her table's own tree, and not into her branch. It runs her section 10.1
harness unchanged:
- the same 40 seeds a wind;
- settled close-hauled, then `tack ship`;
- measured from "Ready about" over 900 s.

Its trunk column would be my "reading taken away" again, so that column is section 10.1's.

Each cell gives **through by the head / round by the stern onto the new tack / fallen off on the
old tack**, and the mean ground lost by those fallen off. The refused are apart: 1 in 8 kn on
each file and each side, the same seed, for want of way.

**The merchant polacre:**

| wind | the hash | the variant | the trunk's tack |
|---|---|---|---|
| 8 kn | 39 / 0 / 0 | 39 / 0 / 0 | 39 / 0 / 0 |
| 15 kn | 40 / 0 / 0 | 33 / 6 / 1, 266 m lost | 4 / 30 / 6, 213 m lost |
| 20 kn | 37 / 0 / 3, 845 m lost | 10 / 30 / 0 | 3 / 37 / 0 |
| 22 kn | 32 / 0 / 8, 809 m lost | 7 / 33 / 0 | 2 / 38 / 0 |
| 25 kn | 23 / 0 / 17, 899 m lost | 1 / 39 / 0 | 2 / 38 / 0 |

**The polacre of war:**

| wind | the hash | the variant | the trunk's tack |
|---|---|---|---|
| 8 kn | 39 / 0 / 0 | 39 / 0 / 0 | 39 / 0 / 0 |
| 15 kn | 40 / 0 / 0 | 13 / 25 / 2, 358 m lost | 4 / 35 / 1, 328 m lost |
| 20 kn | 27 / 0 / 13, 827 m lost | 5 / 35 / 0 | 8 / 32 / 0 |
| 22 kn | 13 / 1 / 26, 841 m lost | 3 / 37 / 0 | 15 / 25 / 0 |
| 25 kn | 3 / 0 / 37, 937 m lost | 4 / 36 / 0 | 21 / 18 / 1, 887 m lost |

**By nudge 198's rule 1, the variant fails on both files.**
- **In 15 kn it brings fewer through by the head than the hash:** 33 and 13 of 40, against 40
  and 40.
- **In 15 kn the polacre of war is left on the old tack 2 times,** against the trunk tack's 1.
  The merchant polacre is left there once, against the trunk's 6.
- **In 20 kn and over it leaves none on the old tack on either file.** Nearly every tack there
  comes round by the stern, as on the trunk's tack. The polacre of war comes through by the
  head less often than on the trunk's tack: 5, 3 and 4, against 8, 15 and 21.
- These agree with the engine's merchant polacre (hash / variant through by the head: 39/39,
  40/31, 37/11 and 36/3 in 8, 15, 20 and 22 kn). Mine are 39/39, 40/33, 37/10 and 32/7. The
  harnesses differ: mine is measured from "Ready about".

**For rule 2's figure: running now, the same harness on the same tree,** in 12 and 17 kn on both
files, the hash and the trunk's tack. Seventeen knots is the start of a fresh breeze. On the hash
in 15 kn neither file falls off; in 20 kn the polacre of war falls off 13 times in 40, more than
one in ten. So the figure lies between 15 and 20 kn, and the 17-kn row places it. It follows in
the next section.

### 11.2 The heave-to hash merged; her rows wait on its next hash

- **Merged, as a merge commit:** `claude/pkg-90-heave-to` at b3e4c64, its hash f85ca58
  (249346f). Then the trunk at ee2576f (4b41781, docs only).
- **Two conflicts, both in documents:** the engine's report and `docs/dev/TuningNotes.md`, where
  the tack-reading's and the heave-to's sections were each added at the end. Both kept whole,
  the tack-reading's first; no line of either side lost.
- **The code merged with no conflict:** `scripts.py`, `runner.py`, `verbs.py`, `conftest.py` and
  `test_lateen_whole.py`. Ruff clean.
- **Her heave-to rows are not written yet:** by nudge 202 they go on the heave-to hash named
  again, the 9.5 to 10.9 kn row among them. My measure is ready, in 7-722's own settle (seed 7).
  On f85ca58 it gives the engine's figures. For the polacre of war in 15 kn, reefed first:
  - her reefs in at 466 s;
  - hove to 188 s after the order, at 1.39 kn and 54.6° off;
  - truth 12's reading 0.97 kn, 54.1 to 54.7° off.
- **Her rows, as I will write them,** all under truth 7-722, her design's P3. Her numbers are
  7-720 to 7-725 (`Plan-Package90.md` §10.1); 7-726 on is the xebec's.
  - **Truth 12's row**, her road declared: unreefed in 8 kn; "close reef the main topsail and
    the fore lateen" first, then `heave to`, where the wind wants her canvas.
  - **Beside it, her own:** `heave to` alone from plain sail, inside the band when "Hove to" is
    said, with the time, in 8, 12, 15, 20 and 25 kn on both files, and the 9.5 to 10.9 kn row.

**Next:** the 12 and 17-kn rows (section 12). The lead's choice of reading, then 7-724 pinned.
The heave-to hash named again, then her rows. Then both tiers whole, `every_hull`, and the
testing report last.

## 12. 2026-12-11: her table in 12 and 17 kn, for rule 2's figure

The same harness on the same tree as sections 10.1 and 11.1: 9d163f1 in a scratch worktree, 40
seeds a wind, measured from "Ready about". Each cell gives through by the head / round by the
stern / fallen off on the old tack.

| wind | the merchant polacre: the hash | the trunk's tack | the polacre of war: the hash | the trunk's tack |
|---|---|---|---|---|
| 12 kn | 40 / 0 / 0 | 35 / 3 / 2, 302 m lost | 40 / 0 / 0 | 16 / 16 / 8, 315 m lost |
| 17 kn | 40 / 0 / 0 | 0 / 39 / 1, 317 m lost | 37 / 0 / 3, 617 m lost | 8 / 32 / 0 |

**Her whole table on the hash: those left on the old tack, of 40:**

| | 8 kn | 12 kn | 15 kn | 17 kn | 20 kn | 22 kn | 25 kn |
|---|---|---|---|---|---|---|---|
| the merchant polacre | 0 | 0 | 0 | 0 | 3 | 8 | 17 |
| the polacre of war | 0 | 0 | 0 | 3 | 13 | 26 | 37 |

**The figure, by nudge 200's measure.** The game's wind words (`units.describe_wind_strength`)
bound a moderate breeze at 11 kn, a fresh breeze at 17, a strong breeze at 22 (also
`LATEEN_TACK_KN`) and a moderate gale at 28. On the hash:
- **At 17 kn neither file is left on the old tack in more than one tack in ten:** the polacre of
  war 3 of 40, the merchant polacre none.
- **At 22 kn the polacre of war is left there 26 times in 40,** and 13 already at 20 kn.
- **So the highest of the game's figures that holds is 17 kn,** the start of a fresh breeze. It
  is the figure nudge 200 named as likely.

**What she would do under it** (the hash's timing under 17 kn, the trunk's at and over it; the
rows as measured, the mean wind at the order):

| | 8 kn | 12 kn | 15 kn | 17 kn | 20 kn | 22 kn | 25 kn |
|---|---|---|---|---|---|---|---|
| the merchant polacre | 39 / 0 / 0 | 40 / 0 / 0 | 40 / 0 / 0 | 0 / 39 / 1 | 3 / 37 / 0 | 2 / 38 / 0 | 2 / 38 / 0 |
| the polacre of war | 39 / 0 / 0 | 40 / 0 / 0 | 40 / 0 / 0 | 8 / 32 / 0 | 8 / 32 / 0 | 15 / 25 / 0 | 21 / 18 / 1 |

- **Both files end on the new tack in every wind:** at most 1 tack in 40 is left on the old
  tack, in 17 kn (the merchant polacre) and 25 kn (the polacre of war). The refusals for want
  of way in 8 kn are apart.
- **The cost, as nudge 200 accepted it,** falls on the merchant polacre from 17 to 22 kn. On the
  hash she came through by the head 40, 37 and 32 times in 40 there. Under the figure she comes
  round by the stern and is told so.
- **Seventeen knots itself goes to the trunk's tack** by "at and over it". On the hash both
  files held there (40 and 37 through by the head). If the lead reads the figure as the last
  wind the hash holds in, that is the same 17 kn and the line is drawn on its other side. Both
  readings are measured above.

**Next:** unchanged. The lead's choice, then 7-724 pinned on the reading that stands. The
heave-to hash named again, then her rows. Then both tiers whole, `every_hull`, and the testing
report last.

## 13. 2026-12-11: the trunk at 39be160 waits for the heave-to hash named again

Read: the lead's nudges 204 (the figure, 17 kn, and what 7-724 pins), 211 (fewer pushes) and
221 (the anchor words merged).

- **The trunk at 39be160 does not merge cleanly into her branch.** Tried in a scratch worktree,
  with nothing pushed. Two conflicts are in `docs/` (both kept whole as before), and two hunks
  are in `freesail/evolutions/scripts.py`, in the heave-to. There the heave-to hash's lying-to
  canvas (nudge 188, merged on her branch at 249346f) meets fault 79's mend in the anchor words:
  - the script's fields: `canvas = False` (the heave-to's) beside `lateens_awaited_said =
    False` (the anchor words');
  - what the heave-to waits behind: the reefs of her lying-to canvas (`canvas_reefs_in_hand`)
    beside an all-lateen hull's whole lateens going up (`lateens_unset`).

  That is the engine's code, so I have not resolved it. I take the trunk with the heave-to hash
  named again on it, as one merge commit, unless you say otherwise.
- **Pushes:** her branch has one check queued, on 249346f, her newest code. No later push made
  it moot: those since were report-only or `docs/` only and start none. The runs before it were
  each cancelled by the next. Her next code push will be one: each hash's merge with her rows and
  their notes.
- **Ready for each hash named again:**
  - **the tack reading:** 7-724's pins in her own settle, both files, both orders, 8 to 25 kn,
    and her 40-seed table's three counts again on the hash as it then stands;
  - **the heave-to:** her rows (section 11.2), the 9.5 to 10.9 kn row among them.

## 14. 2026-12-11: the heave-to hash merged (0a0da405); her rows written on it (8092d18)

Read: your messages naming 0a0da405 again (two times moved in 8 kn; the 9.5 to 10.9 kn row free;
push once, with the tack reading), and that it stands as named at the lead's gate (nudge 224),
with the ruling on `heave to` given as she weighs.

### 14.1 The merge

- **One merge commit** of `claude/pkg-90-heave-to` at 55622ae, its hash 0a0da40, which brings the
  trunk at 39be160 (c4e7dd0).
- **Three conflicts, none in code:**
  - the engine's report and `docs/dev/TuningNotes.md`, sections added at the end on both sides:
    both kept whole, hers first, no line of either side lost;
  - `tests/conftest.py`, her three slow rows beside the engine's weighing row: both kept.
- **The code merged clean,** the two `scripts.py` hunks of section 13 among it, as the engine
  resolved them. Ruff clean.

### 14.2 Her rows, both under 7-722 (her design's P3)

**By truth 12's road** (the test of that name, its rows renewed):
- where the wind wants her lying-to canvas (11 kn and over), her own order, "close reef the main
  topsail and the fore lateen", takes the reefs in first;
- `heave to` is then the short evolution, and the band is read from the order as truth 12 reads
  it;
- both files in 8, 15 and 25 kn: the polacre of war's 8-kn row is new.

| file, wind | her canvas's reefs in | +300 s | most, next ten minutes | head off the wind |
|---|---|---|---|---|
| the trader, 8 kn | not wanted | 0.85 kn | 1.12 kn | 56.8 to 62.5° |
| the trader, 15 kn | 620 s | 0.99 kn | 0.99 kn | 53.2 to 54.4° |
| the trader, 25 kn | 768 s | 1.30 kn | 1.30 kn | 53.3 to 54.6° |
| the polacre of war, 8 kn | not wanted | 0.97 kn | 1.20 kn | 57.3 to 61.8° |
| the polacre of war, 15 kn | 466 s | 0.97 kn | 0.97 kn | 54.1 to 54.7° |
| the polacre of war, 25 kn | 587 s | 1.32 kn | 1.32 kn | 53.4 to 54.8° |

The row also reads the line she is hove to with, and her canvas as the heave-to records it, close
reefed with her staysail set, or none of it in 8 kn.

**Her own: `heave to` alone** (new): from plain sail, all hands, the one order.
- "Hove to" is said inside truth 12's band (under 1.6 kn, 45 to 65° off).
- She lies inside it for the ten minutes from the line, and is never aback.
- The line's seconds are pinned a sixth either way, the tartane's rule.
- From 11 kn, the order's first line names her canvas, and so does the line she is hove to with.

| wind | the trader: "Hove to" | the polacre of war: "Hove to" |
|---|---|---|
| 8 kn | 141 s, 1.39 kn | 151 s, 1.43 kn |
| 9.5 kn | 196 s, 1.37 kn | 205 s, 1.34 kn |
| 10 kn | 205 s, 1.35 kn | 212 s, 1.33 kn |
| 10.5 kn | 211 s, 1.34 kn | 217 s, 1.32 kn |
| 10.9 kn | 215 s, 1.34 kn | 220 s, 1.32 kn |
| 12 kn, her canvas | 759 s, 1.39 kn | 602 s, 1.39 kn |
| 15 kn | 821 s, 1.40 kn | 653 s, 1.39 kn |
| 20 kn | 917 s, 1.41 kn | 737 s, 1.41 kn |
| 25 kn | 1,018 s, 1.43 kn | 828 s, 1.44 kn |

- **Her head when the line is said:** 49.6 to 56.5° off. Over the ten minutes after: at most
  1.55 kn (the polacre of war in 10.9 kn), 49.0 to 62.5° off.
- **Beside the engine's figures:** from 9.5 kn up, the same second or up to 3 s fewer. In 8 kn
  the trader reads 141 s (the engine's 147 s) and the polacre of war 151 s (150 s). The cause is
  the hour. Her settle starts at the scenario's 04:00; the engine's starts at 10:00. Started at
  10:00, her settle gives 147 s and 150 s.
- **Not a row of hers:** the trader with her watch alone by night in 10.9 kn reads 1.93 kn at
  300 s and is said hove to at 399 s (the engine's measure). Her rows call all hands, as her
  settle does. The testing report will say it.
- **Run:** `--slow`, her module whole, 50 passed. Fast tier, 21 passed, with 29 left out as slow.
  The new test is among her slow rows in `tests/conftest.py`. Old beside new is in
  `docs/dev/TuningNotes.md` under her section.

### 14.3 `heave to` given as she weighs: ruled

Read. Her gate does not wait on `claude/pkg-90-heave-to-canvas` unless you say so. The testing
report will say what a player meets today:
- given `heave to` as she weighs, with nothing after it, she lies to without her fore lateen;
- in 15 kn she ends about 90° off with sternway, and in 25 kn the heave-to fails;
- the order that serves: set her fore lateen first.

### 14.4 Held on the tack reading

Nothing is pushed until the tack-reading hash is named again with the 17-kn figure. Its branch
still ends at aad5a402, the trunk merged. When it is named:
- one merge commit;
- 7-724's tack pinned in her own settle (seed 7), both files, both orders, 8 to 25 kn;
- her 40-seed table again on that hash, for nudge 204's "no more than one of forty";
- then one push, with this section.

My probe for her own settle is ready. On this tree it gives the trader 476 s in 15 kn, "Tacked",
as in section 10.

**A choice, mine unless you say otherwise:** the 40-seed count is a measure, not a test row. As a
test it would be 560 settles and tacks, about 3 s each, near half an hour on one core. 7-724 pins
her own settle in every wind of nudge 204. The 40-seed table is recorded in
`docs/dev/TuningNotes.md` and here, on the hash as merged.

## 15. 2026-12-11: pushed; the guards the merged hashes brought; 7-724's ruling read (5c09608)

Read: your message to push now and cancel the run, and the lead's nudge 226 (7-724).

### 15.1 Pushed, and the run cancelled

- **Pushed** 55c60b2 (sections 13 and 14, the heave-to merge and her rows).
- **Its run cancelled:** 48876701918, through REST.
- **This push** carries 5c09608 and this section. Its run will be cancelled too, since the tack
  reading's merge comes next.

### 15.2 The run on 249346f had failed, and what is left of it

- **The run on 249346f, her first heave-to merge (f85ca58):** 57 tests failed, the same on
  every shard of both systems.
  - Most were the heave-to's `say_wait` passed to the test doubles' `start`
    (`tests/test_orders.py`, `tests/test_primer.py`, `test_found_on_the_way_85.py`).
  - Those pass on today's head; the engine's later commits mended them.
- **On today's head, four fail.** Found by the five files run whole and by the slow tier on the
  files around her heave-to and tack (866 passed, 3 failed).
- **Three are guards that name committed files** (the plan's §10.4, my row). Each reads her two
  files as its rule means it to; only its list was written before her files. Mended in
  5c09608, old beside new in `docs/dev/TuningNotes.md`:
  - `test_anchor_words.py::test_a_lateen_hull_is_one_by_her_rig_on_every_committed_file`: the
    files, 22 to 24. She is not an all-lateen hull.
  - `test_anchor_words.py::test_the_committed_sails_that_keep_their_side_are_the_two_tartanes_lateens`:
    her fore lateen and mizen in both files are added.
  - `test_lying_to_canvas.py::test_the_rule_reaches_the_polacre_alone`: her two files' fore
    lateen (old: none). Its name holds.
- **The fourth is the engine's:**
  `test_schooner_mast.py::test_a_schooners_main_yards_are_hauled_by_main_topsail_haul[polacre]`.
  - It reads the lead's probe, not her files.
  - It fails on the tack-reading hash 0d34916e on its own tree.
  - 03250445, on `claude/pkg-90-tack-reading` and not yet named, moves the row by the wind. It
    comes with that hash.
- **Asked, for the engine (as nudge 198's rename):** the second guard's name says "the two
  tartanes' lateens", and `trim.keeps_its_side`'s docstring says "no other committed sail is".
  Both are now short of her two files. Both are the engine's: the test file, and
  `freesail/`, which is shut to me.

### 15.3 Her heave-to rows say their hour

Written in `tests/test_polacre.py`, above her row and in both docstrings:
- every row starts at the scenario's 04:00, because her settle is `make`'s, as every truth's is;
- `heave to` is given at 04:40;
- the engine's measure starts at 10:00, and the hour alone moves the 8-kn rows;
- the pins are her own measure from 04:00, so the sixth carries none of the difference.

### 15.4 7-724, as nudge 226 rules it: built on the hash once named

1. **Her seed-7 tack in every wind:** 8, 12, 15, 17, 20, 22 and 25 kn, both files, in her own
   settle. By the head under 17 kn, round by the stern onto the new tack from it.
2. **The odds:** ten seeds at 15 kn and ten at 17 kn on both files, forty tacks in all. The
   count left on the old tack is pinned with its measure beside it, no wider than the measure
   needs. It goes in her slow rows.
   - **My choice of harness:** the forty-seed table's own, its seeds 0 to 9. That means the
     scenario's gusts and shifts, `set plain sail`, trimmed every two minutes, measured from
     "Ready about".
   - Her own settle has no gusts or shifts (`make` sets both to nought), so its seeds would
     not differ.
   - The ten are then the first ten of the table, which is measured again beside them.
3. **The forty-seed count in all seven winds**, measured again on the hash, goes in
   `docs/dev/TuningNotes.md` and the testing report. The test's words say it is to be measured
   again whenever the tack's script or her rig's rule changes.

I am measuring on 03250445 with the trunk merged (aad5a402) in a scratch tree meanwhile, so
that her rows are ready when the hash is named. They are measured again on the hash as named.

## 16. 2026-12-11: 7-724 measured on the tack reading before it is named: two left in 17 kn

Measured on `claude/pkg-90-tack-reading` at aad5a402 (03250445, the 17-kn figure, with the trunk
merged), merged into her branch in a scratch tree and not pushed.
- One conflict in code: `tests/test_tack_reading.py`, the guard's docstring, her words and the
  engine's rename note kept together. The documents kept both sides.
- Everything here is measured again on the hash as named.

### 16.1 Her seed-7 tack in every wind (nudge 226, item 1): as ruled

Her own settle, seed 7, from 04:00. Every tack ends on the new tack: under 17 kn "Tacked", and
from 17 kn "Missed stays and wore round", told at "ready about". The order to her tack's end, in
seconds:

| file, order | 8 kn | 12 kn | 15 kn | 17 kn | 20 kn | 22 kn | 25 kn |
|---|---|---|---|---|---|---|---|
| the trader, `tack ship` | 450 | 459 | 476 | 542 | 568 | 592 | 631 |
| the trader, lateens left | 268 | 206 | 181 | 373 | 327 | 299 | 265 |
| the polacre of war, `tack ship` | 390 | 361 | 369 | 415 | 430 | 448 | 473 |
| the polacre of war, lateens left | 250 | 170 | 166 | 357 | 315 | 284 | 250 |

- Her lateens end to leeward of their masts when shifted, and on the bad hand when left.
- **What a player reads:** the trader with her lateens shifted is said to have fallen off as her
  tack ends in 8, 17 and 20 kn. "Missed stays and wore round; braced up on the larboard tack,
  heading S by E (170°), but she has fallen off: she lies 170° off the wind with three knots of
  way" in 17 kn, and 79° and 82° off in 8 and 20 kn. She is on the new tack. (Corrected in
  section 17: this quote first began "Tacked;", a slip of my pen.)

### 16.2 Her forty-seed table (item 3)

Her table's harness, as section 10: forty seeds a wind, the scenario's gusts and shifts. Each
cell gives through by the head / round by the stern / left on the old tack.

| wind | the merchant polacre | the polacre of war |
|---|---|---|
| 8 kn | 39 / 0 / 0, 1 refused for want of way | 39 / 0 / 0, 1 refused |
| 12 kn | 40 / 0 / 0 | 40 / 0 / 0 |
| 15 kn | 39 / 1 / 0 | 40 / 0 / 0 |
| 17 kn | 16 / 24 / 0 | 24 / 14 / **2**, 558 m lost |
| 20 kn | 5 / 35 / 0 | 8 / 32 / 0 |
| 22 kn | 2 / 38 / 0 | 15 / 25 / 0 |
| 25 kn | 2 / 38 / 0 | 21 / 18 / 1, 887 m lost |

**The polacre of war in 17 kn is left on the old tack in 2 tacks of 40** (seeds 1 and 21). That
is over nudge 204's "no more than one of forty in any wind". Every other wind of both files is
within it. 25 kn is the trunk's tack to the tack: section 12's 21 / 18 / 1.

**The cause, measured:** her tacks at 17 kn again, with the line she is told at "ready about"
recorded.
- **Gusts put the wind she feels on either side of the line.** In a mean 17 kn, the wind her
  people feel at "ready about" is under 17 kn in 22 of the war file's 40 tacks, and 16 of the
  trader's. Those take the reading's tack.
- **The polacre of war:** of her 22 read under the line, 20 come through by the head and **2 are
  left on the old tack.** Of her 18 told she will hardly stay (17.1 to 18.8 kn felt), 14 come
  round by the stern and 4 through by the head.
- **The merchant polacre:** her 16 read under the line all come through by the head. Her 24 told
  (17.0 to 21.1 kn felt) all come round by the stern.
- **So the two left are the reading's own tack, just under its line.** On the hash that read her
  build in every wind, the polacre of war was left in 3 of 40 at 17 kn (section 12).
- **The same gusts bring the line into a lower mean wind:** the trader in 15 kn is told once in
  40 and comes round by the stern.

**For the lead:**
- **(a), my pick:** accept and record. Her table and the testing report say 2 of 40 in 17 kn.
  7-724's odds pin the polacre of war's 1 of 10 there (seed 1).
- **(b):** the engine moves the reading's line or what it reads. That is the engine's, not mine.

### 16.3 Her rows, drafted on the scratch tree; they pass there

- **The tack:** her seed-7 rows (16.1), 28 rows, the tack's end and its seconds a sixth either
  way. From 17 kn they also read the line she is told, its wind within a knot of the wind, and
  "Missed stays and wore round".
- **The odds:** seeds 0 to 9 of her table, in its harness, at 15 and 17 kn on both files. Pinned
  left on the old tack: the trader 0 and 0, the polacre of war 0 and 1. The others must end on
  the new tack, none refused. The measure is beside each pin.
- **Run on the scratch tree:** `--slow` 7-724 whole, 36 passed. The odds rows take 46 to 49 s
  each on the trader (her table's settle is 2,400 s) and 13 s on the polacre of war.
- They go into her branch with the hash once named, measured again there. Her slow rows in
  `tests/conftest.py` take the two new tests.

## 17. 2026-12-11: §16.1's quote was a slip of my pen; fault 85's words hold

You asked for the event's own words and its `by_the_stern` for the trader's three tacks that end
fallen off. Read again on the scratch tree (aad5a402 merged), seed 7, her own settle, her lateens
shifted:

| wind | the event | `by_the_stern` | told at "ready about" |
|---|---|---|---|
| 8 kn | `ship.tacked` at 450 s: "Tacked; braced up on the larboard tack, heading E by N (79°), but she has fallen off: she lies 79° off the wind with two knots of way." | not set | nothing |
| 17 kn | `ship.tacked` at 542 s: "Missed stays and wore round; braced up on the larboard tack, heading S by E (170°), but she has fallen off: she lies 170° off the wind with three knots of way." | True | "The wind 17 knots, a fresh breeze: she will hardly stay in it, …" |
| 20 kn | `ship.tacked` at 568 s: "Missed stays and wore round; braced up on the larboard tack, heading E by N (82°), but she has fallen off: she lies 82° off the wind with five knots of way." | True | "The wind 20 knots, a fresh breeze: …" |

- **My quote in §16.1 began "Tacked;" where the event says "Missed stays and wore round;".** It
  was my slip, made in copying. The recorded line (`tack3/own-polacre-tack_ship.jsonl`, my
  scratch) has the right words. §16.1 is corrected and says so.
- **Fault 85's mend holds** for a tack that ends while she is still far off the wind: at 17 kn
  she ends 170° off, by the stern, and is told so.
- **My drafted rows read it too:** from 17 kn they assert the end's words begin "Missed stays
  and wore round;" and that `by_the_stern` is True. Under 17 kn they assert "Tacked;" and the
  flag unset. They passed on the scratch tree.

## 18. 2026-12-11: the two tacks left on the old tack in 17 kn, their lines whole

Read: the lead's nudge 231 (the 2 of 40 accepted; the line stays at the fresh breeze) and your
ask for these lines. The polacre of war, 17 kn, seeds 1 and 21 of her table, its harness
(section 10), on the scratch tree with aad5a402 merged. Every line from the order to 900 s
after "Ready about", the bells and leeway included, as the log has them.

**polacre-of-war, 17 kn, seed 1: the order's reply order.accepted: Order: tack ship.**

```
    0 s  order.accepted         Order: tack ship.
    1 s  evolution.waiting      'Tack ship' will follow 'trim the foresail', which the hands are still at.
   34 s  sail.trimmed           Trimmed the sheets of the jib, the mizen and the foresail; 21° to 24° off the centreline.
   34 s  crew.all_hands         All hands! (to tack ship)
   34 s  helm.order             Ready about. Helm's a-lee; ease off the head sheets; haul aft the mizen sheet; the lateens to be shifted in stays.
   34 s  evolution.started      All hands about ship.
   40 s  ship.leeway            Leeway 6° to larboard.
   74 s  wind.gust              A gust: 21 knots, the mean 16.
   75 s  evolution.step         Rise main tack and sheet. Mainsail haul.
   92 s  helm.order             Her way is gone; she hangs in stays. Helm kept a-lee; the head sheets held to windward; the mizen hauled over to windward.
  108 s  ship.missed_stays      Missed stays: she fell off on the old tack. Up helm; square the yards; flatten in the head sheets; ease off the mizen sheet.
  124 s  crew.all_hands_up      All hands on deck.
  164 s  ship.fell_off          Squared the yards; she fell off on the starboard tack, to try again or to wear.
  164 s  crew.piped_down        Piped down; the starboard watch has the deck.
  180 s  ship.leeway            Leeway 49° to larboard.
  240 s  ship.leeway            Leeway 7° to larboard.
  300 s  ship.leeway            Leeway 9° to larboard.
  310 s  ship.lifting           Her sails lifting, the wind 88° on the starboard bow: the yards are not trimmed for this course; trim for close hauled, or keep her away.
  494 s  wind.gust              A gust: 17 knots, the mean 15.
  509 s  ship.leeway            Leeway 8° to larboard.
  567 s  ship.lifting           Her sails lifting, the wind 88° on the starboard bow: the yards are not trimmed for this course; trim for close hauled, or keep her away.
  569 s  ship.leeway            Leeway 10° to larboard.
  738 s  wind.gust              A gust: 17 knots, the mean 14.
  755 s  ship.leeway            Leeway 8° to larboard.
  815 s  ship.leeway            Leeway 10° to larboard.
  824 s  ship.lifting           Her sails lifting, the wind 89° on the starboard bow: the yards are not trimmed for this course; trim for close hauled, or keep her away.
  841 s  wind.gust              A gust: 17 knots, the mean 14.
  875 s  ship.leeway            Leeway 8° to larboard.
  900 s  clock.bell             1 bell.
```

**polacre-of-war, 17 kn, seed 21: the order's reply order.accepted: Order: tack ship.**

```
    0 s  order.accepted         Order: tack ship.
    1 s  crew.all_hands         All hands! (to tack ship)
    1 s  helm.order             Ready about. Helm's a-lee; ease off the head sheets; haul aft the mizen sheet; the lateens to be shifted in stays.
    1 s  evolution.started      All hands about ship.
    1 s  ship.leeway            Leeway 4° to larboard.
   39 s  evolution.step         Rise main tack and sheet. Mainsail haul.
   40 s  wind.gust              A gust: 20 knots, the mean 16.
   58 s  helm.order             Her way is gone; she hangs in stays. Helm kept a-lee; the head sheets held to windward; the mizen hauled over to windward.
   80 s  ship.missed_stays      Missed stays: she fell off on the old tack. Up helm; square the yards; flatten in the head sheets; ease off the mizen sheet.
   90 s  crew.all_hands_up      All hands on deck.
  138 s  ship.fell_off          Squared the yards; she fell off on the starboard tack, to try again or to wear.
  138 s  crew.piped_down        Piped down; the starboard watch has the deck.
  150 s  ship.leeway            Leeway 51° to larboard.
  210 s  ship.leeway            Leeway 7° to larboard.
  270 s  ship.leeway            Leeway 9° to larboard.
  273 s  ship.lifting           Her sails lifting, the wind 88° on the starboard bow: the yards are not trimmed for this course; trim for close hauled, or keep her away.
  343 s  wind.gust              A gust: 19 knots, the mean 16.
  366 s  ship.leeway            Leeway 8° to larboard.
  835 s  wind.gust              A gust: 22 knots, the mean 17.
  835 s  ship.leeway            Leeway 10° to larboard.
  900 s  clock.bell             1 bell.
```

**Nothing says more than is true.**
- **She misses stays and is said to:** "Missed stays: she fell off on the old tack", and then
  "Squared the yards; she fell off on the starboard tack, to try again or to wear." Nothing
  says she tacked or wore: no `ship.tacked` or `ship.wore`.
- **She is on the old tack at the end** (`dyn.tack` starboard).
- **Her lateens were not shifted, and no line says they were.** "Ready about" says "the
  lateens to be shifted in stays", the plan at the order. They stay set, to leeward of their
  masts on the starboard tack, before and after.
- **Each was read under the line:** "Rise main tack and sheet. Mainsail haul.", her main's
  yards swung with her after yards. She was told nothing at "ready about". The gusts after
  name the mean as 16 kn.
- **After it:** "Her sails lifting, the wind 88° on the starboard bow: … trim for close hauled,
  or keep her away" until an order is given, every 257 s on seed 1. The leeway reads 49° and
  51° once, as she gathers way with her yards squared.

**For the testing report,** as you put it: at the fresh breeze's own edge the polacre of war may
hang in stays about one tack in twenty. Under it she stays; above it she is brought round by the
stern. On the hash as named: the table again (2 of 40 at 17 kn and 1 at 25 kn on the war file,
none on the trader, as measured then), and 7-724's sample pinning the war file's own count of
ten at 17 kn with its seeds, no wider.

## 19. 2026-12-11: the heave-to sent back is already in her branch; held, a question

Read: the lead's nudge 232 (§18 closed; 55622aea sent back; a new heave-to hash to come, her
mizen lateen in her lying-to canvas and her furled canvas set as she weighs).

**55622aea is already in her branch, and pushed.**
- **Merged as c4e7dd0** by your earlier message's word ("Take it as one merge commit, which
  brings you the trunk too, and write your heave-to rows on it"). It went out in the push of
  55c60b2 (section 14).
- **The heave-to before it has been in her branch since 249346f:** f85ca58, by the word of that
  day (section 11.2).
- **Her rows written on it** (8092d18, 5c09608) stay as they are, as you say, until the new hash
  is named.
- **I have not undone it.** A pushed merge can't be taken out by rewriting her branch: no rebase,
  no force-push. It can only be reverted by a new commit, and that revert would itself have to
  be reverted to take a new hash that builds on 55622aea.

**The question: how does the new hash stand to 55622aea?**
- **(a), my pick: it builds on `claude/pkg-90-heave-to` at 55622aea.** Then I take it as one
  merge commit when it is named, and it brings its change on top. Nothing is undone meanwhile,
  and her 7-722 rows are measured again on it.
- **(b): it starts afresh from the trunk.** Then I need the lead's word on taking the old heave-to
  out: reverting c4e7dd0 and the heave-to part of 249346f by new commits, or another way. I do
  nothing until then.

**The tack reading comes first, as you say, merged on its own.** Her branch already holds the
heave-to at 0a0da405 beneath it. So did my scratch tree, where 7-724 was measured (section 16).
The tack's settle gives no heave-to order, so I expect no change from it. When the tack reading
is named, the table and the seed-7 rows are measured again on her branch as it then stands, and
I will say if any row moves.

## 20. 2026-12-12: the tack reading merged (76bd40a); no row moved; 7-724 pinned (dfbeee1)

Read: your message that the tack reading is named (aad5a402, its report d4850dbe), and the lead's
nudge 231.

### 20.1 The merge

- **One merge commit,** 76bd40a, of `claude/pkg-90-tack-reading` at d4850dbe.
- **Three conflicts:**
  - the guard's docstring in `tests/test_tack_reading.py`: her words and the engine's rename
    note kept together, as on my scratch tree;
  - the engine's report and `docs/dev/TuningNotes.md`: both sides kept.
- **A fault of my merging, found and mended before the push:** keeping both sides put the
  engine's section on the hash 0d34916e into each document twice. Each side held it, in a
  different place. My check had looked for lost lines, not doubled ones.
  - The second copies were exactly the first. I removed them, in the merge commit before it was
    pushed.
  - Every line of each side is still there. No `##` heading stands twice in either document.
  - From now on I check for doubled sections too.
- **The code merged clean.** `test_schooner_mast.py::…[polacre]` now passes (section 15.2).

### 20.2 Measured again on her branch: no row moved

The seed-7 rows (28) and her forty-seed table (560 tacks) were run again on her branch at 76bd40a.
Every record is the same as on the scratch tree in sections 16 to 18: 588 of 588. The tables in
section 16 stand as they are:
- left on the old tack, of 40: the polacre of war 2 at 17 kn (seeds 1 and 21) and 1 at 25 kn
  (seed 2);
- none on the trader in any wind.

### 20.3 7-724 pinned (dfbeee1), as nudges 226 and 231 rule

- **Her seed-7 tack** in 8, 12, 15, 17, 20, 22 and 25 kn, both files, both orders: 28 rows.
  - Under 17 kn: "Tacked", by the head, nothing told.
  - From 17 kn: the line she is told at "ready about", its wind within a knot. Then "Missed stays
    and wore round" with `by_the_stern`.
  - On the new tack, her lateens to leeward or on the bad hand. The seconds a sixth either way.
- **Her odds:** seeds 0 to 9 of her table, in its harness, at 15 and 17 kn on both files.
  - Left on the old tack, no wider than measured: the trader none and none; the polacre of war
    none in 15 kn, and in 17 kn one, seed 1 alone (`ODDS_LEFT_SEEDS`).
  - Every other tack must end on the new tack, none refused or unended.
- **The forty-seed table stays a measure:** in `docs/dev/TuningNotes.md` under her section, old
  beside new. It is to be measured again whenever the tack's script or her rig's rule changes.
- **Run:** `--slow` on her module, `test_tack_reading.py` and `test_schooner_mast.py`, 186
  passed. Her slow rows in `tests/conftest.py` take both new tests.
- **The step's end:** `gen_ships` to scratch, 24 of 24 files byte for byte; her two load under
  `-W error`; `check_viewer_guns` clean; ruff clean, LF.

### 20.4 Beside the engine's table at 25 kn, in a line

Mine sets no "brace sharp up" and settles 2,400 s (the trader) or 900 s (the polacre of war),
trimmed every 120 s after the first 240. It counts each tack by its first end, up to 900 s after
"Ready about", which on the trader comes up to 600 s after the order. The engine's settles her
close-hauled and trimmed and stops 900 s from the order. So each seed meets different gusts at
the order, and the windows differ. My harness is unchanged.

**Next:** this push, its run cancelled. Then the heave-to hash when it is named (7-722 measured
again). Then both tiers whole, `every_hull`, and the testing report last.

## 21. 2026-12-12: her wale filed, the owner's P-8; it clears her ports on both files

The coordinating session passed on the owner's choice, reading (c) of §5.2: "Yes, all three"
(P-8, Part F of `docs/design/Decisions-Package90-2026-11.md` at claude/pkg-90 f4247895). Her
module files the wale in both files through the generator.

### 21.1 The figure (JUDGEMENT)

- **The band:** 0.30 m deep, laid on her breadth line at each of its seventeen stations, x −12.0
  to +12.0. Its lower edge is 0.04 m under the line.
- **Where it comes from:**
  - Steel's rule gives the lower edge with her lower height of breadth (pages-polacre.md §2.2), but
    no depth.
  - The depth is the tartane's band on Chapman's Pl. LVII No. 16 at its middle, 0.26 m in hers
    (pages-tartane.md §5.3, §6.2). Carried by the breadths (7.52 over 6.61 m), that is 0.30 m.
  - The choice is the owner's P-8.
- **In her files:** marked `judged`, its note naming the tartane's plate and P-8. Her design
  document's §3.4 gains the line.
- **Found, for the owner:** the tartane's band is 0.26 m deep only at its middle (pages-tartane.md
  §5.3's table, x −2 to +2 ft). Over the rest of its run it is 0.16 m, which carried would be
  0.18 m. So 0.30 m is that band at its deepest. The tartane's own note calls her wale "a band
  0.16 m deep" while its line is 0.26 m deep amidships. That note is in her file, not mine.

### 21.2 The clearance, on each file

Measured over every port's width, the sill taken level across the port as filed:

| file | stern chase sill (x −12.0) | the wale there | least gap | least gap at any other port |
|---|---|---|---|---|
| the merchant polacre | 1.98 | 1.66 to 1.96 | 0.02 under | 0.28 under (x −3.0) |
| the polacre of war | 2.26 | 1.94 to 2.24 | 0.02 under | 0.28 under (x −3.0) |

One figure clears both files. The polacre of war's profile stands 0.28 m above the trader's, so
her wale and her sills rise together. No port moved. The wale ends at her breadth line's last
station, x −12.0, as the picture draws it; the after half of the stern chase port has no wale
under it.

### 21.3 Nothing she sails by moved

- Her old and new files, loaded side by side through `load_spec` and `load_ship`, differ only in
  `profile.wales_m`, its mark and the file's own path. Every figure the engine builds from them
  is equal.
- The engine reads no wale: in `freesail/` only the schema names it, and the viewer draws it.
- `gen_ships`: her two files change, and the other 22 are byte for byte (`cmp`).

### 21.4 Rows moved, old beside new (`docs/dev/TuningNotes.md`, her section)

- `WALE_UNREAD`: old, the *Neufchatel* and her two files; new, the *Neufchatel*. The comment says
  why, old beside new.
- `CHORD_OFF_THE_SIDE_M`: old 0.000 on both (her port bands, 0.0002 m). New 0.036 on the trader
  and 0.031 on the polacre of war: her wale's after end at x −12.0, where her side turns in to
  the transom. Her port bands are unchanged. Each wale and band still follows the drawn side
  within 2 mm.
- Her one-hull test takes the wale's two edges as heights raised by her rise.
- New: `test_her_wale_on_her_breadth_line_runs_through_none_of_her_ports`. It checks the figure on
  both files and the gaps in §21.2.

### 21.5 Run

- Her module: 22 fast rows passed.
- The viewer's rows that name her: 113 passed.
- The viewer's wale, band and closed-hull tests on every file: 149 passed.
- Her files load under `-W error`, and `check_viewer_guns` is clean.
- The slow tier (`--slow`) on her module, the whole of `tests/test_view_geometry.py`,
  `test_anchor_words.py` and `test_lying_to_canvas.py`: 1,726 passed.

**Next:** this push, its run cancelled. Then the tack reading's new hash and the heave-to's, when
each is named. Then both tiers whole, `every_hull`, and the testing report last.

## 22. 2026-12-18: the trunk merged (11406063); 7-724 judged again, only words moved

### 22.1 The merge

- One merge commit of the trunk at 50c07e4d (the tack reading's final form, 9a788ca2; package
  136; the rest). Pushed with its run cancelled.
- Conflicts in `docs/dev/TuningNotes.md` and `tests/conftest.py`, each resolved keeping both sides.
  - In the notes, the trunk's sections stand in its order, and her four are placed after the
    sections they follow on her branch. No line of either side is lost, and no heading is doubled.
  - In conftest, her slow rows and the trunk's are both kept.
- The other merged files lose no line of either side beyond those the other side changed. Each
  `##` heading appears once in the notes and in both reports.
- `gen_ships`: 24 of 24 files byte for byte. Her two files load under `-W error`, and
  `check_viewer_guns` is clean.

### 22.2 7-724 against the reading as merged

Under 17 kn she tacks by her build; from 17 kn she takes the trunk's tack and is told so first.

- **Her seed-7 rows (28):** each ends at the same second as before, with the same end and tack,
  and her lateens on the same sides.
- **The line at "ready about"**, in every row from 17 kn, is now "The wind N knots, <strength>:
  she may miss stays in it, and missing them she most often comes round by the stern."
- **One end lies before the wind:** the trader with her lateens shifted, in 17 kn, at 169.5°
  off. It now reads "Missed stays and wore round; she lies before the wind, the wind on her
  larboard quarter, heading S by E (170°)." The old line was "braced up on the larboard tack, ...,
  but she has fallen off: she lies 170° off the wind with three knots of way". The other 27 rows
  end 63° to 82° off, "braced up on the larboard tack".
- **Her forty-seed table:** all 560 records have the same figures as at 76bd40a. The counts,
  and the seeds left on the old tack, stand as in §20.
  - Nine ends' words moved: the trader's in 17 kn that end 152.7° to 177.0° off.
  - None ends that way in 20 kn. The engine's note counts seven and two on its own run of the
    harness; the cause of the difference is not measured.
- **Her wear** in 15 kn does not reach its limit. All four rows end at their pinned seconds
  (489 s on the trader, 492 s on the polacre of war): "Wore ship; braced sharp up on the
  larboard tack, heading ENE (68°)", with ", the lateens on their masts" where they are left.

### 22.3 Pins moved (`docs/dev/TuningNotes.md`, her section)

- The line at "ready about" is pinned as said (`READY_ABOUT_SAID`). Before, the test read it from
  the engine's own constant, so a change of words passed unseen.
- `BEFORE_THE_WIND` pins where each end leaves her: the one row before the wind, braced up on no
  tack; every other row, "braced up on the larboard tack".
- No second, count or seed moved.
- Her evolutions guard counts 116 evolutions where it counted 115: package 136's
  `answer_private_signal` wants no hands and is enough on both files. No other count moved.

### 22.4 Run

- `--slow` on her module, `test_tack_reading.py`, `test_lateen_whole.py`, `test_anchor_words.py`
  and `test_lying_to_canvas.py`: 846 passed and 1 failed, the evolutions count (§22.3). Mended
  and rerun: passed.
- `--slow -k polacre` on `test_view_geometry.py`, `test_schooner_mast.py`, `test_range_audit.py`
  and `test_known_truths.py`: 124 passed.
- Ruff clean; no CR; no Python line over 100 characters.

**Next:** wait for the heave-to (2df623fa) to be named; then merge it, measure 7-722 again, run
both tiers whole and `every_hull`, and write the testing report last.

## 23. 2026-12-18: the heave-to merged (bdd22157); 7-722 pinned by the heave-to's own measure

### 23.1 The merge

- One merge commit of the heave-to at 04d4aac4, with the trunk at 1e587c36 in it. Pushed, run
  cancelled.
- Conflicts in two documents, conftest and two guards. Both sides kept.
  - In the notes, no line is lost and no heading doubled. A stray `=========` line there came from
    git's virtual base (there are two merge bases), not from either branch.
  - Conftest has her slow rows and the heave-to's, with the renamed row once.
  - The only lines lost are her two guards' old wording, rewritten into the heave-to's shape.
- `gen_ships`: 24 of 24 byte for byte. Her two files load under `-W error`, and
  `check_viewer_guns` is clean.

### 23.2 7-722, measured again and pinned

- **Her own road, 18 rows:** "Hove to" is said in her band, and she lies in truth 12's band for
  the quarter hour after (was ten minutes), never told.
  - In 9.5 to 10.9 kn she is said hove to 52 to 82 s sooner: 144 to 148 s on the trader, 136 to
    138 s on the polacre of war. Those 8 rows were out of their sixth.
  - In 8 kn: 134 and 128 s (old 141 and 151). From 12 kn, 38 to 40 s later: 797 to 1,058 s and
    641 to 868 s.
  - Every row is re-pinned to its measure, old beside new. Over the quarter hour, at most 1.36
    kn and 46.2° to 59.6° off.
- **Truth 12's road, 6 rows:** they passed as they were. They gain the heave-to's check: "Hove
  to" said once, in the band a quarter hour from the line, never told. The docstring's figures
  are re-measured, old beside new.
- **The heave-to's table on her files, new:** by night, close-hauled, abeam, on the quarter and
  dead aft, in 8, 12, 15 and 25 kn, both files: 32 of 32 in. Said 129 to 2,811 s from the
  order, at 0.40 to 1.40 kn and 51.3° to 57.4° off; over the quarter hour after, at most 1.55 kn
  and 45.9° to 62.2°. In the slow tier, 3.5 to 9.2 s a row on four workers.

### 23.3 Her files beside the twenty-two

`tests/test_heave_to_guard.py` holds her two files the way it holds the others, in 15 kn by day:
the trader "Hove to" at 860 s, the polacre of war at 693 s. Its docstrings say so, old beside new.
Her own row from 04:00 gives the same seconds.

### 23.4 Two guards in the heave-to's shape

- The lateens the heave-to reaches: forward of the yards laid to the mast, her fore lateen; abaft
  them, her mizen lateen; in her two files and no other.
- The sails that keep their side: the engine's new name, over her rows.

### 23.5 Run

- `--slow` on her 7-722 rows: 24 passed. The road rows: 32 passed.
- The guard's two rows of hers: passed.
- Her fast tier: 22 passed, with 93 slow rows left out.
- Ruff clean; no CR; no Python line over 100 characters.

**Next:** merge the trunk once more if it has moved. Then both tiers whole on that hash,
`every_hull`, the pinned long days beside the trunk's, and the testing report last.

## 24. 2026-12-18: the last act's merges (3a761e24); her 7-722 on the trunk with the heave-to in

### 24.1 The merges

- **The trunk at 1b2f4da6** (the heave-to on it at 1269fbd5; the lead's nudge 261), at 39ba6379.
  One merge base (04d4aac4), merged clean. Only the notes and the conftest lists were changed on
  both sides: no line of either is lost and no heading doubled.
- **The band words at 41361f99**, at 3a761e24. One merge base (7d516fe3), merged clean. The notes
  and the lying-to tests were changed on both sides: no line of either is lost.
- **No row of hers pinned the old words** "lie to in her band". Her rows read "out of her lie",
  the canvas line and the prefix "Could not heave to: ". None moved.
- The trunk changes no ship file, generator or rule of a ship's handling. It changes the agents,
  the chart's heights and their tests, and nothing it adds enumerates the ship files.
- Pushed at 3a761e24, with the run cancelled.

### 24.2 On the merged tree (3a761e24)

- `gen_ships`: 24 of 24 byte for byte. Her two files load under `-W error`, and
  `check_viewer_guns` is clean on both.
- Ruff clean; no CR. No Python line of hers is over 100 characters; the only longer lines are
  the trunk's own conftest rows.
- **`--slow`, 877 passed, none failed** (12 min 53 s on four workers, beside her slow tier):
  - her module, 115: her 7-722 rows are 6 on truth 12's road, 18 on her own road, and 32 on the
    heave-to's table;
  - `tests/test_lying_to_canvas.py`, 38, with the band words' four pins;
  - the heave-to's guard, 24, her two files among them: "Hove to" at 860 s and 693 s, as pinned;
  - `tests/test_anchor_words.py`, 44, and `tests/test_lateen_whole.py`, 656.
- **No pin of hers moved.**

### 24.3 Her tiers

On be983df1, which differs from 3a761e24 only by the trunk's work and the band words:
- **Her fast tier is whole:** 10,925 passed, 1 xfailed, none failed.
- **Her slow tier:** its first four chunks of six have passed (675 passed, 9 xfailed, none
  failed), and the fifth is running.
- `every_hull` and the base's fast tier (04d4aac4), for the comparison test by test, follow.

**Next:** her testing report, with the tiers' figures, and her name.

## 25. Her testing report (the owner's form: Plan-Package90 §8.0, the bilander's §13.1)

Her hash: **3a761e24** on `claude/pkg-90-polacre`: the trunk at 1b2f4da6, with the heave-to on it,
and the band words (41361f99) merged into her work (§24). Every figure below was measured at seed 7
on be983df1, the same work before those merges, unless a row says otherwise. On 3a761e24 her module,
the heave-to's tests and its guard pass with no pin moved. Her two files are the trader *San
Antonio* (`data/ships/polacre.yaml`, sixteen men) and the polacre of war *Angel de la Guarda*
(`data/ships/polacre-of-war.yaml`, seventy-one).

### 25.1 What a player meets today, and the order that serves

- **Tacking.** Under a fresh breeze (17 kn on the wind her people feel) she comes through by the
  head. `tack ship` shifts both lateens round their masts in stays, and the end says "Tacked".
  - From a fresh breeze, at "ready about" she is told: "The wind 20 knots, a fresh breeze: she
    may miss stays in it, and missing them she most often comes round by the stern." She then
    misses stays and comes round by the stern: "Missed stays and wore round".
  - At the fresh breeze's own edge the polacre of war may hang in stays about one tack in twenty;
    under it she stays, above it she is brought round by the stern (the lead's line, nudge 231).
  - *Amended with P-9 (nudge 264, §26):* the line's "one tack in twenty" is the tacks that leave
    her on the old tack. It is not the tacks that miss stays and come round by the stern. Both
    counts are of her forty-seed table, in gusts and shifts at the scenario's 0.3, taken at the
    tack reading's merge (11406063):
    - left on the old tack: 2 of 40 on the polacre of war in 17 kn, and 1 in 25; none on the
      trader;
    - round by the stern: 24, 35 and 38 of 40 on the trader in 17, 20 and 25 kn, and 14, 32 and
      18 on the polacre of war.
    - In a steady wind she stays every time in 16 kn, and comes round by the stern every time in
      17 and 20 kn.
  - The trader can end a tack fallen off, and the line says so: 79° off with two knots in 8 kn,
    82° with five knots in 20 kn. In 17 kn she ends 170° off: "she lies before the wind, the wind
    on her larboard quarter".
  - **The order that serves for speed:** `tack ship and leave the lateens`. In 15 kn it is done
    in 181 s on the trader where `tack ship` takes 476 s, and in 166 s against 369 s on the
    polacre of war. Her lateens are then left against their masts on the bad hand, and the line
    says "the lateens on their masts".
- **Wearing.** `wear ship` always serves. In 15 kn it takes 489 s on the trader and 492 s on the
  polacre of war, with both lateens shifted once the wind is aft. `wear ship and leave the
  lateens` takes the same seconds and leaves both lateens on the bad hand.
- **Heaving to: `heave to` alone serves**, from every road of her table (the four rules of
  nudges 232 to 234).
  - "Hove to" is said only once she lies in her band: under 1.5 kn and 45° to 65° off, a minute
    together.
  - Under a moderate breeze (11 kn) she is laid to with her main topsail to the mast: "Hove to on
    the starboard tack, main topsail to the mast, helm a-lee."
  - From a moderate breeze the one order close-reefs her main topsail, reefs her fore lateen and
    sets her main staysail first, and says so at once: "Hove to on the starboard tack, main
    topsail close reefed to the mast, foresail reefed, main staysail set, helm a-lee."
  - Her fore lateen's sheet is eased and her mizen lateen's hauled aft as she is laid to, and her
    watch works the mizen sheet while she lies.
  - **As she weighs**, given `heave to` 30 s after she is aweigh, the order sets her furled fore
    lateen and mizen itself, in turn behind the weighing. In 8, 15 and 25 kn both files lie to in
    her band for the quarter hour after, said hove to 737 to 1,984 s from the order. (The case
    nudge 224 ruled, in which she lay to without her fore lateen, is gone: rule 3 sets it.)
  - **With her watch alone**, by night in 10.9 kn: said hove to at 234 s on the trader and 139 s
    on the polacre of war, at 0.78 and 0.77 kn, in her band the quarter hour after. Under the old
    heave-to the trader there read 1.93 kn at 300 s and was said hove to at 399 s.
  - **With little or no sail**, the heave-to is refused in words that name the order that serves:
    "No sail is set on the main topsail to lay aback: 'set the main topsail' sets it."
  - **Carried, not mended:** an order to take sail in, given before `heave to` and still waiting
    behind her watch's trims, is not read by the heave-to (the engine's finds (a), (b), (e) and
    (g); the trader in 25 kn by night). Its later words are true; the line at the order is not.
    The order that serves: let the first order's work begin before `heave to` is given.
- **Her upper sails.** `take in` on her main topgallant and main topsail lowers them onto the yard
  below "en paquet" and clews them up there. In 12 kn both are in the gear 116 s from the order on
  the trader and 73 s on the polacre of war, where the merchant brig takes 264 s.
- **In a gale: `reduce sail` never touches a lateen**, though her fore lateen, 141 m², is her
  largest sail. In 35 kn on both files the first three orders reef her main topsail to one, two
  and three reefs (the first also hauls down her jib), and the fourth is refused. **The order that
  serves: `take in the fore lateen`.** It brails the sail up to its yard 135 to 170 s after the
  order, and she comes up and carries about two knots. The list is the vocabulary's and the
  engine's, not her file's.

### 25.2 The basics

**Her particulars against their sources** (truth 7-720, P1; `tests/test_polacre.py`):

| Clause | Figure | Band | Source |
|---|---|---|---|
| Length on deck, breadth | 25.08 m, 7.52 m | as filed | *Angel de la Guarda*'s row, Winfield et al. 2023 pp. 1083-1086 |
| Company and guns of 1818 (the polacre of war) | 71; two bronze 12-pounders and eight 8-pounders | exact | the same row |
| Company (the trader) | 16 | exact (JUDGEMENT within 12 to 20) | Pol-D decision 12 |
| Waterline | 24.9 m | exact (JUDGEMENT, ±0.3 m) | Pol-D §2.1; PP §3.2 |
| Draught | 3.42 m (the trader); 3.14 m (the polacre of war, 0.28 m higher) | exact | Chapman 1781's pinks (PP §3.2); the owner's P-6 |
| Displacement | 321.5 t (the trader); 279.4 t (the polacre of war) | 0.1 t of Chapman's block 0.52, depth to the rabbet 3.09 m, sea 1.03, keel 3%; the war load term by term | PP §3.3; P-6 |
| Yards, shares of her length | fore lateen yard 0.915, mizen lateen yard 0.466, main yard 0.482, main topsail yard 0.360, main topgallant yard 0.230, mizen topsail yard 0.240 | 5 mm | Forfait 1788, Table IV column 3 and Table 1 (PP §5.2) |
| Rakes | the fore 7.1° forward (18 lignes a pied), the main 4° aft, the mizen 6.3° aft (16 lignes) | exact | Forfait; the main's JUDGEMENT |
| The main | 4 1/5 breadths heel to truck, its heel 2.0 m under the water on the keel's drag | 1 cm | Forfait p. 133 |
| The bowsprit | 1.366 breadths whole (10.27 m), its heel against the fore mast | its outboard under the whole | Forfait |

**Her polar beside the merchant brig's** (plain sail, 15 kn; `polar_of`):

| Off the wind | 40° | 50° | 60° | 90° | 120° | 150° |
|---|---|---|---|---|---|---|
| The trader | 0.6 | 2.5 | 3.7 | 6.1 | 6.0 | 5.2 |
| The polacre of war | 0.7 | 2.5 | 3.8 | 6.2 | 6.1 | 5.3 |
| The merchant brig | 0.1 | 2.6 | 4.3 | 7.8 | 7.5 | 6.3 |

She is the slower from 50° off: her plain sail is 366 m² on 322 t, against the brig's 766 m² on
413 t. At 40° she makes the more way. P2, her point nearer the wind, waits on A8's tuning of the
lateen row, and is not pinned.

**Her tack, wear and heave-to at seed 7** (her settle: all hands, plain sail braced sharp up on
the starboard tack, 40 minutes from 04:00). Seconds from the order. *Amended with P-9 (nudge 264):*
the table is a steady wind's, with no gusts or shifts (her tests' settle,
`tests/test_known_truths.py`'s `make`):

| Part | The trader | The polacre of war |
|---|---|---|
| **`tack ship`, 15 kn:** "Ready about", helm a-lee | 1 | 1 |
| Mainsail haul | 41 | 42 |
| She hangs in stays; her head through the wind | — | 65; 87 |
| Draw jib | 96 | 97 |
| Her lateens shifted | the foresail 97 to 345, then the mizen 345 to 476 | both from 98: the mizen at 225, the foresail at 347 |
| "Tacked" | 476 | 369 |
| **`tack ship and leave the lateens`, 15 kn:** "Tacked" | 181 (mainsail haul 41, draw 96) | 166 (hangs at 65, through at 87) |
| **`tack ship`, 20 kn:** told at "ready about" | 1 | 1 |
| Main-topsail haul; let go and haul | 33; 93 | 33; 92 |
| Her lateens shifted | the foresail 154 to 426, the mizen 426 to 568 | both from 154: the mizen at 291, the foresail at 430 |
| "Missed stays and wore round" | 568, fallen off 82° with five knots | 430 |
| **`wear ship`, 15 kn:** up helm | 1 | 1 |
| Wind aft; head yards squared | 63 | 63 |
| Her lateens shifted | the foresail 63 to 309, the mizen 309 to 438 | both from 63: the mizen at 188, the foresail at 310 |
| "Wore ship" | 489 (489 with them left) | 492 (492 with them left) |
| **`heave to`, 15 kn:** the one order said | 1 | 1 |
| Her main topsail close-reefed | 78 to 388 | 78 to 390 |
| Her fore lateen reefed | 427 to 620 | 78 to 466, beside the topsail |
| Courses hauled up, main topsail aback, main staysail set, fore sheet eased, mizen sheet hauled aft | 620 | 466 |
| "Hove to" | 860 | 693 |

**The work particular to her:**
- **En paquet** (truth 7-723): above.
- **Her tack and wear with both lateens changed, and with them left** (truth 7-724): above, and
  pinned in seven winds on both files. Her odds in 15 and 17 kn are pinned on ten seeds, and her
  forty-seed table is in `docs/dev/TuningNotes.md`.
- **Hove to with her mizen set** (truth 7-722): her own road in nine winds, truth 12's road, and
  the heave-to's table, 32 of 32 in her band.
- **A pole mast lost** (truth 7-725): her main carried away takes every yard and sail on it.

**Her drawn hull beside the filed** (`freesail/ship/form.py`, through the generator):

| | Drawn displacement | Filed | Drawn depth at the greatest section | Filed draught | Cw | Cm to the rabbet |
|---|---|---|---|---|---|---|
| The trader | 322 t | 322 t | 3.39 m | 3.42 m | 0.804 (Chapman's 0.80) | 0.769 (0.77) |
| The polacre of war | 279 t | 279 t | 3.11 m | 3.14 m | 0.777 at her own line | 0.769 |

Every port's sill is on the drawn side within 2 cm.

**Taken as judgement** (each marked JUDGEMENT in `tools/ships/polacre.py`, 159 in all). The chief:
- **The hull:**
  - Chapman's pinks as her kind;
  - her waterline 24.9 m;
  - the exponents of her lines;
  - the floor's rise and the bilge;
  - 0.20 m of tumblehome;
  - her main breadth lifted at the ends;
  - the sheer and its step at the quarterdeck;
  - the beak, 4.2 m beyond the stem head;
  - a square stern, its transom and round-up;
  - her ports' places, sills and size;
  - her wale (the owner's P-8);
  - her GM the laden trader's;
  - her centre of lateral resistance, 1.0 m before the middle.
- **The rig:**
  - the main's rake;
  - the masts' heels;
  - the lateen yards' angle and their halves;
  - her fore lateen's clew led aft (the owner's P-5);
  - the mizen's outrigger;
  - brace limits by the merchant brig;
  - the bowsprit's steeve and heel;
  - every rope's size.
- **The war load (P-6):**
  - her hold as the merchant brig's share;
  - 2.0 kg a man a day;
  - carriages a quarter of their pieces;
  - no ballast beyond her stores and guns.
- **Her people:**
  - the trader's sixteen and their stations;
  - her names;
  - the trader's short 6-pounders.
- **Her helm:** a wheel; her rudder brought from the merchant brig's.

### 25.3 Pictures (the coordinating session's to take)

At 800 × 600 in the built-in pane and 960 × 720 for the sheets, on her hash:
- abeam to leeward, on the quarter, ahead and astern, furled and under plain sail;
- her own states:
  - from ahead, the fore's rake and her lateen;
  - hove to, her main topsail to the mast and her mizen hauled aft;
  - her main's upper sails lowered en paquet;
  - her lateens on the bad hand;
  - her wale (the owner's P-8);
- beside the merchant brig at one scale, and her hull alone beside the brig's, with her rung
  letters under it;
- heeled 10°, seen from windward.

### 25.4 Her open questions

1. **P2, her point nearer the wind:** waits on A8's tuning of the lateen row.
2. **The corsair's fit** (fourteen 4-pounders, 80 men; James vol. 3 p. 160): held in her module.
   It waits on N2's `corsair` role.
3. **Her GM light:** no light ship's GM of a pink is read; the laden trader's stands.
4. **Her plan:** no plan of a polacre was found, so her hull is by rule (P-0). The Biblioteca
   Virtual de Defensa is to be searched again.
5. **The bows** are the viewer's, after both ships join (the owner's V-g48).
6. **The heave-to's carried finds** (a), (b), (e) and (g): an order waiting behind work is not
   read by the heave-to. Mending it reaches every ship.
7. **`reduce sail` and the lateens:** no `shorten sail` touches a lateen.
8. **The 2 of 40 at 17 kn** on the polacre of war: accepted and recorded (nudge 231).
9. **Found for the tartane's builder:** her wale's note says 0.16 m, while her line is 0.26 m deep
   amidships (§21.1).

### 25.5 Her gate

On be983df1, chunk by chunk on four workers, `--dist loadgroup`:
- **Her fast tier:** 10,925 passed, 1 xfailed, none failed (01:49 to 03:10). The xfail is the
  trunk's own mark (`test_agents`, an empty reply at an urgent event).
- **Her slow tier** (`--slow -m slow`): 1,021 passed, 9 xfailed, none failed (03:10 to 05:31).
  The nine are the trunk's own marks (the frigate's bowline sweeps and lying a-try, truths 7b-100,
  11 and 18, and backing and filling); her work adds no mark.
- **`every_hull`** (`--slow -m every_hull`): 1,688 passed, none failed (05:31 to 05:42). Of them
  76 rows are the trader's and 70 the polacre of war's.
- **The pinned long days are the trunk's:** her work moves no `GATE_*` or `TRIAL_*` pin, and the
  trunk has not moved them since 04d4aac4. Her slow tier's 70 rows of gates, passages and trials
  passed: gate 5b's 753 lines, the schooner's passage's 791, the thick passage's 474, the merchant
  passage's 3,144 and the fake captain's beside it, each with its digest.
- **Beside the base (04d4aac4), test by test:** its fast tier, run the same way, 10,733 passed and
  1 xfailed (05:42 to 07:06).
  - Of the 10,710 tests both runs hold, **none changed its outcome**.
  - 24 are the base's alone and 216 hers alone, all passed. The 24 are the guards that name the
    committed files, held in her run under the names they took for her files (plan §10.4): the
    pole masts' 22 rows, the whole lateens' guard and the twenty-two files' guard, which reads
    twenty-four. The other 192 are her rows.
  - The trunk's two clock tests, `tests/test_replay.py`'s fingerprint and
    `tests/test_mcp_server.py`'s held call with its progress, passed in both, with the rest of
    their files (20 and 29 rows).
- **On 3a761e24** (§24.2): her module, the heave-to's tests and its guard, `--slow`, 877 passed.

### 25.6 Her name

**The polacre is 3a761e24** on `claude/pkg-90-polacre`: her two files, *San Antonio* and *Angel
de la Guarda*, and her rows, on the trunk at 1b2f4da6 with the heave-to in it and the band words
merged. Her 7-722 is measured on it (§24.2), and "in her band" is mended with her. Every tier
above is whole, with no failure. The commits after it on her branch touch this report alone.

## 26. 2026-12-18: P-9, her fore lateen's clew on her rail (`claude/pkg-90-polacre-clew`)

Cut from the trunk at fd628e0d, the hash that merged her (nudge 266). Built in her generator
alone, both files by it; every other committed file is byte for byte. Old beside new is in
`docs/dev/TuningNotes.md`, her section, "The owner's P-9".

### 26.1 The clew, by rule

- **On her rail at its place, as far aft as holds her sail's area** (`fore_clew_aft_m`). The
  target is the area P-5's clew gave the sail on her deck 7 m abaft the foot of the fore mast. It
  is found by halving between 7 m and the main mast, as the xebec's `clew_shares` is. JUDGEMENT
  on the rule.
- **Where it stands:** 7.57 m abaft (7.00), 2.15 m above the trader's water and 2.43 m above the
  polacre of war's (0.57 and 0.85). The sail is 141 m² as before, its centre 0.52 m higher and
  0.19 m further aft, and the clew is 3.74 m clear of the main mast.
- **Its design loads:** the fore mast's and the fore lateen yard's rise by 0.5 to 0.9 kN.
- **Not touched:** the mizen's clew on the taffrail, and the tartane.
- **S1:** the polacre of war's era note gives her own draught and waterline (3.14 m, 24.78 m).
- **M1:** a fast truth on her heel under plain sail abeam, by the engine's own balance. It reads:

  | Heel abeam, 15 / 25 kn | Old | New |
  |---|---|---|
  | Trader | 3.68° / 9.62° | 3.74° / 9.77° |
  | Polacre of war | 4.33° / 11.25° | 4.39° / 11.39° |

  With GM 1.60 the trader heels 2.48° and 6.51°, so the fast tier now fails a wrong GM.

### 26.2 What moved

- **Her polar:** at 40° off, 1.02 kn in 15 kn on the trader (0.63) and 1.03 on the polacre of
  war (0.65). Its closest point comes from 50° to 40°. From 50° off, no figure moves more than
  0.03 kn.
- **Her heave-to:** "Hove to" is said in her band on every road, as before.
  - Her own road: within 4 s of before in every wind.
  - The heave-to's table: within 3 s on 30 roads of 32. The trader close-hauled in 25 kn is 18 s
    sooner, and abeam in 8 kn 15 s later.
  - Her head swings at most 2.9° further from the wind over the quarter hour, now 61.8° at the
    most. Her way is at most 1.50 kn.
  - The guard's two records: every line the same, the polacre of war's "Hove to" at 695 s (693).
- **Her tack and wear:**
  - Her pinned tack seconds move 0 to 9 s.
  - The trader's fallen-off ends say 78° and 81° (79° and 82°).
  - Her wear is unchanged at 489 s and 492 s.
- **How often she misses stays** (forty seeds a wind, gusts and shifts at 0.3; trunk before P-9 /
  P-9):

  | | 17 kn | 20 kn | 25 kn |
  |---|---|---|---|
  | Trader, round by the stern | 23 / 22 | 35 / 36 | 38 / 37 |
  | Trader, left on the old tack | 0 / 0 | 0 / 0 | 0 / 1 |
  | Polacre of war, round by the stern | 14 / 16 | 32 / 31 | 17 / 17 |
  | Polacre of war, left on the old tack | 2 / 2 | 0 / 0 | 1 / 2 |

  - The trader is now left on the old tack once in forty in 25 kn, where before she never was.
  - Her pinned odds (15 and 17 kn, ten seeds) do not move.
  - In a steady wind nothing moved.
- **Pins moved, old beside new:** the polar's, the heave-to's (her own road's table, the
  docstrings of truth 12's road and of the heave-to's table), the guard's two records, and her
  tack table.
- **The report:** §25.1 now gives both counts with their wind, and §25.2 says its table is a
  steady wind's.

### 26.3 Run so far

- Her module, the heave-to's tests and guard, the lying-to and anchor words, the lateen guards,
  the viewer's geometry and the tack reading, `--slow`, on the files first written: 2,513 passed,
  3 failed (the polar's pins and the guard's two records, since moved).
- Her 7-722 and 7-724 rows and the guard on the moved pins: 119 passed.
- `gen_ships`: 24 of 24 byte for byte. Her two files load under `-W error`, and
  `check_viewer_guns` is clean. Ruff clean; no CR.

**Next:** her tiers, with the slow tier and `every_hull`; then the trunk merged, the report, and
her hash named.

## 27. 2026-12-18: P-9's gate under stage 1, and her hash

Nudge 270 (the owner's "Adopt stage 1"; `docs/gates/README.md`, "What gates a merge, a night and
a gate") came while her tiers ran. Her fast tier had run whole. Her whole slow tier, begun at
13:00, was stopped at 13:35 by its word, with nothing read from it. What rule 1 asks of a builder
is below.

### 27.1 Lint and format

`ruff check` and `ruff format --check` on her generator, her module and the heave-to guard:
clean. The hash's difference from the trunk holds no CR, and no line of the three is over 100
characters.

### 27.2 The tests added or changed, and her slow tests

On 9c43b6ea (P-9 before the trunk's merge), on four workers, `--dist loadgroup`:
- **Her fast tier whole** (11:26 to 13:00, six chunks): 10,998 passed, 1 xfailed, none failed.
  The xfail is the trunk's own mark (`test_agents`, decision 60).
- **Her module** (`tests/test_polacre.py`, `--slow`, 117 tests: 24 fast, 93 slow): all passed.
  Among them are the tests P-9 added or changed: the clew on her rail and its area, M1's heel
  abeam for each file, the polar's pins, the heave-to alone, truth 12's road, her 32 roads of the
  heave-to's table by night, and her tack table (truth 7-724's 28 rows, her odds and her wear).
- **The every-hull tests that take her in** (`--slow -m every_hull`, 222 of 1,688): all passed.
  - 144 are her own rows of tests run file by file: the trader's 74 and the polacre of war's 70.
    The heave-to guard's two records, printed again for P-9, are among them.
  - 78 run over every file at once, or by port or by case.
  - The other 1,466 are rows of other files alone, and were not run.
- **The slow tests that name her outside those:** the sails held by her masts
  (`tests/test_ship_gl.py`, both files): passed.
- **The slow tests that read every file without the every-hull mark**, found by reading the slow
  tests' code: truth 7-590 (the ranges audit's known list, her rows in it), the range audit's
  quick loader over every file, and truth 27 with the files' ratings (P-9 moves two of her
  ratings; truth 27 sails another ship's royals): 3 passed.
- In all, 344 passed and none failed.

On 71e2a387, the trunk merged: the same, with the heave-to guard's file whole (24 files). 366
passed, none failed.

### 27.3 The trunk merged

- The trunk at 1d6dd421 is merged at 71e2a387 with no conflict: nothing it changed since fd628e0d
  is a file of hers.
- Its code touches no figure of hers: the rules' fingerprint leaves out the heights' tiles
  (package 147), and the coast's truths are renumbered in `tests/conftest.py` and in their tests.
- On the merged tree:
  - `gen_ships` writes 24 of 24 byte for byte;
  - under `data/`, only her two files differ from the trunk;
  - both load under `-W error`, and `check_viewer_guns` is clean.

### 27.4 What the hash touches (rule 5)

- It touches her generator, her two files, her module and her two records in
  `tests/test_heave_to_guard.py`, printed again with the test's code unchanged. It also touches
  her section of `docs/dev/TuningNotes.md` and this report.
- As I read it, nothing of the shared core is touched: not time, the world's shared state, the
  physics, saves or replay, a fixture shared across files, `tests/conftest.py`, a marker, a
  workflow or a dependency.
- Her effects end at the tests that load her files, which are those of §27.2. The heave-to guard
  is a guard by its name: it holds each file's heave-to, and judges no test. The lead decides
  from the staged difference.

### 27.5 The push check

Run 50308157023 (`checks`: the fast tier on Linux, three shards) on 71e2a387 was started by the
merge's push at 13:46, let run and not cancelled. It waited on a full cloud until 15:01 and ended at
15:54.
- **Shard 0:** 3,619 passed and 22 skipped; the lint and the format check are clean. **Shard 2:**
  3,262 passed, 7 skipped and 1 xfailed.
- **Shard 1:** 4,079 passed, 8 skipped and 2 failed. The two are carried fault 139's, alone and in
  its words:
  - `tests/test_pictures.py::test_the_api_door_shows_the_model_the_chart_and_the_ships_view_and_the_stub_says_what_it_saw`:
    "the door did not get there in time", the model having been shown its chart and its ship's
    view;
  - `test_the_mcp_bridge_returns_the_chart_and_the_ships_view_as_images_that_are_not_blank`, after
    it: "No station is offered in this session", the watcher's station still held by the first.
- By the lead's ruling on fault 139 (nudge 267), a failure of these two tests alone, in these words,
  is said and not held against a hash that touches neither the pictures nor the painter. This hash
  touches neither: its files are listed in §27.4. The mend is not on the trunk yet: nothing has
  touched `tests/test_pictures.py` or `tests/test_painter.py` since 1d6dd421.
- The same two passed here: in her fast tier on 9c43b6ea (11.0 s and 1.2 s), and with their file on
  71e2a387 (20.7 s and 1.0 s). The cloud's jobs were not run again.

### 27.6 Her name

**P-9 is 71e2a387** on `claude/pkg-90-polacre-clew`: her fore lateen's clew on her rail by rule,
with S1 and M1, on the trunk at 1d6dd421.
- Every figure that moved is old beside new in her TuningNotes section and in §26.2; the merge
  moved none.
- Her slow tests are named with their outcomes in §27.2, and none failed.
- Her push check is green but for fault 139's two picture tests, said above and not held, by
  the lead's ruling.
- The commits after it touch this report alone.
