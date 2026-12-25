**NOT YET: TWO MUSTS**, both from the same new thing, that a prize's captain and our watch can now both be seated. The two models write in one and the same journal; and a save of that game, once loaded by this build without its checkpoint, is refused by every later build. A mend of each is tried.

The two musts of VERDICT-25 are closed, by the harbour's own door and by the three roads. A real older game, made on the trunk's code of before fault 318's mend, keeps the holder of a dead seat, and keeps the bar of one who left for good.

Read: 24eda90b against d0ee5acf, played on your stage 9acc5a0e. Python 3.11.18, four cores, scratch copies. Stand-in seats only: no command-line agent program and no real model was started. TRIED = I ran it and saw it. READ = I read it and reasoned. "The three roads" = checkpoint, transcripts, acts. My scenes are in `reader/scripts/s29.py`, by the names given here.

## MUST

**M1. Two models, one journal. TRIED, in play, and by the harbour's own door** (scenes `onebook`, `notes`). `freesail/agents/journal.py`, `journal_of`.
- Our officer of the watch, held by ONE, goes into the prize as her master, and his seat with him. Our watch is taken by TWO. Nobody is bound to it.
- From then on ONE's journal and TWO's are the same book. What each writes stands in the other's. `read_journal` gives the prize's captain what our new officer wrote, and the other way about. It is so too where ONE's seat was let go and a third model has the prize.
- Where another man is bound to our watch first, each has a book of its own.
- The cause: a station with nobody named keeps the journal that lies under its name, and that is still the book of the man who left it. Before this commit nobody could be seated there while he was away.

*Mend, tried:* in `journal_of`, where nobody is named, begin a new book if the one there belongs to a man who is of another ship's company now. All four of my scenes then give each model its own. What it changes: whoever has our watch next does not read the last holder's notes. They went with him, as a person's do.

**M2. A save that no later build will take up. TRIED** (scene `twoseats`). `freesail/core/acts.py`, `frame`; `freesail/agents/harness.py`, `start`.
- That game, both seats held, is saved. This build loads it without its checkpoint, by the transcripts. It is played on and saved again.
- In that second save our watch has no act of its seating: its record says `acts` false, and seven of its ten acts are there.
- Taken to another build without its checkpoint, it is **refused**: "Not replayed ... a save from before package 42, whose stations' acts are not inputs". `--replay-anyway` takes it by the transcripts. The *first* save is opened by its acts, and is the same game.
- The cause: the second seat waits under a name of its own. What a station does is written down only while it is found at its station, and `start` is looked at so *before* the seat has taken its turn. Its first act is never written.

*Mend, tried, two lines in `frame`:* where the seat waits and the call is `start`, let it take its turn first. All ten acts are there, and another build opens the save by them, the same game.

## SHOULD

**S1. The waiting seat, in a load to an earlier moment. TRIED** (scene `waiting`). TWO was seated at 840. The game is loaded to 820 by the transcripts.
- The page lists a station "officer of the watch, the seat after 1", stationed, by TWO, though nobody has asked for it.
- The door gives our watch to FOUR. Twenty seconds on TWO comes of itself and takes the station's name, and FOUR, held, is moved to "officer of the watch, the seat before".
- Loaded to 600, before the prize was taken, "the seat after 1" stays on the page for as long as I played it.
- That a seat of later comes of itself is carried fault 345, which package 138 mends (`_none_to_come`, which takes out every seat that has not begun, by whatever name). By the acts none of this happens. **If this goes in before 138, a held model can be put from its station.** After it, there is nothing to do but to try it once joined.

## MAY

- **Y1. By the transcripts a prize master's earlier notes stay at his old station. TRIED:** 24 in his book in play, 4 after the load, with one seat alone. It is so on the trunk. With TWO at our watch, TWO is given them. On package 138's tip (48fceb6d) the same scene with one seat is right.
- **Y2. A save of d0ee5acf itself**, where the prize's captain's seat had been moved to our watch: loaded here by the acts, our watch's holder is lost. No build that was given out ever had that rule, so I would do nothing.
- **Y3. "The seat before" and "the seat after 1"** are words of the program, and can reach the page (S1).

## What you asked

**(a) My two musts.** Closed. TRIED, by my scenes as they were.
- *The prize* (`door4`, `prize2`, `prize4`, `mid2`): asked for the prize's captain's station, the door gives it, and she heaves to. Asked then for our watch, it gives that too, to another. The three roads give the same seats, logs, decks and lists, at the first load. The second load is the same by the transcripts; by the acts, M2.
- *The dead seat* (`leftgood`, `visithome2`): the one that left for good is barred by the three roads; the one that held it is at the station.
- *He turns nobody out as he comes home* (`burnt`, "burn the prize", his seat held or let go before): his seat stands down with the prize, TWO keeps our watch, held, and when TWO lets it go it is taken again. TRIED. The checkpoint and the acts give the same game; the transcripts another from tick 61, as they do for any station that went with a ship who is gone (carried fault 249 (b), older).
- *Your builder's mend of it and mine* give the same seats and the same bar. They differ in the notes, and theirs is the better: what the dead seat's holder wrote goes into the seat's own journal.
- *The other scenes* of VERDICT-25 (the shore, held and let go; another man bound; made master from the visit): as they were, right.

**(b) A real older game.** TRIED. I wrote saves on 3fbe49be, the trunk before the mend: the dead seat held, and left for good; another man bound; the prize. By the checkpoint each is as it was. By the acts, the road the loader takes for it, its holder is kept, and barred if it left for good. The loader says that the replay parted when he came home, which is true, and nothing false of him. By the transcripts, if forced, the same.

**(c) By identity.** TRIED. The two seats have two identities ("the ship/officer of the watch", and the same with "#2"). In the saves of 3fbe49be, 5301c3f9 and d0ee5acf no station was doubled or given to the wrong man by any road, and none lost but Y2's. A waiting seat is not sampled, so a model never reads the name it waits under; the page does (S1).

**(d) "He is of her company", taken out.** I found nothing that it protected. TRIED: a master rehomed to the prize is told as the holder of our watch by nobody, whether he was bound by the file or by an order, and the seat goes where it should in every scene above. READ: a dead man is no holder either.

**(e) What a joiner must not lose.** READ, and with 138's and this tip's code side by side:
- `give`'s `state` and `note` ask `seat_at`; so must 138's `_held_station` and `_not_held`, or a dead seat's holder is passed over, and "was never aboard" is said of him.
- 138's `note(world, journal, entry)` and its `note_books` decide whose a note is. `seat_at`'s journal for a note must go through them, and M1's book of its own must be one that they know.
- 138's `_none_to_come` must still take out a waiting seat.
- The block in `replay` that hands each station its record by identity: 138 cuts what has not been played there (`end_here`). Both are wanted.
- M2's order in `frame`.

## What ran

- `pytest --slow -n 2` on 9acc5a0e: between_hulls, visitor_ashore, door_follows, consort_leaving_saved, replay, checkpoint: **not finished**. My machine was restarted at about nine tenths of it. The 113 cases that had ended had passed, none failed; I do not know which few were left.
- With my two mends in: between_hulls, door_follows, prizes: **43 passed, none failed**.

## Not checked

- A visitor's words and the signals, which another reads.
- The player himself as prize master, and his own journal with M1.
- A prize sent in, sold or retaken while both are seated.
- Package 138 joined with this; the officer's line 74764ff9.
- The rest of the suite; Windows; the page in a browser; any real model or saved game of the owner's.
