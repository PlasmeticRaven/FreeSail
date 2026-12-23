# The code reader's verdict: the officer's branch to f6335e53

Read at the stage wtOff5 (2e14a491, tree 87a05c96), 23 December. "Observed" is what I ran, "by reading" what I did not. No real model, no agent program, no saved game of the owner's; the older saves loaded here were made by my own scripts on the older commits. Nothing pushed, nothing written in wtOff5.

| commit | verdict |
|---|---|
| c21ad7a8, the player's lines at speed | PASS WITH FINDINGS (one may) |
| 07eba154, a glass on a sail | PASS |
| d205129f, the brief's line | PASS |
| 9e305a60, a model captain's word | PASS WITH FINDINGS (one should, two may) |
| e097d99e, what is taken back | **FAIL (two must**, three should, two may) |
| f6335e53, tuning notes alone | read as words only |

**The two musts stop the whole run.** Both are in `reports.told_covers`, both came with 40697cec, and I passed 40697cec too soon; that verdict is corrected. One small cure for both is tried below.

## The two musts, by the lead's measure

**M1 (observed). An order whose own words hold an "and" is refused though told word for word, or kept though taken back.** `_told_clauses` parts the sentence at "and" before the grammar's phrases are known.

- *Refused:* the captain tells the officer "full and by"; the officer's "full and by" is refused, and so is "steer full and by", with the deck or without, player or model. On f6c1c2ae the helm was ordered. "Up anchor and make sail" and "send down the topgallant and royal yards" are no leave for themselves either.
- *Kept:* after "set up the shrouds and backstays" and then "do not set up the shrouds and backstays", or "I forbid you to ...", it is still leave. The same with "fill and stand on".
- "Keep her full and by" itself is well.

**M2 (observed). "Cease firing and tack ship" is no leave to tack ship**, nor "cease firing then steer north" to steer north, nor "leave off the chase and steer north". "Cease firing" is an order of the grammar's own. "Cease", "avoid" and "leave off" are read as forbidding the rest of the sentence. On f6c1c2ae all three were leave.

**A cure for both, tried on my own copy:** `scratchpad/rd5-cure.diff`, about fifteen lines.
1. The "and" of a phrase in `vocab.phrase_to_verb` is hidden before the sentence is parted, and put back after.
2. "Cease", "avoid" and "leave off" go from `_FORBID` to `_IN_PLACE_OF`, which forbids its own clause alone.

I put 489 orders, one or more for each verb and object the grammar reads, through 13 ways of telling an order and 11 of taking it back.

| | as it stands | with the cure |
|---|---|---|
| told, and refused | 40 to 86 of 489, by the way of telling | 0 in all 13 |
| taken back, and still leave | 0 to 62 of 489, by the way of taking back | 0 in all 11 |

Many of the 489 are odd orders the grammar happens to read, so the counts are of the fault's reach and not of what captains say. The builder's own scenes pass with the cure (5 tests). The sweep would make a good test.

## The lead's questions

**a. A model captain told from the player as captain.**
- *Where it is now:* `reports.keep_captains_word`, by `speaker["station"] == "captain"`, called from both `put_word`s. The builder's fault is mended (observed): a model captain's "tell the officer to set the royals" is leave for the player and for a model officer.
- *What is held (observed):* `bidden` is `['set the royals']` in the play, the checkpoint and the replay alike, and the log's digest is the play's by each road.
- *Another place in the branch:* one, by another door. A model captain's **answer** is not kept as the captain's word; see S1.
- *Outside the branch (by reading):* `_a_model_speaking` in the harness and `_a_model_speaks` in `orders/stations.py` still tell a model captain from the player, on purpose: they are about pausing, standing down and reading journals, and are older.

**b. The old checkpoint.** Tried on real ones, made at 91668d57 and at 517eaab5 and loaded at this stage.
- *Is it parted alike at every read?* Yes. By reading it is worked out from `told` alone and changes nothing; two loads of one checkpoint agreed (observed). From the captain's next word the list is kept, and the master's word told after the load is no longer leave (observed). My A1 is met.
- *Can it give leave that was never the captain's?* Not that I found. All stations' names with every place the game has are read rightly (observed). A place said without "on", "in", "from" or "ashore" would be missed; none is made today.
- *Can it drop leave that was?* Three ways:
  - A captain's own word shaped like a station's: "The masts are sound, on the whole: carry sail" is dropped (observed). Rare: a may.
  - For a **model** officer, a model captain's word was in neither list, so the old checkpoint has it nowhere. By the replay of the same save it comes back (observed). Nothing can mend that.
  - A checkpoint written between 517eaab5 and 9e305a60 has an empty list, which is taken as it stands, and a model captain's word in `told` is not leave (observed). Only this branch's own builds wrote such ones: a may.
- *`checkpoint_names.py`, both:* not changed by these five. d866d3ab and 6e134344, already read, added four names (`Tripwire`, `_Rig`, `Book`, `Books`) and two games to the census (a book drafted, the topgallant yards coming down). `bidden` is a list of words and needs no name. The test catches a missing name: with `Books` taken out, truth 7-606 fails on the game with a book (observed). It can catch only what one of its games holds.

**c. e097d99e against the play reader's must.**
- *Met (observed):* "do not", "never", "I forbid you to", "belay that", "as you were", "call me before you ...", "... when I give the word" and "I shall ... myself" all end or withhold leave, for every order of the 489 but those M1 spoils. "Belay that" and "as you were" have no exception at all.
- *Not met:* M1; and two more roads, S2 and S3.

**d. The four files of the shared core, against the trunk.**

