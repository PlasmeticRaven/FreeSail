433, 09a4e0fe: NOT YET (one must). 434, ffecc705: PASS (one should).

# Two older-checkpoint mends on `claude/pkg-138`

Read and run at those hashes, Python 3.11, each run under a time limit and the longer ones under a memory limit. The older saves were written by the older builds themselves: gate m8a (a945f8c2) and the trunk f35ec208. Every model in it is a script; no agent program or desktop client was started, and no model's API called. My scripts are in `marks-36/`.

# 433: NOT YET

## MUST

**M1. Where the captain who has given no order is AWAY ON A VISIT, the mend takes the command from a ship that had one, and nobody has her.** (Sailed.) The X's captain, a scripted model, is let go and seated again on an older build, gives no order, and our boat fetches that captain aboard us. Saved there.

| the save, kept near by following her | the marks opened | in a day |
|---|---|---|
| 7deb8803 | not held; the rules' captain commands | 17 orders by hour 8, and afloat at 24 (see FOR LATER, 1) |
| **09a4e0fe** | **seated, stand_in FALSE; "He stands aside now"** | **no order at all; AGROUND near the Lizard at 23 hours** |
| my mend in a copy | seated, stand_in | 37 orders; at anchor in port from hour 12 |

Saves of m8a and of the trunk open the same. An older build's prize captain, who has given no order and is fetched aboard us, is left the same way by the mend: her rules' captain commanded her, and is stood aside. (That prize went aground at 9 hours with the mend and without it, so I do not lay that to the mend.)
Cause: a visitor's `_sync_captain` goes by `Harness._tell_his_own_ship`, which sets `seated` and never `stand_in`. In this build's own play the same scene has both, since the captain was told at the seating, before the visit.
*Least mend, tried (`trial_mend36.py`):* after `h._sync_captain()`, `cap.stand_in = not h.agent.deck`. Every state I had then opens as this build's play has it, the loader's words come right of themselves, and the builder's tests pass.

## THE REST OF IT, sound

- **(a) The purse.** (Run, on m8a's own save of a trader at Falmouth.) Seated again with no order given: £6,000 to £360 in 25 minutes on 7deb8803; £6,000 kept here.
- **(b) Nobody else.** Let go, and nobody there: he commands, and buys, as he should. An order already given: left. Aboard, paused, in the boat, on a visit kept or paused or with the deck lent, let go on a visit and seated again there, the player's seat as a prize's captain: left. Twenty scenes saved by a build of today: none changed. An older build's prize captain aboard her, with no order given, is told of, as this build tells of it. **Who has the station did tell the two states apart in every save I made; what fails in M1 is what he is then told.**
- **(c) What is said.** Once; her log is the log saved. The next save says nothing, and by its checkpoint is the unsaved game's to the last word.
- **(d) The tests.** With the mend not called, the test of the purse fails. One let go counted as there, and any station counted: each caught. None has a captain away.
- **(e) With 425's.** A save with both, our captain let go aboard the X and hers seated again: both are mended, each said once, and neither touches the other's ship.

# 434: PASS

## SHOULD

**S1. One wrong file can now be taken, and the save beside it has what would tell.** (Run, on m8a's own files.) Two games from one beginning, alike but for what the X's captain ordered aboard her, each saved as that captain left. The checkpoint of one beside the save of the other is taken as that save's. m8a's header has no digest of the save, so it is held by seed, tick, counts and one log. The file's own log, HERS, is in the save's block of her, and differs; but the header is said over again of the game before that is asked. It is no worse than an ordinary checkpoint of that build, which is taken in the same way (tried on 7deb8803), so "as any is" is true, and I do not make it a must.
*Least mend, tried (`mend434.py`, two places):* keep her digest in the header, and have `matches` hold it to the save's logs too. The two are then refused; all four of m8a's right pairs are still taken; the builder's tests pass.

## WHAT WAS ASKED

- **(a) Kept back only where a ship is at the top: yes.** The first thing made is the top, since the game and a ship are both written by the one maker (read). With the keeping back put on every file, the test of the ten kept checkpoints fails for all ten (tried); as it stands it passes. The other reader of such bytes, `trial_copy`, always has the game at the top (read). For a checkpoint of today's shape I found nothing that can change.
- **(b) The game is handed on.** (Run, four files written by m8a itself: three as a consort's captain left, one as our own officer left.) On 09a4e0fe all four are replayed ("AttributeError: own", or "world"). Here all four are read, both logs are the logs of the game that wrote them, and the captain who left is let go in them, whom the replay has seated still. One sailed on, saved again: the same by checkpoint, by replay and never saved.
- **(c) A file that is not the save's.** Another seed, another digest, a later save of the same game, one of our officer's leaving beside the consort's: each refused. S1 is the one I got past it.
- **(d) The tests.** With the reading as it was: "AttributeError: own". Not held to what the file says of her; the ship handed on: each caught.

# FOR LATER

1. **It may be GRAVE:** a captain away on a visit who then falls silent or is paused is not stood in for, in this build's own play: `_tell_his_own_ship` never sets `stand_in`. My save of today's build has such a ship seated, stand_in false. In M1's table the 7deb8803 run is marked so from hour 8, and had no order after; I take it for that cause (read). Not sailed to its end.
2. An ordinary checkpoint of a build before the save's digest was kept can be taken for another save that differs only aboard another ship.

# WHAT RAN

On ffecc705: `test_captain_not_told`, `test_nobody_commanding`, `test_checkpoint_of_a_ship`, `test_older_checkpoints`, `test_checkpoint`, with their slow tests, 2 workers: 70 passed. `ruff check .` and `ruff format --check .` clean. My mends are not formatted to the project's lint.

# NOT CHECKED

- The owner's saves (the ships session's). A file written in the captain's own turn: my scene of it never came to the leaving.
- A consort's file where another ship is followed; one with a header that has the save's digest.
- 423, and the fifteen saves, by your brief. The rest of the suite.
