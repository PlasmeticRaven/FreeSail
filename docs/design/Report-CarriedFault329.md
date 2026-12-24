# Carried fault 329: a ship lost in the replay of a save, who lived on in play (24 December 2026)

**What was seen.** The owner's convoy save, written by an older build and replayed, was another game by the middle of it. In it the consort went down at 11,295, where in the owner's game her captain was at his station until 17,224. The next thing he did found no ship, and the load ended at tick 11,712 with a bare error, "No ship named ... is on the sea". I have not the owner's save: what follows is from scenes of my own.

**Before this commit.** Carried fault 252's mend, on this branch, had taken the bare error away: what was done aboard a ship who is not there is passed over, and the load goes on. But the player was told that the replay "never crewed her", which was false, by both roads and on the trunk by the transcripts too; not that she was lost, nor when, nor what was left out; and her stations' part was not kept in the next save.

**What is done** (`core/left_out.py`, `_lost_here`; the lead's ruling, 22:21). As the replay lets a ship go, the save is asked whether she was there longer in play: by its record of ships done with, or by her part in it at its end. If she was:

- *The game goes on without her,* as without one the replay never had, and by the same road: what was done aboard her from then is passed over, and an order the player gave while he followed her is not given to the ship he follows now.
- *The player is told,* where the loader says that the replay parted: "the X was gone in the replay, who was there to the save's end in the game as it was played, and what was done aboard her from then is left out, 4 orders among it. The captain's station aboard her is left empty. To take the game up while she was there, load it with --until 119". Every station that something was done at after that, or that was held at the save's end, is named. Where play lost her too, and later, it says when.
- *The moment offered* is before the ships done with were last looked over, once a minute: she may have sunk some seconds before she was let go.
- *Why she was lost,* where the loader can know it: the line that the save was made on another system stands beside this, as it does wherever a replay parted.
- *Her part is kept in the next save,* as a missing ship's is (`left_out`), with one thing more in it, `since`: the tick until which she was there, so that what was done aboard her before it is hers and is replayed. The next load has the game as it was played on, passes over the same, and has nothing more to say of it.

**Where it stops.** The player's own ship, or the one his person is in: there is no game to go on with, and the load stops in words, with the moment offered, at each door that replays a save. `--replay-anyway` goes on, as it does elsewhere.

- *A ship he was in* is known by the replay at the moment she went.
- *The game's first ship* keeps her hull when she founders, and no save says whether she foundered in play. So the logs are asked: where hers was still the play's when she went down, play lost her too, and nothing is said. Where it had parted by then, the load stops, and the moment offered is the last at which the two were known to be one; in the second before she founders she is full of water already. **It may be that play lost her as well,** at another time, in a game that had parted: then the load stops though the game had ended so, and `--replay-anyway` opens it.

**What else it changes.**

- *A replay that is the game played:* nothing, whatever ships it lost.
- *A save from before ships done with were written down:* a ship who has no part in it at its end is not spoken of, as before. Nor is one of the first ship's own boats, which may have been hoisted in and manned again.
- *A build before this* reads the next save's `left_out`, knows nothing of `since`, and passes over all that was done aboard her, from the first. The trunk's builds drop that part, as they always did.
- *By the transcripts* what a ship who is gone had done before she went is in no save made after, whoever she is: that is carried fault 249 (b), and no part of this.

**Tests:** `tests/test_ship_lost_in_the_replay.py`, truth 7-998, by both roads: the consort lost; lost in play too, later; lost in play as in the replay; her captain gone for good after it; the player's orders aboard her; lost after the moment loaded; the ship the player is in; his own ship, lost in the replay alone and lost in play as well. And the console's and the terminal's own doors.
