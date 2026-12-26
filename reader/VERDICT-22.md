NOT YET for the depth sweep, by the tree 03b5c405 over e4c975a3 (and the kit's commit 123fa36f). Two musts: the marks of Girgenti and San Fiorenzo. One should, at Dunkirk. The rest holds, and the sweep as a whole saves ships.

The twenty-second reading, 26 December 2026. Python 3.11. OBSERVED means I ran it and saw it; READ means I read it. My tree after the three patches is 03b5c405. Nothing under `freesail/` is changed, and no tile (OBSERVED).

## MUST

The bin is "a ship lost by a mark that the old mark kept". The sweep sent its second twelve only where the first six were WORSE at the new mark. Where they were level, nobody looked again. I sent the twelve to all 28 moved roads.

**1. Girgenti. OBSERVED.** 14 ashore of 18 at the old mark, 17 at the new (the six: 5 and 5; the twelve: 9 and 12). The three have the wind at 280: the schooner at 10:00, the brig and the frigate at 16:00.
- The cause is the place. With the old place and the new figure all three stay afloat; with the new place and the old figure all three are lost at the same minutes.
- In fairness: none of the three comes to an anchor at the old mark. They end 17 to 45 miles out at sea.
- Eighteen more, at 13:00 and 19:00: 16 and 17. So 30 and 34 of 36.
- *Least mend:* the place back at 37.2725 N 13.5245 E, in `girgenti.yaml` and in `sicily.yaml`; the figure left at 7; the words to suit.

**2. San Fiorenzo. OBSERVED.** 1 ashore of 18 at the old mark, 3 at the new (the six: 1 and 1; the twelve: 0 and 2). The two are the merchant brig at 16:00, with the wind at 248 and at 68. At the old mark she is brought up in the port, within two cables of the anchorage. At the new she runs half a mile past it and strikes.
- The cause is the place, tried both ways as above.
- In fairness: of eighteen more at 13:00 and 19:00 none is lost at either mark. So 1 and 3 of 36.
- *Least mend:* the place back at 42.6875 N 9.2900 E, in `san-fiorenzo.yaml` and in `ligurian-sea.yaml`; the figure left at 8; the words to suit.

With both places back and both figures kept, truths 7-1117, 7-1123 and 7-1126 and the fast tests of the audit pass (OBSERVED). A seventy-four has her whole circle at both old marks, by the report, and none of my three ships took the ground when let go there.

**Both moves are as the sweep's own rule gives them.** It is the rule that does not ask. If the lead holds to the rule as it was fixed, these two are the lead's to pass.

## Five roads one ship worse, which I do not call

| road | of 18, old and new | eighteen more, old and new |
|---|---|---|
| Lagos | 0, 1 | 0, 0 |
| Naples | 1, 2 | 2, 2 |
| Reggio | 13, 14 | 16, 16 |
| Tarifa | 4, 5 | 5, 5 |
| St Peter Port | 8, 9 | 7, 8 |

At the first four the second eighteen is level, and one ship is within chance. At St Peter Port both ships strike more than a mile and a half from the anchorage, on the way in, and that way is not under reading. Leghorn went back for one ship of eighteen, so by the letter of the bin these five are the lead's to rule on. I would leave them.

## SHOULD

**Dunkirk's pilot. READ.** The report says "the game's pilot names the western first now". `data/ports/dunkirk.yaml`, line 80, still says "anchor east of the town almost close to the jetties in nine or ten fathoms ..., or to the west in six to eight". The player is sent first to the berth that the report calls dry or shoal on this chart. *Least mend:* turn the sentence round, as the report says.

## What holds

**(a) The marks.**
- Over the 28 roads the eighteens lose 149 of 504 at the old marks and 136 at the new (OBSERVED; the six of each are the kit's).
- The three put back are rightly back, old and new of eighteen: La Rochelle 1 and 4, Leghorn 9 and 10, Morlaix 4 and 5. At Morlaix the report says openly that no twelve were sent; mine bear it out.
- Horta 3 and 1, La Goletta 4 and 3, as reported. No moved mark is one that the rule as written would have put back.
- 156 of the kit's runs sailed again (the five roads that had both trials) end the same, to the minute (OBSERVED).
- Distances, depths and figures agree with my own count at all 28, and no hull has a worse berth for swinging.

**(b) The seven figures. READ, against the sources the files cite.** Each is the source's own or within its range, but San Fiorenzo's eight, which is the chart's where Purdy has nine or ten, and the file says so. None of the anchorage figures goes up. No ship's draught limit is changed, so no road newly refuses a ship.

**(c) In play. OBSERVED.** Let go at the 28 marks, three ships, eight winds: 33 of 672 aground before, none now. The report has 31 before; mine differ by two in its second batch (27 for 25), and I did not look for why. The nine shipped days: the player's track is the same in all nine. The logs differ in two, the Azores' and the Channel east's, as the report says.

**(d) The tests. OBSERVED.** 57 fast tests pass: the changed ones and their neighbours. Four plants, each told by a test: Naples, Gaeta and Carloforte put back; Collo's figure raised; Bona taken off the list; Naples's ground lost.
- Le Palais's three on the list of places with no note: the chart has none there now, and the test asks that the holding is the same (0.9) as with the note. It still protects what it did.
- Truths 7-297 and 7-309 keep Agincourt Sound's old place with only the comment changed. That is right for a fleet's road.
- 7-1126's list agrees with my own count.

**(e) The audit. READ, and its tests pass.** The known list only loses findings: Gaeta's two and La Goletta's shallow leg. Nothing is put on it.

## FOR LATER

- A rule that decides by a second trial should ask for it where the first is level too.
- St Peter Port: a brig bound in strikes on the way in, in the Russel and off it.

## NOT CHECKED

- The slow tests, the full suite, the browser and Windows.
- The sources themselves, beyond what the files and the source notes quote.
- The first six at each road, but for those of the five roads I sailed again: Morlaix, La Rochelle, Leghorn, Horta and La Goletta.
- The mends as the chart session will write them: I tried the places and figures only, not the words.

The scripts are in `reader/depth-sweep-22/`.
