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

**Said at the opening,** one line, in a ship with an intent: "The ship is sailed for you, to keep the
station off the Lizard within 10 miles. Any order of yours takes her in your own hand, and 'captain: carry
on' has her sailed for you again." In `convoy`: "..., to convoy the trade from Falmouth to the Start. ...";
in `prize-home`: "..., bound for Falmouth. ...". It says the errand, in the scenario's words: at the
opening he has not looked about him and is doing nothing yet. It was said first of Captain Bowen, who is
the player's own person (the play reader: "the line has me taking my own ship from myself"); the words at
his standing aside have the same two men in them, and are left. Not said at a seat that has her not: an
officer's order is refused, and does not take her. Nor in any ship's log but the player's own (the
officer's reader: in `captive` it stood in the captor's, where no order of the player's takes her).

**His own comings and goings are no hand on her** (truth 7-621's second game). "Go below", "go to the
gunroom", "go aloft" and "send for the master" put her captain aside, and nobody sailed her: so on the trunk
after five minutes, and with this mend from the first second. No order of the ship's now, as eating, drinking
and a word said were not (`HIS_OWN_GOINGS`, `core/world.py`).

**She is the player's, and nobody steers after.** In `dispatches-falmouth`, which begins in narrow water,
one order in the first minute and no other puts her ashore; "Land ahead ...: she is standing into it" is
called to the player's deck eight and a half and twelve minutes before she touched, in two seeds, and
"Land close ahead, a cable!" after it.

**Saves.** A save keeps the count as `begun_with`. One without it, of any build before, is played by the
rule it had, and has no opening line. Tried on one game of `encounter` ("steer north" at 30 s, sailed to
430): its save opens to the same log, digest for digest, the captain aside; the same save with the count
taken out is replayed with the captain taking her at the fifth minute, as that build played it.

**Tests:** `tests/test_first_five_minutes.py`, thirteen.
