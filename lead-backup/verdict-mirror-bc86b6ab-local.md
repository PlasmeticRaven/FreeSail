FAIL

Second reading of the mirror of carried fault 175: package 148's tip bc86b6ab, stage commit 3209fc7a, compared with be8fab3c, and with b074ef51 for what is new. One new must (M3). M1 and M2 were known before it; I confirm both. The copy, the kept line and the saves held in everything I tried.

## MUSTS

**M3 (new, TRIED: sleep2.py). A sleeping player's guess at a real ship is carried out.**
The scene: the player asleep in the cabin, the Fly half a mile off, her name not had. `chase the Fly`, `give chase to the Fly` and `lay her aboard: the Fly` are obeyed (`order.accepted`, `helm.set`). The same words with a made-up name are refused.
- Cause: `door_order` (freesail/api/sail_keys.py) reads the order twice while he still lies in the cabin. Both readings are refused by the place's check ("You are in the cabin; go on deck to give the helm an order."). They are equal, so the line is passed to the game as no guess. `World._submit_awake` then calls `needs.heard_order`, which wakes him and puts him back on the quarterdeck, and the game's own search finds her by name.
- The door at be8fab3c passes the same line, so the fault is older than this tip. It is the door's question that is wrong, not the mirror's, so a mend of `refused` alone will not reach it.
- What a mend must meet: the door asks its question of the game as it will be when it takes the order, after the waking.
- Awake in the cabin, both names are refused alike. A standing order fired while he sleeps is refused properly.

**M1 (known, confirmed TRIED: seat.py, d1.py, odd.py).** Player's seats of officer, lookout and master, and a model's stations. Where the station may not give the order, a made-up name brings the station's `agent.refused`, logged; a real one brings the door's old sentence, unlogged.

**M2 (known, confirmed TRIED: sleep2.py).** For the eleven other forms tried that name a sail and are refused by the name (make out, the glass on, take a bearing of, the bearing of, keep station, take possession, take the prisoners, burn, scuttle, send the boat, hail) the guess leaves him asleep and the made-up name wakes him. `engage` and `show the private signal` were the same for both.

## THE LIST: what the copy does and the game does not, on a refused guess

Places are in the stage. "Differs" means the game after a guess differs from the game after a made-up name.

| # | What | Where | Differs? |
|---|---|---|---|
| 1 | The waking: `asleep` and `turned_in_from` cleared | world/needs.py `heard_order`, `wake`; called in core/world.py `_submit_awake` | YES, TRIED (M2) |
| 2 | His place: put back where he turned in from (`p.where = back`) | needs.py `wake` | YES, with 1. READ; its effect is what makes M3, TRIED |
| 3 | His fatigue brought up to now, and the rate from then on (an hour awake owed, or sleep made up) | needs.py `_settle` | YES, with 1. READ |
| 4 | The words "You wake, ...": to the page's or prompt's listeners; to a model's `agent.notices` | needs.py `wake`, `_tell` | YES for the player, TRIED; the model's branch READ, and `heard_order` does not reach it for a model's station |
| 5 | A station's refusal line `agent.refused` | agents/tools.py `_refuse`; agents/seat.py `_driver_line` | YES, TRIED (M1) |
| 6 | The seat's own journal note | seat.py `replayed`, called by `_driver_line` beside the log line | YES, READ. Adding `agent.refused` to the kinds kept will not bring it: `replayed` must be done on the game too, and a replay must do it once only |
| 7 | The runner's count of orders given, `_given_count` | evolutions/runner.py `giving` | YES, TRIED: one lower after chase, make out, send the boat. A label for `belay that`, compared for equality only; I saw no effect |
| 8 | The save's `inputs`: `{tick, actor, order}` for a made-up name, `{tick, line}` for a guess | world.py `_submit_awake`, `record_driver` | YES, TRIED. Ruled outside the measure |
| 9 | A station's act: an order's act for one, a line's for the other | core/acts.py `order`, `line` | YES, TRIED; the same kind as 8, and `after_inputs` differs by one |
| 10 | First reading of the wind (`dyn.apparent_wind_*`) at tick 0 | world.py `_first_reading_of_the_wind` | Only for an order that wants the wind; no sail-naming form reached it. TRIED at tick 0: same |
| 11 | People mustered when a station is named | `_built`, world/people | No: the door does it on the game itself. TRIED: same |
| 12 | Whose order it is, `extra[ORDER_ACTOR]` | world.py `_submit_awake` | No: set and taken off within the order. READ |
| 13 | The recurring-words memory of the log | world.py `record` | No: the kept line passes through `record` too. READ |
| 14 | `World.journal`, `_after_order`, `captain.player_hand` | world.py `_submit_awake` | No: accepted orders only, and the mirror falls back if the journal grew. READ |
| 15 | `standing.say_refused` | world.py `_submit_awake` | No: firings only, which do not take this road. READ |
| 16 | The clock | none | No: `submit` steps nothing. READ, and the state walk shows none |
| 17 | A random stream | none | No draw seen before a refusal: state walk over the hail, say, boat and sighting forms, TRIED. Handlers searched for draws; only a fixed-key one in world/signals.py |
| 18 | An answer of an unlogged kind (`UNLOGGED_KINDS`) | world.py `_submit_awake` | No: neither road logs it. READ |

