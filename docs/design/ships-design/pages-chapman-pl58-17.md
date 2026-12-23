# Pages: Chapman 1768, Pl. LVIII No. 17, the Algerine xebec: her draught (December 2026)

Package 90's step 1 for the xebec, task 4 of her brief. The lead's ruling (nudge 29) is that Chapman's
9⅔ Swedish ft is probably an after draught, as the tartane's 6⅔ ft proved on her plate
(`pages-tartane.md` §4.2, §8). This note measures it forward and aft by the plate's own scale.
Facts only: the plate is public domain, measured outside the repository on the Sjöhistoriska
museet's photograph and cited by plate and record; nothing in this note copies the image.

The marks are `pages-zaz4270.md`'s. **Units**: Swedish feet (0.2969 m), with metres at Chapman's own
size ("ch m"). Nothing here is scaled to *Minorca*; §3 gives the one proportion the *Minorca* note
uses.

## 0. In brief

- **Fetched at full size, public domain**: the museum's photograph of Pl. LVIII, 6,000 × 4,258 px
  (§1).
- **Scale: 27.63 px a Swedish foot (±0.2%)**, from the S bar's thirty feet. **Check**: between the
  perpendiculars **130.04 ft against the stated 130⅓ (−0.2%)**.
- **Her load line is W1**, the heavy straight line, the top of three straight waterlines drawn 2.04
  ft apart (*judgement*, by its weight, as the tartane's H). **It is inclined to the keel's lower edge
  by 0.56°**, deeper aft: drag 1.27 ft over the perpendiculars.
- **Draughts, W1 to the keel's lower edge** (the heavy line under the station figures):

| | At the after perpendicular | At the middle | At the fore perpendicular |
|---|---|---|---|
| Swedish ft | **9.76** | 9.12 | **8.49** |
| Metres at her size | **2.90** | 2.71 | **2.52** |

- **The stated 9⅔ ft is her after draught**: 9.76 ft measured, +0.9%. The lead's ruling holds on
  her plate, as on the tartane's.

## 1. The source

| | |
|---|---|
| Record | Sjöhistoriska museet, "Ritning", Plansch LVIII of *Architectura Navalis Mercatoria* (1768): an Algerian chebeck and the Maltese galley *La Capitana*, profile and lines drawings, body plans, sterns, deck plan and sections (catalogue). https://digitaltmuseum.org/011024789752; manifest https://ems.dimu.org/api/iiif/011024789752/manifest.json, both fetched by the tartane's step 1 and copied into this cache |
| Rights | "Public domain mark (CC pdm)", credit "Photo: Sjöhistoriska museet" (read on the record page by the tartane's step 1) |
| Image measured | `0136NR46qsqW`: https://ems.dimu.org/image/0136NR46qsqW?filename=Architecturan%20LVIII.jpg&dimension=max&quality=100&dpi=300&mediatype=image/jpg, **6,000 × 4,258 px**, 23,731,054 bytes, sha256 `19247af1a06eebe0d204a631f7e90de03005987614d29748eba99c0b83899964` |
| Cache | `D:/Projects/FreeSail/reference-cache/xebec/chapman-pl58/`, fetched 2026-12-05 with a generic user agent |

**What is on the plate (read).** "Pl. LVIII" engraved at the upper right. No. 17 across the top: the
sheer, the bow to the right with a long beak to a carved end; the body plan above the sheer's middle;
two stern views (A, B); the half-breadth and deck plan under the sheer. No. 18, the galley, below. The
S, E and F scale bars at the upper left, each of thirty feet, the first foot in quarters. Station
figures run along the keel: aft 17, 16, 15, 14, 12, 10, 8, 6, 4, 2; fore B, D, F, H, K, M, N, O, P.
In the sheer:
- a dashed after perpendicular;
- a solid upright line at the stem;
- three straight waterlines, the top one heavier;
- the rudder drawn unshipped beside the post.

No line is named and no draught is marked. The photograph is turned about 1.4° on its page (the keel
slopes 0.0245 on the image).

## 2. The scale and the lines (measured)

### 2.1 The S bar

Thirty-one foot ticks found on the bar, image x 647.6 (0) to 1,476.7 (30): **27.64 px a foot** end to
end, 27.62 over feet 0 to 24 by the ticks' fit. **Taken: 27.63 (±0.2%)**; a pixel is 0.036 ft, 1.1
cm of Chapman's xebec. The E bar reads about 28.2 a foot by its last ticks, in the English foot's
ratio to the Swedish (28.37 expected; read roughly, not used).

### 2.2 The straight lines (fitted, `fitline.py`, `fitvline.py`; image px, slope dy/dx)

| Line | Slope | y at x 2,600 | rms | What it is |
|---|---|---|---|---|
| **W1** | **0.03473** | 1,492.69 | 1.20 px over x 1,100 to 4,196 | the top waterline, heaviest (5 to 6 px wide against 2 to 4): **the load line** (*judgement*) |
| W2 | 0.03446 | 1,549.42 | 1.28 | a waterline, 2.05 ft under W1 |
| W3 | 0.03391 | 1,605.09 | 1.17 | a waterline, 2.01 ft under W2 |
| Ku | 0.02405 | 1,719.41 | 1.17 | thin; the station figures stand under it: **the keel's upper edge** (*judgement*) |
| **Kl** | **0.02496** | 1,744.70 | 0.96 | heavy, under the figures: **the keel's lower edge** (*judgement*, as the tartane's) |
| K3 | 0.02338 | 1,764.11 | 1.55 (partly traced) | heavy, 0.70 ft under Kl: not identified (a false keel, or the half-breadth plan's border) |
| After perpendicular | dx/dy −0.01496 | x 795.67 at y 1,500 | 0.25 | dashed, upright from above the rail to below the keel |
| Fore perpendicular | dx/dy −0.01279 | x 4,388.24 at y 1,500 | 1.31 | solid, at the stem |

- **W1 is inclined to Kl by 0.00977 (0.56°)**, the depth growing aft. W2 and W3 lie within 0.0008
  of W1's slope, so the three are drawn parallel, with the drag.
- **The perpendiculars lean 0.6° off the keel's square**: the paper's shear, as on Pl. LVII and
  Pl. LIX. The draughts are read along each perpendicular where it crosses the lines. Read square to
  the keel instead, they differ by under 0.001 ft.
- **Between the perpendiculars**: 3,593 px along Kl, **130.04 ft**, against Chapman's 130⅓ (the 1971
  table, read in the tree: `VesselReferences-2026-10.md` §3.3): −0.2%.

## 3. The draughts (measured)

| From W1 to | The after perpendicular | The fore perpendicular | The middle (computed) |
|---|---|---|---|
| Ku (the keel's upper edge) | 8.90 ft (2.64 ch m) | 7.51 ft (2.23) | 8.21 ft |
| **Kl (the keel's lower edge)** | **9.76 ft (2.90 ch m)** | **8.49 ft (2.52)** | **9.12 ft (2.71)** |
| K3 | 10.56 ft (3.14) | 9.09 ft (2.70) | 9.83 ft |

- ±0.04 ft (±1 px on each line, the scale ±0.2%).
- **Chapman's stated 9⅔ ft fits W1 to Kl at the after perpendicular** (9.76, +0.9%). To K3 it would
  be +9%, and to Ku −8%. Chapman's table names no place (read there); JUDGEMENT, as the tartane's,
  that it is the after draught.
- **The drag is 1.27 ft over 130 ft** (0.56°).
- **W2 and W3 to Kl**: 7.69 and 5.64 ft aft, 6.45 and 4.47 ft forward.
- **For *Minorca*'s reading B** (`pages-zaz4270.md` §4.3): the mean draught to Kl over the
  stated moulded breadth, 9.12 / 25¼ = **0.361** (computed; the plate's breadth was not measured
  here). Her waterline-length to depth ratio is not used.

## 4. What the plate cannot give, and what was not done

- **The breadth** was not measured on the plate (the body plan is crowded, and the brief asks the
  draught alone). The 1971 table's 25¼ ft stands as read there.
- **Her displacement, her stations and her sections**: not measured (not asked).
- **Which keel line is the lower edge**: Kl, by the tartane note's reading of the same engraver's
  convention (the figures inside the keel's band). If K3 is the keel's lower edge, every draught is
  0.6 to 0.8 ft deeper and the stated 9⅔ fits nothing within 4%.

## 5. Method and files

In `scratchpad/p90/xebec/step1/`: `mknpy.py` (`npy/c58_*`), `crop.py`, `xprof.py`, `colprof.py`,
`hough2.py` (the search for straight lines), `fitline.py`, `fitvline.py`, `c58draught.py` (the
intersections and the draughts). Run with `py -I`; nothing run from the download folder.
