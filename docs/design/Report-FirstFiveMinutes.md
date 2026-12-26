# The first five minutes: an order of the player's is the player's hand

The ships session, 26 December 2026. Carried fault 488, standard case 20 (nudges 789, 790 and 793). One
commit above the anchoring's (`Report-ConsortAtAnchor.md`).

**What was played.** In `encounter`, whose ship has an intent, "steer north" at 30 s and "take in the
topgallants" at 50; at 300, "By the captain, keeping station: shaping a course for 49 53.7 n 5 26.7 w".
Twelve shipped scenarios give the ship an intent.

**Why.** `Captain.player_hand` (package 40c) put him aside at an order only when he had a state, and he
has none till his first judgement, five minutes after he is made. It was so that the scenario's own
opening orders, which a replay gives again, should be no hand to him.

**Now.** The opening orders are known by their count (`World.begun_with`, written by `scenarios.begin`);
every order after them is the player's from the first second. He says so in the words the game had:
"Captain Bowen stands aside at your order ('steer north'); the deck is yours; 'captain: carry on' gives
her back to him." Said once, whatever is ordered after.

- `captain: carry on` was itself an order that put him aside again, unseen till now for want of a state:
  it is the word that gives her back, and no hand.
- The same held for the minute after a `carry on`, before he judged: an order there counts now too.

**Said at the opening,** one line, in a ship with an intent: "Captain Bowen has the ship, to keep the
station off the Lizard within 10 miles; any order of yours takes her from him, and 'captain: carry on'
gives her back." In `convoy`: "..., to convoy the trade from Falmouth to the Start; ..."; in
`prize-home`: "..., bound for Falmouth; ...". It says his errand, in the scenario's words: at the opening
he has not looked about him and is doing nothing yet.

**Saves.** A save keeps the count as `begun_with`. One without it, of any build before, is played by the
rule it had, and has no opening line. Tried on one game of `encounter` ("steer north" at 30 s, sailed to
430): its save opens to the same log, digest for digest, the captain aside; the same save with the count
taken out is replayed with the captain taking her at the fifth minute, as that build played it.

**Tests:** `tests/test_first_five_minutes.py`, seven.
