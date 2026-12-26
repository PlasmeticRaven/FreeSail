# The triage of the owner's gate notes of 24 December 2026

Written by the lead on 24 December, 21:17 UTC, from two readers' accounts, which follow whole below. The
readers read the owner's saves by the game's own loader and as data, on the gate's build (a945f8c2) and
the trunk (4e4f8b9b); the saves stay with the lead. A save holds orders and not answers, so the game's
answers quoted here are from the readers' replays, and a tick may differ by some seconds from the
owner's game. TRIED means a reader ran it and saw it; READ means it was read in the code.

The gate was passed with notes the same evening (`docs/gates/gate-m8a.md`). Nothing here is built by
this page: each line says where the thing is placed. "151" is the people-and-boats package
(`docs/dev/briefs/Brief-Package151-PeopleAndBoats.md`).

## Each note, and where it goes

| note | what was found | carried or new | placed |
|---|---|---|---|
| 1, the most ships drawn | the gate's build drew four; the trunk has the setting, and left empty it draws as many as may be at full detail | carried 270, merged | done; the owner told |
| 2, readings shift between ships | names are kept by the deck and not by the person: three consorts log their own flagship as "the three-decker" | kin of 255, 258, 133; new 327 | for the owner, with what a station knows |
| 3, prisoners' stations | no capture in the squadron's game; by design until now a station is stood down when its ship is taken | carried 257; the owner has now spoken | 151, step 1 |
| 4, the director seating through the command-line door | the director knew the captain's seat was empty and could only leave notes | carried 261 | waits on the owner |
| 5, transfers between ships | hands and persons only to a ship that is the player's to man; letters and things by hand; no order for stores, water, spares, powder | a wanted thing | 151, step 4 |
| 6, his own orders refused without the deck | shown in the save; mended on the trunk | carried 291, merged; new 326 (the refusal names `hand_over`, which the prompt does not understand) | 326 not placed |
| 7, people lost or stuck; the boats | the crossed boats; the commodore's station; a visitor nobody could find; six never fetched; one ship's name read two ways | carried 303, 318, 319, 320, 212, 133, 163, 309; new 322, 323, 324, 325 | 303 and 318 with the ships session; the rest 151; 325 not placed |
| 8, the sweeps | words only; every order to use them refused; the engine's step was placed after the gate by the lead | owed by Package 90 | for the owner, first after the gate |
| 9, full and by, keep her full, a good full | one order, one angle, one trim | new 332 | for the owner |
| 10, the enemy's smoke moves with our roll | another ship's smoke, flashes and night signals are placed by our heel without our roll: at 500 m and 6 degrees of roll the smoke sits at 57 m and not 5 | new 333 | the view's builder, small |
| 11, leeway and tideway | figures collected for six hulls, the functions named, four trials suggested, no judgement | for a trial | for the owner (it is the physics) |
| 12, the view in a boat | nothing is drawn, and the picture stays on the ship he left | new | 151, step 6 |
| 13, bailing; the cutter | no bailing anywhere; and why she foundered (below) | new 330, 331 | bailing 151, step 3; 330 the chart session; 331 not placed |
| 14, taken below to write | proven: a captain who is his own master has two places kept | carried 314, ruled by the owner | the ships session, building |
| 15, smooth motion between ticks | feasible in the page alone: a smooth clock exists, and heading, heel and places ignore it | a wanted thing | the view's builder, after the owner's pilots, with 16 |
| 16, the guns in the view | recoil and flash run on two clocks, worst when firing on the roll | new 334 | the view's builder |
| 17, waking when a gun fires | our own fire is told only on the minute and never eases the speed; an enemy's opening does; the Harpy's gun woke her people 48 seconds late | new 328 | not placed |
| 18, lights ashore | no building, mark, window or light is drawn ashore | partly booked (the stand-in marks); windows new | for the owner |
| 19, no way out of Cartagena's inner harbour | the owner is right: the bar has 0.0 to 0.5 m at datum, the tide at most 0.5 m, and the tartane draws 2.38 m | carried 99 | the chart session, asked |
| 20, the stand-in land | praise; the tartane touched west of Oran and was got off by her kedge | none | none |

## Found beside the notes

