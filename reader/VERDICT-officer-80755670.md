3cb5e8e6 PASS WITH FINDINGS; 6e134344 PASS WITH FINDINGS (one MUST); 80755670 PASS WITH FINDINGS: each does what it says, but two more things of the tripwire's kind still spoil a save's checkpoint, and an officer without the deck may now give a ship's order the captain has just forbidden.

Read and played at 80755670, beside 964960c8 (the trunk), 3cb5e8e6 and 6e134344. My reading is the play; the code's side is the other reader's. Python 3.11.18, Linux. The models were scripted stand-ins; no real model and no command-line agent program was started. "Observed" is played by me; "by reading" is not.

## In plain words

- The officer without the deck can now eat, drink, ask after their own state, go about the ship, read and draft the books, and do what the captain told them.
- They are still refused the ship's orders, by some 5,700 phrases tried, with one hole: the captain's *words* are searched for the order, and "do not set the royals" holds "set the royals". The officer may then set them.
- A save made while a model waits on a tripwire opens from its checkpoint, and the tripwire still wakes the model, after two saves and two loads.
- Two more things spoil a checkpoint as the tripwire did. **Asking for `the books` once spoils every later save of that game.** Sending down the topgallant yards or masts spoils a save made while the hands are at it.
- A game taken up by a fresh server now knows its stations. It holds after two saves and two loads.
- The saves made when a model leaves a consort do have a bad checkpoint. The file is not lost: mine opened by replay, and its checkpoint can be read by a mended loader.

## MUST

**M1 (6e134344). `the books` spoils every later checkpoint of the game.** OBSERVED.
- Any ship. The officer or the captain says `the books`, `draft a book` or `show the book`, or a model drafts one. The World then keeps a `Books`, which is not on the list, and keeps it for good.
- Every save after it: "the checkpoint beside it could not be read (CheckpointRefused: the checkpoint names freesail.world.books.Books, which a checkpoint may not hold)". `Book` is lacking too.
- It is older than these commits, but it is the fault 6e134344 mends, and 3cb5e8e6 newly opens the words to the player without the deck. On 964960c8 the player was refused them, and the save opened from its checkpoint.
- My saves then opened by replay, exactly on this build, and on 6e134344 too. A save whose stations' acts are not whole would be refused on another build (by reading, `check_replay`).
- Least mend: admit `Books` and `Book` by the tool, and give the census a world that has drafted a book.

## SHOULD

**S1 (6e134344). Sending down the upper spars spoils a save made meanwhile.** OBSERVED, older.
- The frigate, `send down the topgallant yards`: every save from the order to 1,200 s after. `send down the topgallant masts`: to 840 s. `cross the topgallant yards`: to 420 s. `strike the topmasts`: seen in the second it was given.
- "names freesail.evolutions.scripts._Rig". It is work done before a gale, when a player may well save. The save opened by replay.
- Least mend: admit `_Rig`; the census to hold a ship sending down her yards.

**S2 (3cb5e8e6). A word that forbids an order lets the officer give it.** OBSERVED, and new for the player.
- The frigate, wind SW 12 knots, seed 7, the player the officer without the deck. The captain: `tell the officer do not set the royals on any account`. The officer: `set the royals`. "Order: set the royals.", and all three are set. On 964960c8 it was refused.
- The same with `I shall tack ship myself at noon`: `tack ship` passes the deck's check (she then had not way enough to stay).
- **It need not be the captain.** The lookout, a model, said "sir, will you set the royals?", and the officer could set them.
- `tell the officer to steer west` then allows `steer north`.
- The word does not lapse: told to set the royals, the officer could an hour later.
- A model officer has had the same hole all along (`world/reports.py`, `told_covers`): it looks for the order anywhere in the words, and `told` holds other stations' words too. The commit makes the player's list the same, faults and all.
- Least mend: only the captain's words count; none that forbid ("do not", "never", "not to"); the clause to begin with the order; and for a course, the same course.

**S3 (older, by 3cb5e8e6 met sooner). The officer who goes to the launch cannot come back.** OBSERVED.
- `naval-cruise` at anchor, the officer without the deck: `go to the launch` hoists her out and mans her with ten oarsmen. Then `give way` and `come alongside` are refused, "level 1 is beyond the station"; `come aboard`: "She carries no boat"; and the captain's `you have the deck` finds "no officer of the watch at the station". I found no way home.
- With the deck it was so on 964960c8.
- Least mend: the boat's orders to whoever went into her, or `come aboard` to bring them back.

**S4 (the fourth fault). See point (d).** The saver should be handed the World: `world_of(world)` at the head of `save_to_file`.

## MAY

- **A1 (80755670). The player's own routine lines still roll up at speed.** OBSERVED. The lines are under "the officer of the watch (the player)", and `events.kept` asks for the exact name. In my hour at speed the player's five routine lines went into the roll-up, after this commit as before, and the lookout model's were kept. The builder's note says it is mended; it is for a model's lines. Least mend: the name before the bracket, as `needs` and `whose_order` take it.
- **A2 (80755670). The director's lines were never shown.** OBSERVED: they are kept from the play log on 6e134344 too, `the director` being in the set from the start. The note's third claim is not so, and does no harm.
- **A3. The new tests' `report.why`** is no field of the report (it is `checkpoint`): a failure would say AttributeError and not the reason. OBSERVED on the parent.
- **A4. "aboard the the Amazon's launch"**: a doubled word, older.

## (a) The officer without the deck

