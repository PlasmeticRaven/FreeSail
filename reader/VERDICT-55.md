NOT YET for `df1ed2b95` (package 148, carried fault 526, pieces 1 and 2: `seat again:`): TWO MUSTS.

First reader, 1 January 2027. Merge base with the trunk `ce3d50fe6`. Scripts, the tried mend and the outputs: `reader/seat-again-55/`. No real command-line program was started, no model's API called: stand-ins and made-up models only.

## MUST 1. A seat left by the model's own word, or stood down by the captain, is started again, and the director is offered it

The rule "a station left by the model's own word, or stood down, is not kept" is asked in one place, `seats.enforce`, once a minute of the game's clock. `seats.again` itself never asks it. Two roads:

**(a) The held seat, before the minute's look** (`test_word_ends.py`, in the harbour). A seat admitted; the model calls `opt_out` "I do not want this", or `stand_down` "I would rather not go on", or the captain says "stand down the watcher"; the clock is held and the session ends. All three times the harbour tells the director "'seat again: watcher' has a fresh session started for this same seat", the order is `done`, and a second session starts for that model. After `stand_down` and after the captain's word it is put in the station with no consent conversation; after `opt_out` the consent is asked anew. While the clock is held this stands as long as it is held. One minute of game later the order is refused rightly, which is why the builder's test is green: it turns the clock 120 s first.

**(b) The seat in the book** (`book.py`, `leaves_later`). A seat drops and is kept; the same model is then seated there by the owner at a chat door, and leaves by `opt_out` or `stand_down`, or the captain stands it down; two minutes pass. The budget line still says "yours to start again as it stood", and the order is `done`. Here no held clock is needed.

**Least mend, tried** (`mend-tried.diff`): one predicate (admitted, the station released, the same model there, the last leaving not a door's) asked in `again` for the held seat and the kept one alike, and in `Harbour._again_words`. With it all the scenes are refused and nothing starts. My diff does not mend the budget line of road (b): that wants the same question, or the book's entry dropped when the station is left by a word. Tests wanted: the three scenes with the clock held, and road (b).

## MUST 2. A seat held again after a drop ends at the next minute of the game, before its session can come

The seat comes back from the book with its `admitted`, and its station is still released. `enforce` reads that as "admitted, its station was released" and ends it at once, back into the book.

Seen in the harbour (`test_minute_harbour.py`): admitted, the bridge closed, two minutes; `seat again: watcher` is `done`, session 2 starts; the clock runs 60 s (the same at 120 s). The seat is in the book again, the harbour has stopped session 2, and its bridge is answered "This launch has no matching station in this game". The director was told only that the session was started. With the clock held it works, and every test of it holds the clock between the order and the door. A minute of game is a minute at true time and a second at sixty times, so with the clock running the order for a dropped seat mostly does nothing. A plain `seat:` waits for its door.

Seen also at the desk with the API door's seat (`minute.py`): a door that comes after that minute takes the station with NO budget (no word of the seat in its seating), so its samples on the owner's key are counted by nothing. That was a door started by hand; the harbour's own API door I did not try.

**Least mend, tried** (same diff): the seat keeps how many leavings its station had at the order, and `enforce` lets it wait while that number is unchanged. The new session then comes to its station after 60, 120 and 600 s, "Taken again ... 5 of 10 samples used". Test wanted: the clock turned 120 s between the order and the session's coming.

With the whole diff, `test_seat_again.py`, `test_seat_taken_again.py`, `test_director_door.py` and my three scenes: 85 passed.

## SHOULDS

1. **The budget line offers a spent seat.** A seat whose door drops at 10 of 10 samples is said "yours to start again as it stood", and the order is then refused as spent. Least mend: a spent seat is not put in the book.
2. **Three plants stay green**: a spent seat not refused; the free station not asked; another model's drop kept. The code is right in the first two (I saw both refusals by hand, in `book.py`); no test holds it. For the third I have no scene of my own.

## What was asked

**1. Consent.**
- A no on record: refused. The record gone: refused (API door's seat; the second command-line door has its own rule for no record, which I did not try with this order).
- Left for good at the seat's station: once the minute has looked, `seat again` is refused, and a plain `seat:` starts no session. I did not try `seat again` after a leaving for good at ANOTHER station. After `opt_out` at another station the order is `done`, and the door is given the consent question first.
- Stood down or left by its own word: MUST 1. `unseat:` by the director: nothing left to start.
- Another model at the station: refused, and after that model has left the samples are still counted rightly (4 before, 5 at the taking, stood down at 10).
- Two sessions for one station: none seen. The order twice in one tick, or given while the readiness is asked, starts one session, of the later number. Beside a running session the director's tool refuses; the World's order alone takes it, stops the old one and starts one.
- What the model is told at the second start is true: "for 20 samples counted on from where the seat stood (1 of 20 samples used so far)". Its yes on record is not asked again. The rest of the brief I compared only in the sentences about the director, the seat and the budget.

**2. The grant.** Ten drops and orders in hours and five in samples: the line is true after each, one seat of the voyage counted, and it ends at the budget. The seats at once are asked. The one thing without a limit: see the second edge.

**3. The shared core.** Holds.
- Two saves made on `ce3d50fe6` (an API seat dropped, one held and admitted, a command-line seat waiting; in one, a door gone and come again twice, so admitted twice): opened on the hash by the checkpoint, by the transcript and by the acts, with the same log digest, seats and director's log. The checkpoint without the two fields opens with 0 and an empty book; by the transcript and by the acts the book is filled with the dropped seat.
- Two saves made on the hash with `seat again` in them (held twice, from the book once; taken again at once, and after a minute): the same by all three roads. The trunk refuses such a save in words.
- The register: no test names the two fields, nor did any name `director_seats_made`. The guards go by classes and stores, and both files are green.

**4.** No real program: none started.

## EDGES (hold nothing)

- As ruled, a session the owner stopped from the page is kept: not tried, not counted.
- A command-line seat never admitted can be started again without end: six orders, seven sessions, one seat counted, "no door yet" each time. No sample of the game is spent, but each start costs the owner's key its opening.
- The hours of a seat held over a reload run on with no session there (0.2 of 2 hours, then 1.7 after an hour and a half), until it is stood down as spent. The ruling for a kept seat is the hours its session had; a word of yours on whether the held one is the same.
- The director cannot give up a seat in the book: `unseat:` says it holds none.

## WHAT RAN

Two workers, a time and a memory limit, `--slow` set.
- On the hash: `test_checkpoint_rulings.py`, `test_extra_stores.py`, `test_seat_again.py`, `test_seat_taken_again.py`, `test_director_door.py`, `test_outside_door.py`: 183 run, 182 passed, 1 failed (`test_outside_door.py`, the picture left on the disk, truth 7-996). That one fails the same on `ce3d50fe6`: not this hash's.
- Nineteen plants against the two `seat again` files: sixteen red, three green (above).
- Ruff on the changed files: clean.

## NOT CHECKED

- The whole suite; the builder's 820.
- The harbour's own API door started for a seat held again; a voice held again. (A captain's seat on another ship, dropped and held again at once, I did try: right, 3 of 10, then 4.)
- The words to the director when the owner turns a door's seats on or off, the first door's tick box and the page's card: read, not tried.
- A real client, a browser, a long game.
