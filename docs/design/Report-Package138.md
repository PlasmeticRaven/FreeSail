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
- **A new save** (this package's): its stations' conversations are rebuilt by the transcript road as on the trunk. Nothing differs in what a seat is served, in play or after a load.

### 0.3 What a save holds that it did not

- On each reply in a station's transcript:
  - `after_inputs`: the count of the game's inputs before it;
  - `seq`: its number among every station's replies and every door's act, on every hull, counted once on the World;
  - `"between": true` on a reply taken through `Harness.deliver`, which comes from outside the loop (a door's reply, and any reply its own poll takes there).
- On each act of a door (`door_act`): its `seq`.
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
  - `placed(world, between)` writes a transcript entry's place: `after_inputs`, `seq` (counted on the one World, `game_of`), and `between`. `_take_reply` writes it on every reply. `deliver` marks the replies taken in it as `between` (`_delivering`). `door_act` writes its `seq`.
  - `Playback` holds back an entry made from outside the loop (a `between` reply, a door's act with its `seq`) until the replay hands it over (`placed`, `_held`). It notes a parting (`note_parting`) when a reply polled as before is given later than its tick.
- **`freesail/core/replay.py`**
  - `replay`, the transcript road of a save with `replies_placed`: at each point where the loop gives acts (between two ticks before the tick's inputs, and after each input), `give_placed` gives the due entries made from outside the loop in `seq` order across every station and hull. A reply goes through the station's own `deliver`, as the door delivered it; a door's act goes through `on_between_ticks`.
    - An entry that cannot be given there (no turn of its station open) is let go, to be given as before, and the parting is noted.
    - A playback left with an entry of the replayed span is noted as parted.
  - `road_of`: a save with stations whose acts are whole and whose replies' places are not kept is replayed by its acts, whatever build wrote it.
  - `check_replay` takes the road for this build's own save from `road_of`, and adds `placed_words`.
  - `load_report` adds `parting_words`: the replay's own notes; the stations' journals compared with the save's (`journal_parting`); the log's end compared with `log_end`; and the system, where it parted.
- **`freesail/core/world.py`**: `replies_seq` and `replies_placed` (class defaults, so a checkpoint from before reads), the save's new keys, `log_end_of`, `system_stamp`.

Nothing under `freesail/physics/` is changed, and no ship file.

## 3. The truths, and each with its mend taken out

| Truth | What it holds | Fails on the trunk | Changed copy of the hash that fails it |
|---|---|---|---|
| 7-900 | The gate: two hours of the first action, three fake stations on two hulls (the cutter's officer and lookout, the Renard's lookout), a fight (≥ 20 broadsides), replies only at every 20th tick (during evolutions, between samples), two in one tick in the other order, after the player's refused order, the lookout stood down by its door with its turn open, a reply heard after that, and re-seated. Saved, loaded by `load_report`: both logs line for line, both states, every transcript equal, no parting said. | yes: the cutter's log at index 62, tick 200 | C1 |
| 7-901 | The parting that grows: the Renard's captain's station strikes between two ticks in the tick of the cutter's broadside. The replay has every broadside of the play (the one after the strike's tick too), the strike at its tick, and both logs whole. | yes: the broadside at 6000 lost, the strike a minute early, the logs of different length | C1 |
| 7-902 a, b | Two replies in one tick come back in the doors' order; a reply after the player's refused order comes after it. | yes, both | C1 |
| 7-903 | The trunk's save (made by its save call) with its stations' acts: loaded by its acts, its log the play's (digest and lines), as another build's and as this build's own; the loader's words. | (new words and road) | C2 |
| 7-904 | A save with neither: loaded by the transcript as before; the words give the tick of its first reply; another build's refused unless asked, then the same words. | (new words) | C3 |
| 7-905 | The loader says where a replay parted: a reply with no turn open (tick and station), a journal not the play's, the log's end not the save's; another system said only where it parted; never refused. | (new words) | C4 |
| 7-906 | Loaded to an earlier tick by either road: the play's log to that tick. | | C1 (the transcript road) and C2 (the acts road) |
| 7-907 | A game with no station: three shipped scenarios, an hour each, replay to the play's digest with the trunk's words; the trunk's own save of a game with no station loads to its play's digest. | | C5 |
| 7-908 | What a save holds: every reply's and act's place, one count across stations, `between` on delivered replies after the refused order of their tick, the replies of one tick in the order they came, `replies_placed`, `log_end`, `system` (two keys), the format still 1. | | C6 |
| 7-909 | A station taken up after a load by its acts is given its brief with its journal's last handover note and the journal's size, and no reply of the play's; its grants and deck as played; the loader says so. | | C7 |

The changed copies (each a worktree of the hash with one change, `tests/test_replies_placed.py -k` on the truths named):

RESULTS_TABLE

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

QUOTES

## 6. A fault found on the way, not mended (another package's)

**A prize master's station puts her own captain's station out of the save.**

- In the strike scene played on past the strike (the first action, 7,200 ticks), the Renard's captain's station is held by a fake. She strikes, and the cutter's rules captain takes possession.
- The cutter's officer's harness goes aboard her as her prize master (package 82: the harness goes with its person). It is then her `agents["captain"]`, in place of her own captain's harness.
- The save's block for the Renard then holds no station (`"agents": []`), and the World's agents hold the officer under the cutter's seating. Her own captain's record and transcript are gone from the save, though his acts are in it.
- A replay of that save seats no captain on the Renard. Her rules captain shows false colours at the first minute, and the game parts from tick 60.
- This is the prizes' and the person-aboard's (packages 74, 82, 97), not this package's. Truth 7-901 ends before possession for it.
- The scene is `strike_scene(7200)` of `tests/test_replies_placed.py`; the save's block shows it at once.

## 7. What was measured on which tree

MEASURED

## 8. The tiers

TIERS

## 9. Readers

READERS
