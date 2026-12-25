FAIL, on two musts, both in the line the sixth draws (your question 3). My must on the fifth is closed. My two shoulds are built and held by tests. The old save opens well. But a visitor still has her captain's voice by the books, and from the quay by a good many orders more.

The thirteenth reading, 25 December 2026: the code of f88509f7 (carried fault 303's sixth commit, with fault 343), read on the stage `claude/trial-9` at 8e9589ca. SAILED, RUN and READ are said of each thing. "Sailed" is by typed lines on the page's own road, with the player's captain visiting the frigate Lynx in Carrick Road.

## FINDINGS

**M1, a must. The books are a door with no line across it.** SAILED, aboard her and again from the quay.

- `standing order "w": every glass then weigh` is refused him, in good words.
- `draft a book "n": standing order "w": every glass then weigh`, and then `post the book "n"`, are both done. The log says "Captain Pope posted the sheet". Pope is her captain, and wrote nothing.
- The order stands in her book as the captain's. At the half-hour she weighs. She is then under way for Brest.
- *Where:* `freesail/orders/__init__.py`, at `if books.recognises(text)`: `_refuse_a_captive` is called there and `_refuse_a_visitor` is not. And `_who` in `freesail/world/books.py` gives every "captain" her captain's name, so a harmless note of the visitor's is signed by her captain too.
- *A visiting model has a narrower way through the same door.* SAILED: her own captain had told the officer "to weigh" before the visit. Aboard the other ship that officer posted the sheet, and it was entered there "by the first lieutenant". With no such word given before, the post was refused.
- *Tried in a throwaway copy:* the visitor's refusal at that place, for `draft`, `post` and `give`. The draft and the post were refused, her book stayed empty and she stayed at anchor. tests/test_visitor_ashore.py: 19 passed. That refuses him a note of his own as well. If he is to keep notes, `_who` wants mending instead for the draft.

**M2, a must. From the quay, whatever is not "of the deck" is still her captain's.** SAILED. He came ashore from the Lynx, and typed:

| typed on the quay | what was done |
|---|---|
| `buy 2 tons of tin` (at the market) | bought for the Lynx, £240 out of HER purse |
| `enter five men` | five men entered for her, at her cost |
| `take in 5 tons of water` | demanded for her, at her cost |
| `short allowance` | her people put on half allowance; "the people take it sullenly" |
| `cut the boat adrift` | her launch lost |
| `set the reckoning to 40 N 5 W` | her reckoning set there, "by the captain's order" |
| `heave the lead`, `heave the log`, `take a fix` | done aboard her |

- I put £500 in her purse for the first three; with an empty purse they are refused for want of money only.
- *Why:* `movement.check` asks whether he is a visitor only where he is aboard. Ashore, it refuses the deck's orders, and `send the boat` and `send for`, and lets the rest by.
- READ, not sailed: the pilot's orders (`let the pilot take her out`), the prize's and the fishing's go the same road. They were refused me only because there was no pilot, no prize and no gear.
- Aboard her, all of these are refused.
- *If it was so before the sixth* (I think it was: the sixth only adds refusals; READ), it is still what your ruling of 24 December forbids, and the new words on the quay say that he gives no order of her deck.

**S1, a should. Three ways of speaking still wear her captain's name.** SAILED.

- `tell the officer of the watch to set the royals`, aboard her with nobody at that station: "The captain to the officer of the watch", and kept in the journal as "The captain's word". Whoever takes the station is handed it. It was no leave when I asked. The new `_visitor_speaking` is reached only below that branch of `stations.handle`.
- `ask the officer ...`, with a model there: the model is told that it is "a question from the captain".
- `say ...` from the quay: "The captain, on the quarterdeck: ...". He is ashore.

**S2, a should. The new test does not hold every door it closes.** RUN. The refusal at `belay "q"` (a standing order by its bare name) can be taken out and all three cases pass. It does refuse in play (SAILED). A line for it in `HER_CAPTAINS` wants a rule of that name in her book first. The books, and the orders of M2, want lines there too.

**Y1, a may.** The load brings home the player's man. The other half of the old exchange, her captain, is left standing on the quay at Falmouth. SAILED. Nothing says so.

**Y2, a may.** `read the standing orders from <book>` aboard her enters nothing, which is right, and then says "Read 7 standing orders". SAILED.

## YOUR FOUR QUESTIONS

**1. The must on the fifth: CLOSED.** Home by his own ship's boat, he has his own ship's prompt; she that sailed takes nothing from him. The model has its own station again. Two tests hold it:

- `test_the_ship_he_visited_gone_his_own_ships_boat_brings_him_off`. With the mend taken out it fails, and "where am i" says "aboard the Lynx", as before. With only the player's half taken out it fails too.
- `test_a_model_home_by_its_own_ships_boat_has_its_own_station`. With the model's half taken out it fails.

**2. The two shoulds: BUILT, each with its test.**

- `come aboard` asks his own ship where the other can send no boat: `test_her_boat_lost_his_own_ships_brings_him_off`. Planted, it fails.
- The man in no boat: `test_a_man_an_older_build_left_in_no_boat_is_aboard_his_ship_when_the_save_is_opened`. Planted, it fails; and it fails if the look for a boat that has him is taken out.

**3. The line: SEVERAL PLACES, NOT ONE.** READ, then put to every verb in the vocabulary but the free lines and the moves of his own body, aboard and on the quay, for the player and for a visiting model (SAILED).

- Every door comes to `orders.handle`: the typed prompt, a model's `submit_order`, a book read from a file.
- Inside it the line is drawn in six branches: four by `_refuse_a_visitor` (`captain: carry on`; the standing order; the book by its bare name; the stations' sentences), and two by `movement.check` (the signals; all the rest). Each branch must remember it. The books' branch did not.
- One place would be surer: ask at the head of `handle` whether he is a visitor, and let by a short list of what is his own.
- Held, as they should be: her book, the deck given and taken, leave given and taken back, stations stood down and resumed, `captain: carry on`, her colours, her private signal and her lights. Hail and signal are his.
- *The model's tools* pass a second line first, the visitor's domain, and it stands well: aboard and ashore I found nothing through it but the sheet of M1.
- *The director's `person:`* moves a man by `put_aboard` and gives no order at this prompt. READ only; I did not play it.

**4. The three lines of `replay.py`: RIGHT.** SAILED, with a save made by an older build (the trial tree 5aa66fce) in which the player was "in the boat" and no boat had him.

- Opened now, he is on his own quarterdeck, the prompt is his own ship's, and the load says what it did. He went below, came up, went ashore and came off again.
- Saved again and opened again, nothing more is said and the log's digest is the same.
- It is done for a checkpoint only. Without one the game is replayed under this build's rules, and the load says where the replay parts, as it did before.
- Does it take a man who IS in a boat? I asked it every half-minute through a visit, two landings, two fetchings, a waterman and the boat pulled as a vessel: 643 times, 295 of them with somebody in a boat. It took nobody wrongly.

## WHAT I RAN

- tests/test_visitor_ashore.py, tests/test_boat_names.py, tests/test_between_hulls.py, with the slow ones, two workers: 67 passed in 12 minutes.
- Twelve plants, each in a throwaway copy put back after: eleven failed their test as they should; the bare name in the book (S2) did not.

## NOT CHECKED

- The commits of 318, and the station as its ship's post: others have them.
- The player at a seat of his own (not the captain's) while visiting.
- A visitor with a pilot, a prize, or in a fishing vessel.
- Pinned days, and any other test file.
- The old save opened under Windows.
