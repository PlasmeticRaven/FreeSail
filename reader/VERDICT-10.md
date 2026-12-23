FAIL: bdb0f25e, St Malo opened by the Grande Porte. One must, two shoulds, five mays.

Read by `git diff 7733e3d0 bdb0f25e`; Linux, Python 3.13, 4 cores. I am the first of two readers: the tests, the audit and the data. **TRIED** or **READ** is said of each.

The track itself is good, and so are check (k) and the two changed tests, but for what follows. She is not open, though: **no merchantman of the business can yet be drawn bound for her.**

## The must: every ship bound for St Malo is still refused, for a leg she would never sail. TRIED

I made ships as the business makes them (`Business._put`, whose guard is in `vessel_from_spec`), each "bound for St Malo", from seven places at sea in the middle Channel:

| | On 7733e3d0 | On bdb0f25e |
|---|---|---|
| made | 0 of 7 | **0 of 7** |
| refused, six of them | on the old track, or before it | "crosses the land on the leg to **the bay of La Fresnaye**" |
| refused, the seventh | the same | on a leg round Guernsey, which is the planner's |

**The cause.** The planner lays her way in by the new track to the road, and an anchor there; all of that is clear. But the new track, like the old one, never names her outer road, the bay of La Fresnaye. So `Planner.legs_for` adds it after the anchor: nine and a half miles west to the bay, and back, straight across the land. The guard reads the whole plan, with what lies past the anchor, and refuses her.

