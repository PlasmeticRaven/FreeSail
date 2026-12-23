**PASS.** No must, no should, two mays. My S1 and Y1 of the nineteenth are **met**, and the builder's correction of my Y1 is right: by my line alone, one whom a boat carried across in that second would have lost his leaving.

Read: b2abc2e4 against 2a98904c, run on the stage cbd4e475 (tree 95a6672a). Python 3.11, four cores, scratch copies; the tests' own stand-ins for models, no real one. TRIED = I ran it and saw it. READ = I read it and reasoned.

## What you asked

**a. S1: met, and the failed one's state is honest. TRIED**, by my own scene of the nineteenth: both ships' models leave for good in the broken second, and the act fails for one, each in turn.
- The other's leaving is made again, and it is gone and barred by both roads, saved and loaded twice over.
- The one that failed stands as gone and barred in the stopped game, never held. The fault's account names it and its station.
- In a later save the failed one is held again by transcripts, as the report now says. For the X's model it was so by the acts too; for ours the acts had it gone. The report speaks of the transcripts only (Y1 below).
- *The old single try put back:* **both** cases go red, not one. The second goes red because the account no longer names whose leaving failed. So the test is stricter than the builder tells.

**b. Can anybody but the station make those words? No, as far as I can find.**
- *The list of callers is whole. READ:* I went through every call of `stand_down(` on a station in the code, and every place that writes a leaving. All are on the builder's list. The kept reason is written in one place only.
- *TRIED, each with the reason "its own word" in the broken second:* the captain, the director, the ship, the world, the handover, the captor, the terminal and the MCP bridge. In each the station is held again in the loads, by both roads.
- *The one the builder had not tried. TRIED by the true road:* a director's seat held by a model, given up in the broken second by the world order "unseat: officer: its own word". The kept reason is "stood down by the director: its own word"; it is undone, and the model is held in both loads.
- *Another station's name. TRIED:* a watcher stood down with the giver written as "the officer of the watch" is held again. Each station is asked for its own name only. So a station of the same name on another ship is no danger: each model's leavings are in its own list (READ).

**A captain's station, "the captain". TRIED.** In one broken second a model captain of the X stood down of itself, and her officer was stood down by the captain's order. The captain's leaving is kept, and the officer is held again, by both roads. For her officer the names keep them apart. For the captain's own station it is the reason alone, "its own word" against "the captain's order", and that is enough, since the order's reason is fixed in the code and the player has no words in it.

**Can a station be named as one of the givers?** By the code that binds stations, yes: I bound one named "ship" by hand, and the ship's stand-down of it with the reason "its own word" was then taken for its own (TRIED). By anything a player, a scenario or a director can say, I found no way: every order that binds a station asks for a kind the ship has, and a voice is bound under a person's name (READ). So it is no fault now. The builder's own warning, about a new caller later, covers it.

**c. The carried officer: right. TRIED.** Landed and then stood down in the same second, he leaves under his station's name aboard the X. His leaving is kept at his own station at home, and the loads are the same as the stopped game. With the name "as the second left it" taken out, it is lost, and the builder's test goes red.

*Can the second name let in a leaving that was not his?* No (READ). Only his own model's leavings of that second are looked at. The man who holds the station of that name on either ship has a list of his own.

**d. The account that names the model: kept for whoever mends the game. READ.** It goes to the fault's file, beside the save, and where that cannot be written, to the window of the program that runs the game. I found no way from it to the page, nor to a model: what stations are told (`station_words`) and what a player is told have the ship's time and the file's place, and nothing of the account. The model's name is in the ship's log and the save already.

**e. The slow marks: exact. TRIED.** Fourteen cases in the file; eleven are left out of the fast run. Three stay in it: the lieutenant with the deck, and the two of another's stand-down. So something of the commit is in the fast tier: Y1's test is, S1's and the carried officer's are not.

**f. `named`, made before `_put_back`: safe.** It is made from the stations' harnesses alone. A harness cannot be made without a station, and the player's seat is kept apart and is not in the list. An emptied seat has no harness, and a boat's crew has one only where a model sits (READ). It came right with the launch, a visitor, a director and a captain in my scenes of the nineteenth, whose code takes the same list, and with the ones above here (TRIED).

## MAY

**Y1. One line of the report could be wider.** "A later save loaded by the transcripts has it held again": where the X's model was the one that failed, it was held again by the acts too. TRIED. Say "may have it held again".

**Y2. The second name, "as it is put back", is held by no test.** I took it out and nothing went red (TRIED). I also looked for a case that needs it: an officer who stands down at home and whose boat then lands. A station already let go is not carried, so the two names are then the same, and I found no case. It does no harm. Either leave it, or take it out.

## What ran

- `pytest --slow -n 2` on the stage: leaving_in_a_broken_second, clock_fault, stopped_saves, consent_promises: **114 passed, none failed**.
- The five new cases with each old form put back: the single try, 2 red; the giver read from `left.by`, 2 red; without the name as the second left it, 1 red; without the name as put back, none.

## Not checked

- The rest of the suite, both tiers, Windows.
- A true door, and a leaving through it while the second runs.
- The player's page itself, for (d): by reading only.
- Any real model, and any saved game of the owner's.
