439, f6bc02c7: NOT YET (one must, already with its builder; one should). 434's should, d2e75909: PASS. 433's must, 4bcec5c3: PASS (one should, on a test).

# Three commits, each by its own hash

Read and run at those hashes, Python 3.11, each run under a time limit, 2 test workers at most. The older saves were written by the older builds themselves. Every model in it is a script; no agent program or desktop client was started, and no model's API called. My scripts are in `away-37/`.

# 439, f6bc02c7: NOT YET

## MUST

**M1. A ship hove to by her captain's own order before the visit does not stay so.** (Sailed; sent as an early word.) In the piece's own scene:

| orders before the visit | 29c4e423 | f6bc02c7 |
|---|---|---|
| "steer south", "heave to" (starboard tack) | hove to | **a course shaped three minutes after she is hove to, taken; she wears and sails, some 15 miles off by three hours** |
| "wear ship", "heave to" | hove to | **the same** |
| "heave to" alone (the test's scene) | hove to at 20 h | **under way at 13.6 h** |

Whoever stands in does not know she was left hove to. The course is shaped at once and every hour, and only the refusal of it kept her; a course that goes by a wear is not refused. The cure is ruled: the stand-in is told, `carry_out` is left alone. Put to sleep near by, she is sailed off by the far captain on both builds alike.

## SHOULD

**S1. Two models with a claim on one ship, both aboard us: the marks go when either is let go.** (Run.) The X's captain is aboard us as she is taken; our officer, a model, has her as prize master, and then comes aboard us too. Her old captain's station is let go, and she is marked (not held, no stand-in) while our officer still has the station: her rules' captain then goes on as one nobody is over, free to trade and to end her voyage, till our officer is next told of (a pause, the coming home). The skip asks only the models aboard HER. It was so before this piece; it is this piece's line that asks. I did not sail it to a purse lost.
*Least mend, tried (`mend_two.py`):* ask every model of the game by its own post (`harnesses_of`, `own_post`); return where one is aboard her, or where the one speaking has been let go. The marks then stay with our officer. The seven tests pass.

## WHAT WAS ASKED

- **(a)** Awake, paused, silent, seated again there: she is stood in for; home with the deck, the stand-in is aside at once. At anchor in Falmouth, 26 hours: at her anchor, no order given, the voyage not ended. A trader's £6,000 after eight hours: £6,000. Hove to: M1.
- **(b)** Right where our prize master is aboard her: her old captain, paused or let go aboard us, marks nothing. S1 is the case it misses. The prize given back I did not get to the end of.
- **(c)** Nobody it should not touch, that I found: the lines are reached only by a visitor (read). The player as prize master keeps her: the orders given set the rules' captain aside.
- **(d)** Without the mend six of the seven fail; the seventh, of the ship taken, fails without the skip. **A pause not told (`station_paused` left false) is caught by none of these**; 4bcec5c3's own tests hold it at an opening.
- **(e) The moved test still protects what it did.** Fault 391 undone for a visitor: "aboard us" fails. Undone at home: "at home" fails. The orders are counted from the visit's beginning now, so the last line no longer shows an order given AFTER the letting go; `hers.commands`, asserted there, holds that.

# 434's SHOULD, d2e75909: PASS

- **(a), (b)** Files written by gate m8a itself as the X's captain left. My four of last time and eight new ones, each beside its own save: **all twelve taken.** Among the eight: a third ship gone from the sea before the save; one with no crew made; one with a captain of her own seated; the X followed; the X taken by us. Every wrong pair I could make of one seed, tick and count is refused. A ship the save has no log's end for is not asked about (read). I found no right file refused. One kind I did not make: a ship lost in the very second of the save.
- **(c) The third ship.** Two games alike but for an order aboard the Y: on ffecc705 each is taken as the other's; here both are refused.
- **(d)** Without the mend one of the four cases fails, as its builder says.

# 433's MUST, 4bcec5c3: PASS

- **(a)** Eighteen saves of m8a and of the trunk, nine scenes each: every held ship is marked as this build's play has her, one let go is left, every log is the log saved. The save my must was found on, followed for a day: 37 orders, in port by hour 12, not aground.
- **(b)** Eleven saves of a build before 439: two are moved, and rightly (a captain away, nobody standing in). One at home with the deck: not touched. The player's seat is not looked at (read). With 425's function in one save: each speaks of its own ship, once. In S1's state, a save of today's own build is spoken of ("an older build left it marked"): the marks it gives are right, the words are not; S1's mend ends it.
- **(c)** Without the commit the six scenes fail; the other two pass.

**SHOULD S2. The day's sail is no trial of this commit.** (Run.) On 1b6a4b21, without it, the day passes: the scene is marked as held by nobody, which the function already spoke of. *Least mend, tried:* mark her as the must had her, `seated, stand_in = True, False`. It then fails without the commit (nothing is said) and passes with it.

# FOR LATER

1. A captain who is ABOARD the prize as she is taken by a model of ours: paused or let go, that captain still marks her, by the at-home road, though our officer has the deck. The same on 29c4e423.

# WHAT RAN

- f6bc02c7: `test_captain_away`, `test_visitor_ashore`, `test_captain`, `test_between_hulls`, `test_door_follows`, slow ones too: 135 passed. Six plants.
- d2e75909: `test_checkpoint_of_a_ship`: 18 passed.
- 4bcec5c3: `test_captain_away_at_load`, `test_captain_not_told`, `test_nobody_commanding`: all passed (23), the day's sail among them.
- `ruff check` and `ruff format --check` clean on the Python files of each commit.

# NOT CHECKED

- The owner's saves, and the ships session's. The builder's 9,328 rows. The rest of the suite.
- The wider tests on `mend_hove.py` were stopped when the cure was ruled otherwise.
- 65d8d899, the cure of M1: read next, in its own verdict.
