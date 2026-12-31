# Report: package 90, the xebec (her builder, 10 December 2026)

Her branch is `…/pkg-90-xebec`, cut from the trunk at 136f2923. Her design is
`docs/design/Design-Ship-Xebec.md` (Xeb-D). Her road is the plan's §8.0 and §8.3
(`docs/design/Plan-Package90.md`). Her comparator is the brig.

**22 December 2026: named, 11b9f969.** It is d10c969b with the words' last commit (3978faf4) and the trunk (7c9a19eb) last. She is named before her push check is done, by the lead's nudge 398. **Nothing of hers has changed since f1a6e813,**
where the lead's reader passed her (nudge 348); f1a6e813 itself doesn't merge, for six tests of the follow-up's (nudge 344). What to read since is in §53.6 and §53.7, every pin moved since 2484df4a in §53.1, her runs in §53.4, §53.5 and §53.7,
and what a gale is for her now in §15.3.

Figures are marked as in her design: **book** (a source's figure), **measured** (on *Liebre*'s
slide or Forfait's page image, in her measuring notes), **rule** (computed by a rule from
sourced figures), **JUDGEMENT**.

## 2026-12-10: where she stands

**In short.** Her module, `tools/ships/xebec.py`, writes two files: `data/ships/xebec.yaml`, the
King's xebec *Liebre* (113 men, her class's eighteen 8-pounders of 1759, sixteen sweeps), and
`data/ships/merchant-xebec.yaml`, the trader *Nuestra Señora del Carmen* (eighteen men, unarmed).
They are one hull in two roles, by the owner's answer of 2026-11-18. Her hull is *Liebre*'s plan at
her class's size, 33.32 by 8.34 m (X-4, X-5). Her ends are *Minorca*'s sections. Her masts stand
at Forfait's places (X-2b). Her three whole lateens are cut by `tools/ships/lateen.py` to
Forfait's sail. Nine gunports a side, a sweep port between each pair in words (X-6, X-7). Her
heave-to is refused in words. She steers by a wheel (JUDGEMENT).

**Her truths.** Of her nine, X1, X2, X4 and X8's rank hold and are written in
`tests/test_xebec.py`, 29 tests. X9's part that is hers also holds: her two files are the only
new ones. X3 (before the wind) fails narrowly and is held on A8. X5 (her sweeps) is held on A7.
X6 (the gale's small lateens) is held on A8. X7 (her labour) holds in part.

**Four questions for the lead (§8):**
1. The trader's wear is given up at the wear's 900 s, though she has come round.
2. Her mizen is eased for one second in the tack, not as she pays off.
3. `tests/test_view_geometry.py`, widened to me for her rows, or the viewer's.
4. One test's name in `tests/test_lateen_whole.py`, which `tests/conftest.py` lists.

**Five choices of mine for the lead to rule (§7).** The first two matter most:
- her masts placed from the middle of her eslora;
- her fore lateen coming out larger than her main.

**The tests** (§10). Her own 29 pass. The pins her files move pass (§9). The fast tier whole on
her hash and on the base are running; their test-by-test comparison follows under its own
heading.

## 1. The commits

| Commit | What |
|---|---|
| 2742ebb2 | Her module, her two files and her two people files (`data/people/xebec.yaml`, `data/people/merchant-xebec.yaml`); her row of `tests/test_profile.py`'s `MODULE_FILES` |
| 13ae678e | Her lateral plane's centre half a metre abaft the middle (§3.2); her `DESCRIPTIONS` rows and words (`freesail/world/ships.py`) and her `SIZE_RANK` rows (`freesail/world/captains.py`) |
| d04d60b7 | Her tests; her stern mended where the tree's rules read it (§7.3); her trader's class words; no later year in her served era note; the pins her files move, recorded in `docs/dev/TuningNotes.md` under her heading; `u-ships`' ceiling |

Every commit's §7.3 checks passed at its end:
- `python tools/gen_ships.py` into a scratch folder wrote 24 files, each the same as the committed
  file (`cmp`);
- both her files load with no warning at every fit;
- `tools/check_viewer_guns.py` on both is clean.

Every other committed file stays byte for byte. Her ship files were written only through the
generator.

## 2. The basics (the plan's §8.0 form)

### 2.1 Her particulars against their sources

| Clause | Her figure | Band | Source | Mark |
|---|---|---|---|---|
| Eslora | 33.32 m | 58 codos = 33.33 m, within 0.02 | Winfield et al. 2023, pp. 1141-1158 (*Cazador* class); the codo de ribera 0.574685 m, pp. 41-46 | book |
| Manga | 8.34 m | 14½ codos = 8.33 m, within 0.02 | the same | book |
| Straight keel | 28.17 m | 49 codos = 28.16 m | the same | book |
| Depth in hold | 3.53 m | — | the same | book |
| Waterline | 33.2 m | ±0.35 m | *Liebre*'s plan, line C (pages-liebre.md §4.2) | measured |
| Draught | 3.10 m | — | *Liebre*'s load line | measured |
| Deck at side amidships | 0.64 m above the water | — | *Liebre*'s line A | measured |
| Displacement | 360 t | 351 to 376 t | a block of 0.42 to 0.45, *Minorca*'s share of keel and plank | JUDGEMENT |
| GM | 1.0 m | — | Falconer's "great breadth" | JUDGEMENT |
| Masts, heel to head | fore 19.18, main 21.13, mizzen 11.12 m | each the table's ratio | Forfait 1788 Table IV, column 1 (the *Caméléon*, 118 by 30 pieds): 69, 76 and 40 pieds on her breadth | rule |
| Lateen yards | fore 30.50, main 33.88, mizzen 15.53 m | the same | the table: 108, 120 and 55 pieds on her length | rule |
| Places | fore +13.12, main -0.43, mizzen -13.98 m | each within 0.02 of her length (0.67 m) of *Liebre*'s drawn masts, 13.76, 0.02 and -14.33: off by 0.64, 0.45 and 0.35 | the table: ±48 pieds of 118 from the middle (the owner's X-2b), from her eslora's middle (§7.1) | rule |
| Rakes | fore 7.13° forward, main and mizzen 6.34° aft | — | the table: 18 and 16 lignes a pied | rule |
| Plain sail | 581.5 m² | ±5% | the table: 7,408 square pieds on 118 by 30, 2.093 of length times breadth | rule |
| Sail's centre | (-0.70, 12.71) m | reported, not tuned to | the table: (+0.36, 13.82) on her size | rule |
| Gunports | nine a side, x -8.88 to +9.89, 2.35 m apart; sills 1.52 to 1.98 m above the water | — | the owner's X-7; *Liebre*'s drawn run and sills | measured |
| Guns (default fit) | eighteen 8-pounders, fourteen pedreros | — | the owner's X-6 (*Cazador* class of 1759) | book |
| Company | 113 (75 seamen and boys, 38 soldiers); the trader 18 | — | James 1837 vol. II p. 365 (*África*); the owner's answer of 2026-11-18 | book; JUDGEMENT |
| Sweeps | sixteen, three men each | — | Xeb-D §6 | JUDGEMENT |
| Burthen | 370 tons | — | Xeb-D §14 | rule |

### 2.2 Her drawn depth and displacement beside the filed

- Her drawn body, `freesail/ship/form.py`, displaces **411 t** against the filed 360 t, **+14%**.
- She is drawn **2.93 m** deep at her greatest section (x 0.34) against the file's draught of
  3.10 m.
- Her ports' sides lie on the drawn half-breadth within a centimetre, at -0.01 to 0.00 m.

Old beside new, before her ends were drawn (during the build, never committed):
- 510 t, +42%;
- the ports 0.27 to 0.61 m inside the side.

The cause was twofold:
- her ends had no sections, so the form carried her midship section to her ends;
- the default main breadth sat a quarter of the rail's height up, so her tumblehome began too
  low.

*Minorca*'s six end sections, scaled to her depth and breadth (`sections_m`, stand-in), and her
main breadth's line (`breadth_line_m`, judged) mended both.

Her ends are *Minorca*'s, a British design, as the owner's X-4 has it. The +14% is the blend's
(JUDGEMENT: X-L2).

### 2.3 What was taken as judgement

1. Her displacement, 360 t, inside the block's band.
2. Her GM, 1.0 m.
3. Her ends' fineness, *Minorca*'s sections scaled to her own depth and breadth.
4. Her main breadth's line, 1.62 m above her datum amidships, rising with her deck.
5. Her masts' places from the middle of her eslora, not of her waterline (§7.1).
6. Her clews put 0.725 of the way to the next mast aft, so that her sail meets Forfait's.
7. Her small lateens, 0.6 of the large about the same throat (0.62 by area).
8. Her lateral plane's centre, -0.5 m (§3.2).
9. Her rudder: 3.0 m², 35°, 3.5° a second, a span of 3.0 m.
10. Her 8-pounder's weight, 24.5 cwt: Adye's 9-pounder of 7 ft 6 in, the nearest English gun.
11. Her pedreros, filed as the house's half-pounder swivels on the rail, x +11.5 to -11.0.
12. The privateer's four 4-pounders in ports 4 and 6.
13. One boat each: the King's a 25-ft launch, the trader a 16-ft yawl.
14. The trader's company of eighteen (the owner's answer, as picked).
15. Her wheel.
16. Her transom's round-up, 0.13 m, the brig's share of her transom; its sides upright (§7.3).
17. The codo band, 2 cm: the book's metres are rounded, and 58 codos are 33.332 m against its
    33.32.
18. Her beak's underside, from her cutwater at the water to its tip (`head_m`; package 135, the
    owner's V-g48, 2026-12-23). **It is no source's:** her slide draws the beak's upper edge and
    no lower one. The upper edge is `head_top_m` now, a stand-in as it was; the boomkin's middle
    line, `head_spar_m`, is judged by the slide's 5° and the spar's own length. All three are
    drawn only: nothing she sails or fights by reads them.

## 3. Her polar beside the brig's, her helm, and her tack, wear and heave-to

### 3.1 Her polar beside the brig's

**The file's polar** (`polar_of`, plain sail, 15 kn, knots):

| True wind angle | 40 | 50 | 60 | 70 | 80 | 90 | 100 | 110 | 120 | 130 | 140 | 150 | 160 | 170 | 180 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Xebec | 3.27 | 4.63 | 5.49 | 6.14 | 6.53 | 6.73 | 6.76 | 6.65 | 6.43 | 6.11 | 6.17 | 5.72 | 5.30 | 5.25 | 5.22 |
| Brig | 0.10 | 2.62 | 4.26 | 5.88 | 7.16 | 7.83 | 7.92 | 7.79 | 7.55 | 7.14 | 6.77 | 6.32 | 6.07 | 5.84 | 5.73 |

- Her closest angle with a knot of way is 40° against the brig's 50°.
- Her best is 6.76 kn at 100° against the brig's 7.92.
- Before the wind she makes 0.772 of her best against the brig's 0.723.
- The merchant xebec's polar is the King's to the knot, being the same hull and sail.

**Sailed** (the tests' helpers, seed 7, 15 kn, `call all hands`, `set plain sail`, `trim sails`;
1,800 s and then 1,200 s trimmed every 120; knots, the ship's head off the wind in brackets
where she did not hold the heading):

| True wind angle | 50 | 60 | 70 | 80 | 90 | 100 | 110 | 120 | 130 | 140 | 150 | 160 | 170 | 180 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Xebec | 4.62 | 5.58 | 6.35 | 6.77 | 7.00 | 7.06 | 6.98 | 6.78 | 6.46 | 6.19 | 5.74 | 5.31 | 5.26 | 5.24 (173.8) |
| Brig | 0.86 (39.8) | 0.83 (40.4) | 5.30 | 6.69 | 7.59 | 7.81 | 7.54 | 7.41 | 7.09 | 6.74 | 6.34 | 6.07 | 5.85 | 5.73 (177.8) |

- She heels 8.7° at 50° and 6.1° abeam; the brig heels 7.0° abeam.
- Her weather helm grows as she bears away, to 8° to 10° from 140° to 180°.
- Before the wind she yaws to 173.8° off.

**The pointing sweep** (the tests' `pointing_sweep`, two degrees a step from 80°, holding three
knots):

| | Her closest | Her best to windward |
|---|---|---|
| Xebec | 42.0° | 52.1° |
| Brig | 55.9° | 64.0° |

### 3.2 Her helm

Her lateral plane's centre, `clr_x_m`, is **-0.5 m**. The figure is tuned: the table of five is in
`docs/dev/TuningNotes.md` under her heading. At -0.5 m she carries:
- +1.95° of weather helm close-hauled;
- +5.25° abeam.

The cutter carries +2.18 and +5.74, and the tartane +2.29 and +1.82. Her first figure, 0.0 m,
gave +4.01 and +6.02.

### 3.3 Her tack, wear and heave-to at seed 7

Every run starts by the wind on the starboard tack, 292.5°, 15 kn (25 for `put her about`), all
hands called, plain sail set and trimmed. Ticks are seconds from the order.

**The King's `tack ship`, tacked at 442 s:**

| s | What |
|---|---|
| 1 | "Ready about. Helm's a-lee; haul aft the mizen sheet; the foresail and the mainsail and the mizen to be shifted in stays." All hands about ship. Her mizen's sheet hauled aft from 21.7° to 8.0° |
| 60 | 6.6° off the wind, 2.4 kn |
| 74 | Her head through the wind: the mizen eased to 85°, and drawn again full and by, 24.3°, at 75 (§8, question 2) |
| 76 | "Shift the mainsail and the foresail and the mizen: ease the parrels, cast off the runners, peak up the yards and pass the cars round." Three parties together |
| 120 | 18.9° off, all her way gone (0.01 kn) |
| 242 | The mizen shifted |
| 404 | The foresail shifted |
| 442 | The mainsail shifted: "Tacked; full and by on the larboard tack" |
| 591 | Steady on ENE, 68° |
| 660 | 5.9 kn, 68.3° off: her way back |

**The King's `wear ship`, worn at 457 s:**

| s | What |
|---|---|
| 1 | "Stand by to wear ship. Up helm; ease off the mizen sheet; the foresail and the mainsail and the mizen to be shifted with the wind aft." |
| 83 | Wind aft: the sheets shifted over; the three yards' shift begun together |
| 249 | The mizen shifted |
| 286 | "By the wind; she is worn when the mainsail and the foresail are shifted." |
| 360 | 39.5° off at 0.5 kn, her two great yards not drawing |
| 410 | The foresail shifted |
| 447 | The mainsail shifted |
| 457 | "Wore ship; full and by on the larboard tack" |
| 617 | Steady on ENE |

**The King's `put her about`, 25 kn, worn at 538 s.** "Put about: wearing, the wind 25 knots: a
lateen is not put in stays in a strong wind." The steps were:
- wind aft at 58 s;
- the mizen shifted at 257;
- by the wind at 293;
- the foresail shifted at 450;
- the mainsail at 497;
- worn at 538;
- steady at 624, at 8.9 kn.

**The trader's `tack ship`, tacked at 959 s.** Her eighteen shift her three yards one at a time,
the main first, as `LateenChange` orders them when its parties cannot serve every yard together:
- the mainsail from 75 to 445 s;
- the foresail from 445 to 779;
- the mizen from 779 to 959.

She was steady on ENE at 888 s and tacked at 959.

**The trader's `wear ship`: given up at 901 s.**
- Wind aft at 83 s.
- The mainsail shifted from 83 to 454 s.
- "By the wind" at 457.
- The foresail shifted from 454 to 786.
- The mizen begun at 786.
- Steady on ENE at 894.
- At 901 the wear's `wear_timeout_s` of 900 gave it up: "Could not wear: she would not come
  round." She had come round (§8, question 1).
- With her lateens left, `wear ship and leave the lateens` wears her in 270 s, and `tack ship
  and leave the lateens` tacks her in 346.

**The trader's `put her about`, 25 kn: given up at 901 s.**
- Wind aft at 58 s.
- By the wind at 364.
- Steady at 392.
- The mainsail shifted at 515.
- The foresail begun at 515.
- At 901: "Could not wear: she would not come round, nor pay off. 'Box her off' pays her head off
  and fills her."

**Her `heave to` is refused in words**, for each file: "Order not carried out ('heave to'): She
will not lie to under her lateens: there is no sail to bring her to."

## 4. Her particular work (the plan's §8.0 row)

- **Her tack and wear with the three changes** (§3.3):
  - In the King's file the three yards are changed together by three parties, done when the
    longest is: 442 s in the tack, 457 in the wear.
  - In the trader's they go in turn, main, fore, mizen. Her design reckoned the three in turn at
    695 s (Xeb-D §5). In her file the tack takes 959.
- **Her mizen eased as she pays off.**
  - What happens: the tack hauls her mizen aft at "helm's a-lee" (21.7° to 8.0°). It eases it
    right off as her head crosses the wind (85°, at 74 s). The tack's own final trim then draws
    it again one second later (24.3°, at 75 s).
  - Why: with no head yards to swing, the "let go and haul" phase ends at once and draws every
    sheet (`TackScript`, `freesail/evolutions/scripts.py` l. 2706, `_draw_on_new_tack`).
  - The result: her mizen is not eased as she pays off. She pays off all the same, 77° off at
    240 s, and comes out full and by. No line is said for the ease.
  - This is pinned as a state in her tests and asked in §8, question 2.
  - The wear says "ease off the mizen sheet" at "up helm", as the design has it.
