NOT YET for carried fault 500, 9f981ace5: one must, by its own stated rule, with a mend of two lines that I tried. The rest of it is good, and I pass its pinned day.

The thirty-sixth reading, 1 January 2027: `claude/pkg-134-passage` at 9f981ace5, beside its parent c9faeae06 (569 and the trunk), and the trunk 24bb47386. OBSERVED means I ran it and saw it; INFERRED, that I read it in the code. Linux, Python 3.11.18.

## THE MUST. OBSERVED.

**The rule says that the line on "passes no charted danger within a cable, or none that the track's own leg does not pass". The code does not ask the second.** `_line_on_serves` ends `return not foul or bool(its_foul)`: where the track's own leg passes any danger at all, the line on may pass any other.

**Port Mahon is where it bites.** From four cables short of the mark at 39 52.33 N 4 18.39 E, a cable to the left of the line, the line on passes 18 metres from St Philip's ledge, with a metre of water over it. The track's own leg passes the Lazaretto and Philipet's ledge, far off, and not that one; so the mark is struck off.

**It costs a ship.** Ten frigates bound for Port Mahon from seaward, 12 knots, five winds, at six and at noon:

| | aground |
|---|---|
| the trunk | 3 |
| 9f981ace5 | 3 |
| with the mend | 2 |

The one that is saved, at six with the wind SE, strikes on the reef off Philipet's Point here; with the mend she is anchored in ten fathoms within the harbour. The trunk loses her too, so this is a must by the claim and not by being worse.

**Least mend,** tried: the dangers of the track's own leg by name, and every danger of the line on must be one of them.

    own = {f.id for f, _, _ in its_foul}
    return all(f.id in own for f, _, _ in foul)

- Its seven tests pass.
- Of 1,241 places short of the marks of 127 ports it changes the answer at six, all at that one mark.
- The thirty-two at Brest end as they do without it, each of them; one is anchored eighteen minutes sooner.

## SHOULD: half the rule has no test. OBSERVED.

Five plants of mine. Two are caught: a mark abeam not struck off, and the book not written again. **Three are not:** the dangers never asked at all; the track's own leg's water counting for nothing; and the fathom under her keel not asked. So a test for each: the first at Port Mahon, the second at a port whose track has little water (Lisbon, Oporto), the third where the line has more than she draws and less than a fathom over.

## WHAT WAS ASKED

**A leg that itself has little water.** OBSERVED by the chart: at ten ports or so (Lisbon, Oporto, Poole, Rochefort, Paimboeuf, St Peter Port, Alfaques, La Goletta, Stora, Palma) the track's own leg has less water than a frigate draws, and a mark there is struck off early over water as thin. It is never thinner than the track's own by more than the centimetre allowed. So the rule is no worse than the track, and the track is 566's.

**A mark abeam on the wrong side.** INFERRED: it is struck off whatever the water, but only within the distance at which it was struck off before; so it is as the trunk. He is then steered by a line nobody has asked about, as he always was.

**The last mark.** INFERRED: the last mark before the road is asked about, the road being the next. The road itself is not, and it has no next.

**Brest.** OBSERVED, my own setting of the thirty-two:

| | trunk | 569 | 569 and 500 |
|---|---|---|---|
| anchored | 13 | 15 | 21 |
| at sea | 7 | 7 | 6 |
| aground | 12 | 10 | 5 |

No ship that the trunk keeps afloat goes aground. One that 569 alone leaves at sea does (noon, wind W). The five that strike:

| ship | what loses her |
|---|---|
| noon, wind W | 567: "Land close ahead, three cables!", and he shapes the same course; her account a thousand metres out |
| 15:00, wind W | 567, the same, at Petit Minou |
| 15:00, wind SW | 567, beating, out by the Black Rocks |
| noon, wind SW | her account two thousand metres out, and no mark of the track reached yet |
| noon, wind NW | her account a thousand metres out; she strikes under Penaleuch on the last leg, the line by her account clear |

None is this rule's, and none is the track's line.

**The pinned day: I PASS IT.** OBSERVED. The schooner's log is the same as with 569 to 111,240 s, and there, on the same fix, one shapes for the road and the other for the mark, "to come up with it: the line on from here has not the water". Neither touches. The test passes with its new pins, and holds what it did.

One thing of its reason is not so: she was not in danger there. The least water under her is 16.8 m on the old road and 16.6 on the new, because she sails neither line to the end. "The truer" is the rule's, not the ship's.

## NOT TRIED

The long passage; the thirty-two and the seven trials in the builder's own setting; Windows; the slow truths but the one.

The scripts are in `reader/marks-36/`.