So the mend of the kind is items 1 to 4 together (hear the order on the game before the door asks, which answers M3 as well) and 5 and 6 together. Item 7 can go with them.

## SHOULDS

1. **Tests for the roads that failed.** No test in the tip covers a seated player, a station below the captain that may not give the order, or a sleeping player. READ.
2. **An untrue sentence.** The report's section 66 says no form was found that the copy answers in a kind other than a refusal or a reading. M1 is such a form. TRIED.

## MAYS

1. The runner's count, item 7.
2. A save by the older build with a scripted captain's guess loads by checkpoint and, with no checkpoint, by its acts: the same game both times. Replayed by its transcript, asked for by hand, the log differs. I take it that the guess is answered and logged by the new rule there; I did not compare the lines. TRIED.

## THE FOUR QUESTIONS

1. **The copy.** After a guess the game differs from one never asked by the kept line, its input and one reading mark (`_player_hull_read`), and by nothing else, at once and 600 s on. An hour of the encounter with 24 guesses: 24 lines added, none lost, the rest the same. TRIED.
2. **The kept line.** It is in the save. Player's guesses: checkpoint and replay both give the game's digest, and stay alike 600 s on. A scripted captain's guesses: checkpoint, transcript and acts all the same, and alike 600 s on. An older save without such lines, player only: checkpoint and replay the same. TRIED.
3. **The tell.** Awake at the captain's door I found none: accents, apostrophes, odd cases, names of two words, two names in a line, trailing words, compound lines, tick 0, and from the launch. The orders tried next after a guess answered the same. TRIED. M1, M2 and M3 are the tells.
4. **Tests changed in the tip.** `tests/test_between_hulls.py` is not changed in it. Changed:
   - `tests/test_mcp_server.py`: the mend of 348, read before.
   - `tests/test_sail_keys.py`, the vessel's id sent back: "kept out of the log" became "logs only the asker's own refused words, as a made-up id does". The old claim is reversed by the ruling; what it protected, that the log tells nothing, is kept.
   - `tests/test_sail_keys_orders.py`: the typed prompt's test now asks for one printing and the same log as the other sea; sections 9 and 10 added.
   - `tests/test_sail_keys_pairs.py`: read last time.
   I found no protection given up.

## WHAT RAN

Scripts and outputs are in this folder: diff.py, d1.py, sleep.py, sleep2.py, seat.py, seatsleep.py, saves.py, odd.py, mkold.py, rdold.py, after.py.
- Tests: 15 chosen (14 of tests/test_sail_keys_orders.py, 1 of tests/test_sail_keys.py). The first run was cut off at its limit of 590 s on a loaded machine with 5 passed, none failed (tests.txt). A second run I stopped with its first 3 tests passed, the same ones (tests2.txt). The one of test_sail_keys.py (the id sent back) then passed alone. So 6 passed, 0 failed, 9 not finished.
- The "older build" is the main checkout as it stood at the time (rules e4d6207f57772251; its head read dd107eacb a few minutes later), not be8fab3c: my extraction of that commit failed. Its saves hold no kept line with an asker's actor.
- seat.py's replay columns say "parted" for real and made-up names alike. That is my scene, a brig put on the sea by hand and in no save, and no finding.

## NOT CHECKED

- A replay of a game whose guess came from a player's seat: only in the scene above, which cannot answer it.
- `belay that` after a guess with work truly in hand: in my try there was none.
- A seated player asleep off watch: my officer had the deck and was refused sleep.
- A guess from inside the boat in a save: she had way on and he never left her. From the launch only the door's answers were tried.
- A hull that is not the followed one; captivity; a leave.
- The cost in time of making the copy (known and ruled).
- The 9 chosen tests that did not finish, the slow tests and the whole suite.
