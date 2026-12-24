# Verdict of the code reader on the officer's branch at 4ac9d4d1

Closed on what I hold, at the lead's word of 16:24 UTC, 23 December, and brought to this form on 24 December. Stage: wtOff6, head b2f2ffe7, tree 32bc9c80. Compared with 2e14a491 (f6335e53 merged).
"Observed" is what I ran. "By reading" is what I did not.

| commit | verdict |
|---|---|
| 989effae | FAIL: six musts and a failing fast test |
| 94326c63 | PASS |
| 2e0c1565 | PASS WITH A FAILING TEST (the test's stand-in) |
| 4ac9d4d1 | PASS (notes; read as words only) |

The shape is right: `covers` over a kept list, worked out as he speaks. The faults are in what ends a leave, and in the roads that go round the list.

## Musts (all observed in play, player's officer unless said)

**M1 (ii). "belay that" with any word beside it and no comma takes nothing back.** New. After `tell the officer to tack ship`: "please belay that", "belay that sir", "belay that now", "belay that last", "as you were Mr Ray" leave it standing, with the deck and without. By `covers` alone also "Mr Ray belay that", "now belay that", "kindly belay that", "belay that at once", "belay that last order", "belay that for now", "belay that if you please". The log says "The officer of the watch may belay that, by the captain's word." Cause: `leave._TAKEN_BACK` matches the whole clause only.

**M2 (ii). A newer order with "at once" ends nothing.** New. `set the royals`, then `take in the royals at once`: the officer's "set the royals" is carried out. `steer west`, then `steer north at once`: "Helm ordered: steer W (270°)." So with "once more", "after all", "as soon as you can", and "if you please" with no comma (this last older). Cause: bare `once`, `if`, `after` in `leave._TIMED`.
With it: `square the yards` no longer ends `brace the yards sharp up`, against rule 3 (new). `cease firing` does not end `open fire` or `fire as you bear` (at f6335e53 also; no such pair in the vocabulary's `undoes`).

**M3 (i). An order after a plain word not in `leave._LEADS` is refused.** New. "Yes, do set the royals", "do ...", "very well set ...", "let us ...", "let's ...", "have the men ...", "ok ...", "right ...", "so ...", "you had better ...", "smartly ...", "when ready ...". A model captain asked "may I tack ship?" who answers "Yes, do tack ship" is told "That is no leave to tack ship".

**M4 (ii). A named leave is kept twice, in `grants` and in `leaves`, and the two part.** The log says it is taken back and the officer still may.
(a) The grant outlives the list: `you may shape a course for Falmouth` then told "belay that" or "do not shape a course for Falmouth"; so `send for the carpenter`, `tack ship when the wind serves`, `heave to if she closes`, `set the royals if it moderates`; and `you may steer`, where the log says nothing.
(b) The list outlives the grant: `you may set the royals`, `you may not set`; `you may steer west`, `you may not steer`; `you may shape a course for Falmouth`, `you may not shape a course`.

**M5 (ii). A named leave outlives the station.** New. `you may tack ship`, `stand down the officer`, another model seated: the log says that what he allowed lapsed, and the new holder may tack off watch. A word told outlived it at 2e14a491 too.

**M6 (i) and (ii). Signals and the standing book's sentences go round the list.** New. `grammar.parse` refuses them, so `told_order` asks `leave.told_covers` without the vocabulary: equality with any told word, even one taken back. `make the signal to chase`, then "belay that" or "do not ...": the signal is bent on. "Mr Pearce, make the signal to chase", "..., if you please", "set the royals and make ...", "you may make ..." (told): refused, though the log says that he may. Standing-book sentences told and taken back go past the deck's refusal; what I gave was then refused for its own words, so none was seen carried out.

## Two fast tests fail (kept: verdict-officer-4ac9d4d1-failing.txt, beside this)

Both also fail alone at the stage, and pass at 2e14a491.
1. `test_tell.py::test_tell_is_an_order_journaled_and_logged_notable` (989effae). The line told gains "The watcher may make for falmouth, by the captain's word." It is untrue: a watcher has no authority to give orders. Mend the code, not the test.
2. `test_sail_keys_guards.py::test_every_door_says_who_gives_the_order` (2e0c1565). `ui/server.py` reads `seat.station.name`; the test's stand-in has no `station`. By reading a real seat has.

## Shoulds

- S1. `you may not set the main royal` after `tell ... set the royals` is logged "Order not carried out", yet the main royal is taken out of the leave: `_deck` looks at `change.ended` and not `change.less`.
- S2. `you may set the royals`, `you may set the topsails`, `you may not set the royals`: the line says "may not set (the topsails)", the wrong way about; what stands is right.
- S3. What a `you may ...` ends is not said: `you may heave to`, then `you may fill away` ends the first in silence.
- S4. "I shall heave the lead myself" (weigh, let go, take a bearing) does not end that leave, where the grammar takes "myself" for the thing's name; "I shall tack ship myself" does. `_AFTER` has "yourself" and not "myself".
- S5. A word that runs on without a stop is dear: "set the topsails " 100 times (1,700 characters) 4.8 s, 200 times 26 s; "set " 200 times 1.8 s. A model that repeats itself would stop the game so long. A bound on the words read would do.
- S6. By the letter of (iii), all at f6335e53 also: "the captain forbids you to X", "nobody is to X", "no one is to X", "do not: X", "it is too soon to X", "X only on my order", "X when I tell you" are leave. I would take "forbids", "nobody is to" and "no one is to" and leave the rest.
- S7. Planted out, these fail no test I ran (the knowledge, officer and captain files' tests of leave, without the vocabulary test): `himself` carried from clause to clause in `_clauses`; `asked & less` in `covers`; the grant asked in `told_order` (the list answers first, so it may be idle); in `_deck`, `you may not ...` ending what he was told and not allowed by name, with its line `told_no`. Of the 32 plants 26 fail a test; the other two without one are speed only (hints, remembering).
- S8. A line of leave is said to a station that gives no orders (the watcher; see the first failing test).

## Mays

- "strike the colours" does not end "hoist the colours", nor "house the guns" "run out the guns": no such pairs.
- `you may let go an anchor`, then `you may not let go the small bower` is refused, and says so (older).
- "belay tacking ship", "belay it", "disregard that" take nothing back (older; not to be chased).
- The side is still not compared (larboard and starboard braces); booked by the lead.
- `world/reports.py`'s own heading still says that `told_covers` is there, and truth 7.421's words name `reports.told_covers`.
- The changed test of the named grant asks only that Falmouth's refusal does not begin "has not the deck".

## The questions asked

1. **Earlier musts.** "And" within an order, "cease firing and ...", "leave off the chase and ...", the waiting clause, plain "belay that" twice and within a word, "belay my last", the newest course, set and take in, the captain's answer: met in their plain forms, observed. The forms beside them are M1 to M4. Seen to fail with a mend planted out: `test_what_the_captain_told...[in turn]` (all the reading of words), `test_you_may_is_leave...` (the named leave), `test_the_wakes_reason...` (the captain's answer), `test_a_consorts_officer...`. Most plants stopped at the first failure, and left out the vocabulary test, so others may hold them too.
2. **`covers` alone?** No: the grants (M4) and `told_covers` for what the grammar refuses (M6). Danger, below, and with the deck ask the list, observed.
3. **The changed claim.** Old: a grant has no force off watch, for Falmouth. New: Falmouth goes through, the small bower is still refused. Nothing lost beyond the ruling.
4. **The changed words.** test_captain and the wake's test in test_knowledge: words only. test_officer: two refusals and the brief, words only. `test_an_order_never_told...` now also lets the asked order itself be read: harmless.
5. **Pins and truths.** See the runs.
6. **Caches.** The remembering ends with the outermost call and after an exception; hints come back; four threads on two ships gave one answer to each ship. By reading, nothing outlives the call, so no change of ship or vocabulary can meet it. The same play twice gave the same log and list; by checkpoint and by replay the same state, and the same log 300 s on, for the player's officer, a model officer, and a model captain's answer. Three saves of older builds load by both roads; the two made at 91668d57 come to their old digests.
7. **Cost here, loaded machine.** `hear` of 160 words 37 ms; of one order with 26 leaves standing 103 ms; an asking 8 to 57 ms, a whole submit 72 ms; 300 words from the start 0.83 s; the officer's reading with 22 leaves 25 ms, with two grants 105 ms.
8. **94326c63 and 2e0c1565.** Each right, and each held: planted out, their tests fail (the model's, the page's and the prompt's roads each by its own).
9. **What reports.py lost.** Nothing I found still wants it: no user of the dropped names in freesail, tests or tools.

## The sweep

10,622 orders read by the grammar from 4,612 phrases; 360 distinct orders of the ship tried. Told 13 ways: none refused. Taken back by "belay that" (twice over), "do not", "I forbid you to", "never", "as you were", "call me before you", "wait to ... till I come up": none kept. "... when I give the word": 3 kept, all nonsense ("guns before sail the royals"). "I shall ... myself": 280 kept, most by the grammar's open objects (S4). "Mr Pearce, belay that if you please": 360 of 360 kept (M1).

## Runs

All at the stage, on a loaded machine.
- Fast, test_knowledge, test_officer, test_captain: 167 passed.
- Slow tier of the same three: 21 passed, 1 FAILED: `test_the_filters_cost_measured_with_three_stations_seated`, 236 ticks a second with three stations against 448 without, where it wants seven tenths. A measure of speed taken under load; NOT run again and not run at 2e14a491, so I do not know whether the branch has a part in it. Output kept.
- Fast, fifteen files near (consent, consent_promises, director, people, sail_keys_orders, sail_keys_guards, sail_keys_pairs, visitor_name, wardroom_doors, harness_instruments, sail_by_name, standing, captain_rules, checkpoint, tell): 550 passed, 2 FAILED, as above.
- Known truths chosen (38, 47, 78, 79, 80, 82, 7.143, 7.370, 7.383, 7.385, 7.400, 7.420, 7.421, 7.482, 7b.92, 94, 95, 97 by name): 18 passed. No pin or pinned day moved in anything I ran.
- NO RESULT: test_captain_trials, test_replay and test_outside_door (those of officers, captains, words and the deck) were cut off by the stop after five passes and no failure.

## Not reached

- The wording of the mend: every cure I named is untried.
- The rest of the known truths, the rest of the fast tier, the browser, and three quarters of the vocabulary test (its slow parts).
- agent.py, harness.py, seat.py and tools.py whole: read as a delta only, where `leave.py`'s callers led me.
- An order "aboard the <name> ...", "log this", "wake me ...", hails, sheets and stores told and taken back: `told_order` says yes to the first three after a taking back; not played.
- A standing-book order told, taken back, and carried out.
- A sail truly lost, or a course's place renamed, between two askings in a played game. My try pulled a part out by hand, which the game never does, and raised KeyError; I draw nothing from it.
- An old checkpoint that holds named grants and told words together.
- `keep_captains_word` for the words kept for a station nobody holds, and passed on later.
- A consort's hull with a model captain and a model officer.
- The docs of the four commits, but for the brief's words.

- A second look at the filters' cost on a quiet machine (above).

## To run again on the mend

Kept in rd6/; run from inside a worktree there, `PYTHONPATH=.:.. python3 ../x.py`. `lib.py` calls `leave.told_covers` and `leave.leaves`, and may want new names; `olib.py` and the `o*.py` are the same for `old` (2e14a491).

| script | what it asks |
|---|---|
| back.py | after "tack ship", which ways of taking back leave it standing (M1) |
| e2e.py | the same in play, with the deck and without, and the log's line (M1) |
| e2e2.py | a newer order with "at once"; "square the yards"; "cease firing"; "yes, do ..." in play (M2, M3) |
| seq.py | some hundred pairs of words told and an order asked, each with what I want of it |
| seq2.py | undoing pairs in 15 forms of words; which words before an order lose it (M2, M3) |
| forb.py | orders forbidden from the first, in some hundred forms (S6) |
| my.py | "I shall ... myself" and its like (S4) |
| rel.py, rel2.py, rel4.py | a named leave given and taken back in every way; grants beside the list (M4, S1 to S3) |
| rel3.py | stood down and seated anew: does leave outlive it (M5) |
| disagree.py | signals, book sentences, notes, by `told_order`; danger; below (M6) |
| exc.py, exc2.py, exc3.py | the same played, told, taken back and forbidden (M6) |
| wat.py | the line of leave to stations that give no orders (S8) |
| tc5.py | the sweep: 360 orders, 13 ways told, 11 taken back |
| cache.py | the remembering after an exception, over two ships and four threads |
| det.py, det2.py, det3.py | the same play twice, by checkpoint and by replay; what an answer gives |
| ld.py over ob/ and os/ | saves of older builds, by both roads |
| cost.py, loop.py | the time of a word, of an asking, and of a word that runs on (S5) |
| plant.py (in `pl`) | each mend planted out, and the test that fails; its places will want changing |
| slow.sh, near.sh (in `t`) | the tests above |
