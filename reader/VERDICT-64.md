PASS for `25efbcff9de45b2d9b9c1af6a8ac56bc5e9bbe70` (package 152, the whole line), from the officer's side: no must, no should. One edge.

PASS for THE PAIR: `99d215732` joined with `25efbcff9`: nothing between the two is wrong. The must of VERDICT-63 is in the pair as it is in 99d215732, and is not of the joining.

Second reader, 1 January 2027. Read first at `a1133bbe6`, then the five commits above it. Scripts: `reader/join-64/`.

## The five commits above a1133bbe6

**(a) A leaving heard by the game in play** (`after593.py`; an officer with the deck, the general authority and a leave; the game's program started again from the save made at the closing, and from one made while he sat; `stand_down`, `opt_out`, `opt_out` for good): the deck and all he held are the captain's, and nothing is held over. The log says the leaving once; the same word said again writes nothing. From the save made while he sat, the lines are word for word a twin's who left in a game that goes on. From the save of the closing, the line says that the game was closed and that he has left since. So too with the captain below, with the deck already the captain's, and with both (`note.py`). Each was saved and opened by the three roads: one log. The line names the leaving and not the deck, as in the twin's; "who has the deck" answers the captain.

**(b) The stand-down sent back for its note** (`note.py`): he keeps the deck and all he held, the log has no new line, and nothing is remembered; the save made then, and one made before, open with him at his station with the deck. The note sent after: he stands down, and it is remembered. The captain's own order meanwhile, with or without the model's note after it: the captain's word in the log, and nothing remembered as the model's. An `opt_out` after a stand-down sent back: remembered as the withdrawal.

**He leaves and sits again in another program** (`sat_again.py`; mine, not asked): given the deck anew, the game ended and opened in the same program, he has again the deck and his leave. The first leaving, which the desk remembers still, is not laid on the second seating.

**(c) The mark in the save** (`marks.py`): three generations, each opened by one road, run on, given an order, saved and opened by the next, in five orders of the roads: one log and one mark at each step, and the old chat's leaving is heard by the last. Two stations of one model in one ship (officer and watcher): two marks; the leaving of the one is written at the one alone, and the other keeps its station, and the deck if it has it, word for word as in the living game.

**(d) The pair at this tip:** below.

## What was read at a1133bbe6, and stands

**Who has the deck after each ending** (`endings.py`: a chat client's officer with the deck, the general authority and "you may tack ship"; the game ended by the owner's exit with the last word, or replaced by another; the save opened):

| What he said after the end | The deck in the save opened | The same model seated again |
|---|---|---|
| nothing | the captain's | has all again: the deck, the general authority, tack ship |
| `stand_down` | the captain's | seated, with nothing; the log says nothing is held over for it |
| `opt_out` | the captain's | is asked its consent anew |
| `opt_out` for good | the captain's | is refused |

The four are the same in the game replaced, and his word is written in the old game's log and save, not in the new one's.

**The log word for word its twin's** (`twin.py`): four ways of leaving after another game is begun, by three officers (the captain has taken the deck; he has the general authority and a leave; the captain is below), each beside a twin who left alike and whose game goes on. Ten of the twelve logs are the same to the word, and so is the station's state. The two others are the `stand_down` with no note by an officer who has the deck: the twin is asked for his handing over first and is still at his station, and he whose game is over is let go. That is what the commit says it does.

**The station held over:** the scenes of VERDICT-55 and VERDICT-60 (held, words, others, the acts) run on this hash as they did; nothing raised, and every save opened by the three roads is the play's. Carried fault 563 is mended: an order given in the first second after the opening is answered alike by the checkpoint and by both replays (`test_end563.py`: no difference in any scene).

## The pair

Git joins them with no conflict. Six scenes (`pair.py`), each saved at its end and opened by the checkpoint and by both replays, all the same:

- **A kept station whose door has gone, a yes said to it, the game ended and begun again:** the leave is given once, for the model it is kept for, goes into the save, and is his when he is seated again, with all else he held (the captain had the deck, and keeps it).
- **The door gone and the captain goes below:** nobody has the deck; after the closing and the opening nothing has given it to anybody.
- **The captain's "No, wait" said with nobody there, after the opening:** the leave held over is taken back.
- **A yes said with nobody there, after the opening:** leave for nobody, though he had asked before the end.
- **The captain goes below while the deck is held over:** the line says that the officer of the watch has it, and the model has it again when it is seated.
- **The captain takes it back from below:** it does not come back.

## EDGE

The program started again from a save made while he sat, and he has the deck: his `stand_down` with no note is taken at once. In the game that goes on he is asked for the note first, since the next to have the deck may want it.

## The plants: a part taken out in turn

Twelve, on a1133bbe6, each against `test_session_kept.py` and `test_game_replaced.py` (`plants152.py`, `plants152.out.txt`): all twelve are red. None was planted in the five commits above it.

## WHAT RAN

Two workers, a time and a memory limit, `--slow` set. On the pair: `test_captains_leave_153.py`, `test_session_kept.py`, `test_game_replaced.py`, `test_kept_seat.py`, `test_last_word.py`: 571 passed with a1133bbe6, and 646 passed with 25efbcff9. Every scene named above was played on 25efbcff9 and on the pair, with the same outcome on both (`pair.py`: on the pair alone; the scenes of "The station held over" and fault 563: on a1133bbe6 alone; `sat_again.py`: on 25efbcff9 alone). No real client and no model was started.

## NOT CHECKED

The whole suite, on either; the door's own side and consent (the other reader has it); what was ruled of an earlier save (I saw it: he is seated unasked, with the deck that the save holds); a captain of another ship; the harbour's own ending of its session, except by the project's tests on the pair; the pair with any mend of VERDICT-63's must.
