# Report: package 155, the marks and the dangers drawn

Branch `claude/pkg-155-marks-and-dangers`, from the trunk at 7a530b73, with the trunk merged at 5aa87095. The brief is `docs/dev/briefs/Brief-Package155-MarksAndDangers.md`; the pictures are in `docs/playtests/2027-01-package-155/`. "Tried" means run on this machine.

## 1. What is drawn

Counted over the chart of every region. A thing is drawn when its entry, the year, the tide and the lookout's rule let it be seen.

| Kind | In the chart | Drawn | With a form of its own | As the plain kind | Never drawn |
|---|---|---|---|---|---|
| Light | 131 | 56 | 53 | 3 | 75, not built in 1805 |
| Castle | 129 | 128 | 89 | 39 | 1, the mole of Palermo |
| Tower | 53 | 53 | 39 | 14 | |
| Church | 38 | 38 | 38 | | |
| Beacon, mill, sea mark | 15 | 9 | 9 | | 6: four moles, a whirlpool, a rock held as a mark |
| Rock | 152 | 71 | 52 | 19 | 81 that no tide uncovers |
| Ledge | 75 | 24 | 11 | 13 | 51 that no tide uncovers |
| Drying rock or sand | 18 | 10 | 9 | 1 | 8 that no tide uncovers |
| Isle the grid lacks | 27 | 27 | | 27 | |

A form of its own is chosen and fitted for that entry; some forms serve several entries (a parish church, a bastioned citadel) with other proportions, stone and roofs. The plain kinds are a square castle, a round watch-tower, a round light-house, a low rock, a ledge of low heads, a small isle; `viewer_marks.plain` answers for any entry. The form, the colour and the count are the entry's or its source's words where these give them. **The proportions, and the form where the words give only "a light" or "a castle", are my judgement and what I know of the buildings, and were checked against no plan or view.** The owner and the chart session may know better of any one of them.

The first count I sent the lead, 89 dangers that never uncover, was wrong: I had counted only those with a negative figure. By each place's own lowest tide it is 140.

**By night** a light that burned is a glow as the entry has it: fixed; St Agnes turning once in a minute; the three of the Casquets and of the Goodwin, the two of the Lizard and of la Heve, the two fires of Chassiron, one over the other; an open fire never quite still. Its tower, and any building, shows dark as far as land is seen by night.

**A stopgap, by night (carried fault 647).** The view's reader found at a1a73849 that on a dark night a light was drawn shining through a hill: the lookout's rule asks nothing of the land between, and with no moon no land is drawn past a mile to hide the light. So a light is served no farther than land is drawn: a mile, a league under a moon. Beyond that the view shows none, though the lookout calls it and it may stand in the open sea. When `Chart.in_sight` asks the land, `_LIGHTS_TO_THEIR_RANGE` in `viewer_marks.py` is set true and then taken out.

## 2. How it is built

- `freesail/api/viewer_marks.py` (new): what is in sight, and the serving of it. By day and for the lights it asks `Chart.in_sight`, the lookout's own rule (the lights under the stopgap above); for buildings by night it gives that rule the coast's distance (`land_seen_nm`).
- `freesail/api/viewer_models.py` (new): the models and the tables of which entry has which.
- `client/marks.js` (new): lays the solids into the coast's own mesh, so that they are lit, hazed, turned and curved with the land, in its one draw; and gives the lights as glows.
- `tests/test_marks_in_sight.py` (new).

