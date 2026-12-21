# Package 138: a saved game with stations aboard replays to its own end (report)

The brief: `docs/dev/briefs/Brief-Package138.md`. The lead's word on the ground report (20:22 UTC, 10 December 2026): build as proposed, with six words, each answered below (section 4). The lead's word at the gate (06:30 UTC, 11 December 2026): the replay passes and the parting check does not; back for one pass. That pass is section 10, item by item, and every section here is brought to it. The lead's list on that pass (01:50 UTC, 12 December 2026) and its addendum (02:04) sent it back once more for a load to a tick and the words served: section 11, item by item, which overrides what sections 0 to 10 say of a load to a tick and of the loader's words. New truths 7-900 to 7-909, in `tests/test_replies_placed.py`. Every station in every scene and test is the scripted fake's, behind a door that answers late (`RemoteModel`), its replies delivered by `Harness.deliver` between two ticks as the game's server delivers a door's; no real model was seated or asked. The owner's saves were not handed to the builder; what is said of them comes from the brief, the triage and the lead's own run on one of them.

Every run here is on Python 3.11.18 (a virtual environment made from `/usr/bin/python3.11`; the container's default is 3.13). "The trunk" is `claude/dreamy-darwin-d77nty` at 88b5477 unless said otherwise.

## 0. Declared first

### 0.1 What a player is served that differs

- **The loader's words** (all quoted as served in section 5):
  - a save from before this package with a station in it, replayed by its stations' acts, says so and says what a station taken up from it is given;
  - a save with neither its replies' places nor its stations' acts says from which tick its replay may part;
  - a replay whose log parts from the play's says so, and only then (the lead's rule at the gate): between which two ticks, by the save's marks of its log, and in which ship's log; the first sign the replay noted in that span, where it noted one; and the system the save was made on, where it is another. A save that does not say which system it was made on is told nothing of it.
  - a station's notes that differ from the play's, the log not shown to part, are said as notes: whose, aboard which ship, from when, how many entries; and whether the log is the play's (checked whole by the save's marks and its log at the end), the play's as far as the marks reach at a load to a tick (and as replayed after the last mark checked: the save marks every tenth line), or as replayed (a save that holds none of the play's to check it by, or whose marks reach no tick before the one loaded to). Where the log parts, a station's notes that differ before the span are said as notes too. Never "another game's" on a note alone.
  - a ship of the save's that a whole replay has not made is said as a parting.
  - after a `follow`, the ship whose log is shown, at the save's end or at the tick loaded to.
  - another build's save replayed by its stations' acts: one line, in a player's words, that its log may differ only where this build's rules differ; this build's own: that its acts give the log as it was played. Then, once, two lines shorter than before, what a station taken up from it begins from.
  - a load to a tick: "Replayed from its journal: the game is loaded to tick N, short of its end, where no checkpoint is" (before: "Replayed from its journal: not read: the game is replayed to tick N, short of its end").
  - a save file cut short or spoilt: one plain line and nothing loaded, where the decoder's own words were shown.
  - A save of a game with no station, or a new save whose replay agrees, is served the words of the trunk, unchanged.
- **The log of a save from before, loaded on this build:**
  - With its stations' acts whole in it (every save since package 42, the owner's among them), it is now replayed by those acts and is the log as played. On the trunk it was replayed by the transcript and could part from the play. A player who loads such a save sees the game that was played, not another.
  - Without its stations' acts, it loads as on the trunk.

### 0.2 What a model's seat is served that differs