- **`out sweeps` in a calm, and the men taken from the guns: held on A7.**
  - Her `sweeps:` section (sixteen, three men each; at each, a pull of 50 N and 60 W of power a man, halved after three
    hours)
    and each King's fit's `sweeps: 16` are filed.
  - Nothing reads them until A7 (stage 0's `SweepsSpec`).
- **The small lateens shifted in a gale: held on A8.** Measured today in 30 kn:
  - `set the storm canvas` is refused: "the fore small lateen is unbent; there is no sail on the
    yard. Bend one first", and the same for the main and the mizen.
  - `shift the mainsail for the small mainsail` is the square sail's road:
    - "Stand by to shift the mainsail! Aloft topmen; lay out, furl and unbend";
    - clewed up at 459 s;
    - unbent and lowered at 792;
    - the small mainsail swayed aloft at 1,065;
    - not yet set at 1,500.
  - A lateen's yard is lowered to deck to shift its sail, not laid out on. That is A8's.
- **Before the wind against the brig: X3, held on A8.** She loses less of her best before the wind
  than the brig, where the truth wants more:
  - sailed, 0.742 against 0.734;
  - on the file's polar, 0.772 against 0.723.

  The plan has her wait on A8 before her merge for this truth.

## 5. Her truths: written, and waiting

| | Truth | Today | Where |
|---|---|---|---|
| X1 | Her particulars hold their sources | holds | `test_truth_x1_her_particulars_hold_their_sources`, with her hull, profile, masts and lateens' tests |
| X2 | A point nearer the wind than the brig | holds: 40° against 50° on the polar, 42.0° against 55.9° sailed (13.9° nearer) | `test_truth_x2_her_polar_lies_nearer_the_wind_than_the_brigs` |
| X3 | Before the wind she loses more than the brig | fails narrowly (§4) | held on A8 |
| X4 | She tacks and wears, her yards changed; `put her about` wears her over 22 kn | holds for the King's file; for the trader's, the tack and both orders with the lateens left | `test_truth_x4_...` (six cases, bands of a sixth); the trader's wear a state (§8, 1) |
| X5 | Under her sweeps in a calm | no sweeps yet | held on A7 |
| X6 | In a gale she shifts to her small lateens | the shift's square words; `set the storm canvas` refused | held on A8 |
| X7 | Her labour: all hands called | in part: "All hands about ship." | not written |
| X8 | Made out as "a xebec", rank 2 | rank 2 by all six readings for each row | `test_truth_x8_...`; her distances held (§6) |
| X9 | Nothing else moves | her two files the only new ones; every other file byte for byte | the §7.3 checks; the fast tier (§10) |

## 6. Held, by the stop rule or a step not merged

- **A7:** `out sweeps`, X5.
- **A8:** the gale's small lateens, X6; before the wind, X3.
- **Package 123:** her regency's fit and row (N2 struck).
- **The lookout's words:** `freesail/world/lookout.py`'s `_RIG_WORDS` has no "xebec" (Xeb-D §10).
  No row of mine names that file. X8's distances, made out at 4 miles, wait on it.
- **A "lateens" group:** the standing book has no such family (`SAIL_FAMILIES`), the tartane's
  precedent.
- **`tests/test_view_geometry.py`:** about fifty cases on her two files, in twenty tests. That file
  is the viewer's, and no row of mine names it (§8, question 3).
- **`tests/conftest.py`:** one name in `EVERY_HULL_TESTS` (§8, question 4).

## 7. Choices of mine, for the lead to rule

### 7.1 Her masts from the middle of her eslora

Forfait's places are from the middle of the length that the table's ratios are on. Her ratios are on her
eslora, 33.32 m. *Liebre*'s slide puts the eslora's middle 0.45 m abaft her main's drawn stump, at
x -0.43. So her main stands at -0.43, and the fore and mizen 13.55 m before and abaft it.

The design put them at the middle of her waterline, C (-13.56, 0.00, +13.56). There its own check
against *Liebre*'s drawn masts, within 0.02 of her length, fails at the mizen: 0.023. From the
eslora's middle all three pass (§2.1).

### 7.2 Her fore lateen larger than her main

Cut by one rule (each yard slung a third from its car on its mast's raked line, peaked 45.5° so
that the fore's car stands over the beak's tip, the clews at one share), her split is 265, 255 and
62 m². The design gives 233, 288 and 60 by the squares of the yards.

The fore's forward rake and the beak lift and lengthen its sail. Forfait's yards make the fore's
0.9 of the main's. Her plain sail is Forfait's to the square metre either way.

The sail-words' "main" now reads "on the longest of her yards", not the largest sail. Reported,
not tuned.

### 7.3 Her stern, mended where the tree's rules read it

**Old** (2742ebb2): a transom wider at the taffrail, 3.00 m, than at its knuckle, 2.70 m. It was
my judgement, with no reading under it, and no round-up.

**New:**
- the sides upright, 3.00 m at both;
- a round-up of 0.13 m, the brig's share of her transom (JUDGEMENT, the *Concepción*'s road where
  her stern was not read);
- the stern's two keys marked (`knuckle_z_m` stand-in, `transom_hb_m` judged).

The viewer's rule wants a round-up filed, or the stern named with its reason, and no transom that
flares. The profiles' rule wants each stern key marked. The drawn hull's figures did not move.

### 7.4 Her yards' ids

`fore.lateen_yard`, `main.lateen_yard` and `mizzen.lateen_yard`, as the tartane's. The design
wrote `.yard`.

### 7.5 Her words

- **Her trader's class words:** "a Spanish merchant xebec, the same hull as the King's", on the
  coastguard tartane's pattern. Old: "a merchant xebec, the King's xebec's hull".
- **The King's era note:** "38 soldiers, as the *África*'s", without "James 1837 vol. II p. 365".
  An era note is served, and the ranges audit counts a work of 1837 named on a day before it
  (`x-words:ship-words`). The citation stays in her company's notes, which are not served.

## 8. Her open questions, for the lead

1. **The trader's wear, given up at 900 s.** Her eighteen shift her three yards one at a time, as
   `LateenChange` rules for a party too small to serve all three. The wear's `wear_timeout_s`
   (`data/evolutions/wear.yaml`, 900) gives up the wear while her mizen is still being shifted.
   It says "she would not come round" when she is steady on her new course. Neither file is in my
   row. Options:
   - (a) the wear's limit not counted while a lateen change it ordered is under way, as the tack
     has no such limit;
   - (b) its words told from her heading, not from the limit alone;
   - (c) her trader's company raised (in my row, but eighteen is the owner's answer);
   - (d) nothing: `wear ship and leave the lateens` serves her (270 s).

   **My pick: (a) with (b), the engine's.**
2. **Her mizen eased for a second.** A1b eases her aftermost lateen as her head crosses the wind.
   The tack's final trim at "let go and haul" draws it again a second later, since she has no head
   yards to swing. Options:
   - (a) `_draw_on_new_tack` leaves the eased aftermost lateen alone while `mizen_eased` holds, so
     that the paid-off branch draws it;
   - (b) nothing: she pays off and comes out full and by as it stands.

   **My pick: (a)**, the engine's, measured again on her file after it.
3. **`tests/test_view_geometry.py`.** Two precedents exist:
   - the tartane's (her report §9, then the lead's nudge 32, item 1);
   - the *Concepción*'s (the lead's nudge 97, ruling 1).

   Either the file is widened to me for her rows, or the viewer's track takes them. Her rows are
   needed in:
   - `RIGHTLY_WITHOUT` (she files no gallery and no light);
   - `NO_BOOM`;
   - the tables by file that each raise a `KeyError` for her (lines 2673, 2803, 6325, 6412, 6634,
     6804);
   - the lists of the files with a sheet across her (5294, 6582, 6669).

   Four want the viewer's own rule for her beak's boomkin and her stem-head post, which stands
   0.15 m over her rail at the stem's face:
   - the side's top (1197);
   - the bowsprit from the stem head (1403);
   - no side figure forward of the head rule (1620);
   - a level bowsprit rooted at the rail (6474).

   One wants her mizzen's foot sorted behind the near side: her deck at side rises about a metre
   from her middle to her mizzen (2449). One wants a jib boom she has not got (3562).
4. **A test's name.** `test_the_committed_files_with_a_whole_lateen_are_the_tartanes_and_no_other`
   (`tests/test_lateen_whole.py`) now holds her two files in its table. Its name is a node id in
   `tests/conftest.py`'s `EVERY_HULL_TESTS`, which no row of mine names, so I kept it. A rename
   moves both.

## 9. Each moved pin

Each is recorded old beside new in `docs/dev/TuningNotes.md`, "Package 90, the xebec's builder".
No figure of another ship moved.

**Test files** (`tests/`):
- `test_profile.py`: `MODULE_FILES`.
- `test_probes_90.py`: `FILLED`; `KEY_CARRIERS["sweeps"]` and `["dipping"]`.
- `test_schooner_mast.py`: the guard's count and name, twenty-four; the fore-and-afters' list.
- `test_diana.py`: the doubled-article guard's count, 24.
- `test_the_ship_herself.py`: the class words' count, 19.
- `test_profiles.py`: `SAME_HULL_BY_INTENT`, her pair.
- `test_yard_level.py`: `COMMITTED_YARD_LEVELS`, her two empty rows; the stand-apart count, 28.
- `test_lateen_whole.py`: `WHOLE_LATEENS_OF`, her two rows.

**Elsewhere:** `tools/range/audit-known.yaml`, `u-ships` 24.

## 10. The tests

- `tests/test_xebec.py`, 29 tests: all pass, in 24 s on two workers.
- The pins' files, run whole after the move, all pass:
  - `test_yard_level`, `test_the_ship_herself`, `test_schooner_mast`, `test_profiles`,
    `test_probes_90`, `test_lateen_whole`, `test_diana`, `test_profile` and `test_conftest_lists`;
  - `test_range_audit`.
- The ranges audit with `--known`: no finding the list lacks, no count over its ceiling.
- **The fast tier whole on her hash (d04d60b7)** and **on the base (136f2923)**: running, each
  with `--junitxml`. Their comparison, test by test, goes under its own dated heading when both
  are done. Then the slow tier.

## 11. The pictures

Left for the owner's live preview at her stopping point, as the brief has it. None is in the
repository.

## 2026-12-10, later: the lead's nudges 178 and 179, done where they are mine

**In short.**
- **Her main is her largest sail** (choice 2, as ruled; the owner's note of Part F, X-8, agreeing):
  233, 287 and 62 m², each within a twentieth of the design's split by the squares of the yards.
  Forfait's total and her yards' slinging and peak are as they were.
- **Her helm.** Her sail's centre moved 0.98 m aft, and her lateral plane's tuned centre follows it
  to -1.5 m. Her helm is as it was.
- **Her rows in `tests/test_view_geometry.py`** are written, each read by the test's own probe on
  her files.
- **The viewer's branch** is merged twice: its four rules at 7440f16b, its report at 5191ea4b.
- **Every case of the viewer's file passes on her files, and the file whole passes.**
- **Questions 1 and 2** wait on the engine's `…/pkg-90-tack-reading` reaching the trunk.
  **Question 4:** the name is kept.
- **For the gate:** X3, X5 and X6 as a player meets them today (§15). `out sweeps` is refused, but
  not in words that say so; those words are not my row's (§15.2).

### 12. The commits

| Commit | What |
|---|---|
| 815f9dd0 | Her split by the squares of the yards; her lateral plane at -1.5 m; her tests' figures |
| 46c79a88 | Her rows in the viewer's geometry tests; `NO_HEAD_SAIL`; the tuning notes |
| f139fced | The merge of the viewer's four rules (`…/pkg-90-viewer-xebec` at 7440f16b) |
| ca7a44fa | The merge of the viewer's report (5191ea4b) |
| ac5f9c5b | Her boomkin's rows, `LEVEL_ROOT_M` and `BOWSPRIT_DRAWN` (nudge 179) |

Each was pushed as it was made. No trailer on any.

**A slip of mine, against the brief's rule on names:** the two merge messages, f139fced and
ca7a44fa, give the viewer's branch its full name, whose prefix is a maker's name. They are pushed,
and mending them would need a force-push, so they stay. Every later message and file writes a
branch as `…/pkg-90-…`.

### 13. Her main her largest sail (choice 2)

**How it is cut** (`tools/ships/xebec.py`, `by_the_yards` and `clew_shares`):
- The mizen's clew stays at the platform's end, its sheet's lead.
- What its cut leaves of Forfait's 581.5 m² is shared between the fore and the main as the squares
  of their yards (30.50 and 33.88 m: Forfait's fore 0.9 of the main).
- Each of their clews is then put, by halving, where its sail has its share.
- **Marked:** JUDGEMENT on the rule and on the clew as the corner that moves. Forfait gives the
  total and no corner (Pg §7).
- **Checked in words** (`check_rig`): each sail within a twentieth of the design's split, and the
  main the largest.

| | Fore | Main | Mizen | Total |
|---|---|---|---|---|
| The design, by the squares of the yards (rule) | 233.2 | 287.9 | 60.5 | 581.5 |
| **New** (cut) | **232.7** (-0.2%) | **287.3** (-0.2%) | **61.5** (+1.7%) | 581.5 |
| Old, one share 0.725 (cut) | 265 | 255 | 62 | 581.5 |
| The small lateens, 0.62 of each (new; old 163, 157, 38) | 143 | 177 | 38 | |

- **The clews.** Old: both at 0.725 of the way aft to the next mast. New: the fore's at 0.529 of the
  way to the main (x +5.95), the main's at 0.932 of the way to the mizen (x -13.07).
  - The main's foot now runs aft past the mizen's tack (x -11.40), as a lateen rig's sails overlap
    in profile.
- **Her plain sail's centre:** (-0.70, 12.71) old, **(-1.68, 12.89)** new. Forfait's (+0.36,
  13.82) is reported, not tuned to.
- **The words.** The main's sail words read "her largest sail, on the longest of her yards"; they
  have read "on the longest of her yards" since 2742ebb2. My §7.2's "now reads" meant that its
  name no longer named the largest sail. It does again.
- **The owner's plate** (Macfie's Algerian xebec, Part F) is a check for the eye only. Its fore yard
  is about 0.89 of its main's, as Forfait's 0.9. No figure of hers is taken from it. Her design's
  mizen stands.

### 14. What moved with it

**Her helm** (docs/dev/TuningNotes.md, her heading, the table again on the new cut). Her lateral
plane's centre is **-1.5 m** (old -0.5): +1.90° of weather helm close-hauled and +5.30° abeam,
against her first cut's +1.95 and +5.25 at -0.5. At -0.5 on the new cut she carried +5.59 and
+6.87. Her drawn lateral plane's centroid is +0.23 m. The figure is tuned (rule: the house's
way), as before.

**Her polar** (15 kn, seed 7):

| | Old | New |
|---|---|---|
| `polar_of`: closest with a knot of way | 40° | 40° |
| `polar_of`: best | 6.76 kn at 100° | 6.78 kn at 100° |
| `polar_of`: at 180° over her best | 5.22, 0.772 | 5.23, **0.771** (the brig 0.723) |
| Sailed: closest, best to windward (pointing sweep) | 42.0°, 52.1° | 42.0°, 52.0° (the brig 55.9°, 64.0°) |
| Sailed: best | 7.06 kn at 100° | 7.07 kn at 100° |
| Sailed: "180°" over her best | 5.24 at **173.8°** held, 0.742 | 4.68 at **178.8°** held, **0.662** (the brig 0.734 at 177.8°) |
| Sailed: at 170° | 5.26 | 5.26 |

The sailed "180°" row moved mostly because she settled nearer dead before the wind. At 170° the
two cuts are the same.

**Her tack, wear and put-about** (seed 7, by the wind on the starboard tack; in 15 kn unless
said):

| | Old | New |
|---|---|---|
| The King's tack | 442 s | **450** |
| The King's wear | 457 | **576** |
| The King's put-about in 25 kn | 538 | **569** |
| The trader's tack | 959 | **966** |
| The trader's wear, her lateens changed | given up at 901 | given up at 901 |
| The trader, `wear ship and leave the lateens` | 270 | **290** |
| The trader, `tack ship and leave the lateens` | 346 | **334** |

- **The King's tack:**
  - the shift began at 84 s;
  - the mizen was shifted at 250, the fore at 412 and the main at 450;
  - steady at 554 (old 591).
  - It is called at 450 in new words. Old: "Tacked; full and by on the larboard tack, heading E by
    N (77°)". New: "Tacked; through the wind on the larboard tack, heading E by N (82°), but she
    has fallen off: she lies 82° off the wind with no way on her."
- **The King's wear:**
  - wind aft at 87 s;
  - the mizen shifted at 253; by the wind at 302;
  - the fore shifted at 415 and the main at 451;
  - worn at **576**, steady at 624.
  - Old: the main shifted at 447 and worn at 457. With the larger main she comes up nearer the wind
    as the yards are shifted and pays off to within 5° of full and by the slower. The wear's
    `steady_deg` is 5.
- **The trader's wear:** the mizen begun at 790 (old 786), steady on ENE at 897, given up at 901,
  "she would not come round", as before (question 1).
- **Her mizen in the tack:** as before. Hauled aft to 8.0° at "helm's a-lee", eased to 85° as her
  head crosses the wind, drawn to 24.3° one second later (question 2).
- **Her tests:** her own 29 hold the new figures in their bands of a sixth; each is written old
  beside new in its docstring.

### 15. For the gate: X3, X5 and X6 as a player meets them today (the lead's lateen rule)

