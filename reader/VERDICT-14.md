**FAIL**, on one MUST: the hole the builder admits is real, and it is wider than it says. **One** missing ship is enough, not two. A model's station and journal are put aboard another ship, and nothing is said. It is older than this commit, but it is what you said would be a must. A mend of a few lines is tried and below; it reaches saves made from then on. **My two musts of verdict 13 are met, and its three shoulds.** Beside the must: no should, one may.

Read: 7535afa2 against d24a1b6f, and fe45c604's one file against b5b12af5; run on fe45c604. Python 3.11, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. "By its acts" is how a save is loaded after an update; "by transcripts" is how this build loads its own.

## MUST

### M1. A ship done with before the save has no name in it, and another ship is taken for her. OBSERVED
`freesail/core/left_out.py`: `begin` and `names_of` find no name, and `_is_her` then answers yes.

**The simple case.** Two brigs, X and Y, and a model on watch in each of the Amazon and the X. The model in the X writes in its journal. The X goes from the game, and the game is saved. The replay makes no X, so Y has her number. Loaded by its acts:

| | |
|---|---|
| the X's model and its journal | **aboard the Y**, held, as her officer of the watch |
| what the player is told | that the game parted; **nothing of the X, nor of a model moved** |
| the next save | keeps it all as the Y's |

**The builder's case.** The first load loses X; Y is played on, and is done with; the next replay loses Y. The same happens, with Y's model aboard Z. And where the X's model had left for good, the leaving is still held to, but is said to be the Y's.

By transcripts nothing is put aboard a wrong ship. The X's record is not in the next save by that road, but that is carried fault 249 (b), already ruled on.

**Not new:** ccf102e9 and d24a1b6f do the same in the simple case. It is a must because it mixes two ships' records in silence, and the next save makes it lasting. How often it would be met I cannot say: it takes a ship gone with a model aboard, a station held elsewhere, an update, and a replay that no longer makes that ship.

**Mend, tried.** Write down a ship's name as she goes, and keep it in the save:

- in `keep_leavings`: `game.__dict__["ships_gone"] = {**(game.__dict__.get("ships_gone") or {}), str(hull.id): _name(hull)}`
- in `World.save`, beside `leavings_kept`: `"ships_gone"`, only where there is one
- in `names_of`, those names after `hulls` and `hull_logs`; and in `begin`, `"ships_gone"` beside those two in this game's own names
- in `_block`, her name from `names_of`, since a ship that is gone has no part of the save to take it from

With it, in both cases nothing goes aboard the wrong ship, the right one is said not to be there, she is kept by name under `left_out`, and the leaving is the X's again. Where the ship is there in the replay, nothing changes. `test_ship_not_there`, slow ones in: 58 passed.

**What it does not reach:** a save already made has no such name, and I see no sure way to find it. Say so in the report. A checkpoint made before the mend lacks it too (INFERRED).

## MAY

**Y1. "Any order you gave from her yourself" is also said where there can have been none.** OBSERVED. The launch is manned, the player follows the X and orders the X. The launch missing, the player is told of "any order you gave from her yourself, which was given to the Amazon instead", though the only order went to the X. The word "any" keeps it from being false. Least mend: count only orders given while no other ship was followed, as `inputs_aboard` already works out.

## What you asked

1. **The admitted hole:** M1.
2. **S3's sentence.** With no order given while she was away it is not said, which is right. With an order given it is true. For a player who was never in her it promises nothing false, and I call it harmless; the X's case is Y1. OBSERVED, by both roads.
3. **S2.** My four rows are now all true, by both roads. With X lost at the first load and Y at the second, I loaded to ticks 30, 100, 150, 181, 200 and the end. Before the player follows the Y, no order is counted and no following is said. From tick 181 it is one order. "You were following her" is said at 181 and 200, and not at the end, when the Amazon was followed again. It is the Y who is named each time, and only from 181 is she kept as left out. OBSERVED.
4. **The inputs. The builder's word holds.** OBSERVED:
   - I followed the X, gave orders, had one model say a final "no" at the question and then another, and followed the Amazon again. I loaded this with the X there and with her missing, by both roads, to three ticks and to the end. Every time the inputs were the save's own to that tick, line for line: none lost, doubled or moved. Each "no" was held from its own tick and not before. Saved and loaded again, the same.
   - A "no" said before a broken second, or while the game stands stopped, is kept through the save and both roads. One said **inside** the second that breaks is struck out with that second, as everything in it is.
   - A "no" given at a station of the X is heard at ours, in the launch, and while following the X.
   - By reading, the list is cut in one place only: `core/fault.py`, `_record_struck`, for a second that broke. A replay builds it afresh, one entry for each.
   - The builder's own older note stands: a world order `follow "X"` writes its line twice. It does not touch a "no".
5. **The places to press.** `begin` and `names_of`: right wherever the save has a name; M1 is where it has none. The X, Y, Z scene of mine passes by both roads and names the Y. `manned_anew`: my two trips are right by both roads, with the second there and with it missing. `_less_those_there`: read, with the builder's test of it run; no scene of my own.
6. **fe45c604: right.** The file has 58 tests; without `--slow` 48 are taken and ten left out. The commit adds ten names to the list of slow tests, takes none away, and changes nothing else. A name that fits no test would stop the collection, and it did not.

**My two musts of verdict 13: MET.** The second trip of the launch is said and kept; and nothing of the Y's goes aboard the Z. **S1, S2 and S3: met.** My reference game, with nothing missing, still saves the same file, byte for byte. My scenes of a followed ship missing, of an answer given late, and of a loss saved and loaded five times came out right again.

## What ran

- Ten test files on fe45c604, slow ones in: **415 passed, 1 expected failure, none failed**. They are ship_not_there, clock_fault, stopped_saves, replies_placed, consent_promises, checkpoint_rulings, checkpoint, agents, boat_hull and between_hulls.
- `test_ship_not_there` with M1's mend in: 58 passed. The other nine were not run with it.
- In M1's scenes the ship is made to go by hand, by marking her done; I did not play one out of the game by sailing.

## Not checked

- The whole suite, your stage, and the builder's other files.
- M1 on the trunk: my scene does not run there.
- The rule of consent itself and carried fault 281's own promise, which are the guard's reader's; I looked only at the inputs under it.
- Any real model, and any saved game of the owner's.
