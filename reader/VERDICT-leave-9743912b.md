**NOT YET** on 9743912b (the delta over 83f6895b; carried fault 296). M1 is closed. M2 is closed as I first played it, but not where our own ship had another order earlier in that second. And the case the lead asked to have weighed is real: a visitor's leave now stands at the checkpoint that 83f6895b rightly lapsed. Two musts, one cause, one small mend, which I tried. No should.

Python 3.11.18, scripted stand-ins only. No file of the game was changed. Every game was made on 10afb4b7 by typed orders and `follow`, unless marked, saved, and opened by the checkpoint and by a replay of the acts. All tried unless marked read.

## In plain words

With the game paused, the order things were done in is sometimes read wrongly. So a word given from the player's boat is kept, and a word given from the player's own deck is thrown away.

## MUST

Each row is all in one second.

**M3. Leave given from the boat stands. Worse than 83f6895b.**

| From the Amazon | 83f6895b, checkpoint | 9743912b, checkpoint | replay |
|---|---|---|---|
| `send the boat to the X with Captain Bowen`; follow the X; `you may heave to` | lapses, said | **stands, nothing said** | none |
| the same with `tell the officer of the watch to set the royals` | lapses, said | **stands, nothing said** | none |
| the same with `heave the log` to our own ship after the boat | lapses, said | **stands, nothing said** | none |

Ten seconds run between the boat and the word, it lapses rightly.

**M4. M2 again, where our own ship had an order first.** `heave the log`; follow the X; `you may tack ship`; follow the ship; `send the boat to the X with Captain Bowen`. Then, aboard her, `you may heave to`.
- The checkpoint: both lapse, "tack ship; heave to", as on 83f6895b. The replay: tack ship stands.

**The one cause, tried:** `_came_first` looks for the order that sent the boat among the lines *up to* the `boat.away` line. In play that order's own line comes *after* it: "The launch away for the X with Captain Bowen", then "Order: send the boat ...". So it finds none (M3: the word stands), or the one before (M4: the boat is put at `heave the log`).

**Least mend:** for a `boat.away` line take the first order's line from there on, in that second. The word's own line is read rightly as it is. I laid such a mend on from outside: these four games, the two in one second or near it that were right already, and six of the first round's, twelve in all, had the same leave by both roads, and the six tests pass.

**The test does not see it:** `test_his_word_and_his_boat_in_one_second_...` has the word before the boat and nothing before the word, where finding no order gives the right answer by chance. The two games above, M3's first and M4's, are the ones it wants.

## Closed, and still right

- **M1:** another frigate's captain sent home in our boat, and a merchant's master in our schooner's: the captain's own word stands by both roads, and nothing is said.
- **M2 as first played:** tack ship stands, heave to lapses and is said.
- **The sentence** now says "by one who was not her captain", which is true from the quay and of a prisoner too.
- **A visitor's leave** lapses by both roads: a merchant, a frigate, from our schooner, home again at the save, and in the same second as asking for the boat home.
- **The quay:** what was given from it lapses, what was given before the landing stands. **The prisoner's `tell`** lapses at the checkpoint (that scene has no replay).
- **The trunk's own saves:** the seven open to the letter as they do on the trunk.
- **Down into our own boat by `go to the boat`,** before or after the word in one second: the two roads agree, as on 83f6895b.

## What I did not check

- Two orders of the same words to two ships in one second. The whole suite; Windows; a real model.
- What was named as not under reading.
