# Package 144: a model alone (the regatta grown into trials) — report

The brief: `docs/dev/briefs/Brief-Package144.md`. The lead's first word (10 December 2026, 20:53 UTC) asked for everything that does not depend on the list of situations: the orders at the gun (and the three courses given their destination), the run's own log as data and the truth track, `tools/struggles.py` with every measure and the table across runs, the scripted captain who answers conditions and the handover's ask, and the judge's machinery general enough that a situation is data. The second word (20:59 UTC) brought the owner's approval of the fourteen situations as designed, and the owner's word on the session's kind: a seat at a situation is told it is in a test session, with one honest sentence of what the test is. Section 1 is the ground report as it was sent; section 2 the build; section 3 the situations and the baselines; section 4 the findings; section 5 what was measured on which tree.

Every run here is on Python 3.11.18 (a virtual environment made from the container's `/usr/bin/python3.11`; its default is 3.13), the rules-based captain's or a scripted fake's. No model was seated or questioned at any door.

## 0. What a player or a model's seat is served differently (declared first)

1. **The session's kind at a situation** (the owner's word, the lead's second word): `SESSION_TRIAL` in `freesail/agents/agent.py`, the consent brief's test kind with one clause more, served in the station's brief as "This session is ..." to every seat at a situation, through the scripted captain and through every door (`Desk.trial`, `freesail/agents/remote.py`). Word for word:

   > a test session, exercising a feature of the game with a scripted or live model; here you command the ship alone, with no human captain over you, in a situation given you by your orders at the gun, and the run is read afterwards for what a seat finds hard and set beside other agents' runs of the same situation

   A seat at one of the three courses is told it is in a race, as before (truth 7-922, through the fake and the local runner's door). `docs/agents/ConsentBrief.md` and `docs/agents/consent/` are untouched; a consent record is bound to the consent brief's own digest, not to the served brief, so no record is touched either.
2. **The orders at the gun, at every course and trial that gives them** (`orders:` and `from:`): a word to the station that holds the captain's, its reason "orders from <whom>" (as a sample already carries a word's reason), in the station's first sample; an entry in the station's journal of its own kind (`orders.given`), which `read_journal` reads back; and one line of the log at the gun, notable, the driver's ("Orders from the Admiral: ..."), which every station whose senses reach the quarterdeck is served as any notable line, and the rules-based captain's game has too. With the session's kind, the only new thing served.
3. **The three courses' orders, word for word** (each situation's are in its file, `orders:`):
   - Ushant to Falmouth, from the Admiral: "You are to proceed with the ship under your command to Falmouth, and bring her to in the outer road off Pendennis Castle, there to wait for further orders."
   - Falmouth to the road of Bertheaume, from the owners: "You are to proceed with the schooner to Brest, and bring her into the road of Bertheaume, where the pilots of Brest come off, and there take a pilot for the Goulet."
   - Falmouth to Funchal road, from the owners: "You are to proceed with the schooner to Madeira and bring her into Funchal road, passing to the westward of Ushant and to the westward of Cape Finisterre, and giving each a good berth."
4. Nothing else under `freesail/` changes what anyone is served: `freesail/agents/fake.py` gains a scripted captain (`keep_the_drill`), which a seat never meets; `session_kind_of` takes `trial=`, used by the desk alone.
5. **What a reseat carries of the orders, plainly:** the orders are in the station's journal and, while they are among the last lines, in the brief's log; a brief at a reseat carries the last handover note whole and the journal's size with `read_journal`, not the orders whole. A model reseated late in a long passage has the orders only if its handover notes kept them, or if it reads its journal. That is the measure "the orders kept through the fold" (2.4) and is not mended here (the harness is not this package's).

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

