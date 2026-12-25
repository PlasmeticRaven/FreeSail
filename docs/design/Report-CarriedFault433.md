# Carried fault 433: a captain seated again, and her rules' captain not told, in an older checkpoint

25 December 2026, package 138. One commit above carried fault 425's (7deb8803), and its other half.

**The fault.** A model captain stands down and another is seated in the same station, and has given no order yet. An older build did not tell her rules' captain, who went on as if nobody were there: in port he bought forty-seven tons of tin with that captain's purse, £6,000 to £360 in 25 minutes. Carried fault 381 mended that where the captain is seated. A checkpoint an older build wrote between the seating and the first order has the mark still, and the game opened from it was spent the same way.

**What is done** (`movement.with_a_captain_at_load`, called by `replay.load_report` as a checkpoint is opened, after 425's). Where a model has a ship's captain's station for its post, and her rules' captain is marked as held by nobody, he is told as he is at a seating (`Harness._sync_captain`).

**The marks cannot tell this from a station let go, and the seats can.** Where the station was let go and her rules' captain rightly has her, the three marks are the same. So the marks are not asked: a seat that is not let go, whose post is that ship's captain's, is the whole of the question. No state was found in which it cannot be told.

**Not touched:** a ship whose station was let go, or was never held; one with only her officer held; one seated by this build; and the player's own seat as a prize's captain, which marks the rules' captain in no build. A model that has a prize is told of, as this build tells of it when it goes into her.

**What the player is told:** "The Speedwell's captain's station is held, and an older build left it marked as held by nobody, so that the rules-based captain went on with her business. He stands in now till the first order, and neither trades nor sails her from port." If the captain has the deck: "He stands aside now." Of a rules' captain with no intent, who had no business: "It is marked as held now." Her log says nothing, as with 425.

**What it does not do.** What was bought before the save is bought.

Truth 7-1129, `tests/test_captain_not_told.py`.
