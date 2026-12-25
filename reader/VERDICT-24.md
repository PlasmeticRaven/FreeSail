**NOT YET: TWO MUSTS**, both of them false sentences of the loader, both new with this commit, each with a small mend I have tried. The ruling itself is well built. A ship lost in the replay alone never stopped a load in my scenes, and the ship, the time, the count of orders and the moment offered are right in the plain cases, for a consort and for a prize.

Four shoulds. The heaviest is the next save: loaded by the transcripts it is another game from its first minute, where the lost ship's people had done anything that mattered before she went. By the acts it is right every time.

Read: 8341a5d1 against its parent f611e0a6. Python 3.11, four cores, scratch copies. Stand-in seats only: no command-line agent program and no real model was started. TRIED = I ran it and saw it. READ = I read it and reasoned. "Both roads" = by the transcripts, and by the stations' acts (the save marked as another build's).

My scenes: the frigate Amazon (ours), a brig X, often a second brig Y. A ship is lost in the replay alone by my hand, at a tick I choose.

## MUST

**M1. It says that a ship was lost who was never there. TRIED, both roads.** `freesail/core/left_out.py`, `_lost_here`.
- Ships are numbered as they are made. Where the replay did not make the X, the Y has her number. The Y is lost at 150. In play nothing had been done aboard the X until 300.
- The loader says: "At ... tick 180, **the X was gone in the replay**, who was there to the save's end ... To take the game up while she was there, load it with --until 119." The X was never in that replay, and is not there at 119. The ship that went was the Y. Her part in the next save gets a false `since` too.
- The parent said it rightly: "the X was not there in the replay".
- `passed_over` asks `_is_her` for this very reason (carried fault 252); `_lost_here` goes by the number alone.

*Mend, tried:* in `_lost_here`, after `left[ship]` is set: if not `_is_her(game, ship, hull)`, note `NOT_THERE` and return. The sentence is then the parent's, and no `since` is kept.

**M2. It names a station aboard her that nobody held, and by the transcripts is silent about the one that is empty. TRIED, both roads.** `freesail/core/replay.py`, `_not_there_words`, the set `after`.
- *Our officer visits the X and comes home*; in the replay she goes while he is aboard. At the save's end he is at his own station in the Amazon. The loader says: "The stations aboard her are left empty (**officer of the watch** and officer of the watch, of the amazon, aboard the x)". Nobody held the X's officer of the watch's station. The one the player will miss is the *Amazon's*, and it is empty in the game handed over. By the transcripts not a word says so. By the acts another line does ("held by nobody in the replay when it acted at its own station").
- *A prize:* our officer goes to her as prize master and is her captain. She is lost: "The stations aboard her are left empty (captain and **officer of the watch**)". There was only the captain's.
- The cause: a note is written down under the station its writer has at home, though he is aboard her.

*Mend, tried for the false name:* leave the acts that are notes out of `after`. Both scenes are then right. *Not tried:* a line for a station of another ship that was held at the save's end and is empty because its man went with her.

With M1's, M2's and S1's mends together the commit's own test file passes (19).

## SHOULD

**S1. The next save, by the transcripts, is another game. TRIED.** Four scenes, each by both roads at the first load, then saved, then loaded again:

| scene | second load by the acts | second load by the transcripts |
|---|---|---|
| a consort whose captain did nothing our log sees | the same | the same |
| a prize under our officer | the same | **another game from tick 1 to 109** |
| our officer had visited her and come home | the same | **another game from tick 1 to 91** |
| her captain was visiting us when she went | the same | **another game from tick 991 to 1171; and his seat with us is gone** |

- The loader says at that second load that it parted. At the third it says nothing: the other game has become the one the save is held to, and the acts done before she went are no longer in the record. The report's "the next load has the game as it was played on" is not so by this road.
- Loaded to a moment before she went (119), by the transcripts: the X is there, **her captain is not, and nothing is said**. By the acts he is at his station.
- It is carried fault 249 (b), as the report says, and older. An ordinary save of a ship lost in play does the same. But here her stations' part *is* in the save, and this commit makes such saves on purpose. The checkpoint hides it while there is one.

*Mend, tried, two lines in `road_of`:* a save with a `since` in its `left_out` goes by its acts. The prize, the visit and the load to 119 are then right, at the second load and the third. (A save with no station left in it still goes by the transcripts.)

**S2. The game's first ship, when she is no longer the player's own, is lost without a word. TRIED, both roads.** The player has taken command of the Fly; the Amazon has a model at her officer of the watch's station. The Amazon goes down in the replay alone. The load goes on, rightly, and says only that her log is another game's. She is sunk, and the model is held at a station aboard her. `_his_ship_foundered` looks at the player's ship and no other, and the first hull never comes to `_lost_here`. By the ruling she is a consort, and is owed the same sentence.

