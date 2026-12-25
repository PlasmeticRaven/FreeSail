# The reader's twenty-fourth verdict: a standing order's firing is asked at the door (b074ef51)

Read and run on the stage 90f1ad96 (tree 9de1a533), against edf500e8, on Python 3.11.18. OBSERVED unless I say READ or INFERRED. No real agent program was started.

**b074ef51: PASS WITH FINDINGS. No must of its own, one should, one may.** The fault it mends is closed, by my own hand.

**One must beside it, older than the commit (sent early): from another ship's deck, the player's own ship answers to a name that deck has not had.** Typed orders have the fault at edf500e8 too; the firing passes through the same hole.

## MUST, on the trunk and not of this commit

**M1. The player's ship is never held back from another hull.** A merchant brig lies six cables from the frigate Amazon and has her as "a frigate" only (`name_known` says False). A model captain is seated in the brig:

| the order | "the Amazon" | "the Nonesuch" |
|---|---|---|
| `chase …` | **gives chase to her** | refused |
| `take a bearing of …` | **"A frigate bore W by S, six cables"** | refused |
| `the bearing of …` | **"W by S (254°)"** | "not in sight" |
| `make out …` | **the glass goes to her** | refused |
| `hail …` | **"beyond hail, 7.2 cables off"** | refused |
| `standing order "p": every 3 minutes then chase …` | **fires, and gives chase** | refused at the firing |

Another brig in sight, the Fly, is refused by name and by id, as she should be.

*Cause (READ, and borne out by the mend):* `sail_keys._not_had` lists the vessels of the root world, where the player's ship is not one, and `_own_ids` takes her out for every asker.

*Least mend, tried in a copy:* take the list from the asking hull's own world, leave out only the asker's own ship, and let `_guessed_in` look her name up there. All six rows are then refused. Of the 199 tests of keys and of moves between hulls, 196 pass with it and 3 fail, all in `test_between_hulls`: their stand-in captain says "send the boat to the Amazon" from the brig, by the name his deck has not had, and is now refused. That is the rule working, but it means that a captain bound for the player's ship must have her name first, or say "the frigate". That is yours to rule.

## What was asked

**1. The scene that found it.** `every 3 minutes then chase the Fly`, entered with no Fly on the sea; she comes, half a mile off, her name not had. Every firing is refused: "Nothing in sight answers to 'fly' …", and there is no chase. Beside a twin sea where the same ship is called Quorra, the log is letter for letter the same. With her name had, it fires and gives chase.

**2. Every order that can be carried.** 55 forms: every one in the tests' table for the deck and the boat, and signals, guns, boarding, towing, courses, two and three orders in one, an order that enters another. Each with the ship in sight before the entry, coming after it, and at eighty yards: 165 pairs of games, the two seas alike but for her name.

- **Nothing is done by a name not had, in any of them.** The course, the position, the other ships and the chase are the same in both seas.
- **The entry is the same in all.**
- **The refusal in the log differs for two orders.** These are the rest of 175:

| | a name not had | a name of no ship |
|---|---|---|
| `the bearing of the Fly` | "order not carried out …: Nothing in sight answers to 'fly' …" | "The bearing of the Fly: not in sight." |
| `send the boat to the Fly` (alone, or with somebody) | the same, naming the strangers | refused in the boat's own words |

`hail` and `say to` are not taken into a standing order; both names are refused alike at the entry.

**3. The entry.** 720 pairs: 60 forms, at the page, at a station and at the typed prompt, in sight and forty miles off, at a cadence and at sunset. The answer, the log's lines, the journal, the save's inputs, the book, and the book read back: **no pair differs.**

**4. Keys and ids.** (`chase`, and others; her name not had unless I say)

| entered | at the entry | at the firing |
|---|---|---|
| her id | entered as typed | refused as a name of no ship is |
| her key | refused: "cannot name a sail the deck knows by no name" | |
| a key of no sail | refused | |
| "Flŷ", "Ｆｌｙ" | entered as typed | refused |
| her key, her name had | entered as "the Fly" | gives chase |
| her id, her name had | entered as typed | refused |

Nothing is told that the deck has not earned.

**5. Whose deck.**
- *A model officer's own order*, with the deck and leave to chase: `make out the Fly`, `the glass on the Fly` and `chase the Fly` are entered, and refused at the firing, alike in the two seas. `make out the merchant brig` is carried out.
- *A model captain of another ship:* judged by that ship's own deck, but for M1.
- *A posted sheet:* the same as a typed order.
- *A game captain's own book:* not asked. The `encounter` scenario for an hour and a half, three ships and 49 firings: every ship's log has the same digest as at edf500e8.

**6. The four mended tests.** (a), (b) and (d) asked that a hidden name or id be refused at the entry. They now ask that it be entered as a name of no ship is. What they protected is asked by the new tests of the firing: in part. **Something is given up: see S1.** (c) loses one line and gains one; nothing is given up.

**7. A save between the entry and the firing.** The Renard's scene, three orders (`chase`, `keep station`, and `chase` with `the bearing of`): by checkpoint and by replay the same refusals at the same ticks, and the same digest 25 minutes on. Saved again after firings and replayed: the same.

## SHOULD

**S1. The tests of the firing ask it of `chase` and `keep station`, by a name, as the only order, in the captain's own book. What the mended tests used to ask of all the rest, nothing asks now.** Before, (a) and (b) held the refusal for every form that takes a sail, for her id, and for a second order after a first. Four faults put into the firing, each of which finds the Fly again, pass every test:

| planted in the firing | what it does | tests |
|---|---|---|
| an id is let through | "chase ship-1" gives chase | pass |
| only `chase` and `keep station` are asked | "make out the Fly" sends the glass to her | pass |
| only the first order is asked | "set the jib; chase the Fly" gives chase | pass |
| an officer's order is not asked | the first lieutenant's "chase the Fly" gives chase | pass |

The code does all four rightly. *Least mend:* one test that fires every form of the tests' own table (`KEYED`), and her id, on the twin seas; one of two orders in one; one given by an officer.

## MAY

1. A name put in by a key is said in small letters as the order is carried out: "chasing the fly". It is as before.

## Planted faults, in copies

Ten planted, six caught.

| planted | |
|---|---|
| the firing is not asked at all | caught, five tests |
| a game captain's own book is asked too | caught |
| the refusal is said at every firing | caught |
| the refusal is not said | caught, five tests |
| the refusal in other words | caught, two tests |
| a key of a sail with no name let into the book | caught, twelve tests |
| the four of S1 | **not caught** |

I ran each of the four by hand as well, and saw it find her.

## Tests run on the stage

`test_sail_keys` and its six fellows (`_doors`, `_guards`, `_named`, `_orders`, `_ours`, `_pairs`), `test_standing` and `test_between_hulls`, whole, the slow ones too: **463 passed**, none failed.

## Not checked

- A boat's people giving a standing order; night and fog.
- The answer and the log of a typed guess: the later piece of 175.
- The builder's 31 scenarios; I ran one.
- My trial mend of M1 against the rest of the suite.