| what | carried or new | placed |
|---|---|---|
| The Spanish convoy's save does not load, on the gate's build or the trunk: the replay stops at tick 11,712 with a bare error, a consort having gone down in the replay that lived in the owner's game | new 329, kin of 252 | package 138: a ready test |
| Following the game's own directions past the Blackstone strands a ship: the directions say half a cable, and the chart gives every rock a cable's reach | new 330 | the chart session |
| Aground at the top of high water she is told "she will float as it makes"; orders that cannot serve in time, or at all, are accepted and the game never says so | new 331 | not placed |
| The seventeen saves the game named itself | no fault: one is written each time a model's station is left, named by the seed of the ship it was left in | none |
| The dispatch cutter gone from the sea in plain sight | new 325 | not placed |
| The anchors' knot: bower and kedge each refuse for the other, and "unmoor" says she is not moored | new 335 | not placed |
| A pilot leaves at the wrong time, or never: one went home paid before she reached her anchorage, one was aboard twenty hours on, one gave Falmouth's tide off Roscoff; no order puts a pilot off | new 336 | not placed |
| A sail said to be within hail in fog cannot be hailed | new 337 | not placed |
| Words: "the the Sherbourne's boat", "towing ahead ahead", "went aboard the sail", "Keeping her station on business-20", "over france" | new 338 (the butcher's bill is carried 103) | not placed |
| The port admiral's orders never reached the squadron: his letter lies on the commodore's cabin table | a scene for 151 | 151 |


---

# The readers' accounts, whole

## How the commodore's station was lost (the reader of the squadron's saves)

Marks: **TRIED** = I ran it, or it is in the save as data. **READ** = read in the code. **NOT CHECKED** = said as such.
Clock: tick 0 is 08:00; 16,134 is 12:28. Orders and notes are out of the save `m8a-gate-squadron-cruise-3`. The game's
ANSWERS are not kept in a save: they are quoted from my replay of that save on the gate tree a945f8c2 (another build's
rules than the one that wrote it, so a tick may differ by some seconds; the scene is the same as the captains' journals).
All ticks given for boats are the replay's.

### The short answer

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
   in it and every order refused. TRIED on a small scene and on the owner's own save, replayed to its end. There is a way
   round, which works on his save (point 5).

### 1. Who he is

Captain Hallam, captain of the San Josef and commodore. The player is Mr Carew, her officer of the watch. The
"captain" station of the San Josef was held by a model: seated at 0, stood down at 3,994 for the save and restart,
seated again at 4,050, stood down for good at 18,018. (TRIED: the save's `agents`, "seatings 2".)

### 2. How he came to the Bellerophon: no order sent him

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

### 3. What the game did with his station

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

### 4. Why he did not answer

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

### 5. Why he did not get back, and what would have brought him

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

**The way round** (TRIED on the owner's save, replayed whole in memory on the gate tree; the file untouched):

| tick | what | result |
|---|---|---|
| 33,583 | the station taken again as the desk takes it | the dead seat: "Nobody is named at the captain, of the san josef, aboard the bellerophon's station"; `I have the deck` refused |
| 33,703 | THE PLAYER, as officer: `send the boat to the Bellerophon with Captain Hallam` | "The launch away for the Bellerophon with Captain Hallam; ... back in some 36" |
| by 34,668 | he steps aboard the Bellerophon | the same seat is alive: "aboard the Bellerophon, on the quarterdeck, a visitor" |
| then | the captain's model: `come aboard` | taken |
| by 35,628 | he steps aboard the San Josef | **his own station, "captain", whole**: `I have the deck` "The captain has the deck"; his hail goes out |

So: (1) seat a model at the San Josef's captain; (2) the player gives the boat order above; (3) once he is in the
Bellerophon, the model says `come aboard`. About 32 minutes of the game. No other captain should be visiting or in a boat
meanwhile, or 303 may cross them. The model should be told not to stand down at the first refusals. (READ: the order of
(1) and (2) should not matter, by the small trial's third case.) The Nimble's captain is found by the desk's function in the same
state (his station "aboard the san josef", released), but his person IS there: seated now, he is a good visitor by that case.

### 6. Carried, or new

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

### 7. Anyone, or only the admiral

- The wrong man carried: any two persons with the same post ("captain", "first lieutenant"...) abroad or afloat at
  once. Mr Phillips, Mr Bennett, Mr Wallace and Mr Fairlie went rightly. Potter, Campbell, Marshall and Llewellyn were
  all miscarried or fetched for another that same hour.
- The dead seat: ANY seated station whose holder stands down (or whose client disconnects) while he is aboard another
  ship, not only one of command. READ for the officer; TRIED for a captain only. In this save the Nimble's captain was
  aboard the San Josef when his client disconnected (31,691), so his station has the same trap waiting.
- The silence of the ship: only the flagship here, since her one other seated person was the sleeping player.

### Not checked

The desk's door end to end: I called the two functions it calls (`home_harness`, `reseat`) with a stand-in, no real client.
The way round on the build the owner plays (I used the gate tree a945f8c2). The same for a player's own seat. Whether the
owner has tried to seat Hallam since.

---

## The squadron's game (the same reader)

Notes 3, 7, 6, 14, 2, 5, 17, 4, then (a) the game-named saves, (b) the two builds, (c) the timeline, (d) carried or new.
The admiral's station has its own page: `ADMIRAL.md`, beside this one.

**Marks.** TRIED: I ran it, or it stands in a save as data. READ: read in the code. NOT CHECKED: said so.
**Where the quotes come from.** A save holds orders, notes and stations, not the log's words. Orders and notes below are
from `m8a-gate-squadron-cruise-3` (called c3; c1 and c2 are its beginnings). The game's ANSWERS are from my replay of c3
on the gate tree a945f8c2, another build's rules than the one that wrote it: ticks of boats may differ by some seconds.
Refusals to the player are in the save itself. Clock: tick 0 = 08:00.
**Trees.** Gate = a945f8c2, trunk = 4e4f8b9b. Between them nothing in `freesail/combat` differs, and in `freesail/world`
only `crews.py` (TRIED, by diff). So what is said below of boats, persons and guns is so on the trunk too, by reading.

### Note 7: people lost or stuck, and the boat's orders

> Main takeaway from the start of the m8a-gate-squadron-cruise save is the still insufficient durability of people and coherence of stations. No person should ever be "lost" to the code or "stuck" with no recourse by a word or order in game, as a baseline expectation. What bears most on this is probably the boat system currently, as it leads to much confusion and consternation when different formulations of the boat order result in different behavior, and some behavior which is usually undesirable, like the person being sent by boat either arriving and becoming stuck, or being sent back automatically. The ability to "go to the boat" and use the real boat hull naturally from every ship for each errand, and connecting this with the free transfer of hands, stores, spares, and items, so that, for example, one could go into the boat, have multiple people go into it, and take them one by one to their ships, the people naturally being able to choose to go aboard when they arrive to their ship, and, if a person on the boat wanted to take back a letter or a ton of water, for example, they should be able to as long as the boat might hold it.

**The start of the save: Mr Murray, stuck and unseen (TRIED).** The Nimble's captain: `send the boat to the San Josef with
Mr Murray` (2,825). "Mr Murray came aboard from the Nimble's boat" (3,386). Then, in the San Josef, nobody can reach him:

| tick | the San Josef's captain | answer |
|---|---|---|
| 3,418 | `say to Mr Murray Welcome aboard...` | "'say' is said to an agent's station, and names one..." |
| 3,427 | `where is mr murray` | "Nobody aboard answers to 'mr murray'" |
| 3,620 | `take the letter from Mr Murray` | "'the letter' names five letters..." |
| 3,626 | `send for Mr Murray` | "Nobody aboard answers to 'mr murray'; the people are Captain Hallam, Mr Tremlett..." |

In his own ship: `say to Mr Murray` gets "Mr Murray is on the quarterdeck, and you are on the quarterdeck: he is out of
hail" (3,640; 4,180; 4,248), and `send for` him "Mr Murray is on the quarterdeck already" (4,181), while he stood in the San Josef. The director
was deceived too ("I have been through the ship for Mr Murray and he is not aboard", 4,173) and at last moved him by
`person: "Mr Murray" goes aboard the Nimble by the boat` (4,258; home about 4,809).

**The formulations, and what each does (TRIED).**

| the words | the answer |
|---|---|
| `go to the boat`, `go to the barge` (11,738 to 11,887, four captains) | "The launch has no file of her own to be a vessel by: her errands are the script's" |
| the same by the player, San Josef (4,280) | "The launch is away already" |
| `send the boat to the San Josef` (14,672) | "...with whom, or for whom?" |
| `send the boat to the San Josef with Captain Campbell` (11,741, the Indefatigable) | taken |
| `send the boat to the San Josef with Captain Potter` / `Marshall` (11,885; 11,892) | "The boat is sent to another ship, not to her own." |
| `send the boat to the three-decker with ...` | taken |
| `send the barge` / `the first cutter to the ... with` (11,889; 16,455) | "not an order this ship understands" |
| `go aboard the San Josef`, `pull for the San Josef` (11,895; 11,897) | "'come aboard' takes nothing after it"; "this hull has no oars" |
| `recall the boat`, `call the boat back` (4,266; 4,269) | "not an order this ship understands" |
| `come aboard`, as a visitor | calls the HOST's one launch; "The launch is away already" ten times (14,094 to 14,673) |
| `send the boat ... for Captain X` | brings the host's captain, or any captain (303) |
| host's officer: `send the boat to the three-decker with Captain Hallam` (17,097) | "Captain Hallam is of the San Josef, not of this ship; the boat is not sent." |

The captains came to believe the TITLE misleads the boat, and that "for Mr Campbell" cured it (17,072; 17,828). It does not: the
launch that brought Campbell home at 17,826 had been sent "for Captain Campbell" (16,272), and landed him in Marshall's place.
No boat was ever sent "for Mr <a captain>" (TRIED, all orders searched).

Why the Indefatigable's was taken and the Bellerophon's refused with the same words: NOT CHECKED to the bottom. It is
bound up with 303's second commit (the first ship's id, "the ship", read as the giver's own).

**Persons left where they were sent (TRIED).** A boat goes home at once and leaves its man. Never fetched to the end:
Mr Bennett (Bellerophon) in the San Josef from 15,880; Mr Wallace (Emerald) there from 16,013; Mr Fairlie (San Josef) in
the Indefatigable from 23,422; Mr Lidgett (San Josef) and Mr Slater (Agamemnon) in the Bellerophon from 31,424 and
31,519; Mr Phillips (Nimble) in the San Josef from 31,052.
- The Bellerophon believed Mr Bennett aboard and planned an errand on him: "Keep Mr Bennett by you" (29,553); `say to
  Mr Bennett` "Mr Bennett is on the quarterdeck, and you are on the quarterdeck: he is out of hail" (29,556).
- The host cannot send one home by the ship's name: `send the boat to the San Josef with Mr Fairlie` "not to her own" (24,577).
- The director cannot either: `person: "Mr Fairlie" comes aboard the San Josef` "Mr Fairlie is aboard already (on the
  quarterdeck)" (27,802), while he stood in the Indefatigable.
- The player's own `the people` at the end (33,583) lists Mr Lidgett "on the quarterdeck" of the San Josef; he was in the Bellerophon.
- What does answer: his own ship's `send the boat to the <ship> for Mr X` (4,250 was taken).

**"Sent back automatically":** I found no person sent back by himself in this game. What goes back of itself is the boat.

**Code (READ).** `world/dealings.py`: `send_boat_to`, `_boat_to_job` (bare ids, 303). `orders/port.py`: the order's reading,
the refusals. `world/people.py` `_state_words` says a place ("on the quarterdeck") and never whose ship's; the lists, `say
to`, `send for` and the director's `person:` are misled by it. `world/movement.py` `put_aboard`: "came aboard from the X's
boat" is written from the PERSON's ship, not the boat's: Mr Phillips came home at 14,153 "from the Nimble's boat" in the
San Josef's launch; Hallam at 20,842 "from the San Josef's boat" in the Emerald's.

**Carried:** 303 (the wrong man, the exchange); 212 (`...has no captain of her own to receive the boat`, 23,668; 24,312;
24,314); 133 (whose deck a visitor reads); 163, 309 (letters). **New:** a person aboard another ship is said to be "on the
quarterdeck" of his own, in lists, words and the director's order; a visitor nobody holds cannot be spoken to, found or
sent for by his host; the "came aboard from" line names the wrong boat; a visitor's station, once left abroad, seats dead (ADMIRAL.md).

**A mend must change:** ids to name the ship too (303); a person's place to say which ship, one rule for lists, speech and
the director; the host able to find, speak to and send home whoever is aboard her; one meaning for a ship's name in every
boat order; each ship's boats to have a file, or `go to the boat` cannot serve from every ship.
**Not checked:** which ships' boats have a file.

### Note 3: prisoners' stations

> Stations should not be stood down when taken prisoner. Durability of people and stations.

- **Not in these saves (TRIED):** no strike, capture, boarding or prisoner in the seven ships' logs to 33,583.
- Its second half is met here in another form: the admiral's station (ADMIRAL.md).
- Code (READ): at a handover the captain follows as a visitor and other stations are stood down (`world/prizes.py`,
  `world/captive.py`, `movement.put_aboard` with `seat="stands down"`). Carried: **257**, awaiting the owner's word.
- **New, bearing on it:** if 257 is built by carrying the station along, whoever then stands down or is disconnected
  while a prisoner gets the dead seat on coming home. The two mends belong together.

### Note 6: the officer without the deck, refused his own orders

> Player as officer is refused self orders when having not the deck (go to the gunroom refused, how am I refused).

TRIED (in c2 and c3 as data): `go to the gunroom` (5,771), `go below` (5,779), `how am I` (5,812), `eat` (5,823), each:
"The officer of the watch has not the deck (the captain has it); an order waits for 'you have the deck'. '...' not carried
out." The captain gave him the deck in name (5,839); then `Go to the gunroom` (5,847): "You have the deck: it is not left
for the gunroom. Hand it over first (hand_over), or the captain takes it". `hand_over`, the very word it gave him (5,855):
"There is no such part as the over in this ship." `Go below` refused again (5,869). The glass refused at 7,221 and 9,145.
- So he could not go below either way in that build.
- Code (READ): `agents/seat.py`, `PlayerSeat.submit`. Trunk differs: it lets through a person's own orders
  (`tools.off_watch_order`). Carried **291**, mended on the trunk; the glass is **295**; 296 is the hole it opened.
- **New:** the refusal tells the PLAYER to say `hand_over`, a model's tool, which his prompt does not know.
- A mend: the refusal's words to a player; a player's sentence that gives the deck back.
- Not checked: the four orders on the trunk by running.

### Note 14: drafting takes him below, and the place goes wrong

> Being taken below and returned to the deck automatically for drafting and writing causes desync in position, orders are refused until manually going below and coming up again, even though everything appears to show that I am back on the deck as far as instruments go.

Not in the squadron game: the San Josef has a master of her own. TRIED on the owner's save
`m8a-gate-merchant-schooner-st-marys-to-falmouth`: 4,436 the captain drafts, "went below to his cabin"; 4,736 "Mr Travers came
on deck, the writing done"; from then the instruments read the quarterdeck and his own record the cabin. 26,215 `get under
way and steer north by east`: "You are in the cabin; go on deck to work the ground tackle." 26,219 `come up on deck`: "You are on
the quarterdeck already." 26,220 go below, 26,222 come up on deck: cured.
- Code (READ): in a small vessel the captain is his own master, one man kept twice (`Person.mirror`). `reckoning.Master.tick`
  brings only the mirror back; `movement.check` reads the person's own `place`, everything else reads `where`.
- **New** (searched: draft, writing, mirror, cabin). Same on the trunk. Hits any vessel whose captain is her master.
- A mend: one place for one man; at the least, the return on deck to write both.

### Note 2: names of the sails shift between ships

> Readings shift when moving between ships, in the sense of knowledge (the name of the sails in sights).

- The player never left the San Josef here, so his own case is not in these saves. The models' decks show it (TRIED):
  the San Josef's list names every consort. The Nimble, Emerald and Indefatigable log "went aboard the three-decker" of
  their own flagship; the Bellerophon and Agamemnon "the San Josef". The Indefatigable calls the Bellerophon "the
  seventy-four" (18,814). In one ship a name is had, in the next it is not.
- It did harm here: with ships called by their rig alone, "the cutter" was the Nimble to one and the
  stranger to another (19,854, 19,993: the Indefatigable took the Nimble's private signal for the stranger's).
- Code (READ): a name belongs to the DECK: `lookout.name_had(world, vessel, own)`, `boats.called`. A person carries none
  of what he knew. By design (package 95). Carried kin: **258**, 133, 255. The person's own memory: **new** as a fault.
- A mend: a person who has had a ship's name keeps it aboard another; and a squadron's ships know one another by name on
  every deck. Not checked: why `name_sure`'s consort rule gives the name on two decks and not on the other three.

### Note 5: hands, stores, spares and items between ships

> Transfer of hands, stores, spares, and items between ships, either by boat, or when close enough abstracted as realistically explicable.

What the game has today (READ):

| | |
|---|---|
| hands, and persons for good | `transfer ... to the "Fly"`: by name, or by count and rating; only between the player's ship and one that is his to man; by boat, 12 a load, or by the gangway within 30 m (`world/transfer.py`) |
| persons on a visit | `send the boat to the <ship> with / for <persons>`, within a boat's pull |
| letters and small things | `give <thing> to <person>`, in hand, and so in the boat with the man who keeps it |
| stores, water, spares, powder, guns | no order found: provisions and water come from a port only (`orders/port.py`) |

Nothing of it to a ship with a captain of her own, other than visits. A wanted thing, not a fault. Not carried by my search.
A mend is a new order, and rests on 303 and note 7. In the saves nobody tried to move stores.

### Note 17: waking when a gun fires

> Waking when a gun fires at once, rather than after the summary report of shots fired. Someone can tell the instant a ship fires a gun, reasonably, especially their own, and an enemy ship if firing in range and in sight.

One gun was fired in this game, by the Harpy, and it shows the note twice over (TRIED):
- 18,132 `fire a gun to leeward`: "No. 5 larboard gun fires as soon as it is ready." The log has "Fired one gun, the shot into
  the sea" at 18,180, the whole minute; her captain and officer, both standing by for "the guns fired", were woken only then.
- **Nobody else heard it.** The Nimble's officer stood by for "a gun heard" and was woken by his five minutes (18,185). No line of a
  gun in any other ship's log, though five of the six saw her run her guns out (17,951) and the Nimble had her at three miles (17,376).
- A second "Fired one gun" at 18,300. Probably the captain's earlier order (17,792, "No. 1 larboard gun fires as soon as it is cast
  loose"), which he had taken for lost and given again. NOT CHECKED.
- A signal gun is logged as shotted.
- Code (READ): `combat/action.py` `tick_action` writes the ship's own fire once a minute (`battery.minute_line`). A gun
  heard is written by `far_action._guns_heard` alone: far-off fights, the player's ship only. "Opens fire on us" is said at the shot.
- Carried in part: package **139** (guns fired in sight or hearing on every log). **New:** one's own gun a minute late; "a gun
  heard" can be waited for and never comes from a ship near by.
- A mend: a line and a waking at the first gun of a fire, the minute's sum kept; the sound to every hull in reach.

### Note 4: the director's seating

> Director seating of Claude CLI

Carried **261**. The saves (TRIED): the player to the director (5,520) "you can't seat anyone directly, but if you want anyone
seated, tell me their station or name and the ship name and I'll seat them." The six officers seated at 7,433 to 7,460 were the owner's.
No `seat:` order in the world's orders. It mattered: from 22,828 the director knew the flagship's captain's seat was empty and
could only leave a note for a sleeping player.

### (a) The seventeen game-named saves

**What they are (TRIED as data, READ in the code): one is written each time a model's station is left.** Not faults, not ends of
the game. Written by `agents/remote.py`, `_default_save` and the seat's `_saver`, at `freesail-seed{the ship's seed}-tick{tick}.json`.
**The number** is the seed of the SHIP whose station was left; each ship of the game has her own. 10 is the San Josef's and the game's.

| number | ship |
|---|---|
| 10 | San Josef |
| 141615020 | Bellerophon |
| 2083299626 | Agamemnon |
| 52267886 | Indefatigable |
| 720254937 | Emerald |
| 1030323985 | Harpy |
| 1636926147 | Nimble |

| tick | whose leaving | why |
|---|---|---|
| 3,994 | San Josef's captain | its own word, for the save and restart the player asked |
| 4,056, **six files, not seven** | the six consorts' captains | "its session ended": the owner closed that game. He began again from c1 (4,050), so this branch is not in c2 or c3 |
| 18,018 | the admiral, aboard the Bellerophon (so her number) | its own word |
| 30,660 | Harpy: captain and officer (two leavings, one file) | the client disconnected |
| 30,720, four files | seven leavings in four ships: Agamemnon 2, Bellerophon 2, Indefatigable 2, Emerald's captain | the client disconnected (1), its session ended (6) |
| 31,098 | Nimble's officer | client disconnected |
| 31,260 | Emerald's officer | client disconnected |
| 31,691 | Nimble's captain, aboard the San Josef | client disconnected |
| 31,723 | the director | client disconnected |

So "one per what": **one per ship per second**. Two leavings in one ship in one second share a name, and the later overwrites the
earlier; it holds the earlier leaving too, so nothing is lost. Every one holds the WHOLE game, seven ships.
- **No fault's account in any** (searched for the fault's keys, a trace, "clock.stopped"). The game did not fault.
- From 30,660 to 31,723 all thirteen remaining seats went, by disconnection or session's end, with the player asleep: the sea
  went on with nobody seated until 33,583. Why the clients went is not in the saves.
- Carried **294**: their checkpoints do not open; the file does, by replay. The trunk names them by the game (`save_name`).

### (b) The two builds

- `builds` holds ONE entry in every save, the build that wrote it: `599b92a006...` to 4,056, `d7b576f72c...` after (TRIED).
  So c1 was not taken up from its checkpoint: the newer build played it again whole from its orders (READ).
- Orders, journal and stations of c1 are the beginning of c2's, and c2's of c3's (TRIED). Nothing the owner or a model did was lost.
- **The words of the log did part, early and slightly** (TRIED, by the log's marks): the San Josef's between her 100th and
  110th line (ticks 215 to 300), the consorts' by tick 60. The counts of lines and nearly all ticks stay the same to 3,600.
- NOT CHECKED: which lines. I stopped that comparison to answer the owner's question. My own replay on the gate tree (a third build,
  on Linux) parts from c3 at tick 0 by the game's own report, in the Agamemnon, and still keeps the same scenes.

### (c) The timeline

| tick | what |
|---|---|
| 0 to 3 | the player seated as the San Josef's officer; models at the captain's station of all seven ships |
| 2,825 to 4,809 | Mr Murray's journey (note 7) |
| 3,994; 4,050 | San Josef's captain stands down by its own word; seated again, with the director |
| 4,276 to 4,346 | the player's `The boats`, `Go to the boat`; tells the captain that "go to the boat" serves better |
| 5,771 to 5,869 | note 6 |
| 7,433 to 7,460 | an officer seated in each of the six consorts |
| 11,737 to 11,897 | No. 213, all captains: five go by boat (orders under note 7) |
| 12,307 to 13,047 | aboard the San Josef: Phillips, Campbell, Potter, Llewellyn, Marshall |
| 13,477; 14,153 | Phillips `come aboard`; home rightly in the San Josef's launch |
| 14,094 to 14,673 | the others' `come aboard`: "The launch is away already" |
| 14,214; 14,220 | the player asks leave to sleep; Hallam "I have the deck" |
| 14,673 | Indefatigable `...for Captain Campbell` |
| 14,951; 14,971 | Emerald's and Bellerophon's boats away, with Mr Wallace, with Mr Bennett: neither comes back with them |
| 15,216 | Potter `come aboard`, the San Josef's launch |
| 15,295 | **Hallam** down into the Indefatigable's boat; the command devolves on the sleeping player |
| 15,993 | Agamemnon `send the boat to the three-decker for Captain Marshall` |
| 16,134; 16,217 | **Hallam in the Bellerophon; Potter in the Indefatigable** |
| 16,272; 16,899 | Indefatigable again for Campbell: takes **Marshall** |
| 17,090 | Hallam `come aboard`, the Bellerophon's launch |
| 17,160 | Agamemnon's boat, for Marshall: takes **Campbell** |
| 17,426 | Llewellyn `come aboard`, the San Josef's launch |
| 17,826 | Campbell home (Marshall was fetched, Campbell landed: a second exchange that came out right) |
| 17,835 | Indefatigable `send the boat to the seventy-four with Mr Potter` |
| 17,886 | the Bellerophon's launch lands **Potter in the San Josef**; Hallam in no ship |
| 18,018 | **the admiral's station stood down by its own word** |
| 18,418 | Emerald's boat, for Llewellyn: takes **Potter** |
| 18,467 | the San Josef's launch lands **Hallam in the Emerald**; Llewellyn in no ship |
| 18,627; 18,814; 19,756 | Marshall, Potter, Llewellyn home, their stations whole |
| 19,764; 20,842 | Emerald `send the boat to the San Josef with Mr Hallam`; Hallam home, his station empty |
| 19,858 to 25,763 | the director steers the orders' cutter; she comes within a cable (about 25,740), delivers nothing, and is gone out of sight at 25,800 in clear weather |
| 22,828; 23,422 | Mr Fairlie to the Indefatigable; never back |
| 26,022 | the director lays the port admiral's letter on the San Josef's cabin table |
| 30,487; 31,052 | Nimble's captain `send the boat to the San Josef with me`; aboard her |
| 30,499; 30,518 | Mr Lidgett, Mr Slater to the Bellerophon |
| 30,660 to 31,723 | every station left (table in (a)) |
| 33,583 | the player wakes: `the glass on agamemnon`, `what is in sight`, `what is in hand` (not understood), `the things`, `the people`, `where is captain hallam`, `the letters`; saved |

Captures, prisoners: none.

**The orders never reached the squadron.** The cutter carrying the port admiral's letter could not be boarded ("has no captain of
her own to receive the boat", 212) and vanished at 15:10 (25,800).
**New, and it cost the squadron its afternoon (TRIED):** every ship lost her in the same minute, in clear weather, two cables from
the Nimble, just after the director's `ship "the Falmouth cutter": order fill away` (25,763). The captains hailed and telegraphed about it for an
hour ("no dispatches received vessel gone", "suspect vessel is enemy"). `world/ships.py`, `tick` and `_arrived` (READ): a far vessel
whose plan is empty, or whose last leg is home, is `done` and taken out of the world where she lies, seen or not. Which of the two
ended her here: NOT CHECKED. I found no carried entry for it (163 is the letter's side). The trunk's `ships.py` is the same. The letter is on Hallam's cabin table; nobody is at his station to read it.
A second cutter was sent at 28,816 to Captain Potter, whose station is also empty.

### (d) Carried or new

| note | carried | new |
|---|---|---|
| 7 | 303, 212, 133, 163, 309 | a person abroad read as "on the quarterdeck" of his own ship; a visitor his host cannot reach; the boat's name wrong in "came aboard"; the dead seat; the dispatch cutter gone from the sea in plain sight |
| 3 | 257, 216 | the dead seat would meet a prisoner too |
| 6 | 291 (mended on the trunk), 295, 296 | the refusal gives a player the word `hand_over`, which he cannot say |
| 14 | none found | all of it |
| 2 | 258, 255, 133 | a person's own knowledge of names |
| 5 | none found | no order for stores, water, spares: a wanted thing |
| 17 | package 139 in part | own gun a minute late; "a gun heard" never comes from near |
| 4 | 261 | none |

Not met by these saves: 167 (nobody commanded a boat), 300 and 302 (no leaving for good; but 300's case, a stand-down in a
consort that comes back held, could touch any of the 30,720 files loaded by another build; NOT CHECKED).

---

## The single-ship games and the view (the second reader)

A reader's report. Findings only: nothing was mended, no tracked file was changed.

- "The gate" is the tag gate-m8a (`S/wtGate24`). "The trunk" is 4e4f8b9b (`S/wtTrunk24`).
- TRIED: I ran it (a replay, a probe, or the drawing code under node). READ: I read it in the code, the data, the docs, or in the save's own journal of orders and driver lines. NOT CHECKED: said so.
- A replay is not the owner's game itself. Every long one parted from it at some tick (the cutter's ship's log excepted). Orders and their ticks are the owner's own in every case; the game's ANSWERS quoted after the parting tick are the replay's and may differ in figures from what he saw.
- Trunk against gate (TRIED, by diff): the trunk is the same as the gate in every file named below, except `freesail/ui/server.py`, `freesail/api/viewer_ships.py`, `client/app.js` and `client/scene.js`, which differ only for the setting of the ships drawn (note 1). So every finding below but note 1 stands on the trunk.

## Part I. The notes

### Note 13. Bailing; and why the cutter foundered

> "For ships/boats with no pumps, bailing water for a slow or even automatic method of lowering water in the well."

#### What the save shows (m8a-gate-dartmouth-cutter-foundered; TRIED, the ship's log replays to the same digest as the owner's)

| Tick | |
|---|---|
| 1916 | "the Blackstone two cables to larboard of her track, in five cables; the Homestone on her track" |
| 1860, 2210 | the pilot's hail; his acceptance is answered only after she has struck |
| 2127, 2149 | the owner comes up half a point, then again (168 degrees) |
| 2161 | "She has taken the ground forward, on the Blackstone (rock): one fathom of water by the chart, and she draws 9 feet; she struck at six knots, heeling 3 degrees, the tide rising." "The carpenter reports her stove on the rock and making water." "She took the ground on the flood; the master thinks she will float as it makes." |
| 2176 | "The pumps suck…" and, the same tick, "The pumps are losing: 52 tons an hour coming in against 25 pumped" |
| 5540 | the leak-stopping begun (three hours' work) |
| 5677 | a kedge laid ninety fathoms N by W; never hove on by order |
| 6564 | a sail being fothered (an hour and a half's work, 19 of 20 hands) |
| 8156 | the captain into the boat |
| 9953 | "She has bilged on the ground and filled…; the pumps lost her at 05:36." |

#### Why she foundered

1. **She struck 162 m (0.87 of a cable) from the rock**, in 8.4 m by the game's own chart plus 4.87 m of tide (TRIED, a probe of the chart at her place). `freesail/world/chart.py:danger_under` gives every rock a reach of at least a whole cable (185 m), at the depth of its head: 3.0 m above datum, so 1.87 m of water for a hull drawing 2.6. **The game's own sailing directions tell her to pass closer than that**: "give the Blackstone half a cable" (`data/ports/dartmouth.yaml`, its passage file, and the pilot's own words at 2220). Following the pilot strands her.
2. **She could never have floated off, and was told she would.** She struck at the very top of high water: 4.87 m, against 4.90 m at the next one and 4.96 m the most in two days (TRIED). She needed 5.6 m. The words come from the world's "rising" flag, true by an inch or two (`freesail/world/ground.py:_strike`, `_masters_word`), and the epitome in her own log (tick 532) had put high water already past.
3. **The leak was twice her pumps**: 51.9 tons an hour against 25 (`ground.py`, LEAK_ROCK_M_PER_H 0.6 by the square of her speed over 4 knots). It never lessens as she fills or the tide leaves her (`freesail/world/water.py`). At half her displacement (FOUNDER_SHARE 0.5, about 53 t) she is lost: two hours and ten minutes, TRIED and agreeing with my arithmetic.
4. **Nothing he could order would have served in time** (READ, the hours from the data files):
   - Stopping the leak takes 3 h (`data/evolutions/plug_shot_hole.yaml`). Begun the instant she struck it ends at about 12,975; she was gone at 9,953.
   - Fothering takes 1 h 30. Begun at once it would have been done in time, but `water.py` tears the sail off the next tick while she is aground ("The fothered sail has gone from under her"). It can never serve a ship aground, and the order is accepted without a word of that. This was not shown in the save, for she was gone before it was finished.
   - The kedge: `ground.py:_heave_off` wants about 390 kN by my arithmetic, short 0.73 m on rock; no kedge gives that. Not tried.
   - Nobody tells the player that she is lost, or that the work he has ordered cannot end in time.

#### Bailing

- Boat, no pumps (TRIED): 8736 and 21442 'man the pumps', "She has no pumps in her file: nothing to man."; 8740 and 21452 'bail water', "'bail water' is not an order this ship understands."; 21440 "three inches of water, and gaining."; and at 21444 the damage report says "none".
- READ: the word "bail" is nowhere in the code or the vocabulary.
- **New.** The Blackstone's reach is new too; kin of 266, 242 and 287.
- **What a mend would have to change.** Bailing: a verb, and a slow rate, perhaps by itself, for a hull with no `pumps:` (`water.py`'s pumps), and hands taken from the oars for it. It touches the boats' swamping rules (`boats.py`) and the well's words. The rock: the reach in `danger_under`, or the sailing directions; it is shared by the warnings, the planners, the pilots and every grounding test, and by all rocks charted as points. The words at striking: compare the tide she needs with the tide to come. The leak: whether it eases with the head of water.
- NOT CHECKED: whether other ports' directions also pass inside a cable of their rocks. Worth one sweep of `data/ports`, since the fault is general.

### Note 14. Taken below to write, and out of step after

> "Being taken below and returned to the deck automatically for drafting and writing causes desync in position, orders are refused until manually going below and coming up again, even though everything appears to show that I am back on the deck as far as instruments go."

**Proven (TRIED, the schooner):**
- 4436, the draft of a manifest: "The captain went below to his cabin; the deck is the officer of the watch's."
- 4736: "Mr Travers came on deck, the writing done."
- 26215, 'get under way and steer north by east': "You are in the cabin; go on deck to work the ground tackle."
- 26219, 'come up on deck': "You are on the quarterdeck already."
- 26220 below, 26222 on deck by hand; 26225 the same order, accepted.

**The cause (READ).** Where the captain is his own master (`people.py`, `person.mirror = nav.master`) he has two places, his own and the master's.
- `books.py:_in_the_cabin` sends BOTH below. When the five minutes are up `reckoning.py:Master.tick` brings back only the master's.
- `movement.py` (about 461) judges a deck order by the captain's own place, still "cabin"; the readings and 'come on deck' (`orders/people.py:_move`) read the master's, "on deck".
- `free.py`'s letter goes the same road.
- A captain with a separate master is, by the function's own docstring, simply left below with no return.

**New** (kin of 291). **A mend** must set both places on the return, or keep one place for both. It touches the rule for sights and the day's work written on purpose at `movement.py` 455-461, and old saves' replays: orders refused then would be accepted now.

### Note 19. The inner harbour of Cartagena

> "It doesn't seem possible to get out of the inner Cartagena harbor, even in a tartane, as the harbor shoal extends to cover basically the whole mouth, and does not seem to be deep enough to traverse, at least on the 12th and 13th of March 1805."

- **He is right: she cannot pass at any tide (TRIED, on both trees' chart).** The inner basin (Espalmador grande, 37.5910 N, 0.9852 W, 8.6 m; the quay at 37.600 N) is shut from the road by a bar across 37.5865 to 37.5890 N. Sampling every 10 m, the best way out has 0.0 m at datum; every 55 m, 0.5 m. The tide there is 0.17 to 0.50 m all day, on 12 and 13 March and on 12 and 13 May alike. She draws 2.38 m.
- **The two saves I have do not show the attempt.** They are dated 12 May, not March, and she STARTS outside the bar, in 27 m at 37.5803 N, 0.9849 W, and never enters. She got under way at 25625 and was at sea off Escombrera by 34765, without grounding (TRIED, replay).
- In the port file (READ) the anchorage, the mooring and the quay all lie inside the shut basin, and the course out, 180 degrees, runs over the bar. The boat and the pilot reach her only because their errands are timed and not sailed.
- **Carried: 99** (the owner's note is already added there). No urgency beyond that: the scenario's start lies outside. A mend is the chart's; I did not look at its sources.

### Note 8. The sweeps

> "I had expected the sweeps would be in as a part of the full implementation of Package 90."

- **They are not in; the hull has them only as words (TRIED).** Xebec, tick 0: 'out sweeps', 'in sweeps' and 'man the sweeps' all answer "Her sixteen sweeps, three men to each, are kept lashed inboard this cruise; in a calm she lies at her drift till a wind comes."
- 'the sweeps' answers "…did you mean 'in the sweeps' or 'out sweeps'?", so it suggests an order that is always refused.
- READ: `freesail/orders/sweeps.py` always refuses. `data/ships/xebec.yaml` alone has a `sweeps:` block (sixteen, three men each, with thrust, power and tiring figures) and nothing reads them to move her. The tartane, where he also ordered 'out sweeps' (228623, off Oran, becalmed at anchor), has none: "She carries no sweeps." (TRIED).
- **His expectation was fair.** `docs/design/Plan-Package90.md` ruling 6 says "Now, as a fit: sixteen sweeps of three men"; `docs/design/Report-Package90-Xebec.md` 15.2 books the working sweeps "for after the gate (the owner's X-10)", and `M7-WorkPackages.md` holds A7 "booked and not launched; I tell the owner so". It has no carried-fault number.
- **A mend is A7**: an evolution to run them out; thrust by the oars' physics (`physics/oars.py`) for a hull that is not a boat (code asks "is it a boat" by asking whether it has oars); men taken from the guns and tiring; the captains' and models' words for a calm; and which other hulls carried them.

### Note 9. Full and by; keep her full; a good full

> "Full and by versus keep her full versus keep her a good full, the differing trims of each and of other variants, and the helm holding to each as with full and by."

- **All three are one order today (TRIED).** Xebec 37517 'keep her full': "Helm ordered: keep her full and by." 40124 'keep her a good full': "Helm ordered: keep her a good full; keep her full and by." The master repeats the words and does the same thing.
- READ: `data/vocabulary.yaml` (about l. 188) lists them as synonyms; `orders/verbs.py` (about 3097) sets one helm mode; `physics/hull.py:full_and_by_angle` finds one angle, with fixed margins of 2 and 8 degrees and a limit of 7 points.
- The order also hauls the sheets in for close hauled, whichever words were used (40125, "haul in for the helm… for close hauled, 41° on the larboard bow").
- Sampled on the xebec she held 41 to 50 degrees apparent under all plain sail, 55 to 62 under the small lateens, at 3 to 5.4 knots (TRIED).
- **New** (kin of 160). **A mend** needs separate entries, a margin kept with the helm order, and a trim that goes with it, eased a little for the good full. It touches the starter books and captains' rules that say "keep her full", the truths measured at full and by, and saved helm orders.

### Note 10. The enemy's smoke and our roll

> "The enemy's smoke still moves up and down by the roll of the player's ship."

- **Confirmed on both trees (TRIED, the drawing code under node).** An enemy 500 m abeam with our ship rolling 6 degrees: her smoke is placed at 56.8 m high where it should be 5.4. At 1000 m the error is 109 m. Rolling the other way it is pinned to the water.
- **The cause (READ).** The ship and the sea are drawn with heel PLUS roll (`client/app.js:drawShipGL`, `painter.js`), but `client/scene.js` places another ship's muzzles with our heel alone, in three places: her smoke (`othersRounds`, `roundsFor`), her flashes (`othersFlashes`, `flashesFor`), and her night signals (`nightIn`, `nightOf`). Her lanterns are right.
- **Why it came back:** the test for it (`tests/test_ship_gl_ships.py::test_a_point_of_a_ship_in_sight_holds_its_place_in_the_world_as_she_heels`) heels the ship but never rolls her. The owner's note 9 of 10 December was thought mended by it. No carried number: **returned, new to the list**.
- **A mend:** work out the sea's roll first in the scene and pass heel plus roll to all three, and make the test roll. It moves the pictures the models are shown. A small, contained change, and the largest gain for its size of the view's notes.

### Note 16. The guns' work against the firing

> "Guns firing process in viewer should match the actual firing (gun recoils and fires in sync, at least)."

- **Two clocks (READ).** Flash and smoke: `client/scene.js:servedRounds`, by tick and moment within it, and for guns fired on the roll moved LATER to the next drawn roll, up to a roll and a half. Recoil: `client/app.js:noteAction` with `projection.js:firingsBetween`, at the snapshot's whole tick, all guns together, with no roll. The gun being "run in" comes from the snapshot itself, on a third timing.
- So a gun recoils, and may stand run in, before it flashes; worst with 'fire on the up roll' and 'the down roll', which the owner ordered (xebec 52505, 54410, 54856).
- NOT CHECKED: I did not watch it in a browser.
- **New. A mend** drives recoil and run-in from the same served moments as the flash. It touches only the picture.

### Note 17. Waking when a gun fires

> "Waking when a gun fires at once, rather than after the summary report of shots fired. Someone can tell the instant a ship fires a gun, reasonably, especially their own, and an enemy ship if firing in range and in sight."

- **Compression eases only on an URGENT line** (`freesail/ui/server.py:_on_event`, `_ease`). READ, with ticks TRIED on the xebec:
  - **Our own fire** is said once a minute, on the minute (`freesail/combat/action.py`, about 118-131), and is never urgent: it never eases. Fire was ordered at 52570; the first words are at 53040, "Nine shot at a brig-sloop of war: four over and five wide.", and are routine.
  - **Fire at us** is said and eased at once, but once only for each ship that opens: 53308 "A brig-sloop of war opens fire on us at 7 cables."
  - **Hits** wait for the minute. **Guns between others** ("guns heard") are notable and never ease.
- **A fault beside it (TRIED):** the first line of our own fire is meant to be NOTABLE by the code's own comment. "Opened before" is read after it has been set, so that is true only if the first shot falls on the minute itself. At 53040 it was routine.
- **New**; kin of the booked floor of waking (CarriedForward l. 433, package 139). **A mend:** a line at the discharge itself, at least the first of an engagement and the first after a lull, that eases. Its severity is shared: the code's comment says every discharge once woke a model officer, so easing for the player and waking for a station should be parted. It touches logs, digests and the models' cost.

### Note 12. The view when the player is in a boat

> "WebGL viewer should depict and follow the boat hull when the player/subject is in a boat."

- READ: for any hull with oars `ui/server.py:ship_drawing` returns nothing but "a boat under oars, with no rig to draw". That is not even true of the sixteen-foot yawl, whose file has a mast and a lug.
- `client/app.js:takeFollowedShip` then drops the ship but leaves the WebGL canvas up. **It holds the last picture of the ship he has left, frozen**, and dragging it does nothing. NOT CHECKED in a browser.
- The moment: the cutter, tick 8156, and everything after it.
- **New. A mend** in two sizes: clear the canvas and say so (tiny); or draw the boat, which needs a hull and a plan of her thwarts, oars, mast and lug, the camera's distance scaled to her, and the parent ship drawn among the others. What draws others is `api/viewer_ships.py`.

### Note 15. Smooth motion between ticks

> "Possibility of interpolating motion for the player view, for smooth depiction of the ticks and movement?"

- **Possible, and half there (READ).** `client/app.js:gameNow` already keeps a smooth clock between snapshots, and the sea, flags, flashes, smoke and sun use it. Her heading, heel, sail angles and place, and the other ships' places, are taken raw from the newest snapshot, so they step.
- Snapshots come every tick at 1x, every 10 ticks at 10x, every 60 at 60x and above (`server.py:snapshot_interval`), so the steps grow with the speed.
- **New (a wish). A mend** keeps the last two snapshots and draws between them, a snapshot behind the truth; jumps (a dismasting, a change of subject, a load) must not be drawn through. The coast and the camera's bearing must follow the same clock. It must agree with note 16's mend: do them together.

### Note 1. How many ships are drawn

> "Is there a max amount of ships rendered in the viewer currently? It should be a setting, and the default should be the amount of full-detail ships currently set as max."

- **At the gate: yes, four**, fixed in two places (`client/scene.js` SHIPS_MAX, `api/viewer_ships.py` SHIPS_SERVED). READ.
- **On the trunk it is what he asks**: the setting `view.ships_most`; left unset it is as many as may be at full detail, never fewer than four; the models' pictures keep a limit of twelve. READ. **Carried 270, merged.** Nothing more to do but tell him.

### Note 18. Lights ashore

> "For stand-ins/mark depictions: windows, lighting at night, and specific marked lights depicted. Aim to match the coziness of a ship's lights at night, but at settlements and buildings on the shore when within range and at night. Lights in windows can be uncommon/reserved for certain marks/mark types, or even by region and historical accessibility. Consider depth of implementation necessity, reasonable distribution of lights throughout inhabited marks probably enough outside of marked specific lights."

- READ: nothing ashore is drawn but land. `freesail/api/viewer_coast.py` raises stand-in land 6 m and adds round rises for hills, headlands and the like: no building, no mark, no window and no lighthouse's light. `client/shipgl.js` lights only ships (sixteen lamps in all, four to a ship).
- The game does know its lights: they are seen, named and taken bearings of (the Lizard lights, schooner 58801, 60048).
- **Booked in part**: marks and dangers as a pilot after the gate (CarriedForward l. 435); kin 242. The windows are **new**.
- **A mend**, smallest first: draw the lights the game already lights, with their range and character; then marks with a kind; then windows, spread by a kind of mark and an hour of night. The shared budget of sixteen lamps will not serve a town: windows want to be glowing points, not lamps.

### Note 20. The stand-in land

> "The stand-in land is actually pretty solid. It's not fully ready, obviously, but it was surprisingly usable so far in areas not intended to be done yet (Dover, Oran)"

Praise; nothing to mend. What the saves show (TRIED): the tartane ran to Oran, took the pilot of Oran (219900), anchored in twelve fathoms a mile off (221232) and sent her boat to the beach for the prices; the Neufchatel took bearings of Blanc Nez, of Calais and its watch-tower (12126), and of both South Foreland lights by name (63519), and anchored off Deal. The one mishap on such ground is the tartane's at 292827 (35.781 N, 0.856 W, west of Oran): 2.8 m by the chart, aground with the pilot of Oran still aboard. She came off by her kedge half an hour later. NOT CHECKED: whether a shoal belongs there.

### Note 11. Leeway and tideway: figures for a trial, no judgement

> "Let's consider a trial on leeway and tideway versus reality and physical expectations, as I think it may be just slightly out of tune with reality, though I would not say so without some testing of it against a real life standard, or an accurate physical simulation considering every important factor."

**Where they are worked out (READ).** Leeway: `physics/integrate.py:_update_readings` (the angle of her drift through the water), its side force from `C_LAT_LIFT` in `physics/hull.py`, read out by `api/readings.py:_leeway`. Tide: `world/tide.py` (`at`, `height_at`, `stream_at`, `area_at`), laid on her by `core/world.py:_tick_tide`.

**Already carried:** CarriedForward l. 42, "Leeway under reduced sail shrinks where Moore and Steel have it grow, and is large with little way on."

**What she did in these saves (TRIED, sampled every 60 to 300 s):**

| Hull | On what point | Wind, kn | Way, kn | Leeway, degrees |
|---|---|---|---|---|
| Xebec | full and by, apparent 41 to 50 | 9 to 16 | 3.4 to 5.4 | 3.8 to 5.2 |
| Xebec | the same, apparent 55 to 62, small lateens | 10 to 12 | 3.6 to 4.2 | 2.7 to 5.5 |
| Xebec | the same, little way | 9 | 2.9 | 6.4 |
| Tartane | beating out of Cartagena | 20 to 28 | 4.5 to 8 | 3.9 to 5.7 |
| Tartane | full and by, apparent 48 to 49, on passage | 10 to 17 | 2.7 to 4.5 | 3.8 to 4.9 |
| Topsail schooner (Neufchatel) | full and by, apparent 43 to 61 | 17 to 19 | 6.2 to 7.7 | 3.9 to 5.6 |
| Topsail schooner (Neufchatel) | the same, apparent 52 to 62 | 5 to 11 | 3.5 to 6.5 | 1.9 to 2.5 |
| Tartane | just after tacking | the same | 2 to 3 | 9 to 31 |
| Cutter | apparent 56 to 72 | 12 to 13 | 5.0 to 5.8 | 0.8 to 1.8 |
| Schooner | close hauled, apparent 47 | 6 | 3.2 | 2.6 |
| Schooner | apparent 59 to 75 | 4 to 6 | 1.9 to 3.1 | 0.8 to 1.2 |
| Ship's boat | getting way, then under way | 12 | about 1, then 2 to 3 | 9, then 1 to 3 |

**The streams she was in:** the Goulet de Brest 3.9 knots toward 260 (xebec 8940), where the master allowed "the ebb, four knots and a half to the W by S"; off Brest 0.5 to 1.7 knots; mid Channel 0.1 to 1.2 knots, turning between 65 and 245 (schooner 187,200 to 288,000); off Dover 0.2 to 2.3 knots, turning between 56 and 236 (Neufchatel); Cartagena 0.5 knot to the E, always, inside the road too; off Oran 0.5 knot to the W, always.

**For the trial:** (a) the same hull, wind and sea at full, reduced and double-reefed sail; (b) leeway against way through the water, below 3 knots especially; (c) the stream at named places against the atlas, springs and neaps; (d) the Cartagena current inside a harbour, which looks like a coast's figure applied to the road. NOT CHECKED: whether any figure is right.

## Part II. The saves, one by one

**Loading, all eight (TRIED).** The loader's first check accepts all eight on both trees and refuses none. It says, for the seven played alone: "It was written by another build, and is replayed from its orders under this one's rules (written by m8a, rules d7b576f72c349a2a; this is m8a, rules 67d7f3a085d1b12c)." The trunk says the same with its own rules, c996e67021120bd3. So the owner played neither the bare tag nor the trunk. **The replay behind that check was run on the gate for all but the shorter of each pair; one save then fails: the convoy.** On the trunk I ran only the convoy's replay; the rest are NOT CHECKED there.

### m8a-gate-spanish-convoy-encounter (17,698). IT DOES NOT LOAD

- "Small Convoy Encounter - Spain v3.3", 12 June 1805, 05:00; the Atrevido, a xebec, with La Reina de las Dos Sicilias in company, against the Harpy and the Lynx. An older build wrote it (m7).
- **TRIED on both trees: the replay stops at tick 11,712 with a bare error**, `ValueError: No ship named 'la-reina-de-las-dos-sicilias' is on the sea; the sail: Robin, Lynx.`
- The cause: the replay is another game by then, and in it La Reina goes down at 11,295 ("A polacre of war has gone down; her people are in the water and her boats."). In the owner's game her captain was at his station until 17,224. The next act kept for him finds no ship, and `freesail/core/replay.py:give_acts` raises (from `core/acts.py:target_of`, `world/crews.py:station_world`).
- **Kin of carried 252**, which is worded for a boat's station and for `restore_hull`; this is a whole consort lost, by the acts' road. Its mend (package 138) is in neither tree. **This save is a ready test for it.** NOT CHECKED: package 138's branch.
- In what does replay: note 17 again, our own first shot said at 5400, a routine line, and never eased.
- "The glass on all", "the glass on the nearest stranger" and "the glass on a brig" are refused while the thing is only a sail; 3815 and 3827 'Hail her…' and 'Hail Reina…' are refused where 'Hail the polacre…' is taken. The officer's own first hail (630) was refused by its form too, and he told the captain it had gone.
- 391: sent for to the cabin, the officer orders 'go to the cabin' and is refused, "a man goes there when the captain sends for him"; he had been sent for at 345 and arrives by himself at 405.
- The line of the log at tick 0 names the model at the officer's station; that is a private save's own matter.

### m8a-gate-dartmouth-cutter-foundered (43,973)

- "A King's Cutter in Dartmouth", 12 June 1805, 05:00 to 17:13; the Sherbourne. The ship's log replays identical, 282 lines. The boat's log parts between 7800 and 8156 (TRIED).
- For her loss, note 13; for the view, note 12. Also odd, all TRIED in the replay:
- 2176: "the pumps suck" and "are losing" in the same tick.
- "Only 19 hands to fother a sail over the leak; the rest are plugging the shot holes." There are no shot holes; it is a rock's leak.
- 6359: "A gaff sail is not furled on its spar; take it in instead."
- 8156: "Mr Bowen went aboard the sail." 8157: "the captain aboard **the the** Sherbourne's boat."
- 9953: the ship is lost with her people, and the captain, in the boat a few cables off, is told nothing of survivors or of what it means. The boat's own log has only "A cutter has gone down", not her name.
- The boat: 8333 "she draws one feet of water, no water"; 8593 aground "on mud: no water by the chart, and she draws 1 feet"; she lies there to the end, most of a day, oars ordered in vain; "Pulling SW" is accepted aground.
- 'Pull for dartmouth' "No sail or shore answers to 'dartmouth'", while her log gives Dartmouth's bearing and 'steer for dartmouth' is accepted at 8532.
- 41522: "provisions for 0 days". The game goes on with nothing to do and does not end.

### m8a-gate-merchant-schooner-st-marys-to-falmouth (144,817) and …-falmouth-to-hostile-roscoff (288,372)

- "A merchant schooner, British, and free", 21 June 1805; the Speedwell. The first save's orders are exactly the second's first 220 of 371. St Mary's to Falmouth, 21 and 22 June; Falmouth to the channel of Bas, 23 and 24 June, ending off Roscoff under American colours at 13:06. The ship's replay runs to the end; another ship's log (the Haabet's) parts at 33,600 to 34,200 (TRIED).
- Note 14 in full: 4436 to 4736, 26215 to 26225.
- **The anchors' knot (TRIED; NEW as far as I can find in the list).** 114761 to 120971, an hour and three quarters. Riding to the small bower with a kedge laid ninety fathoms off, each refuses for the other: "the small bower cannot be hove up while the kedge holds her… **Weigh the kedge first**, or unmoor" (117935) and "the kedge cannot be hove up while the small bower holds her… **Weigh the small bower first**" (117937). 'unmoor' answers "she is not moored; she rides at single anchor" (117926, 118146). Every road the game names is refused.
  - It came apart only by 'get under way' (119244), and then by the kedge dragging.
  - Code: `evolutions/scripts.py`, the weigh's `check` (about 13560-13600); it needs more cable than either has and offers an unmooring the ship's own state denies. A mend would let one cable be slipped or buoyed, or the boat weigh the kedge by its buoy rope, or the words name a road that works.
- 121472 'under way' is told "the small bower catted and fished", while she still rode by the kedge until 123013; 121500 "Riding by the kedge".
- 144733 'read "st marys manifest"' is refused, "Nothing of that name is known… You keep nothing, and nothing lies here."; 144739 'read the book "st marys manifest"' reads it out.
- 31806 to 32188: 'shape a course for Falmouth Outer Road by way of seven miles south of the lizard' and 'via 7 miles south of the Lizard' are refused, though the same place is taken as a plain destination (31339) and as 'via the Lizard then the Manacles'. The refusal lists the whole chart.
- 25583: one trip of the long-boat brings off 85 tons.
- 233461: a standing order every two hours to shape the same course: the player is steering by hand what the way by marks drops at each helm order.
- 165660 "A topsail schooner is within hail" in thick fog; 165830 'hail a schooner' "no sail is in sight". The same in the Neufchatel at 113379. The log speaks a stranger's hail and will not let her be answered.
- 206644, 207673: hoisting false colours is written twice in the same tick.
- 287107, off Roscoff: the harbour is bearing "W by S by account, three cables", with the Falmouth pilot still aboard, two days and a hundred miles on; 287113 he gives high water at FALMOUTH and "the flood is making now and serves".

### m8a-gate-tartane-out-of-cartagena (479,155) and …-2 (510,579)

- "A privateer tartane, in Cartagena", 12 May 1805, 05:00; the San Pedro. The second holds the first's 396 orders and two more.
- The replay runs to the end and parts at 58,200 to 58,800 (TRIED). Out of Cartagena, to Oran on 14 May, and westward to 18 May, 02:49, at 35.98 N, 4.20 W.
- Notes 19, 8, 11 and 20 rest on it.
- 292827 aground west of Oran: "one fathom and a half of water by the chart, and she draws 8 feet… the tide rising"; "the master thinks she will float as it makes". Here it was true, on sand or mud, with a kedge: "She is hove off by the kedge, and afloat again on the flood" (294660). The chain that lost the cutter is not wrong on soft ground, only on rock at high water. The well: "she is dry, the same as at the last sounding", and in the damage report four ticks later "gaining 1.9 tons an hour".
- The pilot of Oran, aboard at 219900, was still aboard at 292058, twenty hours on, six of them since she weighed, and two and a half leagues off. 'the pilot off' (286252) and 'hail the pilot cutter' (286249) are refused. With the Neufchatel's pilot, who left too soon, and the schooner's, carried from Falmouth to Roscoff, that is three saves in which the pilot's going is wrong. READ: the same code sends for him only while she is within the port's cruising ground (Oran's is 2 miles), is standing out with way on her, and is beyond the road; a tartane that drifts out in a calm can pass that window. I found no order that puts a pilot off. NOT CHECKED: which test failed at Oran and Falmouth.
- 246317, 246337: "The command devolves on Mr Pardo, the captain aboard **the the** San Pedro's boat." 246315 "Mr Lorente went aboard **the sail**."
- 275135: "the boat ahead on the tow-line, **towing ahead ahead**." 277897 'stop towing' is not understood, "did you mean 'stop the leak'?"; 'come alongside' ends the tow. 275130 'pull for northwest' is refused by the ship while her boat tows.
- 201664 'a mile and a half north of oran road' is refused where 'a mile north' is taken; the log itself says "a mile and a half" of everything.
- 28080 to 32859, beating out: "Land close ahead, on the larboard bow, a cable! She will be on it in two minutes." with room to tack; no harm.
- 28533: a standing order is refused as it fires; the anchor drags in the road's south-wester before she weighs.
- 465133: the boat cannot be hoisted in, "Too much sea"; after which the log nags "The boat towing too fast for her" to the end. Right in its sense.

### m8a-gate-xebec-action (56,736)

- "A Privateer Xebec off Brest", 12 June 1805; the Liebre. Her replay parts between 3000 and 3600 (TRIED); so the action's figures below are the replay's.
- Notes 8, 9, 11, 16 and 17 rest on it.
- 54840 she strikes, "14 of 113 hurt, one gun dismounted…"; 55440 "The butcher's bill: nobody hurt."
- Internal names in the log: "Keeping her station on **business-20** in Fly's company"; "British colours, the red ensign **over france**"; "the britain night book"; "There is no such part as **the a lantern**".
- 54331: "The pumps are losing: 21 tons an hour coming in against 21 pumped."
- 5107 'Tack ship' refused and accepted 34 seconds later (kin of 36 and 113).
- 55081 a captain's rule 'on passage' is refused, "She is hove to"; 55321 "Not a hand to be had for the pumps" as she fills; 55220 the parole is asked and answered for the player "in his own words"; 56333 and 56338, as a prisoner, 'go to the boat' and 'I have the deck' are refused.
- READ in the owner's own journal: at 56509 the ship that took him goes down with him a prisoner in her, "the water has beaten the pumps", and he saves 227 ticks later. NOT CHECKED: what became of him, for it is not in my replay. A prisoner had nothing he could do.

### m8a-neufchatel-cruise-anchored-in-deal (126,093)

- "Prince de Neufchatel Cruise", 12 June 1805, 05:00, off Dover, to 13 June 16:01, at anchor in the Downs since 118843. Her replay parts at 4200 to 4570 (TRIED); the rest is the replay's.
- **An inward pilot goes home before he has brought her in** (TRIED in the replay). Aboard at 111000 "to pilot her in", bound for the Downs; at 114000 "The pilot asks for sail to be shortened: his boat is coming off for him."; at 116340 "Mr Baker left her in the boat, clear of the Downs; the pilotage, £4, paid". She anchored in the Downs at 118843, without him.
  - READ: `freesail/world/dealings.py` (about 535-575) sends for him when she is beyond the road by a margin, making three knots or so, and farther from the anchorage than a minute before. That is taken for standing out to sea. She was standing west to round the South Foreland, as his own directions bid her. **New** as far as I can find. NOT CHECKED: whether it happened in the owner's game.
- 113978: 'Take in the stuns'ls' is belayed two seconds later by the wearing that 'Steer north' brings on, and she wears round with the studdingsails set and nothing more is said of them.
- 111314: fog signals kept "the bell… the drum", "the **britain** book's custom".
- She missed stays each of the three times she was put about (15267, 39064, 54104), close-hauled and in light and fresh winds alike; for the trial of note 11 perhaps. NOT CHECKED as a fault.
- 1121: 'take in the topgallant' asks which; correct and clear.
- Six lines of studdingsail booms and ten of sails "taken aback" and as many "filled again" at 108326 to 108512: long for one light air.
