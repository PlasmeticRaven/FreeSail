d0947089 (carried fault 167, the save's side and time's): NOT YET, by one must: a consort's boat, manned by her own standing order, loses a second she had, and a trunk save of such a game parts in the replay.

# People and boats, the first hash

Read and run at that hash and at 0335b5bfd, Python 3.11, each run under a time and a memory limit; every model a script; no agent program or desktop client started, and no model's API called. Scripts in `boats-43/`; the scenes are built on the builder's own test helpers, copied to the trunk.

## MUST

**M1. The boat's second is taken from a boat it was not meant for.** (Run on both trees, `first.py` and `roads.py`; sent early.) The Nancy, crewed, is given `standing order "tow": every glass then tow with the boat`. It fires in her own second, inside the tick.

| | 0335b5bfd | d0947089 |
|---|---|---|
| in play | | the Nancy and her boat lie elsewhere; her log and ours differ from the trunk's |
| the trunk's save, by the checkpoint | the same | the same |
| the same, by the replay | **the same, log for log, by both roads** | **parts** |

The skip is meant for a boat manned by a station's order at its sample; `man_boat` marks every boat, whoever mans her. A standing order fires in the same place in play and in a replay, and wanted no mending.
*Least mend, tried (`mend43.py`), one condition in `man_boat`:* set `manned_tick` only where `acts.acting_station(world)`. The trunk's save then replays the same by every road. So do four games made with the mend in: a model's `go to the boat`, two stations in her, a save in the very second, and the consort's tow. The builder's eleven tests and those of `test_boat_hull` pass with it: 21.

## WHAT WAS ASKED

**(a) The claim itself is so.** A model's `go to the boat` is the same now by play, the checkpoint, the transcript and the acts, also saved in the very second she is manned. On the trunk the acts road parts.
**The other boats, line for line and place for place on both trees:**

| manned or sent by | |
|---|---|
| the player's `go to the boat` at the prompt | she lies the same to the last figure; three lines of the logs differ, in their words only |
| our own tow, by an order, and by our own standing order | the same |
| a captain's boat ashore with one of the company, and to us with the captain | the same |
| the player seated as an officer | she lies elsewhere, because the oars are obeyed now |
| a consort's standing order | M1 |

**(b) The acts' key.** Trunk saves with a station in a boat: by the checkpoint the same; by the replay its order, its refusals and its journal's note there are given to it under the new name. They part from the play in the boat's place, by the first second, as they do on the trunk's own acts road.
**(c) Saved with a station in command, and with one carried:** a captain; an officer; an officer whose captain came after; a captain with an officer carried. By all three roads the same commander, the same people in her, the same logs and places of the boat, her ship and ours, and the same two minutes on. The frigate's officer as a guest I did not get into her: my scene left that officer aboard.

## FOR LATER

1. The PLAYER seated as an officer, gone down into the launch: a replay writes the two lines of `go to the boat` in the launch's log, where play wrote them in the ship's, and parts there. The trunk does the same. The checkpoint is right.
2. A game saved on the trunk with a captain in the boat, taken up here by its CHECKPOINT: that captain still commands nothing in her ("level 1 is beyond the station"), and the station keeps its old name. `come aboard` brings the captain home, which the trunk's did not. By the replay the captain has her.

## WHAT RAN

- d0947089: the six files of tests on boats, `test_checkpoint`, `test_older_checkpoints`, slow ones too: 238 passed.
- `ruff` clean on the changed Python files.

## NOT CHECKED

- Who should command, and the words, by your brief. An older build with this hash's save.
- A boat manned by a rules' captain's own judgement: I found no such order in the captains' books or code (read).

# ADDED: the delta 139ad663..5164012b: PASS

- **M1 is closed.** The trunk's save of the consort's tow, made on 0335b5bfd: on 5164012b the same at the save and two minutes on, every log and place, by the checkpoint, the transcript and the acts. My longer scene in play is the trunk's to the last figure.
- **(a) still holds.** A model's `go to the boat`, two stations in her either way about, and a save in the very second: the same by all three roads.
- **The band is a catch, and the figure is the trunk's** (`pin.py`): on 0335b5bfd and here the boat lies on the pinned figure to its last digit. With the condition out she lies 4.5 and 7.2 bands off, and the test fails by its figure alone, the mark not asked for. The test's comment says the lost second moved her "some hundreds of times that"; it is four and a half and seven. A word to mend when the file is next open.
- Ran: `test_boat_command`, `test_boat_hull`, `test_boat_towed`: 24 passed. `ruff` clean on the two files.
