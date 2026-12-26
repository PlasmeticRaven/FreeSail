# Whose ship: the pilot's boat, the letter, the hoy and the ship in company (read as data and shown on the trunk; nothing built)

Asked by the lead on 21 December, 21:26 UTC, on the owner's note 13 ("pilot requests/interaction by distant stationed ships might be interacting with the player instead") and carried fault 163. The outside reviewer's commit e981c107 on `codex/consultant` was read as data. Its three pilot tests and three passenger cases were run unchanged against the trunk from a scratch folder. **All six fail on the trunk.**

## 1. Does a pilot asked for by another crewed ship go to the player's today? Yes

**Shown by an ordinary run** (12 June 1805 10:00, wind west 14 knots; the player's frigate hove to seven miles south of Falmouth's outer road; the merchant brig Raven three miles from her, under way, taken as a ship whose station is held, for which alone a pilot comes off unasked):

| World's tick | The boat from the player's ship | The boat from Raven | |
|---|---|---|---|
| 1560 | 6.8 miles | 5.2 | sent for by Raven |
| 3360 | 4.0 | **2.2** | about the nearest she comes to Raven |
| 4920 | | | the player's lookout makes out "the Falmouth pilot's cutter" |
| 5760 | **0.14** | 8.0 | |
| 6000 to the end, 11160 | 0.3 to 1.8 | 9.0 to 9.6 | hove to near the player's ship |

- Raven is never hailed and never has a pilot. Her books still hold the errand three hours on.
- The owner's saves show the same three times (the triage, note 13).

## 2. Why: nobody writes down who asked

The boat is put on the sea with the order "to the ship" and nothing else. Each later step works out "the ship" for itself, and they do not agree:

| Step | Code | Whose ship it takes |
|---|---|---|
| Steering for her | `Vessel._ship_target` | the player's |
| Leading her for her speed | `Vessel._intercept` | the one being watched |
| Keeping company after the hail | `Vessel._keep_company` | the one being watched |
| Hailing, boarding, leaving | `Dealings._tick_pilot` | the one who asked |

**And two ships' boats share one name.** Each ship numbers her own boats from one, so the first pilot's cutter of Falmouth is `falmouth-pilot-cutter-1` for every ship. With three ships asking, three cutters are on the sea under one name and all three ships' books find the first. When the third ship waved off the pilot, the *player's* boat bore away home. This is the likeliest reason the owner's polacre could take another ship's pilot by "Accept the pilot"; I have not traced it in the save.

## 3. The same root elsewhere, which the reviewer's commit does not touch

All shown on the trunk:

- **The ship in company.** A merchantman ordered to keep "in company with the ship" follows whichever ship is **watched**. With the view moved to Raven she left the player's ship, and in eighty minutes was 9.5 miles from her and two cables from Raven. With the view left alone she stayed a cable off. So looking at another ship breaks up the player's convoy. *This is the worst of them, and I find it in no carried fault.*
- **The Ordnance's hoy.** Powder sent for by another ship steers for the player's (`ordnance._hoy_off`). The powder still arrives, since the job runs by the clock and not by the boat.
- **The letter by a cutter** (carried fault 163), reproduced. It does carry the name of the ship it is for, and the general hail does not read it.
- **The letter left at a port.** It cannot name a ship at all. `message: at Falmouth from the Admiral to "Raven"` is taken with the sender read as `the Admiral to "Raven"`, and the letter goes to the first ship whose boat or pilot calls.

**Is the letter the same root as the pilot's boat?** The same rule is broken, and they are two different repairs. The pilot's boat has nobody written on it. The letter by a cutter has the right ship written on it, and the hand that gives it over does not look.

**The passengers** (carried fault 174, the hired waterman) are a second root. A person's number is looked up as if it were a spoken name, among one ship's company only. So a broker made by the director is never found, and stays in the boat for ever.

## 4. The reviewer's commit, judged

**What is right, and I would take:** one field on the boat naming the ship that sent for her, read by all three steps, with no falling back to the player; the names of other ships' boats and pilots made their own, while the player's ship keeps the names she has, so that no pin moves; passengers found by their home ship and number.

**What it lacks:**
- **By itself it makes a new fault.** A pilot who boards brings aboard every letter waiting at his port. Today he never reaches another ship. In the reviewer's build I left a letter at Falmouth for the player's captain and had Raven take the pilot. **The letter went aboard Raven**, and the player never had it. So the pilot and the port's letters must be mended in one hash.
- A boat whose ship is gone from the sea drops her last order and, by the code, is taken off the sea where she is. She should go home.
- A ship put to sleep at far detail is not hailed until she wakes, and her boat waits about her meanwhile. As on the trunk.
- The hoy, the ship in company, the letters, and what the player is told on declining a boat that is another ship's, are untouched.

## 5. What I would build, and how large

**One small hash, "whose errand she is on":**
1. **One field on a vessel, the ship whose errand she is on**, written when she is sent: by the pilot's boat, the hoy, and "in company with the ship". One reader of it for steering, leading and keeping company. Left empty it means the player's ship, as in every old save.
2. **Her ship gone:** the boat goes home, and a letter goes home undelivered. Never to another.
3. **Letters:** one test, "is this letter for this ship?", at the three places a letter is handed over (the hail, the pilot, the boat ashore). `message: at <port> ... to "<ship>"` read and kept. A letter with no name is the player's ship's, so other ships' pilots and boats leave it at the port.
4. **Names** of other ships' boats and pilots made distinct, as the reviewer has them.
5. **`decline the pilot`** by the player, with another ship's boat near, says whose she is.

**Size:** some 120 to 150 lines in `ships.py`, `dealings.py`, `ordnance.py`, `orders.py` and `people.py`, and about ten tests, three of them the reviewer's. The new field goes on the checkpoint's list of names by its tool.

**A second and smaller hash, the passengers** (carried fault 174): some ten look-ups in `dealings.py` by home ship and number, as the reviewer has them, with its three cases.

**The pins:** I expect none to move, since the player's own errands keep their names and their course. "In company" changes only when the view is on another ship. To be measured, not assumed.

**By the rule the owner adopted** ("If I put the same qualified person on the other ship and watch from here, which result should change, and why?"): in all of these today the answer changes with who is watching, or with who the player is, and nothing in the errand gives a reason for it.