Rewritten on 2026-12-21, measured on 81469f95 (the words' follow-up and the trunk in). Before, it
described her as filed on 10 December: `out sweeps` not understood, the gale's reduction finding
nothing on her, and `take in the mainsail` the one order that served.

#### 15.1 X3, before the wind

- **What a player meets.** Before the wind in 15 knots she runs at 4.7 knots dead before it and
  5.3 with the wind 10° on her quarter. Her best is 7.07, the wind 100° off. The brig makes 5.7
  dead before it. A course 10° off dead before it gains her half a knot. No order is refused her.
- **The polar the chart and a captain read flatters her** before the wind beside what she sails:
  0.771 against 0.662 of her best. The brig's: 0.723 read, 0.734 sailed.
- **Held on A8,** since she sails the truth today only by where she settles.

#### 15.2 X5, her sweeps

- **What a player meets.** `out sweeps`, `man the sweeps`, `get out the sweeps` and `sweep her` are
  refused in the world's voice, since the follow-up: "Her sixteen sweeps, three men to each, are kept
  lashed inboard this cruise; in a calm she lies at her drift till a wind comes." The trader: "She
  carries no sweeps."
- **Held on A7,** booked for after the gate (the owner's X-10).

#### 15.3 X6, a gale

**Written again on 2026-12-22, with the engine's follow-up in (96785262). Every line has her head off the
wind and her way beside it, both files, seed 7.** What was so before it is in §47 to §50: her last lateen was
her mizen, and under it she lay going astern for as long as she was left.

- **Following `reduce sail` to its end leaves her sailing.** It takes in her main, then her mizen, and leaves her
  fore, the sail she bears away under. She goes astern at no step, in 20, 35 or 45 knots:

  | | 20 kn | 35 kn | 45 kn, the King's |
  |---|---|---|---|
  | Main in | 75° off, 5 knots | 83° off, 7.4 | 95° off, 7.4 |
  | Mizen in too | 96° off, 4.2 | 106 to 110° off, 7.1 | 134° off, 8.8 |
  | An hour on, no order | 105 to 109° off, 4.2 | 110 to 115° off, 7.2 | not sailed |

- **The next `reduce sail` is refused, and every order it names serves:**
  - `scud`, named in 35 knots and over: 165° off, 7.3 knots in 35 and 9.0 in 45;
  - `shift the mainsail for the small mainsail`: 13 minutes in 20 knots, 17 in 35;
  - `take in the fore lateen`: bare poles, 101° off, 1.7 knots in 20 and 3.0 in 35. Ahead.
- **She is not led to windward.** Under her fore alone she lies about 100 to 115° off in a steady wind, and in gusts
  she yaws between 65° and 178° (the engine's measure). She holds no ground, and can't be put about by tacking.
- **`heave to` is refused, as before,** naming `scud`.
- **Her small lateens take about an hour to get in 35 knots,** 45 minutes in 20, and she sails throughout. The words lead there:
  each `set the storm canvas` names the next shift. 17 minutes for her main, 21 for her fore, 16 for her mizen, and
  two to three to set. Under all three she lies 110° off at 6.9 knots, and `scud` then runs her at 165° and 8.7.
- **While a sheet is being trimmed, `reduce sail` is accepted now,** and it is her main that comes in: 408 s after
  the order in the King's, 323 in the trader, in 30 knots and in 40. She heels 29° when it's given in 30 and 15° after; 44° and
  25° in 40. `belay that` first is no longer needed.
- **Under her three lateens with no order given:** 9.3 knots heeled 27.5° in 30 knots, 9.4 heeled
  39.8° in 40, and no strain called.

**A rules-based captain through the gale day** (truth 7-778's scenario, 24 hours). Seed 7, both files, before and after:

| | Going astern, before | Now |
|---|---|---|
| The King's | 17.6 hours, the longest spell 13.5 | 45 seconds before she took the ground |
| The trader | 18 hours, the last of them aground; the longest 5.2 | 50 minutes, all in her first hour (below) |

- **She now sails, and is refused `heave to`, so he may sail her ashore. This is the finding I would read first.** The King's on
  five seeds:

  | Seed | Her day |
  |---|---|
  | 1 | Ahead all day at 7 to 10 knots, never in trouble |
  | 2 | Her fore lateen split at 3.6 h. He later sets her main and mizen, and `reduce sail` takes the main in: under her mizen alone she goes astern for the last 14.6 hours |
  | 3 | Aground at 11.4 h, at seven and a half knots, going in for Carrick Road |
  | 4 | Aground at 12.5 h, at ten knots, a mile from the Bizzies when he tries to tack, and misses stays each time |
  | 7 | Aground at 18.8 h, at nine knots, off the Bizzies in the same way |

  - **Why:** he can't heave her to, so he keeps his course under one lateen, 70 to 100° off and making leeway. With the land under
    her lee he tacks, and she can't be tacked under that sail. He doesn't scud, bend her small lateens, or stand off.
  - **The other rigs that day,** seed 7, on this tree: the brig, the lugger, the polacre and the tartane each lie to, and none takes the ground.
  - **It's the captain's rules, not her words.** Each refusal of `heave to` names what serves from there: `scud`, or on seed 2 `take in the
    mizzen lateen` and then `scud`. His rules don't act on what a refusal names. They want one for a ship that can't lie to, which is not on
    my row.
  - **A player can save her** (the lead's reader, nudge 348). `scud` or `wear ship`, given when the game speaks, kept her clear on all three days she grounded:
    `wear ship` each time it was tried, on seed 7 as late as 230 s before she struck; `scud` too, but for one at 12.1 h on seed 4, which cleared that shore and, left alone, took the ground
    near Plymouth 3.2 hours later. **`put her about` does not serve there:** near the land it chooses the tack, which she can't make under her fore lateen alone, and says that wearing
    "would lose the ground". It is the trunk's rule, and the reader's S1.
  - Before the follow-up she drove astern instead, 7 to 18 hours of each day, and none of the five ended ashore (the reader). The trader took the ground on seed 7 then.
- **The trader's first hour is the same before and after.** From `set plain sail` her eighteen set her fore, then her mizen, then
  her main; she comes up to 61° with her sheets still eased, loses her way, and lies astern at a knot for 50 minutes, nothing said.
  **`trim sails` brings her out:** 96° off and 7.7 knots in five minutes. `full and by`, `scud`, `wear ship`, `bear up` and a course to steer do not. The captain doesn't give it.

- **At 40° of heel** (§21): her lee ports are shut from 27.5° or before and her weather guns fire
  high; her work is slowed as at 25°; "On her beam ends" is said, and wakes the captain. No water
  comes in by the heel, and nothing capsizes her.

#### 15.4 Missed stays, as a player meets them

- **Tacked from far off the wind she misses stays.** In 15 knots, from about 107° off: 15 times of 16
  in the coordinating session's runs, and 12 of 12 in mine (both files, seeds 1 to 6), left lying on
  the old tack. From 56° to 72° never in the session's 48. In 30 knots with gusts the lead's
  reader saw her miss once from 66°.
- **And far off the wind is where the game leaves her:** `full and by` and `trim for close hauled` lay
  her about 98° off (the owner's X-9). **What serves, from 107° off:** `wear ship`, which brought her
  round 12 times of 12, 67° off and 6 knots ahead on the new tack; or steer her up to six points
  and trim, then `tack ship`, 12 of 12.
- Mended by X-9, the engine's next hash, which gives her figures again.
- **Her wear goes astern in the middle** (the engine's finding on the trader, and so before the follow-up). The trader for 153 s
  in 12 knots, 201 in 15 and 267 in 20, to 1.5 knots at most; the King's for 73 s in 15 and 121 in 20, none in 12. She wears
  every time. With her lateens left on the bad hand the trader's takes 290 s for 970. Its cure is X-9's or later.

#### 15.5 Coming to an anchor

- **On 81469f95, as named, she was told her canvas was in when none was.** "Let go the topsail sheets;
  clew up; haul down the jib", and she has neither. All three lateens stayed set through the let-go,
  the veering and "Brought up", to the furl's end some 20 minutes on.
- **Mended on this branch** (a51b4d6a, carried fault 181; §48): "Brail up the foresail and the mainsail.
  Helm down for SW.", and they are; her mizen brings her head to the wind and is brailed when the
  cable is veered. The tartanes and the polacres the same, in their own sails' names.
- **In 30 knots her anchor still comes home, as every ship's does: carried fault 182,** the way she
  brings up and the cable, not her sails, and package 134's to cure. In Groix road, in 50 minutes, before
  the mend and after:

  | | 12 kn | 20 kn | 30 kn |
  |---|---|---|---|
  | The King's | 2 m, 9 m | 296 m, 36 m | 138 m, 596 m |
  | The trader | 1 m, 8 m | 12 m, 31 m | 329 m, 746 m |
  | The frigate, every sail in | 12 m | 54 m | 1,665 m |

- **What a player can do about it, in 30 knots** (Groix road, 14 to 16 fathoms; how far the best bower lies
  from where it was let go, two hours on). **Since the mend of carried fault 185 the advice she is given serves,**
  taken as it is given:

  | The orders | King's | Trader |
  |---|---|---|
  | `come to an anchor`, and nothing more | 595 m | 740 m |
  | **`come to an anchor and veer to 150 fathoms`** | **107 m** | **142 m** |
  | the same, 230 fathoms | 115 m | 178 m |
  | **When told she drags: `let go the small bower`** | **185 m** | 251 m |
  | **When told she drags: `veer cable`** | 215 m | **197 m** |
  | When told she drags: `back the anchor` | 288 m | 252 m |

  - **Best is still to ask for the cable at the start.** She carries 240 fathoms on her best bower. More than
    150 gains nothing.
  - **Told "The best bower is dragging: veer more cable; let go the small bower, or back her with the stream",** any
    one of the three is begun within a second, and is done while she goes on coming to her anchor. Her sails end
    furled.
  - On 81469f95, as named, each was accepted, waited some 15 minutes behind the coming-to while she drove, and was
    dropped; `belay that` had to come first. It is not wanted now.
  - **For the brig and the cutter, the order that serves is `let go the small bower`:** 371 and 348 m. With `veer cable`
    alone they still come home about 2.0 and 2.8 km (2.3 and 3.3 left alone). That is carried fault 182's, after
    the gate.
  - **A better road was not found.** Let go from rest under bare poles in 30 knots from the south-west, at
    the anchorages of eight other ports: Plymouth 69 m, Le Palais 91 and 96, Falmouth 94 and 93, Torbay 100 and
    111, Lorient 116, Vigo 196 and 234, Brest 211 and 233, and Cadiz, on ooze in three fathoms, 3,200 m and
    still driving. **Groix let go the same way: 89 and 121 m.** So that road's ground is as good as most, and
    what drives her far there is how she is brought up, not where.

### 16. Her rows in the viewer's tests, done (question 3)

Each figure was read by the test's own probe on her files (`tests/test_view_geometry.py`; old
beside new in docs/dev/TuningNotes.md):

| Row | Hers | Old |
|---|---|---|
| `XEBEC`, `MERCHANT_XEBEC`, `XEBECS` | her two paths | none |
| `RIGHTLY_WITHOUT`, gallery and light | `UNGALLERIED_XEBECS`, with its reason: *Liebre*'s raked stern drawn with no gallery; no stern light read on a profile (JUDGEMENT) | not there: `AssertionError: gallery`, `KeyError` |
| `TIERS_IN_THE_SIDE` | `{"upper"}` each | `KeyError` |
| `CHORD_OFF_THE_SIDE_M` | 0.109 each: her port band's fore end, x 10.20 | `KeyError` |
| `NO_BOOM` | her two | not there |
| `LINES_ON_THE_RAIL` | her three lateens' one sheet each, both tacks | `KeyError` |
| `STEM_TACKED` | empty each | `KeyError` |
| `NO_HEAD_SAIL` (new) | her two | none |
| `LEVEL_ROOT_M` | (2.09, 3.70, 2.09) each, its reason in words (nudge 179) | `KeyError`, and the jib boom's test |
| `BOWSPRIT_DRAWN` | (0.069, 0.0) each | `KeyError` |

- **`NO_HEAD_SAIL`** names her two files: no head sail, no stay to the stem, so no weather sheet
  comes across her. Three tests read it. Each still fails for a file that forgets a head sail, a
  stay or a sheet across her and is not in it, and for one of hers that gains one:
  - the head sails' sheets: `assert heads` → `assert bool(heads) == (path not in NO_HEAD_SAIL)`;
  - the stay to the stem: `assert stays` → the same form;
  - the sheet across her, with and without her profile: `assert got["across"]` → the same form.
- **The viewer's four rules, merged.** Her twelve cases in six tests pass with her two rows above.
- **On her files:** 112 cases, all pass. **The file whole:** 1,587, all pass, on 46c79a88 with
  the rules merged; her affected cases again on ac5f9c5b, 213, all pass.
- **Her `head_m`** (owed by nudge 179):
  - In her file it is her beak's upper edge, rising 6° from 1.50 m at the stem's face to 2.09 at
    its tip.
  - That is not the schema's meaning: the knee of the head's fore edge, from where it leaves the
    stem to its top, which the viewer closes with a level top back to the stem.
  - No key the schema has says a rising top (`form.head`'s words are none, knee, scroll, billet and
    figure), so none is used and none added.
  - Her bow drawn as her sheet has it is fault 86, package 135's.

### 17. The other rulings

- **Choices 1, 3, 4 and 5 stand.** Nothing moved.
- **Question 4:** the test's name is kept; the polacre's rename is followed by whichever joins
  second.
- **Questions 1 and 2:** the engine's hash `…/pkg-90-tack-reading`, merged into my branch
  when it is on the trunk. Then her tack, wear and mizen are measured again, and her tests' states
  are moved, each recorded.

### 18. The tests now

- **Her own 29:** pass.
- **The pins' files** (§9's list and `test_range_audit`): 1,199 pass on the new cut.
- **The ranges audit `--known --check ux`:** no finding the list lacks, no count over its ceiling.
- **`tests/test_view_geometry.py`:** whole, 1,587 pass.
- **§7.3's checks:**
  - the generator into scratch;
  - the 24 files compared, 0 differ;
  - her two the only ones moved;
  - `check_viewer_guns` clean;
  - her load case at every fit;
  - ruff clean; no CR.
- **The fast tier.**
  - My run on d04d60b7 was stopped once this nudge made that tree old.
  - The base on 136f2923 runs (12% at 70 minutes, the container's four cores shared with these
    measures).
  - **Her final tree** is the one with the engine's hash merged: both tiers whole run there, each
    with `--junitxml`, compared test by test, the comparison under its own dated heading.
  - If the trunk I merge for the engine's hash brings other work, my base should be that trunk's
    tier. I would take the lead's junit of it rather than run it again here, if the lead has one.

I wait for the lead's message, and for the engine's hash on the trunk.

## 2026-12-10, late: a fault for the engine's Q1 hash, and her gale day as filed

The lead's nudge 180 is read. Her gate waits on the engine's two hashes. Meanwhile I measured a
rules-based captain in her through one gale day as filed, so that the line nudge 180 asks for will
have its old beside its new. That run showed a fault on the engine's side, which bears on Q1's
hash while it is being built. I write it now for that reason; nothing of mine is committed but
this entry.

### 19. A fault: a manoeuvre given up leaves a whole lateen in its gear, unsaid

- **Her gale day (§20), at minute 1,382:** `wear ship`. "Shift the mainsail and the foresail and
  the mizen: … peak up the yards and pass the cars round." The mizen is shifted at 1,389 and the
  foresail at 1,395.
  - At 1,396 min 55 s the wear's `wear_timeout_s` of 900 gives it up: "Could not wear: she would
    not come round."
  - In the same second: "Could not trim the mainsail sheet: The mainsail is in the gear; there is
    no sail to trim."
  - No line says her main was left in its gear, and nothing sets it again. She ends the day under
    the fore and the mizen, her main `IN_THE_GEAR`.
- **Her trader, the same.** Her test's wear
  (`test_the_traders_wear_with_her_lateens_changed_is_given_up_at_the_wears_900_s`) is given up at
  901 s, the mizen's change begun at 790. The mizen is `IN_THE_GEAR` at 905, 1,200 and 2,100 s,
  and no line names it.
- **The cause, as I read it.** `Runner._fail` (`freesail/evolutions/runner.py`) removes a failed
  manoeuvre and says its fail line. It does not call the script's `belayed()` or `handed_on()`, as
  a belay's road does (the same file, about l. 873–879). So a whole lateen whose change was begun
  is not finished, not handed on as a shift by itself, and not said. Nudge 46's rule, that no sail
  is left in its gear without a line that names it (`changes_left_words`), holds for a belay only.
- **Elsewhere, read, not measured.** Two scripts that carry a `lateen_change` can be given up by a
  clock while it is in hand:
  - the wear (`wear_timeout_s`, 900);
  - the box-haul and the box off (`box_timeout_s`, 900).

  The tack, as I read it, waits for its change before it ends.
- **Q1 (a)** stops the wear's limit counting while the change it ordered is in hand. That mends
  the two cases above, but not the road: any manoeuvre given up with a change begun still leaves
  the yard where it lies.
- **Not mine to mend:** `runner.py` is not on my row. **For the lead:** will the engine's
  `…/pkg-90-tack-reading` mend it at the fail's road, with a test at that level? The road's mend
  would finish or hand on the begun yards and name them, as a belay does. A wear given up with a
  change in hand would serve as the test.

### 20. A rules-based captain in her through one gale day, as filed

This is before the engine's `shorten sail` for whole lateens. The scenario is truth 7-778's
(`tests/test_mends_126.py`, `_gale`): seed 7, bound for Falmouth, the wind westerly, 20 knots
rising to 35 from 04:30 to 05:30 and held. The captain's rules act alone for 24 hours, read each
minute.

- **Her sail.** Plain sail all day. `shorten sail` is called 10 times, by the captain's rules and
  by the standing order "shorten sail for weather". Each is refused: "there is nothing in this ship
  it applies to."
- **Her heave-to.** Three times the captain's state is "hove to for weather" (at minutes 89, 341
  and 824). `heave to` is refused five times, and once begun and failed, each in her words: "She
  will not lie to under her lateens …". The storm canvas order's storm staysails and topgallant
  masts are each refused: she has none.
- **Her heel.**
  - The game cries "On her beam ends" 32 times, at 40° to 44°. The most in any hour is 49.0°.
  - She is not capsized; she sails on.
  - Strain is called 68 times.
- **Her speed.** Each hour's median is 8 to 13 knots, except two hours taken aback (3.3 and 3.2).
- **Other refusals in her words.** Taken aback three times, `box her off` is refused each time:
  "She has no head yards to brace abox." The beating book's `set the topsails` is refused twice.
- **Her end.** As §19: her main is left in its gear by a wear given up. She ends under the fore and
  mizen lateens.

**In a line, as filed:** the captain can neither shorten her sail nor lay her to, so she carries
her three large lateens through the gale. She is cried on her beam ends 32 times, and a wear given
up leaves her main in its gear at the day's end.

The same day is measured again on the engine's hash when it lands, old beside this.

### 21. At 40° of heel, what acts on her

Measured as filed: seed 7, plain sail, the wind on the starboard tack. After settling, `beat to
quarters` and `cast loose the guns`, then 600 s.

| Wind | Heel | What the game says |
|---|---|---|
| 20 kn | 14.5° | The guns cast loose, both sides open |
| 30 kn | 27.5° | "The lee upper-deck ports are shut, the sea at their sills." |
| 40 kn | 39.8° | The same, and at 1,116 s "On her beam ends, 40° to larboard; she would not have come up again." |

What reads her heel, from the code:

- **Her guns.**
  - A lee port is shut when the sea reaches its sill (heel and roll), and its gun is silent
    (`combat/ports.py`). Hers shut by 27.5°.
  - The heel adds to the lee battery's depression and the weather battery's elevation
    (`combat/shot.py`). Beyond the quoin's limit, the lee gun fires into the water close aboard
    and the weather gun over.
  - So at 40° her lee battery is silent, and her weather battery fires high.
- **Water.** None comes through her ports or over her rail. The sea enters only by:
  - a shot hole under the heeled waterline;
  - the ground;
  - her seams working, by the roll;
  - the open hatches in a heavy sea, by the sea's height and not the heel (`world/water.py`).
- **Her work.** Every evolution is slowed by the heel, up to half again at 25° and no more
  (`weather_factor`, `HARD_HEEL_DEG`).
- **Her sails' drive** falls as the cosine of the heel (`physics/sails.py`).
- **The cry** at 40° (`physics/integrate.py`, `BEAM_ENDS_HEEL`) is said once each time she goes
  over. It wakes the captain (`world/knowledge.py`). Nothing else follows from it: she is not
  capsized, takes no water by it, and loses no one.

**Plainly:** at 40° the game acts on her guns (the lee ports shut, the weather guns high) and her
work's pace, and says a word. No water comes in by the heel, and nothing sinks or capsizes her.
Beyond the guns and the cry, it is the picture alone.

I wait for the lead's message and for the engine's hashes on the trunk.

## 2026-12-11: her era notes name no later book; the ranges audit's counts for the merge

### 22. Her era notes (the polacre's rule, relayed)

- **What is served.** Of a ship file, the audit's classing serves `ship.era_notes` alone
  (`x-words:ship-words`). Her people files' briefs and histories, its other served words, name
  no book and no later year.
- **What it named.** Both her notes began their hull's sentence "Winfield's Cazador class of
  1750". That names a later book, though by no year, so the audit did not count it. Now it reads
  "The Cazador class of 1750, 33.32 by 8.34 m …". The book's pages stay in her module, at her
  length's and breadth's notes, where her note points ("See tools/ships/xebec.py …").
- **Forfait 1788** stays in her notes, a book of her day.
- **Generated.** Both files regenerated by `tools/gen_ships.py`. Only the note's words moved; the
  other 22 files are byte for byte (`cmp`).
- **One line over 100 in her module, mended.** `displacement_band`'s return was 127 characters.
  ruff passed it, as it ended in a `type: ignore` pragma. It is split in two now, its figures
  unmoved (350.5 to 375.5 t). No other added Python line of her branch is over 100.
- **Checks:**
  - her 29 pass;
  - the era notes' readers (`test_ships`, `test_the_ship_herself`, `test_profiles`) and
    `test_range_audit` pass, 168 in all;
  - the audit `--no-worlds --known --check ux`: 0 findings lacking, 0 counts over their ceiling;
    `x-words:ship-words` stays 19;
  - §7.3's generator check: 24 compared, 0 differ;
  - ruff clean; `check_viewer_guns` clean.

### 23. The ranges audit's counts, for whichever of us joins second

- **Her branch** moved `u-ships` from 22 to 24 for her two files, and nothing else of the audit's:
  - `x-words:ship-words` stays 19;
  - no `v-fit-ahead` entry: her descriptions' fits ('cazador 1759', 'privateer', 'unarmed') name
    no year after 1792, and her 'africa 1799' is no description's fit;
  - `test_range_audit`'s 30 and truth 7-590's 62 are unmoved.
- **The polacre's** (`…/pkg-90-polacre` at 2225a5e7):
  - `u-ships` 24;
  - `x-words:ship-words` 20;
  - her `v-fit-ahead:polacre-of-war` entry;
  - the data's entries 31;
  - truth 7-590's mechanical findings 63.
- **If I join second:** `u-ships` goes to 26, and the polacre's other counts stand as hers, mine
  moving none of them. Each is written old beside new in `docs/dev/TuningNotes.md`.

Her gate still waits on the engine's `…/pkg-90-tack-reading` and `…/pkg-90-xebec-words`.
The base's fast tier on 136f2923 was stopped at 48% by the container's restart, and runs again
from the start.

## 2026-12-11, later: the engine's tack-reading hash merged; questions 1 and 2 measured again

### 24. Merged, and measured

- **The merge.** The engine's `…/pkg-90-tack-reading` at 0d34916e is merged as a merge commit
  (057a60b9). Its one conflict was `docs/dev/TuningNotes.md`, where both sides only appended; I
  kept both sections, hers first. Her two files are byte for byte by the generator (24 compared,
  0 differ).
- **Measured on her file** (her tests' form: seed 7, 15 kn by the wind, plain sail):

| Her order | Old | New |
|---|---|---|
| The King's tack, wear, put about (25 kn) | 450, 576, 569 s | the same |
| The trader's `tack ship` | 966 s | 965 s |
| The trader's `wear ship` | given up at 901 s, her mizen left in its gear | **wears at 970 s** |
| The trader's `wear ship and leave the lateens` | 290 s | 290 s |
| The trader's `tack ship and leave the lateens` | 334 s | **271 s** |

- **Question 1.** The trader is steady on her new course at 897 s, her mizen's change in hand.
  The wear's limit no longer counts while it is, and she wears at 970 with her three on the new
  lee. The engine's hash measured her at 908, 1,051 and 1,279 s in 10, 20 and 35 knots.
- **Question 2.** The King's mizen, eased right off as her head crosses the wind, now stays eased
  as she pays off, from 82 s to 248. It is drawn full and by (24.3°) as its yard is shifted round
  its mast at 250. She is 66.1° off at 600 s, old 67.5. Her tack's time is unmoved, 450 s.
  - Leaving her lateens, the trader's mizen stays eased until she has paid off to about 60° off
    (82 s to about 205), so she comes out full and by at 271 s for 334.
- **Her tests moved,** each with its old in its docstring and in `docs/dev/TuningNotes.md`:
  - `TACK_AND_WEAR_S`;
  - the mizen's test;
  - the trader's wear, renamed from `…is_given_up_at_the_wears_900_s` to
    `…wears_her_past_the_wears_900_s`, since what it held is gone. It asserts the wear within a
    sixth of 970 s, past the 900, with no fail, her three set on the new lee.

### 25. Two truths' rows her branch owed, now written

Her fast tier's first bin (`test_known_truths.py`, run on 6411d620, before the merge) gave 622
passes and 2 failures. Both are pins that count every ship file, and both were hers. I had not
run this file whole before.

- **Truth 7-190.** Each armed file wants a row of `LOWEST_LEE_PORT` (`tests/test_lee_ports.py`).
  - Hers: `(XEBEC, "cazador 1759", "upper", 16.94, 3)`. Her lowest lee port with a gun in it is
    her No. 5 from forward (sill 1.52 m, half-breadth 4.17 m). It shuts at 16.94° of heel alone,
    and Nos. 4 and 6 shut within the next degree. A roll of 4° gives the same counts.
  - Measured by the truth's helpers. The armed files' count moves from 12 to 13.
- **Truth 7-700.** `_MUSTERED_AFTER_119` gains her two files: the King's watches 49 and 49, the
  trader's 8 and 7, at both seeds.
- Both truths, the whole of `test_lee_ports.py` (165) and her 29 pass. I write each move old
  beside new in `docs/dev/TuningNotes.md`.
- **For the merge with the polacre:** both builders add rows to these two tables, so whichever
  joins second keeps both sides' rows.

**How her tier runs now.** The container has twice restarted while the session was idle, and each
restart killed a detached run. Her fast tier therefore runs in six bins of files. Each bin is a
background task the session tracks, under its 2-hour limit, and writes its own junit file. The
bins are compared together, test by test. Bins 2 to 6 run next, on the commit this entry comes
with.

### 26. Her gale day on the tack-reading hash (before the words hash)

This is measured as §20 was, and is the gate's measure only once `…/pkg-90-xebec-words` is
merged.

- **Nothing is left in its gear.** The wear at minute 1,382, given up before at its 900 s with her
  main in its gear, now completes at 1,396 m 55 s. She ends the day under her three lateens.
- **Refused:** `shorten sail` 10 times and `heave to` 5, the same words as §20. `box her off` 3
  times, "She has no head yards to brace abox". One wear is given up, where there were three.
- **That one wear** (begun at 1,349 m 59 s, given up at 1,365) never bore away. One second after
  it began, the standing order "the leg" shaped a course. At 1,350 m 43 s she was "Steady, full
  and by", and her wind never came aft. This was so before the merge too. It is the captain's
  standing orders against a wear in hand, not her file's: **for the lead,** to place.
- **On her beam ends:** cried 35 times. She lay 20.6 minutes at 40° or more in all (12.2 before).
  The longest spell was 445 s in the last hour, at up to 54.8°. With her main no longer left in
  its gear, she carries all three into the end of the day. `reduce sail` from the words hash is
  what should answer this.

### 27. For the lead: one test the tack-reading hash breaks by itself

`tests/test_schooner_mast.py::test_a_schooners_main_yards_are_hauled_by_main_topsail_haul[polacre]`
fails on 0d34916e alone, and passes on 136f2923 and on her branch before the merge.
- Nudge 177's reading swings the polacre probe's yards, abaft her bare foremast, with her after
  yards. So her tack's haul now says "Rise main tack and sheet. Mainsail haul".
- The test still says "The polacre and trial A have no after yards and say nothing at the haul".
- It is not her file and not her case, so I leave it as it stands on her branch, failing. It is
  the engine's to move, or the lead's to place.

### 28. Checks on her head (this commit)

- Her 29 pass.
- The engine's `test_tack_reading.py` and `test_lateen_whole.py`, with her pins' files: 1,213
  pass and one fails, §27's.
- Truths 7-190 and 7-700, and `test_lee_ports.py` whole: pass.
- §7.3's generator check: 24 compared, 0 differ.
- ruff clean; no line over 100; no CR.

Her gate still waits on `…/pkg-90-xebec-words`.

## 2026-12-11, evening: her fast tier's bins 1 to 6 on 5db95c71; four tables' rows she owed

### 29. The bins, and what each failure was

Her fast tier on 5db95c71, in six bins of files, each with its own junit:

| Bin | Passed | Failed |
|---|---|---|
| 1 | 625 | 0 (§25's two, mended) |
| 2 | 1,230 | 0 |
| 3 | 2,514 | 0 |
| 4 | 1,878 | 1 |
| 5 | 2,653 | 1 (and 1 xfailed, `test_agents`' decision 60, not hers) |
| 6 | 1,882 | 11 |

Of the 13 failures, 10 were hers: rows her two files owed to tables that every ship file or
description must be in. I had not run these files whole before. Each row is now measured by its
test's own reading, and no other row moved. Each is old beside new in `docs/dev/TuningNotes.md`,
under her heading "Four more tables' rows".
- **`tests/test_laid_afloat.py`** (fault 38's berths; six failures), written in the tartane's
  form:
  - `REGION_PORTS`: her two files are moved from the mark at Dartmouth (667 m), Morlaix (61 m),
    Lisbon (125 m) and Oporto (623 m), and refused nowhere. The two files are one hull and one
    draught.
  - `XEBEC_COUNTS`: 38 at the mark, 8 moved.
  - `BY_DRAUGHT`: her 3.10 m, between the cutter's and the hermaphrodite brig's.
  - `JOINED`: her two after the tartane's. The truth's 31 cases are the same before and after,
    in either order: she takes no case and none is lost.
- **`tests/test_boat_towed.py`, `TOWED_BY`** (two failures): the King's launch on the 25-ft
  launch's file, 6.7 kn; the trader's yawl on the yawl's file, 5.4 kn.
- **`tests/test_neufchatel.py`** (one failure): `ROLE_BY_INTENT`'s three rows, "xebec" a King's
  ship, "privateer xebec" a privateer, "merchant xebec" a merchant; and her two files' own rows.
- **`tests/test_bill_marines_and_flag.py`** (one failure): her five fits ship 16 sweeps each, and
  stage 0 pickles a fit's `sweeps` only where the fit gives them.
  - **For the lead**, since this one reaches into a test's body and not only its table:
    `FIT_SWEEPS` is new, a table beside `FIT_MARINES`. The test now asserts each fit's `sweeps` by
    it, and the pickled keys as before, then `sweeps` where given.
  - It is no looser: a fit of any other file that ships sweeps now fails it. If the lead would
    rather the engine's stage-0 hash own this row, it is one table and three lines to lift out.

The other three are not hers:
- **`tests/test_pictures.py`, two tests** (`…the_api_door_shows_the_model…` and
  `…the_mcp_bridge_returns_the_chart…`): the first timed out ("the door did not get there in
  time") with four workers busy, and the second failed because the first still held the
  watcher's station. Run alone on 5db95c71, both pass (2 passed in 19 s). The base's bins will
  show whether they fail the same way under load there.
- **`test_schooner_mast.py::…[polacre]`**: §27's, the engine's.


The four mended files' fast tests run whole as this is pushed. Their result comes with the next
entry; the slow and every-hull tiers come on her final hash.

## 2026-12-11, night: the four mended files pass

### 30. A finished step

The four files §29 mended run whole on 89744917 (fast tier, four workers): 299 pass, none fail.
That is `test_laid_afloat.py`, `test_boat_towed.py`, `test_bill_marines_and_flag.py` and
`test_neufchatel.py`. Her gate still waits on `…/pkg-90-xebec-words`, and both her tiers, with
the base's beside them, wait on her final hash.

## 2026-12-11, night: the lead's nudge 209, `FIT_SWEEPS` stays

### 31. A finished step: the test tried against sweeps the table doesn't name

Nudge 209 keeps `FIT_SWEEPS` and the lines that read it on her branch, and says the lead's reader
tries it at her gate. I tried it first on scratch copies of her file, calling the test itself on
each (nothing written into the tree):

| The copy | The test |
|---|---|
| Her file with a sixth fit, "probe", given 16 sweeps, that the table doesn't name | fails at "probe" |
| Her file with the privateer's fit giving no sweeps | fails at "privateer" |
| Her file under another file's name, `brig.yaml`, its fits shipping sweeps | fails at "cazador 1759" |
| Her file as committed | passes |

Each failure is the test's `sweeps` line, naming the fit. The other nine rows of §29, the two
picture tests and the polacre case stand as nudge 209 placed them. Her gate still waits on
`…/pkg-90-xebec-words`.

## 2026-12-11, night: the lead's nudge 211, the push check's queue

### 32. Noted: her branch's runs

Her branch has one live run, 48722404821 for 89744917, queued: §29's rows, the newest push that
changes a file outside `docs/`. Every older run is completed (cancelled, or ac5f9c5b's of
2026-12-10, failed). §§30 and 31 were report-only and started none. Nothing is moot, so I
cancelled nothing. From here, her code and tests go up in fewer pushes, gathered at the words
hash's merge and its measures; the report's entries go up as they are written.

## 2026-12-11, night: the lead's nudge 221; the trunk's merge tried, held for one push

### 33. Held on the words hash: the trunk merged in scratch, and what it needs from her

Nudge 221 merged the engine's anchor words into the trunk (08e530ec). I tried the trunk at
39be160c on her head, in a scratch worktree, as a merge commit. Nothing of it is on her branch
yet: nudge 211 asks for fewer pushes, so it goes up in one push with the words hash's merge.
- **Conflicts:** `docs/dev/TuningNotes.md` alone, where both sides added sections at the end. I
  keep both, hers first, as at the last merge, and none of the trunk's lines are lost.
- **§7.3's checks on the merged tree:** the generator writes 24 files, 0 differ;
  `tools/check_viewer_guns.py` is clean.
- **Tests on the merged tree:** her 29, and every test file the trunk touched (the anchor words,
  the WebGL ship and its depth, the view's payload, the instrument panel, the boats towed, the
  whole lateens, the known truths, the tack reading), fast tier: 1,466 pass and 2 fail.
  - Her figures don't move: her 29 pass on the trunk's `scripts.py`, `runner.py` and
    `boats.py`.
  - The WebGL tests draw only the frigate and the tartane, with no table by file. Her files owe
    them no rows.
- **The two failures are hers to row** (`tests/test_anchor_words.py`, the engine's, new on the
  trunk), measured by each test's own reading and written in the scratch merge:
  - `test_a_lateen_hull_is_one_by_her_rig_on_every_committed_file` counts 22 committed files and
    names the tartanes as the only all-lateen hulls. With her: 24, and `XEBECS`, her two, are
    all-lateen too. None of her lateens is set as she loads.
  - `test_the_committed_sails_that_keep_their_side_are_the_two_tartanes_lateens` lists the whole
    lateens. With her: each of her files' six, the fore, main and mizzen lateens and small
    lateens.
  - With her rows both pass. Their old beside new is in the tuning notes that come with the
    merge. The second test's name now reads short of its table; I keep it, as with
    `test_lateen_whole.py`'s (nudge 178, Q4).
- **For the lead, the stop rule:** `freesail/evolutions/trim.py`, `keeps_its_side`'s docstring,
  says "The two tartanes' mainsail, mizen and bouffette are; no other committed sail is." Once
  her files join, that is false. What it needs: her two files' three lateens and three small
  lateens named beside the tartanes'. The file isn't in my row, so I leave it as it stands.

When the words hash is named, her branch takes the trunk and it as merge commits, then her
rows, and goes up in one push.

## 2026-12-11, night: the coordinating session's message on `LIES_TO_KN`; read early, held for the merge

### 34. A question: the units slip is real, and mending it moves two of the engine's tests

The coordinating session, passing on the engine's builder's find, asked me to read this at my
next merge. (I first wrote "the lead" here; corrected in §35.) I read the test early, on the
scratch merge of §33, so that the lead has the question before then. Nothing is on her branch: the mend waits in
the scratch merge for the next push.

**It is a slip.** `tests/test_lateen_whole.py` (the engine's file, the xebec *probe*'s tests,
nudge 132):
- `_hove_to_in_her_air` calls `wind.follow(wind.base_direction, LIES_TO_KN[probe])`. `follow`
  takes metres a second (`physics/wind.py`, whose `base_speed` is m/s; every other caller passes
  `units.knots_to_ms`). So the wind given was 2 m/s, 3.89 kn, where the name, the comment and the
  `scenario.wind_speed_kn = 2.0` beside it all say 2 knots.
- The same slip is in `test_hove_to_in_her_air_and_the_wind_risen_…`, whose
  `wind.follow(…, 6.0)` gives 6 m/s, 11.66 kn, where its comment and scenario say 6 kn.
- **Elsewhere:** no other `follow` in the suite passes a bare figure. The three tests that build
  a wind take knots (`test_bilander.py`, `test_rig_words.py`, `test_ports.py`). Her own
  `test_xebec.py` sets no wind after the scenario.

**The mend at its cause:** each figure through `units.knots_to_ms`, so that the wind said and the
wind used agree. Of the three tests that heave her to in her air, one passes as it was (the
forced round, line 828). Two move.

**What the probe does in true knots** (the merged tree, seed 7, her settle in 15 kn, the wind
eased a minute before `heave to`; off and way from 200 to 400 s after the order):

| Air | Said hove to | Off the wind | Way |
|---|---|---|---|
| 2 kn | yes | 39.5–49.0° | 1.02–1.57 kn |
| 3 kn | yes | 40.8–50.2° | 1.08–1.62 kn |
| 3.89 kn (the test's 2 m/s) | yes | 42.8–52.4° | 1.20–1.69 kn |
| 4 kn | yes | 43.1–52.6° | 1.21–1.69 kn |
| 6 kn | no; nothing said in 400 s | 54.1–57.4° | 1.74–1.90 kn |
| 8 kn | no; nothing said | 57.0–58.3° | 2.21–2.26 kn |
| 15 kn | no; nothing said | 59.4° | 3.92 kn |

So the comment above `LIES_TO_KN` is untrue under either reading. It says she forereaches in 3 to
15 knots "and is told so": she lies to in 3 and 4. From 6 knots up she forereaches, but no line
tells her so in 400 s. Those words are the engine's heave-to work, which may move them, so I write
the comment true on the tree where the mend lands.

**The two tests the mend moves:**
1. **`test_hove_to_in_her_air_and_the_wind_risen_…`.** From a true 2 kn, a true 6 kn leaves her
   hove to: 58.6° off at 1.33 kn, nothing said. She is told "She forereaches at two knots … hove
   to no longer" from 10 kn up (and "at a knot and a half" at 8). **My mend:** the wind risen to
   12 kn, said and used. That is the test's own line, and near the 11.66 kn it really gave her.
   Its pins move old beside new: off 53.97° to 60.60, way 2.74 kn to 2.65.
2. **`test_a_fill_away_belayed_and_given_again_…[xebec]`**, nudge 51's rule that a fill-away
   belayed and given again "gains nothing":
   - In the test's 2 m/s: 217 s against 218, the second 0.15 m behind (the docstring says 0.2).
   - In a true 2 kn: both fill away at 228 s, and the second makes **0.18 m more** to windward
     (142.78 m against 142.60). The test's `again_y <= plain_y` fails.
   - **The question, for the lead:** this is the engine's rule, on the engine's probe. I won't
     loosen it, and I won't choose an air where it happens to hold. Is it the engine's to read,
     and why a belay given again gains 0.18 m in 2 knots, or is the lead content with another
     reading of "gains nothing"? Until then, the mend of `LIES_TO_KN` waits with this test, so
     that I don't push a test I know fails.

Everything else waits as §33 says, on the words hash and the tack reading.

## 2026-12-11, night: §34's silent rows read again to 900 s; a correction

### 35. A finished step: what she is told at the heave-to's limit

The coordinating session pointed out that §34's table stops at 400 s, inside the heave-to's own
limit (`way_off_timeout_s`, 600 s in `data/evolutions/heave_to.yaml`). Read again to 900 s, on
the same scratch merge, in true knots:

| Air | At 400 s | At 600 s, the limit | At 900 s |
|---|---|---|---|
| 6 kn | the heave-to running, 57.4° off, 1.74 kn | fails: "Could not heave to: she would not lie to on the starboard tack; the helm amidships, and she forereaches at a knot and a half. 'Full and by' keeps her on her course." | 134.2° off, 1.53 kn |
| 8 kn | running, 58.3°, 2.21 kn | the same words, "at two knots" | 148.2°, 1.98 kn |
| 15 kn | running, 59.4°, 3.92 kn | the same words, "at four knots" | 174.4°, 3.11 kn |

- **She is told, at the limit.** §34's "nothing said in 400 s" was the limit not yet reached,
  and is no find for the engine. The comment above `LIES_TO_KN` will say she forereaches from 6
  knots and is told so at the heave-to's 600 s, in the words above.
- **After the line**, her helm amidships as it says, she pays off about a quarter of a degree a
  second (6 kn: 58° at 600 s, 82° at 700, 109° at 800, 134° at 900). The line names the order
  that serves, and in the probe's world no one gives it. That is what the words say happens, so
  I read it as no find. A player who does nothing sees her bear away.

**A correction to §34:** the request to read `LIES_TO_KN` came from the coordinating session,
passing on the engine's builder's find, not from the lead. §34 now says so.

The coordinating session has put §34's question to the lead with its own recommendation, and
the mend stays in the scratch merge until the answer comes. Everything else waits as §33 says.


## 2026-12-11, night: the lead's nudge 235 on §34, done in the scratch merge

### 36. A finished step, held for the next push

The lead's ruling on §34, made in the scratch merge of §33 (the trunk at 39be160c on her head).
It goes up with the next push, as §33 says. All in `tests/test_lateen_whole.py`, old beside new
in her tuning notes:
- **The wind said is the wind given.** `LIES_TO_KN` is 3.89 knots (old 2.0, given as 2 m/s), and
  the risen wind 11.66 knots (old 6.0, given as 6 m/s), each through `units.knots_to_ms`.
  - No pin moves: the runs differ only in the third decimal. The fill-away given again is
    0.146 m behind for 0.151; the risen wind leaves her 53.96° off at 2.736 kn for 53.97 and
    2.737.
  - The comment above `LIES_TO_KN` is true on this tree: §34's table, and §35's line at the
    heave-to's 600 s.
- **"Gains nothing" has its bound.** `GAINS_NOTHING_M` is 0.5 m in the half hour, for the xebec
  (JUDGEMENT, the lead's). The test runs her in both airs, a third case `xebec in 2 kn`, so the
  bound is tried where it bites:
  - 0.15 m behind in 3.89 knots;
  - 0.18 m ahead in 2.00 knots, both filling away at 228 s;
  - beside the faults the bound was made for: the second begun at once, 55 m ahead on the xebec
    and 544 m on the polacre.
  - The polacre takes no bound. On this tree she fills away at 267 s against 257, and 6.6 m
    less (nudge 235 gives 26 m less on the trunk alone, 0.2 m less on the engine's heave-to).
  - Why the xebec gains the 0.18 m in 2 knots is not measured; it is the engine's to read.
- **The guard:** `test_every_test_hands_wind_follow_its_speed_through_the_units_function` reads
  every test file. Each `wind.follow` hands its speed by `units.knots_to_ms`, or hands back a
  wind's own `.base_speed`.
  - It reads 19 calls today.
  - It finds both slips in the file as her branch has it now.
  - It checks itself on the slip's own words, and on the drivers' `world.follow`, which is not a
    wind's.
- **Checks in the scratch merge:**
  - the six cases above pass;
  - the file whole, fast tier: 656 pass;
  - ruff clean, no line over 100.
- **When the engine's heave-to hash is named,** it moves lines in this same file. I merge there by
  hand, and its polacre pins are the engine's.

Everything else waits as §33 says: the words hash and the tack reading, then her gale day.

## 2026-12-12: the trunk and the tack reading as named, merged on her branch; nothing of hers moves

### 37. A finished step, then held for the words hash

The coordinating session named the tack reading at aad5a402 (its report d4850dbe) and offered to
let the scratch merge go up, its cloud run cancelled. The container had restarted in the night,
so I put the work on her branch rather than leave it in the scratch area. It went up as
a7c9e070, four commits on her own line:
- **95a61823**, the trunk at 549ba8c8 as a merge commit (the anchor words, package 135's view,
  the land's heights). The polacre isn't on the trunk yet, so her rows stand alone.
- **64663fed**, her rows in the anchor words' two tests (§33).
- **cb9a9a82**, the lead's nudge 235 on `LIES_TO_KN` (§36).
- **a7c9e070**, aad5a402 as a merge commit.

The cloud run this push started (48913274588) is cancelled. Both tiers run on her final hash.

**The merges.** Both conflicted in `docs/dev/TuningNotes.md` alone.
- **The trunk's:** both sides' sections kept, hers first.
- **The tack reading's:** her branch held that hash's section from 0d34916e, which aad5a402 has
  rewritten and placed after the trunk's sections. Her copy was the base's section line for
  line, and every one of its lines is in aad5a402's version, so the section is kept once, in its
  new form, after the trunk's step-1b section.
- No line of either side is lost; checked for both parents against the result.

**What the tack reading moves of hers: nothing.** Measured on a7c9e070 by her tests' own form
(seed 7, plain sail by the wind; 25 kn for the put-about):

| Her order | On 057a60b9 (0d34916e) | On a7c9e070 (aad5a402) |
|---|---|---|
| The King's `tack ship` | 450 s | 450 s |
| The King's `wear ship` | 576 s | 576 s |
| The King's `put her about`, 25 kn | 569 s | 569 s |
| The trader's `tack ship` | 965 s | 965 s |
| The trader's `wear ship and leave the lateens` | 290 s | 290 s |
| The trader's `tack ship and leave the lateens` | 271 s | 271 s |
| The trader's `wear ship`, her lateens changed | 970 s | 970 s |
| The King's mizen in her tack | eased 82–248 s at 85°, drawn to 24.3, 66.1° off at 600 s | the same |

As the coordinating session expected, the reading is for a rig that backs its yards, and none of
hers do.

**The schooner-mast pin** (§27; the lead's nudge 209). aad5a402 declares it: the polacre probe
says "Rise main tack and sheet. Mainsail haul" at 16.9 kn, and nothing at 17.0. Her rows in that
file agree: the guard reads 24 files, and the fore-and-afters include her two. The file passes
whole.

**From the cloud**, for the record: the run on 89744917 (§29's rows) has finished. Its two
failed shards, one on Ubuntu and one on Windows, each failed that one `[polacre]` case alone, of
4,032 and 4,031 tests. Everything else passed on both.

**Checks on a7c9e070:**
- Her tests and every file that holds her rows, fast tier, four workers: **1,457 pass, none
  fail**. The files: her own, the tack reading, the schooner mast, the whole lateens, the anchor
  words, the lee ports, the yard levels, the probes, the WebGL ship and its depth, the view's
  payload, the boats towed, laid afloat, the bill's marines, the Neufchâtel's roles, the
  conftest lists.
- §7.3: the generator writes 24 files, 0 differ; `tools/check_viewer_guns.py` is clean.
- ruff clean; no CR. The wind guard reads 19 calls, all through the units' own function.

**Held** for the words hash (0e84ea76, its long days still running). When it is named:
1. Merge it as a merge commit, keeping both sides in the tuning notes and `tests/conftest.py`.
2. Her gale day, run once with both in.
3. §15 rewritten.
4. Both tiers on her final hash beside the base's.

## 2026-12-18: the words hash merged with the trunk and the polacre; her gale day; held on the engine's follow-up

### 38. Finished steps, then held (nudges 285 and 286)

The coordinating session's go of 2026-12-18 named the words hash at b9e0762d (`…/pkg-90-xebec-words`,
with the trunk c3acc1d4 merged into it). Nudge 286 rules my four findings below into a follow-up
hash the engine builds now. I take it in before I am named, and I am not named while any of the
four stands.

#### 38.1 The merge (68ecd2eb)

- **What it brought:** the trunk with the tack reading, the heave-to and the polacre's two files
  (P-9 with them), the seats, channel-west's heights, packages 128, 134, 136, 138, 144 and 148,
  and fault 139's mend.
- **Conflicts:** nineteen files, every one where both ships add rows to one table. The polacre
  joined first, so I keep both sides' rows in each, hers first, and the counts of every file go to
  26. Each is old beside new in the tuning notes, under "The words hash merged".
  - Neither parent loses a line. I checked both parents against the result for the tuning notes,
    the viewer's report and every test file.
  - The berths: the truth's cases are 31 and the same, with her two joined after the polacre's or
    not at all.
- **The trunk's air helper, mended in the merge** (`tests/test_lateen_whole.py`,
  `_eased_to_her_air`, the polacre's road). Nudge 286 counts this as a mended test's helper.
  - **Old (b9e0762d):** `knots = speed = LIES_TO_KN[probe]`, then
    `wind.follow(wind.base_direction, speed)`. The xebec's figure went to the wind as metres a
    second, the slip of §34 again. With her 3.89 knots merged, it would have given 3.89 m/s,
    7.6 knots.
  - **New:** every probe's air, in knots, reaches the wind by
    `wind.follow(wind.base_direction, units.knots_to_ms(knots))`. One road serves the polacre and
    the xebec, and `knots` may be given, for her fill-away's second air.
  - **The guard against the old:** `_follow_speeds` run on b9e0762d's file flags line 148 (`speed`)
    and line 5455 (the risen wind's bare `6.0`, which the trunk never took, nudge 235's mend being
    only on her branch). On her head it flags none of its 6 calls in that file. The lead's second
    reader plants the old slip against it.
- **Names:** the polacre renamed the anchor words' and the whole lateens' tests, and her names
  come with the trunk. The schooner-mast guard, which both sides had named for twenty-four files,
  is renamed `..._twenty_six_files_...` in her hash, with its entry in `tests/conftest.py`'s
  `EVERY_HULL_TESTS` and its row in `tests/timings.csv` (0bc8591e, nudge 286).

#### 38.2 Nothing of hers moves

On the merged tree, by her tests' own form (seed 7, 15 kn; 25 kn for the put-about):
- **Her seven:** 450, 576, 569, 965, 290, 271 and 970 s, all as before.
- **Her mizen in stays:** eased from 82 s to 248 at 85°, drawn to 24.3, and 66.1° off at 600 s,
  as before.
- **X3's polar:** 0.771 of her best dead before the wind, against the brig's 0.723, as before.

#### 38.3 Her own truths of the gale's refusal: 7-1020 and 7-1021 (6517ad1f)

On the gale's road of `tests/test_shorten_sail_refusal.py`, her two files, as the polacre's 7-744
and 7-745:
- **The reduction:** in 35 kn it takes in her main lateen and then her fore lateen, each "brailed
  up to its yard". Her heel falls from 20.1° to 9.8° on the King's, and from 20.3° to 9.2° on the
  trader.
- **The refusal:** the third `reduce sail` is refused, "the mizzen lateen is the last sail she
  has set, and 'shorten sail' leaves it on her; 'take in the mizzen lateen' takes it in".
- **Given next,** that order is carried out (152 and 128 s). After it: "there is nothing in this
  ship it applies to."
- **Before the words hash,** the first `reduce sail` was refused with her three lateens standing
  and nothing named.
- **Time:** 2.7 and 1.7 s, so the fast tier.
- **The every-file check** (`test_on_every_file_the_refusal_says_what_stands_...`) passes on her
  two files on this tree.
- **The heave-to guard** holds her two beside the polacre's (0bc8591e): `heave to` refused in
  words, one line, left 67.5° off at 6.14 and 6.16 kn.

#### 38.4 Her gale day, on the words hash (to be sailed again with the follow-up in)

Truth 7-778's scenario, the captain's rules alone, 24 hours, read every 5 s:
- **She shortens sail when it blows.** The captain takes in her main lateen at minute 52
  ("shortening sail (the glass falling and the wind rising)"), and the standing order 'shorten
  sail for weather' her fore lateen at 81. Each is said, "Took in the mainsail; brailed up to its
  yard."
- **No sail is left in its gear unsaid.**
- **On her beam ends: never.** Heeled at most 29.6° in the first hour and 21.8° after it. On the
  tack reading alone it was 20.6 minutes; as filed, 12.2.
- **She ends under her mizzen lateen,** at 1.5 to 2 kn. Its yard is "working under the press of
  sail" and its cloth "straining at the bolt-ropes", 49 times, and "drum-tight" once. Her small
  lateens lie unbent all day.
- **Refused 43 times:** `shorten sail` 16 and `heave to` 10, the captain's book 'hove to for
  weather' asking each at every load; `take a fix` 6; `set the storm staysails` 4; `send down the
  topgallant masts` 4; the longitude 2; `box her off` once.
  - **What serves is named for:** `shorten sail` ("'take in the mizzen lateen' takes it in"), and
    `box her off` ("Taken aback, 'wear ship' fills her").
  - **Not named for `heave to`:** "She will not lie to under her lateens: there is no sail to bring
    her to." These are `LATEENS_WILL_NOT_LIE_TO`'s words (Xeb-D §5): under her lateens alone she
    has no head sail to haul to windward and no topsail to lay aback.
  - **Not named for `set the storm staysails`:** "She carries no storm staysails in her sail room",
    with her small lateens lying unbent in it.
- **No wear is given all day.** So the wear that 'the leg' steered against (§26) does not come
  here. What a player meets today, fault 95 being carried with the captains' pass: a standing
  order that shapes a course may still fire while a manoeuvre that steers her is in hand.
- **Against the owner's "good enough":** she shortens sail when it blows, and she is not left
  with a sail in its gear unsaid. She is told what serves for two refused orders of four. The
  other two are findings 3 and 4 below.

#### 38.5 Her words read, and four findings (ruled by nudge 286 into the engine's follow-up)

1. **The fresh-breeze warning does not reach her.**
   - Its rule, `TackScript._say_held_aback` with `LEAVE_LATEENS_SERVES` from `READING_TACK_KN`
     (17 kn), reads a rig whose head yards are held aback in stays, and she has no head yards.
   - Her trader tacks with her lateens shifted in 998 s in 17 kn, and in 1,092 s in 22. `tack ship
     and leave the lateens` does it in 271 s in 15.
2. **Sails she has not got, named on her rig.**
   - Her tack in 22 kn says "Her head is through the wind; the head sails aback pay her off", where
     she has no head sail.
   - Her weighing in Groix road says "Cast off the gaskets of the jib", "Man the jib halliards!",
     "hoist away the jib, its sheet to windward!" and "draw the jib", where she has no jib.
3. **`heave to` refused naming no order that serves** (38.4).
4. **`set the storm staysails` refused naming no order that serves,** her small lateens in her
   sail room (38.4).

Her other words read well:
- **Her wear in 17 kn:** "By the wind; she is worn when the mainsail and the foresail are shifted",
  then "Wore ship; full and by on the larboard tack" (523 s for the King's, 1,001 s for the trader).
- **Her tack's end, in points:** "she lies seven points and a half off the wind with no way on
  her".
- **X5, her sweeps, refused in words that say so** (the words hash): "She carries sixteen sweeps,
  three men to each, but working them is not yet in the game, and in a calm she lies at her drift
  as any sailing ship does." The trader and the brig: "She carries no sweeps: her file lists
  none."

#### 38.6 Under the gate's new rules (docs/gates/README.md, 18 December)

- **Her hash touches the shared core, rule 5.**
  - The guard over every test file's `wind.follow` (cb9a9a82) is a guard over how tests are
    judged.
  - The schooner-mast guard's rename moves an entry of `tests/conftest.py`'s lists, and a row of
    `tests/timings.csv`.
  - The bounded "gains nothing" is a mended test (rule 6), and so is the trunk's air helper (38.1).
  - So her hash wants the cloud's whole run, and two readers. My independent reader counts as one;
    its findings come in the next entry.
- **The cloud's runs:**
  - Both on 68ecd2eb ("checks" and "downloads") failed at checkout, before any test, in GitHub's
    outage of 20:05 UTC ("RPC failed", "Couldn't connect to server"). A job that fails at checkout
    may be run again; nothing of the tree was tried.
  - The run on 6517ad1f is cancelled, moot beside 0bc8591e's.
- **Rule 1's runs** come in the next entry: her changed tests' files, the slow tests that take her
  in, the every-hull tests, and the browser's three files. Her hash adds two ships' drawings.

**Held** on the engine's follow-up hash. When it is named: merge it, measure what moves of hers
old beside new, sail her gale day again and read her words again, merge the trunk last, and name.

## 2026-12-18, later: my independent reader's findings, taken; the fast run; more of the engine's words on her

### 39. The reader, and what I took

An independent reader (a separate agent, given the code and none of my conclusions) read
10a89a66 and 0bc8591e against the trunk c3acc1d4. It planted faults in a worktree of its own and
made no edit to the branch. Its eleven findings, and what I did with each (9322189d):

1. **The guard can be dodged by an alias, and doesn't read assignments.** Note. **Taken:** the
   guard now reads every `follow` with a second argument, whatever the wind is called, and every
   assignment to a wind's `.speed` or `.base_speed`. It counts a double conversion as a slip, and
   reads every Python file under tests/.
   - It is renamed `test_every_test_gives_a_wind_its_speed_through_the_units_function` (old:
     `..._hands_wind_follow_its_speed_...`), with its reading `_wind_speeds` (old:
     `_follow_speeds`). Neither name is in any of conftest's lists.
   - The reader's planted alias at `tests/test_lying_to_canvas.py:101` is now read as
     `(101, 'HER_AIR_KN', False)`.
   - Today it reads 25 calls and 7 assignments in 16 files, and none slips.
   - Left open: a speed handed through a variable that is already in metres a second is a false
     alarm, and a wind reached through a subscript or a call is read only by the call's form.
     Neither occurs today.
2. **Its failure hides the offender.** Should mend. **Taken:** a failure names only the files that
   slip, each with its line.
3. **Its floor is weak.** Note. **Taken in part:** the floor is 25 of today's 32, and the
   snippets' self-test is what holds it not blind.
4. **The mended test's fault figures are history.** Should mend. **Taken:** the fault it exists
   for, planted on today's tree, is caught on every case by time (`again_t >= plain_t`: 47 to
   76 s against 217 to 231) and by the waiting line, and by ground on the polacre alone. The
   xebec is left 23.5 m *behind*, the polacre 98.5 m ahead. The comment and the docstring now say
   so, beside the 55 and 544 m measured when the test was built.
5. **The bound's edge, for the lead.** A planted shift of her ground in the second run:
   - the xebec's case fails from 0.646 m (old check: from 0.146 m);
   - the case in 2 knots fails from 0.321 m (the old check failed it as built).
   - **What the bound gives up:** a gain of 0.146 to 0.646 m on the xebec's case. Nothing is given
     up on the fault the test is for, which time and the waiting line catch.
   - Under the rule restated on 18 December, a catch given up wants the owner's word. The bound
     was the lead's JUDGEMENT of nudge 235, before that restatement. **For the lead.**
6. **The polacre's figures in the docstring are stale.** Should mend. **Taken:** 231 s against
   231 and 0.2 m less, the reader's measure on this tree (old: 267, 257 and 6.6 m, her branch
   before the heave-to).
   - Her margin, 0.2 m, is the size the xebec needed a bound for. She needs none, since hers is
     *behind*. For the lead.
7. **Truths 7-1020 and 7-1021 test what they say.** Three planted faults each fail both cases: the
   fore lateen taken first, the refusal naming nothing, the gale taking her last lateen. The heel
   and the seconds in the docstring are measured, not asserted.
8. **The merge drops nothing, and every count is right.** Each file's tests passed. Two stale
   lines of prose: **taken**, in `tests/test_diana.py` (twenty-six) and `tests/test_lee_ports.py`
   (thirteen files before her row).
9. **The air helper's mend is right.** One latent road: `_lain_to` dropped a `knots` given.
   **Taken:** passed through.
10. **What a player meets, new:** item 38.7 below. The engine's words, for the lead.
11. **0bc8591e:** the rename reaches every list, and her guard rows equal `heave_to_record`. One
    stale line, "the twenty-four files of the tree", in the schooner-mast guard's docstring:
    **taken**.

After the mends, those four files pass whole: 980 tests.

### 38.7 (added) More of the engine's words on her, found by the reader

I could not message the coordinating session from this session: sessions on the owner's own
computer refuse it, and opening that up wants the owner in person. So these are here for the lead
and the engine's follow-up (`…/pkg-90-words-lateen`).

1. **`get under way`** (Groix road, 12 kn), both files: "Under way on the starboard tack, under
   the jib; … full and by." With **no sail set** and 0.69 kn astern. 600 s later nothing is said
   and nothing set. Her weighing lines name the jib throughout (finding 2 of 38.5), and this is
   where they leave her.
2. **Then `heave to`:** "No head sail is set to haul to windward, nor a topsail to lay aback." It
   names sails she never has, and no order.
3. **`lie a-try`:** "She has no topsail to lie a-try under." It names nothing that serves.
4. **Her storm canvas:**
   - `set the storm canvas` says "…unbent; there is no sail on the yard. Bend one first" three
     times in one line.
   - `bend the fore small lateen` is refused, naming "shift the foresail for the small foresail".
     That shift works, but in a square rig's words ("Aloft topmen; lay out, furl and unbend",
     "Clewed up the foresail"), and she was taken aback during it in 15 kn.
   - "the small lateens" (plural) is not understood.
   - The gale's road leads her to bare poles and never offers her her storm canvas (findings 3
     and 4 of 38.5 are its refusals).

### 40. Rule 1's runs so far

- **Lint and format:** ruff clean, and every file formatted. No line of mine is over 100: the seven
  over it in `tests/test_known_truths.py` are the trunk's, unchanged.
- **The fast tests of every file her hash changes** (her own and 16 of others), with the range
  audit's, the polacre's, the tartane's, the heave-to guard's and the tack reading's: on 68ecd2eb,
  **4,196 pass, and 1 fails:** `test_truth_7_284_the_blend_adds_a_membership_and_not_a_gauge`.
  - It reads "truth 7-284's bounds are counts of CPython 3.11's instructions and calls; on another
    Python they are to be measured again": this container runs Python 3.13. It is the
    interpreter's, not her hash's.
  - The four files the reader's mends touched pass again on 9322189d: 980 tests.
- **Her slow tests:** her trials have none slow, and no passage of hers is pinned. What takes her
  in, 239 node ids, runs now:
  - the every-hull tests over her files or every file (225);
  - the berths' search at each region's port (12, which reads every hull);
  - her two cases in the heave-to guard.
- **The browser's three files** follow, her hash adding two ships' drawings: `tests/test_ship_gl.py`,
  `tests/test_harbour.py` and `tests/test_page_keys.py`. This container has Chromium.
- **The cloud:** the run on 0bc8591e is cancelled, moot beside 9322189d's.

Held, as §38 says, on the engine's follow-up.

### 41. Rule 1's runs: her slow tests and the browser's files (43e25715)

- **Her slow set, 239 node ids** (`--slow`, four workers): 236 pass and 3 fail on 9322189d. The 239 are:
  - the every-hull tests over her files or every file (225);
  - the berths' search at each of the 12 region ports, which reads every hull;
  - her two cases in the heave-to guard.
- **The three failures were the words hash's own guards over every file,** written before her
  files were on its tree. Each now reads her two (43e25715; old beside new in the tuning notes):
  - **`tests/test_lateen_gale.py`:** "no committed ship is a ship of whole lateens with no reef".
    She is that ship, the shape the gale's lateen lines were written for. The test is renamed
    `test_the_committed_ships_of_whole_lateens_with_no_reef_are_the_xebecs`, with
    `UNREEFED_LATEEN_FILES`, and reads each file both ways.
  - **`tests/test_lateen_gale.py`, `REACHED_BY_MORE_THAN_ONE_MAST`:** her two beside the
    polacre's. Her fore and main lateens are forward of her mizen.
  - **`tests/test_sweeps.py`:** "every committed ship says she carries none", where the King's
    xebec carries sixteen and says so in the words hash's words. The test is renamed
    `test_every_committed_ship_says_what_sweeps_she_carries`, with `CARRIES_SWEEPS`, and fails a
    file that lists sweeps and isn't in the table.
  - The two renames move their entries in `tests/conftest.py`'s `EVERY_HULL_TESTS`, as nudge 286
    allows for her hash.
  - With them, the three pass (31 with `tests/test_conftest_lists.py`).
  - What each protects for every other file is unchanged, and each now reads her files as well.
    They are mended tests, for the second reader's planted faults.
- **The browser's three files,** run here with Chromium, both tiers, two workers, skips reported:
  `tests/test_ship_gl.py`, `tests/test_harbour.py` and `tests/test_page_keys.py`. **122 pass,
  none skipped, none fail.**
- **The cloud:** the runs on 0bc8591e and 9322189d are cancelled, each moot beside the next. The
  push check runs on 43e25715.

**Held** on the engine's follow-up (`…/pkg-90-words-lateen`). When it is named:
1. Merge it.
2. Sail her gale day and read her words again, measuring what moves old beside new.
3. Run her changed tests and her slow set again.
4. Merge the trunk last.
5. Name.

## 2026-12-18, evening: the lead's nudge 290

### 42. Finished steps, then held

- **§39.5, the bound: accepted** as a change in how the test protects, not what. Both figures sit
  beside it in `tests/test_lateen_whole.py` and in her record, the tuning notes.
- **§39.6, one rule for every ship** (253d86f0). `GAINS_NOTHING_M` is 0.5 m for every case of the
  fill-away belayed and given again (old: `{"xebec": 0.5}`, the polacre's case unbounded).
  - The fault the test exists for, the second order begun at once, is caught on every case by time
    and by the waiting line.
  - What moves is the least gain of her ground in the second run that fails each case. Measured,
    seed 7:

| Case | Her gain | Old: fails from | New: fails from |
|---|---|---|---|
| The polacre, hove to in 12 kn | 0.20 m behind | 0.202 m | 0.702 m (planted: 0.701 passes, 0.703 fails) |
| The xebec probe, in her air of 3.89 kn | 0.15 m behind | 0.146 m | 0.646 m |
| The xebec probe, in 2.00 kn | 0.18 m ahead | fails as built | 0.321 m |

  - **The tartane has no case in this test.** Her probe has no fore lateen to shift, so the polacre's
    is the only other ship's case it changes. A tartane case added later takes the same rule.
  - Its three cases pass.
- **§38.7, the engine's words on her,** go into the one follow-up on `…/pkg-90-words-lateen`, as the
  coordinating session has sent them. I am not named before it.
- **Rule 1's browser plans,** her two drawings changing what the page is served:
  `tests/test_browser_probe.py` with its slow tests, run here with Chromium. **13 pass, none
  skipped, none fail** (4 min 13 s). With the three browser files of §41, which gave 122 passed,
  none skipped, the browser's runs are done.
- **The cloud:** the check on 43e25715 is cancelled, moot beside 253d86f0's, which runs now.

**Held** on the engine's follow-up, as §41 says.

**The push check on 253d86f0: green** (run 50387766658, the fast tier on Linux, three shards:
3,562, 3,374 and 4,379 passed; one xfailed, `test_agents`' decision 60). Windows is skipped on a
push, as the workflow has it. Its 38 skips, read on every shard and counted by file and reason:
- **30, "no browser for Playwright here"** (carried fault 145): `tests/test_harbour.py` 13,
  `tests/test_ship_gl.py` 8 and `tests/test_page_keys.py` 9. Those three files run here with
  Chromium: 122 pass, none skipped (§41).
- **8, the hull tests' base commit f5be9110 not in the cloud's shallow checkout:**
  `tests/test_hull_brig.py` 2, `_cutter` 1, `_frigate` 1, `_lugger` 1, `_schooner` 2 and `_smack`
  1. Her hash touches none of those hulls. Here, with the commit present, those six files pass
  whole: 177 pass, none skipped.

## 2026-12-19: the lead's nudge 293; the follow-up's merge prepared in scratch, held for its naming

### 43. Held on the follow-up's naming, with what it moves of hers already read

Nudge 293: I am named second, built on the engine's follow-up (`…/pkg-90-words-lateen`). Until
it is named, I prepared its merge on a scratch worktree: her head 4acbbc7f with the follow-up's
head at 12b521c5. Nothing of it is on her branch.
- **One conflict:** `tests/test_anchor_words.py`, where her xebecs' set and the follow-up's new
  test (`test_reader_4_…`) sit at one place. Both are kept, and her anchor-words test passes. The
  trial build's fourth failing pin was that file's own resolution there.
- **Three pins move, all in `tests/test_xebec.py`.** Each new line is read on her, and each order
  it names is given next:
  - **`test_her_heave_to_is_refused_in_words`:** the refusal ends "…there is no sail to bring her
    to; 'scud' runs her before the wind instead." (old: "…to bring her to.", nothing named).
    Given next, `scud` bears her up, "Scudding before it, the wind on the starboard quarter" at
    148 s, 165° off at 4.06 kn 600 s on. The test now gives it and asserts she scuds.
  - **Truths 7-1020 and 7-1021:** the refusal at her last lateen names her small lateens first:
    "…her sail room holds the small foresail, the small mainsail and the small mizen, each to be
    bent in its large one's place: 'shift the mainsail for the small mainsail' shifts it; 'take
    in the mizzen lateen' takes it in." (old: the take-in alone).
    - Given next, the shift is carried out in her own words, in 944 s (King's) and 945 s (trader):
      "Lower the yard on deck; unbend there", "Got up the small mainsail (No. 1 canvas, new) and
      bent it to the yard on deck", "Shifted the mainsail; the small mainsail bent … and furled".
    - The next refusal names the foresail's shift and still the take-in, which is then carried
      out.
- **Her two heave-to guard rows** (`tests/test_heave_to_guard.py`) move by that line alone. She
  is left 67.5° off at 6.14 and 6.16 kn, as before.
- **On the scratch merge with those moved:** her 31 and her two guard rows pass. Her slow set
  (239) with the shorten-sail, lateen-gale, sweeps, anchor-words and rig-words files: 452 pass.
- **Her gale day and words, previewed there** (to be sailed again on the named hash):
  - Every refused sail order now names one that serves. `shorten sail` (16) names the shift or the
    take-in. `heave to` (10) names `scud`. `set the storm staysails` (4): "She carries no storm
    staysails; her sail room holds the small foresail…", naming the shift. `box her off` (1)
    names `wear ship`.
  - She still ends the day under her mizzen lateen, never on her beam ends. The captain's rules
    give none of the named orders.
  - **Ready about** from a fresh breeze now reaches her, in 17 and 22 kn: "The wind 17 knots, a
    fresh breeze: shifting her lateens round their masts in stays, she is slow to come round;
    'leave the lateens in stays', given now, …".
  - **Her tack in 22 kn:** "Her head is through the wind; the mizen is let draw on the new tack"
    (old: "the head sails aback pay her off").
  - **Her weighing names her own sails:** "Cast off the gaskets of the foresail and the mainsail
    and the mizen", ending "She has paid off; right the helm, hoist away the foresail and the
    mainsail and the mizen to larboard." (old: the jib throughout).
  - So the four findings of §38.5 read mended on her in this preview.

When the follow-up is named: merge it, move those pins as above (old beside new in her record),
sail her gale day and read her words on the named hash, merge the trunk last, then Rule 1's runs,
the browser plans, the report, and name.

## 2026-12-21: the owner's trial of her (Part F, trial-5); still held for the follow-up's naming

### 44. Her tacks are measured before X-9; the owner's three notes placed

The owner sailed her on the provisional build `…/trial-5` ("Mainly, very positive, with only a
few small things"). The notes on her are in Part F on `…/pkg-90` (06c06286), and the lead has
placed them:
- **X-9: she misses stays often.** `full and by` and `trim for close hauled` leave her far off the
  wind, about 98° off the true wind as the coordinating session measured it. It is carried fault
  160, the engine's next hash, after the follow-up and before the gate. **Not mine to build, and I
  don't wait for it before naming.**
- **V-g49: her gun ports are lost under the light band** in the new view. The viewer's.
- **X-10: her sweeps.** A7, booked for after the gate.

**Plainly, so that no one reads them as her last figures:** every tack, wear and missed stays of
hers in this report and in her tests is measured **before X-9**. That includes:
- her X4 times (450, 576, 569, 965, 290, 271 and 970 s);
- her tack's end ("she lies seven points and a half off the wind with no way on her" in 15 kn,
  eight points in 17 and 22);
- her mizen in stays (eased 82 to 248 s);
- the tack-reading figures of §§24, 37 and 43.

X-9 will give them again, old beside new, in its own hash.

Held, as §43 says, for the follow-up's naming.

## 2026-12-21, later: FOR THE LEAD, BEFORE THE FOLLOW-UP MERGES: a regression in c8934de7, on her two files alone

### 45. `reduce sail` is refused her while her sheets are being trimmed

Found on 81469f95 (the follow-up c8934de7 and the trunk 8225513b merged on her branch) while
measuring §15's gale table again. It is the engine's (`freesail/orders/storm.py`), so I have not
mended it.

**What a player meets.** Under her three lateens, heeled 41° in 40 kn or 28° in 30, just after
`trim sails` (or while the watch trims of itself), `reduce sail` and `shorten sail` are refused:

> Could not shorten sail: nothing of its own is left to take in or reef, and she stands under the
> foresail, the mainsail and the mizen; the work given on the foresail and the mainsail is in hand,
> and leaves the mizen her last sail.

- That isn't so: the work in hand is `trim_lateen_sheet`, which takes no sail in.
- It lasts until a sheet is done: 90 to 240 s of the game's time (the King's 240 s in 30 kn and 90
  in 40; the trader 180 in both).
- When it lifts, her **fore** is taken in first, her main still being trimmed. X6 has the main
  first (the lead's nudge 180).

**It is new with the follow-up.** On 4acbbc7f, her branch with the words hash and without the
follow-up, the same order in the same state is accepted at once and takes in her main.

**It reaches her two files alone.** Every committed ship tried in 35 kn, `reduce sail` with a trim
just ordered beside `reduce sail` with none: only the King's xebec and the merchant xebec answer
differently. So no test of another ship could show it. Her truths 7-1020 and 7-1021 and her gale
day don't meet it, because no trim is in hand when they give the order.

**The cause.** `_in_hand` gives "the sails with work given on them", and the follow-up's rules
read every such sail as one that will be off her when the work is done. A sheet's trim is work on
a sail and leaves it standing.

**A cure tried in scratch, for the engine to take or not:** in `_in_hand`, leave out an
instance whose evolution's verb is `trim` or `brace`. With it:
- both her files take in the main at once, in 30, 35 and 40 kn;
- no other ship's answer or first sail changes;
- `tests/test_shorten_sail_refusal.py`, `tests/test_lateen_gale.py` and `tests/test_xebec.py`
  pass, both tiers (94).

**The test it wants,** which I don't commit, since it fails until the engine's mend: on each of
her files, by the wind under plain sail in 15 kn, the wind raised to 35, `trim sails`, two
seconds, `reduce sail`. It is accepted, and the work begun is `take_in_lateen` on `main.lateen`.

**The lead's to rule:** whether the follow-up waits for this, or the mend comes in a hash of its
own before the gate. Her own runs go on meanwhile.

### 46. For her naming: 81469f95, waiting on its push check alone

**The hash will be 81469f95** on `…/pkg-90-xebec`, named in the next entry when its push check is
green and its skips are read: her files with the engine's words' follow-up
(c8934de7) and, as the last act, the trunk at 8225513b. What follows it on the branch is this
report alone. **It carries §45's regression of the follow-up, on her two files.** As ruled in nudge
303 (after 301, which had put it in X-9's hash): the follow-up goes back to the engine, and the mend
comes in its next naming. X-9's hash then takes in both this hash and the new follow-up. The lead
stages X-9's hash alone, gives it one whole cloud run, and merges all three in one sitting, so she
never rests on the trunk with the fault. §15.3 says what serves meanwhile: `belay that`, then `take in
the mainsail`.

#### 46.1 Is anything of hers the shared core? (nudge 299)

Not her ship. Read from her diff against c8934de7 and 8225513b, item by item, by rule 5's list:

| What she changes | Shared core? | Why |
|---|---|---|
| `tests/conftest.py`, `EVERY_HULL_TESTS`: three names, and one comment | **Yes, by the letter** ("`tests/conftest.py`'s lists") | Three every-hull tests renamed because she is on the tree (`..._twenty_six_files_...`, `..._with_no_reef_are_the_xebecs`, `..._says_what_sweeps_she_carries`). The same three tests carry the `every_hull` mark as before. No entry is added or dropped, and no shard, marker or dealing code is touched |
| `tests/timings.csv`: rows' names | **Yes, by the letter** (how tests are dealt) | The first of those three, its 0.81 s carried across. **Corrected after nudge 311:** two more rows were stale, the fill-away's `[probe=0]` and `[probe=1]`, whose cases she renamed; carried across since (§50), with a row for her third case |
| `test_every_test_gives_a_wind_its_speed_through_the_units_function`, in `tests/test_lateen_whole.py` | **The lead's to say** ("guards") | It reads the source of every Python file under tests/ and fails if one shows a wind given knots not converted, a figure other than 0 as it stands, or a speed converted twice; what the source does not tell passes (**corrected after nudge 311,** §50: as named it failed honest code as well, and "a bare figure" was not all it caught nor all it missed). So a later hash can fail it from any test file. It changes nothing about how any other test is found, dealt, run or judged: its effect ends at its own pass or fail |
| "Gains nothing" (as named, 0.5 m for every case; since nudge 311, 0 for the two older cases and 0.25 m for her new one, §50), and the air helpers beside it (`_eased_to_her_air`, `_hove_to_in_her_air`, `_lain_to`, `_filled_and_ground`) | No | Mended tests in their own file, rule 6. No other test file imports any of them |
| Her rows and counts in the 19 other test files she changes | No | Rows. One table is read by a second file: `LOWEST_LEE_PORT`, by `tests/test_known_truths.py`, which gains her case |
| `freesail/world/ships.py` and `captains.py` | No | Rows of `DESCRIPTIONS`, her names, and `SIZE_RANK`. Nothing draws at random over them. The harbour's list of ships and a refusal's list of names grow by her three |
| Her four data files, her module, `audit-known.yaml`'s count | No | A ship, her people, her generator, and one ceiling (24 to 26) |

Time, the world's shared state, the physics, saves, checkpoints and replay, shared fixtures
(`tests/rig_fixtures.py`, `tests/fixtures`), the workflows and the dependencies: **nothing of hers
touches them.** I said "shared core" in §38.6 on the guard, conftest's names and the mended
bound together. Exactly: two renames by the letter, one guard for the lead to say, and the bound
not at all.

**Mended tests, which want two readers whatever is decided above:** the bound and its helpers, the
two renamed guards whose claim changed with her (`tests/test_lateen_gale.py`,
`tests/test_sweeps.py`), the fit's pickled keys (`tests/test_bill_marines_and_flag.py`), and the
viewer's three asserts that read `NO_HEAD_SAIL` (§16).

#### 46.2 Readers

My independent reader read 10a89a66 and 0bc8591e. Its eleven findings, and what was taken, are in
§39. **Since it read,** and so for the lead's reader: 9322189d (its findings taken: the guard
widened), 43e25715 (three every-hull guards), 253d86f0 (the bound one rule for every ship),
0cf07728 (her pins on the follow-up), and the merges.

#### 46.3 The bound, with both figures

**Put right after nudge 311** (§50). As named it was 0.5 m for every case (nudge 290), and this section left
out what my tuning notes say of it: that it is a tolerance of the game's, not the machine's.

| Case | Her gain in the half hour | Before her branch | As named | Now |
|---|---|---|---|---|
| The polacre, in her air | 0.202 m behind | 0 | 0.5 m | **0** |
| The xebec probe, in her air of 3.89 kn | 0.146 m behind | 0 | 0.5 m | **0** |
| The xebec probe in 2 kn, a new case | **0.180 m ahead** | no such case | 0.5 m | **0.25 m** |

So nothing a test protected is given up. The new case's 0.25 m is the game's tolerance: eighteen centimetres
gained in half an hour of a two-knot air, and why she gains them is not measured. The fault the test is for is
caught on every case by time and by the waiting line.

#### 46.4 What moves of hers on this hash

- **By the follow-up:** her three pins and two guard rows, old beside new in the tuning notes.
- **Her figures:** none. Her seven manoeuvres are 450, 576, 569, 965, 290, 271 and 970 s.
- **Her weighing** (Groix road, 12 kn, both files): she pays off at 1,477 s, hoists her three
  lateens, and is "Under way on the starboard tack, under the foresail and the mainsail and the
  mizen … full and by" at 1,706 s. Old: "under the jib", no sail set, going astern.
  - She is then "full and by" at 111° off the true wind and 5.1 knots, an hour on. That is X-9.
- **`lie a-try`** now names `scud`. `set the storm canvas` says it once and names the shift.

#### 46.5 Her tacks are measured before X-9

Every tack and missed stays of hers here is from before X-9 (§44). **She misses stays when tacked
from far off the wind:** 15 of 16 from about 107° off, and none of 48 from 56° to 72°, in the
owner's wind of 15 knots (the coordinating session's scratch runs, not mine). X-9 mends that, in
the engine's next hash, and gives her figures again.

#### 46.6 Rule 1's runs, on 81469f95

- **Lint and format:** ruff clean, every file of hers formatted; no CR. The generator writes 26
  files and 0 differ; `tools/check_viewer_guns.py` is clean.
- **The tests I added or changed,** fast tier: the 19 other files and her own, with truths 7-190,
  7-700 and 7-701 from `tests/test_known_truths.py`. **3,583 pass, none skipped.** The rest of that
  file runs in the push check.
- **Her slow set** (`--slow`): the every-hull tests that take her in, the berths' search at 12 ports,
  and her two heave-to guard rows. **239 pass, none skipped.** The three tests that failed on
  her branch without the follow-up, as its report has it (read at 377815e8), are among them: they
  were mended in 43e25715 (§41).
- **The browser's three files,** both tiers: **122 pass, none skipped.** **The browser plans** with
  their slow tests: **13 pass, none skipped.**
- **Her gale day, her words and her seven manoeuvres** sailed twice, on the follow-up alone and with
  the trunk in.

#### 46.7 Her pins that quote the engine's words (nudge 303, for X-9's builder)

Any of these the new follow-up moves is moved old beside new in X-9's hash. By test name:

| Test | What it quotes |
|---|---|
| `tests/test_xebec.py::test_truth_7_1020_7_1021_each_xebec_is_told_her_last_lateen_and_the_order_that_serves[xebec]`, `[merchant-xebec]` | The refusal at her last lateen, whole, twice: `XEBEC_LAST_SAIL`, and `XEBEC_LAST_SAIL_SHIFTED` after the first shift. **The likeliest to move, if `scud` is named there.** It also quotes "Took in the mainsail; brailed up to its yard.", the same of the foresail, "Shifted the mainsail; the small mainsail bent", and at the end "there is nothing in this ship it applies to." |
| `tests/test_xebec.py::test_her_heave_to_is_refused_in_words` | "She will not lie to under her lateens: there is no sail to bring her to; 'scud' runs her before the wind instead.", whole; and that `scud`, given next, scuds her |
| `tests/test_heave_to_guard.py::test_each_of_todays_files_heave_to_is_said_as_it_was[xebec]`, `[merchant-xebec]` (slow) | The same line, in `HEAVE_TO_LINES` |
| `tests/test_sweeps.py::test_every_committed_ship_says_what_sweeps_she_carries[xebec]` | Her sweeps' refusal, whole, in `CARRIES_SWEEPS`. **It moves with the mend below**, as do the other ships' cases of "her file lists none", which are the engine's |
| `tests/test_xebec.py::test_her_mizen_is_hauled_aft_in_stays_and_eased_as_her_head_crosses_the_wind` | The opening "Shifted the mizen" alone. X-9 may move its times and angles |

- **The named order in the truths:** the test gives next the last order the refusal names, by
  `tests/test_shorten_sail_refusal.py`'s `NAMED`, which wants the refusal to end "; '…' takes it in."
  If `scud` is named after it, that pattern finds nothing and the truth fails there too.
- **X-9 will move by measure, not by words:** `TACK_AND_WEAR_S` and the trader's 970 s wear, in
  `tests/test_xebec.py`.

#### 46.8 A seaman's sentence for sweeps that can't yet be worked: a suggestion

The lead's reader finds "working them is not yet in the game" and "her file lists none" out of the
world's voice. The engine mends it. Mine, for the engine to take or not:
- **A ship with sweeps:** "Her sixteen sweeps, three men to each, are kept lashed inboard this
  cruise; in a calm she lies at her drift till a wind comes."
- **A ship with none:** "She carries no sweeps." **As fitted:** "She carries no sweeps as she is now
  fitted."

It says what she has, that they won't be worked, and what she does instead, and gives no reason,
because the ready ones are untrue of her. Her people's sheet posts her soldiers "at the sweeps by
the bill", so she can't say she has no hands told off for them; and her hull's note has the sweeps
"between her ports".

## 2026-12-22: the xebec is named

### 47. Named: 81469f95

**The hash is 81469f95** on `…/pkg-90-xebec`. The commit that brings this entry holds the whole
report, and between the two only this report changes, so the lead can merge either.

**Its push check is green** (run 50917291299, the fast tier on Linux in three shards): 3,392, 3,578
and 4,396 pass, and one xfails (`test_agents`' decision 60, not hers). Windows is not run on a push. **Its 38
skips, read on every shard, have all been run here, and none is skipped here:**
- **30 for want of a browser** (carried fault 145): `tests/test_harbour.py` 13,
  `tests/test_page_keys.py` 9 and `tests/test_ship_gl.py` 8. Here, with Chromium, on this hash: 122
  pass.
- **8 for want of the commit f5be9110** in the cloud's shallow clone, in six other ships' hull
  tests, none of which her hash changes. Here, with the commit: 177 pass.

**Rule 1's other runs** are in §46.6, all passing. **The shared core,** item by item, is in §46.1.

**The trunk since 8225513b** has moved in code once: 453ba644, a lock on the chart's two caches
(carried fault 161), in `freesail/world/chart.py` and a test of its own. Her hash touches neither
file, and the trunk at 27af0b5d merges into her branch without a conflict. By the coordinating
session's word I make no new merge. X-9's hash takes it with her.

**What stands open, each placed:**
- **§45's regression of the follow-up,** on her two files: mended in the follow-up's next naming
  (nudge 303). She is merged only with it. Until then `belay that`, then `take in the mainsail` (§15.3).
- **Her tacks and missed stays** are measured before X-9 (§§44, 46.5).
- **Her pins that the new follow-up moves:** X-9's builder's, listed in §46.7.
- **Her sweeps** on A7, and **her small lateens in a gale** on A8 (§15).

I rest here until the lead writes, or a reader finds something.

## 2026-12-22: the lead's nudge 306, three musts; she is not named till the follow-up is

### 48. What I have done on it, and what waits

**81469f95 does not merge.** The lead's sailing reader sent her back. The reader is right on each point
that is mine, and I have sailed each again. My own fault in it was to quote the game's lines, and her speed
without its sign, as what she did. §15 now has her head and her way beside each line.

#### 48.1 Must 2, coming to an anchor: mended, and it was small (a51b4d6a, carried fault 181)

- **The cause:** `ComeToAnchorScript` clewed up square sails, head sails and dipping lugs as she rounded
  to, and never a whole lateen; and one square rig's line was said to every ship.
- **The mend,** in that script alone, for a ship that carries a whole lateen:
  - each whole lateen is brailed up as she rounds to, but her mizen lateen, which is kept to bring her
    head to the wind, as a ship's spanker is, and brailed up when the cable is veered;
  - she is told the sails that come in, by name, and no others. The xebec: "Brail up the foresail and the
    mainsail. Helm down for SW." The tartane: "Clew up the topsail; haul down the jib; brail up the
    mainsail." The same on the road where the lead finds too little water and she stands back.
- **It moves no ship without a whole lateen.** 21 ships in 12, 20 and 30 knots: the 45 cases of the other
  15 are the same in every line, tick, head, way and sail. The 18 of the six are old beside new in the tuning
  notes. Worst before: the trader in 30 knots let go at 4.3 knots of way under all three lateens; now at 0.1
  under her mizen.
- **No committed scenario, nation or traffic sails a whole-lateen ship,** so I expect no pinned long day to
  move. Their runs are under way.
- **Truth 7-1022** (`tests/test_xebec.py`): the six files and the brig, each line read beside her sails, her
  head and her way. On the old code the six fail and the brig passes.
- **It does not cure the dragging in 30 knots, for the lead.** Nudge 306 puts her dragging to the sail left
  set. In 20 knots it was so for the King's xebec: her anchor came home 296 m, and now 36, less than the
  frigate's 54. In 30 it is not the sail's: there the frigate, the brig and the cutter come home 1,665, 2,309 and
  2,080 m with every sail in. Hers come home further than they did, since under her lateens she forged up
  to her anchor and eased the cable: 138 to 596 m for the King's, 329 to 746 for the trader.
- **Left:** the order's first line, "Stand by to take in the light sails", told to every rig, through the runner
  and a file the library quotes; and the lugger's words, she carrying no whole lateen. For the lead to
  carry.

#### 48.2 Must 3 and the shoulds: done in §15

- **Must 3:** after the shift, `set the storm canvas` does set her small lateens (15.3). With all three set she
  goes ahead at 4.3 knots, and scuds at 9.
- **Should 1:** missed stays are in §15.4, with what serves: `wear ship`, or steering up and then `tack ship`.
- **Should 2:** her fore first, with a trim in hand, leaves her 39° off and 1.8 to 2.0 knots astern, in a steady
  30 and 40 knots as well as in the reader's gusts.
- **Should 4, on my side:** `test_her_heave_to_is_refused_in_words` took "Scudding before it" on trust, as
  `test_xebec_3` does. It now reads her head (150° off or more) and her way (ahead, 2.5 knots or more) at
  300 s.
- **Must 1's part of §15.3** says what is so on this hash: following `reduce sail` to its end leaves her going
  astern, and `scud` alone does not serve there.

#### 48.3 What waits on the follow-up's next naming

- Merge it, and move her last-lateen pins (§46.7).
- Write 15.3 and the tuning notes for what is then so.
- `test_xebec_3` to read her head and her way.
- Her gale day again, with her head and her way by the hour. Then Rule 1's runs, and name her.

#### 48.4 Two things found on the way, for the lead to place (nudge 308)

- **Mended since, §51. An anchor's own advice is accepted and then dropped,** in every ship, while she is coming to an anchor (§15.5):
  `veer cable` and `let go the small bower` wait behind it and are belayed as it ends. `ANCHOR_WORK_KEPT` in
  `freesail/evolutions/scripts.py` keeps the boat's errand, the weighing and the unmooring through that
  moment, and neither of these two. While she drags they want doing at once, and not after.
- **For fault 182, a measure for package 134's builder.** The same anchor, road, wind and 76 fathoms bring her up
  in 89 m let go from rest under bare poles, and in 595 by `come to an anchor`. So the ground of Groix road is not
  what drives her: the manner of bringing up is. I have not shown which part of it. Two to look at: she gathers 3
  to 5 knots of sternway while the cable is veered, and her helm is left steering for the wind until the furl,
  which that builder has already found to matter at Belém.

## 2026-12-22: nudges 309 and 311

### 49. Fault 185, the dropped advice: drafted and measured, held for a word on `runner.py` (given; done, §51)

**Answered: yes** (the coordinating session, and nudge 313). Done, §51.

**The question, for the coordinating session and the lead: may I change `freesail/evolutions/runner.py`?** It
is not on my row, and the engine's follow-up is changing it too (13 lines at 279b71dd, other functions). I was
asked to say first before touching even `scripts.py` outside the anchoring. Nothing of this is on the branch.

**Why it can't be done in the anchoring scripts alone.** The runner makes the order wait twice: for the ship, which
the coming-to holds (`_in_the_way`), and then for hands, since all hands are at the anchor (`_take_hands`). A
script has a say in neither.

**What I would change,** drafted in a scratch copy:
- `runner.py`, 17 lines added and none altered:
  - `_beside`, which asks a piece of work's own script whether it goes on beside another;
  - `_in_the_way` heeds it;
  - `_take_hands` gives such work its party out of the coming-to's hands, the rest going back to it the next
    second.
- `scripts.py`, the anchoring only: `_AnchorScript.goes_on_beside`, true of the three orders the game names,
  beside a coming-to, while she drags; and the three added to `ANCHOR_WORK_KEPT`.

No other script answers `goes_on_beside`, so no other work can be moved by it.

**Measured with the draft,** Groix road, 30 knots, each order given the second she is told she drags; what the best
bower came home in two hours. Left alone is also what every order came to before:

| | Left alone | `veer cable` | `back the anchor` | `let go the small bower` |
|---|---|---|---|---|
| The 36-gun frigate | 1,665 m | 958 | 1,084 | 327 |
| The King's xebec | 595 m | 215 | 288 | 185 |
| The merchant xebec | 740 m | 197 | 252 | 251 |
| The tartane | 1,413 m | 1,077 | none carried | 312 |
| The polacre | 1,198 m | 877 | 610 | 311 |
| The brig | 2,308 m | 1,983 | 1,941 | 371 |
| The cutter | 3,272 m | 2,729 | none carried | 348 |

- Each order is begun within a second, and her own coming-to goes on. **Her sails end furled in every case.**
- **"Less again" with the small bower is not so of the merchant xebec:** veering serves her better, 197 m to 251.
  The truth holds it for the frigate and the King's xebec, whom the nudge names by kind.
- `veer cable` given while she comes to and does not drag still waits, as it says, and is then done and not
  dropped. (Since nudge 322 it is belayed in words, as before, §52.)
- Truth 7-1023 and two fast guards are written: ten cases, all passing with the draft and all failing on the code as it
  is. Taking out any one of its parts fails two cases or more.

**Still to come before it could be committed:** old beside new for every test that gives one of these orders. That
trace is running.

### 50. Nudge 311, the second reading of her code and tests: done

- **The guard on a wind's speed is written again** (`_WindSpeeds` in `tests/test_lateen_whole.py`). The reader was
  right: it judged by the form a speed was written in, so it failed honest code and missed the slip by another
  name.
  - It now reads what a speed is, as far as the source shows, and **where the source does not tell, it passes.**
  - **It catches** knots not converted (by a name that says knots, a table's entry, or `ms_to_knots`), a figure other
    than 0 given as it stands or added to a speed, and a speed converted twice; by `follow`, `=`, a paired or an
    annotated assignment, `+=`, `-=` or `setattr`, and by any name bound to a wind.
  - **It passes** each honest form the nudge lists, and a `.follow` that is not a wind's.
  - **28 honest forms and 19 slips** are cases in its own tests. A failure names the file, the line, the words, what is
    wrong with them and the form that is wanted.
  - It reads the same 32 speeds in 16 files as before. The slip of nudge 235 put back is named. Over the tests of the 30
    newest branches I can see, 513 files, it fails only the old `test_lateen_whole.py`, for the old slips.
- **The two older "gains nothing" cases are held to 0 again,** and her new one carries its own bound (§46.3).
- **The small ones:** two stale rows of `tests/timings.csv` carried to their new names, with a row for the third case;
  `clr_x_m`'s note says half metres, through the generator, and her two files are the only ones that differ, by that
  line; and **"xebec" is in the lookout's rig words,** with a test on her three rows. A player's orders found her
  without it. The rules-based captain did not: chasing one, `_chase_order` asks the lookout for "the xebec", and
  not finding her gave `give chase`, which goes after the nearest stranger and perhaps not her. No committed
  scenario puts a xebec in sight, so no run of today's moves.

### 51. Fault 185 is mended, in a commit of its own (nudges 309 and 313)

- **What it is:** `runner.py` 15 lines, none of the old altered; the anchoring in `scripts.py`; truth 7-1023, three guards and the
  save's test in `tests/test_anchor.py`; and its section of the tuning notes. Three small pieces of §49's draft were not
  needed and went.
- **The truth,** as nudge 313 has it: each order the game names, given when she is told, brings her home less than
  left alone. Bands for the frigate and the King's xebec. It does not say the small bower is always best; its
  docstring says the trader is served better by veering.
- **Fourteen ships measured,** two hours each, in the tuning notes. Each of the orders a ship can take brings her
  home less than left alone, on every one.
- **A ship with no stream anchor is not told to back with it.** The tartanes, the bilander, the lugger, the cutter and the
  smack are told "The best bower is dragging: veer more cable, or let go the small bower.", and `back the anchor` is
  refused them: "she carries no stream anchor". No line to mend.

**The two proofs.**

1. **With none of these orders given, nothing moves.** 21 ships in 12 and 30 knots, 3,000 seconds of coming to an anchor each,
   compared second by second on both trees: place, head, way, drift, every sail, every anchor and its cable, every
   hand's work, and every line. **42 roads of 42 the same,** 126,000 seconds, with the ship dragging on 20 of them.
   From the smack's 8 hands to the three-decker's 877.
2. **A save with one in hand goes on the same.** Saved twenty seconds after the order, both pieces of work in hand, the
   frigate and the King's, each of the three orders: **6 of 6** loaded from the checkpoint and 6 of 6 replayed come to the
   same log as the game never saved, 25 minutes on, past the end of both. It is a test, and slow.

**What else could reach the new lines** (**corrected after nudge 322:** this looked at who asks `goes_on_beside`, and missed that
getting under way reads `ANCHOR_WORK_KEPT` too; mended, §52). Only a script with `goes_on_beside` is asked. The twelve anchor scripts have it
from their base, and it answers yes for three evolutions by name, beside `come_to_anchor` alone, while an anchor drags.
`weigh`, `heave in`, `heave short` and `lay out the kedge`, given to a ship that drags, wait their turn as before: a guard
holds it, which I wrote after a planted fault there passed unnoticed. `_in_the_way` is asked from four places and
`_take_hands` from one; for any other work each has its old answer.

**Both proofs and the table were made again on the commit itself, 209134a6,** since three small pieces went after I first
measured: the 42 roads against the old tree, and every figure of the table to the metre. Planted faults, each part taken
out or widened in turn: 2 to 14 of the 20 cases fail.

**Shipped runs and pinned days.**
- **None gives any of the three orders:** no shipped book's action, scenario, standing order or captain. The scenarios that open
  with `let go the best bower` have no coming-to in hand.
- **Traced:** the 206 test functions whose text gives one, 302 cases fast and slow, all pass, and only the new tests here
  reach the new code. **No pin moves.** (The trace was on the wider draft, which says yes wherever the commit does.)
- **The seventeen shipped books that bring a ship to an anchor, sailed on the commit,** seed 7, up to eight days each: **the new lines
  said yes in none.** Twelve come to an anchor, 14 times in all, and none drags. The other five take the ground first (§51.1).
  - None of the three orders is given after the opening `let go the best bower` that ten of them begin with.
  - So each run is the old one. I counted on the one tree, and compared both only for the five that ground: the same minute and the
    same words, and the Strait's the same log.

**The slow marks: answered, and moved.** I had marked four slow tests in `tests/test_anchor.py` itself, which the house doesn't
do. The coordinating session says to move them: they are rows of `SLOW_TESTS` in `tests/conftest.py` now, at the
head of the list, where the engine's follow-up as it stands (665ceca6) merges with no conflict. The same 13 cases are slow as before, and 35 fast.

**The push check on a3a9aea2 is green** (run 50955436545, Linux, fast tier): 11,430 pass, none fails, 1 fails as expected, 38 skipped.
- 30 of the skips want a browser, which that machine lacks: `test_harbour.py` 13, `test_page_keys.py` 9, `test_ship_gl.py` 8.
- 8 want the old commit f5be9110, which its clone lacks: the `test_hull_*` files of the brig, cutter, frigate, lugger, schooner and smack.
- The browser's files and the slow tests want running on the joined tree, before she is named.

#### 51.1 Found on the way, for the lead: five shipped books take the ground, on the trunk too

Not hers and not the mend's. Each stops at the same minute, with the same words, on the trunk at ceceea27 and on 209134a6. Seed 7:

| Book | Ship | Takes the ground | When it was made |
|---|---|---|---|
| `strait` | the frigate | 8.3 h, in the bay of Gibraltar, 3½ kn | at anchor off the Old Mole at 7.9 h |
| `falmouth-to-corunna` | the schooner | 15.6 h, off Ushant, a mile from the Keller, 8 kn; loses her fore topmast | I found no figure |
| `channel-east` | the frigate | 20.9 h, "among the islands", 2 kn | at anchor in the Great Road at 16.0 h |
| `biscay-south` | the cutter | 21.1 h, going in to Corunna, 5 kn | at anchor there at 20.7 h |
| `portugal` | the schooner | 30.8 h, the pilot aboard and warning, 6½ kn | at anchor in the road of Belém at 29.9 h |

- **They are shipped scenarios a player can choose,** each with its book. Their files say they are not a gate's and not
  pinned, and I found no test that sails one to her anchorage, so nothing said when they stopped arriving.
- **I have not looked for the cause,** nor for the hash that did it. Four of the five go aground within five hours of when they once
  anchored, so they get nearly there. "When it was made" is from the tuning notes.
- **They stay aground, or never go on:** eight days on, none of the five has come to an anchor.
- Nothing here is on my row, and I have changed nothing for it.

### 52. Nudge 322, the reading of fault 185's commit: the must, the should, and carried fault 196

Two commits beside 209134a6, so that either comes out whole.

**7a654400, the must and the should.** The reader was right on all three ships and in 12 knots; I reproduced each before mending it.
- **The cause was mine:** I had put the three orders in a set that getting under way reads as well as coming to an anchor, and §51's
  search for what could reach the new lines did not ask who read the set.
- **The mend:** `ANCHOR_WORK_KEPT` holds its old five again. The three are kept at one place, the end of her coming to an anchor, and only
  while an anchor drags.
- **Getting under way is as it was before 209134a6,** every line and every second, in the six cases I sailed on both trees: the frigate, the
  King's and the topsail schooner in 30 knots, and the frigate with each of the three orders in 12.
- **A coming-to that does not drag belays all three in words,** early or late. So `veer cable` given in an ordinary coming-to is no longer done
  after it, as 209134a6 had it: it is told that it will follow, and is then belayed, as on the trunk. My test that held the opposite is gone.
- **What the set is still for:** the second of two such orders, waiting behind the first as the coming-to ends, she dragging still. It has its test.
- **Tests:** seven cases, the lugger among them, who makes sail by a road of her own. On 209134a6 the six that get under way fail.
- **Planted faults,** on the commit: four of five are caught, each by one to six of the seven. The fifth keeps the orders as she makes sail if she drags then,
  and changes nothing: an anchor being hove in is never said to drag, and of nine more ships none was said to drag at that moment.

**7f3f1d48, carried fault 196.** It was small: `veer cable` is reckoned from what she is being given, not from what is out. The frigate in 40 knots
has 116 fathoms at once for 88, and comes home 2,600 m for 2,872. Of the ships in 30 knots only the hermaphrodite brig's figure moves, 214 to 218 m.

**The reader's three remarks.**
- **A small crew does both works with one set of hands.** I counted the smack's: her six at the anchor all go to `let go the small bower`, and her
  coming-to goes on with nobody at it for more than a minute, and ends no later (1,075 s for 1,121). The frigate's go twelve from 252. The rule that work goes on
  at its pace without hands is an old one, newly reached here.
- **"While she drags" is the game's last word,** not the anchor's motion that second. (Untrue as I wrote it, and true since nudge 335's mend: §53.) An order given after she has stopped, and before "holds
  again" is said, is begun at once; one given just after waits.
- **The comment over `ANCHOR_WORK_KEPT` stood over two things.** Each set has its own now.

**Runs, on 7f3f1d48:** every test outside `tests/test_anchor.py` whose text gives one of the three orders, with the held-work, anchor-words and
xebec files, fast and slow: **372 pass, none skipped.** `tests/test_anchor.py` and the lists' guard: 57 pass. The push check follows.

#### 52.1 Found on the way, for the lead: the trunk lets an anchor go under sail too, if the order comes later

Getting under way belays waiting work once, as she makes sail. **An order given after that waits to the end and is done under sail.** On the trunk at
ceceea27, with none of my code: the frigate in 12 knots, `get under way`, and `let go the small bower` 1,100 s after it. She is under way at 1,590 s and
the anchor is let go at 1,669 s, five sails set. 7a654400 is the same. It is nudge 322's fault by a later door, and older than fault 185. I have changed
nothing for it.

### 53. 22 December: the words' follow-up taken in, her pins moved, and she is named again

**The tree:** 2484df4a; the follow-up as named (96785262), merged clean; 7fb2ab60, her pins; 13856998, nudge 335's should; the trunk (444bfd3a), last.
The generator writes 26 files and none differs. Lint and format are clean.

#### 53.1 Every pin moved since 2484df4a

**Mine, for the passer:**

| Test | Old | New |
|---|---|---|
| `tests/test_xebec.py`, truths 7-1020 and 7-1021 (`test_truth_7_1020_7_1021_...[xebec]`, `[merchant-xebec]`): what comes in | "Took in the mainsail; ...", "Took in the foresail; ..."; her mizen left | "Took in the mainsail; ...", "Took in the mizen; ..."; her fore left |
| the same: the refusal at her last lateen | "the mizzen lateen is the last sail she has set, ... shifts it; 'take in the mizzen lateen' takes it in." | "the fore lateen is the last sail she has set, ... shifts it; 'scud' runs her before the wind under the fore lateen; 'take in the fore lateen' takes it in." |
| the same: after the first shift | "the mizzen lateen is ...; 'take in the mizzen lateen' takes it in." | "the fore lateen is ...; 'take in the fore lateen' takes it in." |
| the same: nothing set | "there is nothing in this ship it applies to." | "she has no sail set; 'scud' runs her before the wind." |
| `tests/test_sweeps.py`, `CARRIES_SWEEPS`, the King's | "She carries sixteen sweeps, three men to each, but working them is not yet in the game, and in a calm she lies at her drift as any sailing ship does." | "Her sixteen sweeps, three men to each, are kept lashed inboard this cruise; in a calm she lies at her drift till a wind comes." |
| `tests/test_lateen_whole.py`, `test_a_wear_given_up_by_a_ship_of_today_says_what_it_said`, both her files | ", nor pay off. 'Box her off' pays her head off and fills her" (which she was refused) | ", nor pay off" |

- **Added, no pin moved:** the truths read her head and her way at three places; `test_scud_named_at_her_last_lateen_runs_her_before_the_gale`, both files; and nudge 335's test.
- **Not moved:** the times of her tack and wear, her heave-to's refusal, her rounding to, and her two rows in the heave-to guard.

**The follow-up's, which came with it:** its list is in the tuning notes, under "Package 90, the words' follow-up sent back", "Pins moved, old beside new": `test_lateen_gale.py`,
`test_shorten_sail_refusal.py`, `test_sweeps.py`'s three sentences, `test_agents.py`'s size of chapter 3 (11,640 tokens → 11,750), and the one below.

**`tests/test_captain_trials.py`,** one digest since 2484df4a, the follow-up's: `TRIAL_STATION_GALE_DIGEST`, d9d5429cec85c15f → 1a2908e3c931ca17. 1,750 lines on both, two
of them changed in their text alone: the standing order's `shorten sail`, refused at 28800 and at 50040, names what she stands under and what serves. My merge moves none of the file's.

**The trunk's,** passed there: `test_heights.py`'s one sentence, and the tests that came with the credits and the outside door.

#### 53.2 Nudge 335

- **The should, taken the better way** (13856998). `_drags` asks what was last said (`World._dragging`), so "while she drags" is now the game's last word. In 24 and 26 knots of gusts I met
  the gap in all three runs that dragged: the order waited 536 to 553 s and was belayed. It is begun in a second now. A test, the frigate in 26 knots, fails on the old code.
- **The may, left:** no test for "this anchor and not another" in `_given`. In play it changes nothing. An order for the small bower's cable waits until that anchor's own cable is out,
  and the best bower's is out by then: three orders, with the condition and without it, end the same.

#### 53.3 What I was asked before naming her

- **Her last-lateen pins:** 53.1. **§15.3 is written again,** with §15.2 and §15.4 where the follow-up made them untrue.
- **`test_xebec_3` reads her head and her way:** the engine's follow-up does it (over 150° off, and ahead). Her own two files now have the like.
- **Her gale day by the hour:** §15.3, both files, before and after, and five seeds of the King's. **She sails now, where she drove astern, and the rules-based captain puts her ashore on
  three seeds of five.** That is his rules' to mend, and is for the lead to place.
- **Fault 185's ten cases:** in 53.4.
- **The trader's wear:** said in her wear's test and in §15.4, measured. The King's goes astern in it too, for 73 s in 15 knots.

#### 53.4 Rule 1's runs

On f1a6e813, whose code is 07b71d44's; each run whole, with the slow tests:

| Set | Outcome |
|---|---|
| `test_anchor.py` (fault 185's ten cases and nudge 335's in it), `test_xebec.py`, `test_held_work.py`, the slow list's guard | 152 passed, none skipped |
| Every test over every hull | 2,172 passed, none skipped |
| The browser's: `test_ship_gl.py`, `test_harbour.py`, `test_page_keys.py`, `test_page_credits.py`, and the plans (`test_browser_probe.py`) | 142 passed, none skipped |
| The gale's words, the whole lateens, the sweeps, the heave-to guard and the tack reading, on 9528fc1f, before nudge 335's mend | 1,108 passed, 4 failed: the pins of 53.1, moved since and passing |
| The same files again on this hash, with the staying, the captains, their trials (the station gale's moved digest among them) and the polacre | 1,201 passed, none skipped |
| The slow tests of the six other files whose text gives one of the anchor's three orders | 56 passed, none skipped |
| The push check, the fast tier on Linux (run 51000339526) | **red on six, the follow-up's,** and on nothing else: four rows of `test_orders.py`, the tartane's refused `heave to`, the catalogue in `test_in_world.py`. 11,482 passed, 1 expected failure, 38 skipped: 30 for want of a browser (run here, above), and 8 `test_hull_*` that want the old commit f5be9110 |

**I named her too soon.** The six were red on f1a6e813, and `tests/test_orders.py`, which holds four of them, was in a set of mine I had stopped to save time, taking it for the push
check's. Then I named her with that check still out.

#### 53.5 The follow-up's last hashes on her: 1945f697, 86819b35, 21d38e8c

Each merged clean, the trunk after it (aee92c9f the last). Nothing of hers has changed since f1a6e813: no ship file, no code, no pin.

**No order lays her to, so the new words for a ship out of her lie are never said of her.** In 30 roads (both files, 20 to 45 knots, seed 7 steady, 1 and 2 in gusts), 726 orders to lie to, given under all her lateens, under two, under
one and under none, put her on record as hove to not once. She is among the follow-up's "every other: as before". `reduce sail` nine times on each road, and three times after each of those orders, reads the same on f1a6e813,
86819b35 and 21d38e8c, line for line. The same probe on the brig does meet the new words, and does differ.

**While a lateen is coming in, her words do change, and for the better.** 21d38e8c counts on the sails that will stand when the work in hand is done. Twelve roads (both files, 20, 35 and 45 knots, steady and in gusts), ten orders
given 3, 20 and 60 s into taking in each lateen, and from head to wind as well: 504 cases. 299 tellings moved, all as her fore lateen comes in with another standing abaft it. No sail, head or way moved.

| To | Old | New |
|---|---|---|
| `heave to`, `lie a-try` | "'scud' runs her before the wind instead." | "'take in the mizzen lateen' lets her pay off, then 'scud'.", or both lateens abaft it named |
| `box her off` | "Taken aback, 'wear ship' fills her." | the same new words |

**Every order named to her in those cases, followed for 25 minutes: 926 of 927 served.** `scud`, alone or behind the sails taken in, had her 156 to 179° off at 4.1 to 10.5 knots in all 704. `wear ship` filled her in 222 of 223. The one
is the trader in 45 knots, seed 2, with gusts to 60: her fore yard carried away in the slings as she wore. The old `wear ship`, given as her fore lateen came in, left the King's going astern at 1.3 to 1.7 knots in 35 knots.

**A warning under `scud`, carried as fault 233:** with the wind dead aft the King's is told "shift the foresail" up to 1,067 times in an hour, and the shift may be refused. It was so before, it does not stop her, and it is mended after the gate.

**Run on 21d38e8c merged, the trunk last, slow tests and all:**

| Set | Outcome |
|---|---|
| `test_orders.py`, `test_tartane.py`, `test_in_world.py`, `test_xebec.py`, `test_shorten_sail_refusal.py` | 1,144 passed, none skipped |
| what the follow-up's code touches: `test_captain_trials.py` whole, `test_captains.py`, `test_lateen_gale.py`, `test_lateen_whole.py`, `test_heave_to_guard.py`, `test_lying_to.py`, `test_lying_to_canvas.py`, `test_gale.py`, `test_anchor.py`, `test_sweeps.py`, the slow list's guard | 1,032 passed, none skipped |

**The reader's M1, left:** a second case of nudge 335's test, for `let go the small bower`. All three orders go by the same line, the one case catches the old fault, and she stays as she was read.

#### 53.6 What a reader has to read since f1a6e813

**Nothing of hers.** `git diff f1a6e813 d10c969b` over her ship files, her people, `tools/ships/`, `tests/test_xebec.py`, `tests/test_anchor.py` and `runner.py` is empty. Her own commits since are this report's alone.

| On her line | What it does |
|---|---|
| 39cbde43 | merges the words' 86819b35, with 1945f697 in it: how a ship out of her lie is told she lies |
| f0c79527 | merges the trunk 9aedaa4b: documents |
| bd4ea470 | merges the words' 21d38e8c: what she is told goes by her rig, and a sail coming in no longer counts as standing. **The one that reaches her,** in words alone (§53.5). It holds the trunk 994ba99e, and so the credits, the demonstrations and the headland search |
| 86ee9118 | merges the trunk aee92c9f: the trunk's own code since, none of it hers |
| d10c969b | merges the trunk 29cde5fc: documents |

- **No merge was settled by hand:** each is, byte for byte, what git makes of its two sides.
- **The words came in whole:** in `storm.py`, `scripts.py`, `scud.yaml` and the tests of the orders, the tartane and the refusals, the change from f1a6e813 to d10c969b is the change from 96785262 to 21d38e8c.
- **So what is new is how the words fit her,** which is §53.5: her tellings old beside new, and every order named to her followed.

#### 53.7 The words' last commit on her: 11b9f969

- **What came in since d10c969b:** e28f0456 merges the words' 3978faf4, one condition in `storm.py`: a ship with yards on three masts is told that her foresail may split in the gusts, lying a-try from 40 knots on and hove to above 40. 11b9f969 merges the trunk 7c9a19eb: its
  own files, none of them hers. Each merge is, byte for byte, what git makes of its two sides.
- **It doesn't reach her, and shouldn't.** She has three masts and not one yard of the kind meant: her foresail is a lateen, and `heave to` and `lie a-try` are refused her. At 40 and 45 knots, both files, she is told the same as on d10c969b, line for line: twelve gale roads, and
  eight with a lateen coming in.
- **The control:** the frigate and the corvette, on the same roads, gain the warning lying a-try at 40 knots and hove to at 45, and not hove to at 40.
- **Run on it, slow tests and all:** `test_orders.py`, `test_xebec.py`, `test_shorten_sail_refusal.py`, `test_lateen_gale.py`, `test_gale.py`, `test_tartane.py`, `test_in_world.py`: 1,200 passed, none skipped.
- **Her rows in `test_laid_afloat.py` on a new chart:** the metres (Dartmouth 667, Morlaix 61, Lisbon 125, Oporto 623) stand in a comment, and no test holds them. What is held is where she is moved and where refused, and the counts. New heights in the western Channel may move the first two ports, and are no cause
  for Lisbon or Oporto to move. A figure or a row that moves is measured again by the rule and written old beside new with its cause. **A refusal, or a hull that grounds or drags in the truth, is a finding and not a figure to write anew.**
