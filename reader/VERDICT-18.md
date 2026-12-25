FAIL, on one must, by the reason for which Gibraltar's and Tarifa's marks came out: Ceuta's mark brings the same harm, and it is new with this hash. Everything you asked about the delta itself is right.

The eighteenth reading, 25 December 2026: 4a63c00d on the stage 61e0a200, beside its parent 5faf6fb9, and beside 9fad0fe9 (the tree of bb2d3129, before any of these marks). Python 3.11. TRIED means I ran it and saw it; READ means I read it in the code.

## THE MUST

**M1. Fault 374 is at Ceuta too.** TRIED; sent as the early word.

- **I misled you in V17.** I wrote that the other fourteen roads have 6 to 34 fathoms and are fit to wait in. That is the water at the mark. A captain counts the road reached a mile and a half off, by his own account, and gives his order there. Within a mile and a half of Ceuta's road there are up to 155 fathoms. My captains into Ceuta had all sailed by day.
- A topsail schooner bound in, wind 330, 20:00, five hours. **On the stage her anchor is refused for the depth 190 times**, first in 176 fathoms, 2 miles from the road. Her captain's state says "at anchor" 191 times. She is never in, and ends 9 miles off. On bb2d3129 there is no refusal and no false state; she is carried 22 miles past.
- **It reaches the world's record.** Another ship, a merchant brig bound for Ceuta that night, was put to sleep in such a minute. She was making 6 knots in 189 fathoms. A minute later her record said "at anchor", speed nothing, in 189 fathoms. (I lay near enough that she woke again within five minutes, and drifted on.) On bb2d3129 the same brig never has the false state in 160 minutes.
- The mark does good as well. A frigate (wind 60, 20:00) is refused once and then lies in 48 fathoms, a mile from the road; before, she ended 29 miles past. A merchant brig (wind 30, 21:00) comes in; before, 24 miles past.
- **My advice:** Ceuta's mark waits for 374 with the other two, by the same reason. If you rule it carried instead, nothing else here holds the hash.

## SHOULD

**S1. Syracuse has it in a small way: yours to weigh.** TRIED. There are up to 225 fathoms within a mile and a half of its road. By night:

| Ship | Wind, hour | bb2d3129 | The stage |
|---|---|---|---|
| frigate | 90, 21:00 | ashore | refused 5 times, then at anchor in 51 fathoms |
| topsail schooner | 60, 20:00 | ashore | refused once, then at anchor in 48 fathoms |
| merchant brig | 120, 20:00 | ashore | no refusal; ashore |

The false state lasts minutes, not the night, and two ships of three are kept off the ground. I would keep this mark. By the strict measure ("no state 'at anchor' where nothing holds the ground") it would go too.

**S2. For 374's builder: the fault is in the trunk already.** TRIED on bb2d3129 and on the stage, the same on both. A topsail schooner into Funchal by night is refused 13 times, first in 504 fathoms, with the false state, before she anchors. Another into Ustica is refused 13 times, first in 294.
- Twenty-one roads the trunk already marked have more than 80 fathoms a mile and a half off (counted from the chart). `deep_roads.py` lists them. I saw it at those two; at Lipari one captain had no refusal.
- So the guard must ask the water **where he is**, not the water at the mark. A guard on the mark's depth would pass Funchal, Ceuta and Syracuse.

## WHAT YOU ASKED

**1. The two marks are wholly out.** TRIED.
- Both port files are the trunk's, with no line of difference. No data, code or test file holds the two marks' ids.
- Five captains bound for Gibraltar and Tarifa, by night, sailed on the stage and on bb2d3129. Each log has the same rows, and each ship ends in the same place. The only words that differ are in one refusal, which recites the names on the chart: the chart has more names now.
- Nothing leads a captain to those roads. The blockade of Gibraltar is refused in the same words on both. A course for either road is refused, as in the trunk: "The chart has no place named…".

**2. The two truths still protect the fourteen, and fail as said.** TRIED, each plant in a throwaway copy.

| Planted | 7-1117 | 7-1121 |
|---|---|---|
| nothing | passes | passes |
| Gibraltar marked, and named in its file | fails | fails |
| Gibraltar marked only | fails | fails |
| Gibraltar named in its file only | fails | passes |
| Tarifa marked only | fails | fails |
| Málaga's mark lost | fails | fails |
| Ceuta put on the list with its mark left in | fails | fails |
| Syracuse's depth put back to 20 | fails | passes |
| La Rochelle's mooring misspelt | fails | passes |
| a mark at Gibraltar's place under another name | passes | passes |

- The mooring was V17's gap; it is mended.
- MAY: the last row. No port knows such a mark, so it leads no captain there. I would leave it.

**3. The figures and St Malo's sentence agree.** READ. Syracuse 28, Trapani 10 and St Helier 7 are the same in the port's file, the mark and its sentence. St Malo's six fathoms and four agree with the 6.1 and 4.0 I measured in V17. The chart session is right: no captain's code reads an outer road's depth. The one place that reads a depth from a port reads the anchorage's (`captains.py:3301`).

**4. No captain is worse off than on 5faf6fb9.** TRIED. Twelve captains: Syracuse four in and one out, Trapani four, St Helier three. **Every log is the same, to the last row, on both.** Seven of the twelve take the ground, on both alike; the new figures neither cause it nor cure it.

**Besides: the other southern roads by night,** which V17 had not sailed. TRIED, one topsail schooner each, 20:00, wind blowing in. No refusal at any of the eight.

| Port | bb2d3129 | The stage |
|---|---|---|
| Cartagena, Oran, Palma, Tangier | ashore | at anchor near the road |
| Ivica | 15 miles past | at anchor near the road |
| Algiers, Almería, Málaga | at anchor | at anchor near the road |

So the marks do much good by night. Inside a mile and a half none of the twelve roads besides Ceuta and Syracuse has more than 52 fathoms. Algiers has 91 at two and a quarter miles, so a captain well out in his account might meet it there; I did not see it.

## NOT CHECKED

- The full test suite, and the pinned days: I ran only the truths 7-1117 and 7-1121.
- The data's own consistency beyond the points above; your second reader has it.
- Night at Morlaix, Trapani and St Mary's, and all but one wind by night at St Helier. Their water is 38 fathoms at the most within two and a quarter miles.
- Ceuta with its mark taken out of this stage. That it cures the harm is INFERRED from bb2d3129.

The scripts are in `reader/outer-roads-18/`.