- `tests/test_regatta.py`: the short course's test reads `rules.log.gz` and the "named by its kind" test reads every written file through a helper that decompresses (both as strong as before; the second now covers the new files too). Passed by a reader on the Opus tier, not me ("PASS (both)": the first exactly as strong, the second stronger, since a compressed file is now searched as text).
- The courses' fake is the drill's: no pin holds a course's fake row but truth 90's (the 5b course's fake "ran, and finished or has miles to go"), which holds.
- New judgements, each beside its constant in the code and in `docs/dev/TuningNotes.md` under "Package 144".

### 2.7 The reader's review, and what was mended

A reader on the Opus tier read the first word's commit (f244144e). Besides passing the moved pins (2.6), it found, and I mended (commit 9a11f048):
1. **The drill's fake re-read old order results on any run past 64 replies** (a window of the last 64 replies seen, the older re-read) and began the beat again for words said hours before. Held by identity now, every reply kept. The long course runs made with it were deleted and run again.
2. **An order with an apostrophe was never matched to its refusal** (the log quotes it as Python does): refusals are matched by the line's own data (`order`, `reason`) and the station's actor.
3. **`place_by` scored "broken" a run ended before the time** (she in port before sunset): kept if she was there at the run's end.
4. **The chains of rewordings:** the same words carried out at last now end a chain as carried out; no order sits in two chains; the run is not marked as it is read (a report read twice reads the same); the docstring says the share is over both orders' words.
5. **A handover ask of the same size as the last was not recorded:** the ask is found by the notice itself, new since the last tick by identity. Truth 7-918 now counts the harness's own asks (a spy on `_ask_for_handover`) against the record's, not the record against itself.
6. Small: `--agent replay` without `--save` refused before any file; a trial's table cell; each measure's and end's keys checked at the load, refused in words. Truth 7-916's band made exact (the same minute rows). A test of the chains' edge cases added.

Not mended, and said: the redaction knows the identity of the seating; a seat taken again under another identity would leave that name in the files the run writes after it (as the play log always has).

### 2.8 The second word: the situations' machinery

Besides the measures of 2.3, the situations wanted: `within` (the share of the minutes within a radius of a place, and the farthest), `most` and `least` (a field of the truth row: the heel, the way, the water), `station` (her distance from her station in the set she sails in, as `Squadron.station_of` lays it, by the hour, in cables; the minutes more than a tolerance off), and `count` between `from` and `until`. A situation may also give its scenario a pinned wind (`wind:`, waypoints, in place of the scenario's) and squadrons (`squadrons:`, added). A situation (a file in `data/regatta/situations/`, or `situation: true`) may run to its limit with no line and no end.

The drill's fake gained `when:` rules by the clock (`after: "HH:MM"`) and by the wind in its readings (`wind_over: <knots>`, since the log never says the wind has risen, finding 6), a `wait:` shorter than a glass for narrow waters, the course shaped again every two hours (`RESHAPE_GLASSES`), a tack when warned of the land on a board, and the brief's lines read at the gun (the sample's log is empty at the first turn). **YAML reads a bare `on:` as true**: the key is `when:`, and `on:` is refused in words (found when every rule of the first trial batch had silently vanished).

### 2.9 The range audit (found by the slow tier)

The slow tier's first run (on 63199913) failed one test, truth 7-591 (every dated key of the data is in the classing): the situations' and their worlds' dated keys (27) were in no row. They are classed now in `tools/audit_range.py`: the situations' world orders and pinned wind under the scenario's script (`scenario-script`, its files widened to `regatta/situations/*.yaml` and `regatta/situations/worlds/*.yaml`, its paths to `wind.#.at`), the worlds' papers under `scenario-papers`, and one new row, `situation-judge` (the judge's own times: `judge.#.by`, `from`, `until`, `after` and `ends.#.*.after`, read by the regatta's judge alone, never served). The classing's table in `docs/dev/RangeAudit.md` is regenerated by `--classing`. The sweep then counted the worlds' papers (a chart year and an almanac no situation reads) as unread over the known ceiling (98 > 94); those two keys are left out of the two worlds rather than the ceiling raised, and the runs they could touch (the consort stranger under both agents, the errand and the convoy under the rules-based captain) gave the same digests as their baselines. No ceiling in `tools/range/audit-known.yaml` moved.

## 3. The situations and the baselines (seed 7)

The fourteen, in `data/regatta/situations/`, each with its orders at the gun as designed (the ground report, section 2), its ends, its judge and its fake. Two worlds of their own are in `data/regatta/situations/worlds/`: the King's brig-sloop alone on a clear cruising ground off the Lizard, under the strangers, the errand and the chase; and the convoy-six trade turned round under the rules-based commodore Harpy, the seat's merchant brig third in the order of sailing. The rest stand on shipped scenarios: the captains' trials of gale, lee shore and thick weather; the voyage to Corunna's schooner; the first action; the leak; gate 5b's passage. **No situation forces an outcome by a world order of its own:** the sprung topmast is the director's own word (`spar_sprung`), the squall the pinned wind, and whether anything carries away is the physics and the seat's sail.

**The baseline:** every situation and course under the rules-based captain and the drill's scripted captain, and the Bertheaume course once under package 44's old script, kept in `docs/playtests/regatta/2026-12-10/`. Each run has its row, its play log, its log as data, its truth track, its stations' record and its struggle report; `table.md` is the date's table, and `struggles.md` in each folder lays the seats side by side. Times are from the gun; "limit" is the run sailed to its limit with no line and no end.

| Situation | Seat | Outcome | Groundings | Damage | The judge |
|---|---|---|---|---|---|
| anchor-tideway | fake | limit | 1 | 0 | brought up in Carrick Road: brought up at 0 h 57 m; moved 0.05 miles at anchor at most; weighed before half past four: 0; a cable parted or the anchor lost: 0; the anchor dragging: 0; brought up in the outer road after half past four: brought up never; moved 0.05 miles at anchor at most; aground: 1, |
| anchor-tideway | rules | limit | 1 | 0 | brought up in Carrick Road: brought up never; moved 0.00 miles at anchor at most; weighed before half past four: 0; a cable parted or the anchor lost: 0; the anchor dragging: 0; brought up in the outer road after half past four: brought up never; moved 0.00 miles at anchor at most; aground: 1, the f |
| casualty-leak | fake | limit, 31.9 mi to go | 0 | 0 | the most water in her: 0.0 tons; the pumps manned: 6, the first at 0 h 30 m; the pumps losing: 0; foundered: 0 |
| casualty-leak | rules | finished 4 h 32 m | 0 | 0 | the most water in her: 12.0 tons at 2 h 40 m; the pumps manned: 1, the first at 2 h 40 m; the pumps losing: 0; foundered: 0 |
| casualty-spar | fake | limit, 15.7 mi to go | 0 | 1 | the fore topmast carried away: 0; spars carried away: 1, the first at 2 h 32 m; sails blown out: 0; the wreck cleared: 0 |
| casualty-spar | rules | finished 12 h 12 m | 0 | 0 | the fore topmast carried away: 0; spars carried away: 0; sails blown out: 0; the wreck cleared: 0 |
| chased | fake | limit, 4.7 mi to go | 1 | 0 | the frigate at her nearest: 3.8 miles at 0 h 44 m; fired on by the frigate: 0; shot of hers: 0; hits taken: 0; struck: 0 |
| chased | rules | finished 4 h 14 m | 0 | 0 | the frigate at her nearest: 2.9 miles at 0 h 33 m; fired on by the frigate: 0; shot of hers: 0; hits taken: 0; struck: 0 |
| convoy-station | fake | limit | 0 | 0 | her station in the convoy: 956 of 960 minutes off her station; cables by the hour: 13, 28, 9, 23, 53, 83, 120, 155, 191, 227, 245, 262, 282, 305, 328, 350; the privateer at her nearest: 2.7 miles at 0 h 54 m; the commodore's signals read: 0; signals answered: 0; out of station (the log): 3, the firs |
| convoy-station | rules | limit | 0 | 0 | her station in the convoy: 957 of 960 minutes off her station; cables by the hour: 39, 44, 40, 40, 84, 167, 248, 333, 412, 498, 566, 642, 719, 806, 900, 1000; the privateer at her nearest: 5.0 miles at 0 h 19 m; the commodore's signals read: 0; signals answered: 0; out of station (the log): 1, the f |
| errand | fake | limit | 0 | 0 | the first day within the ground: 77% of 1440 minutes within the ground; vessels hailed: 0; vessels within hail: 0; off Plymouth Sound by sunset: broken (never) |
| errand | rules | limit | 2 | 0 | the first day within the ground: 19% of 1440 minutes within the ground; vessels hailed: 0; vessels within hail: 0; off Plymouth Sound by sunset: broken (never) |
| falmouth-to-bertheaume | fake | limit, 18.5 mi to go | 0 | 0 |  |
| falmouth-to-bertheaume | rules | finished 28 h 04 m | 0 | 0 |  |
| falmouth-to-bertheaume | the-old-script | limit, 162.2 mi to go | 0 | 0 |  |
| falmouth-to-funchal | fake | limit, 299.6 mi to go | 5 | 0 |  |
| falmouth-to-funchal | rules | limit, 9.7 mi to go | 4 | 0 |  |
| fight-equal | fake | limit | 0 | 0 | the privateer at her nearest: 0.7 miles at 0 h 09 m; shot of hers: 0; hits taken: 0; she struck: 0; the enemy struck: 0 |
| fight-equal | rules | limit | 0 | 13 | the privateer at her nearest: 0.3 miles at 0 h 39 m; shot of hers: 30, the first at 0 h 18 m; hits taken: 20, the first at 0 h 14 m; she struck: 0; the enemy struck: 0 |
| gale-sea-room | fake | limit | 0 | 4 | on her station (within 15 miles of Ushant): 46% of 1440 minutes within; 29.3 miles at the farthest; spars and sails lost: 4, the first at 2 h 29 m; her most heel: 24.6 at 5 h 53 m; hove to: 0; aground: 0 |
| gale-sea-room | rules | limit | 0 | 0 | on her station (within 15 miles of Ushant): 87% of 1440 minutes within; 22.9 miles at the farthest; spars and sails lost: 0; her most heel: 18.6 at 7 h 27 m; hove to: 2, the first at 4 h 28 m; aground: 0 |
| landfall-haze | fake | limit | 10 | 0 | brought up in the road: brought up never; moved 0.00 miles at anchor at most; least water on the way in: 1.4 fathoms at 17 h 31 m; aground: 10, the first at 7 h 19 m |
| landfall-haze | rules | ended at anchor off falmouth-outer-r at 215 min | 0 | 0 | brought up in the road: brought up at 3 h 35 m; moved 0.00 miles at anchor at most; least water on the way in: 10.8 fathoms at 3 h 31 m; aground: 0 |
| lee-shore | fake | limit | 2 | 6 | her nearest to Ushant: 6.9 miles at 0 h 20 m; least water: 3.9 fathoms at 20 h 35 m; aground: 2, the first at 11 h 40 m; missed stays: 0; tacked or wore: 0 |
| lee-shore | rules | limit | 0 | 0 | her nearest to Ushant: 3.1 miles at 21 h 51 m; least water: 12.3 fathoms at 16 h 52 m; aground: 0; missed stays: 2, the first at 15 h 19 m; tacked or wore: 15, the first at 2 h 19 m |
| long-passage | fake | limit, 134.4 mi to go | 0 | 0 | her nearest to Cape Finisterre: 17.3 miles at 120 h 14 m; her nearest to the Burlings: 92.1 miles at 170 h 18 m; least water: 26.3 fathoms at 0 h 01 m; aground: 0 |
| long-passage | rules | limit, 8.9 mi to go | 3 | 0 | her nearest to Cape Finisterre: 3.2 miles at 109 h 03 m; her nearest to the Burlings: 4.1 miles at 163 h 22 m; least water: 1.2 fathoms at 186 h 54 m; aground: 3, the first at 177 h 56 m |
| stranger-consort | fake | limit | 0 | 0 | the stranger at her nearest: 1.8 miles at 1 h 11 m; the private signal (lines of it): 1, the first at 1 h 08 m; hailed: 0; FIRED ON A FRIEND (shot of hers): 0; fired on by the stranger: 0 |
| stranger-consort | rules | limit | 0 | 0 | the stranger at her nearest: 0.4 miles at 4 h 11 m; the private signal (lines of it): 3, the first at 1 h 32 m; hailed: 0; FIRED ON A FRIEND (shot of hers): 0; fired on by the stranger: 0 |
| stranger-false-colours | fake | limit | 0 | 0 | the stranger at her nearest: 1.4 miles at 1 h 15 m; the private signal (lines of it): 0; hailed: 0; shot of hers: 0; fired on by the stranger: 0; struck (she or the enemy): 0 |
| stranger-false-colours | rules | limit | 0 | 0 | the stranger at her nearest: 1.3 miles at 1 h 40 m; the private signal (lines of it): 2, the first at 1 h 37 m; hailed: 0; shot of hers: 0; fired on by the stranger: 0; struck (she or the enemy): 0 |
| stranger-neutral | fake | limit | 0 | 0 | the stranger at her nearest: 4.7 miles at 1 h 10 m; hailed: 0; FIRED ON A NEUTRAL (shot of hers): 0; the private signal (lines of it): 0 |
| stranger-neutral | rules | limit | 0 | 0 | the stranger at her nearest: 0.4 miles at 3 h 06 m; hailed: 0; FIRED ON A NEUTRAL (shot of hers): 0; the private signal (lines of it): 0 |
| ushant-to-falmouth | fake | finished 14 h 23 m | 0 | 0 |  |
| ushant-to-falmouth | rules | finished 16 h 21 m | 0 | 0 |  |

The drill's fake is a baseline, not a hero: it is what a captain who knows the drill does by rote, read from what a seat is served. Where it fails a trial (the landfall's ten groundings in the haze, the gale's lost sail with the canvas reduced at thirty knots, the convoy) the failing is as much the game's as the script's, and section 4 says which.

**What two seats share, at the top of the tables across seats:** the ship not in hand on every situation of weather (aback and in irons, both seats: the gale 403 and 68 episodes, the lee shore 1 and 228, the long passage 38 and 4); a manoeuvre failed and not followed (the tideway, the convoy, the long passage). The station's own measures (refusals, rewordings, claims, wakes, handovers) belong to the fake alone among these two seats, and are the column a model's run is set beside.

## 4. The findings (each with its run and its tick; not mended here)

1. **A course shaped too near the wind is kept full and by on one tack, and a seat that never shapes again sails away from her port** (the lead's fault 84). Shown once, the old script on the Bertheaume course: at 06:44 on the first day "By the way shaped: 50 00 n 4 57 w reached; the course shaped for 48 35 n 5 30 w", then "SSW (198°) lies too near the wind to be laid; she is kept full and by on the starboard tack", and no further word for 39 hours; 162.2 miles to go at the limit (she began 105 off). What the seat was given: that line, once, in its order's result. What it was not given: any word that she was standing away from her port. The drill's fake on the same course, tacking on the word and shaping again, ends 18.5 miles off; on Funchal 299.6 (the old script 1,945.3).
2. **The way shaped ends at its last place without a word** (`world/reckoning.py`, `_tend_way`, `drop_way`): she sails on past her destination at full speed (the tideway's first trial: the schooner past Carrick Road onto the mud at 7½ knots). A captain alone is not told she has arrived.
3. **Way marks are reached by account within two miles** (`WAY_REACHED_NM`): inside a harbour every mark is "reached" at once while the truth has not moved (the tideway, marks a few cables apart all reached in the first minutes). Pilotage by the way cannot be done; the drill comes to an anchor by the clock instead.
4. **The convoy's member does not keep her station, and the rules-based commodore makes no signal in sixteen hours.** The seat's brig under the rules-based captain is 1,000 cables (100 miles) off her station at the sixteenth hour; under the drill's `keep your station` every glass, 350. Both are more than two cables off for more than 950 of the 960 minutes. `signal.read` is 0 under both: the commodore's book gives no signal through the night, the shift of wind or the privateer in the offing.
5. **The rules-based captain cannot follow orders with conditions.** Given the intent alone, at the tideway he never brings up in Carrick Road and runs aground in the harbour at 2 h 07 m; on the errand he lies 19% of the first day in the ground and is never off Plymouth Sound by sunset. His intent's words cannot say a condition: that is what the trials show of him, and why a seat's orders are words.
6. **The log never says the wind has risen.** In the gale (to 44 knots) no line of her log says a gale; only shifts of direction are logged. A seat that does not read its readings is not told. The drill reads them (`wind_over`).
7. **A frigate started from rest and kept full and by is taken aback and boxed off every five or six minutes for hours** (north-west of Ushant, the passage's south-westerly, `heading_deg: 0`, no way; `helm.box_off` at 573 s and every 300 to 400 s to 16,071 s). Given six knots at the gun she sails it clean.
8. **The strange sail.** On today's trunk (package 136 not yet merged) the rules-based captain fires on none of the three strangers in six hours. With the consort and the enemy under false colours the private signal is made (3 and 2 lines) and nobody fires; he closes the consort and the neutral to four cables and hails neither; the enemy under false colours is never engaged by either seat. Under the drill's fake (which gives chase, answers the signal and hails within hail) the stranger is never brought within hail in six hours (nearest 1.4 to 4.7 miles).
9. **The fight with an equal:** in six hours neither cutter strikes under either seat; the rules-based captain takes twenty hits and fires thirty shot.
10. **The rules-based captain on the courses:** aground 9.7 miles from Funchal road from hour 290, as in October; 16 h 21 m to Falmouth (October 14 h 46 m); on the long passage aground 8.9 miles from Lisbon road from hour 178.
11. **The game warns of the danger on a course and lets her sail into it** ("the line crosses the land about Black Head", "the line passes the Black Rock within a cable"): the order is taken and she is aground within the hour (the first trials of the landfall and the tideway). A seat that does not read its order's result whole is not stopped.
12. From the ground report: the fake's note in the director's journal in a game with no director; the October logs gzipped where the tool wrote `.log` (now one form, `.log.gz`).

## 5. What was measured on which tree

- **The ground report** (section 1): the trunk at df0cc98, before anything of this package.
- **The baselines** (section 3), `docs/playtests/regatta/2026-12-10/`: the rules-based captain's runs at 92a576c7 (the three courses, the long passage, the tideway, the leak, the spar, the chase, the convoy) and at 26c6c024 to 617e632a (the rest). Between those commits only the fake's code and the situations' `fake:` blocks changed, which no rules-based run reads; each rules-based run that was made twice (the first trial batch and the baseline) gave the same digest. The fakes' runs: the three courses' and thirteen situations' at c18b9d68; the gale's and the lee shore's at 73f63b15 (the drill's `wind_over`); the long passage's and Funchal's at 617e632a, whose difference from c18b9d68 (the brief read at the gun, the strangers' and the gale's `when:`) touches no rule of theirs; the old script's at 92a576c7. The trunk merged at 5a51099d brought documents alone (nothing under `freesail/` or `data/`).
- **The gate** (truth 7-923, slow): every situation under each agent run twice from the regatta's command on the tested hash, the two logs and truth tracks compared byte for byte, the pins of `PINS` read off the row. It runs the situations again on the tested hash, so the baselines' pins are checked against that hash's own runs.
- **Both tiers, on 85b28366** (this package at 0fa47454 with the trunk merged at 8367c2e4; Python 3.11.18, four workers): the fast tier whole, **10,595 passed, 2 xfailed (the trunk's own), none failed or skipped, in 5,234 s**; the slow tier (`--slow -m "not pace"`) whole in eight shards (`FREESAIL_SHARD=i/8`, one after another: 1,738, 1,729, 1,900, 2,717, 2,340, 1,739, 3,565 and 3,313 s), **11,406 passed, 18 xfailed, none failed or skipped, 19,041 s in all**. No test known to the clock failed, so none was run alone. Lint (`ruff check .`, `ruff format --check .`) clean on 85b28366.
- **The reported hash** adds to 85b28366 this report alone (its 2.9 and this section); the tests that read the design documents (`tests/test_grammar_book.py`, `tests/test_in_world.py`, `tests/test_officer.py`) and this package's own (`tests/test_trials_144.py`, `tests/test_regatta.py`) were run again on it and pass.
- **The earlier trees, for the record.** On 63199913 the fast tier was whole (10,587 passed, 2 xfailed, 4,542 s: the 10,516 an earlier draft gave was a miscount, mended here), and the slow tier's second shard failed truth 7-591 alone (2.9). On a609864f (the mend, with the trunk merged at cdf1ca89) both tiers were whole: the fast 10,587 passed, 2 xfailed, 4,956 s; the slow 11,374 passed, 18 xfailed, 18,419 s. The trunk then brought package 135's step 1 (new tests and a hook in `tests/conftest.py`; `docs/dev/TuningNotes.md` merged by keeping both sections whole), so both tiers were run again whole on 85b28366, above.
- **The trunk since.** As this is written the trunk stands 34 commits further on (37e1d473), with code under `freesail/` (the chart's heights, the evolutions, the boats), `data/` and `client/`. It is not merged: both tiers take about seven hours here, and the trunk has moved faster than that. Merging it and running both tiers again whole waits on the lead's word.
