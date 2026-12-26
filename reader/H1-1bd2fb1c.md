# H1 mended, 1bd2fb1c: a reading by play

*Player A, 26 December 2026, 12:53 to 13:00 UTC. By rule 10. Read after `reader/H1-7d2556ae.md`, whose two musts it answers.*

## Verdict: PASS. No must stands; nothing found worse than 7d2556ae or the trunk.

**Must 1, case 8, the second man of a post: MENDED.** Mr Morris went ashore "with Mr Morris" in the log, "came aboard from the boat", and `send for` found him, in every road played: alone on a second errand; with Mr Ward refused behind him; twice running; in one boat with Mr Ward; and in both of player B's own scripts at Falmouth, where he was lost before. Mr Ward, refused, stayed where he was.

**Must 2, cases 2 and 15, the boat's words: MENDED.** The Raven's captain, going down into his boat from the Amazon's deck, is told "'come aboard' takes you back to the Raven", and it did. Our own captain, leaving the Raven, is told the Amazon.

**The two new tests with the mends out: both fail, and rightly.** With `dealings.py` and `boats.py` put back as at 7d2556ae, the second man's test fails at "('masters_mate_2', 'Where is Mr Morris: Mr Morris, in the boat.')" and the visiting captain's at "takes you back to the Amazon". No other test of `test_standard_cases_people.py` failed. With the mends in, `test_standard_cases_people.py`, `test_people_places.py` and `test_boat_command.py` pass whole, 25 tests.

**The rest of the delta, tried.** `tell Mr Pearce to shorten sail`, with him in the Raven: "Mr Pearce is aboard the Raven, and you are on the quarterdeck: he is out of hail". In a boat, `where is Captain Bowen` says "in the stern sheets, and has her", the coxswain "at the yoke lines", and `send for` is refused in good words. My cases 3, 4, 6, 15 and 16 play as they did on 7d2556ae.

## Edges, one line each

- `tell Mr Pearce to shorten sail` while he is in the boat between the ships is taken as said to the officer of the watch, as though he were aboard.
- Under the lug to windward a seated captain was still not home 16 minutes after `come alongside`, as on 7d2556ae.

## How it was played

The console through a pty; the stations by the game's STAND-IN. Scripts in `reader/play/` (new: `case01d`, `case08g`); what this hash said in `reader/play/out-h1b/`. Not played: the browser page, night, a second man of any post but Mr Morris (the frigate has no other), saves again on this hash.