- **She is the only port of the 127 with this fault** (TRIED: each port's way in, read whole and read to its first anchor).
- `to_first_anchor` cuts such legs in `approach_plan`, and in the order to shape a course: a far ship told to shape for St Malo has a clear way now. The making of a ship does not cut them.
- **Truth 7-1085 cannot see it:** it asks `approach_plan`, which is cut. So does the audit's own check (f).
- The report's "ships of her own in three of the eight" were bound out of her, and not in.

**Either of two cures lets the six in (TRIED):**
1. In her file: the bay named in `from_sea` as the place where the tide is waited for, between the first mark and the second. 7-1085 passes with it.
2. In the guard: the plan of a ship not in port cut at her first anchor.

The first touches her alone. **Whichever is taken, the crossing test must be made again:** with either, the region is given traders and no convoy at seed 7, and its new line fails.

**And a truth is wanted** that makes a ship bound for her from sea, and one bound out.

## (a) The two tests changed by design

**1. The crossing at 3 W: it protects what it did, and one thing more. TRIED, on the squadrons' test; 7-157 has the same world and passes.**

| Planted in `freesail/world/business.py` | Result |
|---|---|
| no ship carried over with the player | caught |
| every ship carried over | caught |
| the business stays in the region she left | caught |
| the region entered is not peopled | caught by the new line; with that line out it **passes**, one trader drawn |
| *mine:* the region peopled with no convoy | caught |
| *mine:* the business keeps the old region's bounds | caught |
| *mine:* a ship far off, whose convoy is near, not carried | **passes** |

- The builder's account of the fourth is true.
- **MAY:** the last is as before the change. The docstring claims it ("a member of a set any of whose members is within the carry-over distance"), but every ship of her convoy sails within the distance herself.
- **Truth 7-157 has not the new line**, and its docstring still says "that region is peopled once". **SHOULD:** give it the same line, or say that the other test holds it.
- **When may the two ports come out?** With them out, no ship at all is drawn there, as the comment says. The comment lays that on carried fault 170 alone. That is not quite true: from Weymouth *to* St Malo she is refused by the must above. With the must cured in her file, none was drawn at seed 7 either. So the comment is right about when, and half right about why.

**2. Truth 7-563: yes, that is the whole of its change. READ and TRIED.** St Malo leaves the set of four, and the words say so. With her old file put back it fails.

## (b) Check (k)

**Is it right? Yes, for what it asks. TRIED:** I ringed the anchorages of Falmouth, Portsmouth and Lisbon, and then their moorings, with raised ground. Each was found; open, none was.

- **Which ship:** the deepest of the game's that floats there at the lowest tide; at a mooring, the draught its file gives. **Which tide:** the highest at the anchorage. **Which grid:** the finest that holds both ends, half a second at fourteen of the fifteen, and three seconds for Morlaix.
- **It goes four ways and never cornerwise.** That is right for a mole drawn aslant on a grid. By the chart's own reading a point can slip through a corner of such a mole at Catania, Civita Vecchia and Palermo; no ship could. By my own searches, those three and the Alfaques are shut going four ways, as the tool says, and the other eleven are shut even going cornerwise.
- **Would it have caught St Malo as she was? No. TRIED:** with her old file it finds nothing. It takes the best way there is, and the Grande Porte was always there. What caught her was check (f), and she was on the known list. The check does not claim otherwise, but its heading, "the berths joined to the sea", says more than it does.
- **MAY:** say in its words that it stops at the outer road, and that where two of a port's three places are one spot nothing is asked: 129 of 254, against 125 tried.
- The search's new order leaves check (j)'s 25 named waters as they were, to the centimetre (TRIED).

**The fifteen causes.** I tried each berth's figures and they are as listed. The causes are by reading: the port files bear out Barcelona, Catania, Palma and Dunkirk.
- **Worth a carried fault of its own: Syracuse, with Palermo and Palma.** Her Great Harbour's mouth holds 5.0 m, where the pilots run in in nine fathoms. The game's guard judges land and not depth, so a ship of the line, or the razee at 5.9 m, would be sent out over it and strike. The game's frigate, at 4.6 m, goes clear there; at Palma, with 3.5 m, she would not.
- Dunkirk, Boulogne, La Rochelle and Morlaix are one kind, and want one step.

**SHOULD: a listing is wider than its cause. TRIED:** I walled the Alfaques with 30 m of ground. The finding is then "ground drying 23.6 m", and the audit says nothing, since the key and the count are the same. She is listed for want of a tenth of a metre. Let an entry of (k) carry the depth it was listed at, and be found again when the way is shoaler. It would have to be done for the older `f-` entries too; I say it of (k) alone.

## (c) The track. TRIED

By the chart's own reader and by mine every three metres, and they agree:

| Coming in, the leg to | Least at the datum | A cable to either side |
|---|---|---|
| 48 41.10 N 2 06.90 W | 17.0 m | 14.0 m |
| 48 40.37 N 2 06.11 W | 8.2 m | 7.5 m |
| 48 39.80 N 2 04.28 W | 6.2 m | 1.4 m |
| 48 38.99 N 2 02.93 W | 7.8 m | 0.4 m |
| the road | 4.1 m | dries 1.2 m |

- No land and no ground that dries, either way. The builder's figures are right.
- It is a narrow way: a ship a cable off her line in the last three legs has little water at the lowest tide. For the second reader, who sails her.
- **The sources:** Faden's text in the project's own copy bears it out: "When you come from the west, or from Cape de Frehel", and the Jardin "which you leave on the larboard side". White's bear it out too: "The only navigable channels into St. Malo at low water are those of La Grande and La Petite Porte".
- **MAY:** the port file puts his words in marks as "the only channels navigable at low water". That is his sense and not his words. They stand on his p. 85, by the copy's page heads and its index, and not on p. 86.

## (d) The truths. TRIED

| Undone | Result |
|---|---|
| her old track put back | 7-1085 fails, and 7-563 |
| (k) content with any water | 7-1086 and 7-1086b fail |
| (k) asking the lowest tide for the highest | 7-1086 fails |
| the box never widened | 7-1086b fails |
| the draught a mooring's file gives passed over | **nothing fails**, nor the sampled audit |

- **MAY:** a truth for the last.
- 7-1085 holds what it asks. What it does not ask is the must.

## (e) The days, and the 44 for 48

- **No day moves: so it is, for the one that could.** One shipped scenario names St Malo, `lugger-roscoff`, with the business on. Twelve hours of it, old and new: the same digest, c5e271870ca97dc8, and her track never asked for. TRIED. The others do not name her, and her file is all of the game's that changed (READ). I sailed no pinned day.
- The report's reason, that no shipped day *begins* in the middle Channel, is not enough by itself: that day lists her.
- **48 and 44: the same here,** seed by seed. TRIED.
- **Is the loss all carried fault 170's? No.** Of the twelve passages between St Malo and the six other ports there, all twelve are refused:

| | Refused by |
|---|---|
| from her to each of the six | the planner's legs, round Jersey, Guernsey, Alderney and the Cotentin: 170's |
| to her from Poole, Portsmouth, St Helier and St Peter Port | the same; and past that, the must |
| to her from **Alderney and Weymouth** | **the must alone** |

- **MAY:** the report says the refusals are "to the ports north and east of them". St Helier and St Peter Port are refused too.

## What I ran, and did not

By `python -m pytest -p no:cacheprovider --slow`, at bdb0f25e, all passed:
- `tests/test_chart_audit.py`: 23.
- The crossing test, 7-157 and 7-563: 3.

**Not checked:** the whole suite, Windows, step 0's chart joined with this, the pinned days, and the sailing of her.
