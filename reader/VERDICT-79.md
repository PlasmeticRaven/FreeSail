NOT YET for package 152's d134bd24fae954e3ed671c2c82d85f64acee22bd (carried fault 504's mend): one must, in the replay by the acts. All the rest holds.

The officer's reader, by play, 1 January 2027, beside the trunk 1aeac071f. Linux, Python 3.11. Both models are scripted stand-ins of my own, through the agents' own door; no client and no model was started.

## THE MUST

**The taken captain's model, stood down and told so, says that it leaves. A save made after that, opened by its acts, is another game: her withdrawal is gone from the log, and the rules' captain sails the prize over the model that has her.**

The fight of the first action, the Renard struck and taken at tick 1920; her captain's model told; forty seconds on it sends the leaving token at its door. The door hears it and keeps it, as it should. Then the save:

| opened by | |
|---|---|
| the checkpoint; the transcripts | the play, line for line |
| the acts | no line "has left the game by the token" and no note of it in the journal; two seconds on the rules' captain loads his book and shapes her course, though our prize master's model is at the station |

It is the road the loader takes of itself for a save of another build, and there it says so: "Its replay parted from the game as it was played ... the Renard's log is another game's" (`other_build.py`). The leaving itself is not lost: by every road the model is asked the consent question again before it is seated. The trunk does no better: there the dropped model's leaving sends the prize to the rules' captain in the play itself. I ask it here because the commit says that by every road the save is as it was played, and its tests hold no word said after.

**Why.** Two places read the station's name "captain" where the kept seat's key is now "captain, taken in the prize":
1. `core/acts.py`, `frame`: `world.agents.get(self.station.name) is not self`, so nothing the kept seat does is journaled but its state.
2. `agents/harness.py`, `_sync_captain`: that state, given again, tells her rules' captain that no model has her (`cap.seated = not a.released`), from a seat that has her no longer.

**Least mend, tried in a copy** (`taken-79/mend-tried.diff`, five lines): the frame takes the key the harness stands under; a seat let go says nothing to her captain while another holds that station. The save then opens by its acts as it was played, as another build's too. 196 tests of four files pass with it.

## WHAT WAS ASKED

**What each is told, and when.** She strikes at 1680 and keeps her station till possession, 1920. In that tick the log has: her officer's and master's stations unbound; "The captain stood down by the handover: taken in the prize. The station is released and may be taken again. The game is saved."; the captain's station bound to Mr Pearce. Her door answers at once "The station is released: stood down by the handover: taken in the prize. The game is saved; nothing more is asked of you here." A late reply has the same answer and does nothing. Ours is sampled one second on with the possession. On the trunk hers is told nothing and is in no list.

**Who holds the station after.** Ours. Hers asking for it is refused, "held by ..." in the words the game has. The list has both, in the game and on the browser's page.

**The sentence is the game's own: no new word.** When the prisoners rose and retook her, our prize master's model was stood down with the same sentence, letter for letter, and the trunk says that one today. The door's sentence is the trunk's too. What is new is a name in the lists, "captain, taken in the prize": of the game's words, but the name is new.

**An hour on, and retaken.** An hour's play goes on as it should. Retaken (the rising's figures turned so that it came in the hour): ours is stood down and told, her own captain has her, and her first model, asking again, is seated and its orders are carried out.

**The saves.** Made as she was taken, five minutes on, an hour on, as she was retaken, with the first model seated again, and the files that the game wrote itself: each by the three roads has the play's logs and state.

**Older saves.** Two of the trunk's past possession: by checkpoint and by acts the play's logs and state; by transcripts they part, as on the trunk. One of the trunk's a second before possession, opened here by each road, goes on alike and stands hers down.

## SHOULDS

- "may be taken again" is not so while the prize master has the station. The words are the game's; package 151's step answers it.
- The model seated again after she is retaken still has the prize master's name and home at its station (Mr Pearce, prisoner in the cabin; "visiting"), and begins in the cabin. Older, by my reading: the seat let go is the one taken up.
- A save made in the very second of possession, by its acts, lacks the line of our captain sampled the second after. The trunk's too.

## WHAT RAN

`doors.py`, `roads.py`, `retaken.py`, `leaves_after.py`, `left_diff.py`, `other_build.py`, `inproc.py`, `after.py`, `night.py` (eight hours on: the taken seat has no act of its own if it says nothing), in `reader/taken-79/`. Tests on the hash: `test_taken_captains_seat.py`, `test_replies_placed.py`, `test_prizes.py`, all passed, the slow ones left out.

## NOT CHECKED

The doors and the frame beyond this (the door's reader's); a ship taken twice by models; a chat client's bridge as the taken model; the slow tests, the suite, plants, Windows.
