NOT YET for package 151's 379fea5fa5f9880ea36c2ac2d3d918bc8dbd16c2 (the third bundle: 657, 216, 656), on the stations' side: one must, in 216. The bell (657) and the boat's replay (656) pass.

The officer's reader, by play, 2 January 2027, beside 3fe2f88ea ("before"), on which the bundle stands. Linux, Python 3.11. The models are scripted stand-ins; no client and no model was started. The load of older saves is the door's reader's.

## THE MUST: A MODEL WHOSE SHIP IS BILGED ASHORE IS TOLD THAT SHE HAS GONE DOWN

**By orders alone** (`boat-bell-89/lost.py ashore`): the Nancy's captain, a model's, steers her on to the Manacles at 601 seconds. At 2,814 her own log says: "She has bilged on the ground and filled: the water is up to the lower deck and **she is lost where she lies**." Six seconds later her captain and her officer are both told: "stood down by the world: **the Nancy has gone down**."

- **It is not so,** and it is the last thing those models are told. The owner's word was for a ship that has gone down. The same function's rule for the game's first ship leaves one aground out ("aground she is a wreck there still"); another ship reaches it with no such look.
- **Before,** they were told nothing and held for good: that they are let go is right, and only the reason is wrong.
- **Least mend: one look at `extra["aground"]` in `_stations_end_with_her`, and a reason that is true there. That reason is a sentence told to a model, so it is the owner's;** the game's own words are "she is lost where she lies". Leaving such a ship's stations held, as before, would be worse for them than the wrong word.
- **The lead's to weigh:** our own log already says of the same ship "A merchant brig has gone down; her people are in the water and her boats", before and here. If the owner lets the one reason stand for a ship bilged too, I have no must.

## 1. 657, THE BELL IN A BOAT: PASS

| the station in a boat | woken |
|---|---|
| stands by until six bells, a captain's and an officer's | once, in the bell's own second; not at five bells, nor after |
| five bells, then six | at each, once |
| a wait for an event that does not come | at eight bells, "and a notable event has not come", as aboard |
| waits for an urgent event | at no other bell |
| hoisted in before the bell, or a second before it | once, by the ship's bell |
| hoisted in just after the bell | once, in the boat; not again aboard |
| swamped before it | not at all: he is drowned, and his station ended with that |
| his ship sinks and he is in her boat | his station goes on |

- **Aboard:** each scene I ran on both trees is the same on both.
- **Saves** before the bell, on it, after it and after a second one, by checkpoint, transcript, acts and as another build's: logs and stations as played. This is the builder's "not tested".
- **The cost:** one to two millionths of a second a tick for each station standing by, whatever it waits for; a second of the game takes some three thousandths. Nothing at all is asked for a station not standing by.

## 2. 216, THE SHIP THAT TRULY GOES DOWN

- **Letter for letter, once.** Her log: "The captain stood down by the world: the Nancy has gone down. The station is released and may be taken again. The game is saved." At the API door and at the chat door: "The station is released: stood down by the world: the Nancy has gone down. The game is saved; nothing more is asked of you here." I found no other word. Her officer is told the same; our own officer's station is untouched. A director's seat there ends at the same minute.
- **Saves after it:** as played by every road. (After the wreck the transcript's replay parts, on both trees alike: not this bundle's.)
- **The two `try`s.** An error in the standing down stops the clock, and it says so: a fault in the game, nothing the player did, and "save" keeps the last whole second. That save opens with her stations held again. Where the error comes back each time, the game cannot pass that second. I made the error by hand and know of none in play. A full disk is not one at the desk's doors, by reading: its saver tells the owner and goes on.

## 3. 656, THE REPLAY WITH HIM IN A BOAT: PASS

He in the launch and our officer aboard; the officer in the launch and he aboard; both in the launch; the officer waked there by a bell. By every road the logs are the play's and every station is handed back. Before, by the acts, with him in the launch, the stations left aboard stayed the replay's.

## SHOULD

- **A bell struck while the model's answer is on its way does not wake it in a boat.** Asked before five bells, it answers thirty seconds after them "stand by until five bells". Aboard it is woken at once: "five bells, which came at ... while your call was on its way". In the boat it waits for the next five bells, four hours on. `_in_flight` reads the log alone.

## WHAT RAN

`bell.py`, `hoisted.py`, `sunk.py`, `lost.py`, `his_boat.py` in `reader/boat-bell-89/`. In `sunk.py`, and in `lost.py deep`, her end is by my hand. Tests on the hash: the bundle's three files, `test_first_hull_gone.py` and `test_boat_of_a_ship_that_is_gone.py`, 35 passed.

## NOT CHECKED

Older saves (the door's reader's); a prize of ours or a visitor's station in a ship that goes down; the player aboard another ship as she sinks; a boat hoisted in by the crew's own pull while he stands by (I called the game's own hoisting); the suite, plants, Windows.
