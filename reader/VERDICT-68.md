# VERDICT-68: a1a73849, package 155, the marks and the dangers drawn

`claude/pkg-155-marks-and-dangers`, read whole. 1 January 2027, Python 3.11.18, Linux, Chromium without a graphics card. "Tried" means drawn by the server's painter or at the live page from places I chose.

**NOT YET on a1a73849a1ca2adfdccc359ba1928def1f69934d: one must.** By day it is good, and I have nothing against its going in by day.

## THE MUST: on a dark night a light is drawn shining through a hill (TRIED)
The report says that what stands behind a hill is hidden by the drawing. By day that is so, and under a moon. With no moon, land is drawn only to a mile and a light to its range, so beyond the mile nothing is there to hide it. 27 June 1805, 23:30:
- **Mount's Bay,** 50.085 N 5.50 W: the Longships light, 9.6 miles off, through the Land's End, which stands 103 m over the line even from her masthead. By day from there, land and no light.
- **East of the Lizard,** 1.8 miles, 49.9737 N 5.1624 W: both its lights through its own cliff. By day, and on a moonlit night, the same picture hides them.
- In Carrick Road and off St Mary's the land is within the mile and hides them.

**Whose:** `Chart.in_sight` asks nothing of the land between, and the trunk's lookout says "a light ... bearing W by S" in Mount's Bay already. So the mend belongs with package 154's land, and then the word and the picture agree. Failing that, this package can leave out a light that the day's land would hide.

## The builder's first three things, weighed
1. **Behind a hill, served and hidden only by the drawing.** By night, the must. By day the page's data has it and the picture has not: a should, package 154's by the same rule.
2. **A model's shape tells a reader of the data which light it is.** By day, right: the eye has the shape. **By night, a should:** each light is served with `range_m`, its chart's own range (18 or 20 miles in metres), and its place to the metre, where the lookout says "a light" and a bearing. The range all but names it, and two lights so placed give her position. Serve how bright it is, and a distance no finer than the eye's.
3. **The further heads of a cluster near the first:** right; they are never the chart's claim.

## True
- **In sight:** at eighteen places drawn by lot, every season and hour, all that is served by day is the lookout's own. By night the buildings within a mile are more than the lookout names, by the coast's rule, as the land they stand on is: right. No rock by night, none under water.
- **The tide (St Malo, 8.8 m to 2.5 m; Golfe Juan, 0.6 to 0.4):** the Pierre de Rance stays hidden at both, as its figure has it. What always stands keeps one height over the water at every tide, as the coast does: a two-metre head is two metres at low water, and all weed.
- **1805:** the words of every building and light drawn: none is of a later date by its own entry. The three-storeyed Cordouan, St Malo without its later spire and Brehon as a pyramid are right.

## The look
- **The made rises are the ugly thing:** a smooth pale dome under St Martin's daymark, the mill on Peninnis, the Needles light and Dover castle, in another colour than the land beside it (Galeras too). Of the 281 things I counted, 48 stand on one, the highest over 100 m. The land's own colour and a rougher shape would mend most of it.
- **Rocks under the land:** eleven of the same 281 stand lower than the stand-in land drawn over them (le Grand Jardin, le Coq, the Cardinals, the Penmarch rocks), so the lookout has a rock and the picture flat ground.
- The rest I like: the Eddystone, the Casquets, the light vessels, the rocks and la Conchée are in scale from a deck, and nothing floats (wrong of Dover: VERDICT-69).

## Did it break the view (TRIED at the live page)
No. From dusk to dark off the Lizard, into the launch and back, the lights stay where they should in her own axes, the coast is asked as before, and no error. 8 to 12 ms a frame here with the lights in sight.

## The two changed tests, by name
`test_coast_in_sight.py` and `test_view_payload.py`: **passed.** The set of keys gains `marks`; what each protects, no degree, no name and no id in the whole answer, is asked of the new key by the same lines.

**Tests run:** the marks, the coast, the payload and five of the `test_ship_gl` files with their slow ones: 173 passed, 1 skipped, none red.

**Not checked:** guns by night beside a light; a graphics card; the whole suite; the forms against plans or views.

Probes: `reader/probes/p69/`.
