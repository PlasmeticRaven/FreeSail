# How the admiral's station was lost (the owner's first question on the squadron save)

Marks: **TRIED** = I ran it, or it is in the save as data. **READ** = read in the code. **NOT CHECKED** = said as such.
Clock: tick 0 is 08:00; 16,134 is 12:28. Orders and notes are out of the save `m8a-gate-squadron-cruise-3`. The game's
ANSWERS are not kept in a save: they are quoted from my replay of that save on the gate tree a945f8c2 (another build's
rules than the one that wrote it, so a tick may differ by some seconds; the scene is the same as the captains' journals).
All ticks given for boats are the replay's.

## The short answer

1. Crossed boats carried him off (carried fault 303, twice over). They took his PERSON, and his station went with him.
2. Aboard the Bellerophon he was only a visitor: he could speak there, and could give no order in either ship.
3. A second crossing at 12:58 landed Captain Potter in his place and left him in no ship and no boat. His station then
   had nobody in it. The game told him nothing of why.
4. At 13:00:18 (18,018) the model at his station STOOD DOWN BY ITS OWN WORD, to "mend my seat", "and mean to take the
   captain's station of the San Josef again at once". It could not: a new seating is the owner's to start, and the game's
   words to it did not say so. The owner was asleep.
5. Had it waited, it would have had him back whole at 13:47, when boats brought his person home.
6. **NEW, AND URGENT FOR THE OWNER: seating a model again at the San Josef's captain's station does not mend it.** The
   game hands the new model the dead visitor's seat ("captain, of the san josef, aboard the bellerophon"), with nobody
   in it and every order refused. TRIED on a small scene of the same shape, not yet on the owner's save. There is a way
   round (point 5).

## 1. Who he is

Captain Hallam, captain of the San Josef and commodore. The player is Mr Carew, her officer of the watch. The
"captain" station of the San Josef was held by a model: seated at 0, stood down at 3,994 for the save and restart,
seated again at 4,050, stood down for good at 18,018. (TRIED: the save's `agents`, "seatings 2".)

## 2. How he came to the Bellerophon: no order sent him

Five captains were visiting. At 14,220 he took the deck ("I have the deck") and sent Mr Carew to rest.

| tick | what | the game |
|---|---|---|
| 14,673 | the Indefatigable's officer: `send the boat to the San Josef for Captain Campbell` | "The launch away for the San Josef, for Captain Campbell" |
| 15,216 | Captain Potter, visitor in the San Josef: `come aboard` | "The launch away for the Bellerophon with Captain Potter" (the SAN JOSEF's launch) |
| 15,295 | the Indefatigable's launch comes alongside | "Captain **Hallam** went down into the Indefatigable's boat." "The command devolves on Mr Carew, the captain in the boat." |
| 16,127 | Hallam: `where am i` | "in the San Josef's boat" |
| 16,128 to 16,132 | `come aboard`; `come on deck`; `hail the Indefatigable: ... Your boat has carried me off in place of Captain Campbell...` | "You are in the boat; the boat brings you aboard."; "wait until you are aboard"; "you must be aboard and on deck to give an order of the deck" |
| 16,134 | the San Josef's launch alongside the Bellerophon | "Captain **Hallam** came aboard from the San Josef's boat." |
| 16,217 | the Indefatigable's launch home | "Captain **Potter** came aboard from the boat." |

Why (READ, `freesail/world/dealings.py`, `_boat_to_job`): a boat keeps her passengers by a bare id, and the id is the
post's, so every captain is "captain". Fetching looks first for the HOST ship's man of that id (`aboard_her`): sent for
Campbell, it took Hallam. Landing looks through everyone in ANY boat, the boat's own ship's man first (`in_boat`): the
San Josef's launch carrying Potter set down Hallam. This is carried fault 303 exactly.

## 3. What the game did with his station

| when | the station | held? |
|---|---|---|
| to 15,295 | "captain", San Josef | model, whole |
| 15,295 to 16,134, in the boat | "captain", San Josef; every deck order refused | model |
| 16,134 | MOVED with him (`movement.put_aboard`): now "captain, of the san josef, aboard the bellerophon", a passenger's station bound to Captain Hallam in the Bellerophon. The San Josef's own list of seated stations no longer has "captain" (`Harness.move_to` takes it out). | model, a visitor's voice |
| 17,090 | his person in the Bellerophon's launch, bound home | model |
| 17,886 | that launch lands **Potter** in the San Josef ("Captain Potter went aboard the San Josef"). Hallam stays "in a boat" that no longer has him. | model, the station bound to nobody aboard |
| 18,018 | "stood down by ... its own word. The station is released and may be taken again. The game is saved." | **nobody** |
| 18,467 | the San Josef's launch, sent home with Captain Llewellyn, lands **Hallam** in the Emerald | nobody |
| 19,764 | the Emerald's captain: `send the boat to the San Josef with Mr Hallam` | nobody |
| 20,842 (13:47) | "Captain Hallam came aboard from the San Josef's boat." His person is home. | nobody, to the end (33,583) |

The save's data agree (TRIED): the save of 18,018 and the last save have the San Josef's captain "released: stood down by
the captain, of the san josef, aboard the bellerophon: its own word", and the Bellerophon still has the dead station
"captain, of the san josef, aboard the bellerophon" bound to him in the last save, five hours after he left her.

So the game did not stand him down. It moved the seat rightly, lost his person between boats, and the model left the
seat that no longer worked.

## 4. Why he did not answer

- **To 18,018 he could, but only in the ship he stood in.** Hails went to the San Josef; he was not in her.
- **After 18,018 nobody was at the station.** The hails were heard ("hail.heard", urgent) and put before whoever was
  seated in the San Josef: the director and visiting captains. The player, asleep, was the only one of her own.
- By rule no table answers for the player's own ship (`freesail/world/hail.py`, `model_holds_her`, READ), so the hailer
  got silence, not "she makes no answer because...".
- The unanswered hails (TRIED, data): 17,856 (Indefatigable, "Is the commodore aboard"), 18,847 (Nimble, "Is the
  commodore back aboard?"), 19,994, 20,163, 22,788 ("San Josef, pray answer! ... Is Captain Hallam aboard?"), 24,307,
  25,353, 25,394, 25,811, 28,803, 30,487 ("If he is not, who commands?").
- The director told the player in a note at 22,828: "THE CAPTAIN'S SEAT IN THE SAN JOSEF IS EMPTY. ... He came back
  aboard at 13:47, but the seat did not come back with him ... Would you please seat Captain Hallam again when you
  can?"; again at 26,025. It has no order that seats a model in this build through this door (261), and chose not to
  speak as Hallam: "his decisions are not mine to make" (24,998).

## 5. Why he did not get back, and what would have brought him

Every try, with its answer (TRIED: orders in the save, answers in the replay):

| tick | who, what | answer |
|---|---|---|
| 16,136 | Hallam `back to the ship` | "may not back to the ship without the captain: level 1 is beyond the station" |
| 16,140, 16,458, 16,683 | Hallam `come aboard` | "The launch is away already." (the Bellerophon's launch was away at the San Josef) |
| 16,455 | Mr Sinclair `send the first cutter to the San Josef with Captain Hallam` | not an order this ship understands |
| 16,457 | `send the boat to the San Josef with Captain Hallam` | "The boat is sent to another ship, not to her own." (the San Josef taken for the giver's own ship) |
| 16,458 | `send the boat to the three-decker with Captain Hallam` | "The launch is away already." |
| 17,090 | Hallam `come aboard` | **"The launch away for the San Josef with Captain Hallam"**: the right order, taken; at 17,886 it landed Potter |
| 17,097 | Mr Sinclair, the same by "the three-decker" | "Captain Hallam is of the San Josef, not of this ship; the boat is not sent." |
| 17,998, 18,002 | Hallam `where am i`; `come on deck`; `I have the deck`; `come aboard` | "no people are kept: the ship is not in a world"; "Nobody is named at the captain, of the san josef, aboard the bellerophon's station: there is no person to go anywhere."; "a station is addressed by the captain"; the same "Nobody is named..." |

**Would any order have served?**
- From 17,886 to 18,467 (12:58 to 13:07): **no order of his at all.** A seat with no recourse of its own.
- But waiting would have done it. TRIED small: a visitor never stood down, carried home by a boat not of his own
  ordering, has his own station back whole. And the game itself shows it: Captain Llewellyn fell into the same hole at
  13:14 ("my own person is now in no ship"), did NOT stand down, and had his station again at 19,756.
- After 18,018: **no order in the game**, by player, model or director, seats that station.
- Only the owner, at the harbour, can start a seating. The bridge says so in its own notes ("a new seating is the
  owner's to start", `mcp_server.py`), but the model is told only "It may be taken again in this game by this model or
  by another".

**And that seating is broken (NEW).** TRIED on the gate tree with a brig and a frigate and stand-in models: a captain
visits, stands down as a visitor, is brought home by a boat, and his station is taken again the way the desk takes it
(`remote.home_harness`, then `Harness.reseat`). Four cases:

| seated again when he is | result |
|---|---|
| home in his own ship (**the owner's case now**) | the model gets "captain, of the x, aboard the amazon": `where am i` "no people are kept"; `come aboard`, `come on deck` "Nobody is named at the captain, of the x, aboard the amazon's station"; his own ship's list has no captain seated; her rules captain does not command |
| the same, stood down and seated once more | the same dead seat |
| still aboard the host | a good visitor's seat; `come aboard` takes him home and his station is whole |
| in the boat between | dead until the boat lands him home, then whole |

A plain captain who stood down in his own ship is seated again rightly (control, TRIED).

**The way round for the owner's save** (TRIED on the small scene; NOT YET on his save, I am doing that next): seat the
model at the San Josef's captain; then, from her, send his person aboard another ship by boat and home again
(`send the boat to the Bellerophon with Captain Hallam`; then the Bellerophon's `send the boat to ... with Captain
Hallam`, or his own `come aboard` there). When he steps back aboard his own ship the station is his, whole. One boat
at a time, and no other captain visiting or afloat, or 303 crosses them again.

## 6. Carried, or new

| what | |
|---|---|
| the wrong captain taken, two boats exchanging men | **303**, carried; its mend is on a branch, NOT in this build and not on the trunk 4e4f8b9b. This save answers 303's open question, "whether that was done is not known": he never sat again |
| "The boat is sent to another ship, not to her own." of the San Josef | carried with 303 (its second commit) |
| director cannot seat | 261 |
| **a station stood down while its holder is a visitor can never be seated again once he is home** | **NEW** (searched: function names, "visitor", "limbo", "reseat"). Same code on the trunk (READ, no difference in `home_harness`, `harness.py`, `movement.py`) |
| **a person in no ship and no boat: his station says only "Nobody is named"; `where am i` says "the ship is not in a world"** | **NEW** as a dead end; the words are met in 133 |
| **a model told "it may be taken again" when only the owner can start that** | **NEW** |
| a hail to the player's ship with nobody at any deck station gets silence | **NEW** as far as I found; kin of 216 |

What a mend must change:
1. 303's: a person named by id AND ship in a boat's lists.
2. `put_aboard` finds a station only if it is not released (`harness_of`), so a released visitor's harness never goes
   home, and `home_harness` then hands it out as it lies. Either the released one is brought home with its person, or
   a seating at "captain" puts it back at his own station when his person is in his own ship.
3. A visitor whose person is in no boat and no ship should be told so and what will bring him back; and a stand-down
   should say plainly that seating again is the owner's to start.

## 7. Anyone, or only the admiral

- The wrong man carried: any two persons with the same post ("captain", "first lieutenant"...) abroad or afloat at
  once. Mr Phillips, Mr Bennett, Mr Wallace and Mr Fairlie went rightly. Potter, Campbell, Marshall and Llewellyn were
  all miscarried or fetched for another that same hour.
- The dead seat: ANY seated station whose holder stands down (or whose client disconnects) while he is aboard another
  ship, not only one of command. READ for the officer; TRIED for a captain only. In this save the Nimble's captain was
  aboard the San Josef when his client disconnected (31,691), so his station has the same trap waiting.
- The silence of the ship: only the flagship here, since her one other seated person was the sleeping player.

## Not checked

The way round, and the dead seat, on the owner's own save (next). The desk's door end to end (I called the two
functions it calls, not a door). The same for a player's own seat. Whether the owner has tried to seat Hallam since.
