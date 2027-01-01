# VERDICT-54: ca4c137f (`claude/pkg-148-outside-door`, carried fault 577): a station a replay has made ahead holds no seat

**NOT YET on ca4c137ff315ba5dd622dc57fc1003479b4002b4: two musts.** What it mends in the seats is right, and nothing is worse than its base. But the same fault is reached outside the seats in ordinary play, which the lead ruled a must of this hash. Read 1 January 2027, Python 3.11.18, Linux, beside its base b8cd89c3e. No model and no program was started: the doors are the tests' own.

## THE MUSTS (TRIED): reached from ordinary play, by the transcript

Both are on the base too. By the acts, and by the checkpoint, both games are right. The transcript is the road a save of the same build takes when no checkpoint lies beside it.

### 1. The player sat at a station first, and a model takes it after him: the save will not open
- **Play:** the player takes the officer's seat; `stand down the officer`; a minute on, a model comes to that station by its door.
- **Opened by its journal:** refused. "The station of the officer of the watch is stationed; the deck the captain's; the player is not seated where a model is." No game at all.
- **The same** for the master's seat and the lookout's. With a model at another station than the player's it agrees.
- **Where:** `PlayerSeat.__init__`, `freesail/agents/seat.py:184`, on the builder's list.

### 2. The owner goes down into a boat, and later a model is seated as captain: the replay keeps the owner in the ship
- **Play:** `go to the boat`, a minute, `come alongside`; ten minutes on, a model comes to the captain's station. Nothing else.
- **Opened by its journal:** it parts at the boat. The load says "you were aboard another ship in the game as it was played, who is not there in the replay. What you ordered there is given to the ship you are in instead." The launch's orders would go to the frigate.
- **Where:** `freesail/world/boats.py:1648` (`_players_person`) and `freesail/world/knowledge.py:966`. **Neither is on the builder's list of six.** Each reads the captain's station made ahead as held, so the man in the boat is not the player's.

**The cause is proved:** in a scratch copy I made those three places (and the two of `crews.py`, section 3) ask `awaited`, as `_there` does. Both games then agree by the transcript, and still by the acts.

## 1. The seats (TRIED)

| Game | Base, by the transcript | Hash, by the transcript |
|---|---|---|
| two seats of one model in one ship | parts | agrees |
| a seat nobody filled, given up, its model by hand in the same second | parts | agrees |
| a seat of hours, its door after them | parts | agrees |
| a ship's seats given up, then her lookout by hand | not run | agrees |
| **two ships, two seats each,** one given up, another model in her | not run | agrees |
| **a seat given up, and another model in it the same second** | not run | agrees |
| the same, where nobody had filled it | not run | agrees |

By the acts and by the checkpoint every one agrees on the hash. The two in bold are of my own making, with the last.

## 2. Saved between the order and the door (TRIED)
- **Opened by its checkpoint,** played on, the door come, saved again: all three roads agree.
- **Opened by its journal alone,** with her captain seated and her lookout's seat unfilled: the same. On the base that game's transcript parts.

## 3. The six places, and others
- **`agents/seat.py`:** reached; must 1.
- **`world/crews.py`, 653 and 717:** reached, more narrowly. Her captain seated, her seats given up, she goes beyond the range and sleeps, and then another station of hers is filled. Her own log in the replay has the line for a ship with somebody seated. The main log agrees, and the load says that hers parted. Edge; it agrees once those two lines ask `awaited`. Her rank in the cap (918) I did not get to differ: her let-go captain counts there in play too.
- **`world/ships.py`, 1340:** READ. She would be kept in the world for a station not yet come; but in play she would be gone, and nobody could come to it. Not reached.
- **`world/captive.py`:** READ. It asks `started`, which a station made ahead is not. No fault.
- **`world/people.py`, 1438, and `agents/tools.py`, 484:** READ. The first tells "seated without the deck" from "nobody", and no reader of it asks the difference. The second is only the words a station is shown. An officer and a lookout seated after fourteen hours, a night among them, agree.
- **Others not on the list, READ and not tried:** `world/command.py:234` (taking command of a ship whose captain's seat is filled later: refused in the replay), `world/dealings.py:247` (a pilot offered to her), `world/stations.py:309` (a station unbound). `world/reckoning.py:4245` agrees in the one game I tried, a master seated after the noon.

The list wants making again by one search: every reader of `agents` that asks `released` and not `started` or `awaited`.

## 4. The other ordinary roads (TRIED): agree by both replays
Ashore and back and then a captain; a visit refused and then a lookout; the launch towing her and then a captain; eight of the owner's common orders and then a captain; the owner in the boat and then an officer.

## 5. Tests
`tests/test_seats_made_ahead.py`: 8 passed on the hash, in two minutes. Put on the base, its four by the transcript fail and its four by the acts pass: each scene is the fault and is held. I made no plants of my own, and did not run the builder's twenty-five files again.

**Not checked:** the join above stage 13 (not made yet); consent and the door, which are the other reader's; a prize with a seated captain; older saves; the whole suite.

Probes: `reader/probes/p58/` (with `p53/check.py`).
