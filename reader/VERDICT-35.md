# Verdict 35: package 148's line, one round, at 7415622a

**PASS, by the hash 7415622a.** No must, no should.

Read on `claude/pkg-148-outside-door` from my own copy, on Python 3.11.18. TRIED means I ran it and saw it; READ means I read it and reasoned. The hash is not named yet; if the name holds only the report's counts above this one, this verdict stands for its code.

## (a) The must of verdict 32: closed, but not in the form your message describes

Your message asks for "the waking written as an input of its own and a replay waking him at it". That was 389061f8. **It is not in the code at 7415622a.** The join 3d412624 took it out, as your later ruling said ("the door asks and changes nothing"). So I judged the form that stands: the door only asks whether the order would come from his cot (`needs.from_his_cot`), and the game alone wakes him, when an order reaches it. No line of the old kind is written, and nothing of it is left in the code (READ).

**The must's own scene** (the shipped encounter, a player asleep below). TRIED:

| the sleeper's line | in play | checkpoint, transcripts, acts |
|---|---|---|
| a key the door refuses, by the captain | stays asleep in the cabin | the same, a minute on and later |
| an order his own seat refuses, by the officer | stays asleep in the gunroom | the same, a minute on and later |
| a guess at a ship not had (`chase the Renard`) | wakes; refused as nothing in sight | the same, and the mark of what was passed over is kept |
| a made-up name (`chase the Qwerty`) | wakes; refused in the same words | the same |

The log, his place, asleep or awake, and his hours awake agreed on every road. Three hours on, his hours awake agreed for the two lines that are no order (opened by a replay from the journal). The captain's saves agreed in every figure. The seated officer's differ in some of the record's own bookkeeping (`station_acts`); the ships session's 312261d2 shows the same differences without this join.

**With the door made to wake him again,** the builder's new test fails in all six of its cases. TRIED.

**The should (the acts' passing over held by no test): closed.** With `passing_over` made to do nothing in `acts.give`, `test_a_stations_guess_kept_in_its_act_replays_to_the_game_played` now fails. TRIED.

## (b) The four files of the shared core: each side's conduct stands

I compared each side's own lines with the result, line by line. READ, by a script:

- **`world.py`**: nothing lost from either side, nothing added.
- **`acts.py`**: both sides' lines stand together. The order is given with the names passed over, and what it came to goes to the ships' `_given_order`. Only the layout of the call is new.
- **`replay.py`**: both stand together. What is missing is 389061f8's waking branch, taken out on purpose.
- **`extra_stores.py`**: one row is neither side's: the door's `FROM_HIS_COT`. The door now sets and clears that mark, the register needs a row for it, and what the row says is true.

**The two together.** TRIED:

- A game with guesses by the page, the prompt, three seated stand-ins and the Renard's captain: 4 orders and 8 station's orders marked. By checkpoint, journal, transcripts and acts every ship's log and every journal is the game played. Saved again, each keeps its marks and loads the same.
- With the passing over made to do nothing, first in `acts.give` and then in `replay._give`, that same game parts from the play. So each side's place is needed.
- The Renard sunk in the replay (tick 700, and tick 900), her captain's orders carrying the marks: the load says she was lost, goes on without her, saves, and loads again by both roads to the same game. By acts all 11 station's orders are kept with their marks. By transcripts the stations' later guesses at her carry no mark, which is right: they are given anew, and she is no longer there.

## Tests

On 7415622a, none failed:

- `test_sail_keys_orders`: 181 passed.
- `test_replies_placed`, `test_ship_lost_in_the_replay`, `test_ship_not_there`, `test_replay`, `test_checkpoint`, `test_extra_stores`: 129 passed.
- The slow tests of the door's file, the lost ship's and the ship not there (95): my time limit ended the first run at 87, none failed. I then ran the 2 of the door's file and the 32 of the ship not there again, and all passed. The lost ship's 61 were in the first run only; its order of files puts them inside the 87.

## FOR LATER

Nothing.

## Not checked

- What you put outside: the door's side of the joins, 931e3e4a and 64c8f58d, other sessions' tests, faults 425, 430 and 431.
- The whole suite, and the slow tests of the other four files.
- A sleeping officer who has the deck: in my scene the officer never had it. The builder's own tests of a sleeper's guess passed; I did not play that case myself.
- The owner's saves. No real model or agent program was started.

Scripts: `reader/scripts/s52.py` (the sleeper, by three roads), `s53.py` (the ship lost with marked orders), `s51.py` (`sleep3`, `make`, `load`).
