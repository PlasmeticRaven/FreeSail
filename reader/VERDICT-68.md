PASS for `76f915597bbd624187c8362e21d4b948eee0d984` (package 148's long line, the successor of 0baa27271), from the officer's side: no must. TWO SMALL SHOULDS, one of them a test alone. VERDICT-61's two musts, its two shoulds and its edge are righted.

First reader, 1 January 2027, the four commits above `0baa27271`. Scripts: `reader/long-line-68/`, and the scenes of `reader/long-line-61/` run again. Stand-ins and made-up models only; no real command-line program started, no model's API called.

## VERDICT-61, by my own scenes

- **Must 1, `unseat` said twice:** cured. By a seated director's own tool, in one reply and in two, in the same words and with another reason; and by the owner's road. The second order waits with the first, the director is told the same, and the station is told in the owner's sentence and writes its word. It is stood down once, for the first order's reason.
- **Must 2, fault 591** (one order twice in a second, done and then refused): cured. `seat:` twice keeps its seat, `seat again:` twice keeps its number and its count; by the transcript and by the acts, to the play's log.
- **Fault 592:** whole by it. A refused `seat:` and `seat again:` (one there already; the seats at once spent) replay in the play's own words, by both roads, to the play's log. Theirs is more than my mend, which kept the outcomes without their words.
- **Should 1, the spent seat:** stood down when its last word is done, the clock held, at 2 samples of 2; no turn after it. Its own input replays by both roads.
- **Should 2, the purse:** six orders, ONE session more. So too where the seat is left 3 or 12 minutes between the orders, long enough for the book; and for a seat never admitted.
- **The edge, the owner's exit in the wait:** told in the owner's exit sentence, not asked twice, and the order is not given.

## What is new, tried besides

- **Fifteen plays** (`test_wait.py`: the order once, twice, and in other words; then the station has its word, leaves by its own, the owner runs the game on, runs it on and then it has its word, or ends the game): at the end the play and both replays agree in the log, the director's log and the seats, but for the should below.
- **The owner's clock** (`test_wait_load.py`, twelve): after the wait it is as he last set it; where he has set nothing it is as it was before.
- **Older saves:** one made on the trunk and one on 0baa27271, with seats given, dropped and started again, open by the checkpoint and replay by both roads to their own logs. What differs in them is the seats' own bookkeeping. A seat started once under 0baa27271 is given one start more here, since the older save has no mark of it: an edge.

## SHOULD 1. A game saved while a seated director's order waits, opened without its checkpoint, has the station stood down

Seen (`test_wait.py`, `test_wait_load.py`): the director gives `unseat`, the order is held for the last word, and the game is saved then. With the checkpoint beside the save it opens as it was, and by the acts too. By the transcript, which is the road this build takes for its own save when the checkpoint is gone, the order is given where it was said: the station is released and the seat is gone. The loader says that the replay parted, so nobody is misled. It is the same after the owner has run the game on in the wait, for as long as the order is unanswered.

It was so at 0baa27271 and I did not see it. It is the fault the builder found beneath my first must, in its last place: an order that waits has no trace in the save until it ends. Least mend, not tried: the save says which orders wait, and a replay holds them and gives nothing. Behind the line will do: it wants a save within the five minutes and the checkpoint lost.

## The two changed tests

- `test_a_seat_whose_budget_is_spent_is_told_so_and_has_its_last_word_before_the_look...` (`test_directors_last_word.py`): protects what it did (told, writes, not asked twice, replays), and more: stood down in that second, the clock as it ran, and by both roads where it was one.
- `test_a_held_seat_is_given_a_number_no_session_had...` (`test_seat_again.py`): the same, with the one new key named exactly.

## The plants

Thirteen (`plants.py`, `plants.out.txt`), against the two new files and the two changed: twelve are red.

**SHOULD 2, a test.** Green: "once since a session LAST JOINED" made "once and never again". The builder's test leaves the seat two minutes, so that it goes by the book, which does not ask. By my scene (`test_joined_then_at_once.py`) the code is right: started again once, that session joins and drops, and the order given at once, the seat still held, is done; with the plant in it is refused. Wanted: that order given at once.

## WHAT RAN

Two workers, a time and a memory limit, `--slow` set: the two new files, `test_directors_last_word.py`, `test_seat_again.py`, `test_seat_taken_again.py`, `test_director_door.py`, `test_unseat_replays_by_acts.py`, `test_held_call_reached.py`: 158 passed. Ruff on the changed files: clean.

## NOT CHECKED

The whole suite and the builder's 1,389; the join with package 152's line; two ships' captains under one `unseat`; a voice held again; the door's side and consent; a real client, a browser.