- **After a load of a save from before by its stations' acts**, a door that takes up a station gives its model a different start:
  - It begins at its brief, as a station seated again does: the brief, then the situation at the seating, with the last lines of the log it would have heard, the readings and its journal (the last handover or stand-down note in it whole, with whose it was and when, and the journal's size).
  - It is not given its conversation as it was played. On the trunk that conversation was rebuilt by the transcript road, but the road could part from the play; a save from another build was already loaded this way.
  - The deck, the stand-by and what the captain's word allowed (the grants, the general authority) stand as they stood at the save. The lead's word 1 supposed the grants lapse here as at a re-seating; on this road they do not, at the trunk or at this hash. I have not changed that rule (it is another package's), and the loader's words say what is true (section 4, word 1).
- **A new save** (this package's): its stations' conversations are rebuilt by the transcript road as on the trunk. Nothing differs in what a seat is served in play.
- **The stations reading during a replay** (`api/readings.py` `_station_held`):
  - A station that a replay has restored but not yet seated no longer holds the station in `the stations` reading. In play a door made the harness as it seated it, so nobody held the station before.
  - On the trunk, every station of a save read as held from tick 0 of its replay. The station seated partway through the game was therefore read as held by the other stations, whose readings then differed from the play's. In the reader's scene the repeat detector then paused the officer in the replay where it had not in play.
  - This reaches a seat only during a replay, and in a game played on after a load to an earlier tick, before a station's seating.
- **A game whose start came from a save or checkpoint without the mark (the reader's finding 8):**
  - Its every save is unmarked, even if a station seated after that load had every reply placed. Such a save is loaded by its stations' acts (with the take-up of the first point above).
  - This is the conservative side: the mark is only written for a game whose every reply was kept with its place from its start.

### 0.3 What a save holds that it did not

- On each reply in a station's transcript:
  - `after_inputs`: the count of the game's inputs before it;
  - `seq`: its number among every station's replies and every door's act, on every hull, counted once on the World;
  - `"between": true` on a reply taken through `Harness.deliver`, which comes from outside the loop (a door's reply, and any reply its own poll takes there).
- On each station's record:
  - `door_seqs`: the number of each of its doors' acts, in the transcript's order, kept beside the transcript. A door act's own entry is written exactly as on the trunk; `tests/test_agent_api.py` and `tests/test_agents.py` read it whole.
  - `stationed_seq`: its seating's number, since a door seats a station between two ticks too.
- At the save's top:
  - `"replies_placed": 1`, for a game whose every reply was kept with its place from its start (a new game; a game replayed from a save that was);
  - `"log_end": {"lines", "digest"}`, the log at the save's tick;
  - `"system": {"kind", "python"}`: `platform.system()` and Python's major and minor version (e.g. `{"kind": "Linux", "python": "3.11"}`), nothing that names a person or a machine.
- On each hull's block: her `log_end`.
- At the save's top and on each hull's block, `"log_marks"` (the second pass): at every tenth line of the log, `[lines, tick, the first sixteen figures of the digest of the log to there]`, so that a load can say between which two ticks a replay's log parts from the play's, and check a load to a tick against the play's before it.
- `"format"` stays 1 (truth 7-908 reads it).

What it costs: the gate's scene, 119 replies on three stations, is 436,232 bytes on the trunk and 445,999 at the hash (+9,767, 2.2%); about 80 bytes a reply. A game with no station gains about 230 bytes (`replies_placed`, `log_end`, `system`). The marks of the second pass cost about 6 bytes a line of the log: the gate's scene (1,003 lines and the Renard's 378) holds 6,933 bytes of them in a save of 469,106 (1.5%), on the tree of the second pass; the save's size at the first build was measured on an older trunk and is not compared with it.

### 0.4 What the second pass changes beside the words

- **A replay by the stations' acts falls asleep where the play did** (`Harness.fall_asleep`): a station driven by its acts has no turn open, and fell asleep where in play an open turn kept him awake; it now falls asleep only at a tick where the save's journal says he did. And where in play he fell asleep and was woken before the station's next act (woken in the same tick by a shot), that act, which journals only what changed since the play's last, found the replay's station still asleep and his needs asleep, and he never fell asleep again (the reader's finding of the second pass): a station driven by his acts now has his state set back to the last one journaled before each act's change is laid over it (`acts.apply_state`; an act journals only what changed since the last, and what the replay's own world did to him between two acts, outside any act, was in play done and undone or read by a sample between the same two), and a station that state takes out of his sleep is woken by his needs as in play. His state after each act is then the play's at it, his notices too (the reader's second finding: the words his needs told him had piled up in them, and a door taking him up is served them). In the scenes measured (the frigate and the first action, the table's hours shortened; the prize master aboard the Renard) the journal is the play's and the logs the play's.
- **A seat's admission is written in the director's log by the replay** (`seats.admitted_again`), as the door wrote it in play.
- **A visitor's note, replayed by his acts, is written in his own journal** (`acts.give`), and not in the journal of whoever holds a station of that name aboard the ship he visits.

## 1. The ground report, as it was sent (summary)

- The divergence was reproduced by a scene of my own. The first action (the cutter against the Renard), two hours, three fake stations on two hulls, the replies at awkward times. Saved, and loaded by `load_report`.
- The first parting: the cutter's log at line 59, tick 200. The player's refused order of that tick and the two stations' replies came back in another order.
- Three small scenes showed the same cause alone:
  - two replies in one tick come back in the seats' order;
  - the player's refused order comes before a reply in play and after it in the replay;
  - a deck given in the same tick as an officer's refused order wakes him a tick early in the replay.
- **The cause:** the transcript road gives a door's reply wherever the replay's own sampling polls for one (`Playback.reply`, polled from `_tick_step` inside the World's tick and from `_order_step`). In play the reply came between two ticks, after the inputs given before it, in the order the doors answered. The transcript kept only its tick and its count of orders.
- The door's other acts had this mended in 37i; replies never were.
- I had not then made the cascade with fakes (section 4, word 3, now has it).

## 2. The mend, by file

- **`freesail/agents/harness.py`**
  - `placed(world, between)` writes a transcript entry's place: `after_inputs`, `seq` (counted on the one World, `game_of`), and `between`. `_take_reply` writes it on every reply. `deliver` marks the replies taken in it as `between` (`_delivering`). `door_act` keeps its number in `_door_seqs`, and `start` keeps its in `_start_seq`; the record saves them as `door_seqs` and `stationed_seq`.
  - `restore` marks a station with a `stationed_seq` as seated by the replay at its place (`_start_placed`); `due_to_start` refuses it until the replay hands it over.
  - `Playback` holds back an entry made from outside the loop (a `between` reply, a door's act with its `seq`) until the replay hands it over (`placed`, `_held`). It notes a parting (`note_parting`) when a reply polled as before is given later than its tick.
- **`freesail/core/replay.py`**
  - `replay`, the transcript road of a save with `replies_placed`: at each point where the loop gives acts (between two ticks before the tick's inputs, and after each input), `give_placed` gives the due entries made from outside the loop in `seq` order across every station and hull. A reply goes through the station's own `deliver`, as the door delivered it; a door's act goes through `on_between_ticks`; a seating goes through `start`.
    - An entry that cannot be given there (no turn of its station open) is let go, to be given as before, and the parting is noted.
    - A playback left with an entry of the replayed span is noted as parted.
  - `road_of`: a save with stations whose acts are whole and whose replies' places are not kept is replayed by its acts, whatever build wrote it.
  - `check_replay` takes the road for this build's own save from `road_of`, and adds `placed_words`.
  - `after_replay_words`, used by every door that replays (`load_report`; the console's `replay` command; the REPL's `replay_save`), gives two things:
    - `placed_words`, for another build's save replayed when asked, where the rule's own words have not already said it;
    - `parting_words` (as the first build had it, replaced in the second pass by the bullet below): the replay's own notes, the stations' journals and the log's end each said as a parting.
  - Partings are noted only while a replay runs (`_replaying`). The checkpoint's pickler drops `replay_partings`, `_placing` and `_replaying`.
- **`freesail/api/readings.py`**: `_station_held`, as in 0.2.
- **`freesail/ui/console.py`, `freesail/agents/repl.py`**: their replay paths say the parting (`after_replay_words`).
- **`freesail/core/world.py`**: `replies_seq` and `replies_placed` (class defaults, so a checkpoint from before reads), the save's new keys, `log_end_of`, `system_stamp`, and in the second pass `log_marks_of`.
- **The second pass** (`freesail/core/replay.py` unless named):
  - `_hull_pairs`: each block of a save with the replayed hull of its id, the top block the game's first hull's whichever ship is followed (shape 1).
  - `log_parting`: a block's log against its marks and its end; `parting_words` says a parting only where one parts, between the two ticks, with the first sign the replay noted in that span. The replay's notes of a reply (no turn open, given late, never given) are signs, never partings.
  - `journal_notes`: a station's journal against the save's by the keys the saved entry holds; at a load to a tick, matched with any journal of the replay's (a person's, under another station's name before he came there; shape 2), and said as notes.
  - `followed_log_words`, `_why_words`, `_ship_names` and the words of `placed_words`, `check_replay` and `TAKEN_UP_WORDS` (items 5 to 8, 10); `load_file`'s plain words (item 11).
  - `slept_in_play` and `Harness.fall_asleep` (shape 3 c); `seats.admitted_again` (3 b); `acts.give` for a note (3 d).

Nothing under `freesail/physics/` is changed, and no ship file.

## 3. The truths, and each with its mend taken out

| Truth | What it holds | Fails on the trunk | Changed copy of the hash that fails it |
|---|---|---|---|
| 7-900 | The gate: two hours of the first action, three fake stations on two hulls (the cutter's officer and lookout, the Renard's lookout), a fight (≥ 20 broadsides), replies only at every 20th tick (during evolutions, between samples), two in one tick in the other order, after the player's refused order, the lookout stood down by its door with its turn open, a reply heard after that, and re-seated. Saved, loaded by `load_report`: both logs line for line, both states, every transcript equal, no parting said. | yes: the cutter's log at index 62, tick 200 | C1 |
| 7-901 | The parting that grows: the Renard's captain's station strikes between two ticks in the tick of the cutter's broadside. The replay has every broadside of the play (the one after the strike's tick too), the strike at its tick, and both logs whole. | yes: the broadside at 6000 lost, the strike a minute early, the logs of different length | C1 |
| 7-902 a, b | Two replies in one tick come back in the doors' order; a reply after the player's refused order comes after it. | yes, both | C1 |
| 7-902 c | A station seated partway through the game (the lookout at tick 100, after the officer's reply of that tick) is seated in its place, and the log is the play's. (The reader's finding.) | yes | C1, C8, C9 |
| 7-903 | The trunk's save (made by its save call) with its stations' acts: loaded by its acts, its log the play's (digest and lines), as another build's and as this build's own; the loader's words. | (new words and road) | C2 |
| 7-904 | A save with neither: loaded by the transcript as before; the words give the tick of its first reply; another build's refused unless asked, then the same words. | (new words) | C3 |
| 7-905 | The loader says a parting only where the log parts, between which two of the save's marks, with the first sign in that span (a reply moved two ticks; a mark changed; the log's end changed); another system said only where it parted and only where the save names one; a journal's difference said as notes with the log the play's; a reply with no turn open, given late or never given, the log agreeing, said as nothing; never refused. (7-900 adds a hull's log's end, the ship named.) | (new words) | C4, C17 |
| 7-904 b | A save cut short by bytes: plain words from the loader and the console's `--load`, a whole save beside it loading as before. | yes (the decoder's words) | C16 |
| 7-905 vii to x | A load to a tick says the log the play's only as far as the marks reach (vii); notes before the span where the log parts are said (viii); a journal only the replay keeps is said (ix); a ship the whole replay has not made is a parting (x). (The reader's findings of the second pass.) | | C20, C21 |
| 7-905 b | After a `follow` (the drivers on the Renard from tick 300), a whole load and a load to tick 600: no parting, no notes, and whose log is shown; at tick 200, no such line. (Shape 1, item 10.) | yes | C10 |
| 7-905 c | A person's journal under a second station's name from tick 200: loads to ticks 100 and 220 told no difference. (Shape 2.) | yes | C11 |
| 7-905 d | Two recorded replies swapped, the log and the state the play's: no parting. (Shape 4.) | yes | C12 |
| 7-905 e | A door admitted under a director's seat: the director's log of the replay the play's. (Shape 3 b.) | yes | C13 |
| 7-905 f | An officer falls asleep where he stood (the fatigue table's hours shortened in the test): replayed by his acts, asleep at the play's ticks, on the frigate (the extra sleep) and in the first action (woken by a shot in the tick he fell asleep, and asleep again six times). (Shape 3 c.) | yes | C14, C18, C19 |
| 7-905 g | The cutter's officer aboard the struck Renard as her prize master: replayed by his acts, his notes in his own journal. (Shape 3 d; slow.) | yes | C15 |
| 7-906 | Loaded to an earlier tick by either road: the play's log to that tick. | | C1 (the transcript road) and C2 (the acts road) |
| 7-907 | A game with no station: three shipped scenarios, an hour each, replay to the play's digest with the trunk's words; the trunk's own save of a game with no station loads to its play's digest. | | C5 |
| 7-908 | What a save holds: every reply's place, a door's act written as on the trunk with its number in `door_seqs`, the seatings' numbers, one count across stations, `between` on delivered replies after the refused order of their tick, the replies of one tick in the order they came, `replies_placed`, `log_end`, `system` (two keys), the format still 1. | | C6 |
| 7-909 | A station taken up after a load by its acts is given its brief with its journal's last handover note and the journal's size, and no reply of the play's; its grants and deck as played; the loader says so. | | C7 |

The changed copies (each a worktree of the hash with one change, `tests/test_replies_placed.py -k` on the truths named):

Each changed copy is a worktree of the hash with one change; the truths named are run with `tests/test_replies_placed.py -k`. C1 to C9 were run on d687aaf0; C8 and C9 were run again on e27fca14, with 7-902 c's lookout seated after the officer's reply of its tick:

| Copy | The change | Truths run | Result |
|---|---|---|---|
| C1 | `give_placed` hands nothing over | 7-900, 7-901, 7-902 a b c, 7-906 | all six fail |
| C2 | `road_of` without the acts road for a save without the mark | 7-903, 7-909 | both fail |
| C3 | `placed_words` says nothing for a save with neither | 7-904 | fails |
| C4 | `parting_words` says nothing | 7-905 | fails |
| C5 | `log_end_of` counts one line more | 7-907 (four) | the three scenarios fail. The trunk's own save passes, since it has no `log_end` for C5 to spoil; that half of 7-907 guards that the trunk's saves still load, and fails with C2 if they are given to the wrong road |
| C6 | `_take_reply` writes no place | 7-908 | fails |
| C7 | the take-up's words left out | 7-909 | fails |
| C8 | `_station_held` counts a restored station not yet seated | 7-902 | c fails (index 18, tick 110: the officer paused in the replay); a, b pass |
| C9 | `restore` never seats a station at its place | 7-902 | c fails (index 16, tick 100: the lookout seated before the officer's reply); a, b pass |

The second pass's changed copies, each a worktree of 982f864c with one change, the truth named run alone (`--slow`):

| Copy | The change | Truth | Result |
|---|---|---|---|
| C10 | the top block read against the followed hull | 7-905 b | fails |
| C11 | no person's journal matched at a load to a tick | 7-905 c | fails |
| C12 | a replay's note said as a parting where the log agrees | 7-905 d | fails |
| C13 | the seat's admission not written by the replay | 7-905 e | fails |
| C14 | a station driven by its acts falls asleep whatever the play's journal | 7-905 f | fails |
| C15 | a visitor's note given to the station of its name aboard | 7-905 g | fails |
| C16 | a save cut short read by the decoder's words | 7-904 b | fails |
| C17 | the log's marks not read | 7-905 | fails |
| C18 | a driven station's state not set back to the last journaled before an act | 7-905 f | fails |
| C19 | a station taken out of his sleep by his state's act not woken by his needs | 7-905 f | fails |
| C20 | a ship the whole replay did not make not said | 7-905 | fails |
| C21 | the log said the play's wherever one mark was checked | 7-905 | fails |

A sweep at 982f864c: each of four saves loaded to about ninety ticks spread over its game and whole (`two_doors` a and b, by the transcript; the `follow` scene; the trunk's fixture as this build's own, by its acts): no parting, no notes, no ship missing said on any of the 370 loads.

Each truth of the second pass (7-904 b, 7-905 b to g) was also run against 1613ebde, the hash sent back, with this pass's test file beside its code: all seven fail there.

## 4. The lead's six words

1. **What a station is given after a load by its acts.**
   - It is given what a re-seating gives: `take_over` sends `resend_brief`, whose situation carries `journal_words` (the last handover or stand-down note whole, with whose it was and when, and the journal's size), the last lines of the log it would have heard, and the readings.
   - It is not given its conversation as played.
   - Truth 7-909 reads it from the turns the door's model is handed.
   - The grants and the deck stand as at the save: the acts' state sets them, and `take_up_after_replay` does not lapse them (truth 7-909 reads them against the play's). This corrects the word's premise; the rule is not changed. The loader's words say: "the deck, the stand-by and what the captain's word allowed it stand as they stood at the save."
2. **`log_end` told truly across machines.**
   - The save keeps `system` (`platform.system()` and Python's minor version).
   - Where a replay has parted and the system differs, the loader says "It was made on another system (Windows, Python 3.12; this is Linux, Python 3.11): a long day's last hours can sail otherwise on another system, which may be the reason."
   - (Struck in the second pass, as the reader showed: the first build said nothing of the system for a save that names none, and this line said it was told so. It is told nothing, and section 0.1 now says so.)
   - A parted replay is said and never refused (truth 7-905).
3. **The cascade as a truth.** Made: truth 7-901 (section 3).
   - What I tried before it: a stand-by woken by another station's line, a driver's notable line before a stand-by, a deck given in the same tick as an officer's order, and a strike by a held Renard whose rules captain then stood aside (no fight).
   - The harness absorbs most of these: an event that falls while a call is on its way ends the stand-by either way.
   - What grows is the third branch of the cause. A reply on another hull is taken, on the trunk's road, inside her own tick, which runs before the followed ship's guns in the World's tick. A strike so taken is seen by the cutter a minute early (5940 for 6000), and the broadside at 6000 is never fired. The logs differ in length (467 against 470), the guns are secured earlier, and the end state differs.
   - That is the owner's v3-1 shape (a strike and broadsides gone), and the lead's run on the owner's save by its acts stands beside it.
4. **The loader's words**, as served in the harbour and at the prompt: section 5.
5. **`until_tick`**, by both roads: truth 7-906. A new save is loaded by its transcript, and a save without its places by its acts, at ticks 300 and 605, and each is the play's log at that tick with no parting said.
6. **The thirty-eight files whole, both tiers, and three shipped scenarios with no station byte for byte:** sections 7 and 8.

## 5. The loader's words as served

Quoted afresh in the second pass, at 982f864c, after the reader's findings. Each save was loaded at the console's prompt (`console.start_world` and `loaded_words`, as `--load` prints them) and through the harbour (`POST /api/harbour/start {"load": ...}` on the server's own app, the start's `lines`, as the page shows them). The saves are the truths' scenes: `two_doors` as saved; the trunk's fixture as this build's own; the same stripped of its acts; the save of `two_doors` with the officer's reply of tick 20 moved to tick 22 (a replay that truly parts), and the same marked as made on Windows; the save of `two_doors` with one entry of the officer's journal changed (notes that differ, the log the play's); and the trunk's fixture as it is, another build's. The paths are the scratch directory's; `rules` is the fingerprint of the tree the words were taken on.

**A new save (two stations, this build).**

At the prompt (`--load`):

> Loaded a-new-save.json: replayed to tick 1200, Morning watch (04:20); the log's digest is a383e1b020558692.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 78ea604cbb7d1237).  

In the harbour (the start's `lines`, as the page shows them):

> The book of standing orders is empty. Begin with none, give your own, or load the starter book: read the standing orders from data/standing_orders/starter.orders (the primer's chapter 11, 'The starting book', gives each routine with its reason).  
> Loaded /tmp/tmpl8asdroa/h-a-new-save.json/saves/a-new-save.json: replayed to tick 1200, Morning watch (04:20); the log's digest is a383e1b020558692.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 78ea604cbb7d1237).  

**A save from before, replayed by its stations' acts (the trunk's, as this build's own).**

At the prompt (`--load`):

> Loaded a-save-from-before-replayed-by-its-stati.json: replayed to tick 1800, Morning watch, 1 bell (04:30); the log's digest is 54b0d06aad11680b.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 78ea604cbb7d1237).  
> This save is from before each station's reply was kept in its place, so it was replayed by its stations' acts, which give the log as it was played.  
> A station taken up from here begins again from its brief and its journal, not from its conversation as it was played; its deck and the captain's leave stand as at the save.  

In the harbour (the start's `lines`, as the page shows them):

> The book of standing orders is empty. Begin with none, give your own, or load the starter book: read the standing orders from data/standing_orders/starter.orders (the primer's chapter 11, 'The starting book', gives each routine with its reason).  
> Loaded /tmp/tmpl8asdroa/h-a-save-from-before-replayed-by-its-stati.json/saves/a-save-from-before-replayed-by-its-stati.json: replayed to tick 1800, Morning watch, 1 bell (04:30); the log's digest is 54b0d06aad11680b.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 78ea604cbb7d1237).  
> This save is from before each station's reply was kept in its place, so it was replayed by its stations' acts, which give the log as it was played.  
> A station taken up from here begins again from its brief and its journal, not from its conversation as it was played; its deck and the captain's leave stand as at the save.  

**A save with neither (no place kept, no acts).**

At the prompt (`--load`):

> Loaded a-save-with-neither.json: replayed to tick 1800, Morning watch, 1 bell (04:30); the log's digest is 100108749e83f163.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 78ea604cbb7d1237).  
> This save is from before each station's reply was kept in its place, and before its stations' acts were kept whole: its stations' replies are given again where this replay asks for them, so from Morning watch (04:00), tick 20, its stations' first reply, its replay may part from the game as it was played.  
> A station's notes are not all as written in play: the officer of the watch's aboard the Amazon from Morning watch (04:00), tick 40 (2 of its 9 entries). They are a station's notes alone: the log is as replayed, the save holding none of the play's to check it by.  

In the harbour (the start's `lines`, as the page shows them):

> The book of standing orders is empty. Begin with none, give your own, or load the starter book: read the standing orders from data/standing_orders/starter.orders (the primer's chapter 11, 'The starting book', gives each routine with its reason).  
> Loaded /tmp/tmpl8asdroa/h-a-save-with-neither.json/saves/a-save-with-neither.json: replayed to tick 1800, Morning watch, 1 bell (04:30); the log's digest is 100108749e83f163.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 78ea604cbb7d1237).  
> This save is from before each station's reply was kept in its place, and before its stations' acts were kept whole: its stations' replies are given again where this replay asks for them, so from Morning watch (04:00), tick 20, its stations' first reply, its replay may part from the game as it was played.  
> A station's notes are not all as written in play: the officer of the watch's aboard the Amazon from Morning watch (04:00), tick 40 (2 of its 9 entries). They are a station's notes alone: the log is as replayed, the save holding none of the play's to check it by.  

**A replay that parted, the same system (the officer's reply of tick 20 moved to 22).**

At the prompt (`--load`):

> Loaded a-replay-that-parted-the-same-system.json: replayed to tick 1200, Morning watch (04:20); the log's digest is eabcd4a8d9468b5d.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 78ea604cbb7d1237).  
> Its replay parted from the game as it was played between Morning watch (04:00), tick 20, and Morning watch (04:00), tick 35. From there the log is another game's from the same beginning.  

In the harbour (the start's `lines`, as the page shows them):

> The book of standing orders is empty. Begin with none, give your own, or load the starter book: read the standing orders from data/standing_orders/starter.orders (the primer's chapter 11, 'The starting book', gives each routine with its reason).  
> Loaded /tmp/tmpl8asdroa/h-a-replay-that-parted-the-same-system.json/saves/a-replay-that-parted-the-same-system.json: replayed to tick 1200, Morning watch (04:20); the log's digest is eabcd4a8d9468b5d.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 78ea604cbb7d1237).  
> Its replay parted from the game as it was played between Morning watch (04:00), tick 20, and Morning watch (04:00), tick 35. From there the log is another game's from the same beginning.  

**A replay that parted, made on another system (the same, the save made on Windows).**

At the prompt (`--load`):

> Loaded a-replay-that-parted-made-on-another-sys.json: replayed to tick 1200, Morning watch (04:20); the log's digest is eabcd4a8d9468b5d.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 78ea604cbb7d1237).  
> Its replay parted from the game as it was played between Morning watch (04:00), tick 20, and Morning watch (04:00), tick 35. From there the log is another game's from the same beginning.  
> It was made on another system (Windows, Python 3.12; this is Linux, Python 3.11): a long day's last hours can sail otherwise on another system, which may be the reason.  

In the harbour (the start's `lines`, as the page shows them):

> The book of standing orders is empty. Begin with none, give your own, or load the starter book: read the standing orders from data/standing_orders/starter.orders (the primer's chapter 11, 'The starting book', gives each routine with its reason).  
> Loaded /tmp/tmpl8asdroa/h-a-replay-that-parted-made-on-another-sys.json/saves/a-replay-that-parted-made-on-another-sys.json: replayed to tick 1200, Morning watch (04:20); the log's digest is eabcd4a8d9468b5d.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 78ea604cbb7d1237).  
> Its replay parted from the game as it was played between Morning watch (04:00), tick 20, and Morning watch (04:00), tick 35. From there the log is another game's from the same beginning.  
> It was made on another system (Windows, Python 3.12; this is Linux, Python 3.11): a long day's last hours can sail otherwise on another system, which may be the reason.  

**A station's notes that differ, the log the play's (one entry of the officer's journal changed).**

At the prompt (`--load`):

> Loaded a-station's-notes-that-differ-the-log-th.json: replayed to tick 1200, Morning watch (04:20); the log's digest is a383e1b020558692.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 78ea604cbb7d1237).  
> A station's notes are not all as written in play: the officer of the watch's aboard the Amazon from Morning watch (04:00), tick 55 (1 of its 181 entries). They are a station's notes alone: the log is the play's.  

In the harbour (the start's `lines`, as the page shows them):

> The book of standing orders is empty. Begin with none, give your own, or load the starter book: read the standing orders from data/standing_orders/starter.orders (the primer's chapter 11, 'The starting book', gives each routine with its reason).  
> Loaded /tmp/tmpl8asdroa/h-a-station's-notes-that-differ-the-log-th.json/saves/a-station's-notes-that-differ-the-log-th.json: replayed to tick 1200, Morning watch (04:20); the log's digest is a383e1b020558692.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 78ea604cbb7d1237).  
> A station's notes are not all as written in play: the officer of the watch's aboard the Amazon from Morning watch (04:00), tick 55 (1 of its 181 entries). They are a station's notes alone: the log is the play's.  

**Another build's save, replayed by its stations' acts (the trunk's as it is).**

At the prompt (`--load`):

> Loaded another-build's-save-replayed-by-its-sta.json: replayed to tick 1800, Morning watch, 1 bell (04:30); the log's digest is 54b0d06aad11680b.  
> The save was written by another build (m7, rules 856a6270cdacdd9a); this is m7, rules 78ea604cbb7d1237.  
> Its stations were replayed as they played, each order and word at its moment, since there is no checkpoint beside the save: the log may differ from the one that was watched only where this build's rules differ.  
> A station taken up from here begins again from its brief and its journal, not from its conversation as it was played; its deck and the captain's leave stand as at the save.  

In the harbour (the start's `lines`, as the page shows them):

> The book of standing orders is empty. Begin with none, give your own, or load the starter book: read the standing orders from data/standing_orders/starter.orders (the primer's chapter 11, 'The starting book', gives each routine with its reason).  
> Loaded /tmp/tmpl8asdroa/h-another-build's-save-replayed-by-its-sta.json/saves/another-build's-save-replayed-by-its-sta.json: replayed to tick 1800, Morning watch, 1 bell (04:30); the log's digest is 54b0d06aad11680b.  
> The save was written by another build (m7, rules 856a6270cdacdd9a); this is m7, rules 78ea604cbb7d1237.  
> Its stations were replayed as they played, each order and word at its moment, since there is no checkpoint beside the save: the log may differ from the one that was watched only where this build's rules differ.  
> A station taken up from here begins again from its brief and its journal, not from its conversation as it was played; its deck and the captain's leave stand as at the save.

## 6. A fault found on the way, not mended (another package's)

**A prize master's station puts her own captain's station out of the save.**

- In the strike scene played on past the strike (the first action, 7,200 ticks), the Renard's captain's station is held by a fake. She strikes, and the cutter's rules captain takes possession.
- The cutter's officer's harness goes aboard her as her prize master (package 82: the harness goes with its person). It is then her `agents["captain"]`, in place of her own captain's harness.
- The save's block for the Renard then holds no station (`"agents": []`), and the World's agents hold the officer under the cutter's seating. Her own captain's record and transcript are gone from the save, though his acts are in it.
- A replay of that save seats no captain on the Renard. Her rules captain shows false colours at the first minute, and the game parts from tick 60.
- The loader of the second pass says so where the logs show it: "Its replay parted from the game as it was played at Forenoon watch, 4 bells (10:00), tick 0. From there the Renard's log is another game's from the same beginning." Her log parts first, at tick 0, where the play's has her captain's station seated and the replay's has none; the cutter's log parts after it. The first build said tick 11, from a journal.
- This is the prizes' and the person-aboard's (packages 74, 82, 97), not this package's. Truth 7-901 ends before possession for it.
- The scene is `strike_scene(7200)` of `tests/test_replies_placed.py`; the save's block shows it at once.

**A save loaded to a tick before a later seating does not leave that station out** (the reader's, found on the second reading, and the same on the trunk at 88b5477).
- With `until_tick` 50 and a lookout seated at tick 100, the station's record is still restored.
- In the game played on from the handover, the lookout is seated at tick 100 and its spent playback feeds the recorded replies.
- That contradicts the loader's words "what the save holds after it is left out". Not mended here: the play to the tick handed over is the play's (truth 7-906), and what is played after it is the game going on.

## 7. What was measured on which tree

- **The trunk at 88b5477** (a worktree of it, `PYTHONPATH` set to it):
  - the ground report's scenes;
  - the trunk's own saves of `tests/fixtures/pkg138/`, made by `pkg138_make_trunk_saves.py` and made again from the committed script byte for byte;
  - truths 7-900 to 7-902 a b, run against the trunk's code and failing as section 3 says;
  - the strike scene's cascade (5940 for 6000; 467 lines against 470);
  - the three scenarios with no station.
- **This branch:**
  - the gate's scene and the size of a save at 8ec0d1f;
  - the scenarios with no station at 74bc7a23;
  - the removal table at d687aaf0 and e27fca14;
  - the loader's words at ce806c7e;
  - the tiers of the first build on 1845efbd (section 8).
- **The second pass:**
  - 1613ebde, the hash sent back, in a worktree: the lead's shapes 1, 2, 3 b, 3 c, 3 d and 4 reproduced by scenes of my own, and the seven truths of the pass failing there;
  - 83c9873a: the cost of the marks, the prize-master save's words (section 6), the scenarios with no station;
  - 982f864c (after the reader's findings): the removal table C10 to C21, the loader's words of section 5, the reader's scenes again, a sweep of loads to many ticks;
  - the tiers on the hash reported (section 8).
- **A game with no station, two hours of each of three shipped scenarios** (`data/scenarios/first-action.yaml`, `first-passage.yaml`, `merchant-brig.yaml`), played, saved and loaded by `load_report`. The play's and the replay's digests:

| Scenario | Lines | Trunk, play = replay | Hash, play = replay |
|---|---|---|---|
| first-action | 436 | 93ba0771bbe6102a | 93ba0771bbe6102a |
| first-passage | 12 | 0dcae38874030e60 | 0dcae38874030e60 |
| merchant-brig | 28 | f4237491e2eeb228 | f4237491e2eeb228 |

  Byte for byte the same on both trees, the loader's words the trunk's; measured again in the second pass at 83c9873a, the same three digests and the trunk's words. The first passage and the merchant brig write little in two hours with no order given; the first action, fought by the rules captains, is the one of weight. Truth 7-907 holds this for an hour of each.

## 8. The tiers

- **Where:** every run was on Python 3.11.18, a virtual environment made in the container, whose own Python is 3.13. Each tier ran in shards (`FREESAIL_SHARD=i/n`, `-n 4 -p no:cacheprovider`) as tracked background tasks.
- **The tree:** all of it at cad4a1b2, the second pass with the trunk at 39be160c (package 90's anchor words) merged in. The hash reported adds one commit to it, this section, and changes no code, test or data, so these runs stand for the hash.
- **The trunk since:** while these runs went, the trunk moved on to 70dd81c0. It brings packages 135 and 147: chart and view code (`freesail/world/chart.py`, `client/`, `tools/`) and their tests, none of them a file this package changes. It merges without a conflict. It is not merged here, since a merge would need both tiers again on its hash: section 10 says so to the lead.
- **Lint:** `ruff check .` and `ruff format --check .` are clean.

| Tier | Shard | Passed | xfailed | Failed | Time |
|---|---|---|---|---|---|
| fast | 0/2 | 4994 | 0 | 0 | 6352 s |
| fast | 1/2 | 5619 | 1 | 0 | 6282 s |
| **fast, whole** | | **10613** | **1** | **0** | |
| slow | 0/8 | 1216 | 0 | 0 | 3376 s |
| slow | 1/8 | 2376 | 6 | 0 | 3516 s |
| slow | 2/8 | 1247 | 1 | 0 | 4408 s |
| slow | 3/8 | 1251 | 2 | 0 | 4555 s |
| slow | 4/8 | 1255 | 0 | 0 | 4048 s |
| slow | 5/8 | 1352 | 0 | 0 | 3902 s |
| slow | 6/8 | 1438 | 0 | 0 | 4031 s |
| slow | 7/8 | 1289 | 1 | 0 | 3992 s |
| **slow, whole** (`--slow -m "not pace"`) | | **11424** | **10** | **0** | |

- **No test failed in either tier.** None of the known flaky tests failed in these runs, so none was run alone for them. The fingerprint timed under half a second failed once earlier in this pass, in a run of nearby suites, not a tier; run alone five times it passed five times. It is recorded, not mended.
- **The run before the merge:** both tiers also ran whole on 89ca2f46, the second pass before the trunk's package 90: fast 10609 passed and 1 xfailed; slow 11380 passed and 10 xfailed; none failed.
- **Slips:** the container's time limit on a background task stopped a run of the slow tier at 89ca2f46 twice partway (once with the fast tier ahead of it, once with two pairs of shards in one task); the shards stopped were run again from the start, each pair in a task of its own. A run on 13a17bc6 was stopped by me when the reader's findings changed the code. The table counts only whole runs. The machine ran slower in this pass than in the first (a fast shard 1 h 45 min, against 43 min).

## 9. Readers

- **The first build moved no pin and changed no existing test.** The second pass moves one pin of words (`tests/test_replay.py`, declared in `docs/dev/TuningNotes.md`, old beside new), passed by the reader of the second pass. The reader read every truth here, and the whole mend, twice, and the second pass once.
- **The reader** was a reading agent apart from the builder, read-only, its scripts in the scratch directory.
- **First reading (at ecca4771): nine findings.**
  - Mended:
    - the station seated partway through a game (finding 1; mended with the readings fault it led to; truth 7-902 c);
    - the parting not said at the console's and the REPL's replay, and the partings and the replay's hand left on a live world or in a checkpoint (2);
    - the system sentence said for every save from before, and a journal's later key read as a parting (3);
    - the untested checks and the empty door checks of 7-908 (4);
    - stamps and systems written by the functions that chose them (5);
    - `door_seqs` lost at a take-up (7);
    - a hull named by her id (9).
  - Declared: the report behind the code (6), and the mark's conservative side (8, section 0.2).
- **Second reading (at d687aaf0): four findings, and the late-seating path found sound in every case tried.**
  - 7-902 c did not need the seating's place: mended at e27fca14, the lookout seated after the officer's reply of its tick (C9 now fails it).
  - The "from which tick" line was said twice under `--replay-anyway`, and was missing at the console's and the REPL's replay: mended at ce806c7e (`after_replay_words`).
  - A load to a tick before a later seating: on the trunk too, section 6.
  - The report's text: mended here.

- **Reading of the second pass (at b91dc638): twelve findings; the moved pin passed.**
  - Mended:
    - a load to a tick said "the log is the play's" for lines past the last mark it checked (1): the words now say how far the marks reach, and the log as replayed after it; a hull not checked makes the log "as replayed" (truth 7-905 vii);
    - shape 3 c half mended (2): a station woken in the tick of his sleep never fell asleep again in a replay by his acts; now his state's act sets back the replay's own sleep and his needs are woken (7-905 f, the first action's scene, whose seven sleeps the replay now has; and the reader's prize-master scene, its Renard's log the play's again);
    - the report's false sentences (3);
    - a station's notes before the span where the log parts were dropped (4): said (7-905 viii);
    - the pool's excuse at a cut too loose, and a journal kept only by the replay never compared (5): the excuse now needs both journals accounted for, and the replay's journals under names the save has none for are compared (7-905 ix);
    - a hull of the save's that a whole replay did not make was never said (6): said as a parting (7-905 x);
    - the load-to-tick clause matched by a pattern far from its source, and "where no checkpoint is" (7): one constant (`UNTIL_WHY`) for both, and "where its checkpoint does not reach";
    - whose log is shown, said only by `load_report` (8): said by every door that replays (`after_replay_words`);
    - "at its minute" (acts are given at their second): "at its moment", the moved pin moved with it and declared again; "(1 of its 1 entry)": "its one entry"; a JSON file with no game in it (no `format`, `seed` or `end_tick`): the plain line (9);
    - the log read twice at every save (10): its end and its marks in one reading (`log_end_and_marks`).
  - Kept: "tick N" and the build's fingerprint in the loader's lines: the loader's words name ticks throughout and the fingerprint line is the trunk's (package 37d); not this package's to change.
  - Noted: 7-900's window is read from the save's own marks (12): 7-905 iii and iv hold the marks' ticks literally.
- **Re-reading of the mends (at 13a17bc6): the moved pin passed as it stands ("at its moment"); mends 1 and 4 to 10 held, no new false alarm or missed parting found.**
  - Mended:
    - a driven station's state still drifted from the play's through his notices, the undo of his own sleep taking the replay's values and not the play's last journaled (1): the state is now set back to the last journaled before each act (section 0.4; 7-905 f checks the state and notices; C18);
    - the report's quotes of item 6 and its claims for shape 3 c, and the missing ship left out of the rule's paragraph (2);
    - "to tick 20" where a mark checks the log's first lines and not every line of its tick (3): the words now name the line ("the play's to its line 20, of ..., tick 20"); "until then": "until tick N".
  - Kept, noted: where the only parting is a missing ship, or a first-build save with no marks, no notes are said beside it; where one hull has no mark before the cut, the log is said "as replayed" for all (4: conservative); a ship with no log lines is said missing like any other (5).

## 10. The second pass: the lead's word at the gate, item by item

**The rule** (the gate's measure): the loader says the log parted only where the log is shown to part. A save from this pass holds its log's marks at every tenth line and its log at the end, on every hull. A whole load checks both, and a load to a tick checks the marks before it. Where a log parts, the loader says between which two ticks and in which ship's log. Nothing else is said as a parting: a station's notes, and what the replay noted of a reply. A ship of the save's that a whole replay has not made is said as a parting too (the reader's finding). A save from before this package holds no mark and no log at the end, so on such a save, the owner's among them, no parting is ever said but a missing ship; its notes, where they differ, are said as notes with "the log is as replayed". The state is not checked: the save holds no record of the play's state, and I did not add one.

**Shape 1, after a `follow`.**
- Cause: `journal_parting` and the check of the log's end read the save's top block against the World's names, which after a `follow` are the followed ship's; the top block is the game's first hull's (`World.save` writes it under her).
- Mend: every block is read against the hull of its id (`_hull_pairs`).
- Truth 7-905 b (the Renard followed from tick 300) fails on 1613ebde: "parted at tick 20".

**Shape 2, a person's journal at a cut.**
- Cause: one journal is a person's, and a station's name points at it only from his coming there.
- Mend: at a load to a tick, a journal of the save's is matched with any journal of the replay's (the person's under the name he had then) before a difference is said; at a cut only the entries before it are compared.
- Truth 7-905 c (Mr Pearce told a word as officer of the watch at 50, bound to the lookout too at 200) fails on 1613ebde: "parted at tick 50" at loads to 100 and 220.

**Shape 3, the harness's own notes.** Made equal where I found the cause; what is left is said as notes, never as a parting.
- (a) "Took the deck from Captain ...": **not reproduced, not mended.**
  - Tried on the acts road, the journals equal in both:
    - a model captain's "you have the deck" to a model officer;
    - the rules captain's deck by rule, at tick 300 of `dispatches-falmouth`, 2,400 ticks with officer and lookout behind doors.
  - The note is written by `give_deck` whoever calls it, and a replay calls it where the play did. Something in the owner's game I have not built makes the difference.
  - If it remains on the owner's save, the loader now says it as one entry of the officer's notes, the log as replayed.
- (b) The seat's admission: **made equal.** `seats.admit` writes "The seat's door admitted: ..." in the director's log, and the replay's `admitted_again` did not; it now does. Truth 7-905 e fails on 1613ebde ("parted at tick 0").
- (c) "Fell asleep where he stood.": **made equal on the acts road, in both directions** (the extra sleep, and, after the reader's findings, the sleep missed after a wake and the station's state drifting from the play's between his acts; section 0.4). Truth 7-905 f holds the sleeps, the log, and the station's state and notices at the end equal to the play's.
  - In play a station falls asleep only while no turn of his is open (`Harness.fall_asleep`). A station driven by his acts has none, and fell asleep where the play's did not.
  - He now falls asleep only at a tick where the save's journal says he did (`slept_in_play`, read by the replay). This works for every save, the owner's included, since it reads the journal the save has always held.
  - Truth 7-905 f shortens the fatigue table's hours four hundredfold in the test alone. The play's officer falls asleep at 540 and 1320; on 1613ebde the replay's falls asleep at 1260, and the loader said "parted".
- (d) A visitor's notes: **made equal**, traced.
  - A note's act carries the journal's own name (the station of the person's first seating, "officer of the watch") and the id of the hull he is in.
  - The replay wrote it in `journal_of(that hull, that name)`, the journal of whoever holds a station of that name aboard her, or a new one.
  - It now goes to the journal of the harness aboard whose journal has that name, where no harness sits at a station of that name. A harness at such a station keeps the road as before. Where two harnesses aboard one hull both have journals of that name, the one written to cannot be told from the act; I have not met it.
  - Truth 7-905 g (the cutter's officer aboard the struck Renard as her prize master, replayed by his acts) fails on 1613ebde.

**Shape 4, a swap that changes nothing.** The replay's note of a reply given late is a sign within a span where the log parts, never a parting of itself. Truth 7-905 d (two replies of the officer's swapped, ticks 420 and 483; the log and the state the play's) fails on 1613ebde ("parted at tick 420").

**The true parting the loader does not name, the "say" refused** (the save of late November).
- The save does not hold enough to see it. An input's entry keeps the order and its tick, not whether the play took it.
- A save from before this package keeps no mark of its log. Its replay's refusal is in the replay's log alone, with nothing of the play's to set it against.
- On a save of this build a refusal that changes the log is caught by the marks and said with its span; it is not named as a refusal.
- **For the lead to carry.**

**Item 5.** Another build's save, replayed by its acts, is told that its log may differ only where this build's rules differ. The sentence "which give the log as it was played" is now said only for this build's own save (truth 7-903).

**Item 6.** The line is now "Its stations were replayed as they played, each order and word at its moment, since ...: the log may differ from the one that was watched only where this build's rules differ."
- The list of transcripts is gone from it.
- The clause after "since" reads for a load to a tick: "the game is loaded to tick N, short of its end, where its checkpoint does not reach".
- The one existing pin it moved is in `docs/dev/TuningNotes.md`, old beside new.

**Item 7.** `TAKEN_UP_WORDS` is now: "A station taken up from here begins again from its brief and its journal, not from its conversation as it was played; its deck and the captain's leave stand as at the save." It is said once on a load by the acts (the console's and the REPL's replays add it only where the rule's words have not).

**Item 8.** A station is named by its ship: in the notes' words ("the captain's aboard the Renard"), in the parting's sign, and in the transcripts of a refused or replayed-anyway save ("the Renard's lookout's transcript"), where the scenario names the ship. A hull made in play with no ship in the scenario (a "ship-15") keeps its id in that one line of a refused save: the save holds no name for her before the replay makes her.

**Item 9.**
- The prize-master save: section 6. The loader now says where the Renard's log parts (tick 0), not a journal's tick.
- The system sentence of my report and message was in error: a save that names no system is told nothing of it, as the code did and as truth 7-905 holds. Struck in section 4 and set right in 0.1.

**Item 10.** After a `follow`, a load says "The log shown is the Renard's, the ship followed at the save's end" or "at tick N", and says nothing where the ship followed is the game's first (truth 7-905 b).

**Item 11.** `load_file` turns a decoder's error into "PATH cannot be read as a saved game: the file is cut short or spoilt (it breaks at line N). Nothing was loaded; an earlier save of the game loads as it was written." A file that holds no game gets a line of its own. Both are a `ValueError` as before, so every door that catches one is unchanged. Truth 7-904 b holds it at the loader and at `--load`, a whole save loading after it.

**The trunk.** Brought up to 39be160c (package 90's anchor words), the conflict in `docs/dev/TuningNotes.md` kept whole on both sides; both tiers whole on that merge (section 8). The trunk has since moved to 70dd81c0 with packages 135 and 147 (chart and view code, no file of this package's). It merges cleanly; merging it means both tiers again on a new hash, about nine hours on this machine. **For the lead to rule:** gate this hash as it stands, or have it brought up to the trunk and run again.

## 11. The third pass: the lead's list of 12 December, item by item

The list (01:50 UTC, 12 December 2026) passed the rule of section 10 on the owner's saves loaded whole (no false "parted", each log the trunk's, no load more than 3% slower) and sent the hash back for one thing, a load to a tick, with the words served and four small items. Each is answered here. The truths of this pass are 7-905 a, h, i and j, and 7-905 rewritten; each fails on 37550674 (section 11.6).

### 11.1 A1: a load to a tick checks its log on past the tick

**The fault.** `log_parting` at a load to a tick checked only the marks before the tick, and the log from the last of them to the tick was compared with nothing, and nothing said of it. The marks stand ten lines apart, so in a quiet game that stretch can be hours. The code reader's plant (`two_doors("a")`, the officer's reply of tick 20 moved to 22, loaded to ticks 25 and 34) and the running reader's (the first action, an order of tick 1500 changed, loaded to 1600 and 2100) both went unsaid.

**What was built: the full check, by a copy of the replay at the tick run on.** The lead's rule, and not the fallback:
- `replay(..., check_to=...)`: the replay runs to the tick asked; then a copy of it as it stands (its World with every station's playback, the hulls still to be seated, the replay's hand, its counts of inputs and acts given) is run on to the tick the check needs. The world handed over is the one replayed to the tick, untouched; the copy is read for its logs and let go. The copy is the checkpoint's own pickling with each station's model kept (`_CopyPickler`), read back in the same process and rebound as a checkpoint is, marked `dry_run`; the two things the replay kept by an entry's identity (`Placing.loose`, `Playback.door_seq`) are kept by the entry itself across the copy.
- How far: for each block of the save (its top, each hull's block, each hull log), its first mark at or past the tick, or the save's end where it has none there (then its log at the end is checked too); the copy runs to the tick after the latest of these, so that every line of that tick is made (`check_to`). Each block is checked to its own mark.
- **Marks by the clock** (`log_ticks`, new in the save): every ten minutes of the clock before the save's end, `[tick, the count of the lines of that tick and before, the digest of them]`, beside the marks of every tenth line. So a load to a tick is never checked on more than ten minutes of the game past it, in the quietest game; the check reads the replay's count of lines to that tick as well as their digest.
- A parting found is said as on a whole load, between which two ticks; where the tick handed over lies inside that span, one sentence more: "The game is handed over at Morning watch (04:00), tick 34, within that span." The game is handed over at the tick asked, in that tick's state.
- Where the copy cannot be made or run on (none was found, but the code says what then): the loader says, for each log whose check stopped short of the tick, how far it was checked and that from there to the tick it is as replayed and not checked (11.2, B3), the log shown first. So no load to a tick is silent about a stretch it did not check.
- A save of this build too short for any mark (fewer than ten lines, under ten minutes) is checked at its end, whole or to a tick, and is not told it was made before the marks (truth 7-905 k; the reader's finding).

**Is the copy the replay?** A copy run on from a tick must give the log a straight replay to the same tick gives, or the check would say a false parting. Measured on 45 loads (the scenes of 7-902 a and b, 7-902 c, 7-905 b, the gate's two hours and the strike's hour and forty minutes, by the transcript and by the acts, at four ticks each, from just past the start to just before the end): every copy's logs, on every hull, the straight replay's line for line, and every world handed over the straight replay's to its tick. The script is in the scratch directory (`faith.py`); the truths below hold it for the scenes they load.

**What it costs** (`cost.py`: each load to a tick timed with the check and without it, the median of three, in one process on the build machine):

Each load to a tick was timed ten times, five with the check and five without (`check_to` None), turn about, and the medians compared. The runs were on Python 3.11.18, on the build machine with nothing else running. "Runs on to" is the tick the copy is run to, one past the mark it checks.

| Save | Load to tick | Runs on to | Without the check | With it | More |
|---|---|---|---|---|---|
| the gate's two hours (7,200 ticks, three stations on two hulls, 1,003 lines) | 1087 | 1201 | 3.53 s | 3.99 s | 13.1% |
| | 2527 | 2607 | 6.92 s | 7.07 s | 2.2% |
| | 3967 | 4081 | 10.51 s | 11.02 s | 4.8% |
| | 5407 | 5646 | 13.36 s | 13.72 s | 2.7% |
| | 6847 | 7084 | 16.91 s | 17.81 s | 5.3% |
| the frigate's quiet watch, four hours (14,400 ticks, one station, 327 lines) | 2167 | 2401 | 2.82 s | 3.23 s | 14.3% |
| | 5047 | 5401 | 6.18 s | 6.74 s | 9.1% |
| | 7927 | 8301 | 10.10 s | 11.23 s | 11.3% |
| | 10807 | 11201 | 14.84 s | 15.82 s | 6.6% |
| | 13687 | 13801 | 16.96 s | 17.36 s | 2.3% |

The copy itself costs under a tenth of a second (0.04 s to 0.09 s on the gate's save at tick 2527, measured alone). The rest is the run on, at most ten minutes of the game past the tick. So the cost is that run on's share of the load, about (ticks run on) / (tick loaded to): it is largest for a load to an early tick, and falls as the tick grows. A separate timing of the replay alone, three of each, put the check at 0.8% at tick 5047 of the gate and within the noise at 2527.

**The lead's ruling** (05:28 UTC, 12 December 2026), on the figures below as I gave them: keep the full check. The tenth was a guard against a load made noticeably slower, and at most 1.13 s on any load is nothing against a parting found. The copy and its run on to the first mark at or past the tick stand as built; the marks by the clock stand at every ten minutes (not five); the fallback stays the road taken only where the copy cannot be made.

**What decided it, and what was put to the lead.** I built the full check, as the rule asks first. By the measure, though, it costs more than a tenth at some loads of these games: 13.1% and 14.3% at a load in a game's first forty minutes, 11.3% at tick 7927 of the quiet four hours. It never cost more than about a second (1.13 s at most, at 7927). How much it costs depends on how far past the tick the next mark lies, up to ten minutes of the game, set against the replay to the tick. So it falls with the tick, but not evenly. The owner's long games (55,154 and 39,560 ticks, loaded whole in 254 s and 508 s) take minutes to load, and a run on of ten minutes of the game is a small part of any load deep in them. The rule names the fallback "if, and only if, it costs more than a tenth of the load's time on a long game". These figures cross that line at early loads, so I name it to the lead rather than rule on it. Two ways are ready:
- **keep the full check as built** (my proposal), or halve its cost at early loads with marks by the clock every five minutes (`LOG_TICK_EVERY = 300`; the save's clock marks double, about 0.25% more);
- **or the fallback**, already built and tested as the path taken when the copy cannot be made (truth 7-905 a): it is `check_to` returning None for every load. The loader then says how far each log was checked and that from there to the tick it is as replayed and not checked.

### 11.2 B: the words served, old beside new

Each sentence the loader serves that this pass changes, as served on 37550674 and as served now (the examples are the truths' and the lead's list's):

| Item | Served on 37550674 | Served now |
|---|---|---|
| B1, a ship a whole replay has not made | "The business-20, at sea in the game as it was played at its end, is not in its replay: the game is not the one played." | "A sail, at sea in the game as it was played at its end, is not in its replay: the game is not the one played." Named as the log names a ship: "The Renard, ..." by her name (the scenario's, or her vessel's in the replay); where she has none, what she is ("A brig, ..."); else "A sail". Never her id. |
| B1, the same rule wherever a ship is named | "the ship-15/lookout's transcript (3 replies)" for a hull of no scenario ship, in a refused save's words; "The log shown is the X's" | "the lookout's transcript aboard another ship (3 replies)"; "The log shown is a brig's, ..." where she has no name; a named ship as before ("the Renard's") |
| B2, a load to a tick | "...since the game is loaded to tick 400, short of its end, where its checkpoint does not reach: the log may differ ..."; "Replayed from its journal: the game is loaded to tick 400, short of its end, where its checkpoint does not reach." | "...since the game is loaded to tick 400, short of its end: the log may differ ..."; "Replayed from its journal: the game is loaded to tick 400, short of its end." |
| B3, the log as far as it was checked | "...They are a station's notes alone: the Renard's log is the play's to its line 20, of Forenoon watch (10:11), tick 660, as far as the save's marks of it reach, and as replayed after it." | A load to a tick is now checked on past it (A1), so its notes say "...; the log is not touched by it, and is the play's." Where the run on cannot be made, a sentence of its own, naming the log the player is shown: "The Amazon's log was checked against the game as it was played to Morning watch (04:00), tick 20; from there to Morning watch (04:00), tick 34, where it is handed over, it is as replayed and not checked." (one such sentence for each log whose check stopped short, the log shown first) and the notes "...; the log is not touched by it, and is the play's as far as it was checked." No line number anywhere. |
| B3, whose log parts | "From there the log is another game's ..." (the game's first ship's log unnamed) | "From there the Amazon's log is another game's from the same beginning." (every log named by her ship) |
| B4, the first sign | "Its replay parted from the game as it was played between ..., tick 1440, and ..., tick 2160; the first sign of it, at tick 1806: the captain's (of the Renard) reply came with no turn of the station's open to take it. From there ..." | "Its replay parted from the game as it was played between ..., tick 1440, and ..., tick 2160. From there the Renard's log is another game's from the same beginning." then, after it: "In that span the loader first noticed, at Forenoon watch ..., tick 1806, that the Renard's captain's reply came with no turn of the station's open to take it; the parting may have begun before it." |
| B5 and its addendum, a station's notes | One sentence of up to some ninety words: "A station's notes are not all as written in play: the officer of the watch's aboard the Indefatigable from Afternoon watch (12:52), tick 28359 (216 of its 453 entries); the officer of the watch, of the lynx, aboard the indefatigable's aboard the Indefatigable from ... (78 of its 291 entries); the officer of the watch's aboard the Robin from Morning watch (05:05), tick 300 (155 of its 178 entries), and 1 more. They are a station's notes alone: the log is as replayed, the save holding none of the play's to check it by." | First, shortly, that they differ and that the log is not touched by it: "Some stations' notes differ from the play's; the log is not touched by it, and is the play's." (or "is as replayed", "is the play's as far as it was checked", "was the play's until ..., tick N" before a parting). Then one short line a station, the earliest first, four at most: "The Amazon's officer of the watch: from Morning watch (04:00), tick 55; 1 entry differs, of 34 written in play." A visitor, whose journal is kept under his station's key, named as the game names him, each ship once with her capital: "The officer of the watch of the Lynx, aboard the Amazon: from ..., tick 55; 2 entries differ, of 9 written in play." (a journal the play kept none of: "34 entries differ, none written in play") The rest counted: "And 1 more station, the earliest from Morning watch (04:01), tick 63." The counts are the entries missing, added or changed, the two journals matched in order (`difflib`): one entry missing reads "1 entry differs, of 178 written in play", where it was counted place by place ("155 of its 178 entries"). The count is set beside what the play wrote, and not as a part of it, since the replay's journal may hold more entries than the play's. |
| B6, a save with no marks | said only beside a station's notes: "...: the log is as replayed, the save holding none of the play's to check it by." | Every load of such a save, once, whole or to a tick, with or without notes: "This save was made before its log was marked along its length, so its replay cannot be checked against the game as it was played." Its notes then say "...; the log is not touched by it, and is as replayed." (A save of this package's first build, which holds its log at the end only, loaded whole, is checked at its end and not told this.) |
| A1, new | (nothing) | Where the tick handed over lies inside the span of a parting: "... From there the Amazon's log is another game's from the same beginning. The game is handed over at Morning watch (04:00), tick 34, within that span." |

The owner's saves, made before this package, are all told B6's sentence at every load from now.

### 11.3 C1 to C4

- **C1, a followed ship with no station aboard: her log is now checked.** The save keeps, for each hull the World holds that has no block (no station seated on her, no journal), her log's checks alone: `hull_logs`, each `{"id", "log_end", "log_marks", "log_ticks"}`. It is a field of its own and not a block, since a block with no station is read by the replay by the transcript as a hull to restore. A load reads each against the hull of its id, and says a ship of them that a whole replay has not made as it says a block's. Truth 7-905 j: the squadron, the drivers following the Nimble with no station aboard her; her log's mark changed in the save is said as a parting "From there the Nimble's log is another game's".
- **C2, the code reader's two plants, each now caught:**
  - blocks read against the hulls by their places and not their ids: truth 7-905 j, where the World makes the Medusa, the Nimble and the Sparrow and the save holds a block for the Sparrow alone; the plant reads the Sparrow's block against the Nimble and the clean save is told it parted.
  - the words of a save without marks said for one that holds them: truths 7-905, 7-905 a and 7-905 i, which pin each load's words whole.
  Both plants, and a third (the check past the tick switched off), were made in a copy of the tree and the truths run there: each plant fails at least one truth (11.6).
- **C3, the three long tests:**
  - truth 7-905 (208 s in the cloud): cut in three on a shorter scene (300 ticks of the frigate where it sailed 1,200), the same cases proved, the words measured again on it: 7-905 (whole loads: where it parts, the system), 7-905 i (a station's notes, what the replay noted, a journal under another name, a ship not made), 7-905 a (a load to a tick, the fallback, a save with no marks). On the build machine, under four workers: 16 s, 13 s and 9 s. The stood-by scene of case (vi) starts at five to noon where it started at twenty to (500 ticks where it sailed 1,500), noon ending the stand-by as before.
  - truth 7-902 (50 s): 400 ticks of the two doors where it sailed 1,200; the order of a tick's replies is read at tick 5 as before, and the whole log compared. 5 s and 7 s.
  - truth 7-907 (87 s): placed in the slow tier, in `SLOW_TESTS` in `tests/conftest.py`, as package 128 left the placing (its hour of each of three scenarios is the point of it). The timing table holds no row for any test of this package, and none was added; the dealing is not touched.
- **C4, what the marks hash.** The digest is of each event's whole record (its data too), not of the line the player reads. So a replay can be dated as parted by the marks before any line the player sees differs, and a long day's last figures that differ from one system to another (carried faults 74 and 77) part it by them too: the loader says that as a parting, with the system the save was made on where it is another, so it is no false alarm but it is not a difference the player can see either. No change asked or made. Written in `world.log_checks`'s docstring as well.

### 11.4 D, carried

Carried fault 109 (the station's brief says "whatever station he holds" of the player) is the trunk's text. No fixture was regenerated in this pass, and none was mended by hand.

### 11.5 What the save holds that it did not (beside 0.3)

- `"log_ticks"` at the save's top, on each hull's block and in each hull log (11.1).
- `"hull_logs"` at the save's top, only where a hull has no block (C1).
- No mark at the save's end tick itself by the clock: the log at the end is checked there.
- What it costs: the clock marks are 722 bytes in the gate's save of 316,638 (0.23%) and 760 in the quiet four hours' 268,543 (0.28%); each is `[tick, lines, sixteen figures]`, about 30 bytes, one every ten minutes of the game, on the top and on each hull's block and hull log. A hull log is a hull's three fields and her id, about the size of the hull's marks; neither scene measured has one.

### 11.6 The truths of this pass, and the plants

| Truth | What it holds | On 37550674 |
|---|---|---|
| 7-905 h | the frigate's quiet watch (the reader's plant (b) in shape: an order of the save's changed at tick 1500, between two marks 400 ticks apart); loads to 1600 (before the next mark), 1750 (at it) and 1900 (past it) each say the parting, the replay's own log shown to part at 1500; the save unchanged says nothing at each | fails: the load to 1600 says nothing |
| 7-905 a | the code reader's plant (a) loaded to 34 and 40: the parting said, with the tick handed over within its span at 34; the fallback's words; a save with no marks told so once, whole and to a tick | fails |
| 7-905 | where a whole load parts, its log named, what the loader first noticed after it; the system | fails (the words) |
| 7-905 i | a station's notes said at a glance and counted by alignment (one entry changed or missing is one); a visitor's notes named as the game names him, five stations read as four lines and a count (the addendum); what the replay noted is no parting; a ship not made named as the log names a ship ("A sail"), never by an id | fails (the count, the words, the name) |
| 7-905 j | the squadron, a followed ship with no station: her log kept and checked; every block read against her own hull | fails: the save keeps no `hull_logs` |

| Plant (made in a copy of the tree) | Caught by |
|---|---|
| hull blocks read against the World's other hulls by their places | 7-905 j |
| "This save was made before its log was marked..." said for every save | 7-905, 7-905 a, 7-905 i |
| a load to a tick not checked on past it (`check_to` None) | 7-905 a, 7-905 h |

Truths 7-900 (its last mark now the later of the two kinds) and 7-907's trunk save (now told it holds no marks) were brought to the words; neither is a pin of the trunk's.

### 11.7 The reader of this pass

A reader apart from me, read-only, read this pass's code (37550674 to 8096923d) and ran its own scenes and plants.
- **What held:** it compared the copy against a straight replay at 22 to 27 ticks of each of six scenes by the transcript (0, 1, every early mark and the ticks either side, the end), the gate's two hours at six ticks, and two scenes by the acts. Every copy's logs were the straight replay's, and every world handed over was the straight replay's, state and logs, with nothing of a parting said. The copy shares nothing with the world handed over that it changes. The marks by the clock are counted alike at the save and at the load. Its plant, the one tick more of `check_to` left out, failed truths 7-905 a and h.
- **Mended from its findings:** a save of this build too short for a mark was told it was made before the marks and was not checked (truth 7-905 k); where the copy cannot run on, only one log's unchecked stretch was said (each is now); a notes count could read "34 of 2 entries" (now set beside what the play wrote); a hull whose log was empty at the save had no hull log (now kept); the copy's keeping of each door act's number was tested by nothing (now read in 7-905 a).
- **Left as it is, said here:** a refused load to a tick says "Its checkpoint was not used: the game is loaded to tick N, short of its end." On that path, and only there, the sentence is about the checkpoint, and says why it was not read.

### 11.8 The tiers of this pass

Run on e5960509 (this pass with the trunk at b5c3095c merged), Python 3.11.18, as the lead's E asks: the fast tier whole, and the slow tests of the files touched; the cloud's slow tier whole is the lead's, at the gate. The hash named adds to e5960509 this section and the trunk merged again at 3e77969e, which brings documents under `docs/dev/` and no code, test or data.

| Run | Passed | xfailed | Failed | Time |
|---|---|---|---|---|
| fast 0/2 | 5057 | 0 | 0 | 4835 s |
| fast 1/2 | 5594 | 1 | 1 (truth 7-284, a known flaky test) | 4832 s |
| **fast, whole** | **10651** | **1** | **1** | |
| slow, `tests/test_replies_placed.py` (`--slow -m "slow and not pace"`) | 6 | 0 | 0 | 67 s |
| slow, the suites of the replay by the acts (`test_replay`, `test_between_hulls`, `test_director`, `test_door_follows`, `test_agents`, `test_agent_api`, `test_aboard_another`, `test_prize_scenarios`, `test_far_hail`, `test_knowledge`) | 51 | 0 | 0 | 175 s |

- **Truth 7-284** failed in fast shard 1 on its timing: `assert now < 1.25 * then`, with now 0.0155 s and then 0.0088 s, under a loaded shard. It is on the brief's list of known flaky tests. Run alone five times, it passed five times (1.12 s to 1.19 s). It is not mended.
- Lint (`ruff check .`, `ruff format --check .`) is clean.
- No pin of the trunk's moved in this pass. The words of this package's own truths moved as section 11.2 lists. Truth 7-907 was placed in the slow tier (C3).

### 11.9 After the gate's staging: truth 7-900 and another package's lines

On the lead's scratch tree holding the trunk, package 136 and this hash, truth 7-900's last assertion failed: with the Renard's log end set wrong, the loader said her replay parted "at Afternoon watch, 8 bells (12:00), tick 7200" where the test wanted "between" her last mark and the end. With package 136's lookout lines in her log, her last mark falls on the game's last tick, so there is no span to name, and "at" is true. The assertion now holds what it means and not one of the two wordings: one sentence, that the replay parted, in the Renard's log, at the game's end. Each wording is pinned once on a state made for it in truth 7-905: "between" on a save whose last mark falls before its end (tick 295 of 300), and "at" on a save given a mark by the clock at its last tick that agrees with the play's whole log.

I looked over the other tests of this package for the same dependence. The ticks of marks, the counts of lines and the journals' ticks pinned in truths 7-905, 7-905 i and 7-905 h are taken from the frigate's scenes (`two_doors`, `quiet_watch`), where she sails alone and no other ship's lines fall. The tests on the first action (7-900, 7-901, 7-905 b, f and g, 7-906) compare the replay with the play, or read their ticks from the save, except 7-905 f, which pins the ticks the stations fall asleep at; those follow the needs' rule and not where lines fall. All of them passed on the lead's tree with package 136 in.

### 11.10 The lead's readers at the gate (07:16 UTC, 12 December), item by item

The trunk is merged at 21cb4e84 (package 136 at a0a79b6c and the heights' step 1b with it), without a conflict. Every item is answered in one commit beside the one of 11.9 (truth 7-900, B9).

- **A, a ship the replay holds but never makes a hull of.** On the owner's cruise the loader said "The Enterprise, at sea in the game as it was played at its end, is not in its replay"; the replay holds her, a vessel at sea, and never makes her a hull of her own as the play did. Said now: "The Enterprise came close aboard as a ship of her own, crewed, in the game as it was played, and does not in its replay: the game is not the one played." She is named by the name her block in the save keeps (each hull block and hull log of a save now keeps her ship's `name`), else the scenario's, else the replay's vessel of her id, else "A sail". Truth 7-905 m (the first action, the Renard a vessel with no hull, a block of hers added to the save with a name and without) fails on 8f117a86.
- **B1, a parting whose span holds the tick handed over.** "From there ... is another game's" was said against a game handed over that was the play's line for line. Where the tick lies inside the span: "Its replay parted from the game as it was played between ..., tick 20, and ..., tick 35, in the Amazon's log. The game is handed over at ..., tick 34, within that span: the parting may lie before that moment or after it." Truth 7-905 a.
- **B2, what the loader noticed, in plain words.** "its door's act (stand_down) came with no turn of the station's open to take it" is now "its standing down by its door came where it could not be made"; a reply that found nothing asked, "its answer came when nothing was asked of the station"; one never given, "its answer was never given" (an act, "... was never made"); "its reply, taken at it in play, was given at tick N" is now "its answer of that moment in play came only at tick N".
- **B3, a refused load to a tick.** It no longer says "Its checkpoint was not used", nor advises the checkpoint, nor names "package 42": "It holds the officer of the watch's transcript (...), and a replay under this build's rules would not be the game that was played: its stations' orders are not in its journal, and their recorded replies would be given wherever this build asks for them." and "Load it under the build that wrote it; to replay it all the same, say --replay-anyway." A refused whole load keeps its words.
- **B4, another build's save replayed.** What is known said once, the builds' marks last: "It was written by another build, and is replayed from its orders under this one's rules, its stations as they played, each order and word at its moment (written by m7, rules be70ab6ac5279da5; this is m7, rules ...)." No word bounds where its log may differ; a save with no marks is told by B6's sentence that it cannot be checked. "Its checkpoint was not used: ..." follows only where a checkpoint lay beside it and could not be read or was not its. Two pins of `tests/test_replay.py` moved, declared old beside new in `docs/dev/TuningNotes.md`.
- **B5, one journal named twice.** A person's journal kept under two stations' names (his own at home and the one he holds aboard the ship he visits) is said once, under his own station's name. Truth 7-905 g (slow): the prize master's journal changed in the save under both names, one line said; it fails on 8f117a86.
- **B6.** "(it breaks at line N of the file)".
- **B7, the clock marks pinned in the fast tier.** Truth 7-905 l: a save of some minutes holds its marks by the clock at 600 and 1200, their counts read from the log itself.
- **B8, the long truths to the slow tier**, in `SLOW_TESTS` as package 128 left it (the dealing and the timing table not touched), by the lead's reader's clock: 7-905 h (24.9 s), 7-905 j (20.8 s), 7-906 (20.5 s), 7-905 (18.6 s), 7-905 i (16.8 s), 7-905 b (15.4 s), 7-905 a (9.2 s), 7-905 e (6.9 s), 7-902 (5.3 s to 6.4 s a case). In the fast tier, truth 7-905 l (4.9 s here) holds in short what a fast run must catch: the run on past a tick (a parting found past it), the world handed over untouched by the copy (its log and state a straight replay's to the tick), the sentence of a save with no marks (once, and never for a marked one), and the clock marks. Truths 7-905 k and 7-905 m stay fast.
- **B9**: 11.9.
- **C**: the Cartagena save's line at tick 2334 is the trunk's, not mine.
- **My reader of this round** (apart from me, read-only) passed both moved pins: neither holds less than before beyond the words asked away. The words had carried why the save was replayed ("since there is no checkpoint beside the save"), so the first now asserts `report.checkpoint` as well, and truth 7-903 pins the builds' marks whole again. Mended from its findings, each pinned:
  - one person's journal is known by the journal itself and not by what it holds; two stations seated under one name and given one order were said as one (truth 7-905 i);
  - the tick handed over at the span's end was told the parting "may lie" after it, where the game handed over had parted (truth 7-905 a, at 35);
  - a load to the tick of a mark of the lines was checked no further than that mark, which more lines of its tick may follow, and said nothing of a parting in them (from before this round; now checked on to the next mark, and said with the span holding the tick: truth 7-905 a, at 20);
  - mends no test held: the ship's name the save writes (7-905 j), "of the file" (7-904 b), a refused load to a tick (truth 7-905 n), and what the replay notes in plain words (7-905 i);
  - the answer given late now gives the watch's time with its tick.

### 11.11 Carried fault 123, ruled into this package (the lead, 17 December 2026, 19:34 UTC)

**The fault.** A ship's store of shot plugs (`ShotPlugs`, `freesail/evolutions/repair_scripts.py`), opened in her `extra` the first time a hole is plugged or the order is weighed, was not among the names a checkpoint may hold. From the first hole plugged, no checkpoint of that game could be read back, and no dry run had a copy of the world to try on.

**The mend.**
- **The name**, added on purpose by its own tool (`python tools/checkpoint_names.py --write --jobs 4`; 407 s here). The diff of `freesail/core/checkpoint_names.py` is one line, `("freesail.evolutions.repair_scripts", "ShotPlugs")`: 335 names before, 336 after. The loader is as strict as before, and nothing is admitted by its module.
- **The census** now holds a ship that has plugged a shot hole (`plugs_world`): a frigate holed below her wale as a round shot holes her, and "plug the shot holes" given, twenty minutes.
- **Truth 7-606** moves with it. Old: its census cases were the kept saves, each scenario at ten minutes, a fight, a port, the far world, the wardroom, a practice and a boat away, and the list had 335 names. New: the same, and "a shot hole plugged", with 336 names.
- **Truths, each failing on the trunk** (refused, "the checkpoint names freesail.evolutions.repair_scripts.ShotPlugs, which a checkpoint may not hold"; the copy None):
  - 7-908 b: a plugged frigate's checkpoint is written and read back, her plug count the same; the World's and each hull's log digests are the same, and stay the same over ten minutes sailed on;
  - 7-908 c: the same world copied by `trial_copy` for a dry run, which sails on to the same digest;
  - 7-908 d: an autosave taken in another hull's context, as the reviewer's two refused autosaves were. The first action, the cutter holed and her carpenter at it, the drivers following the Renard; read back with every hull's digest the same, and the same after five minutes sailed on.

**A checkpoint written before the mend.** It loads after it. Writing never refused the store; only reading did, by its name, and the name is now admitted. Until a game is loaded under the mend, a player holding such a checkpoint is told in plain words that it could not be read, why, and that the game is replayed from its save (the loader's road for an unreadable checkpoint, as before: "Replayed from its journal: the checkpoint beside it could not be read (CheckpointRefused: the checkpoint names ..., which a checkpoint may not hold)").

**Other objects play puts in a ship's or a world's `extra`.** I read every value the code stores in an `extra` (by its syntax tree, 120 places) and took the class of each that is an object:
- 19 are admitted already: Battery, Booms, Cordage, Damage, HealthState, HullState, Magazine, Morale, Musketry, Oars, PlayerSeat, Practice, Prisoners, Quarters, Routine, Runner, SailRoom, StrainState, WaterState. The signals' Locker, the orders' NounTable and the crew are admitted under their own modules.
- One (`ground_tackle._Reading`) is put in and taken out within one call, and no checkpoint holds it.
- **One more is missing, and is not admitted here: `freesail.combat.boarding.Fight`**, the fight on deck, one object in both ships' `extra`. It is kept there when the fight is over, so from the first boarding no checkpoint of that game is read either. Shown: a frigate laid aboard a French frigate, grappled, boarders away, ten minutes (as `tests/test_fight.py` lays one). Its checkpoint is refused by the name, and `trial_copy` gives nothing. Admitted, the name is not enough: the checkpoint is then read, but rebinding the World (`replay._rebind`) fails on the boarded ship's hull (`AttributeError: played_under`, from `Hull.__getattr__`), where the same two ships laid alongside with no boarding read back whole. That is larger than a name, a census entry and a test, so I stopped there, as the ruling asks. The lead has the reproduction; nothing of it is in this commit.

### 11.12 The tiers on the commit named (18 December 2026)

The commit named is the one that adds this section to d96d47da, and it changes nothing else. d96d47da is 70a6f960 (carried fault 123, section 11.11) with the trunk at 5cec621a merged in. The merge had two conflicts, both additions side by side, and both sides were kept whole: `docs/dev/TuningNotes.md` (this package's section and the trunk's) and `tests/conftest.py` (this package's slow tests and package 147's). Every run below used Python 3.11.18. Lint (`ruff check .`, `ruff format --check .`) is clean on d96d47da.

**On d96d47da, both tiers whole.**

| Run | Passed | xfailed | Failed | Time |
|---|---|---|---|---|
| fast 0/4 | 3327 | 0 | 0 | 3391 s |
| fast 1/4 | 2558 | 1 | 0 | 3327 s |
| fast 2/4 | 2543 | 0 | 0 | 3212 s |
| fast 3/4 | 2360 | 0 | 0 | 3270 s |
| **fast, whole** | **10788** | **1** | **0** | |
| slow 0/8 | 1375 | 2 | 0 | 4164 s |
| slow 1/8 | 1492 | 4 | 0 | 4888 s |
| slow 2/8 | 2181 | 2 | 0 | 5437 s |
| slow 3/8 | 1298 | 0 | 1 (a known flaky test, below) | 6075 s |
| slow 4/8 | 1321 | 1 | 0 | 5452 s |
| slow 5/8, in two halves | 633 + 647 | 1 | 0 | 2225 s + 5259 s |
| slow 6/8 | 1497 | 0 | 0 | 6261 s |
| slow 7/8, in two halves | 645 + 636 | 0 | 0 | 2794 s + 2483 s |
| **slow, whole** | **11725** | **10** | **1** | |

- **Shards 5 and 7 of the slow tier.** Shard 5 was stopped at the container's two-hour limit for one run, at about 95%. I ran it again in two halves. The halves are its own 1281 tests, listed as `FREESAIL_SHARD=5/8` collects them and dealt in two by their measured seconds; together they are the shard, each test once, and they share no test with shard 7. Shard 7 was run the same way from the start.
- **The one failure** is "a continued stand-by shows since when" in `tests/test_mcp_server.py`, which is on the brief's list of known flaky tests. The call waited "a second" by the wall clock where the test pins "0 seconds", under two shards' load on four cores. Run alone five times on d96d47da, with a slow shard running beside it, it passed twice and failed three times, each failure the same. It passed in both tiers on 70a6f960. It is not mended.

**On 70a6f960 (the same code before the merge), both tiers whole:** fast 5018 + 5665 passed, 1 xfailed, none failed (7167 s, 7133 s). Slow, in eight shards: 11557 passed, 10 xfailed, none failed. Shards 4 and 5 were run again after the container restarted under them.

**The trunk since.** While these tiers ran, the trunk moved on to 6943e905 (18 December, 12:57 UTC), with code: the polacre, packages 134, 135, 147 and 128's fingerprint test. It touches `freesail/agents/harness.py`, `tests/test_replay.py`, `tests/test_known_truths.py` and `tests/conftest.py`, which this package touches too. A trial merge (`git merge-tree`) has no conflict. It is not merged here: a merge would need both tiers again, about nine hours on this container, and the trunk moved twice in the nine hours these took. The lead rules whether to gate this commit or to have the merge and the tiers again.

## 12. The follow-ups (the lead, 18 December 2026, 15:28 UTC: "A small hash of follow-ups")

Package 138 merged at 3a9231a9 (the trunk 971364a9). This hash is built from the trunk at 971364a9, on `claude/pkg-138`. Every run here is on Python 3.11.18.

### 12.1 The 7-606 list's move, in `docs/dev/TuningNotes.md`

It is declared old beside new, as the earlier moves of the list were: 335 names before, 336 after, `ShotPlugs` the one line; and the census cases before and after. The lead's code reader at the gate of 18 December is the second reading: the move is the census's new world and nothing else.

### 12.2 A fast pin for each mend only slow truths held

Each pin is a small made state or a game of a minute or less. The slow truths stay as they were. The times are this container's (four cores), one test at a time; the reader measured them about a second less.

| Mend | Held before by | Its fast pin now | Time here |
|---|---|---|---|
| B1: the words of a load to a tick inside the span where the log parted, and the span's two boundaries | 7-905 a (slow) | 7-905 o: the 60-tick two-doors game, its reply of tick 20 moved to 22; a load to tick 20, the span's first tick, is said to lie within the span, and one to 35, its end, to have parted | 3.8 s |
| B2: what the replay noticed, in plain words | 7-905 i (slow) | 7-905 q: a minute and a half, the lookout stood down by his door at 30 and seated again at 60; his standing down placed in the save where the replay never makes it. The sentence pinned whole | 1.5 s |
| B5: one journal said once, under his own station's name | 7-905 g (slow) | 7-905 p (made state): the Lynx's officer of the watch's journal kept under her own name and under the visitor's key aboard the Indefatigable, said once, under her own name whichever block the save writes first | 0.8 s (all of 7-905 p) |
| The logs of the hulls a save keeps no block for | 7-905 j (slow) | 7-905 p: `World._hull_logs` on a made World, a hull's log and an empty one, each with her name; each paired with her own hull by `_log_pairs` | as above |
| The blocks paired by id | 7-905 j (slow) | 7-905 p: the hulls made in another order than the save's blocks; `_hull_pairs` pairs each with the hull of its id | as above |

**Plants.** Each was put in by itself and taken out again. Each failed the named truth:
- B1 inside the span said to have parted: 7-905 o;
- the span's first tick said to have parted (`after < until`): 7-905 o;
- B1's boundary moved to the span's end: 7-905 o;
- B2's old words, and "in its replay": 7-905 q;
- the World's own station named with no ship: 7-905 q;
- one journal said twice (the dedupe taken out): 7-905 p;
- the visitor's journal not compared at home: 7-905 p;
- the visitor said first (the sort taken out): 7-905 p;
- the first of two ships of one name taken for his: 7-905 p;
- the blocks paired by place: 7-905 p;
- an empty hull log left out: 7-905 p;
- a hull log without her name: 7-905 p;
- a ship's made-up name said ("cutter 1"): 7-905 m.

My reader of this hash (below) found two plants no test caught, the span's first tick and the sort; both are held now.

### 12.3 What a player is told

| | Old | New |
|---|---|---|
| (i) A ship the save holds as a hull of her own that the replay never made one of | "The Enterprise came close aboard as a ship of her own, crewed, in the game as it was played, and does not in its replay: the game is not the one played." | Named by the save: "The save keeps a log of the Enterprise, crewed as a ship of her own in the game as it was played; its replay never crewed her: the game is not the one played." Named by the save nowhere: "The save keeps a log of a ship, crewed as a ship of her own in the game as it was played; its replay holds her as a cutter and never crewed her: ..." (what the replay holds her as: her name where she has one of her own, else what she is). Held by the replay nowhere: "The save keeps a log of a ship, ...; its replay never crewed her: ..." |
| (ii) A door's act the replay could not make | "... that the Amazon's lookout's standing down by its door came where it could not be made" | "... that the Amazon's lookout was stood down by its door in play at that moment, and in the replay could not be" |
| (ii) A door's act the replay never made | "... standing down by its door was never made" | "... was stood down by its door in play, and in the replay never was" |
| (ii) The World's own station | "the lookout" (no ship) | "the Amazon's lookout" |
| A ship made with no name, wherever the loader names one | "the cutter 1" (the program's label) | "a cutter" |

On (i): "came close aboard" said more than the save shows. A ship is crewed within four miles (`CREWED_NM`), and the save keeps only that she was crewed, by her log. Where the save names her nowhere, the replay's name for her is said to be the replay's.

(iii) **One journal, said once, compared under the name the replay holds it by.** The owner's save v3.1-1 said the Lynx's prize master's notes twice. It said them once under his key aboard the Indefatigable, "291 entries differ, of 291", and once as the Lynx's officer of the watch, "80 entries differ, of 291". It said her captain's "350 entries differ, of 350", though the replay held all 350 under the Lynx's own names. The replay has no journal under the visitor's key aboard the Indefatigable (or an empty one), so the two keys were two journals to the dedupe.

Now a visitor's key the replay keeps nothing under is compared with the journal the replay keeps under his station's name in his own ship (`_home_journal`). It is the same object as his own there, so it is said once, under his own station. His captain's, the replay's to the entry, is not said at all.

His ship is read from the key as the key is made (`movement.visitor_name`: her name, else her hull's id, lower-case, its spaces closed up). Where two of the replay's ships answer to it, neither is guessed at, and his notes are said under his key as before.

Where the replay never took him aboard, his notes are said to differ only as his own journal differs. In play it is the same journal under both names, and the visit itself is a parting of the log, which the log's checks say.

This is shown on the made state of 7-905 p, built to the reader's showing, not on the owner's file, which I have not had. With that file I would confirm the words it now gives.

At one tick, what the replay noticed comes before a station's notes that differ (both were at tick 30 in 7-905 q, and the notes came first by their letters).

### 12.4 The plugged-ship world's docstring

`tools/checkpoint_names.py`'s `plugs_world` said "twenty minutes". It runs 1505 ticks, 25 minutes and 5 seconds of ship's time (measured), and now says twenty-five minutes in all.

### 12.5 Pins moved: this package's own

- 7-905 i: the noted whys begin "it was stood down" or "it was seated again", where they began "its standing down" or "its seating again"; and the ship with no name, "The save keeps a log of a ship, crewed as a ship of her own in the game as it was played; its replay never crewed her: the game is not the one played.", where it was "A sail came close aboard ...".
- 7-905 m: the three namings of (i), each pinned whole, where it had two of the old sentence. It takes about 10 s, and was already over five seconds; it stays where it was, as the lead's note asks.

No pin of the trunk's moved.

### 12.6 The reader of this hash

A reader other than me read the working tree on 971364a9 and planted each mend's removal. Two musts:
- 7-905 m's third case took its expected name from the replay's vessel, the value the code reads. Any name passed, and the player was told "the cutter 1", the program's label. Now the sentence is pinned whole, and a ship made with no name is said as what she is.
- B1's first boundary was held by the slow 7-905 a alone. 7-905 o now loads to tick 20 in place of 34. The plant of the end, which 34 was for, is caught at 35.

Five shoulds:
- the sort that says a visitor under his own station had no test (held now);
- `_home_journal` took the first ship of the name, and never matched a hull's id or a key's closed spaces (mended and held);
- "in its replay" read as the station's (now "in the replay");
- the TuningNotes row named no tree by its hash, nor where the gate's reading is recorded (mended);
- the times wanted their machine (said above).

**What I mended after the reader:** the made-up name in `_ship_name` (`_placeholder`); `_home_journal`'s match; the door words; and 7-905 m, o and p. The reader has not read those mends. The plants above were run on them.

### 12.7 What ran on this hash (8b09c46f), and what was left out

Python 3.11.18, in a 3.11 environment of my own, the container's default being newer. Every station in these runs is the scripted fake's.

- Lint (`ruff check`, `ruff format --check`): clean.
- The tests this hash adds or changes, with the replay's own: `tests/test_replies_placed.py` and `tests/test_replay.py`, 59 passed (9 min 20 s).
- The slow tests of the replay's direct consumers, in two runs:
  - `tests/test_checkpoint.py`, `tests/test_console.py`, `tests/test_director.py`: 86 passed (9 min 31 s);
  - `tests/test_boat_towed.py`, `test_harbour.py`, `test_lee_ports.py`, `test_letters.py`, `test_mends_126.py`, `test_ports.py`, `test_weigh_signals_checkpoint.py`, and truths 85, 7-605 and 7-607 from `tests/test_known_truths.py`: 491 passed (1 h 20 min 51 s).
- Left out: the census, truth 7-606. This hash changes one docstring in `tools/checkpoint_names.py` and nothing it runs; 7-606's move to 336 is the trunk's, read on 3a9231a9 (§12.5 and TuningNotes). Left out also: both tiers whole, as the lead's gate asks.

**The push check.** The build, the three smoke tests and fast shards 0 and 2 passed. Shard 1 failed twice, the second time on a re-run of that job alone, on the same two tests of `tests/test_pictures.py`:
- `test_the_api_door_shows_the_model_the_chart_and_the_ships_view_and_the_stub_says_what_it_saw`: "the door did not get there in time". The door had played the fake's fifth reply and not yet its sixth (`stand_by`) when the test's 30 s wait ran out.
- `test_the_mcp_bridge_returns_the_chart_and_the_ships_view_as_images_that_are_not_blank`: the station was still held by the first test's model, which never stood down. It follows from the first.

This hash does not touch the door, the pictures or the bridge. Here the door test passed five times of five alone, and takes 9.6 s and 10.4 s on this hash against 10.5 s and 10.2 s on the trunk (30f89cf0), on the same machine. The test is not on the brief's list of known flaky tests, and I have not mended it: it is reported to the lead as a wall-clock wait that runs out on the check's machine.
