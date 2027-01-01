# VERDICT-49: 9c6ef321 (`claude/pkg-148-outside-door`, carried fault 564): an `unseat` replayed by the acts

**NOT YET on 9c6ef321e60099ff82b2ec316d8adaf63e8098ea: one must.** Read 1 January 2027, Python 3.11.18, Linux. Twenty-two small games were played and saved on the trunk (be0302cb0), then each replayed on the trunk and on the hash by the transcript and by the acts, and opened by its checkpoint. No model and no program was started.

## THE MUST (TRIED on both trees)
**An `unseat` of a seat nobody has filled yet, and a model seated at that station by hand in the same second**, with the clock held. Replayed by its acts:

| | Trunk | Hash |
|---|---|---|
| the seat's own model seated by hand | agrees | **parts:** the new officer's taking of the station is put before the order, and the order then says it stood that model down, which never happened |
| another model seated by hand | agrees | **parts:** the play's lines in another order, fault 564 itself the other way round |

- **Where it is met:** a save opened by another build with no checkpoint beside it is replayed by its acts. The game then says the log "is another game's from the same beginning". It is worse than the trunk there.
- **Why:** `_unseated_by` (`freesail/core/replay.py:1175`) names every held seat the words name, whether or not the order stands anybody down. With no release to stop at, `give_acts(within=..., to_its_release=True)` gives all that the station did after the order in that second.
- **One condition cures it (TRIED in a scratch copy, pushed nowhere):** name only the seats whose station is held now by the seat's own model and not released, which is what `give_up` itself asks. Both cases then agree, and so does every other game that agreed on the hash.
- **No test of the hash plays an unfilled seat.** Both rows want one.

## 1. The fault, and its mend (TRIED)
On the trunk six of the games part by the acts, the same lines in another order, the order's line before the stand-down: the owner's `world: unseat:`, the director's as an input, the director's own road (`direct`), unseated and seated again in the same second, unseated while asked, and unseated after other doings in the same second. By the transcript and by the checkpoint all six agree. **On the hash all six agree by all three.** (My early word said five; it is six.)

## 2. The other ways a station is stood down (TRIED, by the acts, both trees alike)
Each agrees on the trunk and on the hash, so the hash moves no line of theirs: the captain's `stand down the officer`; the model's own `stand_down`; `opt_out`; `opt_out` for good; a seat's budget spent; the player sitting at the station after its model was stood down; another ship's captain unseated; two seats on one ship unseated together; a seat unseated beside a captain the owner keeps there; an `unseat` refused and the officer going on in the same second; a seat that had gone with its model; a station of the same name in our ship and in hers.

**`to_its_release` is reached by none of them** but by an input that begins `unseat` (READ: its one caller). The unbinding's road is as it was.

## 3. Saves between the two builds (TRIED)
- **Made on the trunk with an `unseat` in it, opened on the hash with no checkpoint:** by the acts, and now agrees with the play. It says only that another build wrote it and that it is replayed "its stations as they played". With its checkpoint it opens by that, as ever.
- **Made on the hash, opened on the trunk with no checkpoint:** by the acts, and parts, and says so. That is the trunk's own fault 564; nothing in the save is different.

## 4. The key `after_last_word` (READ and TRIED)
Harmless on the trunk. Nothing in the game writes it, and it is not among the input kinds this build knows (`INPUT_KINDS`), so a save that holds one is refused at opening, in words, on both trees, before any replay begins.

## 5. The files, on the hash merged with be0302cb0 (TRIED, slow in, two workers)
Twenty-four files, none failed: 718 passed (the seats, the doors, the director, the people, the replies placed, a ship lost in the replay) and 445 passed (the replay, the saves, the officer, the claude and sail-key doors, the settings, a game begun over another, the boat, between hulls). `tests/test_known_truths.py -k "replay or unseat or stand"`, `tests/test_knowledge.py` and `tests/test_harbour.py` were stopped unfinished when this hash was overtaken by its successor (VERDICT-51).

## EDGES, older, the same on both trees (hold nothing)
- The must's first game replayed by its TRANSCRIPT parts on both trees: the order stands the new officer down and the station is left empty.
- A `seat:` or `unseat:` taken with a second seat on another ship, replayed by the transcript, can be refused as the station already held.
- A refused `seat:` replays with another reason ("No consent is on record"), since the consent records are not in the save.

**Not checked:** Windows; the whole suite; the browser; a voice's seat; 519 and the rest of that branch, which carries this same commit.

Probes: `reader/probes/p53/`.
