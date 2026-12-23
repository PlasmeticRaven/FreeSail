# The reader's twelfth verdict: 8fa45ef6 and 47dc0cea

- **8fa45ef6 (carried fault 289, the director's seat): PASS WITH FINDINGS.** No must, one should. No ship's station can be admitted with the director's two tools by any road I found. The one thing said to fail shut does not: it fails open the harmless way round.
- **47dc0cea (the bridge): PASS WITH FINDINGS, one must.** My eleventh's must is met by both its roads, and its S1 to S3 and my tenth's shoulds are met. The must here is what the new rule does to a common batch: an order sent *first*, with a `stand_by` after it.

OBSERVED unless I say INFERRED or READ. No real agent program was started. Still not shown: anything of a real program or a real model.

## 47dc0cea

### MUST

**An order sent before a `stand_by` in one batch may be held for the whole wait and then not run.** "Set the jib, and stand by until something happens" is one batch, in the right order. The two calls race for the bridge on their own threads. Where the `stand_by` wins, the order waits until the wait ends, and is then told it "was sent before you could have read" the turn. The model did nothing wrong, the order is not carried out, and it learns so only when the wait is over, which may be hours of the ship's time.

Twenty batches each, a captain, the machine quiet:

| the `stand_by` sent | at 8fa45ef6 | at 47dc0cea |
|---|---|---|
| in the same instant | 11 run at once, 9 run late | 13 run at once, 1 late, **6 not run** |
| 2 ms after | 19 at once, 1 late | 20 at once |
| 10 ms after | 20 at once | 20 at once |

So the race is older; the refusal is new. Before, the order was late; now it is not carried out. How close together a real program sends two calls, or whether it sends them side by side at all, I do not know. Least mend: give the bridge to calls in the order they arrived (a number taken before anything is awaited), so that an order sent first is run first. The rule then bites only where it should: an order sent *after* the `stand_by`.

### SHOULD

**S1. A refused call that is then cut is handed on with "it was run".** The next call is given: "The result of your call to submit_order, cut off after 0 seconds; **it was run** == Your call to submit_order was not run: ...". The two contradict each other, about an order. Least mend: leave those words out for a refusal.

**S2. Two mends that no test holds.** The call to an unlisted tool booked as cut (the builder says so). And a call that fails with an error no longer counted as on its way: with that line out all passed, and by reading, every later order would then be refused as too soon for the rest of the session (INFERRED). That one deserves a test more than the first.

### MAY

- **"A read that changes nothing"** (the manual, the code's comment). The tools let through are the read-only ones and also `journal` and `shelve`, which write. No harm in it; the words are not quite so.
- **A client that gives up on a call and does not say so** leaves its turn given to nobody, and the next order is told to "read that first", which the model never got (INFERRED; the loss is older).

### Tried again, as in the eleventh

| | What came |
|---|---|
| Road 1: the call for part 2 of 3 cut | the next call, an order, brought part 2 and was not run; parts 1, 2, 3 in order; then the order ran |
| Road 2: an order beside `get_brief`, `state`, or an unlisted name | not run, and told so; run when sent again after the parts |
| Road 3: two calls for parts and an order, all at once | the order's call brought part 3 and was not run |
| A slow game, 3 seconds an answer | `opt_out` 0.2 s, the token 0.1 s, `stand_down` 0.1 s (they were 2.8, 2.8 and 5.8) |

### What the lead asked

**Does the rule reach too far?** No, in principle. An order or a `say` that would answer a turn the model has not read should not run. The fault is only in *which* call counts as earlier: the must. *Is the model always told?* Yes, in every case I made; but late, when the wait ends. *Is anything lost in silence?* I found nothing.

**Is what is left of road 3 acceptable?** Yes. The bridge cannot see reading. The manual's words on it are true, and so is its advice, but a model does not read the manual. If the lead wants it to count, one sentence of it belongs in the server's instructions.

**My view on what is left for the lead's ruling:**
- **(a) A second call refused in the first batch after a reconnection: leave it.** It is told, and it runs when called again. It errs the safe way.
- **(b) A fold is not counted as a giving: count some of them.** I tried it. An urgent line came in the open turn; `readings` and an order went side by side; `readings` brought "Breakers on the larboard bow!", the order was run, and its own result said nothing of it. A fold with an urgent line in it, or a question to the station, should count. An ordinary fold should not: almost any result can carry one, and honest batches would be refused.
- **(c) The two races found by reading: leave them,** and keep them written down. I did not reach either.

## 8fa45ef6

### SHOULD

**A name that resolves to the director's station is admitted with a ship's list.** The world order `person: "Mr Fox" comes aboard as director` was carried out: "the director's station bound to him". I then started a seat for the station "Mr Fox". The watch judged it by a ship's list and **admitted** it; the bridge listed a ship's tools; the desk seated it as the director and gave it the director's brief. So it does not fail shut. It has neither `world_order` nor `truth`, and has tools that are not the director's (`ship_view` among them), so it is a poor director's seat and not a dangerous one. Least mend: the harbour asks the desk what the name resolves to when it reserves the launch, and gives that one name to the watch and to the bridge.

### The three things to be shown

**1. The lists.** I put each of these to the watch, first as a later tool call and then as a second report:

| station | tool | |
|---|---|---|
| watcher, captain, second officer | `world_order` or `truth` | refused both ways |
| director | `ship_view`, a made-up tool | refused both ways |
| director | `world_order`, `truth`, `submit_order` | let through |

On the first report, the builder's tests hold it, and a copy that gave every station the director's list was caught. One thing no test holds: with the *later* call at a ship's station let out for the director's tools, all passed.

**2. The session cannot choose its station.** READ: the name comes from the player's form and reaches the watch, the bridge's command line and the launch's key; the session writes none. *Names that resolve to the director's:* I looked at every name and role among the people of 37 of the 49 scenarios, with other crewed ships where there were any, some 4,300 names. None resolves to it as the scenarios begin. In play one can be made to: the should. The other way round, the word "director" in a game with no director's station was refused, even with a man aboard whose role I had set to "director".

**3. The consent conversation.** Unchanged: neither commit touches `docs/agents/consent/`, `ConsentBrief.md`, `freesail/agents/consent.py`, `CONSENT_REMINDER` or `TOLD`. At the director's station the bridge's first words are the consent conversation's (the builder's test, run).

## What ran

Python 3.13, stand-ins only, fast and slow; the mark mine leave if started was never written.
- 47dc0cea: `test_mcp_server`, `test_token_doors`: 181 passed. `test_claude_door`, `test_outside_door`, `test_agent_api`, `test_pictures`, `test_sail_keys_doors`, `test_clock_fault`, `test_consent`, `test_consent_promises`: 342 passed.
- 8fa45ef6: `test_claude_door`: 100 passed.
- Five faults planted, two caught: every station given the director's list; `journal` refused as too soon. Not caught: a later tool at a ship's station, the unlisted call not booked as cut, the failed call left on its way. Each was run against the tests of its own subject only.

## Not checked

The whole suite, Windows, any real program or model. Twelve scenarios' names. What the session of "Mr Fox" can do once seated: my stand-in's launch had ended before I could ask. e8cb8719, which another reader has. The library's sentences of my tenth: by reading and by the builder's tests, not by trials of my own.

---

# The stage: 2af49577 on `claude/trial-3`

**Nothing I found differs on the stage, for better or worse. The verdicts above stand, and the must is in it.** (`b2eab9f7`, the builder's tip, adds the report alone.)

The bridge, the watch, the desk, the consent files and the door's and bridge's own tests are the same, byte for byte, as at 47dc0cea.

**One correction to the note that came with it.** It says the trunk's side changed nothing of the doors. It did change `freesail/ui/harbour.py` and `freesail/settings.py`: a new setting for the most ships the view draws (`view.ships_most`), which the harbour hands to the game's driver. I read those changes. They do not touch how a door is started, judged or stopped. One thing follows from them for the suite's commit: a harbour now reads its settings file as soon as it is made (READ), so more tests than the four I counted in my tenth will open the person's own default file. It reads only, and falls back to the defaults if the file is broken.

**Tried again on the stage**, all OBSERVED:

| | What came |
|---|---|
| The must: an order, then a `stand_by`, in the same instant | of 20: 10 run at once, 1 late, **9 not run**; 2 ms and 10 ms apart, all run at once |
| The eleventh's must, both roads; the last parts and an order together | the order not run, the parts in order |
| A way out beside a part, a game at 3 seconds an answer | 0.1 s, each of the four |
| The refused call that is cut | still "it was run" |
| "Mr Fox", bound to the director's station | still admitted with a ship's list |
| The director's tools as later calls at ships' stations | refused |

**What ran on the stage.** Fast and slow: `test_mcp_server`, `test_token_doors`: 181 passed; `test_claude_door`, `test_outside_door`, `test_agent_api`, `test_pictures`, `test_sail_keys_doors`, `test_clock_fault`, `test_consent`, `test_consent_promises`: 342 passed. Fast only: `test_settings`, `test_harbour`: 145 passed. None failed.

**Not checked on the stage.** The whole suite. `test_crews`: I started it and it did not end in the time I gave it, so it counts as not run. The trunk's own changes, but for the two files above.
