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

**What a light is served with.** How bright it looks from where she is, to a tenth (its distance against its range, both left out), and its place. Within the drawn land its tower is served too, and the light's place is the tower's, in whole metres, as by day. Seen without its tower, which the stopgap now forbids, it is served on its bearing to a tenth of a degree, because two lights coming in one are told apart by about that, and at 24 km, the same for every such light and beyond all land drawn by night. It is raised so as to be seen at its true height over the horizon. Its distance is left out.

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
4. Where the land is drawn lower than a building stands, a rise is made under it: uneven, with spurs and hollows, in the colour of the land about it (the built land's where any lies within 300 m, else the stand-in's, and flat as that is). 92 buildings of the whole chart stand on one, near to; 83 of them where no height is built about them. I kept the rise, and did not carry the mark lower, because the height a mark is seen at is what a pilot knows it by. The rise is level under all that stands on it, by the thing's own plan and not a circle about it (the view's reader on 9853d001: Dover's end towers stood on air). **It ends where the drawn land ends, in a cliff** (`_ground_the_rise`). Until then 30 of the 92 ran out partly over what the chart has as sea, the Needles light's over 72 parts in the hundred of its ground.
5. A rock of one game is the same rock in every game.

### A mark whose own foot is in water the coast draws as sea

- **Its place is on land and the water is near** (the Needles light, whose nearest water is some 33 m off): the rise ends at the shore and the light stands on the cliff's top, at its own place.
- **Its place is on land and a part of it reaches past the shore** (close to: Ischia, Scylla, the Acho, Porto Longone, Fort Chambray): the rise goes on under that part and no farther, in a cliff. That is the one raised ground left over water.
- **Its very place is in water**, 48 of 284 close to: a rock of its own under it (the Eddystone, the Casquets, the sea forts), or a low plain rock, its walls down to the water; or, where its height is more than such a building can be, a rock as high as it wants, made as broad as it is. Farther off the coast is drawn in coarser cells, and more places fall so: Scylla at half a mile. Such a rock runs out past the building by some four to six parts in ten, and is not cut at any shore, there being none.

The 48, for the chart session: the Eddystone, the Longships, the Casquets, Castle Cornet, Brehon, Barfleur, the Owers and the Goodwin light vessels, San Anton, Monte Real, São Miguel o Anjo, Carvoeiro, the Bugio and its light, the convent of St Vincent and its light, San García, the mole light of Malaga, Espalmador, the Golden Farm, the lighthouse battery of Algiers, Port Vendres light, Fort Brescou, the Tour de Bouc, Marseilles light, Balaguier, Eguillette, the Grosse Tour, Bregançon, Ste Marguerite, St Hospice, Leghorn light, Meloria, Forte Falcone, Aleria, Ajaccio, Mortella, Fornali, Longo Sardo, the Castel dell' Ovo, St Elmo of Malta, Fort Manoel, the citadel and the light of Messina, the Faro light, Torre Cavallo, the Colombaia and its light. Many truly stand on rocks or shores less than the chart's cell.

## 5. For the chart session

Nothing of the data is changed. What I found wanting or odd:

- **The top stands below the built ground, or within six metres of it** (height, ground): Mawnan church 60, 74; St Mawes 25, 31; Falmouth church 30, 41; Star Castle 40, 38; the church of Bas 25, 22; the Taureau 15, 10; St Pol de Léon 55, 51; Kingswear 15, 12; Stoke Fleming church 90, 91; the Podadera 90, 91. Each is drawn on the ground at its least height, so its top is above its entry's.
- **The top stands more than 45 m over the built ground:** the Lizard lights 70, 6; Rame church 110, 5; Maker 130, 69; the Stiff 85, 6; the Galeras 200, 52. The place or the height is off.
- **The place lies on no built land:** the mill on Peninnis, St Martin's daymark, St Matthew's light, the chapel of St Pol on Bas, Dartmouth castle, Fort Navidad; and the Eddystone and the Longships, which I give a rock of their own.
- **Rocks that lie under land the coast draws** (head, and the land over it, m, at the datum), so that the lookout has a rock and the picture flat ground. I have not drawn them higher than they are. On built land: le Coq 2, 49; la Pierre Blanche 1, 10. On the stand-in, 6 m but where said: Kimmeridge ledges 1, the Paternosters 5, les Dirouilles 3, the Violet Bank 2, le Grand Jardin 2, the Mixon 0.5, the North Goodwin 2, the Goodwin about Trinity bay 1, the Callipers 2, la Galère 1, the Amfar 1, the Penmarch rocks 2, les Truies 1, the Quiberon ledge 1, la Teignouse 3 (3), the Cardinals 4, le Four of the Croisic 1 (2.8), the Cordouan rocks, the Rota rocks, los Cochinos, las Puercas, the Pulpera, the Gaiola (7.3), the reef of Djidjelli 1, the Pitons bank. The Goodwins as a six-metre shore is the oddest of them.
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

The successor answers the view's reader's verdict on it (`reader/VERDICT-68.md`), in two commits that go straight up from a1a73849, without the trial of a town (303f5706, on another line of this branch):

1. The must: by night no light beyond the land that is drawn (section 1, the stopgap).
2. The reader's should by night: no range served with a light, and its place no finer than the eye has it (section 1).
3. The look: the made rises (section 4, 4), and the rocks that lie under drawn land listed (section 5).

It touches `viewer_marks.py`, `client/marks.js`, their tests, this report and the pictures, and no shared file.

Tried with the painter at the reader's two places, 27 June 1805, 23:30: in Mount's Bay, and 1.8 miles east of the Lizard. With lights served to their range, the Longships and the Lizard's lights are drawn through the land. With the stopgap nothing is drawn. Section 3's costs were not measured again: a made rise is at most 544 faces, where the old one was some 250.

On the successor, Linux, none failed:

| Files | Passed |
|---|---|
| The marks, the coast, the payload, the look that changes nothing, the checkpoint rulings; fast and slow, no pace | 107 |
| The picture, the painter, the scene; fast and slow, no pace | 100 |
| The other `test_ship_gl` files and the seaway; fast only | 217 |

Not run on it: the slow tests of that last row, the deck's places, the whole suite, pace, the browser plans, Windows.

### Above 9f57a258: the rises and the water

Three things: a rise ends at the drawn shore; it is level by the building's own plan, its brow uneven beyond that; and the rock that a thing stands on high, where no land is drawn, is as broad as the thing (Scylla's castle hung past its own at half a mile, the same fault as Dover's in another place). Pictures `shore-1` to `shore-6`, and `deck-19` again. Serving a mark with a rise takes the server at most 26 ms close to, and a mark 0.7 ms in the middle of them; 284 timed.

`test_no_rise_is_raised_over_water` puts every building of the chart at its own place on the coast as drawn near to; with the shore left out it fails in each of its four parts. It tries the near coast alone, not the coarser cells farther off.

On it, Linux, none failed, 430: the marks, the coast, the payload, the look that changes nothing and the checkpoint rulings, fast and slow (113); the picture, the painter and the scene, fast and slow (100); the other `test_ship_gl` files and the seaway, fast only (217). Not run: the slow tests of those last, the deck's places, the whole suite, pace, the browser plans, Windows.
