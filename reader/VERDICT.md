PASS WITH FINDINGS: the floor and the clock do what the twelve scenes ask, and no game parted from the trunk's in what the ship did, but three things must be settled before the merge: a sleeper now sleeps through repeats that woke that sleeper on the trunk, a call that comes while a reply is on its way is lost under a lowered floor, and one test catch was dropped that nobody asked to drop.

# The floor of waking, and the clock given back: a reader's verdict

Read: the stage 99c61a89 (3d5b902a on the trunk 444bfd3a), and the report as it stands at 25356be4. Python 3.11.18, the trunk in a worktree beside the stage. All stations were stand-ins; no model was started and nothing outside was called. OBSERVED means I ran it; INFERRED means I read it.

## In plain words

- A station that waits is now woken by every notable thing that reaches it. In three scenarios sailed on both trees, every wake the trunk gave was still given, and many more came.
- One group lost something. A person asleep below was woken on the trunk each time all hands were called. Now a second and third call, some minutes after the first in the same words, do not wake the sleeper, though the game still says all hands will.
- A station that lowers the floor is told a call will still wake it. That is not so if the call comes in the moments while its answer is on the way.
- The clock goes back to what the player set, in every case I tried. I found no fault in it. Its tests are weaker than they look.
- The cost is real: about 92 wakes a watch beside a rules' captain, and in a fight of the ship's own, 70 in an hour and a half where the trunk gave 17.
- Games with no model seated were the same on both trees, line for line, but for the weight of two lines.

## MUST

**M1. A sleeper no longer wakes to a repeated all hands, gun, drum or challenge.** OBSERVED. `freesail/agents/harness.py`, `_stand_by_ended` (the `gathered` set in the `asleep` branch); `freesail/agents/floor.py`, `_SAME_WORDS`.
- What I did: seated the master asleep below; the captain ordered `call all hands` three times, 100 seconds apart, with `pipe down` between.
- What I saw: woken 3 times on the trunk, once on the stage. The three lines are each "All hands! (by the captain's order)".
- With lines written by hand, four of each kind two minutes apart (`crew.all_hands`, `signal.private_due`, `action.fired_at`, `quarters.beat`, `guns.salute`, each recorded as notable): trunk 4 wakes, stage 2. (In play some of these are written urgent, and an urgent line other than the grounding is not gathered.) All hands every 400 seconds, six times: trunk 6, stage 3. The far "sound of guns", ten rounds: trunk 10, stage 3; that one is in the table of things that go on, so it is the ruling's.
- Why it matters: the brief says "The existing ends stay (urgent; a call; a sleeper's kinds; what it named)". The turning-in answer, `Harness.md` and the primer all promise "a gun, the ship striking, all hands".
- Least mend: in the sleeper's branch, gather only kinds that the table `floor.THINGS` names (`if why is None and e.kind in floor.THINGS`). I made that change in a copy: all 36 tests of `test_floor_of_waking.py` pass, both tiers. So no test holds the present behaviour, and one should be added for the mend.

**M2. A call can be slept through under a lowered floor.** OBSERVED. `harness.py`, `_in_flight` and `_floor_in_flight`.
- What I did: with the captain's sample open, sent for the captain (`report.called`), then handed in the reply that stands by.
- What I saw: plain "eight bells" wakes at once. "eight bells; not to be called for less" does not wake in ten minutes. "asleep below until called" does not either. The call's line is notable, `_floor_in_flight` returns early for both, and `_in_flight` looks only for urgent lines and danger.
- The trunk loses the call too, so this is not worse than before. But the brief names a call among "What can never be lowered", and the lowered answer says "Still waking you: ... a call".
- Least mend: look for `_called_in(lines)` in `_in_flight`, after the urgent line. In a copy this woke all three. The sleeper's kinds in the same moments have the same gap (INFERRED).

**M3. For the owner: a catch given up that neither the brief nor a scene asks for.** OBSERVED. `tests/test_agents.py::test_the_documentation_item_explains_folding_and_standing_by`; the words in `agents/tools.py` and `agents/agent.py`.
- The test held that the stand-by tool tells a model the notable lines it slept through come "counted and listed" with the waking sample. The words and the assertion are gone. The report says the sentence "is no longer true". The half about waking is not; the half about counting still is, under a lowered floor, and another test in the same file still proves the behaviour.
- It is small. It is a MUST only by the rule you gave me.
- Least mend: add to the `not to be called for less` words that such lines come counted and listed with the next sample, and assert it.

## SHOULD

