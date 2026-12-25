FAIL as it stands, on one must, which is the ruled one met in another place: at the ports whose first mark is the berth, a figure turns a captain back for the berth he has just left. The field itself is sound and does good where it can act. But the table of figures is not one to fill the files from: it keeps a line off the land, and not off the rocks nor off shoal water.

The sixteenth reading, 25 December 2026: package 134's part (i), carried fault 344, de87fd5f (code 62ccd1fd), on the stage 4ede30f8, for the charts' side. Python 3.11. LAID is said of a line drawn from the port's file and the chart; SAILED, RUN and READ as before. This stage has the trunk's chart; for Dartmouth I also put the new chart's data (9fad0fe9) into a throwaway copy.

## THE MUST

**M1. It bites from the berth too, at twelve ports.** SAILED; sent as the early word.

- The brief has it that a ship starting from her berth is safe from the ruled must. Not where the first mark of `to_sea` IS the berth.
- With a figure, the berth becomes a `channel` mark. While she gets under way she drifts from it by more than the figure. It is then a mark not yet reached, and she shapes her course for it.
- Torbay, wind W, from the berth, at 0.05, 0.1, 0.2 and 0.5: "Shaped a course for Brixham road", for four and a half hours, still on her first leg. The same at Weymouth and St Helier; and at Portsmouth, where "the line crosses the Warner".
- At Torbay a ship that began 250 m east of the berth got clear with 0.3, and not with 0.1. So the builder's "out with a figure" there can be true too; it hangs on the wind and the drift.
- *The twelve:* Favignana, Le Havre, Lampedusa, Palermo, Portsmouth, San Fiorenzo, St Helier, St Malo, Syracuse, Torbay, Trapani, Weymouth. The cure of 349, the berth left out of the way to sea, should cure this. A test that starts at such a berth should hold it.

## 1. THE TABLE OF FIGURES

