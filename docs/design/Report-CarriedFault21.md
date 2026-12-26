# Carried fault 21: two games of one seed left at one tick had one save between them

26 December 2026, package 138, on the trunk at 0335b5bf.

**The fault.** The save a game makes of itself as a station leaves it is named by the game's seed and its tick. Two different games of one seed, in one saves folder, left at one tick, had one name: the second was written over the first, with its checkpoint. Each door had told its own player that the game was saved there. It wants the same second, which is likeliest where two games are gone on from one save, or one scenario is begun twice and its stations are asked at fixed times.

**What is so now** (`replay.own_save_path`). Where a file of that name is there and is another game's, the save takes the next free name: `freesail-seed7-tick60-2.json`, and then `-3`. Its checkpoint goes with it. The line that says where the game was saved, on the server's window or the console, has the name it was given, and so has the list the desk keeps for the game's end.

**Which file may be written over: one that has nothing this game has not.** That is so of the same game at the same tick, where a second station leaves after the first, which is written over as it always was; and of a game taken up from that save by its checkpoint and left at once. (Taken up by a replay and left at once it makes one `-2`: the replay does not have the last two lines of the log, those of the leaving the save was made at, and the file is rightly let be.) It is not so of two games gone on from one save. It is asked by what the file holds and not by a mark of the game, since two such games would bear one mark.

**Everything a save holds has a ruling** (`replay.SAVE_RULINGS`, and `AGENT_RULINGS` for each station's record). The first form (31e59458) listed what it compared, and missed the player's pencil on the chart, which is in no log, order or journal: a mark made in one of two games opened from one save was lost (the officer's reader). So the default is turned round. A thing with no ruling makes the file not known to be this game's, and it is let be. A test reads the saver's own code, and fails where it writes a key that has no ruling, or a ruling has no key.

| Ruling | What has it |
|---|---|
| The same in both | the save's format; the seed, the scenario, the ship, the tick; the crewed budget it began with; how its world orders and its wakings are done, and the followed ship's body; when the first ship foundered; a ship's id and name; of a station, when and where it was first seated, and by whom |
| It grows with the game: the beginning of this game's | the journal, the inputs, the world orders, the player's own moves; what a load left out, the leavings kept, the ships gone; the stations' journals; each station's replies |
| Each of them among this game's | the marks on the chart |
| By the ship's log, whose first lines are to be the same | the log's end and its marks, of every ship in the save |
| How it stands now, which the orders, logs, replies and journals say | the standing orders, the stations bound, the director's brief and budget; the stations' acts (which end with what each save writes anew of each station); which ship the player is in; of a station, its state, its deck, its door and who holds it, its seatings |
| The client's that sat there, which says it anew as it sits | the token budget and the handover's reserve, the note of its door, whether its stand-by ends its turn |
| Not the game's | the version, the builds and the system that wrote it; the salt of the page's keys; whether each reply has its place |

**Two of these were ruled on again** (the officer's reader on 0c9b3c4b). The standing orders, the stations bound and the director's brief were "the same in both", and an order given between two leavings, the clock stopped, changes them: one game made two files. What changed them is in the inputs, which are compared; so two games that differ by such an order are two files still. And the token budget is ruled the client's, on purpose: two games alike in everything but that number are one file, and the first's number goes. It is nothing of the game's: no order, reply or line comes of it that is not in the save itself, and a client gives its own whenever it takes the station.

**What cannot be told is let be:** a file cut short, spoilt or not understood, whatever is wrong in it, since it is asked as a model leaves and nothing may be raised at it (the door's reader: a file with an endless count of lines, and one with an empty mark); a save from before a save kept the ends of its logs; or one of a later build with something new in it. The new save has the next name. The cost of being wrong that way is a second file, and of the other a lost game.

**What was looked for beside it.**

- *Who finds a save by its name:* nobody. The harbour lists the saves by the time they were written, with the names they have; every loader is given a path. Two tests hold the name, and stand as they were.
- *The game's log* has no word of the name, so a replay has the same log whatever was in the folder.
- *A save the player names* (`save NAME`, `--save`) is written where they say, over what is there, as before. The browser's download is the browser's to name.
- *In the middle of a second*, where a model leaves in its own turn, the name is settled as it leaves and the file is written when the second is whole. Another server writing to the same folder between the two is not guarded against.

**Tests:** truth 7-1140, `tests/test_own_save_names.py`, twenty-one. The same game at the same tick was tried besides with eleven pairs of stations, in one ship and in two, a standing order and a ship under orders among them: one file each time.
