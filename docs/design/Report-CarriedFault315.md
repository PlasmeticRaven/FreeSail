# Carried fault 315: the game stopped when a ship with no captain of her own was made a prize

Found by the chart's reader on 24 December, given to package 134's builder the same day, 20:28 UTC. The mend is bb4a20b8, above the cure of carried fault 282. The scripts are outside the repository.

## In brief

- **The fault.** A merchantman sailing in a convoy has her goal and no captain. When an enemy with no port open to him took her far off, the game stopped for good at that second.
- **Why.** Such a prize is told to "keep company with the Hasard". No form of an intent reads those words. For a ship who has a captain they are taken as a free intent. The captain made for a ship who had none read them strictly, and the error stopped the clock.
- **The mend.** One argument, in `prizes._give_intent`: that captain takes them as a free intent too. Words a form reads are read as they were.
- **The shipped days.** None can move. The mend acts only where the old code raised its error and stopped the game, and all 49 shipped scenarios sailed whole for 24 hours without it on c30ee019, the cure of fault 282 alone. 27 of them were sailed again with this mend and 341's, and are the same (Report-CarriedFault341.md, section 4).
- **One more name can do it, by another road** (section 4). It is carried fault 341, mended in the commit above.

## 1. The scene

| | |
|---|---|
| As found | `dispatches-falmouth`, seed 9, no orders, tick 54,840 (15.23 hours): the French Hasard takes the schooner Prosperous. The same second here. |
| The shortest | A British merchant brig put on the sea with a goal and no intent, a French frigate four cables off, the ports Falmouth and Plymouth. She is taken in three minutes. |

Both things are needed: no captain in the prize, and no port open to the captor. With Brest among the ports the same brig is bound there, and nothing stops. With a captain of her own she keeps his company, and nothing stops.

**The far captors do it, whether or not the player can see them.** The player can meet the same error himself, but only at second hand. A far ship with no captain is never woken, so she never strikes to him. But one who has struck to another far ship, and lies within a mile of him, he may take by `take possession of her`; and with no port open to him that order failed on the same words (section 2).

## 2. What the player met

The game as saved at tick 54,600 was served from the page and run at 60x.

- The guard of carried fault 205 holds. The clock stops, `go` is greyed, and the page and the server's window both say: *"The clock is stopped, by a fault in the game and nothing you did: the second after First watch (20:13), 12 June 1805 could not be finished, and the game cannot go on from it. That second is out of the record, and no order is taken. 'save NAME' keeps the game as it stood before it, and the save loads as any other. What went wrong is written in ..."*
- The file is written beside the saves, with the whole error in it.
- `save` works after the stop, at tick 54,839. **But that save was a dead end on the build that wrote it.** The far ships do the same again, and the next second stops it again.
- **On the mended code the same save loads and goes on.** It is replayed from its orders, since the rules' fingerprint moves, and was run from 54,839 to 55,607. So a player's game stopped by this is not lost.
- The director's order `ship "X": a prize of the Hasard` came to the same words by another road. It was answered "failed, and nothing of it was done", and the game went on. It is now carried out.
- **The player's own order was worse served than the director's.** Given at the World, `take possession of her` raised the error out of the order, and nothing on that road catches it: the terminal's console raises it too, and the served page's handler has no guard there (by reading; not tried through the page). She was left British, no longer struck, with none of his people in her and no record as a prize, so no later order could take her. The clock was not stopped. On the mended code the same order puts Mr Blake and 8 hands aboard her. It is the same line that mends it, and the new tests do not try this road.

## 3. What the prize does now

She does what a prize who had a captain already did. In the short scene the two were sailed side by side for three hours, and at each hour their distances from him, and the miles they had sailed, were within three hundredths of a mile of one another.

- **A frigate's prize keeps his company**, four or five miles off while he chases.
- **A privateer's prize lies to where she was left, and he sails away from her.** His doctrine parts from his prizes, and "keep company" is a free intent, which no captain of the game's own sails by. This is older than the mend and the same with a captain or without. It is said here because more prizes will now be seen to do it.

