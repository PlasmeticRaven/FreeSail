# The code reader's verdict: 517eaab5, 9626a4f6, 1a789a66, f6c1c2ae, 40697cec, 4485b2b8

Read at the stage 32e1143a (tree 0bfbca82), 23 December. "Observed" is what I ran; "by reading" is what I did not. No real model, no agent program, no saved game of the owner's; every game here was made by my own scripts with scripted stations. Nothing pushed.

| commit | verdict |
|---|---|
| 517eaab5 | PASS WITH FINDINGS (two should, one of them the builder's own) |
| 9626a4f6 | PASS WITH FINDINGS (one may) |
| 1a789a66 | PASS |
| f6c1c2ae | PASS WITH FINDINGS (one should, two may) |
| 40697cec | FAIL (one must, found later while reading the tip f6335e53; three should, two may) |
| 4485b2b8 | PASS |

One must, D0 on 40697cec. The digests, saves, checkpoints and replays hold.

## 517eaab5: the captain's words by themselves

**Asked: save, checkpoint and replay alike?** Yes, observed. The master, a model, told the officer "set the royals" by his own reply; the captain then told him "heave the log". The game was saved and loaded by its checkpoint and by its replay, once with the player as officer and once with a model. In all four, `told` and `bidden` equal the play's, the log's digest is the play's, and the loader reports nothing. The JSON save does not hold `bidden` as such; the replay makes it again from the words.

**Asked: a game saved before it, loaded after?** Observed, saves made at 91668d57 and loaded at the stage:
- By replay: `bidden` is made in full and another station's word is no leave. Orders the old rule allowed are kept as played and the log's digest is the same (player and model).
- By checkpoint, the usual road: the officer holds no `bidden`, and never gets one. See A1.

**Asked: same digests with no other station's word?** Yes, observed. My games of a consort's captain leaving and of the first ship's officer leaving, each run on 2,400 s and more past the save, end on the digests they had at 91668d57 (baa1f8926d1056b2, eb61b8fa0e888042, 8423ef924d915927). Each also equals its own checkpoint over the whole World (about 175,000 and 141,000 values, no difference).

- **A1, should (observed).** In a game taken up from an older checkpoint, another station's word stays leave for the rest of the game, words told after the load included. At the stage: old checkpoint loaded, the master then tells the player officer "tack ship", and it is leave; the same with a new checkpoint is refused. The comment says such a checkpoint "has the one list", not that new words go on into it. The fault is the owner's kind of game: a save taken up later. Cure: at the first word after such a load, begin `bidden` as a copy of `told`; or read the old list without the entries that carry a speaker's name and place.
- **A2, should: the lead's question on a model captain (observed; the builder found it first, mended in 9e305a60, which I have not read).** I can see it.
  - *Where they are told apart:* `put_word` (`agents/harness.py` 5008, `agents/seat.py` 322) goes by `speaker is not None`. The speaker comes from `orders/stations.py:_station_speaking`, which is None only for the captain at the prompt, a standing order's firing and the rules' captain. A model captain is a speaker like the master.
  - *What a save then holds:* `bidden` is `[]`, in the checkpoint and after a replay alike. For a player officer his words are in `told` alone, as "The captain (Captain Bowen), on the quarterdeck: set the royals". For a model officer they are in neither list.
  - *What it changed:* for a **player** officer under a model captain it is new with 517eaab5: his order was accepted at 91668d57 and is refused at 517eaab5 and at the stage. For a **model** officer it is older: no leave at 91668d57 either.
  - *For the mend:* a game saved between the two has an empty `bidden`, which is not None, so the fallback to `told` does not help it. By checkpoint the model captain's earlier words stay lost as leave; by replay they come back.
  - *Elsewhere in the five:* nothing else tells a model captain from the player in this way. 40697cec reads the list it is given and so inherits this. f6c1c2ae and 4485b2b8 do not look at who speaks.
- A standing order that speaks to the officer counts as the captain's (observed), and only the captain can give one: the master and an officer without the deck were refused it (observed). So that is no way round.

**What the message does not say:** A1 and A2. Also, "the one list of what is done off watch, held in each of its five parts" is `tools.off_watch_order` and its test; it is not the checkpoint's list of names, which this commit does not touch.

**Tests:** its new test fails on 91668d57 for both holders. The model's case fails there only because the test reads `bidden`, which did not exist; that behaviour was right already.

## 9626a4f6: a second worked within another

**Asked: F4 planted again.** Mended, observed. What the outer second asks after the inner tick now waits for the outer's end (the log is "inner over, outer, asked after inner"; at 91668d57 it was "inner over, asked after inner, outer").

**Asked: does anything else of the second's end change?** One thing, observed and by reading: what the **inner** second asks also waits for the outer's end, where it was done at the inner's. That is what the message says. Order, copies, two Worlds, a do that asks again, a do that fails, an interrupt, a broken second, and a save asked from another thread all behave as before (observed).

- **B1, may (observed).** The new branch has no test: with it taken out, `test_between_hulls` and `test_clock_fault` pass (85). By reading, no caller in the game works one second of a World within another, so it is a guard only.
- Its two tests are good (observed). With `Station.__setstate__`'s work taken out the officer's test fails. With the save written at once, "the first ship, her master asked in the same second" fails.

**What the message does not say:** that nothing in the game reaches the new branch.

## 1a789a66: the merge

Clean, observed. Merging 9626a4f6 and b2405c23 again gives the merge's own tree (b9bb78cd), so there is nothing of its own in it.

## f6c1c2ae: a disk that will not take a leaving's save

**Asked: a failing write within a second.** Observed for a consort's captain, the first ship's officer, and two stations of one ship leaving in the same second. Each was run 1,500 s twice, once with the save written and once refused. The owner is told once for each leaving, the clock goes on, and no seat keeps the path. The logs, the journals, the transcripts and each station's whole record are equal. Over the whole World the one difference is `sail_salt`, which writing any save makes.

**Asked: between seconds.** As before, observed: the error goes to the one who asked, and nothing is put on the seat's list. The log still says "The game is saved" there; that is fault 297 and no part of this.

**Asked: is anything said to the model changed?** No, observed (transcripts equal).

- **C1, should (observed).** Where the disk fills while the **checkpoint** is written, the save itself is already whole. The owner is told "the game could not be saved to ..." and the path is dropped, yet the file is there and loads by its replay to the same digest. The checkpoint is by far the larger (362,544 bytes to 21,359 here), so a filling disk will most often fail just there. Cure: treat an OSError from the checkpoint as the other failures of it are treated in `_write_save` (remove the piece, keep the save), and say the save was written without its checkpoint.
- **C2, may (observed).** Where the save's own file is cut short, the piece stays in the saves folder under a save's name, and loading it is refused as spoilt. By reading, two stations leaving in one second write one path, so a second failing write can spoil the first one's good file, which that seat still names. A write to a name beside it, then a rename, cures both.
- **C3, may (observed).** An error that is not the disk's (OSError) keeps the path on the seat's list and is told on stderr alone. So does a server's window that will not take the words. In both the clock and the log are untouched.

**What the message does not say:** `Harness.last_save` still names the file that is not there (observed); by reading, nothing shown to the player reads it. The console's and the command line's own savers pass no `failed`.

## 40697cec: leave for what the captain told, and no more

**Asked: determinism and saves.** It keeps no state: it reads the captain's words afresh for each order, so there is nothing new in a save (by reading). A model officer refused under the new rule, and a player refused, load by checkpoint and by replay to the play's digest (observed). An older save in which the old rule allowed "set the royals" after "do not set the royals on any account" replays at the stage to the older build's own digest, order and all (observed, player and model). From there on the new rule holds.

**Asked: pinned days.** I saw none move. My own games keep their digests. The 22 slow tests of the changed files and `test_clock_fault` pass.

- **D0, must (observed).** An order whose own words hold an "and" is no leave for itself. The captain tells the officer "full and by", and the officer's "full and by" (or "steer full and by") is refused, with the deck or without, player or model; on f6c1c2ae it was carried out. `_told_clauses` parts the sentence at the "and". It is still so at f6335e53; the cure I tried is in that verdict.
- **D1, should (observed).** The side is not compared. "Ease the larboard fore braces" is leave for "ease the starboard fore braces", and "haul the weather bowlines" for the lee ones. So are "ease the jib sheet a little" for "ease the jib sheet" and "bend the heavy fore topsail" for "bend the fore topsail". The old rule allowed these as well, but the message says "the same order with the same course and figures". Cure for the side, tried: `and said.side_word in (None, order.side_word)` in `_same_order`; the commit's tests pass with it (35). "Let go the larboard anchor" is not cured by it, the grammar dropping the side there.
- **D2, should (observed).** "His newest word of a thing stands" is true of the same order only. After "steer west" and then "steer north", west is still leave; so is "set the royals" after "take in the royals", "tack ship" after "wear ship", and "steer north" after "Belay that, steer west". Either the rule should let a later course strike an earlier one, or the message, the docstring and TuningNotes should say what it does. Which is right is the play's reader's to say.
- **D3, should (observed).** A list of three loses its last thing: after "clew up the foresail, the mainsail and the topgallants" the officer may clew up the mainsail and not the topgallants, which the old rule allowed. The verb is looked for one clause back only. TuningNotes gives lists parted by commas as the gain. Cure: carry the verb along the sentence until a clause has one of its own.
- **D4, may (observed).** "Steer west a half south" and "steer west, half south" are leave for "steer west": `_MORE_COURSE` does not know "a half", and the comma parts the second.
- **D5, may (observed).** Every order not covered reads every word the captain ever told: about 6 ms a word here, so 0.6 s an order at 100 words and 2.3 s at 400. It was 0.5 and 1.9 s before, so this is a fifth more and not new. No word lapses, so it only grows. Keeping each word's reading would end it.
- For the play's reader, observed and not judged: "don't hesitate to set the royals", "don't wait, set the royals" and "no more delay, tack ship" are now refused, and "take in the royals if it blows up" is leave without the wind.

**Tests:** of its 30 cases, 17 fail on f6c1c2ae and 13 pass, as they should. All those with a captain in play have the captain at the prompt, so A2 is seen by none.

**What the message does not say:** D1 to D3.

## 4485b2b8: my three, tried again

- **The folder.** Mended, observed: a folder that cannot be made, asked within the second, is told as a failed write and the clock goes on. Its new case fails on 40697cec.
- **`core/fault.py`'s head.** True now, by reading and by my trial of a broken second (observed: the save ends at the last whole second, loads by replay, digest equal).
- **The reckoning compared.** The builder's account is right, observed: with the save written at once the consort's 900-s case fails and the first ship's alone does not. Six cases fail in all, and "her master asked in the same second" is what covers the first ship.

Between seconds a folder that cannot be made is raised to the one who asked, as a refused write is (observed).

## What I ran at the stage's head

| run | result |
|---|---|
| Fast tier: `test_between_hulls`, `test_clock_fault`, `test_console`, `test_officer`, `test_knowledge`, `test_captain`, `test_checkpoint`, `test_replay`, `test_world`, `test_agent_api`, `test_harbour` | 408 passed, exit 0 in each of five runs |
| `--slow -m slow`: `test_between_hulls`, `test_officer`, `test_knowledge`, `test_clock_fault` | 22 passed, exit 0 |
| Other users of the officer's words, fast: `test_consent_promises`, `test_harness_instruments`, `test_people`, `test_replies_placed`, `test_visitor_name`, `test_wardroom_doors` | 91 passed, exit 0 |
| `test_known_truths -k 7_606` | 70 passed, exit 0 |
| `--slow -m slow`: `test_captain`, `test_checkpoint`, `test_replay`, `test_people`, `test_replies_placed` | 27 passed, exit 0 |

Not run: the whole suite, the full census of checkpoint names (`tools/checkpoint_names.py`), the `client/` tests the merge brought.
