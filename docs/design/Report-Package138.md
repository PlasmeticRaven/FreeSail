# Package 138: a saved game with stations aboard replays to its own end (report)

The brief: `docs/dev/briefs/Brief-Package138.md`. The lead's word on the ground report (20:22 UTC, 10 December 2026): build as proposed, with six words, each answered below (section 4). New truths 7-900 to 7-909, in `tests/test_replies_placed.py`. Every station in every scene and test is the scripted fake's, behind a door that answers late (`RemoteModel`), its replies delivered by `Harness.deliver` between two ticks as the game's server delivers a door's; no real model was seated or asked. The owner's saves were not handed to the builder; what is said of them comes from the brief, the triage and the lead's own run on one of them.

Every run here is on Python 3.11.18 (a virtual environment made from `/usr/bin/python3.11`; the container's default is 3.13). "The trunk" is `claude/dreamy-darwin-d77nty` at 88b5477 unless said otherwise.

## 0. Declared first

### 0.1 What a player is served that differs

- **The loader's words** (all quoted as served in section 5):
  - a save from before this package with a station in it, replayed by its stations' acts, says so and says what a station taken up from it is given;
  - a save with neither its replies' places nor its stations' acts says from which tick its replay may part;
  - a replay that parted from the play says where (the ship's time and the tick, and whose reply or which check found it), and, where it parted, that the save was made on another system, or that the save does not say which.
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
- `"format"` stays 1 (truth 7-908 reads it).

What it costs: the gate's scene, 119 replies on three stations, is 436,232 bytes on the trunk and 445,999 at the hash (+9,767, 2.2%); about 80 bytes a reply. A game with no station gains about 230 bytes (`replies_placed`, `log_end`, `system`).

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
    - `parting_words`: the replay's own notes (a reply with no turn open at its place, a reply given later than its tick, an entry of the span never given); the stations' journals compared with the save's (`journal_parting`, on the keys the saved entry holds); the log's end, and each hull's, compared with `log_end`; and the system, only where it parted and the save names another.
  - Partings are noted only while a replay runs (`_replaying`). The checkpoint's pickler drops `replay_partings`, `_placing` and `_replaying`.
- **`freesail/api/readings.py`**: `_station_held`, as in 0.2.
- **`freesail/ui/console.py`, `freesail/agents/repl.py`**: their replay paths say the parting (`after_replay_words`).
- **`freesail/core/world.py`**: `replies_seq` and `replies_placed` (class defaults, so a checkpoint from before reads), the save's new keys, `log_end_of`, `system_stamp`.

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
| 7-905 | The loader says where a replay parted: a reply with no turn open (tick and station), a reply given late, a reply never given, a journal not the play's, the log's end not the save's; another system said only where it parted and only where the save names one; never refused. (7-900 adds a hull's log's end, the ship named.) | (new words) | C4 |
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

## 4. The lead's six words

1. **What a station is given after a load by its acts.**
   - It is given what a re-seating gives: `take_over` sends `resend_brief`, whose situation carries `journal_words` (the last handover or stand-down note whole, with whose it was and when, and the journal's size), the last lines of the log it would have heard, and the readings.
   - It is not given its conversation as played.
   - Truth 7-909 reads it from the turns the door's model is handed.
   - The grants and the deck stand as at the save: the acts' state sets them, and `take_up_after_replay` does not lapse them (truth 7-909 reads them against the play's). This corrects the word's premise; the rule is not changed. The loader's words say: "the deck, the stand-by and what the captain's word allowed it stand as they stood at the save."
2. **`log_end` told truly across machines.**
   - The save keeps `system` (`platform.system()` and Python's minor version).
   - Where a replay has parted and the system differs, the loader says "It was made on another system (Windows, Python 3.12; this is Linux, Python 3.11): a long day's last hours can sail otherwise on another system, which may be the reason."
   - A save that does not say which system it was made on is told so, only where it parted.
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

Each save was loaded at the console's prompt (`console.start_world` and `loaded_words`, as `--load` prints them) and through the harbour (`POST /api/harbour/start {"load": ...}` on the server's own app, the start's `lines`). The save files are the truths' scenes (`two_doors`, the trunk's fixture as this build's own, the fixture stripped of its acts, a new save with its `log_end` changed, `stood_by_reply_moved` with another `system`). A replay that parted on the same system, and one made on another, are both quoted; where it did not part the system is not said. The paths are the scratch directory's. `rules` is the build's fingerprint at ce806c7e.

**A new save (two stations, this build).**

At the prompt (`--load`):

> Loaded a-new-save.json: replayed to tick 1200, Morning watch (04:20); the log's digest is a383e1b020558692.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 51cc55a34384b08a).  

In the harbour (the start's `lines`, as the page shows them):

> The book of standing orders is empty. Begin with none, give your own, or load the starter book: read the standing orders from data/standing_orders/starter.orders (the primer's chapter 11, 'The starting book', gives each routine with its reason).  
> Loaded /tmp/tmpa2hdfe2z/h-a-new-save.json/saves/a-new-save.json: replayed to tick 1200, Morning watch (04:20); the log's digest is a383e1b020558692.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 51cc55a34384b08a).  

**A save from before, replayed by its stations' acts (the trunk's, as this build's own).**

At the prompt (`--load`):

> Loaded a-save-from-before-replayed-by-its-stati.json: replayed to tick 1800, Morning watch, 1 bell (04:30); the log's digest is 54b0d06aad11680b.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 51cc55a34384b08a).  
> This save was made before each station's reply was kept with its place between the ticks, and so it is replayed by its stations' acts, which give the log as it was played. A station a door takes up from here is given its brief as a station seated again is: the situation now, the last lines of the log it would have heard, and its journal (the last handover or stand-down note in it whole, and the journal's size), and not its conversation as it was played; the deck, the stand-by and what the captain's word allowed it stand as they stood at the save.  

In the harbour (the start's `lines`, as the page shows them):

> The book of standing orders is empty. Begin with none, give your own, or load the starter book: read the standing orders from data/standing_orders/starter.orders (the primer's chapter 11, 'The starting book', gives each routine with its reason).  
> Loaded /tmp/tmpa2hdfe2z/h-a-save-from-before-replayed-by-its-stati.json/saves/a-save-from-before-replayed-by-its-stati.json: replayed to tick 1800, Morning watch, 1 bell (04:30); the log's digest is 54b0d06aad11680b.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 51cc55a34384b08a).  
> This save was made before each station's reply was kept with its place between the ticks, and so it is replayed by its stations' acts, which give the log as it was played. A station a door takes up from here is given its brief as a station seated again is: the situation now, the last lines of the log it would have heard, and its journal (the last handover or stand-down note in it whole, and the journal's size), and not its conversation as it was played; the deck, the stand-by and what the captain's word allowed it stand as they stood at the save.  

**A save with neither (no place kept, no acts).**

At the prompt (`--load`):

> Loaded a-save-with-neither.json: replayed to tick 1800, Morning watch, 1 bell (04:30); the log's digest is 100108749e83f163.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 51cc55a34384b08a).  
> This save was made before each station's reply was kept with its place between the ticks, and before its stations' acts were kept whole: its recorded replies are handed back where this replay opens a turn, so from Morning watch (04:00), tick 20, its stations' first reply, its replay may part from what was played.  
> Its replay parted from the game as it was played at Morning watch (04:00), tick 40: a station's journal is not the one played. From there the log is another game's from the same beginning.  

In the harbour (the start's `lines`, as the page shows them):

> The book of standing orders is empty. Begin with none, give your own, or load the starter book: read the standing orders from data/standing_orders/starter.orders (the primer's chapter 11, 'The starting book', gives each routine with its reason).  
> Loaded /tmp/tmpa2hdfe2z/h-a-save-with-neither.json/saves/a-save-with-neither.json: replayed to tick 1800, Morning watch, 1 bell (04:30); the log's digest is 100108749e83f163.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 51cc55a34384b08a).  
> This save was made before each station's reply was kept with its place between the ticks, and before its stations' acts were kept whole: its recorded replies are handed back where this replay opens a turn, so from Morning watch (04:00), tick 20, its stations' first reply, its replay may part from what was played.  
> Its replay parted from the game as it was played at Morning watch (04:00), tick 40: a station's journal is not the one played. From there the log is another game's from the same beginning.  

**A replay that parted, the same system.**

At the prompt (`--load`):

> Loaded a-replay-that-parted-the-same-system.json: replayed to tick 1200, Morning watch (04:20); the log's digest is a383e1b020558692.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 51cc55a34384b08a).  
> Its replay is not the game as it was played: the log at the save's end is not the one the save was written with (its 1099 lines as many as the play's, but not the same). From some tick before it the log is another game's from the same beginning.  

In the harbour (the start's `lines`, as the page shows them):

> The book of standing orders is empty. Begin with none, give your own, or load the starter book: read the standing orders from data/standing_orders/starter.orders (the primer's chapter 11, 'The starting book', gives each routine with its reason).  
> Loaded /tmp/tmpa2hdfe2z/h-a-replay-that-parted-the-same-system.json/saves/a-replay-that-parted-the-same-system.json: replayed to tick 1200, Morning watch (04:20); the log's digest is a383e1b020558692.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 51cc55a34384b08a).  
> Its replay is not the game as it was played: the log at the save's end is not the one the save was written with (its 1099 lines as many as the play's, but not the same). From some tick before it the log is another game's from the same beginning.  

**A replay that parted, made on another system.**

At the prompt (`--load`):

> Loaded a-replay-that-parted-made-on-another-sys.json: replayed to tick 1500, Afternoon watch (12:05); the log's digest is 9406b15e448cd600.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 51cc55a34384b08a).  
> Its replay parted from the game as it was played at Forenoon watch (11:41), tick 100: the officer of the watch's reply came with no turn of the station's open to take it. From there the log is another game's from the same beginning.  
> It was made on another system (Windows, Python 3.12; this is Linux, Python 3.11): a long day's last hours can sail otherwise on another system, which may be the reason.  

In the harbour (the start's `lines`, as the page shows them):

> The book of standing orders is empty. Begin with none, give your own, or load the starter book: read the standing orders from data/standing_orders/starter.orders (the primer's chapter 11, 'The starting book', gives each routine with its reason).  
> Loaded /tmp/tmpa2hdfe2z/h-a-replay-that-parted-made-on-another-sys.json/saves/a-replay-that-parted-made-on-another-sys.json: replayed to tick 1500, Afternoon watch (12:05); the log's digest is 9406b15e448cd600.  
> Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules 51cc55a34384b08a).  
> Its replay parted from the game as it was played at Forenoon watch (11:41), tick 100: the officer of the watch's reply came with no turn of the station's open to take it. From there the log is another game's from the same beginning.  
> It was made on another system (Windows, Python 3.12; this is Linux, Python 3.11): a long day's last hours can sail otherwise on another system, which may be the reason.  


## 6. A fault found on the way, not mended (another package's)

**A prize master's station puts her own captain's station out of the save.**

- In the strike scene played on past the strike (the first action, 7,200 ticks), the Renard's captain's station is held by a fake. She strikes, and the cutter's rules captain takes possession.
- The cutter's officer's harness goes aboard her as her prize master (package 82: the harness goes with its person). It is then her `agents["captain"]`, in place of her own captain's harness.
- The save's block for the Renard then holds no station (`"agents": []`), and the World's agents hold the officer under the cutter's seating. Her own captain's record and transcript are gone from the save, though his acts are in it.
- A replay of that save seats no captain on the Renard. Her rules captain shows false colours at the first minute, and the game parts from tick 60.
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
  - the tiers on the hash reported (section 8).
- **A game with no station, two hours of each of three shipped scenarios** (`data/scenarios/first-action.yaml`, `first-passage.yaml`, `merchant-brig.yaml`), played, saved and loaded by `load_report`. The play's and the replay's digests:

| Scenario | Lines | Trunk, play = replay | Hash, play = replay |
|---|---|---|---|
| first-action | 436 | 93ba0771bbe6102a | 93ba0771bbe6102a |
| first-passage | 12 | 0dcae38874030e60 | 0dcae38874030e60 |
| merchant-brig | 28 | f4237491e2eeb228 | f4237491e2eeb228 |

  Byte for byte the same on both trees, the loader's words the trunk's. The first passage and the merchant brig write little in two hours with no order given; the first action, fought by the rules captains, is the one of weight. Truth 7-907 holds this for an hour of each.

## 8. The tiers

- **Where:** every run was on Python 3.11.18, a virtual environment made in the container, whose own Python is 3.13. Each tier ran in shards (`FREESAIL_SHARD=i/n`, `-n 4 -p no:cacheprovider`) as tracked background tasks.
- **The tree:** all of it at 1845efbd, this branch with the trunk at 4fd1ccd0 merged in. The hash reported adds only two commits to it:
  - this section;
  - the trunk merged again at bdad2b2c.
  That merge brings four documents under `docs/dev/` and no code, test or data. So these runs stand for the hash.
- **Lint:** `ruff check .` and `ruff format --check .` are clean.

| Tier | Shard | Passed | xfailed | Failed | Time |
|---|---|---|---|---|---|
| fast | 0/2 | 4984 | 0 | 0 | 2593 s |
| fast | 1/2 | 5610 | 1 | 0 | 2433 s |
| **fast, whole** | | **10594** | **1** | **0** | |
| slow | 0/8 | 1292 | 1 | 0 | 1169 s |
| slow | 1/8 | 2355 | 5 | 0 | 1461 s |
| slow | 2/8 | 1292 | 0 | 0 | 1450 s |
| slow | 3/8 | 1272 | 0 | 0 | 1533 s |
| slow | 4/8 | 1219 | 1 | 0 | 1515 s |
| slow | 5/8 | 1194 | 0 | 0 | 1470 s |
| slow | 6/8 | 1501 | 2 | 0 | 1527 s |
| slow | 7/8 | 1215 | 1 | 0 | 1480 s |
| **slow, whole** (`--slow -m "not pace"`) | | **11340** | **10** | **0** | |

- **No test failed in either tier.** None of the known flaky tests failed, so none was run alone.
- **Two slips, both mine:**
  - I first asked for a fast shard "2/2". The shards count from 0, so that shard was refused before any test ran, and shard 0/2 was run in its place.
  - A restart of the container lost a first run of slow shards 1 to 4, and they were run again from the start.
  The table counts only whole runs.

## 9. Readers

- **No pin was moved.** No existing test was changed. The reader read every truth here, and the whole mend, twice.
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