| file | commit | conduct or words |
|---|---|---|
| `fault.py` | 4485b2b8 | words only |
| `replay.py` | da224d45, 8ae65fbc | conduct: whose save it is, its name, and when it is written |
| | f6c1c2ae, 4485b2b8 | conduct: a refused write is told; the folder is made in the write |
| | 9626a4f6 | words only |
| `world.py` | 8ae65fbc | conduct: `when_whole` and the second's end |
| | 9626a4f6 | conduct: a second within another; nothing in the game reaches it |
| `events.py` | c21ad7a8 | conduct, of what is shown and not of what is logged: `kept` |

`checkpoint_names.py` is a fifth, as under b.

**e. My earlier shoulds.** F1, the folder made inside the write: met. F2, the failed write told: met. G2, the head of `fault.py`: met. All three observed at 4485b2b8, and none of the five touches those lines. Not met, and not said to be: C1 of my last verdict (a disk that fills at the checkpoint is told as no save, though the save is whole). F3 is fault 297 and stays open.

**f. The slow tier:** the table at the end.

## Commit by commit

### c21ad7a8
Right, by reading and by its test. The log and its digest are untouched.
- **May (by reading).** `kept` is also what each model's sample is rolled up by (`harness.py` 2053), so at speed a model may now be shown a routine line of the player's by itself where it had the hour's sum. The message speaks of the screen alone. In a trial with a master at speed the sample was the same as before (observed).

### 07eba154
Right (by reading, and its tests observed). Looking gives no order to the ship, and the place is judged as for `the strangers`. The captain's station is left as it was.

### d205129f
Right: words of the brief and two tests. The brief is what a model is told, so a model officer's play may differ by it; the message says so in effect.

### 9e305a60
- **S1, should (observed).** A model captain's answer is no leave. The player officer asks "may I set the royals?", the model captain answers "Set the royals, by all means", and the officer's order is refused, by a refusal that says to ask him with 'ask the captain ...'. At 91668d57 it was carried out. The parting of an old list leaves the captain's answers out as well. It is the owner's own seat. Either keep the answer as the captain's word (`harness.deliver_answer`, when the one who answers is the captain), or let the refusal say that he must *tell* it. By the letter of the lead's measure one could call this a must; I leave that to the lead.
- Two may, under b.

### e097d99e
- M1 and M2.
- **S2, should (observed).** What was allowed by name is not taken back by telling. After "you may tack ship", neither "tell the officer belay that" nor "tell the officer do not tack ship" ends it; only "you may not tack ship" does. This is older than the branch, but the new refusal now sends every officer to 'you may ...', and the primer's new paragraph says that "do not" is no leave and that "belay that" ends the word before it. A line in the primer would do, or a told "do not" that ends the grant.
- **S3, should (observed).** Of 26 ways of taking back I tried, these leave "tack ship" as leave: "belay my last", "belay the last", "belay tacking ship", "I take that back", "disregard that", "never mind that", "countermand that", "no, don't do that", "don't", "not yet", "wait". The lead has ruled the reading is not chased further, so I ask only for "belay my last" and "belay the last".
- **S4, should (observed).** D1 and D3 of my last verdict stand: "ease the larboard fore braces" is leave for the starboard ones, and a list of three loses its last thing.
- **May (observed).** D4 stands ("steer west, half south" is leave for "steer west"). "The glass will not hold and take in the royals" is no leave to take them in.
- **May (observed).** The refusal names a way that does not work for 2 of 151 verbs ("the catch", "the fishing grounds", for which 'you may ...' is refused), and for the master "belay that" and "back and fill" of 214, the last cured with M1.
- The rest is right (observed): my D2 is met ("steer north" ends "steer west", "take in the royals" ends "set the royals"), except that "wear ship" does not end "tack ship". An older save in which the old rule allowed a forbidden order still replays to its own digest, by checkpoint and by replay.

## What was run

| run, on copies of the stage | result |
|---|---|
| `python3 -m pytest -o addopts="" -q tests/test_rollup.py tests/test_knowledge.py tests/test_officer.py tests/test_between_hulls.py` (fast) | 158 passed, 23 left out as slow, exit 0 |
| `--slow -m slow tests/test_between_hulls.py` | it has no slow test |
| `--slow -m slow tests/test_checkpoint.py` | 9 passed, exit 0 |
| `--slow -m slow tests/test_harbour.py` | 4 passed, exit 0 |
| `--slow -m slow tests/test_knowledge.py` | 19 passed, exit 0 |
| `--slow -m slow tests/test_officer.py tests/test_rollup.py` | 4 passed, exit 0 |
| Truth 7-606, two cases: a book, the topgallant yards | with one name taken out, the case of the book fails as it should |
| `tests/test_known_truths.py --slow`, **101 of its 293 slow tests** | 89 passed, 8 failed as expected (xfail), 4 failed |

**The four that failed are floors of speed**, 500 ticks a second or so: truth 51 for the frigate, and the same floor on the gate's day, on the passage and on the day under systems. Other runs had this machine at a load of 4.5 to 7.5 on its four processors. Two of them run again at 4.5 gave 424 and 445 ticks a second; the output is in `scratchpad/verdict-officer-f6335e53-pace.txt`. I do not hold them against the branch, but I have not shown that they pass here on a quiet machine, nor what the trunk gives.

**Not run:** the other 192 slow tests of `test_known_truths`. I began them all and stopped, for at that load they would have taken many hours. The 101 are the first 63 in the file, 11 more, and 27 chosen for the officer, the captain, stations and replays; those 27 gave 26 passed and 1 xfail, exit 0. The branch changes five lines of that file, all in truth 7-606. Nor did I run truth 7-606 whole on this tip (70 passed at 4485b2b8), the census of names, or the whole suite.