## 4. The same shape elsewhere

Every place that gives a captain an intent in words the game writes itself:

| Where | The words | If they are not read |
|---|---|---|
| `prizes._give_intent`, a captain made | "carry the prize to <port>", "keep company with the <captor>" | **Stopped the game. Mended here.** |
| the same, a captain already there, and her hull's | the same | A free intent. Safe. |
| `prizes.retake` | her old intent or her goal | Caught: she lies to. |
| `command._settle` | the player's own words for a ship left | Read before anything is done, and refused in words. |
| `captive._course_for_port` | "bound for <port>" | Caught: he keeps his intent, and the record says so. |
| `squadrons`: the goal by the book, the goal restored, a straggler lost | the set's goal, "bound for <place>" | Caught. |
| `regimes.commission` and `_sail` | a nation's stations, "bound for <port>" | Read before, or caught and told in her story. |
| the business's new ships (`business._put`) | trade, fish, convoy, blockade, station | Caught: she is not put on the sea. |
| a World's own captain, and a woken hull's | the scenario's intent | Caught, and kept as his error; a woken hull takes her far captain's intent as it is. |
| `ships.port_course`, a far ship's new course | "bound for <port>" | Caught by the far order, and refused in words. |
| the cartel (`captive.put_cartel`), by the director's order alone | her goal, "bound for <port>" | The order fails, by reading; not run. |
| the world order `ship "X": intent` | the director's words | A free intent. |
| `business.transact` (two places) | "trade <tons> of <good> from <port> to <port>", "bound for <port>" | **Not caught.** |
| `fishing.captain_work`, `FarCaptain`'s fishing | "run home to <port>" | **Not caught.** |

**No ship's name can raise in the last two rows; they name only ports and goods.** So every port, good and fishing ground was tried in every form above, in the world of every shipped scenario whose waters or ports differ, and with all 127 ports together: some 271,000 sentences.

- **One name of 127 is not read: "the Goletta, the road of Tunis".** `Ports.find` takes "the" off the words it is given and not off the port's own name, so a port called "the ..." is not found by its name. Five others so called are found by their ids or by a mark on the chart with the same id.
- **Two more are read wrongly and raise nothing.** "the Road of Hyeres" and "the Mole of Girgenti" are taken for the marks of the chart by those names. A trader bound there is bound for a mark and not for a port.
- **It stops a game by the same guard, and it has been seen to.** A trader was told to "trade 40 tons of corn from Bona to la-goletta", by the port's id, which is read. She came in, sold, and lay her time in the port. When her next voyage was written, at tick 132,959, the game stopped: "the chart knows no place named 'the Goletta, the road of Tunis'".
- It wants a scenario or a director to name that port to a trader. The game's own business can bind no one there unless the scenario lists the port.
- No shipped scenario lists the Goletta. `agincourt-sound` lists the Road of Hyeres.
- **It was given the number 341 and mended in the commit above this one** (Report-CarriedFault341.md): the name is found, and none of the unguarded places can stop the game.

## 5. The checks

- **Lint and format:** clean.
- **The push check** (the fast tier on Linux, three shards) on bb4a20b8 was cancelled by the next push. It is green on 5d083577, which stands on it, and was asked again on ebe44b0d: still waiting in the cloud's queue on 25 December, 01:15 UTC. The lead is told of it when it is done. The whole suite was asked of the cloud the same hour (run 318) on 03229001, which stands on this commit and holds the in-port guards and the day's trunk as well.
- **The two new cases** (`tests/test_prizes.py`), a ship with no captain taken by a captor with a port open to him and with none: 14 and 6.5 seconds. The case with no port fails without the mend. The other passes with it and without: it holds the voyage home as it was.
- **The known truths and the slow tests** were run once for 315 and 341 together, on 5d083577. What was run, what was not and why is in section 5 of that report.
