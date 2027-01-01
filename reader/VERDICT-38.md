PASS for Falmouth's way in, by 9e21b90df. No must. Two shoulds, both on the new test of every port's track, which lets through seven tracks that strike.

The thirty-eighth reading, 1 January 2027: 9e21b90df on `claude/charts-kit`, beside its parent. OBSERVED means I ran it and saw it; INFERRED, that I read it. Linux, Python 3.11.18.

## The mark and its legs. OBSERVED: as said.

| leg | least water at the datum | off the Black Rock | off the Lugo rock |
|---|---|---|---|
| outer road to 50 08.54 N 5 01.50 W | 14.8 m | 489 m | more than 800 |
| thence to Carrick Road | 10.6 m | 599 m | 366 m |

- **The schooner of `anchor-tideway`,** with 569 and this file, lets go at 29,191 s and is in port at 29,220, and never touches.
- **One thing to know:** the mark counts as reached four cables short. From there the line on to Carrick Road passes the Black Rock at 144 metres, with 4.5 m of water, inside the cable at which the game strikes her on it. The schooner did not do so. It is fault 500's rule that is to close it.

## The pilot, and the wind at E: not worse than the trunk, but better. OBSERVED.

The frigate given to him a mile south of the outer road, twelve knots, ten winds at three hours, thirty games on each tree, four hours allowed:

| | trunk | 9e21b90df |
|---|---|---|
| berthed | 16 | 15 |
| brought up and waiting | 9 | 14 |
| aground | 5 | 1 |

- **With the wind at E and ENE the trunk puts her aground in five of six,** once on the Black Rock itself. Here none of the six strikes: one is berthed, and five wait outside and he says for what. The report's "berthed, three of three" at E is of its own setting and does not hold in mine. So waiting there is no must and no edge.
- **One game is worse:** wind ESE, two in the afternoon. The trunk berths her in 26 minutes. Here he steers her NE by N for the mark at thirteen minutes and gives no order for eighty; she loses her way and is on the mud at 108 minutes, north-east of the rock. One in thirty, and his silence with a ship that does not answer is case 7's matter. An edge.

## The new question of every port's track

It is asked of every port: 127 files, 658 legs; thirty ports have no track. OBSERVED. I worked the ten again by my own sum and they are true, each at the distance given.

**They are not the only ones. SHOULD 1: the test asks less than the keel does.** It fails a track only inside a danger's own written size. The game strikes a ship within that size **or a cable, whichever is more** (`Chart.danger_under`), and ninety of the 329 dangers have no size at all, so no track can ever fail on them. I ran a frigate's keel along every track at the datum with the game's own question:

| port | tracks that strike and are not on the list | on |
|---|---|---|
| Plymouth | `to_sea`, `in` | the Knap, 128 m; no size written, and dry at the datum |
| Oporto | `to_sea`, `in` | the Filgueira, 118 m, for a size of 100 |
| Port Mahon | `to_sea`, `in` | the reef off St Philip's Point, 173 m, for a size of 100; a metre over it |
| Djidjelli | `in` | its reef, 391 m for a size of 500 |

Plymouth's Knap is where a frigate struck in my reading of case 7, and the two reefs at Port Mahon's mouth are where three of ten struck in my reading of 500. So these are not figures only.

Least mend: ask `danger_under` along each leg, for the draught that the road holds; or in the sum `max(f.extent_m, units.CABLE)`; and put the seven on the list by name, with their reason.

**SHOULD 2: a danger beside the end of a leg is not seen,** because `line_passes` leaves out what lies before the leg's beginning or beyond its end. That is why Djidjelli's `in` is missing, by the test's own measure: its outer road lies inside the reef's size. To ask the keel cures this too.

Neither touches Falmouth, so the stage need not wait for them.

## The changed tests. READ, and 27 of them run and pass.

- **`tests/test_captains.py`** asserts the same plan with the one mark more, in its place between the two roads, and the kinds of the last three legs for the last two. It protects what it did: the order of the marks, and that she goes to sea and comes in by the outer road.
- **The pilot who keeps her off the Black Rock** is held on the old track, over the rock. That is right: with the new one he has no rock to keep her off, and the test would hold nothing.
- **Falmouth's own test** holds ten metres, and the mark to the east of the rock.

## NOT TRIED

Falmouth's hundred bound out: `to_sea` is not changed, and that none moves is INFERRED, as the builder says. My games of captains bound in did not reach the harbour in six hours on either tree, and the thirty or so that ended are the same on both. Windows; the nine situations.

The scripts are in `reader/falmouth-way-in-38/`.
