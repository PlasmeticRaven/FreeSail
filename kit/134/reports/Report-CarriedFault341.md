# Carried fault 341: a port was not found by its own name, and the game stopped

Found by package 134's builder on 24 December while mending carried fault 315, and given to the same builder that day, 21:50 UTC. It is a commit of its own above 315's mend. The scripts are outside the repository.

## In brief

- **The fault.** The game writes some voyages itself, in words, from a port's name. One port of 127, "the Goletta, the road of Tunis", could not be found by its own name. A trader who had sold her cargo there stopped the game when her next voyage was written.
- **The mend of the name.** `Ports.find` now reads a port's name as the chart reads its own names. Every port of the files is found by its name and by its id, and nothing that was found before is lost.
- **The guard against the stop.** The three places that gave a captain such a voyage unguarded now ask first whether he can read it. A port he cannot find is passed over with a line in the ship's story, or in the log of a ship with her company aboard. This is tested with the name's mend taken away, whatever the name.
- **What moves.** @@MOVES

## 1. The names

`Ports.find` took "the" off the words it was given and not off the port's own name. It now uses the chart's rule for both: the case, the accents, the punctuation and a leading "the" count for nothing. One rule for ports and marks also means that an id is found with spaces for its hyphens.

**Every port whose name or id begins with an article.** "Name" is the port's own name, as the game writes it. Its id as it stands was found before and is found now, for every one of them. "Mark" means that the chart's mark of that name was taken and not the port.

| Port (id) | Its name | By its name, before | Now |
|---|---|---|---|
| `la-goletta` | the Goletta, the road of Tunis | **refused, and it stopped a game** | the port |
| `hyeres` | the Road of Hyeres | the mark `hyeres-road` | the port |
| `girgenti` | the Mole of Girgenti | the mark `girgenti-mole` | the port |
| `gulf-of-palmas` | the Gulf of Palmas | no port by `find`; a mark with the same id, so a voyage was right by luck | the port |
| `le-havre` | the Havre | the same | the port |
| `alfaques`, `downs`, `maddalena` | the Alfaques, the Downs, the Maddalena | the port, because the bare name is its id | the port |
| `la-calle`, `la-rochelle`, `las-palmas`, `larache`, `lorient` | La Calle, La Rochelle, Las Palmas, El Araiche, L'Orient | the port | the port |
| `le-palais` | Palais | the port | the port |

As a player or a model may type them:

| Typed | Before | Now |
|---|---|---|
| "Road of Hyeres", "Mole of Girgenti" | the mark | the port |
| "the Goletta", "Goletta" | no port; the chart's mark, whose id is the port's | the same |
| "la goletta", "le havre", "le palais", "gulf of palmas", "porto palo", "st pauls bay" | the same | the port |
| "st marys" (Scilly), "san sebastian de la gomera" | the island, and the town | the port |
| "Calle", "Rochelle", "Palmas", "Araiche", "Orient" | refused in words | refused in words |

- **Only "the" counts for nothing.** "La", "El" and "L'" are part of those names, and "Palmas" alone would be two places. They are refused in words, as before.
- **The test** takes all 127 ports over the whole chart: each by its name, its id, its id in words, in capitals, and with and without "the". Each is that port and no other, and a voyage written from each name is a voyage to that port.

## 2. Who asks for a port by its name, and what follows when there is none

**Three could stop the game.** Each gave a captain words within the game's own second, where nobody is there to be told that they were not read.

| Where | Before | Now |
|---|---|---|
| `business.transact`: a trader's next cargo, or her passage home | stopped the game | The best route whose port he can find, by its name or else its id. Each one passed over is in her story, and nothing is bought for it. With no route and no way home her cargo is sold and she is gone from the sea, as a trader with no route always was. |
| `FarCaptain._fishing`: a far fisherman's run home | stopped the game | Home by the port's name or else its id. With neither she lies to, and it is in her story. |
| `fishing.captain_work`: the same, with her company aboard | stopped the game | The same, and it is in her log. |

**All the others already answered, and are unchanged.** Those marked * are tried in the new test with nine odd names, and with a port that is found.

| Where | When there is no such port |
|---|---|
| `captains._place_id`, every intent: tries the port, then the chart's marks, the fishing grounds and a position | Refused in words. Who catches it is in the report of fault 315, section 4. |
| `captains.read_intent`, "blockade <port>" * | Refused in words; by the director's order, a free intent. |
| `ships.place_position`, a goal | Nothing found; the goal is refused in words. * |
| `crews`, a far ship's "shape a course for" | Tries the chart, then refuses in words. |
| `reckoning.place_of`, the prompt's course and distance * | The chart is asked first; refused in words. |
| `business.draw_convoy` * | Refused in words. |
| `business`' own draws, which name ports by the same words | Caught: the ship is not put on the sea. There is no line for this, since there was never a ship. |
| World orders: in ordinary at *, a ship of <port> *, a message at * and by a cutter from *, a port's closing, price and court *, a person made ashore * or leaving the ship * | Refused in words: "is no port of the world", or the order's own form. |
| The doubts said beside a message, a port, the court and a person put ashore | No doubt is said; the order itself then refuses. |
| A thing made ashore at a port * | Refused in words. |
| The director's reading of a port * | "No port named ..., the ports of the world: ..." |
| `dealings.find` | Passes the question on. |

## 3. The tests

- **`tests/test_ports.py`:** every port by its name and its id, as above.
- **`tests/test_business.py`:** a trader in Brest, with Brest and her own port given nine odd names in turn. They are the Goletta's; "the Road to Ruin", "Anywhere from Hence", "Hull via Goole" and "Berth within 5 miles", which hold the joints of the game's own sentences; one of the chart's ignorance; one of dots; "the" alone; and none. She sails for the same port each time.
- **The same names for a fisherman's port,** far and with her company aboard.
- **A port that no captain finds by name or id:** the next route is taken, the line is in the story, and nothing was bought for the first. With every port lost, she is gone and the clock runs.
- **The sweep of orders** in section 2.
- @@FAILBEFORE

## 4. What moves

@@MOVED

## 5. The checks

@@CHECKS