LAID: all 96 ways out, at seven figures. For the first question, the land, I agree with the table: at sixteen of its 22 ports to the figure; at four I come one step lower (Lisbon, Mgarr, Santander, St Mary's); at Civita Vecchia and Poole no figure keeps my line above the datum, by some 0.7 m.

**But "off the land" is neither off the dangers nor in water enough.** At the table's own figure, a schooner of 3.4 m, at the lowest of the tide:

| | Ports |
|---|---|
| water enough, and no danger within its reach (6) | Alfaques, Arrecife, Cabras, Las Palmas, San Sebastián de la Gomera, Trapani |
| water enough by a decimetre (1) | Ferrol |
| water enough, but the line passes inside the reach of a charted danger (2) | Brest, Port Mahon |
| less than she draws somewhere on the line (13) | Bougie, Civita Vecchia, Dartmouth, Lisbon, Mgarr, Oporto, Paimboeuf, Palma, Poole, Rochefort, St Mary's, St Peter Port, Santander |

At some of the thirteen the tide helps for part of the day, and at some it is the berth that is shoal (352). The seven I looked at closely:

| port | the table | what I find |
|---|---|---|
| Alfaques | 0.5 | right: 4.2 m at the least, no danger near |
| Brest | 0.5 | off the land, yes. But the line passes 34 m from the Buzec, which has 3 m over it at the datum, and just inside the reach of the Mingan; at smaller figures the Buzec is still 44 to 70 m off. **No figure cures it: the track itself passes the rock** |
| Port Mahon | 0.5 | off the land. It strikes the reef off St Philip's Point: SAILED, three winds of three. At 0.1 two of three still strike. The reef's reach today is a cable and more (330) |
| Oporto | 0.3 | the only figure that serves, and it does not serve well: 1.2 m on the bar. **A smaller one is worse:** at 0.3 she passes the Filgueira at 300 m, at 0.2 at 160, at 0.1 at 11 |
| St Mary's | 0.4 | the line crosses ground that dries 5.4 m, and passes inside the reach of the Woolpack. 0.05 is the first that is clear of both |
| St Peter Port | 0.3 | 0.2 m at the datum, and 78 m from Roustel. 0.1 is right: 5.0 m, and Roustel 219 m off. SAILED: at 0.3 she passed Roustel at 157 and 297 m, at 0.1 at 259 and 360 |
| Dartmouth | 0.05 | right for the trunk's chart (1.6 m). **On the new chart 0.15 is,** with 5.3 m |

**S1, a should.** The rule for a figure wants to be: the line in water enough for the ships that use the port, and no danger within its reach. `lay.py` does that, and can serve as the chart session's tool or its test.

## 2. THE FOUR BETWEEN 37 AND 41

**Found: Falmouth, Genoa, Plymouth and Valletta.** RUN. At those four, the first mark is the outer road, and it lies within two miles of the berth. Whoever counts "a mark within two miles of the berth, other than the berth" has the builder's 37 and these four: 41.

- **The builder's count is the right one for the fault.** The outer road is reached at 0.6 of a mile and not at two, so at those four she does not pass it over.
- I inferred the chart session's way of counting from the numbers; it can say in a word.
- *One exchange in the builder's list:* I have Reggio (its second mark is 1.98 miles off, and is passed over at the start) where the builder has Messina (there the outer road comes first, 0.97 off, and is not). It stays 37.

## 3. CAN A CHART-MAKER FILL THE FIELD WITHOUT A TRAP?

Not yet. RUN by the planner, and SAILED where I say so.

- **`in` and `to_sea`: one word, two things.** On `in` it replaces 0.4, and only the marks before the anchorage are held to it; coming in, a mark missed is given up when it is abeam, the same as going out. On `to_sea` it replaces two miles, and changes which marks are steered for at all. At St Peter Port `in` has no mark but the road and the berth, so a figure there does nothing, and says nothing of it.
- **No outer road in the track, or the track begins at it:** every mark but the last is held to the figure, however far off. At 32 ports that holds her to a mark more than three miles from the berth: Weymouth's at 6.7 miles, Arrecife's at 15, Cabras's at 19, Agadir's at 32. The builder's page says it; a chart-maker who thinks of "the channel" will not. **S2, a should:** hold to the figure only the marks within some miles of the berth, or those the file names.
- **A mark that is the berth itself:** M1.
- **Two marks nearer each other than twice the figure:** no harm in itself. The second is taken up as the first is passed, and may be passed at the next look. But the corner is cut across both, which is why Dartmouth, Palma and Poole want so small a figure. At Dartmouth on the new chart, at 0.2, the first mark is passed before she moves.
- **A mark within the figure of the land:** nothing warns of it. At Poole, Palma, Palermo and Santander most marks lie nearer to dry ground than the smallest figure in the table, 0.05. She may be right by the file and ashore.
- **Too small is a fault as well as too large.** At Oporto it brings her on to the rock. SAILED at Dartmouth, on the new chart, wind W: at 0.05 she beat for the first mark, a cable off, and took the ground in ten minutes; at 0.15 she went out. A chart-maker who takes a small figure "to be safe" is not. **S3, a should:** say so where the key is described, with the two sides of it.

## 4. AS SAILED, AT THREE PORTS THAT BEND

A schooner, 12 knots, seed 7.

**Weighing from the berth, at Dartmouth, the figure never comes to act.** In winds N, NW and W she took the ground on the pilot's cast and course out, before she was under way or within two minutes of it: on the new chart with any figure or none, on the trunk's at 0.05. That is known (the builder's seventeen). At Port Mahon she waited some five hours for her time, and my run ended.

So I started them at the berth under sail, with the port's track laid in the captain's plan:

| port | no figure | the table's | mine |
|---|---|---|---|
| Dartmouth, new chart; N, NW, W | aground, 3 of 3 | 0.05: out, out, aground | **0.15: out, 3 of 3** |
| Port Mahon; N, NNW, W | aground, 3 of 3 | 0.5: aground, 3 of 3, on the reef | 0.1: out, aground, aground |
| St Peter Port; SW, W | clear, but 47 m from Roustel; aground | 0.3: clear, 2 of 2 | 0.1: clear, 2 of 2, and farther off the rock |

Rochefort besides, wind E: aground without a figure, out with 0.5 and with 0.1.

**Going out her track keeps to the channel as the chart has it,** where the figure is right for the chart. The field does what it is for.

**Coming in** it matters less.

- *Dartmouth, new chart, wind SSE:* starting at 13:00, she came to 1,707 m from the anchorage without a figure and 1,587 with 0.15, and let go there (359). With 0.05 she had not come in when my run ended. With either figure she passed the point of Froward with 1.7 m under her, for 5.6 without. Starting at 07:00 or 10:00 she lay outside for the tide.
- *Port Mahon:* aground on the Lazaretto's reach at every figure in the wind ESE; with the wind S she came in without a figure and at 0.05, and struck at 0.2.
- *St Peter Port:* no marks, no difference.

**From the outer road, or between two marks,** by the geometry alone:

| port | in the outer road, marks astern | between two marks, one astern |
|---|---|---|
| Brest | 7 of 7 | yes |
| Rochefort | 4 of 5 | yes |
| Port Mahon | 3 of 4 | yes |
| Dartmouth | 2 of 4 | yes |
| Portsmouth | 2 of 2 | yes |
| St Mary's, Oporto | 1 of 2 | yes |
| St Helier | 1 of 1 | one mark only |
| Trapani | 1 of 3 | yes |
| Alfaques, St Peter Port, Weymouth | none | yes |
| Torbay | none | one mark only |

## 5. WHAT WOULD SEND THE CHART SESSION THROUGH THE FILES TWICE

**S4, a should: put no figure in yet but where the ground is settled.** READ, from the above.

- **The chart moves them.** Dartmouth's is 0.05 on one chart and 0.15 on the next. The sixteen berths of 352 will move the first leg of each.
- **The reach of a rock moves them** (330). Brest, Port Mahon, St Peter Port and St Mary's hang on it today.
- **349's cure moves them** at the twelve ports of M1.
- **One figure for the whole track may not last.** Oporto's first mark wants not less than 0.3 for the rock and its line not more than 0.3 for the shoal; Port Mahon's four marks want different ones. If the engine will ever take a figure for each mark, the form in the file should allow it now, with the one figure as the short form.
- **What would keep them right:** a truth that lays each port's way at its own figure and holds the line in water and off the dangers, as 7-1118 does for Dartmouth's track. Then a figure that a new chart or a new rule makes wrong speaks for itself.

## NOT CHECKED

- That nothing shipped moves; the bounds; the three rules of sailing: the other reader's.
- Beating out. More than one seed. Winds other than those named. Square-rigged ships.
- The ways of 74 of the 96 ports are laid by my script and not looked at one by one.
- The sources for the marks.