**S1. Sent for while answering.** OBSERVED. An officer sent for while the reply was on its way was not woken at the sending; the first wake was on arrival, about a minute later. On the trunk neither came. Item 4 (a) wants the sending to end the stand-by. Mend: call `_sent_for_in(lines)` in `_in_flight` too. It worked in the same copy as M2.

**S2. Four rules have no test that would catch their loss.** OBSERVED, by planted faults (below).
- `test_scene_12_and_an_urgent_lines_slowing_stays` never sees a sample close. The urgent line fell while the call was on its way, so the stand-by ends at once and the sample is open again when the test reads 1x. With the rule broken the test passes; answered once more, the clock wrongly goes to 60x. Mend: answer the second sample and assert that none is open.
- `test_scene_12_where_several_are_sampled_together_...` closes first the station the clock was not eased for. Mend: try both orders.
- Nothing tests that guns beyond hearing are not told.
- Nothing tests that a change sets the bound back to five minutes.

**S3. Someone asleep in a cabin is told what only the deck could see.** OBSERVED. `lookout.firing_close` reaches everyone below, with the lookout's whole sentence: "woken: The sixty-four on the larboard bow has opened fire on the razee right ahead." A sleeper would hear guns close by, not who fires on whom. The trunk already does this with `action.*` lines, so it is not a new kind of fault, but it is a new line. Mend: give those below the sound ("Guns, close aboard") by `knowledge.as_heard`, as is done for sail.

**S4. `tools/mends_out_139.py` should not be kept in the tree.** It does not only read and print: it makes a git worktree, rewrites source in it, runs tests there and removes it. It never writes in the tree it runs from. It matches exact lines of source, so it will rot. Its table is in the report. `tools/wake_count.py` is worth keeping: it only reads and prints, and writes a file only when given `--json`.

**S5. The count needs the ruling before models are seated on this.** See point 3.

## MAY

- Contradictory clauses are taken without a word: "; not to be called for less; keep me told at every line" is accepted and the second does nothing. OBSERVED.
- "a notable event; not to be called for less" answers that notable events will NOT wake the station. They do, since it named them. OBSERVED.
- For a station awake, two separate events in the same words count as one thing for five to thirty minutes. In the convoy a fresh order was announced as "a thing that goes on, the line 'By standing order ...'". OBSERVED.
- `captain.on_deck` was raised with `captain.below`; the brief says only "gone below". Sensible, but say so.
- `tests/test_officer.py`: the old comment ("six bells is a long wait and is taken ... nothing bounds it") still stands above the new one and is now false. `test_letters.py`: the test's name still says "replays to its old digests".
- The report says the plain answer is pinned whole in `test_floor_of_waking.py`. It is pinned in parts, with a length limit.
- A game saved while the clock is held for a sample keeps the line "it goes back to 60x", but the hold is not saved. The clock starts at the load's own setting, so no harm. INFERRED.

## The ten points

**1. The floor.** Holds, but for M1 and M2.
- A notable line that reached a station ended its stand-by whatever it named. The lowering lasts one stand-by, carries the warning and is not remembered.
- With the floor lowered, a word, a question, an urgent line and a line of danger to the deck all woke it. The word, the danger and the urgent line did so after a save and a load too.
- The doors: I tried the harness that all doors share, and ran the bridge's, the runner's and the API's own test files. I did not work the browser's page by hand.
- I found no line of a station's own that woke it. The later results of its own order do (an officer who set the fore royal was woken by "Set the fore royal, flying").

Wakes with an officer (with the deck) and a master seated, both trees. The sailing was the same on both, and every tick with a trunk wake has a stage wake:

| Scenario | Ship's time | Officer, trunk | Officer, stage | Master, trunk | Master, stage |
|---|---|---|---|---|---|
| first-action | 1 h 30 | 17 | 70 | 15 | 70 |
| encounter | 2 h | 5 | 37 | 2 | 36 |
| squadron | 1 h 30 | 2 | 24 | 1 | 24 |

(For encounter the figures include any wake in the first two seconds.) Trunk wakes, line by line, for squadron: officer 225 "Her sails lifting" and 480 "The private signal is made to us"; master 480 the same. The stage adds: sails set at 165, 221, 249, 333, 722, 801, 848, 936; yards braced 353, 850, 852, 4017; the captain's purpose 300; orders 360, 607, 3959; the watch short of hands 608; signals 554, 600, 776, 900; wore ship 720; and to the master, 225.

