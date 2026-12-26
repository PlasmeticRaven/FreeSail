**NOT YET** on 83f6895b (the last piece of carried fault 296, beside 0335b5bfd). A visitor's leave does lapse at the checkpoint, and is said. But in two cases the captain's own word, given from the player's own deck, lapses with it and is called a visitor's; the replay has it standing, and so has the trunk. Two musts, one should.

Python 3.11.18, scripted stand-ins only. No file of the game was changed. The games were made on 10afb4b7 by typed orders and `follow`, unless marked; each was saved and opened on 83f6895b by its checkpoint and by a replay of the acts. All tried unless marked read.

## In plain words

- Ask the captain of another frigate to dinner and send that captain home in your boat, and the game takes the trip for yours. What you then tell that ship's officer from your own deck is thrown away when the save is opened.
- With the game paused, tell her officer something from your own deck and then send yourself across: that is thrown away too.

## MUST

**M1. Her captain's boat trip is taken for the player's.** From the Amazon: `send the boat to the X for Captain Pope`, and later `send the boat to the X with Captain Pope`. The player never leaves the Amazon. Then, following the X: `you may heave to`, and `tell the officer of the watch to set the royals`.

| | checkpoint | replay |
|---|---|---|
| the trunk | both stand | both stand |
| 83f6895b | **neither stands; "given ... by a visitor aboard her has lapsed: heave to; set the royals"** | both stand |

- **Cause (read):** `_her_captains_voice` knows the player in a `boat.away` line by the person's id, and ids are posts. Another frigate's captain is `captain`, as ours is; a merchant's master is `master`, as our schooner's is. I played both pairs, with the same end. With our frigate and a merchant the ids differ, and it is right.
- **Least mend:** know the player in that line by name as well, as in the other two kinds of line.

**M2. A word given in the same second as the boat leaves.** Following the X from the Amazon's deck: `you may tack ship`; then, no second having run, `follow the ship` and `send the boat to the X with Captain Bowen`. Aboard her: `you may heave to`.

| | checkpoint | replay |
|---|---|---|
| the trunk | both stand | tack ship stands |
| 83f6895b | **neither stands; "tack ship; heave to" by a visitor** | tack ship stands |
| 83f6895b, five seconds run between the word and the boat | tack ship stands, heave to lapses | the same |

- Orders given with the game paused all fall in one second, so this is common play.
- **Cause (read):** the lines are taken up to and with the word's own tick. The word is in her log and the boat in ours, and nothing says which came first.
- **Least mend:** within one tick, go by the order of the save's inputs, which has the word before the boat in this save.

## SHOULD

**S1. The sentence is untrue where the player was never aboard her.** Landed at Falmouth from the player's own schooner, and following a brig in the road from the quay, the player told her officer `you may heave to`. The leave lapses, rightly, but is said to be "by a visitor aboard her". By the code it is the same for a word from a boat (read).
- **Least mend:** say "by one who was not her captain" in place of "by a visitor aboard her".

## (a) Does it do what it says? The other games

| Given to the X's officer | 83f6895b, checkpoint | replay |
|---|---|---|
| aboard her, "you may heave to" and "set the royals" (a merchant, a frigate; our frigate, our schooner) | none; said | none |
| from our own deck, following her | stands; nothing said | stands |
| aboard her, and home again at the save | none; said | none |
| from our own deck, one of two taken back there | the other stands | the same |
| from our own deck, then her captain's trip in our boat after it | stands | stands |
| **not tried by its builder:** from our own deck "you may tack ship", then landed at Falmouth and from the quay "you may heave to" | tack ship; said (S1) | tack ship |
| **not tried by its builder:** a prisoner aboard her captor, "tell the officer of the watch to set the royals" and to tack ship | none; said | not to be had: see below |

- Wherever a leave lapsed, the player and the station were told in the same words.
- **The prisoner:** the older build took what was *told* and refused `you may heave to`. On 83f6895b the same words said live give no leave, so the checkpoint is right. The scene is a test's, whose captor is put on the sea by hand, so its replay has no captor.

## (b) Is anything worse that works on the trunk?

- **Seven games made on the trunk** (a visit, her captain's trip, a word from our own deck, one taken back, one before a visit with and without time between, and none): opened by both trees and both roads, the same to the letter, and nothing said. The two musts are of older saves alone.
- **A game with no leave in it,** made on 10afb4b7 and on the trunk: hears nothing.

## The tests

- `tests/test_leave_a_visitor_gave.py`: 4 passed. With every word taken for her captain's, the first fails; with none taken so, three fail. The one on what was taken back passes either way, as its ruling has it. No test has another ship's captain in a boat, or a word and a boat in one second.
- `tests/test_knowledge.py`, those of older saves and builds: 17 passed.

## What I did not check

- `tests/test_between_hulls.py` was stopped by its time limit after 24 passed and none failed.
- The player seated as our officer on a visit; a player who has taken command of another ship since. The whole suite; Windows; a real model.
- Fault 451 and the rest named as not under reading.
