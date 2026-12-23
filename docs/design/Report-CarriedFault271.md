# Carried fault 271: a boat hoisted in at once stayed among the game's hulls (23 December 2026)

**What was wrong.** `come alongside`, given in the launch while she lies alongside already, hoists her in between two seconds, by an order of her own. What gives up a ship that is gone (`crews.release_done`) looked for her among the vessels in sight of the hull it was called for. The launch is not in her own view, so she was not found, then or later: her hull stayed among the game's, with her station in it. Pulled for the ship and hoisted in on the clock, she was found, since the ship's own second does it.

**What it does now.** It looks through the sea's vessels, whichever hull it is called for.

**Test,** under truth 7-998, `tests/test_boat_hull.py`: the launch manned with an officer in her and hoisted in at once, twice over; the ship alone is a hull of the game's after each, after a load from the checkpoint, and by the stations' acts, whose log is the one played. It fails without the mend.

**It should not go in before carried fault 249 (b).** The hull left behind kept her stations' record in the save, and so a replay by the transcripts of such a game was the game played. With her gone, as every other ship is, that record goes with her: where her officer's words are in our log, the replay parts at the second she is hoisted in, and says so. Tried both ways, on the launch with an officer who speaks: without this mend the log is as played, and with it the replay parts. An officer who only writes in his journal parts nothing. The record of her stations kept in the save as she goes, which is the ruling on 249 (b), mends it for her as for the rest.
