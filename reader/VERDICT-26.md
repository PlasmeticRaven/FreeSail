**NOT YET: ONE MUST**, new with package 138. The player goes aboard another ship and comes home. Where the replay loses that ship while he is in her, every order he gave after that aboard *his own* ship is thrown away, and the loader does not say so. A mend is tried.

My two musts of VERDICT-24 are closed, and S4. S1 is closed but for one kind of save. The wrong stop, the must on the owner's own save, is gone in my scenes.

Read: 8a86e6d7, and 7d959b93 above it, against 8341a5d1, played on your stage e02e34f9. The trunk is be8fab3c. Python 3.11.18, four cores, scratch copies. Stand-in seats only: no command-line agent program and no real model was started. TRIED = I ran it and saw it. READ = I read it and reasoned. Every loss was made by my hand. My scripts are in `reader/scripts/`; `s28.py` has every scene named here.

## MUST

**M1. The orders the player gave at home are lost, unsaid. TRIED, both roads** (scene `dropped`). `freesail/core/left_out.py`, `_lost_here`.
- The player goes to the X by his boat (aboard at 1004), and comes home to the Amazon (2120). Aboard the Amazon he sets the royals, speaks, takes in the royals and goes below (2220 to 2520). The save's `player_in` is the Amazon.
- In the replay alone the X goes at 1140. The load goes on, as you ruled. **None of the four orders is in the Amazon's log.** The loader says "what was done aboard *her* from then is left out", and counts no orders.
- The next save keeps the four among its inputs, though its own game never had them. Loaded, it carries them out, and so it is another game again: "the Amazon's log is another game's".
- On the trunk, and on f611e0a6, all four are carried out. It came with 8341a5d1, where the stop hid it but for `--replay-anyway`. I read that commit and did not see it.
- The cause: a ship he is following when she goes is marked as "away", and each input that names no ship is passed over until he follows another. That is right where a driver's `follow` took him there, which is an input. Here his body did, and his coming home is no input, so nothing ends it.

*Mend, tried:* mark her so only where the last `follow` among the inputs was to her. The four orders are carried out, and the next save is the same game at its second load, by both roads. What it costs: what he said aboard the X after she was gone is said aboard the Amazon, as on the trunk. I ran my own scenes with it, and six of the commit's tests that bear on it, which pass.

**With it, tell him where he is.** In the same game he is handed over as aboard "ship-1", who is not there. `come aboard` is refused, and so is the owner's hand. He can still give the Amazon her orders. An *older* save is told "you may find yourself in none"; a save of this build is told nothing. Say that sentence there too.

## SHOULD

**S1. The next save, where the lost ship took the last model with her. TRIED** (scene `visitors`). S1 of VERDICT-24 is closed wherever another station is still held: the prize, the visit, her captain with us, and the load to 119 are the same game at the second and third load. But where *no* station is left in the save, it goes by the transcripts still, and is another game from tick 1 to 91. The loader says that it parted.
*Mend, tried:* in `road_of`, ask for the `since` before asking whether the save has a station. That cures a save of this build. A save played in part under another build is sent the same wrong way at a second place, `check_replay` (`acts = bool(agent_records(data)) and ...`), which I did not change.

**S2. A consort within the minute.** See 6 below.

## MAY

- **Y1. "Not loaded", and then "The game is handed over at ... tick 150". TRIED.** A load to 150 or 160 that is stopped says both. Nothing is handed over.
- **Y2. "Held to the save's end", of a prize master's old station. TRIED.** Our officer is captain of the prize to the end. Lost with her, he empties "the captain's station aboard her", and "the Amazon's officer of the watch's station is empty too, which was held to the save's end". It was his, and the door would have refused it; but he was not at it.
- **Y3. Lost at two loads, she is said twice. TRIED.** "The X was lost at 180 ..." and "The X was lost at 120 ...", with nothing to say which holds for this game.

## What you asked

**1. My findings, by my own scenes run again as they were, both roads. TRIED.**

| of VERDICT-24 | now |
|---|---|
| M1, a ship who was never there | closed: "was not there in the replay", no moment offered, no `since` |
| M2, a station nobody held | closed: the prize and the visit name the right one, and the Amazon's empty one is said |
| S1, the next save | closed, but for S1 above |
| S2, the first ship when another is his | closed: said, with a moment that is good |
| S3, his own ship just lost | closed: 150 and 160 stop |
| S4, the count | closed: one order, not five |