- **The officer's own:** eat, drink, how am I, go below, come on deck, go to the gunroom, go aloft, my reckoning, say, tell, ask, the books, draft a book, the places ashore, go ashore: all answered. `sleep` is accepted and answered in its own words ("You are rested").
- **What the officer was told:** `tell the officer to set the royals`, then `set the royals`: done. `set the topgallants` and `take in the royals`: refused.
- **The ship's orders:** I took every verb phrase of the vocabulary with several objects, 5,770 in all; 982 pass the one list. I gave those, and some eighty wordings of my own ("take the royals in", "hand the topsails to the yard", "eat; set the royals", "say aye aye; tack ship", "I have the deck"). None worked the ship. `eat; set the royals` eats and does no more.
- **The free words** (give, take, put, throw, burn) reach nothing of the ship's: "there is no best bower that you know of".
- **The master, the lookout, a passenger:** thirteen orders each, the same word for word on the tip and on 964960c8.

## (b) The save with a tripwire

- **Seven saves, six kinds of tripwire** (the wind at two strengths, her way settled, the depth, the speed over, a point of interest, a sail within): each opens from its checkpoint in a new process, and is held in the same words.
- **They wake the model:** "Her way settled, at 7.5 knots", after a load; "Speed over 5 knots", after two saves and two loads. I did not see the wind's, the depth's, the point's or the sail's trip.
- **The parent, 3cb5e8e6, on the same save:** "Its checkpoint was not used: the checkpoint beside it could not be read (CheckpointRefused: the checkpoint names freesail.agents.tripwires.Tripwire, which a checkpoint may not hold)". It was then replayed, by the stations' acts, to the same log. I did not meet the owner's refusal.

**Its kin.** I took a checkpoint each minute through these, some 1,400 in all, and read each back:

| Opens from its checkpoint | Falls to the replay |
|---|---|
| heaving short, a kedge, mooring, getting under way, under sail | `the books`, a book drafted, for good (M1) |
| the launch under oars and sail, a boat sent ashore, hoisted out and in, a tow | topgallant yards and masts, topmasts, while the work lasts (S1) |
| tack, wear, box-haul, heave to, fill away, reef, shift a topsail, back and fill | |
| guns in action, a boarding round by round, a boarding repulsed, a ship struck, possession, prisoners, a prize burnt, a prize sailing home | |
| signals, lights, fog signals, false colours; standing orders half done; the log, the lead, a fix, the noon sight; a letter written, sealed and given | |
| a squadron crewed, a captive, a tender | |
| a station: a question put, a word waiting, grants, its own standing order, below, in the launch, ashore, with a letter; a captain, a master, a director | |

- **Refused in my games, and so not tried:** the trawl and the lines, the pumps and a fothered sail, a pilot, the studding sails, water and hands from the port, the private signal, the time sight and a lunar.
- I also listed every class of the game the list does not hold, and looked where each is made. `Books`, `Book` and `_Rig` are the only ones I found kept in the game's state (by reading).

## (c) The station taken up

The player the officer, with a captain and a lookout for models; and again with a director. Each saved, opened in a new process, played an hour at speed, saved, and opened in another.

| | 6e134344 | 80755670 |
|---|---|---|
| `how am I`, `eat` | refused: "a standing order or a rule does not do them for him" | answered, both times |
| a model's routine lines at speed | rolled up | kept, both times |
| the player's own routine lines | rolled up | rolled up (A1) |
| the director's lines | kept from the play log | the same (A2) |

- **One thing more is mended, which the note does not say.** On 6e134344 a model's order after a load was written in the save twice, among the player's inputs and among the stations' acts, and a replay would give it twice (the giving by reading). On the tip, once.
- **Nothing that held before is different** after two saves and two loads: the seat, the deck still the captain's, the stand-bys, the standing orders, and the log's digest at each load.

## (d) The fourth fault

- **I made one.** `squadron`, a stand-in officer aboard the *Medusa*, stood down at 240 s, with a saver written as the desk's is. It was handed a `Hull`.
- **What opening it says:** "Replayed from its journal: the checkpoint beside it could not be read (AttributeError: own)". When I passed that step by, the next was "AttributeError: world". They are one cause: the pickle begins at the hull, and the World is read before the hull has her fields.
- **It opened,** by replay, on this build and on 964960c8, with the first ship's log as it was. It says besides that the *Medusa*'s own log parts at its last tick, by a note of the officer's.
- **Can a file already written be opened?** Yes, by two roads. (1) By its replay, as above; where the stations' acts are not whole, `--replay-anyway` (by reading). (2) By its checkpoint: with the two steps that fail (`_adopt_old_people` and `_adopt_old_ports`, for old games only) passed by, the World was whole inside it, at the same tick and digest, and ran on. A loader that did so, and took the World from the hull, would open every such file.

## Tests

- On the tip, `test_officer.py`, `test_knowledge.py`, and those of `test_known_truths.py` that name a checkpoint or 606 to 608, with `--slow`: 200 passed, none failed.
- The four new cases on 964960c8: all four fail, as they should; the tripwire's by A3's AttributeError.

## Not checked

- The owner's own save, and the refusal it met.
- The code's side; Windows; the whole run.
- The real desk and its door over HTTP: I used the server's own loading and driver in a new process, and a copy of the desk's saver.
- Tripwires in a consort's station.
- Saves made part-way through a tick.
- Trapped in the launch: whether another captain's order brings the officer home.