**S3. Loaded to a moment just after the loss, nothing is said and nothing stops. TRIED, both roads.**
- *The player's own ship*, down at 150 in the replay alone. Loaded to 150 or to 160: he is handed a sunk ship. The loader says only that the parting "may lie before that moment or after it". Loaded to 300 it stops, as it should. The logs are asked only as far as the moment loaded, and there was no mark between.
- *A consort*, sunk at 150 and let go at 180. Loaded to 151 through 179: she is sunk, her captain is held aboard her, and no word of it. She is gone within the minute.

**S4. It counts orders that were never to be done. TRIED, both roads.** A second save, whose game had the X gone at 180, is loaded where she goes at 120: "who was there till ... tick 180 ..., and what was done aboard her from then is left out, **5 orders among it**". One was given between 120 and 180. The other four are later than 180, and the first load had left them out. Count to the tick she went, not to the end. (If you hold every wrong number of the loader's a must, this is one.)

## MAY

- **Y1. Two of its sentences do not agree. TRIED.** The stop offers a tick as "the last moment at which the two are known to be one". Loaded there, the loader says "the parting may lie before that moment or after it".
- **Y2. `--replay-anyway`, with the player's own first ship. TRIED.** It opens, and then says nothing of her having gone down: only that the log parted. The sentence of the stop should be said there too, without its offer.
- **Y3. A ship lost before she was manned in the replay. TRIED.** She sank at 150, and in play a model was seated aboard her at 181. She "was not there in the replay", and no moment is offered. True enough, but she had been there. READ: `release_done` passes over a ship with no crew.
- **Y4. One seated and lost inside one minute. TRIED.** The moment offered (179) has the ship, but not yet her captain (seated at 185).
- **Y5. By the transcripts, "the Fly's officer of the watch's answer was never given"**, when the officer was the Amazon's. It names the ship followed. TRIED here; READ as older (`_noted_why`, which the commit does not touch).

## What you asked

**1. The ruling.** A consort, two lost one after the other, one foundered by the water's own rule, a prize, and a ship nobody had a station in: TRIED, both roads. All true but M1 and M2. In the consort's scene I counted the orders in the save: four, as it says. She is there at every moment offered, with her captain at his station in all but Y4.

**2. The next save.** By the acts nothing more is lost at the second or third load, and nothing false is said. By the transcripts, S1. *Should it speak?* I think yes: one line, that her part is carried in this save and is not played, and since when. Otherwise a player who opens it by itself never learns that a ship of the squadron had a longer story.

**3. The stop. TRIED, both roads.**
- Lost in the replay alone: it stops, and the moment offered is good. The same for the Fly, his by command.
- *Stops wrongly:* lost in play at 350 and in the replay at 150, it stops. Lost in play at 150 and in the replay at **151, one second later, it stops too**. It tells him that his ship "went down in the replay, which was another game by then than the one played, and there is no game to go on with there". It does not tell him that he had lost her in play as well. `--replay-anyway` gives him the game, to its end (tried for 350), and its next save loads the same by both roads.
- Lost in play and not in the replay: loads, says that it parted.
- *The field:* yes, have the save say whether and when the first ship foundered. It ends the wrong stop. It would serve S2 and S3 as well.

**4. Lost in both. TRIED, both roads.** In the same minute: nothing said, rightly. Later in play: said, with when. Earlier in play: only that the log parted. After the moment loaded: nothing said of it.

**5. One that left for good aboard her. TRIED.** It left before she went, or after; loaded whole and to 119, 140, 200, 299 and 310; both roads, with another station held in the save. Barred in all 24, and again in the next save by both roads. I loaded to no moment before the model was seated, so carried fault 345 did not touch my scenes.

**6. What the builder has not said.** M2's names are new with it. So is this: a ship that nobody had a station in is now spoken of too, and her part kept, if she was manned as a ship near us. True, but in a game long parted there may be several such lines.

## What ran

- `pytest --slow`: ship_lost_in_the_replay, consort_leaving_saved, between_hulls, ship_changed, prizes: **86 passed, none failed**.
- My own scenes, as told. The visit, the prize and M1's scene also on the parent.

## Not checked

- A true long game that parts of itself: every loss here was by my hand.
- The player himself a passenger or a captive in the lost ship (the commit's tests have the first).
- A boat of ours lost, and carried fault 252's own scenes.
- The console's and the terminal's doors, but by the commit's tests.
- An older build reading the next save; your stage; the rest of the suite; Windows.
- Any real model, and any saved game of the owner's.
