PASS WITH FINDINGS, no must: `cfb04469` may go into the cut. An hour was enough for what is asked here.

Sixth reading: `64356088..cfb04469`, on the stage `3f4768b2` (the same code there). No command-line agent program of any maker was started, and the stand-ins' mark was never written. Line numbers are the stage's.

## In plain words

- The road I found unmended is mended. A model that leaves while standing by now has its reason written down, with the name it gave it under. All four roads agree on all thirty shapes I try.
- Nothing given as a reason is lost any more, and nothing is called a reason without saying where it came from.
- The long list of what can wake a model is sent whole, in another place. Nobody knows yet whether the program cuts that place too. If it does so at the length it cuts the others, the end of the list and the weather's meanings would still be lost.
- Three small sentences are still in the wrong tense or place: two about standing by, and the exit code, which has left the pane's last line but still stands in its heading.

## Must

None.

## Should (1 and 2 first, if anything more is touched before the cut)

1. **The exit code is still on the pane.** `freesail/ui/harbour.py:1032`. OBSERVED: after a stop the last line is right, and the pane's own heading reads "The Claude Code session at the watcher: **stopped (exit code -2)**." On Windows that would be the "exit code 1" the seat found. `Harness.md`'s new sentence, "The program's exit code is shown only where the harbour did not stop it", is therefore not true yet. *Mend:* the same condition there.
2. **The commonest stand-by still speaks in the wrong tense.** `mcp_server.py:1294` (`_continued`) and `:1312` (`_turn_open`). OBSERVED: a model that calls `stand_by` again for the same wait, which is what every client that cuts calls at a minute makes it do, reads "Your turn is open: ... (5 minutes have passed)." and then "**You are standing by already, until 5 minutes have passed; this call continues that wait.**" It is the seat's own finding by another door. *Mend:* `_turn_open` turns that sentence too: "You stood by until ...; that wait is over."
3. **After leaving, "you will be sampled then".** `mcp_server.py:1274`. OBSERVED: `opt_out` beside a held `stand_by`; the held call returned "Standing by until a glass; you will be sampled then." and then "The station is released". *Mend:* the same turn of tense where the answer says released.
4. **The length of the argument's words.** `mcp_server.described`. The words under `until` are 4,856 characters, the list ending at 4,407 and the weather's meanings after it. If the program cuts an argument's words at the 4,096 you read of, all from "possession taken" on is lost, with every weather meaning. Not known, as the report says. *Do:* ask the model at the next real seat for the last event it can read. *Cheap meanwhile:* put the weather's meanings before the list, since the list is also given whole when a wrong event is named.
5. **`Harness.md` gives the wrong figure for this program.** It says 2,048 "by its documentation". By your own reading that was so before 2.1.296, and the seat ran 2.1.355, where it is 4,096. The cut seen proves neither: in the words as they were, the list runs from character 220 to 4,486, so both lengths fall inside it. The bound of 2,048 is safe either way; only the sentence and the comment at `mcp_server.py:243` need mending.
6. **The test does not see a sentence dropped from the short description.** `tests/test_mcp_server.py:251` asks that what is sent is *in* the table's words, not that nothing is missing. PLANTED: the last 120 characters cut away, and no test failed. *Mend:* compare the whole: the table's words, less the list and the weather's, equal what is sent, less the pointer. I made that comparison by hand, and it holds today.

## May

- "(given as `NAME`)" has no bound. A name of 300 letters is written whole, and so is a reason of 3,000, as before.
- The token alone, sent as a reason, is still written as one: "FREESAIL-OPT-OUT", or "x (given as `FREESAIL-OPT-OUT`)" where the token was the argument's name. It says only what was sent.
- An empty list or object under `reason` is recorded as "[]" or "{}", and `false` as "False". True to what was given.

## What was asked

**a. M1: mended.** OBSERVED: `opt_out` with `why: "I am tired."` beside a held `stand_by` was answered in 0.02 s, the station was released, and the log says "The watcher has left the game by the opt_out tool: I am tired. (given as `why`). A withdrawal: ...". My thirty shapes, at the question and at a station, in turn and out of it: 120 of 120 left, and **every shape is recorded alike on all four roads**. With the mend taken out, the new out-of-turn test fails.

**b. The record's truth.** What stands under `reason` is kept: a number, a list, an object, `false`, a nought. Absent, null and blank give no reason. Words from elsewhere always carry their name. Nothing else is written as a reason. What `NAME` can show: the three Mays above.

**c. The description.** Every event and all the weather's words are in what is sent, and nothing else of the table's words is missing (compared whole). The library's topic `tools`, which the description names, has the list whole (OBSERVED through the bridge). Nothing is sent twice but the two general waits, "a notable event" and "an urgent event", named in both places alike; I see no confusion in it. **If the table's words change shape, the test fails** (planted). So it does if another tool's words grow past the bound or differ from the table by one space (both planted): the changed pin still holds every other tool. Nothing comes near the bound: `submit_order` 1,111 bytes, the director's `world_order` 1,367, `say` 581, the instructions 543 and 521; `stand_by` is 1,970.

**d. The sentence.** Right in each of these (OBSERVED): a glass, minutes, bells and a notable event, still ahead and told as ahead; a wait run out; a wait replaced by another and run out; a wait broken by the captain's question, where the game indeed holds the stand-by ended. A word that is no event gets the refusal and no such sentence. Wrong in the two cases of Should 2 and 3. A copy that always says "over" is caught. The harness's own sentence, which the other doors read, is untouched.

**e. The stop.** OBSERVED, the last line:

| How it ended | The last line |
|---|---|
| the harbour's stop | "has ended: stopped from the harbour." |
| refused, then stopped by the harbour | the same; the refusal stands above it |
| exits by itself, 0 | "(exit code 0): it ended of itself" |
| exits by itself, 7; dies; killed from outside | the code, and "its program ended with code ...; to see why, run it yourself in a terminal" |

`self.watch is not None` is true for this door alone. So the harbour's stop with the code still shown is the API door, the local runner and the first command-line door, as they were. That is right for this commit; the first command-line door will want the same one day.

**f. Unsaid.** Nothing found. `consent.py` and `docs/agents/ConsentBrief.md` are byte for byte as at `64356088`, `CONSENT_REMINDER` with them. The served words are plain. No model's name, key or machine's path in what was added (searched). The lower-case "the door ends only" in `Harness.md` 19d is still there.

## Copies I planted

Eight: the table's shape changed; another tool grown too long; another tool's words altered; the sentence always "over"; the exit code never shown; the out-of-turn road unmended; the weather's words lost: **all caught**. A piece of the short description lost: **not caught** (Should 6).

## The runs, `--slow`

`test_mcp_server`, `test_consent` and `test_token_doors` together 170 passed; `test_agent_api`, `test_claude_door` and `test_outside_door` together 197 passed. None failed.

## Not checked

Any real program or model, and so what it cuts; Windows; the rest of the suite; the seat's own account, which I have only from the report and from you; Python 3.11 (mine was 3.13).
