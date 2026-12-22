# Carried fault 148: a game loaded and saved again is the same game

Package 138's builder, 18 December. The lead's word of 21:35 UTC (`docs/dev/CarriedForward-M7.md` §4, item 148): the owner's save v3.1-1, loaded, saved again by this build and loaded again, parted between ticks 28077 and 28120, every order of the two visiting stations given twice. It is on `claude/pkg-138`, the trunk merged in at 74abd6f6 (which holds package 138's replay words and carried fault 142's mend).

Python 3.11.18 in a 3.11 environment of my own, the container's default being newer. Every station in my scenes and tests is the scripted fake's; the owner's save stayed with the lead, who ran my three probes on it.

## 1. What was found

### 1.1 The doubling, and why

`World.submit` journals an order as a player's input unless its actor is a station's; until now that was asked of `events.STATION_ACTORS`, one set for the whole process, filled as each `Station` is built. A replay by the acts gives a station's order from its act (`acts.give`), and if no Station of that name has been built in the process by then, the order is journaled as an input as well as kept as the act. Saved again, the game holds both; loaded again, it gives both.

The lead ran my probe on v3.1-1 (21:57 UTC): 730 orders given by acts, 33 of them with an actor no Station of the process then had, all 33 the two Lynx visitors' (the captain's 17, the officer's 16), and no Station of either name made in the whole replay. The movement never made their visitor stations aboard the Indefatigable: the one visitor station it made in that game was the Indefatigable's own officer aboard the Renard at 7374. So in that replay their harnesses never went aboard with them; in play they did.

Two more probes, run by the lead on v3.1-1 (22:09 and 22:22 UTC), say why:
- No person changes hull through `movement.put_aboard` between ticks 27000 and 28400, and the Lynx's captain (Captain Munro) and officer (Mr Baker) are harnessed on the Lynx, not visiting, at their first acts "aboard the indefatigable" (28091 and 28096) and at the game's end.
- At 27680 the Lynx's captain's own act gives "send the boat to the Indefatigable with the captain and Mr Baker", and **this build refuses it**: "The Indefatigable is a mile and a half off, beyond a boat's pull (1 mile); close her first." In play, under the build that wrote the save, it was carried out (they were aboard by 28091).
- So from 27680 the replay is another game. The boat never leaves, the two are never aboard, and the save's acts go on being given for visitors' stations that do not exist in the replayed world, their orders taken for a player's and journaled.

