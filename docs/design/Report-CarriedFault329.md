# Carried fault 329: a ship lost in the replay of a save, who lived on in play (24 December 2026)

**What was seen.** The owner's convoy save, written by an older build and replayed, was another game by the middle of it. In it the consort went down at 11,295, where in the owner's game her captain was at his station until 17,224. The next thing he did found no ship, and the load ended at tick 11,712 with a bare error, "No ship named ... is on the sea". I have not the owner's save: what follows is from scenes of my own.

**Before this commit.** Carried fault 252's mend, on this branch, had taken the bare error away: what was done aboard a ship who is not there is passed over, and the load goes on. But the player was told that the replay "never crewed her", which was false, by both roads and on the trunk by the transcripts too; not that she was lost, nor when, nor what was left out; and her stations' part was not kept in the next save.

**What is done** (`core/left_out.py`, `_lost_here`; the lead's ruling, 22:21). As the replay lets a ship go, the save is asked whether she was there longer in play: by its record of ships done with, or by her part in it at its end. If she was:

- *The game goes on without her,* as without one the replay never had, and by the same road: what was done aboard her from then is passed over, and an order the player gave while he followed her is not given to the ship he follows now.
- *The player is told,* where the loader says that the replay parted: "the X was gone in the replay, who was there to the save's end in the game as it was played, and what was done aboard her from then is left out, 4 orders among it. The captain's station aboard her is left empty. To take the game up while she was there, load it with --until 119". Every station that something was done at after that, or that was held at the save's end, is named. Where play lost her too, and later, it says when.
- *The moment offered* is before the ships done with were last looked over, once a minute: she may have sunk some seconds before she was let go.
- *Why she was lost,* where the loader can know it: the line that the save was made on another system stands beside this, as it does wherever a replay parted.
- *Her part is kept in the next save,* as a missing ship's is (`left_out`), with one thing more in it, `since`: the tick until which she was there, so that what was done aboard her before it is hers and is replayed. The next load has the game as it was played on, passes over the same, and has nothing more to say of it.

**Where it stops** (the lead's second ruling, 24 December, 23:48, after the owner's own save was loaded; it narrows the first). A load stops for one case alone: the replay lost the ship that the player's person is in, and play is known not to have. Then there is no game to go on with. It stops in words, with a moment to load to, at each door that replays a save, and `--replay-anyway` goes on. In every other case it loads, and says what is so.

**What was wrong before that.** The first build of this stopped wherever his own ship went down in a replay whose log had parted by then. The owner's own save was refused so: his ship was lost in his game as well, some seven minutes sooner than in the replay, and he had played on aboard another for two hours and a half. And it offered tick 274 as "the last moment at which the two are known to be one", when it had just said that they parted by tick 40.

- *The game's first ship* keeps her hull when she founders. Where her log was still the play's when she went down, play lost her too, and nothing is said. Where it had parted by then, a line says that she went down in the replay, and when, and one of these:
  - *She was lost in play too, and when.* A save made from now on has it (`first_ship_foundered`, a tick or null, in every save). An older save is asked by her log in it: every living ship's log has the bells each half hour, so one with no new line in the last half hour and more of the game is a lost ship's.
  - *She was not lost in play,* or not until when: by the save's own word alone. Here the load stops, if his person is in her.
  - *The save cannot tell.* An older save of a short game, or one that ends less than half an hour after her last line, or one in which the player stayed in her: the bells go on in the ship that is followed, lost or not, so a log that goes on proves nothing. The load goes on.
- *A ship he was in* that is not the first, and that the save shows was there in play: it stops, unless at the end of the replay he is in another ship that is there. **It cannot see** that in play he left her later than the replay lost her: the save has no word for which ship he is in at its end.
- *The moment offered* for his own ship is ten minutes before she went down in the replay, or later than that where her log was the play's till later; and it is called no more than that.
- *No moment is offered that the load would stop at:* where it stops for his ship, a consort lost after her is told of without one.
- *`--replay-anyway`* says that his ship went down, as any load that goes on does.

**What else it changes.**

- *A replay that is the game played:* nothing, whatever ships it lost.
- *A save from before ships done with were written down:* a ship who has no part in it at its end is not spoken of, as before. One of the first ship's own boats is spoken of where the save has a part for her at its end and the replay was done with her: it had her too, and was done with her before the end. Whether she lived on in play such a save cannot tell, for a boat may be hoisted in and manned again. (The first build of this said nothing of her, where the trunk says falsely that the replay never crewed her.)
- *A build before this* reads the next save's `left_out`, knows nothing of `since`, and passes over all that was done aboard her, from the first. The trunk's builds drop that part, and `since` with it, as they always did; the copy a game is played with is such a build until this is merged.
- *By the transcripts* what a ship who is gone had done before she went is in no save made after, whoever she is: that is carried fault 249 (b), and no part of this.

**Tests:** `tests/test_ship_lost_in_the_replay.py`, truth 7-998: the consort lost; lost in play too, later; lost in play as in the replay; her captain gone for good after it; the player's orders aboard her; lost after the moment loaded; the ship the player is in; two stations held aboard her, and what they did before she was lost done again by the next save; the owner's case, by a scene of my own (his ship lost in both games at two times, both parted before it, he aboard another and playing on for an hour), with the save's own word and by her log; his own ship lost in the replay alone, with that word and without; no moment offered that would be refused; an older save's boat. And the console's and the terminal's own doors.