**What the page is told:** for each thing a place from her in whole metres, a turn, and solids. No name, id, kind or degree (asserted). Two things to know. A model's shape can itself tell a reader who knows the coast which light it is, as it does the eye; within a mile and a half small parts are served, beyond it not. And what stands behind a hill is served, and hidden only by the drawing of the land, as the lookout's rule knows nothing yet of the land between (package 154's ground).

### The lines of shared files touched

| File | What |
|---|---|
| `client/shipgl.js`, `coastMeshOf` | three lines added before `var frame = [];` |
| `client/shipgl.js`, `render` | one line changed: the flashes' `.slice()` is now `.concat(... glowsOf(opts, heel) ...)` |
| `client/index.html`, `client/painter.html` | one script line each, after `shipgl.js`'s |
| `freesail/api/viewer_coast.py` | the import; `Ground` has a last field, `sights`; `what_is_asked` fills it; `coast_from` adds the key `marks` where there are any; the module's words |
| `tools/checkpoint_names.py` | three lines: my three classes named among the page's figures, never in the World |
| `tests/test_coast_in_sight.py`, `tests/test_view_payload.py` | the coast's keys admit `marks`; every other line of those two tests stands, and the new key passes them |

The two tests, old beside new. In both the old line was `set(served) == {"tick", "rings"}` and the new is `set(served) == {"tick", "rings", "marks"}`. What the two protect is then asked of the whole answer as before, by their own lines, unchanged: no key beginning with a latitude, a longitude, a degree, a box, a compass point or a name, and no entry's id. The first run failed on my own word `box` for a solid, and I changed the word and not the test. `test_what_is_served_names_nothing` asks the same and more of `marks` alone.

**Where this meets the frigate's builder** (`claude/pkg-135-frigate`, read and not merged). Its plan offers a mark the road `view.others` with a mesh by `laidStanding`, which is not on the trunk today, so I kept my two hooks. They already come to the same: the marks go in the coast's mesh, which is one of `view.others`, and so have the sun's light, the haze and the earth's curve. They cast no shadow and take none of her own sun's map, being outside it. The two of us meet in `coastMeshOf`'s end and in `render`'s line of the flashes, and nowhere else that I saw.

**Towns** are not drawn. I judge a town simple to suggest well with what is here (a score of roofs and the spire below its castle); I have built none and have no picture of one.

Nothing of the ship's own drawing, the physics, the saves, the consent, the seats or the chart's data is touched.

## 3. What it costs

Measured at the three anchorages with the most in sight (St Mary's road 11, the Downs 9, St Mary's Sound 9), 1,280 by 720, in a browser that draws by the processor and has no graphics card.

| | Without the marks | With them |
|---|---|---|
| Faces | 14,900 to 25,800 | 3,900 to 4,700 more |
| A frame, drawn and read back | 22.4 to 25.9 ms | 22.9 to 25.4 ms: no difference to be told from the noise |
| Laying the mesh, once an ask | 16 to 32 ms | 18 to 36 ms |
| The server's reading, once an ask | 126 to 210 ms | 122 to 212 ms: none to be told |
| The answer's size | 110 to 212 kB | 10 to 14 kB more |

The dearest single model is held under 6,000 faces by a test. Not measured: a real graphics card, or the owner's machine.

## 4. Choices that are the owner's to overturn

1. Rocks and ledges are not drawn by night, even close aboard, since the lookout sees none; buildings are.
2. True size: nothing is made larger than it is. A light by night is the exception, a point to the eye at any distance: it is drawn as a small star, larger the nearer she is within its range.
3. Of a cluster, only the head at the entry's own place is the chart's. The others are drawn close about it, within the entry's extent and never over 120 m from it, because their places are not in the data.
4. Where the land is drawn lower than a building stands, a plain rounded rise is put under it, as the stand-in raises a headland.
5. A rock of one game is the same rock in every game.

## 5. For the chart session

Nothing of the data is changed. What I found wanting or odd:

- **The top stands below the built ground, or within six metres of it** (height, ground): Mawnan church 60, 74; St Mawes 25, 31; Falmouth church 30, 41; Star Castle 40, 38; the church of Bas 25, 22; the Taureau 15, 10; St Pol de Léon 55, 51; Kingswear 15, 12; Stoke Fleming church 90, 91; the Podadera 90, 91. Each is drawn on the ground at its least height, so its top is above its entry's.
- **The top stands more than 45 m over the built ground:** the Lizard lights 70, 6; Rame church 110, 5; Maker 130, 69; the Stiff 85, 6; the Galeras 200, 52. The place or the height is off.
- **The place lies on no built land:** the mill on Peninnis, St Martin's daymark, St Matthew's light, the chapel of St Pol on Bas, Dartmouth castle, Fort Navidad; and the Eddystone and the Longships, which I give a rock of their own.
- **Two figures that do not agree, height and drying:** the Black Rock of Falmouth 2 and 3; the Wolf 2 and 4.5 (its own words have it covered at high water, and its kind and height have it always standing, so at high water it is drawn a hand's breadth above); the Seven Stones 1 and 2.5; the Crow Rock 2 and 4; the Manacles 3 and 2 and the Porcelli of Milazzo 3 and 2, which may be one head and the rest.
- **Undrawn for want of a figure:** the New and Old Moles of Genoa, the Old and New Moles of Gibraltar, the mole of Palermo (a direction, and for most a length); the Roche Piguet (its head against the tide).
- **Standing rocks with no extent,** their breadth therefore judged: Gull rock, Gwineas, Shagstone, Gear, the Brisons, Nut Rock, Great Minalto, Great Mincarlo, la Helle, le Coq, la Parquette, le Mengam, Toulinguet, Ar Men, la Lavandière, la Pierre Blanche, la Vieille, the Blackstone, the Thatcher, Old Harry, the Needles, Ortac, les Etacs, la Corbière, la Conchée, le Grand Jardin, la Teignouse, la Pierre Percée, the Aguillones, the Brothers, the Barrettini.
- **Lights whose burning in 1805 their own entries leave open:** St Valery, Dieppe, the convent of Cape St Vincent, the mole of Malaga. All four are drawn lit, as the data has them.
- **Heights** are in every entry; 28 of the buildings' are marked as judgement in their own sources.

## 6. What ran

On the tree joined with the trunk at 5aa87095, Linux, with the machine's own Chromium; nothing skipped, nothing failed:

| Files | Passed |
|---|---|
| The marks, the coast, the view's payload, the look that changes nothing, the checkpoint rulings | 85 |
| The painter, the picture, the deck's places, the seaway, the scene | 155 |
| The ship's view: the other `test_ship_gl` files | 193 |
| The slow tests of six of these files (coast, payload, picture, window, painter, deck's places) | 14 |

Before the trunk was merged, and not again since: the pins, the workflows, the chart, the pictures and the checkpoint, 115 passed. Lint and format clean.

Not run: the whole suite; the slow tests of the `test_ship_gl` files and of the seaway (their fast ones ran); the pace tests; the browser plans; anything on Windows; the page in a player's own browser with a graphics card. The live page was not opened by hand: the pictures are the painter's, which draws by the same code, and the page's own hooks are reached by the browser tests above.

### The successor of a1a73849

On a1a73849 itself, after it was named: the slow tests of every `test_ship_gl` file and the seaway, without the pace tests, 102 passed.

What the successor changes is the stopgap by night (section 1), in `viewer_marks.py` alone, with its tests. The trial of a town, 303f5706, lies between the two in the branch's history and is taken back out whole: after it the tree was a1a73849's again, byte for byte.

Tried with the painter at the reader's two places, 27 June 1805, 23:30: in Mount's Bay, and 1.8 miles east of the Lizard. With lights served to their range, the Longships and the Lizard's lights are drawn through the land. With the stopgap nothing is drawn.

On the successor, fast and slow tests without the pace tests, 205 passed and none failed: the marks, the coast, the payload, the look that changes nothing and the checkpoint rulings (105); the picture, the painter and the scene (100).
