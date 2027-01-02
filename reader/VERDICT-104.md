NOT YET for package 148's 08dde8daeff101a9503773cefa3ae06439ad90d0: two musts, both small. The guard, the second key and the two moved tests of truth 7-998 pass.

The officer's reader, by play, 2 January 2027, beside the trunk a6d52d2ef. Linux, Python 3.11. Scripted stand-ins at the API door and the chat door's bridge; no client and no model was started.

## MUST 1: HOISTED IN BY THE ORDER ITSELF, THE MODEL IS NOT STOOD DOWN (687)

A model sits at the launch's coxswain's, the launch lying close by her ship. The captain says `come alongside`, or `come aboard`, and is answered at once "The Amazon's launch hoisted in; her people aboard." Then:

| | here |
|---|---|
| the model | **not released, not told** |
| it asks `state`, at once and two minutes on | answered as before |
| it orders `steer north` | **"Helm ordered: steer N (0°)."**, in a hull out of the game |
| the director, a minute on | "The seat ends: ...; **its station was released.**" |

It is the fault 687 is to mend, whole, by both doors; only where she must first pull back to her ship is it mended.

- **Why:** `when_whole` does the thing at once where no second is being played. `release_done` asks it before the launch is out of `world.hulls`, and `stand_them_down` returns where she is in it. Within a second it is put off to the end, when she is out.
- **Its tests do not see it:** they all come back by pulling for a minute.
- **Least mend, tried by me** (`reader/hoisted-104/mend-tried.diff`): the call to `_stood_down_as_she_is_hoisted_in` after `world.hulls.pop`, no more. The model is then released, told "stood down by the world: the launch is hoisted in", gives no order, and its leaving for good is kept. A test should bring her in at once.

## MUST 2: A DOOR ON THE OWNER's KEY, ADMITTED UNDER NO BUDGET

The scene its builder had not run: the station is NOT the player's own. The player sits at the officer's post, is away in the launch, and the director orders `seat: ... as coxswain for 3 samples`. The order's answer says "a door that comes for it under that name is admitted under the budget, and the game stands the station down when the budget is spent." She is hoisted in, and the API door comes, naming `captain`.

| | trunk | here |
|---|---|---|
| it sits as | Captain Bowen | Captain Bowen |
| told | "Admitted under the director's seat: 3 samples on the owner's key." | nothing of a budget |
| samples it was given | 4, then stood down, the budget spent | **16, and going on when I stopped** |
| the seat | ended | still held, no door admitted |

- It is worse than the trunk, it makes the order's answer untrue, and it spends the owner's money. By the ruling of 1 January a door on the owner's key is not let in outside its seat's budget.
- **Least mend:** in `Desk.station`, where `seat_gone_with_her_boat` is so, refuse an API door whosever the station is. "This station is held by the player" would be untrue there, and the words of the kept seat speak of a session that dropped: **the words are yours or the owner's to give.** I have not built it.

## WHAT IS RIGHT

**THE GUARD.** With the seat standing and no door come, I asked by both doors under five names and four ships, forty ways. `captain` and `the captain`: refused, "This station is held by the player." The rest: refused in the trunk's words, or seated where they say (`officer`). Nobody sat at the ship's captain's.

**STOOD DOWN IN THE RUN** (she pulls back): standing by, paused, a word waiting, by both doors, and its turn open, by the API door. Released in that second; told "The station is released: stood down by the world: the launch is hoisted in. ..." each time it asks, and nothing else; the director's line once, a minute on.

**ITS OWN LEAVING STANDS:** after that, for good or not, it is "kept as your own withdrawal". For good, it is not seated again; else it is asked first. Nothing is called a parting.

**SAVES** of all those, and after a leaving: by checkpoint and by acts as played: logs, seats, the director's lines, stations, the leavings and who may sit. By transcript, and as another build's save, the ship's log parts at the hoisting-in, on the line you numbered 705; the leavings and who may sit are right there too.

**THE LAUNCH MANNED A SECOND TIME** has the same id: the old seat is her coxswain's again, and its door sits there under its budget. Right.

**THE TWO TESTS OF 7-998: I PASS BOTH BY NAME.** What they protected is asserted still, and I have it by play: a leaving after the boat is gone is kept and held to, by every road, and called no parting.

## THE PLAYER's OWN STATION: TWO ROADS LEFT, BOTH THE TRUNK's

I do not hold the hash for them. By the trunk's rule a model with no seat may take command from a chat, and a door with no seat started by hand is let in the same. But you asked for any road, and both begin at the launch:
- **Stood down, and its door comes again.** For the minute till its seat ends it is refused. After that the same model, by the same name `captain`, is seated as Captain Bowen, by the API door too, with no budget.
- **Asked at the launch, answering after she is in.** A model with no seat is asked for "the captain" in a game said as "the Amazon's launch". Its yes, given after she is hoisted in, seats it as Captain Bowen in command of the frigate: **it said yes to one station and was given another.** The same on the trunk. It wants a number.

## SHOULDS

- The old lines of 7-998 were the only ones of a model still HELD in a hull that is gone when it leaves. A boat lost or taken leaves one so still, by your own list: one such case should be kept in the test.
- The seat of no door, after she is in: `seat: ... as captain` is refused for "a director's seat at captain of Amazon already", which there is none of. The report has the seat standing as left.

## WHAT RAN

`told.py`, `at_once.py`, `doors.py`, `asked.py`, `consent.py`, `post.py`, `unpaid.py` in `reader/hoisted-104/`. The four files nearest (`test_boat_hoisted_in_with_a_model_seated.py`, `test_ship_not_there.py`, `test_clock_fault.py`, `test_seat_at_one_name_on_two_hulls.py`), slow ones in, on the hash: 177 passed, 1 its own skip. With my mend: the same.

## NOT CHECKED

The second key by play (I have no scene of it either); the harbour's own sessions and a command-line agent's seat (the door's reader's); a boat lost, taken or towed with a model in her; a launch that tows with a model her coxswain; an older build's save opened; the suite, plants, Windows.
