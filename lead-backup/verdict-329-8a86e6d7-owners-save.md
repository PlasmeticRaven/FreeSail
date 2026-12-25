PASS WITH FINDINGS

# f9e595c6 (the trunk be8fab3c + package 138's 8a86e6d7), against the must on 8341a5d1

No must. The owner's convoy save now loads plainly, to its end, and what is said of both ships is true. The must is answered, and the four shoulds of verdict-329 with it. "Observed" is what I ran; "by reading" is what I only read.

## 1. The convoy save with no flag: LOADED to 17698, and ran on (observed)

Every line:

> It was written by another build, and is replayed from its orders under this one's rules, by its stations' acts (written by m7, rules dd3a789ae046d6f8; this is m8a, rules da1907a9f51bde16).
>
> Its replay parted from the game as it was played between Morning watch, 2 bells (05:00), tick 0, and Morning watch (05:00), tick 40. From there the Robin's log is another game's from the same beginning.
>
> In that span the loader first noticed, at Morning watch (05:00), tick 40, that the Robin's director's notes differ; the parting may have begun before it.
>
> It was made on another system (Windows, Python 3.12; this is Linux, Python 3.11): a long day's last hours can sail otherwise on another system, which may be the reason.
>
> At Morning watch (07:26), tick 8786, the Atrevido, your own ship, went down in the replay. In the game as it was played she was lost too, by about Morning watch (07:20), tick 8400: her log has no line after that. To take the game up before she went down in the replay, load it with --until 8186, Morning watch (07:16).
>
> At Forenoon watch (08:09), tick 11340, La Reina de las Dos Sicilias was gone in the replay, who was there to the save's end in the game as it was played, and what was done aboard her from then is left out, 9 orders among it. The captain's station aboard her is left empty. To take the game up while she was there, load it with --until 11279.
>
> The log shown is the Robin's, the ship followed at the save's end.

- **The Atrevido: true.** Play lost her at tick 8341 (07:19), by the Robin's own record. "By about 8400" is the first mark with all her lines, 1580, which stand still to the end. The replay lost her at 8786.
- **La Reina: true**, as counted last time. She is no longer "the La Reina", and the two losses are said in their order.
- **He was aboard another ship:** the game goes on aboard the Robin, and a save made of it in memory has `player_in` as the Robin.
- The false "last moment at which the two are known to be one" is gone.

## 2. The flag, and earlier moments (observed)

Nothing was refused.

| Load | Result |
|---|---|
| `--replay-anyway` | loaded to 17698, the same lines word for word |
| `--until 8186` (the moment offered for the Atrevido) | loaded; all four ships there |
| `--until 8785` (a tick before her loss) | loaded; all four there; no loss spoken of, rightly |
| `--until 8787` (a tick after) | loaded; the Atrevido's line as above, word for word; the other three there |
| `--until 11279` (the moment offered for La Reina, refused last time) | loaded; La Reina and her captain there; the Atrevido's line said as above |

Each load to a tick has the first four lines above (with tick 39 and La Reina's director's notes as the first thing noticed), "The log shown is the Robin's, the ship followed at tick N.", and "Replayed to tick N of the save's 17698 and handed over there: what the save holds after it is left out, and the game goes on from it."

## 3. The shoulds

**Package 138's S1, a leaving lost by one fault: mended (observed).** `leave`, `opt_out` after a release, and both stand-downs now keep the leaving in a `finally` (freesail/agents/harness.py). The new test's ten cases pass. With `leave`'s `finally` undone, its four cases for good and by the token fail. With harness.py and fault.py as they were before db63480e, all ten fail.

**Package 138's S2, a save that fails inside a second is named to nobody: still open (by reading).** freesail/core/world.py line 2804 still prints only "Not done at the second's end: OSError: ...", with no save or file named.

**The four of verdict-329:**
1. No moment is offered that is refused in its turn: observed on this save.
2. `--replay-anyway` says that his own ship went down: observed.
3. `since` is held by a test: with it taken out, `..._what_was_done_aboard_her_before_she_was_lost_is_done_again_by_the_next_save` fails (observed).
4. A boat of the first ship lost in an older save's replay is spoken of ("crewed her too, and was done with her before the end"): by reading; its test passed in my run of the file.

## 4. The Dartmouth cutter save: LOADED to 43973, and ran on (observed)

Every line:

> It was written by another build, and is replayed from its orders under this one's rules (written by m8a, rules d7b576f72c349a2a; this is m8a, rules da1907a9f51bde16).
>
> Its replay parted from the game as it was played between Forenoon watch (10:40), tick 20400, and Forenoon watch (10:50), tick 21000. From there the Sherbourne's boat's log is another game's from the same beginning.
>
> It was made on another system (Windows, Python 3.12; this is Linux, Python 3.11): a long day's last hours can sail otherwise on another system, which may be the reason.
>
> The log shown is the Sherbourne's boat's, the ship followed at the save's end.

The Sherbourne went down at tick 9953 in the replay. Her play's log agrees with the replay's throughout and stands still from the mark at 10200, so play lost her there too, and the parting came hours later. Saying nothing of her loss is right. It is not a second case of the must.

## MUST

None.

## SHOULD

None new. S2 of package 138 stays open, above.

## MAY

1. An older save whose own ship was lost in the replay alone never stops now: it loads and says that it cannot tell (by reading; `_lost_in_play` answers yes or "cannot tell" for such a save, never no). That is as the builder says, and as you put it to me. It does mean the stop is for new saves only.
2. "who was there to the save's end in the game as it was played" still reads heavily.

## What ran

- The convoy save six times and the Dartmouth save once, each through `replay.load_report`, under `timeout 1500` and `ulimit -v 6000000`.
- In a copy of my own: the leaving's ten cases, unplanted and under two plants; and tests/test_ship_lost_in_the_replay.py under the `since` plant (24 passed, 1 failed, then stopped at the first failure).

## Not checked

- That file unplanted and whole: my run of it stopped at the planted failure.
- The console's and the terminal's doors with these saves; Windows, where they were made.
- The next save of either game written and loaded: I copied nothing of the owner's.
- A new save in which his ship is lost in the replay alone (the stop itself), and the words for a ship other than the first ("this save does not say which ship you were in"): by reading only, and by the tests that passed.
- 619a11af, 64c3bf2e, 73e323c8, c04f3075 and 8c44ee69 as commits.
