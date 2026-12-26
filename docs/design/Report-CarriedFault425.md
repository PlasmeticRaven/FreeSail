# Carried fault 425: a ship left with nobody to command her by an older build

25 December 2026, package 138. One commit above f7c1300f.

**The fault.** A model captain goes aboard another ship by his boat and lets his station go there. Until carried fault 391 was mended, his own ship was not told: her rules' captain stayed marked as held, and gave her no order. The mend of 391 acts where the station is let go, so a checkpoint an older build had written kept the mark, and the ship opened from it had nobody to command her. Tried on a save of gate m8a's making, two ships hove to south-west of the Lizard: kept near the player, she was aground near the Lizard 22 hours on. Out of the player's sight she took up her old plan. The same save without its checkpoint is replayed, and has no such fault.

**What is done** (`movement.with_no_captain_at_load`, called by `replay.load_report` as a checkpoint is opened, and nowhere else). A ship whose rules' captain is marked as held (`seated`), and whose captain's station nobody has for a post, is told so: the marks `seated`, `stand_in` and `station_paused` are taken off him, as the letting go takes them off now. The loader says: "The X's captain's station was let go in an older build, which left it marked as held, and nobody commanded her. The rules-based captain has her again." Of a captain with no intent it says that the station may be taken again.

**What tells her from a ship that is held.** Whether any seat that is not let go, a model's or the player's, has her captain's station for its post, wherever its person is (`movement.own_post`). A captain on a visit has it still. So has one who is paused, or silent, or has lent the deck: his station is held, and `stand_in` and `station_paused` are left as they are. A prize's captain has the prize's.

**Her log has no line of it.** A line written as a checkpoint is opened is in no act and no input, and the next save's replay would not make it: that replay would be said to part there. So the log is the one that was saved, and no parting is said for the mend. The game saved from here, opened without its checkpoint, is another matter and as it was: it is replayed by the acts, in which the captain is told where he let go, and it is said to part from there (carried fault 423).

**This build writes no such checkpoint:** a test reads the checkpoint itself, before anything is mended, for a captain on a visit whose station is kept, stood down, taken again, and left for good.

**The kept save,** `tests/fixtures/saves/m8a-captain-let-go-on-a-visit`, was made by gate m8a (a945f8c2) with the scripted fake at the station, in a folder made for it.

Truth 7-1128, `tests/test_nobody_commanding.py`.