For first-action the trunk's officer wakes are 188 sails lifting; 193 taken aback; 300 the deck taken; 527 guns run out; 720 the private signal answered wrong; 781 fired on; then ten casualties and hits, 1945 to 4718; and 4921 a backstay shot away. The master's are the same less 188 and 300. The stage adds 53 to the officer: chiefly the captain's steering in action (13), the minute's shot given and taken (22), sail and yards, all hands twice, colours and signals. Ten or so are doubles: the casualty wakes as urgent, then again in the minute's line.

**2. Who is woken by what.** Right in all I tried but S3. A captain in the cabin was not woken by the sky, a sighting, a signal or distant firing. A captain ashore was woken by none of six deck lines. A captain aboard another ship was woken by that ship's lines and not by the captain's own ship's. A ship 28 miles off is told nothing of the guns.

**3. The count.** I ran `tools/wake_count.py` on both trees; every figure of the table is confirmed: quiet night 2.0 a watch against 1.0; the road 3.8 against 1.3 (23 and 8 in the day); the third ship 3 against 0; the convoy 92 against 8 (4 without the deck).
- Section 6a is confirmed: 25 (all hands only), 43 (the order's line). For the spell I get 36 in eleven spells if exactly five minutes' quiet does not end a spell, 37 in twelve if it does. Ten minutes: 33 in eight. "About 20" with the hail gathered is likelier 23 or 24, as the six hails are mostly far apart. INFERRED.
- Not counted by the builder: the ship's own action. That is about 187 a watch by rate.
- Who would turn round, of the 67 handling lines: for the three `sail.backed`, everyone on deck. For the captain's own new orders (seven), the officer of the watch. For "not hands enough", the officer, once. For the standing order's trimming and the sails and yards one by one, nobody.

What "a spell as one thing" would sleep through, in this very watch:
- Two of the captain's orders: at 1260 the signal to the ships astern, at 2940 the private signal to a strange sail. An order countermanded inside a spell would go the same way.
- Two of the three sails taken aback (5524, 5525). The whole ship taken aback (`ship.aback`) is another kind and still wakes, but a single sail aback has only its own line.
- Not a casualty, or a failed evolution: they are other kinds, mostly urgent. INFERRED.

The least rule I would put for your ruling, 40 wakes by my reckoning from the list:
1. The captain's own order always wakes, and opens a spell.
2. Sails set, taken in and reefed, yards braced, "not hands enough", and standing orders firing are gathered while the spell lasts (five minutes' quiet ends it). The first of a spell with no order wakes.
3. `sail.backed` is never handling. It always wakes at its first line, as a thing of its own.
4. All hands, and everything else, as built.

So yes: "taken aback" should always wake. Gathering the hails too would save perhaps two.

**4. The clock.** Holds. With the option off and on I tried: two stations looking at once; the player setting 120x, and 1x, during a look; a station released during a look; a station asking the clock kept, then the player raising it, then another look; the same asked while the game was stopped; an urgent line as the look closed. The clock ended where the rules put it each time. With no look open, the clock runs slower than set only where a rule holds it, and the log says so. By a load: the setting is not in a save on either tree. INFERRED from the code: the hold is cleared.

**5. The tests changed.** I ran them on the stage, both tiers; the results are under "Tests run". Passed by me, as someone other than the mover, except where said:

| Test | Before | Now | Passed |
|---|---|---|---|
| `test_letters` replay pin | the replay gives the checkpoint's digests | the same lines, one weight moved, and that named | Yes. Asked: "her captain hurt or gone below, reach the stations they concern as notable lines" |
| `test_officer` danger test, with the deck | danger and the bound end a wait | the same, floor lowered | Yes |
| the same, without the deck, fog | a notable line does not wake it | it does | Yes. Asked: "a notable line that reached it ends its stand-by, whatever it named" |
| the same, bound | nothing bounds the wait | eight bells | Yes. Asked: "Every event wait has a bound" |
| the same, "six bells" refused | taken | refused with the bells to come | Yes, by consequence: the bound, with "refuses a wait that can never come, with the cure". The brief does not name a bell. The ruling the report cites is not in the tree; please confirm it |
| `test_officer` deck's events | handover ends it | the same, lowered | Yes |
| `test_agents`: event or interval; severity and minutes; a bell in flight | the whole answer | its first words | Yes. Asked by item 5 |
| `test_agents`: urgent wakes any stand-by; the model's own word | notable lines slept through, listed | the same, lowered | Yes |
| `test_agents`: the documentation item | "counted and listed" | the floor's words | **No: M3** |
| `test_agent_api` whole session | as above | lowered | Yes |
| `test_director` word on deck | the word ends it | lowered | Yes |
| `test_harness_instruments` (3) | a tripwire or the glass ends it | lowered | Yes |
| `test_knowledge` (5): tripwire below; a say heard; call the captain; the master's work; the passage below | as named | four lowered; the first reads the first wake | Yes |
| `test_known_truths` 7b-117, 7b-118 | the place line; earshot | lowered | Yes |
| `test_local_runner` door note | the whole answer | first words, then the game's | Yes. Item 5 |
| `test_mcp_server` (4) | two sentences side by side | both present; one lowered | Yes. Item 5 |
| `test_sail_by_name` | a 1800 s run | 1860 s | Yes; the row read is the same |
| `test_wardroom_doors` | any of three wakes | lowered | Yes |
| `test_server` ease on station | the scripted watcher's look moves the clock and it stays | a late station's does; the scripted one's does not | Yes. Asked: the option "becomes that same holding". That the scripted watcher eases nothing follows from it; worth a word to the owner |

I count 28 and the pin.

**6. After the builder's own reader.** The report does not name the hash that reader read; from the commits it is e099bf75 (INFERRED). The mends are 5cce51a1, and after it only words changed in the code (3e9d60d6, the clauses), besides tests, documents and the tool. I read all the mends' code as it stands on the stage. M1 comes from there: the gathering for a sleeper was widened past the grounding. M2 too: the look back was built with an early return for the lowered and the sleeping.

**7. The core.** With no station seated, both trees gave the same log line for line in first-action (1 h 30), encounter, squadron and the-channel-observed (2 h each) and merchant-passage (3 h). In convoy-six (2 h) all lines were the same and two `signal.seen` were raised from routine to notable, as declared. Four saves from the trunk with a station standing by (with the deck; off watch; for "a report, or a glass"; asleep) loaded by checkpoint and by replay to the trunk's digest, and went on rightly: a notable line woke the first three, only an urgent one the sleeper.

**8. The words.** `Harness.md` 21j, the primer's chapters 16 and 19 and its table of events agree with the code and are plain enough for a model at a seat, but for "all hands" and "a gun" waking a sleeper (M1) and "a call" under a lowered floor (M2). "Strikes elsewhere" means on ground of another name, as the report says; the primer does not.

**9. The tools.** S4.

**10. Faults planted.** One at a time, each in its own copy. I first saw that each changes what happens:

| Fault | Caught by |
|---|---|
| danger does not wake a lowered station with the deck | `test_scene_9_danger_with_the_deck_and_a_call_wake_through_the_floor_lowered` |
| the floor ignores whether a line reached the station | not by the floor's own file (fast tier); by truths 7-372 and 7b-118 in `test_known_truths.py` |
| guns heard at any distance up to 60 miles | nothing in the floor's file (fast tier) |
| the clock goes back when the first of two looks closes | nothing in the clock's file (fast tier) |
| an urgent line does not cancel the giving back | nothing in the clock's file (fast tier) |
| a change does not set the bound back to five minutes | nothing in the floor's file (both tiers) |

A seventh, a station's own lines let through, changed nothing I could see and no test failed; I do not count it.

Truth 7-1059: unused. It appears only in the brief and the report, on every branch I fetched.

## Tests run

On the stage, both tiers, each file by itself: `test_floor_of_waking` 36 passed, `test_clock_given_back` 22, `test_floor_saves` 3, `test_floor_count` 1, `test_letters` 18, `test_officer` 76, `test_agents` 109 and one expected failure (the report says it is the trunk's own; I did not run it there), `test_agent_api` 22, `test_director` 59, `test_harness_instruments` 8, `test_knowledge` 45, `test_local_runner` 30, `test_mcp_server` 38, `test_sail_by_name` 14, `test_server` 62, `test_wardroom_doors` 22. None failed. Of `test_known_truths` only 7b-117, 7b-118 and 7-372 (passed), not the file; of `test_primer` only the tests of the registry and the in-world words (passed).

Lint and format are clean.

## Not checked

- The whole suite, and the pinned days the report names other than the letter save.
- The browser's page by hand, the console's clock beyond its tests, and any real model.
- The planted faults against the whole suite: another file may catch those I call uncaught.
- A real grounding and kedging off; a far action in sight of a third ship; a weather-thick or night action played through.
- The builder's table of mends taken out: I read the tool and did not run it.
- The lead's list of 21 December, which the report cites and the tree does not hold.
