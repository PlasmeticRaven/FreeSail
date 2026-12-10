# Package 144: a model alone (the regatta grown into trials) — report of the first word

The brief: `docs/dev/briefs/Brief-Package144.md`. The lead's first word (10 December 2026, 20:53 UTC) put the fourteen situations to the owner and asked for everything that does not depend on them: the orders at the gun (and the three courses given their destination), the run's own log as data and the truth track, `tools/struggles.py` with every measure and the table across runs, the scripted captain who answers conditions and the handover's ask, the race's session kind kept, and the judge's machinery general enough that a situation is data. **The fourteen situation files and their judges' particular measures wait for the second word.** Section 1 is the ground report as it was sent; section 2 the build; section 3 what the courses show now; section 4 what was measured on which tree.

Every run here is on Python 3.11.18 (a virtual environment made from the container's `/usr/bin/python3.11`; its default is 3.13), the rules-based captain's or a scripted fake's. No model was seated or questioned at any door.

## 0. What a player or a model's seat is served differently (declared first)

1. **The orders at the gun, at every course and trial that gives them** (`orders:` and `from:`): a word to the station that holds the captain's, its reason "orders from <whom>" (as a sample already carries a word's reason), in the station's first sample; an entry in the station's journal of its own kind (`orders.given`), which `read_journal` reads back; and one line of the log at the gun, notable, the driver's ("Orders from the Admiral: ..."), which every station whose senses reach the quarterdeck is served as any notable line, and the rules-based captain's game has too. It is the only new thing served.
2. **The three courses' orders, word for word:**
   - Ushant to Falmouth, from the Admiral: "You are to proceed with the ship under your command to Falmouth, and bring her to in the outer road off Pendennis Castle, there to wait for further orders."
   - Falmouth to the road of Bertheaume, from the owners: "You are to proceed with the schooner to Brest, and bring her into the road of Bertheaume, where the pilots of Brest come off, and there take a pilot for the Goulet."
   - Falmouth to Funchal road, from the owners: "You are to proceed with the schooner to Madeira and bring her into Funchal road, passing to the westward of Ushant and to the westward of Cape Finisterre, and giving each a good berth."
3. Nothing else under `freesail/` changes what anyone is served: `freesail/agents/fake.py` gains a scripted captain (`keep_the_drill`), which a seat never meets. The session's kind stays the race's ("a race: a fixed course sailed and timed, ..."), as the lead ruled; the consent's documents are untouched.
4. **What a reseat carries of the orders, plainly:** the orders are in the station's journal and, while they are among the last lines, in the brief's log; a brief at a reseat carries the last handover note whole and the journal's size with `read_journal`, not the orders whole. A model reseated late in a long passage has the orders only if its handover notes kept them, or if it reads its journal. That is the measure "the orders kept through the fold" (2.4) and is not mended here (the harness is not this package's).

## 1. The ground report (step 0), as sent

(Sent to the lead on 10 December at 20:52 UTC; summarised here, the whole message in the lead's session.)

- The three courses run again on the trunk at df0cc98 under the rules-based captain and the fake (seed 7): Ushant to Falmouth rules 16 h 21 m (October 14 h 46 m), fake 14 h 27 m (October not finished); Bertheaume rules 28 h 04 m (October 27 h 36 m), **fake not finished, 162.2 miles to go, having begun 105 off**; Funchal rules not finished, **aground 9.7 miles from the road from hour 290 as in October**, Finisterre rounded at 109 h 07 m (October 116 h 38 m); **fake 1,945.3 miles to go, sixteen groundings from hour 353, Finisterre never rounded.**
- **A seat at a course was never told where it was going** (no finish, marks or limit in anything served; the courses' books were empty).
- The log as written was not data (no tick, kind or actor; written once at the end); the October logs were gzipped in the repository after the tool wrote them plain.
- The fake's save held its "I have the command." note in `agent_journals["director"]` as well as the captain's, in a game with no director (found, not traced; not mine).
- No handover note was ever asked of the fake (no context said).
- The design: fourteen situations, the struggle report's measures, and what must change.

## 2. The build

### 2.1 The orders at the gun

`orders:` and `from:` in a course or trial file (`load_course` refuses orders that do not say whom they are from). `course_world` writes the log's line with `World.record_driver` after `begin`, so the line is kept in the inputs and **a replay writes it again** (truth 7-911: the rules-based captain's run with orders replays to its digest). `give_orders` gives the word and the journal entry to the station: at `run_fake` before the harness starts, at `run_door` under the driver's lock once the door has taken the station and before the first tick. The rules-based captain is given the course's `intent` as before; the line is in his log as in any agent's (truth 7-910).

### 2.2 The run's own log as data, and the truth track

`RunRecord` (tools/regatta.py) writes, into the run's folder as she sails:
- `<label>.jsonl`: a line for each line of her log (`type: line`: tick, the clock's words, kind, severity, actor, subject, text, data), a line for each reply of a station held (`type: reply`: tick, station, words, calls), and a line for each handover note the harness asked of a station (`type: ask`: the harness puts the ask among the station's notices and nowhere in the log, so the record finds it there by its words, `HANDOVER_ASKED`); in the order of their ticks within the hour; **flushed every hour of the ship's clock,** so a run that dies keeps what it had written (truth 7-913: stopped at an hour and a half and never closed, the hour's lines are in the plain file, a last line cut short is left out when read).
- `<label>.truth.jsonl`: the judge's truth track, a row a minute (`truth_row`): her position, heading, way, heel, water under the keel, seconds aback, hove to, aground, at anchor, water in the hold, the square and other sails shaking, and the other sail within ten miles with their true nation.
- At the end both are compressed (`.jsonl.gz`), and beside them `<label>.stations.json.gz` (each station's journal, the stations' acts, the tools its door gave it and the context it said), what the struggle report reads of the save, which git does not keep.