**The root is the replay of another build's game under this build's rules.** Whether a boat's pull of one mile is right, and whether another build's save should replay under this build's rules at all, are not this package's (the lead, 22:22: the owner has ruled that saves need not outlast a build, and the load says it is another build's). What is this package's: the replay must not carry out acts of stations that do not exist in it as if they did, and must say where and why it parted, in the game's own terms.

### 1.2 My own scenes, and a second fault, wider than visitors

`tests/test_replies_placed.py`, `two_visitors`: the brig X alongside the frigate, her captain and her officer of the watch each a fake's station on her, the captain ordering "send the boat to the Amazon with the captain and Mr Cannon" (v3.1-1 at 27680), each speaking aboard the frigate as a visitor. Saved in the old form (no reply kept in its place) and in today's, stamped this build's and another's, each loaded in a fresh process, saved again and loaded again:

| Form, build | Second load equals the first, line for line (unmended) | Mended |
|---|---|---|
| old, this build | yes (69 of 69) | yes |
| today's, this build | yes | yes |
| old, another build | yes, but told "The save is this build's" | yes |
| today's, another build | **no**: 59 lines of 69, parted at tick 62, the first station act | yes |

In none of my scenes did the visitors' orders double: the replay remakes their stations at the boat's arrival (`movement.put_aboard` finds the harness and calls `visiting_station`), as in play.

**Today's form is not free of a re-save fault, and it is wider than visitors.** A game of another build, in today's form, loaded (by its acts, as another build's game is) and saved again:
- the re-save forgot the builds the game was played under: a replay began the World's list anew with this build alone, so the save said `builds: [this build]`;
- its next load took it for this build's own game in today's form, and replayed it by its transcripts;
- but its stations had been driven by their acts in the first load, and a driven station keeps no transcript: every station said and did nothing, and the replay parted at the first station act.

The old form escapes this only because a save without its replies' places is replayed by its acts whatever its build. The lead's item 4 (the list of builds lost at a re-save) is this fault's cause.

## 2. The mend

**The doubling: a station of the game is the game's own fact** (`World.is_station`, `core/world.py`; `world.station_titles`; `acts.known`). Each World answers whether an actor is its station: a station a harness of any of its hulls holds or has held, or one its acts name. An act names its station as it is journaled in play and as a replay gives it, so an order a replay gives from a station's act is that station's by the act, whether or not a harness holds that station in the replay when it comes. `World.submit`'s three questions (a station's order on a sleeping hull, on an awake one, and whether to journal it as an input) and the needs' `person_of` ask it.

What it costs: a set of the game's stations' actors kept on the game's World (`_station_titles`, beside its acts), a lookup an order, and where the actor is not in it a walk over the game's harnesses (a handful). A World from a checkpoint of before is given the stations its acts name the first time it is asked. The set is pickled with the World (a set of strings, no name for the checkpoint's list). Nothing measurable: the 7-997 truths and the replay's files take what they took.

**Acts of a station nobody holds** (`acts.give`, `acts._not_held`): an order, a line or a state of a station no harness of the replayed game holds is not given, and the replay notes, once a station, that it parted there. A harness always holds the station when it acts in play, so such an act is a sure sign the replay is another game. For a visitor ("captain, of the lynx, aboard the indefatigable") the note names his own station at home, and the order of that station the replay refused before it, where it refused one. A visitor's note (his journal's, by his first station's name) is written in his own journal wherever his harness is in the game, not in a new journal of the host's under that name (the lead's may, item 5).

**An order play carried out and the replay refuses** (`acts.order`, `acts._given_order`): a save now keeps, with each station's order, whether play refused it (`"refused": false`). A replay that refuses an order play carried out notes that it parted there. A save from before keeps no such mark, and is told at the first act of a station nobody holds, with the refused order behind it.

**Said** (`replay.parting_words`): a parting the replay knows of itself is said at its tick, whatever the log's marks say, where it comes at or before any the marks show: "Its replay parted from the game as it was played at <time>, tick <t>: <what>. From there the game is another from the same beginning." A save with no marks (the owner's v3.1-1) has no other way to be told. Within a span the marks show, it is said as before, as what the loader first noticed there.

What these cost: one walk over the game's harnesses and seats (a handful) for each order, line or state act given in a replay; in play, the same walk for each order whose actor is no station's (every player's order, since the player's "captain" is none); one boolean on each station's order in a save.

**The re-save** (`core/replay.py`):
- a replay keeps the builds the game was played under, from the save's `builds`, and adds this one, as a checkpoint's load always has (`_rebind`);
- a save whose stations' acts are whole is replayed by them whenever it holds a station, its transcripts kept or not (a re-save of a game replayed by its acts keeps none).

### 2.1 The process-wide set, gone

Mended in the second hash (§9.4). The first said here that no save or replay was touched by its last two readers; that was wrong: whose order a line names is in the log.

## 3. The words

| | Old | New |
|---|---|---|
| A replay by the acts that parts (item 4) | "This save is from before each station's reply was kept in its place, so it was replayed by its stations' acts, which give the log as it was played." then "Its replay parted ..." | "This save is from before each station's reply was kept in its place, so it was replayed by its stations' acts." then "Its replay parted ..." (unparted, as before) |
| A save written by this build of a game played in part under another | "... but the game in it was played in part under another (...) and taken up from its checkpoint." | "... and taken up by this one." (it may have been taken up by a replay, now that a replay keeps the builds) |
| A game of another build loaded and saved again, loaded | "Replayed from its journal: there is no checkpoint beside the save. The save is this build's (...)." | "The save was written by this build (...), but the game in it was played in part under another (...) and taken up by this one." then "It is replayed from its orders under this build's rules, its stations as they played, each order and word at its moment." |
| A replay by the acts of another build's save that parts | "It was written by another build, and is replayed from its orders under this one's rules, its stations as they played, each order and word at its moment (...)." | "... under this one's rules, by its stations' acts (...)." |
| The replay refused an order play carried out (item 1 of the lead's 22:22; a save of this build, kept) | nothing (a save with marks: "Its replay parted ... between <t1> and <t2>"; one without: nothing at all) | "Its replay parted from the game as it was played at Forenoon watch (10:02), tick 120: the X's captain's order 'send the boat to the Amazon with the captain and Mr Cannon', carried out in play, was refused in the replay: The Amazon is seven cables off, beyond a boat's pull (0.1 mile); close her first. From there the game is another from the same beginning." |
| The same, a save from before with no marks (as v3.1-1) | nothing; on v3.1-1 "The captain of the Lynx, aboard the Indefatigable: from ... tick 0; 350 entries differ, of 350" (hash A takes that line out) | "Its replay parted from the game as it was played at Forenoon watch (10:17), tick 1077: the X's captain was never aboard the Amazon in the replay, and what it did there as a visitor is not replayed; its order at tick 120, 'send the boat to the Amazon with the captain and Mr Cannon', was refused in the replay: The Amazon is seven cables off, beyond a boat's pull (0.1 mile); close her first. From there the game is another from the same beginning." |
| A visitor's notes where he never came aboard (the may, item 5) | "The Indefatigable's captain: ... 56 entries differ, none written in play" (a new journal of the host's made for them) | written in his own journal at home; no such line |

The second row moves one pin: `tests/test_checkpoint.py`'s refusal of a save of a game begun under an unstamped build, which ended "taken up from its checkpoint." and ends "taken up by this one."

The last three rows are my scene's words (7-997 e), the boat's pull made a tenth of a mile for the load in place of another build's rule. On v3.1-1 they would read with the Lynx, the Indefatigable, tick 27680 and "a mile and a half off, beyond a boat's pull (1 mile)"; not run there.

## 4. The tests

Beside the replay's truths, in `tests/test_replies_placed.py`:
- **7-997 a** (slow; four cases): the two visitors' game, loaded, saved again and loaded again, and saved and loaded a second time, in the old form and today's, of this build and of another: the play's log line for line, the play's inputs, the builds kept, and no parting said. On the unmended code the two cases of another build fail.
- **7-997 b**: an act of a station no Station of the process was ever built for: not given where no harness holds the station, and its station the World's, so that an order given under that actor is the station's and no input. Fails on the unmended code (the order journaled). Its first half holds the skip; its second, the World's answer (my reader: as first written it asked only `is_station` itself).
- **7-997 f**: the player seated at the officer's station, no model there, eats at it (my reader's must, below). Fails without the mend of it.
- **7-997 c**: a station of one game is not another's: the officer's harness on one World, his order on another with none is an input there. Fails on the unmended code.
- **7-997 d** (slow): a replay by the acts that parts does not say it gave the log as played; unparted, it still does. Fails on the unmended code.
- **7-997 e** (slow; two cases), the lead's case (4): the two visitors' game of another build, loaded with the boat's pull a tenth of a mile (the brig six cables off), so that the replay refuses the brig's captain's boat order that play carried out. It says where and why it parted (at the refused order, for a save that keeps whether play refused it; at the first visitor's act, with the refused order, for one from before with an unmarked log, as v3.1-1), carries out no visitor's act, journals none as a player's, makes no journal of the frigate's for the visitor's notes, and saved again and loaded again is the first load's game line for line, its inputs the same, saying the same parting. Both cases fail on the unmended code.

**The gap, as the lead asked:** the suite had one test of a save saved again, `tests/test_checkpoint.py`'s (by the checkpoint, of the builds and the refusal), and none that loads a re-save and asks whether it is the same game. 7-997 a is that test for a game with stations and visitors; the number 7-997 is the next free on the trunk at 3e395a3b.

## 5. The owner's cases, as the lead asked them named

1. **An old-form save with visitors, saved again: whole.** Loaded, saved again and loaded again it is the first load's game, line for line (7-997 a, old form, either build). No station's order is journaled as a player's input, so none can be given twice: an act's order is its station's by the act (`World.is_station`), and an act of a station nobody holds is not given at all. On v3.1-1 itself the first load is not the played game from 27680 (this build refuses the Lynx's boat), and now says so there; its re-save loads again as that first load (7-997 e, `old`). No replay under this build gives v3.1-1's game past 27680.
2. **Another build's save in today's form, saved again: whole.** The builds are kept and it is replayed by its acts again (7-997 a, today's form, another build).
3. **Either saved again a second time: whole.** The second re-save keeps the same builds and loads as the same game (7-997 a, its third load, all four cases).
4. **Another build's save whose replay refuses an order play carried out:** loaded, it says where and why it parted, in the game's words; saved again and loaded again, it is the first load's game line for line, and says the same (7-997 e, both cases).

## 6. What ran

On e908eb68 (47653113 with the trunk at 74abd6f6 merged in; nothing of the code changed since), Python 3.11.18, this container's four cores, four workers:
- Lint (`ruff check`, `ruff format --check`): clean.
- The tests added or changed and the fast tests of the files the change touches and their readers (`test_replies_placed`, `test_replay`, `test_checkpoint`, `test_between_hulls`, `test_aboard_another`, `test_visitor_name`, `test_crews`, `test_take_up_at_anchor`, `test_laid_afloat`, `test_held_hulls`, `test_signals`, `test_knowledge`, `test_orders_places`, `test_rollup`, `test_health`, `test_people`, `test_seat_hook`, `test_officer`, `test_wardroom_doors`, `test_captain`, `test_world_orders`, `test_hulls`, `test_conftest_lists`, `test_extra_stores`, `test_boarding_checkpoint`): 441 passed.
- The slow tests of the replay's files and of its direct consumers (`test_replies_placed`, `test_replay`, `test_checkpoint`, `test_between_hulls`, `test_aboard_another`, `test_visitor_name`, `test_console`, `test_director`): 38 passed.
- The checkpoint's census and its neighbours (truths 7-605, 7-606, 7-607, every case): 70 passed. The World's new set (`_station_titles`) names nothing for the checkpoint's list.
- Before the merge, on 47653113's code at d361c120 and after: the same files, 359 fast and 35 slow passed; the console's and director's 65; my reader's runs (§7).
- Left out: both tiers whole (the lead's gate), and the slow tests of `World.submit`'s many other readers outside these files; the fingerprint test failed once only where I committed while it ran, and passes alone.
- The push check: said in the message that names the hash.

## 7. Readers

One reader of my own, on the Opus tier, read d361c120 (the diff from f2a710bd) independently, planted each mend's removal and ran the replay's files.

**One must, taken:** the player's own seat was no station to the World's new answer, which counted harnesses and acts alone, so a player seated at a station no model held could no longer eat, drink or sleep there (the needs' `person_of`), nor be woken by an order of his own (`heard_order`); and a save in which a seated player ate would replay to a refusal. Mended: `is_station` counts every hull's player's seat (the seat's orders are still a player's, journaled, their actor the station's with the seat's word after it). Held by 7-997 f, which fails without it.

**Shoulds:**
1. A load to a tick did not carry the replay's refused orders into the copy run on to the next mark, so a visitor's parting met in that copy lost the refused order behind it: taken (`_replay_copy` copies them). No truth holds it.
2. "From there it is another game's" had no referent, and a load to a tick before a sure parting was not told it was handed over before it: taken ("From there the game is another from the same beginning."; "The game is handed over at ..., tick ..., before that moment.").
3. 7-997 b proved its point by asking `is_station` itself: taken (it gives an order under the actor and asks that it is no input).
4. No truth for `person_of` (now 7-997 f), the sleeping hull's branch of `submit`, `known()` as an act is journaled in play, or the `first_by` comparison: the first taken, the others said here and not held.
5. `whose_order` and `events.kept` still read the process's set: in §2.1, for the lead.
6. The words table was broken in two, and §6 and §7 were placeholders: mended.
7. The cost in play was understated (every player's order walks the harnesses): said truly in §2.

The plants (each mend taken out in turn, the 7-997 truths run): every one caught. Lineage not kept, or kept without this build: a (both other-build cases). The road by transcripts again: a (the same). No skip of acts nobody holds: e (old). No parting when the replay refuses what play did, or the refusal not kept in play: e (kept). The visitor's notes' fallback off: e (both). The words not rewritten: d and e. The sure parting's words off: e. `submit` back on the process's set: c. `known()` out of `give`: b.

Its runs at d361c120: test_replay, test_checkpoint, test_between_hulls, test_aboard_another and test_replies_placed with the slow tier, 106 passed; nine more files' fast tests (people, officer, wardroom doors, director, captain, world orders, places, signals, hulls) passed. Its residual, not settled: an act made in the same frame after its own harness moved would carry the old station's name and be skipped as a sure parting; it found no path where a station's act moves its own harness, and did not prove there is none.

The lead's two readers at the gate read it next.

## 8. What the lead's readers of my two merged hashes left (00:05 UTC, 19 December)

None is a must; the lead named this hash the place for them. Taken here:
- **(4) "The Indefatigable's captain: … 56 entries differ, none written in play"**: the may above (§2, §3): a visitor's notes are written in his own journal wherever his harness is, and no journal of the host's is made for them (7-997 e).

Not taken in this hash, so that it can be named by mid-morning; each said for the lead to place:
- **(1)** The sentence "it was stood down by its door in play at that moment, and in the replay could not be", made old again, passes every test: 7-905 q pins its sibling ("… and in the replay never was"). A pin on a made state is the cheap road (a placed door act whose harness the replay holds, its `stand_down` refused); I have not built it.
- **(2)** 7-905 i is a slow test (16.8 s by the lead's reader's clock, in `SLOW_TESTS` since the third pass's B8). Report-Package138 §12.2 calls it the slow truth that held B2 before 7-905 q, its fast pin, and §12.5 lists its moved words; where it reads as fast, the slow tier is meant.
- **(3)** A station reseated in play that the replay never reseats is said only as "notes differ". With this hash's acts rule, its acts after the reseat find their station held (a reseat keeps the station's name), so nothing more is said; a sure parting for it would need the `seated` act's door and model compared with the replay's harness at that tick. Not built.
- **(5)** The register's count held only by an honest edit. A fast test reading the base commit's rows from git (`git show <merge-base>:freesail/core/extra_stores.py`) and failing on growth, or on a row said gone whose place has no `finally`, costs about a second, but needs the base commit in the clone: the cloud's clone is shallow (carried fault 145 names the same want for the hulls' eight tests), so it would skip there unless the clone is deepened or the base fetched. Not built.
- **(6)** Four ways of writing a store the scan does not see, to be added to Report-CarriedFault142 §3.4's list: `ship.__dict__['extra'][k] = v`; `dataclasses.replace(ship, extra={**ship.extra, k: v})`; `operator.setitem(ship.extra, k, v)`; a chained map over `ship.extra`. The first three are a pattern each for `tools/extra_stores.py`; not built here.
- **(7)** Which of the 48 wanting rows a shipped scenario plays: it wants measuring (the line tracer of `tools/extra_stores.py --played` run over each shipped scenario for a stretch long enough to reach a fight, a prize and a boat), about a world's own time four times over a scenario; not measured.

## 9. The second hash (21 December): whose journal, whose ship

e480a631 passed the cloud's whole run and did not merge: the lead's reader, on v3.1-1 itself, found one ship's officer's notes in another ship's officer's journal. This section is what changed. Where it differs from §2 to §5, it is this one that holds.

### 9.1 The must: a journal found by a bare station name on any ship

A note's act names its journal by the station the journal was begun at, and every ship has a captain and an officer of the watch. For a note whose writer was not aboard, my fallback took the first journal of that name on any ship: on v3.1-1, 316 of the Indefatigable's officer's notes and the Lynx's captain's 56 went to the Chevalier's. My report said the visitor's went into his own; I had one ship with those stations in my scene, where the two are the same thing.

A second road to the same fault was older, and is on the trunk: a visiting captain's note reads "captain" aboard his host, and where the host's own captain's station is held it was written in **that** journal, in a replay that parted nowhere (7-997 g, "the boat goes").

Now (`core/note_books.py`):
- **A save of this build** keeps with each note whose journal it is, as the game keeps them: the person's key (`"whose"`), or for a journal of nobody named the ship it was begun aboard (`"of"`). A replay writes it there and nowhere else.
- **An older save** has neither, and two things in it say whose a note was. It holds the journals themselves: words that one journal alone holds, as often as the acts wrote them, are in that one. And the act the note was in: a station's act ends with its state, under the name and on the ship it had then, so the next act of that ship in that tick is mostly the writer's own. It is not for a note written out of turn, nor for prose, which stands in the director's log too.
- **A note goes to who the act says, so long as nothing in the save says otherwise.** Never into a journal already settled as another's, nor, where the note is in none of the save's journals, into any journal already settled as one of them (the save has those whole); and not where another was seated at the station in play whom the replay had no place for. The names a journal's writer had are read from the notes its words alone place in it, as the game went, and from the save's end only where none follows.
- **Where whose it is cannot be known,** the note is left out, never given to who was nearest, and the load says how many were.

My first form of this (dfa24e60) guessed an older note's writer by the acts about it, and named a journal by its station and ship. The next two asked the save's journals and not the acts, the fourth the acts and not the journals. My reader showed fifteen ways in which these went wrong (§9.8).

### 9.2 Held, asked of the act's own ship

`_held_station` asked whether any ship held a station of the name. It asks the act's own ship. Two kinds of act then find nobody:
- **a visitor's, who never came aboard:** not given, as before;
- **a ship's own station's, its person elsewhere in the replay:** said, and **given all the same**. On v3.1-1 the Indefatigable's officer goes aboard the Renard at 7374 in the replay, and is lost to the game with her. In play she foundered before the boat was across, and the officer acted at home from 7421. To leave out those acts would take from the log most of what the officer did that day, and the station is the ship's whoever sits at it.

**What this means on v3.1-1, reasoned and not run:** the first parting said should now be the officer's, at 7421 or near it, and the Lynx's boat at 27680 the next ("It parted further at ..."). The log should be as it was at the last reading. No journal should hold another ship's notes.

### 9.3 Where a parting is dated

At the refused order that led to it, where the replay refused an order of the visitor's own ship that names the host and that play did not refuse, the last that names the visitor himself where one does; else at the first act that finds nobody. So "was the play's until" names no later tick than is known. The first reading's 28091 is 27680 here.

Up to three later partings are said after the first.

"387 entries differ, of 156 written in play" reads "387 entries differ, where the play wrote 156". One words pin moves with it, in 7-905 i: "32 entries differ, of 2 written in play." is "32 entries differ, where the play wrote 2." Where no more differ than were written the sentence is as it was.

### 9.4 The process-wide set, gone

`events.STATION_ACTORS` is deleted, with the harness in `tests/conftest.py` that put it back around every test.
- **Whether the roll-up keeps a line:** each line says whether a station wrote it (`Event.station`), as its World answered when it was logged. It is no part of the line's words, of `to_dict` or of the log's digest.
- **Whose order a line names:** the World says whether a station gives an order beside who gives it (`ORDER_BY_STATION`, taken off the ship with the order's actor, and rowed so in the register of extra stores).

After a checkpoint's load the officer's "call all hands" is the officer's again (7-997 i). The lines already in a checkpoint of before are read as no station's by the roll-up.

### 9.5 What belongs here of the outside reviewer's version (e981c107), read as data

- **The journals' part belongs here,** and I built my own. The fault it names is real: journals were kept by a person's name for every ship, so two people of one name wrote in one (7-997 j). Theirs keeps a key on the person; mine keeps the person on the journal.
- **A hash of its own after:** the director's word reaching only the deck it was said on, a named officer's seat released without touching a namesake's, a person fetched from the quay or a ship by identity and not by post. Each changes play and not the replay. I have read them and tested none.

An old save in which two people of one name shared a journal replays with all of its notes in the first man's; the second takes up the game with none, and the load says his differ. Not mended: the save has them as one.

The second of a name is "<name>#2" by the order the journals are made. In a replay that has parted that order could differ from play's, and the two would change places. Not mended; it wants both a namesake and a parting.

### 9.6 The tests

- **7-997 g** (slow, four cases): three ships, a captain and an officer held on each, one captain visiting. After a replay every ship's own journals are the play's, entry for entry, and the notes in all are as many as the acts gave. With the boat gone and refused, for a save of today's and one from before, and again after a re-save.
- **7-997 h:** a station away from its ship is said, dated, its order given, its note in its own journal.
- **7-997 i:** whose order a line names, and the roll-up, after a checkpoint and beside a game with no such station.
- **7-997 k** (slow): two journals begun at one station of one ship are told apart, in both forms, in their own words and in the same; a note in none of the save's journals is left out and said.
- **7-997 m** (slow, three cases): two men write the same words in one tick, one of them of a ship since lost, a prize master, or an officer visiting; in an older save every man has his own notes again.
- **7-997 n** (slow, two cases): in an older save, notes out of turn, followed by another's act, and prose, which the director's log has too, are in their own journals.
- **7-997 o** (slow, two cases): an officer goes away by boat and another is seated in his place. Where the replay refuses the boat, the second's notes are not in the first's journal, whether or not the first had written any.
- **7-997 p** (three cases): a station rebound with its harness going on, two successions at one station with the same first words, and a journal that was nobody's before it was a man's; in an older save every man has his own notes.
- **7-997 l** (slow): a visitor from one of two ships of one name keeps his notes, and nothing is said to part.
- **7-997 e** now holds too that no visitor's act is carried out, and that the second visitor is said.
- **7-997 j:** two people of one name, two journals, after a checkpoint too.
- **7-997 e, old:** its pinned sentence moves with the date (§9.3).

All seven cases of g to j fail on e480a631. h fails there by its call's new argument, so it does not show the old behaviour. `test_rollup` and truth 50 ask the World where they asked the set.

### 9.7 Not done

- **Two lines of a prize's log change places in a replay** ("stood down by the ship" and "station is unbound", where her officer's station was held), and the load says it parted. The same before this hash (my reader's scene C3). For the lead to place.
- "The director's station is bound", a routine line logged before his harness exists, now goes into the hour's roll-up; it was kept.
- **A harness aboard a ship that leaves the sea is lost with her** (`crews.release_done`), in play as in a replay: a model's seat aboard a prize that founders ends without a word. Read in the code, not run. For the lead to place.
- Carried fault 162 (a save cut short leaves half a file) is the next hash, as asked.

### 9.8 What ran, and the reader

**My reader** (independent, on dfa24e60) said: do not merge. Four musts, each run in a scene of its own, all in where a note goes:
1. Two or more notes in one act: the first went to the station that had acted before.
2. A visitor whose ship had left the sea, or shared her name with another: his notes were lost, and a replay that parted nowhere was told it had.
3. A prize master's notes went to the prize's own officer.
4. Two journals begun at one station of one ship were taken for one another, in today's form too.

All four are mended by §9.1's present form. The reader's scenes, run again on it in today's form and the old, give every journal entry for entry (N, A2, B, B2, S, C3, D). Of the shoulds:
- **Dated at a refused order that was not the cause:** taken for a save of this build, which keeps whether play refused each order. An older save does not, and could still be dated at an order play refused too, where two sent for the same person.
- **The words for notes not kept were untrue:** taken; they no longer speak of a parting.
- **Rules no truth held:** the visitor's act not given and the later partings are now held by e. Held by none: a harness that changed ship inside its own act (`_held_station`'s last clause; the reader's scene S runs it), and the parting dated before the tick a load hands over (the reader ran it).

**My reader again,** on the mend of those four (90ca6ae2): a save of this build held in every scene. Two musts more, in older saves only:
5. The same words at the same tick in two journals: one got both. Two stations stood down together were enough.
6. A visitor who wrote his first note aboard his host, before her own captain had written any, in a replay where he never came: his notes went to her captain.

Both were mended (39fbed5a) by dealing older notes to the save's journals before the replay begins. 7-997 g now has the visitor write first aboard; k has both men write the same words.

**My reader a third time,** on 39fbed5a: a save of this build held in every scene. Three more, in older saves only, all where two men write the same words in one tick:
7. A ship that left the sea has no journals in the save. Her officer's note took the entry of the frigate's officer's, and the frigate's officer's later notes then went into the lost man's journal.
8. A prize master's notes went into the journal of the prize's own officer.
9. A visitor's notes were left out, and said so, with his harness aboard under his own name.

The three have one cause: the save's journals were asked first, and they cannot tell apart men who wrote alike. The act was then asked first (669f6c7c). What was a guess (the station that acted nearest, the first journal left of several) went. 7-997 m holds the three; all its cases fail on 39fbed5a.

**A fourth time,** on 669f6c7c. Three more, in older saves only, the first two new in that commit:
10. The director's log was left out of a faithful replay: its lines are written in other stations' acts.
11. Two people at one station in turn, in a replay that parted before the first left: the second's notes went into the first's journal.
12. A note out of turn went to whoever acted next.

Neither the act nor the journals can be trusted alone, so the two must now agree (§9.1). The reader had only read, and not run, that 11 would still happen where the first man had written nothing; run, it did, and it is mended too. 7-997 n and o hold the four, and all their cases fail on 669f6c7c.

**A fifth time,** on cb8b6bca. Three more, in older saves whose replay parts nowhere, all new in that commit:
13. A station bound to another man while its harness goes on writing: its notes were left out.
14. After two successions at a station, a note was looked for by the names the save has at its end, and went into another man's journal.
15. A journal that was nobody's when it was settled was looked for again by its station, which by then was another man's.

The reader judged that the last two could wait. They put one man's notes in another's journal, which is what this hash is to end, so all three are mended: 13 and 15 on the reader's lines; 14 by reading a writer's names as the game went, which also mends the two successions where both men begin with the same words (the reader's own form of it leaves that one wrong). 7-997 p holds them, and all its cases fail on cb8b6bca.

**A sixth time,** on 7a661187: about 270 random games of one ship and of two (stations seated, stood down, reseated and rebound, words kept, notes out of turn, visitors; the same words and different ones), each loaded in both forms and, in the old form, to a tick. No note was lost or misplaced. The same script finds the faults of cb8b6bca. The reader would let the one that follows wait.

**What can still go wrong, in an older save only:**
- One note in another man's journal: mended in the third hash (§10.3).
- **Left out, and said:** two men's stood-down lines in the same words, where one has since been succeeded; a note out of turn by a man whose journal is under no name in the save; a note out of turn in the same words as another's; the second man's of 11 where the first was silent.

Rows no truth holds, the reader's plants: a note's own "whose" (an older save's road finds the same journal in every scene of the truths); the preference for the order that names the visitor; the settled journals carried to the copy a load to a tick runs on.

**What ran on 7a661187** (Python 3.11.18, the trunk merged first):
- Lint and format, the whole tree: clean.
- Fast and slow tests of what changed and of its direct consumers, 607 passed and 1 expected failure: `test_replies_placed`, `replay`, `checkpoint`, `between_hulls`, `aboard_another`, `visitor_name`, `boarding_checkpoint`, `extra_stores`, `rollup`, `agents`, `officer`, `people`, `door_follows`, `company_moved`, `captive`, `conftest_lists`, `console`, `director`, `server`.
- Known truths 50, 7.384, 7.392, 7.458, 7.605, 7.606 and 7.607: 74 passed.
- The push check on 7a661187 failed on one test I had not run, `test_date_and_war`'s pilot's news: it gives `World.record` a dict where the actor goes, and the new `Event.station` asked it for its first words. The code takes it again as it did; the test is as it was. For an actor that is text the line does what it did, so of the list above only the tests that read `Event.station` were run again.
- Left out: both tiers whole, every other slow test, and the owner's save, which is the lead's to read.

## 10. The third hash (22 December): the lead's reader's two musts, and the odd note

The lead's reader read 9aee58f5 on the stage and failed it on two ways, both older than it, by which a load puts one person's notes in another's journal aboard the same ship. Its verdict is commit 0ca03bcc on `claude/reader-cf148-01XooV48`.

### 10.1 A nobody's journal, its station a named man's since

A save of today's form says of such a note only the ship and the station it was begun at (`"of"`). `_by_key` took the journal lying under that station's name, which by then could be a named man's. It takes now only a journal that is no person's and was begun there, the one under the name or the one a harness still writes in; where there is none and the name is a man's, the note is left out and said. Truth 7-997 q.

### 10.2 A station seated after its man changed

A replay by this build makes every harness at its beginning, and each took the journal of who had the station then. So a man given the station before a model was seated there had his notes in the former man's journal, and a game loaded to a tick went on so. `Harness.start` asks again whose the station is, where the harness was made before its time. Truth 7-997 r, whole and to a tick, in all three forms.

### 10.3 The odd note of an older save

§9.8 owned to one note that could go to another man's journal, and called it narrower than it is: once the new officer is succeeded too, it went there even where he had written, and nothing was said.

The lead ruled that it be taken out and counted, where the save's own copy of that journal has it not. In two of the reader's three rows the new officer's journal is in the save under no name, so that no copy could ever show it. But an older save has more: **its transcripts, with the words of every note a station's model wrote, and the tick.** A note whose words stand there is now that station's or nobody's, whoever acted next (`OldNotes._closed_by`, `_told`). In all three rows the note is in its writer's journal and nothing is left out (7-997 s).

The ruling is built as well, for a note no transcript has: once a journal is known for one the save holds, a note given to it before by the act alone, and not in the save's copy, is taken out and counted (7-997 t, its transcript altered by hand).

### 10.4 The shoulds

- **Rules held by no test:** the person kept with a note, and the ship of a nobody's journal (7-997 u: two men stood down in the same words, and the watchers of two ships); the act that closes a note sought on its own ship (7-997 v). Each of the reader's plants 02, 03 and 05 fails one of them.
- **A parting dated later than its cause:** the first of the refused orders that could have caused it is taken, not the last. It errs early. 7-997 e has a third case, a second order refused a second later.

### 10.5 The reader's mays, not taken

- "Could not be told from the save" is also said where today's save names a ship the replay has not. True that the save says whose it was; the words are left.
- After three further partings the rest are not counted.
- The comment at `test_replies_placed.py:618`, and a `say` in a checkpoint of before going to the roll-up after a load.

### 10.6 A harness lost with her ship: my view, as asked

When a ship leaves the sea, a model's seat aboard her goes with her: it still reads "stationed", is asked nothing more, and nobody is told. I would carry it as a fault of play and not of saves, and mend it first of the five. The seat should be stood down as at any other release ("the ship is lost"), its game saved and the line logged, and its person dealt with by the rules for people in a lost ship. Read in `crews.release_done`, and not tried.

### 10.7 What ran

Python 3.11.18. The trunk is as merged in 9aee58f5: it has moved since, and these commits stand on that hash as the lead asked.
- Lint and format, the whole tree: clean.
- **Fast and slow, on e7e0cd95: 645 passed and 1 expected failure**: `test_replies_placed`, `replay`, `checkpoint`, `between_hulls`, `aboard_another`, `visitor_name`, `boarding_checkpoint`, `extra_stores`, `rollup`, `agents`, `officer`, `people`, `door_follows`, `company_moved`, `captive`, `conftest_lists`, `console`, `director`, `server`, `date_and_war`, `captain`, `harness_instruments`; and known truths 50, 7.384, 7.392, 7.458, 7.605, 7.606, 7.607 and 85: **76 passed**.
- My reader's 31 scenes again: no note in another man's journal; left out and said as before.
- My reader's random games, new ones: 60 of one ship, every journal exact. Of two ships 22 finished before my time limit: 21 exact, and one, in the older form, left out three of a visitor's notes and said so. 9aee58f5 leaves out the same three. A visiting officer and another model seated since at his own station aboard his ship both write in his journal, in the same words as others.
- Left out: both tiers whole, every other slow test, and the owner's saves.

No reader has read this hash yet: it is for the lead's.

## 11. The lead's reader on the third hash (22 December, 11:56)

FAIL on one must, in code. It is no regression: the trunk goes wrong at the first load of the same game.

- **The third must: load, save, update, load.** Another officer has the watch before a model is seated there. The game is loaded by this build, right, and saved again; and that save, loaded by its acts, gave the new officer's model the old one's journal, a private word in it. A replay makes every harness at its beginning, and the first thing each did was put down as its seating. The mend is the reader's, both parts: a harness made for a replay and not yet seated puts nothing down until it is seated (`acts.frame`), and has no journal of anybody's until then (`Harness.__init__`). Truth 7-997 w: the game loaded whole and to a tick, saved again, loaded in the three forms, and each of those saved and loaded a third time; and what the model reads back. It fails on the hash before.
- **The first must's own guard** (`note_books._by_key`: a person's journal is not taken for a nobody's). Truth 7-997 x, by the reader's scene of two ships; it fails with the guard taken out.
- **The station bound to nobody when its model is seated** (the reader's S1) is cured by the same mend.
- **An older save whose transcript has been lost can still misplace the odd note, and says nothing** (S3): both men succeeded since, the note goes to the new officer. With whole transcripts it is right, and the reader found no ordinary way to lose one. It stands.
- **A replay by this build has every model aboard from its first tick** (S4). Older than this package, and carried by the lead.
- An empty journal still written in is looked at too (the reader's may), and a doubled word is out.

**Carried fault 231, in play and with no save.** A watcher of nobody's stood down, its station given to Mr Pearce, whose own model writes in his journal; seated again, the watcher read Mr Pearce's private notes, and not its own. `read_journal` looked by the station's name. It reads what the harness writes in now (`agents/tools.py`). Truth 7-997 y.

**What ran:** `Report-CarriedFault162.md` §6.

## 12. The same reader, a fourth time (22 December, 13:49)

FAIL on 7538b19e, one must; its last one stays mended through four saves and loads in a row.

**The mend of fault 231 turned it round for a named officer's station.** Mr Pearce's model stood down, the watch given to Mr Pascoe, Mr Pearce made master with a model of his own, the officer's station seated again: Mr Pascoe's model wrote in Mr Pearce's journal (so on the trunk), and read there what Mr Pearce's model was writing as master (new with fault 231's mend); and the captain's word to Mr Pascoe was never passed (so on the trunk). A harness took its journal at its first seating and kept it.

- **A station seated again takes the journal of whoever has it now** (`Harness._take_up_the_holders_journal`; the reader's mend A). A nobody's journal is the station's, and stays. After a load by the acts the same is done at its end.
- **The handover note is the relief's,** by the lead's ruling. Where the station is another person's, his brief opens with the last note left at that station, that note and nothing else of the other's journal, once: "The last handover note left at this station, written by ... at ... for whoever takes it next". It is kept by the station (`_left_note`, among a station's journaled state) and not looked for in the former man's journal, which may end with a note he left at another station since.
- **A checkpoint from before** has no note kept so. The one its last holder left in leaving is found by the time he left; where he left none, none is given.
- **Truth 7-997 z:** the reader's scene in play, and saved before the new man is seated and after, loaded by the checkpoint and in the three forms: the same journals and the same note handed on. It fails on the code of before. And a truth for the plant nothing caught: a harness made for a replay has nobody's journal till it is seated.

**A player's seat** is made anew each time it is taken, with the journal of who has the station then. Read, not tried.

## 13. The same reader, a fifth time (22 December, 15:15)

FAIL on 914d03eb, two musts on two kinds of load; in play the fourth is mended and the new words pass. Both are taken by the reader's mend, which it tried on eight random games, each loaded after every step in three ways: 24 the same as play.

- **A game the trunk saved, loaded from its checkpoint** (M5). Its journals were never told whose they are, and passed for a nobody's. The game's own list of persons' journals is asked now, and not the journal. Tried besides on a checkpoint written by the trunk's own code at this day's head: Mr Pascoe writes in his own journal, and has Mr Pearce's note.
- **A game saved while a handed-on station stands empty, loaded by its acts** (M6). The station keeps the key of the journal it took up (`_writes_in`, among its journaled state), and a load gives it back, held or not. What is done at the end of a load by the acts stays, for saves made before.
- **The note is the relief's for the whole seating** (the lead's ruling on S1): a model that takes over a loaded game has it in its new conversation. It is gone when he leaves the station, and when he leaves a note of his own, which is the last then.
- **Three truths more under 7-997 z:** a game with a trunk's journals; the station handed on and empty at the save, by the checkpoint and the three forms; and the model that takes over, in the truth there was. Each fails on the code of before.
- **It stands,** as on the trunk: "The last handover note in this station's journal" is the last of the *person's* journal. An officer who leaves the watch, leaves a note as master, and has the watch again with nobody between, is given his own note as master.

## 14. The same reader, a sixth time (22 December, 17:19)

FAIL on 940e8848, one must, the rest of M5; what was said of that commit held, and both its additions pass.

- **A game the trunk saved with a handed-on station held** (M7). Loaded from its checkpoint, Mr Pascoe's model wrote on in Mr Pearce's journal, for it is never seated again; by its acts the same save was right. The load gives each held station that writes in one of the persons' journals the journal of whoever has it now (`Harness.write_in_the_holders_journal`, from `read_checkpoint`), and the station keeps its key, so that a later save with the station empty comes back right by its acts. What was written before the save stays where it is. In this build a held station cannot be given to another person, so only an older build's game is touched. Tried on a save written by the trunk's own code, before and after.
- **Two truths more under 7-997 z:** that game, and the officer's own note taking the place of the one handed on (the reader's plant p5, which nothing caught). Each fails with its line taken out.
- **Left, by the lead's ruling:** a save by 914d03eb or 9fcdec1e with a handed-on station empty, loaded by its acts, goes back to the first man's journal (neither hash was ever named, so it is counted as no player's save); and a journal given back by a load is not told whose it is until it is next asked for, which matters only with two people of one name.

## 15. The same reader, a seventh time (22 December, 18:33)

FAIL on a20cf098, one narrow must; M7 is mended on the reader's own trunk game, its eight random games are 24 of 24 equal to play, and both new tests hold what they say.

- **The key kept at the load was thrown away where the new officer had no journal yet** (M8). A trunk game loaded from its checkpoint, the watch stood down, saved, and loaded by its acts: the empty watch went back to Mr Pearce's journal. The replay looked for Mr Pascoe's, found none begun, and passed on; the key is told once. The truth had not seen it, since the captain's word in its scene had begun that journal. The mend is the reader's: the journal is begun there (`acts.give`, by `note_books.journal_by_key`). **What else that changes:** a journal is begun empty a little before its first note, as in play; and it is not told whose it is until it is next asked for, as with every journal a note begins. The truth has both cases, with the captain's word and without, and the second fails without the lines. Tried besides on a save written by the trunk's own code, before and after.
- **A rank could pass a held station to another** (S1). A ship's file binds some stations by rank, to the first of her people who has it. `person: "Mr Pearce" comes aboard as second lieutenant` was done with a model at the second officer's station, which was then Mr Pearce's, with Mr Pascoe's model at it; and the load moved it to his journal. The order is refused now, as it is by the station's name: "the second officer's station is held by a model, and goes with that rank: nobody binds another person to a station a model or the player holds" (`orders._held_station_a_rank_passes`).
  - **Refused:** a rank for a person nobody holds, who stands earlier in the list than the man at a held station that goes with it, on any ship.
  - **Not refused:** the same rank for one who stands later; a rank no held station goes with; a held station's rank where nobody has it; and any of them where nobody holds the station. The player at the prompt is not counted, and a rank given over his head is as before.
  - A game of before that did it, replayed, has it refused, as with any rule changed since.
