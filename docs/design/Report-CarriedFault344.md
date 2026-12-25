# Carried fault 344: the marks of a port's channel, and how near they are passed

For the lead, by package 134's builder. The code is one commit, 62ccd1fd, on `claude/pkg-134-track`; part (i) of 287 and the whole of 344's engine. No port's file carries the new key yet, so nothing shipped moves by it.

## In brief

- **The field.** `track_notes`, by the track's name, takes `reached_nm`: sea miles, over 0 and to 0.5, for `in` and `to_sea` only. For Falmouth:

  ```yaml
  track_notes:
    in: {reached_nm: 0.2}
    to_sea: {reached_nm: 0.2}
  ```

- **Falmouth, going out:** of 13 winds a schooner takes the ground in 7 today, and in 4 with the mark and 0.2. In two of the 4 she is beating out, which is part (ii), the boards; in the other two she strikes within eight minutes of weighing, exactly as today.
- **Your 13 ports whose line crosses the land:** a figure cures the line at 10. Maddalena's does not cross by my measure. Two want more: Morlaix and St Malo.
- **A cured line is not yet a safe way out.** Sailed with a fair wind, 12 of 35 ports are mended, and 17 strike both ways. At 11 of those 17 the berth itself lies within 60 m of too little water. That is a matter for the chart, not for this field.
- **Two ports are made worse by a figure as sailed:** Morlaix and Maddalena. One more, Hyères, by its line. They should go without it for now.

## What was wrong

Every mark of `to_sea` counted as reached within two miles, but for the outer road at 0.6. A captain at his berth had therefore "passed" every mark within two miles of him before the anchor was up, and shaped his course for the first one beyond. Where the channel bends, that course goes over the land.

## What the field does

| | Without `reached_nm` | With it |
|---|---|---|
| Coming in (`in`) | marks short of the anchorage reached at 0.4 mile | reached at the figure |
| Going out (`to_sea`), marks short of the outer road | reached at 2 miles | steered for in turn, each passed within the figure or abeam |
| Where the track has no outer road, or begins at it | the same 2 miles | the marks short of the last (her mark at sea), the same way |
| The last mark, and all beyond the outer road | 2 miles | 2 miles |

Three things came of sailing it:

1. **She is not given a course for the mark while she is getting under way.** The pilot's cast and course out stand until she has way on her. A course given in the first minute broke into her casting, and put her ashore in a north wind.
2. **She is laid again when the mark bears a point off her line.** In a mile of water, the hour between one laying and the next is too long.
3. **Past the last mark she stands on until the line to the outer road is clear** of any charted danger. At Falmouth the road's line from the mark crosses the Black Rock.

A file with a figure out of its bounds, or on another track, is refused by name when it is read.

## The count, by geometry

I laid each port's way out as straight lines from the berth, turning at each mark as the captain does. There are 127 ports, and 96 have a way out in their files.

| | Ports |
|---|---|
| A mark other than the berth is passed over today | 30 |
| The first mark is the anchorage itself | 12, of which 7 are not among the 30 |
| Either | 37 (the chart session counts 41; I have not found the four between us) |
| The line crosses the land today | 25 |
| Of these, cured by a figure | 22 |
| Not cured by any | Genoa, Morlaix, Setubal |

The largest figure that keeps each line off the land:

| Figure | Ports |
|---|---|
| 0.5 | Alfaques, Arrecife, Bougie, Brest, Cabras, Paimboeuf, Port Mahon, Rochefort, San Sebastián de la Gomera, Trapani |
| 0.4 | Las Palmas, St Mary's |
| 0.3 | Oporto, St Peter Port |
| 0.2 | Lisbon |
| 0.15 | Mgarr |
| 0.1 | Civita Vecchia, Santander |
| 0.05 | Dartmouth, Ferrol, Palma, Poole |