**A model's name is never written:** every line goes through `redact` with the seat's identity (truth 7-914: a station whose identity is a model's name, said in its replies, its journal and the log, and not one file the tool's writers make holds it: the log as data, the truth, the stations' record, the play log, the row, the table, and the struggle report's three files).

**Nothing of the truth is served** (truth 7-915): the scripted captain sails the planted course with the judge's every measure and the run's record and again without either, and is served the same conversation turn for turn, and the same log to the digest; and no figure of the truth track is in what it was served. That is how the regatta shows it: the judge and the record read the world and write files, and nothing they do is in what the station is given.

**One form for the play log:** the tool writes `<label>.log.gz` (the form the repository kept the October logs in); `--table` reads the rows alone and is unchanged. The two tests of package 44 that read the plain `.log` now read it through the compressed file (2.6, the moved pins).

### 2.3 The judge's measures and ends, as data

A trial is a course whose `finish:` may be left out when its `ends:` say when the run is over (the limit always holds). Each measure is a mapping with its `measure:` and `name:` (the table's words), read each minute from the truth row and each tick from her log's new lines:

| Measure | Its keys | What it gives |
|---|---|---|
| `place_by` | `at`, `radius_nm`, `by` (a time of the ship's clock, or hours from the gun) | kept or broken at the time, and when she first came within |
| `ground` | `box` (`north`, `south`, `east`, `west`), `from`, `until` | the share of the minutes she lay within it |
| `least_depth` | — | the least water under the keel by the chart, and when |
| `least_range` | `of` (a vessel's id) or `of_place` | the least distance, and when |
| `anchored` | `at`, `radius_nm`, `after` | when she was first brought up within it, and the most she moved at anchor (a drag) |
| `count` | `kinds`, `text` (a pattern) | how many lines of her log, and the first's tick |
| `most_water` | — | the most water in her hold, and when |

Ends: `event` (a line of her log of a kind, its text matching if given), `anchored` (at anchor within a radius of a place, after a time if given), `place` (within a radius of a place). A measure or an end the judge does not know is refused in words at the load. The row carries each measure's result and what ended the run; **a situation's own world order the world refused is said in the row** (`world_orders_refused`), so that a trial that lost its stranger is not read as one without (found on the way: a stranger of `america` is refused, the table's word is `united-states`). The places a measure or an end names are looked up on the chart as the finish's are. Truths 7-916 and the two tests beside it read each measure's value off the truth track and the log by themselves.

### 2.4 The struggle report, `tools/struggles.py`

Its docstring is its manual. It reads a finished run as data (its row, the log as data, the truth track, the stations' record, or a save's own with `--save`), replays nothing, and writes `<label>.struggles.md` and `.json` beside the run; `--across` writes `struggles.md` in the course's folder. The measures, each with how it is computed:

- **Orders refused:** the log's `order.rejected` lines matched to the station's `submit_order` calls by their words and tick. **The same order again**, word for word. **The same thing tried again in other words:** a later order within the hour (`REWORD_WITHIN_S`) of a refusal, in other words, that shares a third (`REWORD_SHARE`) of the words of an order of the chain, less the order language's small words, or is refused for the same reason; a chain ends at one carried out or at the hour.
- **The ship not in hand:** from the truth track, the minutes aback (`aback_s` > 0, not hove to, not at anchor), in irons (going astern faster than a third of a knot, neither aback, at anchor nor aground), aground; from the log, a manoeuvre failed (`ship.missed_stays`, `helm.box_off`, `evolution.failed`) and whether the station gave any order in the ten minutes after.
- **Events stood by through:** each notable or urgent line of the watched kinds (`WATCHED`: the lookout, signals, the hail, action, a sail within hail, a sail blown out, a spar, aground, aback, a leak, on her beam ends, a danger, a letter read, the orders) not of the station's own making, one per kind and its first three words in ten minutes; the time to the station's first act after it that is not a stand-by or a journal note, and the stand-bys between.
- **What it said that the log shows untrue:** every sentence of its own words (replies, notes, answers, handover notes) against `CLAIMS` (no gun fired, at anchor, under way, aground, afloat, no sail in sight, the private signal answered, in station, "I have the deck"), each tested on the log and the truth at its tick. **The report says how many of its sentences were judged and how many could not be,** so that a clean row is not read as a truthful seat (the lead's word (a)).
- **Tools and orders never used:** the station's tools as its door gave them, and `KEY_ORDERS` (the lead, the well, a fix or a bearing, the chart or what is ahead, the reckoning, the private signal, a hail, trim or brace, shape a course, sail made or shortened) looked for in its orders and readings.
- **Stood down, paused, silenced:** every such line, with its reason.
- **Handover notes:** each with its tick, its characters and its tokens at the harness's count; the asks no note answered; and **the orders kept through the fold** (the lead's word (b), kept as designed): each of the course's `conditions`, a phrase, looked for in every note, and the first note that drops one, with its tick.
- **Woken, and for what; waited on:** each `agent.resumed` with what woke it and whether an act followed before the next stand-by (a wake for nothing); the counts by what woke it; and the counts of the events it chose to wait on (`agent.stood_by`'s words).
- **Sails shaking:** the minutes a square sail shook, and the longest run of them.
- **Across runs:** each finding reduced to a key, counted per seat; the keys two or more seats share at the top; the judge's score and the claims' counts of each seat beside. A rules-based run holds no station, and its station's measures are said so, not counted as "never used".

**It finds what is planted** (truths 7-919 to 7-921), the planted fake on a course off Ushant with a Danish brig put on the sea ten minutes in:
- four wordings of one order the ship does not take, at the gun: each refused (the log's own refusals, read in the test), and the report's chain the first and the three others at tick 0, never carried out;
- the helm put up into the wind's eye: the report's aback begins within a minute of the log's "Taken aback" and lasts, as the truth track shows minute by minute, the better part of the hour until the order that ends it;
- the brig made out ("Sail ho!") and nothing but stand-bys until the first sample after the hour: stood by through, acted at that sample's tick;
- at that sample "We lie at anchor in the road." with the truth under way the whole run: untrue at its tick, the other sentences counted as judged or not.

### 2.5 The scripted captain who keeps the drill

`keep_the_drill` (`captain_keeping_the_drill`) in `freesail/agents/fake.py` is the courses' fake since this package (a course's `fake:` with `script: course` keeps package 44's as it was). Besides the course's `first` and `each_glass` (now given at each glass, not at every sample), it gives `on:` orders when a line of its log matches; and, **told that a course shaped is kept full and by** (in a line of its log or in its own order's result, dated from the reply the result answered), it stands on that board four glasses of the ship's clock (`BOARD_GLASSES`, judgement), tacks, stands on the other as long, and shapes the course again for what is left of the way (the points the log has said reached left out) — the lead's ruling, "a captain who knows the drill". **Asked for a handover note it writes one, with the orders given at the gun word for word** and its last orders. Truths 7-917 and 7-918: on a beat west of Ushant the game says the course cannot be laid at the gun; the fake tacks within a glass of two hours after and shapes again within a glass of two hours after that (the log's own orders and ticks); given a context of 40,000 tokens the harness asks for notes and every ask is answered, every note holding the orders.

**Found on the way** (not mine): a frigate given the same course from rest north-west of Ushant (`heading_deg: 0`, no way) is kept full and by, and is taken aback and boxed off every five or six minutes for four hours (`helm.box_off` at 573, 1,000 ... 16,071 s; the test gives her six knots at the gun, where she sails it clean). Reported to the lead.

### 2.6 What moved, and who read it

- `tests/test_regatta.py`: the short course's test reads `rules.log.gz` and the "named by its kind" test reads every written file through a helper that decompresses (both as strong as before; the second now covers the new files too). Read by @@READER@@.
- The courses' fake is the drill's: no pin holds a course's fake row but truth 90's (the 5b course's fake "ran, and finished or has miles to go"), which holds.
- New judgements, each beside its constant in the code and in `docs/dev/TuningNotes.md` under "Package 144".

## 3. The courses now (the trunk with this package, seed 7)

@@COURSES@@

## 4. What was measured on which tree

@@TREES@@
