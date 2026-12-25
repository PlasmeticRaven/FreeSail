# Verdict 22: the officer told of too few hands, mended (82458458, on the stage `claude/trial-3`, 51b8f96e)

The second reading, by the code. Python 3.11.18, stand-in seats only. The delta against c8a82e03 (cb961caf), the whole against the trunk, be8fab3c. The door's reader plays it.

## The result

**PASS. No must. The must of verdict 21 is closed.** One should and three mays. Two shoulds of verdict 21 stand; the lead's message says nothing of them.

## 1. `freesail/core/world.py`

*What the lines do* (READ): after a station's order is carried out, whoever holds that station now is looked up, and the work of the order is marked with the station's name and which of its seatings this is. Nobody at the station, or no station's order: nothing is done.

| | How | What comes of it |
|---|---|---|
| **A save** | TRIED | The mark is not in it. A replay gives the order again and marks it again. |
| **A checkpoint** | TRIED | The mark is in it, with the work, and loads with it. |
| **A trunk save with orders waiting for hands, on the stage, by its checkpoint** | TRIED | Goes on as it was, to the line: no mark, no new line. |
| **The same, replayed, saved while they waited** | TRIED | The log to the save is the play's; from there on the officer is told and woken. |
| **The same, replayed, saved after** | TRIED | Three new lines, nothing else another; the loader says that it parted. |
| **A trunk save where nothing wanted hands** | TRIED | The same, and no word of parting. |

**The reverse can happen, and does no harm** (TRIED): a build before this one opens a newer build's checkpoint. The stage's save, on the trunk: by its checkpoint it goes on, the mark lying unread on the work; replayed, it lacks the new lines, and the loader says that it parted.

**MAY 1** (READ): the log's own waiting line now has `told` in its data where it is for an officer, and a log's digest is taken over the data too. So an older save that ends between an order's turn and its hands can be said to have parted when no word of the log reads otherwise.

*No game without a station is changed* (TRIED): captive, first-action and convoy, three hours each, every ship's log to the digest as on the trunk.

## 2. Can the mark outlive its officer, or be lost while the officer is there?

Each scene: the cutter, orders waiting for hands. The marks of these were compared by checkpoint and by both roads, saved while the work waited and at the end; all gave the play's lines and marks, but for the pause, whose words my script gave by a way no save records.

| Scene | The mark | |
|---|---|---|
| Stands down, another model seated | **ends: no wake, no line** | TRIED; the must |
| Stands down, the *same* model back at once | ends: not woken | TRIED; MAY 2 |
| A relief's own orders, the second seating | holds: told and woken | TRIED |
| Hands the deck back, and has it again | holds | TRIED |
| Paused, and resumed | holds; the hands that came meanwhile woke nobody | TRIED |
| A reply cut off (`cut_off`) | the seating is not touched, so it holds | READ |
| The game loaded, and a door takes the held station over | the seating is not touched; no other model is let in at a held station | READ, and tried in verdict 18 |
| An officer aboard another ship | holds, in that ship's work and log, and none in ours | TRIED |
| The officer gone aboard another ship in a boat | see MAY 3 | |

**No way was found for it to outlive its officer.** Every seating after a release goes by `reseat`, which counts it. A second harness made at a station that has one would begin again at 1, but no door makes one (READ).

**MAY 2.** An officer who stands down and is back at once is not woken for orders that same officer gave. That is the ruling as given, "of that seating". The log has no line for it either.

**MAY 3** (READ; the officer's leaving the ship's list of stations is TRIED). While an officer is away in a boat or aboard another ship, the ship does not have the station in its list. Work whose hands come then loses the mark for the whole order. Home again, the officer still holds the station and is told nothing of the rest of that order. In my scene the work was done before the boat left.

## 3. The tests

**No test changed gives up what it protected** (READ, and TRIED). Between c8a82e03 and this tip not one line of a test is taken out; four tests are added. Against the trunk one is changed: the answer to "set the royals" was held to be exactly "By the officer of the watch: setting the royals.", and is held now only to *begin* so and go on "Not hands". That is what the hash is for, and the rest of that test is as it was.

What the tests of the hash tell of, each part taken out in a copy:

| Taken out | Tests that fail, of ten |
|---|---|
| the answer's words | 5 |
| the mark | 4 |
| the wake | 3 |
| the wake in flight | 1 |
| the new line | 4 |
| once for an order | 2 |
| the seating, in the runner | 1 |
| told at its turn | 1 |
| "It waits its turn behind" | 1 |
| the seating in the harness alone, or `released` alone | none; the runner's seating holds it without them |
| **the hands let go again after the asking** | **none** |
| "Part of it waits its turn" | none |
| a sleeper not woken | none |

**SHOULD: "nobody is taken" is still not tested** (should 2 of verdict 21). With the letting go of the hands taken out, all pass. The question is still put before any order is given, and so returns at once.

"Once for an order" and the wake in flight, which had no test, are held now.

**Still standing from verdict 21, should 1** (READ): `hands_for` asks for the hands again in a copy of the manning's own steps, where the manning has already left its answer on the work. I found nothing untrue come of it then, and did not measure it again.

## Tests, Python 3.11

`tests/test_officer.py` and `tests/test_checkpoint.py`, slow tests in: 107 passed.

## Not checked

The scene by play, and whether "It waits its turn behind '...'" names the right work: the door's reader's. An officer relieved aboard another ship. The rest of the suite: my plants were run against ten tests of `tests/test_officer.py`.

I changed nothing of the game on any branch; the parts were taken out in a copy, since deleted. My scripts are in `reader/probes/p22`.