The rest of those scenes are as they were, and right.

*The tests, planted against.* I undid each mend in turn, and ran the tests that bear on it. Thirteen plants, **every one caught**: M1, M2 and its home station, S1's road and its line, S2, S3, S4; `first_ship_foundered` not read, and always null; `player_in` not read (taken as always her, and as never), and written wrong.

**2. The two fields. TRIED.**
- *A save of this tip, loaded on it:* both are there and right, in every scene above; null where nothing foundered.
- *A save of the trunk, loaded on it* (an ordinary game, and one whose first ship foundered in play as in the replay): opened by its checkpoint and without it, nothing refused, and nothing said but that another build wrote it. With the fields taken out of a save and the ship lost in the replay alone: it loads, and says "this save cannot tell". Nothing that the trunk loads was refused.
- *A save of this tip, loaded by the trunk:* the new fields do no harm; it opens by its checkpoint and without it, foundered or not. One with a `since` opens by its checkpoint. Without it the trunk **ends with the bare error** "No ship named 'ship-1' is on the sea". That is the trunk's own fault 252, which this package mends, and no field's doing.
- *Not tried:* a save written on Windows; one made by a build of the owner's.

**3. The wrong stop. TRIED, both roads.**
- Lost in play at 150 and in the replay at 151: it loads, and says "In the game as it was played she was lost too, at ... tick 150". The same for 350 and 150, either way about.
- Lost in the replay alone, he in her at the end: it stops. The same for the X with him aboard, and for the Fly, his by command.
- He out of her before the end: no stop; and M1.

**4. The change of road.** The condition is as the builder says. READ: only `_lost_here` makes a `since`, and only a load that lost a ship comes to it. TRIED: of the saves I made here, only those with a `since` changed road; an ordinary save of this build still goes by its transcripts. One kind that should change and does not: S1.

**5. The observed world. TRIED.** Made, run, saved and loaded: on the trunk it goes; on 8341a5d1 it goes; on this tip it goes. So it was never on the trunk, and wants no number.

**6. S3 for a consort: carried, not a must. TRIED** (scene `consortgap`). Loaded to 160, she sunk at 150 and let go at 180: she is there, sunk, with her captain at his station, and no word of it. A minute on she is gone. The next save loads the same by both roads and keeps what her captain wrote. No record is lost; nothing false is said of her; and it needs a moment within one minute of a loss that the replay alone has. A line would be right: "the X is sinking as you take this up; she was not lost in play".

*Beside your list,* carried fault 345: loaded to 150, before a model was seated at 200, and played on for 300 seconds: it does not come of itself, and having left for good later in the save it is barred. By both roads. TRIED.

## The commit above it: 7d959b93, on 48fceb6d

Right, and nothing against it. TRIED, both roads (scene `seated`).
- The player, seated as our officer of the watch, goes aboard the X. The ship followed is still the Amazon. `player_in` says the X. On 8a86e6d7 it said the Amazon.
- The X lost in the replay alone: it stops, names the X, and offers a moment at which he is aboard her. On 8a86e6d7 it went on.
- The Amazon lost, the ship followed: no stop, and it is said. On 8a86e6d7 it stopped wrongly, with "You are in her".
- A third ship lost: no stop.
- *The broken second:* its test passes, both cases. With the broken second's word undone both fail; with the search of every ship's seats undone the seated one fails.
- Your question 2 on this tip: the two saves of the trunk open by their checkpoint and without, and nothing false is said.
- M1 above stands on it unchanged.

## What ran

- `pytest --slow -n 2` on the seven files, on e02e34f9: **149 passed, none failed** (34 minutes).
- Six of the commit's own tests that bear on them, with my two mends in: pass.
- My own scenes, as told.

## Not checked

- A long game that parts of itself.
- The player a captive or a passenger; his person dead; a boat of his lost.
- db63480e, a fault in the writing of a leaving, and 239c4b9e: read in part, not played.
- The console's and the terminal's doors, but by the commit's tests.
- The rest of the suite; Windows; any real model, and any saved game of the owner's.
