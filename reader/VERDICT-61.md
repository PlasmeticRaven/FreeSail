NOT YET for `0baa27271d3cf5bf3a9a37b49c601fdb40f4f710` (package 148's long line: carried faults 526, 519 and 564 with what rides in it): ONE MUST of 519, small; and ONE OF THE REPLAY whose root is the trunk's, which the lead rules in or behind. VERDICT-55's two musts are cured.

First reader, 1 January 2027, against the trunk `24bb47386`. Scripts, the two tried mends and the outputs: `reader/long-line-61/`; the older scenes: `reader/seat-again-55/`. Stand-ins and made-up models only; no real command-line program started, no model's API called.

## MUST 1. The director's `unseat` said twice takes away the last word

The first order is held back, and the director told so. The same order given again while the station is being asked is given at once: the station is stood down before it has read a word.

Seen (`test_tool_twice.py`, `test_last.py`): a seated director gives `unseat: officer, <the reason>` twice by its own tool, in one reply, and again in its next reply (the clock is held, its turn goes on). Both times the officer's held call returns "The station is released: stood down by the director ...", and never the owner's sentence. The same with another reason the second time.

`Desk._ask_for_the_director` passes over a station asked already; `director_stands_down` then finds nobody to ask, and answers that nothing is held back.

**Least mend, tried** (`twice-mend.diff`): a station under those seats that is asked and has not come back counts as held; the second order waits with it and is answered in the same words. Both scenes then tell the officer in the owner's sentence. With this mend and the next one's together, `test_seat_again.py`, `test_directors_last_word.py`, `test_seat_taken_again.py`, `test_director_door.py`, `test_unseat_replays_by_acts.py`: 119 passed. Test wanted: the order twice by the director's tool, in one reply and in two.

## MUST 2, the trunk's root. The same order twice at one second, done and then refused, replays to another game

`replay()` keeps the play's outcomes by (tick, order): the last wins. The order that was done is judged anew in the replay, reads a consent folder that is not there, and is refused.

Seen (`twice_tick.py`), by the transcript and by the acts alike; the checkpoint is right:
- on the trunk: `seat: <model> as officer ...` twice at one tick: replayed, no seat at all;
- on this line: `seat again: watcher` of a seat never admitted, done, and said again while the clock stands, refused by the new rule of ONCE: replayed, the seat has its old number and no start counted, and the log is another. Before that rule both were done and the replay was right.

It is ordinary for an owner or a chat director with the clock held. Whether it is mended in this line or behind it is the lead's: the root is older.

**Least mend, tried** (`in-turn-mend.diff`, some 25 lines in `replay.py`, `world.py` and `seats.py`): each outcome kept, and the order given the one of its own turn. `seat again` twice then replays to the play's log and seats by both roads, and the plain `seat:` keeps its seat.

**With it, a smaller one of the trunk's** (`refused_later.py`): ANY refused `seat:` replays with another reason. The play: "The director's seats at once are spent (1)"; the replay: "No consent is on record". The same game, another digest. `seat again:` has it too. Least mend, not tried: in a replay a refused order passes over the record and is refused by its own cause.

## What was asked

**(a) VERDICT-55, by my own scenes.** *Must 1*, both roads: cured. After `opt_out`, `stand_down` and the captain's word, the clock held, the director is told how the station was left, the order is refused in those words, and nothing starts; a seat in the book is gone once its station is taken again. *Must 2*: cured; the seat waits 120 seconds in the harbour and 600 at the desk, and its session is taken again under the budget. *The adds*: a spent seat is not offered; a seat never admitted is started again once (two sessions, where it was seven); a leaving for good or an `opt_out` at another station is refused. The red on truth 7-996 I did not run again.

**(b) 519.** The two sentences stand in the trunk's record word for word, held by program. A last word with a note and an order to another station in it replays by both roads to the play's digest and director's log. Saved while the order waits, the game opens with the seat held and no order waiting: true, and the director's own to say again. Must 1, and should 1.

**(c) The hours.** True of a seat that waits, and of a session that dies by itself: 0.2 of 2 hours, and still 0.2 two hours after. Carried fault 580 is as it was (1.7 after an hour and a half with no session, then stood down): no worse, no better.

**(d) The purse.** Every start counted once, said in the budget line and the log, and the same after a save by all three roads. The owner's Stop on a running session: the station stood down in the owner's name, the director told, the order refused. Should 2.

**(e) The second player's four edges:** the words of the switch, whose door it is, the brief's "counted on from where the seat stood", and a spent seat stood down at its taking: read, and the builder's tests run. I saw the brief's words in my own scenes, and did not turn the switch.

**(f) Plants of my own, fourteen:** eleven red, three green (should 3), against `test_seat_again.py`, `test_directors_last_word.py` and `test_director_door.py`.

## SHOULDS

1. **A spent seat's model is told what is not yet so.** "Your station is stood down as it is ... nothing more is asked of you", and it is stood down only at the minute's look: up to a minute of the game later, and with the clock held for as long as it is held. In my scene a word of the captain's then opens its turns again, and it has 4 samples of its 2. Least mend, not tried: the look is made when its last word is done.
2. **An ADMITTED seat whose sessions never join is started without end:** six orders, six sessions more, each costing the owner's key its opening. The rule of once is for a seat never admitted. The count is said each time, so the director and the owner see it. For the lead: the same limit, counted from the last admission.
3. **Three guards no test in those files shows to be needed** (`plants.py`): that the harbour starts no door for a station left by a word; that an order held back is not given in another game begun meanwhile; that a station taken again has no last word's mark left on it. I made no scene of my own in which one of them matters: a test each, or a word that it is a second guard.

## EDGES (hold nothing)

- The owner's Stop on a session that has ended by itself already tells the director that the seat is "not yours to start again", and then the order is done. The page's button is off for an ended session, so only a press in the same moment does it.
- The owner ends the game while a station has its last word from the director: it is not told of the owner's exit, and is stood down for the director's reason.

## WHAT RAN

Two workers, a time and a memory limit, `--slow` set.
- On the hash: `test_seat_again.py`, `test_directors_last_word.py`, `test_seat_taken_again.py`, `test_director_door.py`, `test_unseat_replays_by_acts.py`, `test_held_call_reached.py`, `test_held_stand_by_words.py`, `test_checkpoint_rulings.py`, `test_extra_stores.py`: 174 passed.
- Ruff on the changed files: clean.

## NOT CHECKED

- The whole suite; the builder's 1,322.
- 564's successor and 576: read, and the builder's tests run.
- A voice held again; two ships' captains under one `unseat`; the owner's three sentences at the first command-line door (the held stand-by's), which the door's reader holds.
- A real client, a browser.
