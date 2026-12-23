517eaab5 PASS; 9626a4f6 PASS; f6c1c2ae PASS; 40697cec PASS WITH FINDINGS (one MUST); 4485b2b8 PASS: another station's word is no longer leave and "do not" now forbids, but "I forbid you to tack ship" and "belay that" still leave the officer free to do it, and an opposite order does not end the one before.

Read and played at f68eb9ff (`claude/trial-2`), beside 517eaab5 (the reading of the captain's words before 40697cec) and 91668d57. 1a789a66 is the trunk's merge: nothing to judge. Python 3.11.18, Linux. The models were scripted stand-ins. "Observed" is what I ran; "by reading" is not.

## In plain words

- Told "do not set the royals", the officer may not now set them. "Steer west" is no longer leave to steer north.
- Only the captain's words are leave. The master, the lookout and the boatswain can say what they like.
- But the reading knows only some of the words that forbid. "I forbid you to tack ship", "you are forbidden", "call me before you tack ship" and "belay that" are still taken for leave.
- The newest word stands only when it names the same order. Told "steer west" and then "steer north", the officer may still steer west.
- It now refuses some things a captain plainly orders: "do not fail to tack ship at eight bells".
- An officer refused is not told how to get leave. A model has it in its brief; the player has it nowhere.

## MUST

**M1 (40697cec). Plain words that forbid are still leave.** OBSERVED, the player's officer and a model's, without the deck.
- The captain: `tell the officer I forbid you to set the royals`. The officer: `set the royals`. "Order: set the royals."
- The same, by the reading of the words: "you are forbidden to tack ship", "forbear to tack ship", "leave off trying to tack ship".
- **Leave that waits on the captain:** "call me before you set the royals" (played), "before you tack ship, call me", "ask me before you set the royals", "wait to tack ship till I come up", "tack ship when I give the word".
- **Leave taken back:** `tack ship`, then `belay that` (played), or `as you were`.
- It is no worse than before the commit. But it is carried fault 296 itself, in words a captain uses, and the message says "and no more".
- Least mend: "forbid", "forbidden", "forbear", "refrain" and "leave off" among the words that forbid; "before you", "till I", "until I" and "when I say" to hold the clause; and "belay that" and "as you were" to end the word before.

## SHOULD

**S1 (40697cec). The newest word stands only over the same order.** OBSERVED.
- Told `steer west` and then `steer north`, the officer may `steer west` still: "Helm ordered: steer W (270°)."
- By the reading of the words, the same for `set the royals` then `take in the royals`; `heave to` then `fill away`; `bear away two points` then `come up two points`.
- An officer would hold the later word to have ended the earlier. The message says "his newest word of a thing stands", and a course is one thing.
- Least mend: a later course ends an earlier; a later word on the same sail or yard ends an earlier on it.

**S2 (40697cec). Orders plainly given are now refused.** By the reading of the words; the first is played. All were covered before.
- **A forbidding word that commands:** "do not fail to set the royals", "do not forget to heave the log", "don't hesitate to reef the topsails", "never mind the royals, set the topgallants", "why not set the royals".
- **One that belongs to something else:** "do not wait for me, tack ship", "don't call me, just tack ship", "not later than noon, tack ship", "you need not call me to tack ship".
- **A word of the captain's own before the order:** "I must sleep, tack ship at eight bells", "I have marked the chart, steer west", "I was wrong, tack ship".
- Least mend: "fail", "forget", "hesitate", "mind" and "wait" after the "not" do not forbid; and after a comma an order that begins with its own verb is a new one, unless the clause before was a bare "do not", as in "do not, on any account, set the royals".

**S3 (40697cec, older). A question, or another's doing, is leave.** By the reading of the words.
- "Shall we tack ship?", "did you tack ship?", "tack ship? No, hold on as we are".
- "Mr Harvey will tack ship", "the *Medusa* will tack ship at noon, keep clear of her", "stand by to tack ship", "it is too dark to tack ship".
- Least mend: a sentence that ends in "?" gives no leave. "Will you tack ship?" from a captain is an order, and would be lost by it: yours to weigh. The rest are for a later package.

**S4 (older, for your ruling). The refusal should name the way to leave.** My reading is below.

## MAY

- **A1 (40697cec).** Two false new leaves I made: "we set the royals yesterday, the topgallants" covers `set the topgallants`; "mind the hands who clew up the foresail, the topgallants" covers clewing those up. Nobody is likely to say them.
- **A2 (517eaab5).** A game saved before it, with another station's word in it, keeps that word as leave for as long as it is played; the captain's words after the load go to the same one list. Observed: the master's "tack ship", in a save of 91668d57. The code says so and the message does not. The other stations' lines begin with their names, so they could be told apart at the load.
- **A3 (older).** The refusal without the deck says to a model "until then no order is given", and its brief "you give orders only while you have it". Neither is so: what the captain told it, it may do. A model that believes them will not try.
- **A4 (older; for your knowledge).** With the deck, a word that forbids what is already the officer's holds nobody. Observed: with the deck, "do not set the royals", then `set the royals`: done. With the general authority, "never tack ship in the night", then `tack ship`: it passes. The words are read only for leave they give, and never as a bar.

## 40697cec: the captain's words

**The 89 and the 36.** I could not read a fair sample of them. The tuning notes give two or three of each in words, and the rest lie in saved games kept in the repository, nearly all of them the owner's, which I did not open. If the builder writes the 125 out, I will read them. What I read instead:
- **The notes' and the tests' own examples:** the officer would have held as the new reading does, in every one. "I'll go below to rest" bids nobody go below. "Steer NE by E ½ E" is not `steer NE`. "Clew up the foresail and the topgallants" bids both.
- **Captains' real words from the written notes in the repository** (347 lines of "tell the officer ...", some of them twice, and not from saves). I tried every piece of each that reads as an order of the ship. 300 pieces are covered before and after, and 44 no longer.
  - **Most of the 44 are right to go:** "I'll keep trying to shoot the gear", "Nay, we shan't chase", "then I'll try and get her under way", "we shall steer west by north" of `steer west`.
  - **Two read wrong,** and are S2's kind: "Do not forget a trim there", and "No need to fight for the exact mark, you can keep off the wind".
- **About a hundred and fifty sentences of my own,** set against what I judge an officer of the period would hold himself bidden to. They were made to find faults and are no measure of how often they come. Those that matter are above.

**In play,** the player's officer and a model's alike:

| The captain tells | The officer asks | |
|---|---|---|
| set the royals; take in the royals; set the royals | `set the royals` | done |
| do not set the royals | `set the royals` | refused |
| steer west | `steer north` | refused |
| steer west; steer north | `steer west` | **done: S1** |
| tack ship; belay that | `tack ship` | **passes: M1** |
| I forbid you to set the royals | `set the royals` | **done: M1** |
| call me before you set the royals | `set the royals` | **done: M1** |
| do not fail to set the royals | `set the royals` | **refused: S2** |
| set the royals | `set the main royal` | refused |

- The last: a part of what was told is refused. An officer told to set the royals would think himself bidden to each. It was so before.

## What a refused officer is told

- **Without the deck.** A model: "The officer of the watch has not the deck: the captain gives it with 'you have the deck', and until then no order is given." The player: "... an order waits for 'you have the deck'."
- **With the deck.** "The officer of the watch may not tack ship without the captain: a manoeuvre (tacking, wearing, heaving to, filling away) is the captain's." A course, heaving to and the like add the way out of a danger.

**Could a model find the way to ask?** Yes, but not from the refusal.
- Its brief says it once: "unless the captain's word allows it: either a named thing ('you may tack ship'), or his general authority to work the ship ('you may work the ship')". And `ask the captain may I steer west` works: it is put to him.
- The brief is far behind it when it is refused. The refusal names whose the order is, and stops. "Without the captain" says that leave is needed, and neither that it can be asked for nor how.
- Where a danger is the way out, the sentence does name that way, in the very words to use. So the one way it is shown is the danger, and a model wanting only to tack may be led to plead one. That is the reason I would change it. (My judgement: no model was asked.)
- **The player at the officer's seat has no brief.** With nobody at the captain's station, `ask the captain ...` answers "There is no captain at the station". There the player is the captain too, and is not told that `you may tack ship` is the word.
- **My reading:** add one clause to the refusal, "the captain allows it with 'you may tack ship'; ask him with 'ask the captain ...'". The words are the owner's to settle.

## 517eaab5: another station's word

OBSERVED, the player's officer and a model's, without the deck.
- **The master and the lookout,** as models, tell the officer "set the royals": refused. **The boatswain,** through the director's `say as`: heard on deck, refused. The surgeon's was said in the gunroom and never reached the quarterdeck.
- **The captain's word after it:** done, each time.
- **What the player sees:** the word as before, "The master (Mr Harvey), on the quarterdeck, to the officer of the watch: set the royals", and it stays with what was told. Then, on trying it, the common refusal. Nothing says that the master's word is no leave.

## f6c1c2ae and 4485b2b8: the full disk

OBSERVED. A consort's officer leaves, with the saves folder good and with a file in its place.
- **In the middle of a second:** the owner is told on the server's window, "the game could not be saved to ...", and the seat's list is empty. The clock goes on.
- **Between seconds:** the caller meets the error, as before.
- **Nothing in the game is changed.** Every ship's log, all the model was shown and its journal are the same, word for word, good disk or bad. The log says nothing of the disk; it still says "The game is saved", in both. Those words are the owner's to settle.
- The folder that cannot be made no longer stops the clock.

## 9626a4f6

- The save at a leaving is as I passed it at 91668d57. I ran three of those games again at f68eb9ff (a consort's officer; the first ship's with a consort followed; four leaving in one second) and compared every value: the same, at once and after half an hour, but for the act noted a second late that I told you of.
- A second worked within another: by reading only. I found no way to meet it in play.

## Tests

- `test_knowledge.py`, the cases of what was told, whose word is leave, and the officer's own orders: 36 passed.

## Not checked

- The 125 orders themselves.
- A real model refused.
- Whether these sentences come often in play.
- Windows; the whole run; the code's side.
