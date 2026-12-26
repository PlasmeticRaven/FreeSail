# Carried fault 21: two games of one seed left at one tick had one save between them

26 December 2026, package 138, on the trunk at 0335b5bf.

**The fault.** The save a game makes of itself as a station leaves it is named by the game's seed and its tick. Two different games of one seed, in one saves folder, left at one tick, had one name: the second was written over the first, with its checkpoint. Each door had told its own player that the game was saved there. It wants the same second, which is likeliest where two games are gone on from one save, or one scenario is begun twice and its stations are asked at fixed times.

**What is so now** (`replay.own_save_path`). Where a file of that name is there and is another game's, the save takes the next free name: `freesail-seed7-tick60-2.json`, and then `-3`. Its checkpoint goes with it. The line that says where the game was saved, on the server's window or the console, has the name it was given, and so has the list the desk keeps for the game's end.

**Which file may be written over: one that has nothing this game has not.** It is of the same tick, seed, scenario and ship; and its orders, its stations' replies and journals, and the log of every ship in it are the beginning of this game's. That is so of the same game at the same tick, where a second station leaves after the first, which is written over as it always was; and of a game taken up from that save and left at once. It is not so of two games gone on from one save. It is asked by what the file holds and not by a mark of the game, since two such games would bear one mark.

**What cannot be told is let be:** a file cut short or spoilt, or a save from before a save kept the ends of its logs. The new save has the next name.

**What was looked for beside it.**

- *Who finds a save by its name:* nobody. The harbour lists the saves by the time they were written, with the names they have; every loader is given a path. Two tests hold the name, and stand as they were.
- *The game's log* has no word of the name, so a replay has the same log whatever was in the folder.
- *A save the player names* (`save NAME`, `--save`) is written where they say, over what is there, as before. The browser's download is the browser's to name.
- *In the middle of a second*, where a model leaves in its own turn, the name is settled as it leaves and the file is written when the second is whole. Another server writing to the same folder between the two is not guarded against.

**Tests:** `tests/test_own_save_names.py`, ten; nine fail without it, and the tenth is that the same game at the same tick is written over as before.