**Which 37.** The 30: Augusta, Bougie, Brest, Cabras, Civita Vecchia, Dartmouth, Havre, Lampedusa, Las Palmas, Lisbon, Maddalena, Marsa Scirocco, Messina, Morlaix, Oporto, Orotava, Palermo, Palma, Poole, Port Mahon, Porto Palo, Rochefort, San Sebastián de la Gomera, Santa Cruz de Tenerife, Santander, St Malo, St Mary's, St Peter Port, Syracuse, Toulon. The other seven, whose first mark is the berth: Favignana, Portsmouth, San Fiorenzo, St Helier, Torbay, Trapani, Weymouth.

**Your 13:** Bougie, Civita Vecchia, Dartmouth, Oporto, Palma, Poole, Port Mahon, Rochefort, Santander and St Mary's are cured by the figures above. Maddalena's line does not cross the land by my measure, today or with any figure. **Morlaix** is not cured by any figure. **St Malo's** own track crosses the land, as do Genoa's and Messina's: no figure helps a track that does.

**Where a figure is enough to keep every mark:** at 0.05, only Brest and St Malo still pass one over.

## As sailed

A schooner at each port's berth, bound out, the wind fair for the pilot's course at 12 knots, seed 7. One wind and one seed only, so this shows what can go wrong and proves nothing safe.

| | Ports |
|---|---|
| **Aground today, clear with a figure** (8) | Cabras, Havre, Mgarr, Rochefort, St Mary's, St Peter Port, San Fiorenzo, Syracuse |
| **Anchors again today, out with a figure** (4) | Portsmouth, St Malo, Torbay, Trapani |
| No difference, and no grounding (4) | Paimboeuf, St Helier, San Sebastián, Weymouth |
| **Aground both ways** (17) | Alfaques, Arrecife, Bougie, Brest, Civita Vecchia, Dartmouth, Ferrol, Lampedusa, Las Palmas, Lisbon, Oporto, Palermo, Palma, Poole, Port Mahon, Santander, Setubal |
| **Worse with a figure** (2) | Maddalena (0.2), Morlaix (0.05) |

**Why the 17 still strike.** At Arrecife, Bougie, Lisbon and Palermo she is aground within five minutes of the start, before she has weighed. Seven more (Civita Vecchia, Dartmouth, Lampedusa, Oporto, Palma, Poole, Santander) are also in the list below. They strike within eight minutes of weighing, before she is under way or in the first minute or so after, still on the pilot's course. The other six strike farther on: Alfaques, Brest (on the Mingan), Ferrol, Las Palmas, Port Mahon and Setubal.

**A finding for the chart session (carried fault 352): berths without room to swing.** At 26 ports the anchorage's own mark has less than 3.6 m at the datum at it or within 60 m of it. The schooner draws 3.4 m, and at anchor she swings through more than 60 m:

> Arrecife, Bougie, Boulogne, Cabras, Ceuta, Civita Vecchia, Dartmouth, Djidjelli, Genoa, Lampedusa, Havre, Lipari, Lisbon, Marsa Scirocco, Milazzo, Oporto, Paimboeuf, Palermo, Palma, Poole, Rosas, Santa Cruz de la Palma, Santander, Scilla, Ustica, Villefranche.

At Bougie there are 13 m at the mark and none 15 m from it. At a tide port the tide helps; in the Mediterranean nothing does.

## Falmouth

The schooner from Carrick Road, 14 knots, seed 7, bound for Brest, the pilot's course out 158. The mark is the one of your ruling, 50.1424 N 5.0250 W.

| Wind | Today | Mark and 0.2 |
|---|---|---|
| N, NW, NNW, W, E | clear | clear |
| NNE, NE, ENE, WNW | **aground** | clear |
| ESE | **aground** (4,270 s) | **aground**, beating (5,920 s) |
| S, SW | **aground**, 8 minutes after weighing | the same, to the tick |
| SE | clear, beating | **aground**, beating (7,340 s) |

