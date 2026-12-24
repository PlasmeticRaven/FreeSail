FAIL, on one must: the player who goes ashore from another ship is landed rightly now, and then loses the prompt to that ship's captain. The rest passes. Both musts of the seventh verdict are cured.

The tenth reading, 24 December 2026: carried fault 303's four commits, to **67f16a904**, read on the stage `claude/trial-2` at **2867348f** (tree 1ffce9ec). Beside it the stage before (34431751) and the gate's build (a945f8c2). TRIED means I ran it and saw it. READ means I had it from the code.

## FINDINGS

**M1, a must. Ashore from another ship, the player speaks with the host captain's voice.** TRIED, by typed orders alone.
- Captain Bowen, the player, visits the Swift at anchor off Falmouth and types "go ashore". He is landed, and Captain Pope never leaves his deck. That is mended.
- Then "where am i" answers "aboard the Swift, on the quarterdeck". **"Come aboard" is refused: "You are aboard already."** The player cannot come off by any word of the prompt I tried.
- **"Weigh the best bower" is accepted, aboard a ship that is not the player's.** So is "send the boat ashore".
- *Why.* The prompt follows the Swift. `movement.person_of_actor` gives it to the visitor only while the player is aboard her (`players_visitor`), and to her captain after that. The prompt is lost as the player steps into the boat. READ.
- *How new it is.* The hole is older. Before, it was hidden: the boat took Pope as well, so the orders of the deck were refused as from a man ashore.
- Only a world order, `follow "Amazon"`, set it right: "come aboard" then brought the player home. I did not try whether the served page gives a player that.
- *A mend, tried in a throwaway copy:* in `person_of_actor`, where the hull is the one followed and the player's own person is not aboard any ship, the prompt is that person's. "Where am i", "come aboard", the market and the quay then all answered rightly, and "weigh" was refused. The four files on visitors and captives passed, 53. One thing is for the lead: a player ashore who follows another ship only to watch her would then speak as the person ashore.
- The new tests call `go_ashore` and `come_aboard` by hand, so none of them types a word.

**S1, a should. An older checkpoint with a visitor in the boat still ends with the visitor in no ship.** TRIED, from the gate's build and from the stage before.
- A landing, a fetching, a coming off, or a waterman's pull in hand: the lists or the job name no ship, the host's captain is taken, and the player is left in the boat for good.
- It is what the older builds did, and no worse. By the replay road the same saves come right.
- *Mend, not tried:* where no ship is named, prefer the man of that id who is in a boat, in no ship and in no other boat's list, to one standing on her deck.

**S2, a should. Three pieces are held by no test.** TRIED: each taken out, all 19 tests still pass.
- `_in_another_boat` in the fall-back at "back".
- The ships' names on a sleeping hull's boat (`_send_boat_coarse`).
- The second half of `_person`'s fall-back, "her own man where he is in no ship himself". **I would take it out:** I found no honest road that needs it.

**MAYS**
- **m1.** The waterman's mend cannot be reached by a visitor aboard: "hire a waterman" typed there is refused, "a visitor aboard another ship gives no order of her deck". The mend is right, and wants the verb let through, or it waits for M1's from the quay.
- **m2.** A shore boat has no fall-back at "back" like the one between ships. A man rehomed while in her is left in no ship. I did it by calling the registry, and found no order that does it.
- **m3, older.** A visitor whose own ship is lost is forgotten by the world: `release_done` discharges her whole company, wherever each is. In the boat or not, he is in no list after.
- **m4.** Several tests of this file take over five seconds and are not marked slow, as in the seventh verdict.

## a. THE TWO MUSTS: CURED. TRIED.

The mend is the one I tried. Every case of the seventh verdict comes right:
- a consort told to send to herself, "us", "her", "the ship" or "our ship" is refused;
- the first ship is found by her name whether the player commands her or another;
- where no name is known at all, a consort's boat still goes to the Amazon by her name, and her own name and "us" are still refused.

## b. `_person`'s FALL-BACK. TRIED.

- A list told a ship that is gone, the host's captain on deck: he is not landed. Right.
- The same with the host's captain ashore at the same quay: he is found, and stays ashore, unharmed. The visitor stays in the boat.
- So nobody is wrongly taken. The `own.hull is None` case does no harm that I found, and no good (S2).

## c. TWO BOATS AT ONCE. TRIED.

- Each captain aboard the other's ship, and both ships' boats away to the quay together: both landed, both off again to the ship each visited.
- Both landed again, and each fetched by the other's boat at once: each to his own ship.
- **Nobody in two ships, nobody in none.** Between ships, two and three captains are in the suite.

## d. SAVES AND REPLAY. TRIED.

| made on | in hand | opened here from its checkpoint | by replay |
|---|---|---|---|
| the gate, and the stage before | landing | the host's captain landed, the visitor in no ship (S1) | right |
| the same | fetching, coming off | the host's captain, the same (S1) | right |
| the stage before | a waterman's pull | the visitor in no ship (S1) | not tried |
| **here** | landing | right | right, both logs to their digests |
| **here** | fetching, coming off, a waterman in and off | right | not tried: made by direct calls, which are no orders |

- *By replay,* the older saves have the visitor landed. The "come aboard" typed after is then refused, by M1.
- **An older build with a waterman's job that carries "of":** it opens, does not mind the word, and does as it always did. The visitor is left in no ship. The same with a landing or a coming off.

## e. NO HOME, AND A SLEEPING HULL.

- A sleeping host's boat landed the visitor and brought him off, her captain untouched. TRIED; I held her at anchor by hand for it.
- A home of "" is taken for this ship's own and put aboard as before. READ.

## f. THE TESTS. TRIED.

`tests/test_boat_names.py` on the stage: **19 passed.** Each piece taken out in turn:

| taken out | fail |
|---|---|
| the name known, for the first ship | 4 |
| `first_hull` for `players` | 1 |
| `_person`'s look by his ship | 4 |
| never one off her deck | 1 |
| the fall-back at "back" | 1 |
| `_aboard_again`'s visitor | 2 |
| the waterman's "of" | 1 |
| the ship put back on a refusal | 1 |
| `fetching_of` | 1 |
| the three of S2 | **none** |

**The `[replayed]` case tries something now.** With the old fault put back it fails, and six more with it.

## g. BY ID ALONE. READ.

`_people_back` is gone, and nothing calls it. In `dealings.py` two calls of `people.find` are left: one reads the names in an order, among the ship's own company, and one is inside `_person`. Neither can take a visitor's place.

## RUN

Linux, Python 3.13, `--slow`, on the stage: `test_boat_names.py`, **19 passed**; `test_between_hulls.py`, `test_aboard_another.py`, `test_company_moved.py`, `test_ship_changed.py`, `test_determinism.py`, `test_boat_hull.py`, **151 passed**. No file of the game was changed but in a throwaway copy, put back.

## NOT CHECKED

The served page and its `follow`. A model at a captain's station going ashore. The known truths and the rest of the slow tier. Pinned days on this stage. Windows.
