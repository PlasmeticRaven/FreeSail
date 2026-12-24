# The reader's nineteenth verdict: the officer's mend, the stations' side (7289cea8)

Read and run on the stage 8ac10e53 (tree a723d5ca), with saves made there, on the trunk e4f77855 and on the gate a945f8c2. OBSERVED unless I say READ or INFERRED. No real agent program was started.

**FAIL as it stands: two musts, both in one function, one should, four mays.** Both musts concern a save made *before* this change and loaded *by its checkpoint*: a leave the captain had taken back stands again. The first was sent early.

**Everything else holds.** My must of the sixteenth is mended. Its should is mended for my three cases. In 23 kinds of game made on this stage, with a model and with a player at the station, play, checkpoint, replay and a second save all give the same leave.

## MUST

Both are in `_heard_again` (`freesail/world/reports.py:976`), and both are "keeps as leave a word the captain took back", the measure you gave for a must.

**M1. A word said to somebody else is taken for the officer's.** To find when each word was said, the function looks through the captain's orders for the first that *ends* in the same words (line 1017). It does not ask to whom the order was said, or whether it was accepted. It then moves every earlier word to the officer back to that moment too.

| the captain's orders, in turn (saved on the trunk) | played, and by replay | by checkpoint |
|---|---|---|
| "tell the master A word on the deck for you, sir." / "you may tack ship" / "tell the officer do not tack ship" / "tell the officer A word on the deck for you, sir." | may not tack | **may tack** |
| the same without the first order | may not tack | may not tack |
| "tell the lookout belay that" / "you may heave to" / "tell the officer belay that" | may not | **may heave to** |
| "tell the master do not tack ship" / "you may tack ship" / "tell the officer do not tack ship" | may not | **may tack** |
| "tell the officer do not tack ship" with no officer seated; one seated; "you may tack ship" / "tell the officer do not tack ship" | may not | **may tack** |

It is the same from the gate's build and with a player at the station, and it lasts through a second save.

*How near is it to real play?* The captain of the kept voyages does say the same whole sentence to the master or the passenger, and then to the officer; the first row's sentence is one of them. But I worked the officer's words of 13 kept saves through the function, against the right order, and **none came out wrong.** Those saves are kept without their checkpoints, so this was the function alone and not a load.

On the side of less, from the same cause: "master, you may not tack ship" takes the officer's own leave away.

*Least mend, tried in a copy:* count only the orders said to this station, by the router's own reading of whom a word is to, and match the told words from the last backwards. All the cases above then come right, and so do the 23 kinds; the 13 kept saves stay right.

**M2. With a model as captain, a leave taken back stands.** A model captain and a model officer, saved on the trunk or the gate:

| the model captain's orders | played, and by replay | by checkpoint |
|---|---|---|
| "you may tack ship" / "tell the officer do not tack ship" | may not tack | **may tack** |
| "you may heave to" / "tell the officer to fill away" | may fill away | **may heave to** |
| "tell … set the royals" / "you may tack ship" / "tell … belay that" | may set the royals | **may tack** |
| "tell the officer to set the royals" | may set the royals | nothing |

The notes say that a grant which cannot be dated "falls to any word that takes one back". Here there is no such word to find: the old builds did not keep a model captain's words in the officer's `told` list, so the function sees the grant and nothing else. The words are not lost: the save's log has each, as "The captain (…), on the quarterdeck, to the officer of the watch: do not tack ship".

*Least mend:* hear those lines of the log too, in their turn. Or, where the captain is a model and the grant is not in the inputs, let it lapse, and say so at the load. That is the less.

## SHOULD

**S1. The line that says a bare "Yes" is no leave has gone from the commonest question.** An officer asks, the captain answers "Yes.":

| the officer's question | at 4ac9d4d1 | here |
|---|---|---|
| "ask the captain **whether** to set the topgallants" | "Heard. That is no leave to set the topgallants: …" | **"Heard."** |
| "… whether I may set …", "… if I may tack ship" | the same line | **"Heard."** |
| "… shall I set …", "… may I set …", "… permission to tack ship" | the same line | the same line |

So both can again believe that leave was given. In the kept playtests' records, "ask the captain whether" is the form I found, 8 times; I found none of the others I looked for. No test uses it with a bare yes. INFERRED: the new rule that a question gives no leave now also hides the order named in the officer's question (`_answer_as_leave`, `harness.py:5880`).

## MAY

1. **Four planted faults were not caught** (below). The one most worth a test is the "lapsed" line naming what was told, since it is part of my must's mend.
2. **A second officer's reading still says "told: set the royals"**, what the last officer was told. He has no such leave, and the reading does not claim it; but he was told nothing.
3. **A save of 4ac9d4d1 itself.** The player is told only that another build wrote it and that the game goes on. The officer's next order can then end in an error (`IndexError`). As you say, only a reader has one.
4. **A long word ends oddly.** The line about the first 600 words is there and true. It is said only after the whole word is printed again.

## What you asked

**a. Older saves.** By replay, always the leave that playing gives, in every case I tried. By checkpoint, right in 19 of 23 kinds; the four others are M1's. Where the save cannot say which came last it is not always the less: see M2.

**b. Saves made here.** 23 kinds, with a model and with a player: play, checkpoint, replay and a second save agree. A scripted model captain and model officer, saved at six moments: the same leave and the same digest by both roads, and still so 15 minutes on.

**c. The one list.** Plain tuples by both roads. None is "not yet heard"; empty is "nothing stands". Nothing is inherited from model to model, by the captain's stand-down, by the officer's own, or by leaving the game; nor from a person to a model and back. The "lapsed" line names told leaves and named ones. Saves made between the stand-down and the next seating agree by both roads.

**d. What a model is shown.** The refusal now says "his general authority, which you have, waits for the deck", and with the deck the order goes. A consort's officer is told only that her captain "goes by his own orders, and answers no question". No consent file is touched, by any of the seven.

**e. The doors.** The page's order route, the console's line and the captain's tools all come to the same rule and give the line back. But for S1.

**f. The cost,** on this machine: 133 words (the longest kept game) 1.4 s, 532 words 4.5 s, 1,064 words 8.7 s, once until it is saved again. One more word 25 ms. A word of 2,000 words is answered in 0.04 s.

**g. What I would not merge:** M1 and M2. S1 I would mend with them.

## Planted faults, in copies

Against `test_knowledge`, `test_officer` and `test_checkpoint` (141 tests chosen by name):

| planted | |
|---|---|
| the next seating does not end the leave | caught |
| the release does not end the leave | caught |
| the old grants laid over a replay | caught |
| a grant that cannot be dated always stands | caught |
| a player's seat does not end the leave | not caught (a person's next seat starts afresh, so I saw no harm from it) |
| the "lapsed" line names only named leaves | **not caught** |
| in a replay, an old build's leaving does not end the leave | **not caught** |
| at a checkpoint, words from before the last seating count | **not caught** |

## Tests run on the stage

`test_knowledge`, `test_officer`, `test_checkpoint`, `test_captain`, `test_between_hulls`, `test_consent`, `test_mcp_server`, `test_agent_api`, `test_sail_keys_guards`, whole: **488 passed**, none failed. Python 3.13.

## Not checked

- The reading of the captain's sentences: the other reader's.
- A real old save with its checkpoint: none is kept in the repository.
- A consort's officer in an older save. READ: the function looks through the player's own orders for that officer too, which M1's mend should bear in mind.
- My trial mend of M1 against the whole suite. M2's mends I have not built.
- Python 3.11, the real API service and command-line program, the full truths.
