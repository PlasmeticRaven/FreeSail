# The xebec's step 1: what the measuring changes in her design (December 2026)

Each figure of `docs/design/Design-Ship-Xebec.md` (at the package's branch, 014e6626) that her step 1
moves or settles, old beside new, with its reason and its note. **Nothing here is written into the
design**: the brief forbids writing to the repository, and the load line (rows 2 to 6) is the
owner's to choose first. The notes:
- `pages-zaz4270.md` (**Pg**), *Minorca* and Forfait's Table IV;
- `pages-chapman-pl58-17.md` (**Ch**), Chapman's xebec.

**The one cause behind rows 1 to 6.** The sheet draws no load line (Pg §4.1). The design judged her
water, draught, displacement and deck from the type's words ahead of the sheet. The sheet, read, is a
British man-of-war's hull: 22 ft of side, a lower deck under a gun deck. Its period rules put her line
4 to 5 ft higher than the type's words would (Pg §4.3). The figures for readings B and C are in Pg
§4.3 beside A's.

## 1. The hull blocks (§2.1)

| # | Design §2.1 | Old | New (reading A, the pick; the owner's decision) | Reason (note) |
|---|---|---|---|---|
| 1 | Length on the lower deck | 96 ft 9 in, 29.49 m, read | **stands**: 96.83 ft measured between the rabbets (+0.08%) | the scale's check (Pg §3.2) |
| 2 | `length_waterline_m` | 28.5 m (JUDGEMENT: the beak and the stern platform overhang her water) | **30.13 m**, the post's after face to the stem's fore face; 31.66 m to the knee. B 29.82; C 29.70 | The stem is upright above 3.3 m and the post rakes 11.7° aft, so her water is longer than her deck between the rabbets. The overhangs are short: a knee to a scroll 2.68 m before the stem, and a stern 2.1 m beyond the post at the water (Pg §5.2, §5.3, §4.3). Measured, on a judged line |
| 3 | `draught_m` | 3.0 m (JUDGEMENT, "shallow draught"; Chapman's 9⅔ ft) | **4.45 m** to the keel's lower edge, level (JUDGEMENT: Steel's five-eighths and his sloops' sill height on her own sheet). B 3.32; C 3.00 | No load line drawn (Pg §4.1, §4.3) |
| 4 | `displacement_kg` | about 330 t (Cb 0.42) | **about 700 t** with keel and 3 in of plank (664 t moulded). B about 437 (407); C about 365 (337) | Her ten traced sections, checked within 1% against the half-breadth plan (Pg §4.2). **The design's 330 t is her moulded lines at C**, within 2% |
| 5 | `gm_m` | about 1.0 m (JUDGEMENT) | **stands as JUDGEMENT**. KM measured above the keel's lower edge: 5.00 m (A), 5.37 (B), 5.51 (C) | KG is the generator's (Pg §4.3) |
| 6 | `deck_height_m` | about 1.2 m ("very low-built"; "measured at step 1") | **1.06 m**: the gun deck at side at its lowest, the faint line under the ports (*judgement* on the line). B 2.18; C 2.51 | Pg §5.1 |
| 7 | Depth in the hold | 3.05 m (10 ft), read | **stands**: the lower deck (dashed) 10.83 ft above the base, about 9.9 to 10.2 ft above the ceiling | a weak check (Pg §2.2) |
| 8 | `lateral_area_m2` | the generator's rule (not stated) | **131.7 m²** to the keel's lower edge and the knee, the rudder left out (129.2 to the stem); B 96.9; C 87.1. The rule's 0.85 gives 114 m² on A | Pg §4.3; the drawn hulls' method (`pages-diana.md` §5.6) |
| 9 | (her coefficients) | Cb 0.42 | Cb 0.56, Cw 0.84 on A; 0.45 and 0.75 on C | Pg §4.2 |

## 2. Her shape and profile (§3.1 to §3.3, §7.2, §11)

| # | Design | Old | New | Reason (note) |
|---|---|---|---|---|
| 10 | §3.1, the lines | S† once ZAZ4270 is read | **read: S†** for the sheer, the ports, the half-breadths and the body plan (Pg §5, §6); **the load line JUDGEMENT** (no line drawn) | Pg §4.1 |
| 11 | §3.1 and §4.1, the beak and the boomkin | Forfait's éperon 0.187 L "(6.8 to 7.1 m on the *Caméléon*)" as the check; the boomkin "short and nearly level on the beak", to its end | **The plan's head is a knee to a scroll, 2.68 m before the stem's fore face** (1.50 m at A's water). **A spar is drawn through the head, steeved about 26°**, 0.54 m thick at the stem, its carved end 3.8 m before the stem (a bowsprit or the boomkin: *judgement*). Forfait's éperon reads **22 pieds, 7.15 m** on the *Caméléon*, **5.51 m** on her length | Pg §5.2, §7. The OCR's "21 or 22" is 22 |
| 12 | §3.2, the beak | "a long pointed beak forward in place of a head and bowsprit, the fore lateen's tack at its end" | the plan does not draw one (row 11). The design's figure for the tack's place is the builder's: the scroll's end (+17.77 m) or Forfait's 5.51 m beyond the stem, JUDGEMENT | Pg §5.2 |
| 13 | §3.2, the stern | "a railed platform at the stern running out well abaft the counter" | **The plan draws a raked square stern with a quarter gallery of three lights and no railed platform**; the taffrail 2.08 m abaft the post's after face at A's water, about 9.09 m above the base | Pg §5.3 |
| 14 | §3.2, §11 item 5, the sweep ports | "a small sweep port between each pair (Willaumez; drawn by the viewer)" | **none drawn on the plan** (read). The design's sweep ports stand on Willaumez as JUDGEMENT for her, or go with the plan: the owner's or the lead's | Pg §5.4 |
| 15 | §3.2, the figurehead | "a scroll, then" | **a scroll** (read) | Pg §5.2 |
| 16 | §7.2 item 2, `ports_m.upper` | nine triples "from *Minorca*'s sheet" | **nine a side, measured**: x −12.41 to +10.76 m, sills 1.55 to 1.89 m above A's water, half-breadths 3.43 to 4.46 m (Pg §6.2) | Pg §5.4 |
| 17 | §7.2 item 3, `port_size_m.upper` | about [0.60, 0.55] (JUDGEMENT) | **[0.61, 0.59]** | Pg §5.4 |
| 18 | §7.1, the pedreros | 20 on the rail, 10 a side | **stands**: the rails carry twenty posts, twelve aft and eight forward (*judgement*: the swivels' stocks) | Pg §5.4 |
| 19 | (§10's glass) "nine ports a side" | | **stands** | Pg §5.4 |
| 20 | `wales_m` | "from §3's measuring" | **not drawn**: no band of two lines a wale's breadth apart. JUDGEMENT for the builder: between the two heights of breadth (0.15 to 1.02 m and −0.57 to 0.41 m above A's water) | Pg §5.1 |
| 21 | §1.3, the masts' places "within the plan's measuring error" | Forfait's: the main at the middle, the fore and mizen 12.00 m before and abaft | **The plan marks three masts** (*judgement* on the dashed lines with crosses), in the plan frame (m forward of the lower deck's middle): the mizen −9.66, the main −2.62, the fore +11.47. So the fore is 14.09 m before the main and the mizen 7.04 m abaft it. **The owner's choice** (the report) | Pg §5.6 |

## 3. Forfait's Table IV, read on the page image (§4.1, §4.2; Xeb §3.2)

| # | Design / Xeb | Old | New | Reason (note) |
|---|---|---|---|---|
| 22 | §4.1, the masts' ratios | 2.533, 2.300, 1.333 B; places 0.407 L | **stand**: read on p. 136 (leaf n181) | Pg §7 |
| 23 | §4.1 `fore.mast` rake | 7° forward (JUDGEMENT until the table's rake is read) | **7.13° forward**: 18 lignes a pied | Pg §7: the unit is printed |
| 24 | §4.1 `main.mast` rake | 1° aft (JUDGEMENT; Steel's "nearly upright") | **6.34° aft**: 16 lignes a pied. Steel's word and the table disagree; the plan draws the main upright (row 21) | Pg §7, §5.6 |
| 25 | §4.1 `mizzen.mast` rake | 3° aft (JUDGEMENT) | **6.34° aft**: 16 lignes a pied | Pg §7 |
| 26 | §4.2 `mizzen.yard` | 13.51 m (0.458 L, "the table's figure to be read") | **13.74 m (0.466 L, 55 pieds)**; diameter 6 pouces, ends 2 pieds | The OCR set column 2's square main topsail yard (0.458, 54 pieds) beside the mizen (Pg §7) |
| 27 | §4.2 main and fore yards | 1.017 L, 0.915 L | **stand** (120 and 108 pieds, diameters 11½ and 10½ pouces; ends 4 and 1¼, and 4 pieds) | Pg §7 |
| 28 | §4.2, "the total" | about 400 m² (JUDGEMENT), checked against 7,408 square pieds scaled by her length squared (463 m²) | **The table's ratio is to the length × the breadth: 2.093, so 574 m² on her particulars** (567 on the moulded breadth). The 7,408 are column 1's, the all-lateen rig | Pg §7 |
| 29 | §4.2 `fore.lateen`, "cut at step 1 from the corners" | about 160 m² (JUDGEMENT) | **not cut**: the page gives no corner; it waits for `lateen.py` on the read spars. 160 m² stays JUDGEMENT | Pg §7 |
| 30 | Xeb §3.2, column 3 | "le même, n'ayant que l'artimon en voilure latine" (OCR) | the page reads "n'ayant que l'avan[t] ..." (cut by the scan's edge); its yards are a lateen fore and mizen, the main square | Pg §7 |
| 31 | Xeb §3.2, the centre of effort | not given | 0.011 L before the middle; height 1.656 B (49 pi 8 po 4 li; 15.40 m on her breadth, the datum not stated) | Pg §7 |

## 4. Other figures

| # | Where | Old | New | Reason |
|---|---|---|---|---|
| 32 | §2.1's draught row; Xeb §2.2 | Chapman's 9⅔ Swedish ft "probably an after draught" (the lead's ruling, nudge 29), to be measured | **measured: 9.76 ft at the after perpendicular (+0.9% on 9⅔), 8.49 ft at the fore, 9.12 at the middle; drag 0.56°** (2.90, 2.52 and 2.71 m at Chapman's size). The ruling holds | Ch §3 |
| 33 | Xeb §0.3, the warrant | 10 November 1777 | **18 November 1777** (read on the large image) | Pg §2.1 |
| 34 | §2.2, *Minorca*'s row | 29.49 × 9.30 m, depth 3.05 | stands; add her draught as chosen (row 3) | |
| 35 | §18.3 item 6a, *Gitano*'s draught | to seek at step 1 | **sought, not reached**: the Biblioteca Virtual de Defensa answered every request with its maintenance page (2026-12-05, from about 12:45 to 13:41 UTC). No other server found holds the draught; the report lists every address tried | the report |
