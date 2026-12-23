# Carried fault 302: a model that leaves in a second that then breaks (23 December 2026)

**What was wrong.** The guard takes a broken second out of the game's record. A model that left in that second, by its own word, had its leaving taken out with the rest. The station said "released" for as long as the stopped game stood; but every later save of it, loaded, had the station held again, and a model that had left for good was barred from nothing. It was so on every ship and by both roads. Found by the two readers of the ships' saves.

**What is done** (`core/fault.py`, `_left_again`). A leaving is the model's own word and none of the second's work. Once the second is out of the record, the station is set back as its last act before the second left it, and the model's leaving is made again as of the last whole second, by the road a door takes for one who leaves a stopped game. The log has the same lines, the journal the same note, and each a second earlier.

- *Whose leavings:* the token's, the `opt_out` tool's, a station's own `stand_down` with its note, and a leaving sent after the station was released. All that were made in the second, in their order.
- *Not these:* a station the game let go in the second (her ship struck, her man killed), or that the captain or the director stood down. That was the second's doing, and is undone with it, as before: her model was asked nothing and is at its station again.

**What else it changes.**

- *A game that does not break:* nothing but one more reference held a second for each station.
- *The save written inside the second, as the model left:* not touched. It ends at the broken second and has the leaving, by both roads, where that second does not break again as it is loaded. Where it does break again, the loader offers the second before it (`--until`), and at that second the model had not left: it is held, and may be seated again though it left for good. The later saves of the stopped game have no such hole. It is of carried fault 236's kind, and is not mended here.
- *The guard writes no save of its own.* The leaving's save was written as it left, and the next one has it.
- *The list of what a broken second leaves in a save* (`OF_THE_BROKEN_SECOND`) has the same names. The words beside `agents[].state` were: "where a station was let go in it, by its own answer there or by the game (its ship struck or taken, its person killed), whichever door holds it: a load has it at its station again". They are: "where a station was let go in it by the game (its ship struck or taken, its person killed) or stood down by another, whichever door holds it: a load has it at its station again. One that left by its own word has left by the record too". The list's own test had the watcher's stand-down as its case of it: that second is now held beside a game he left by a door as the second before ended, and the list's name for the station's state is held by the test of a ship that strikes, as it was besides.
- *A model seated in the broken second and gone in it* is in no save, as before.

**Tests:** `tests/test_leaving_in_a_broken_second.py`, truth 7-998: for good, by the token, a stand-down with a note and without; ours and the X's; a later save by both roads, each ship's log and journals as in the stopped game. And a lieutenant with the deck who stands down and then leaves for good in the one second. The eight of the first fail without the mend.