- **SE is worse than today.** It is the one wind of 13 where the mark costs her something.
- **The mark without the figure is worse than no mark.** Going out she counts it reached at once and shapes for the outer road, over the Black Rock. I told you on 24 December at 22:30 that the mark alone does nothing going out; I put that right at 22:49. So the mark and `reached_nm` must go into the file in one commit.
- **Coming in, from the outer road with the wind W:** today she strikes the Black Rock. With the mark alone she turns 0.24 mile from it and goes clear of the rock by 0.26 mile. With 0.2 she turns at 0.13, and goes clear by 0.31.
- **Coming in with the pilot aboard:** today she comes within 0.03 mile of the rock and is in distress; with the mark she goes clear of it by 0.28.

**Still to be sailed, once the mark is in the file:** the 11 seeds of `dispatches-falmouth` and seed 7 of `smack-falmouth`, old beside new, and the pilot with the conn going out. By your ruling the code does not wait for them: they belong to the commit that puts the mark in.

**Pins the chart's commit will move:** the first legs of the plan in `tests/test_captains.py`, and the pilot's words "by 2 marks to Carrick Road" in `tests/test_ports.py`.

## The two small things you asked

**The course out rounded to a whole point.** It is a line, in each of three places: twice in `captains.py`, once in `dealings.py`. The order takes quarter points and degrees. 75 of 124 ports have a course more than 2 degrees from a whole point, the most 5.0. It would move every captain's weighing at those ports, so it should be a commit of its own with the 49 days beside it. Falmouth loses nothing by waiting: 158 is SSE to half a degree.

**347, who reads a port's tide words.** The pilot, when he comes aboard and when he is asked for the channel; and the master, when she weighs. Both have a place to say it today. I would put it after the pilot's nearer berth, as its own commit.

## Found on the way, not mended

1. **At 12 ports a captain who weighs may come to an anchor again at once,** because the first mark of his way to sea is the anchorage he lies in: Favignana, Havre, Lampedusa, Palermo, Portsmouth, St Helier, St Malo, San Fiorenzo, Syracuse, Torbay, Trapani, Weymouth. I saw it at Portsmouth, Torbay, Trapani, Weymouth, St Malo and Favignana. A figure cures it where a file has one. The general cure is a line in `_port_track` which leaves the berth out of the way to sea. It is now carried fault 349, and waits for your word.
2. **A captain given an errand while he is still coming to an anchor never tries it again** (carried fault 350).
3. **A captain gives the pilot the conn while hove to for him** (carried fault 351). The pilot's course is refused, he gives her up, and she lies there drifting.
4. **A captain does nothing with the master's "the line crosses the Black Rock".** He holds the course. This is carried fault 287's own first line.
5. **At St Helier the standing orders for pilot water are refused:** they ask for "the offing of morlaix bay", which the chart does not know as a place.

## Checks

The code was built on 62ccd1fd, whose parent is the trunk at 4c87ac4f. The trunk has been taken in since: it had moved no file that a captain sails by, but the charts' data, one file of the viewer's coast, the charts' tool and tests.

- **Lint** and format clean.
- **The six tests it adds** pass: four in `tests/test_captains.py`, one of them over two cases, and one over a port's file in `tests/test_ports.py`.
- **Each part of the code was taken out in turn,** ten in all, and each time a test failed.
- **The tests of the captains and of the ports,** `tests/test_captains.py` and `tests/test_ports.py` whole, the slow ones among them, on ec09232e, the trunk taken in: 121, all pass.
- **The slow tests** of the captains, their rules and trials, the lee ports and the ports: 26, all pass, on f7184819, which is the code with one page above it.
- **The push check** was green on the code, 62ccd1fd, before the trunk was taken in: all three shards. The naming says how it stands on the hash that is named.
- **Two shipped days** beside the trunk, `dispatches-falmouth` and `smack-falmouth`, a day each: every ship's day the same, as it should be, since no port's file has the key.

**Not run:** the other 47 of the 49 days, and the whole suite. No port's file has the key, so nothing in them can meet the new code but its first question, whether the file has a figure.
