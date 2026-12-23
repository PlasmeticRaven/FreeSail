FAIL for 0044a55d: two musts, one line to mend. PASS WITH FINDINGS for ab8a8c49: no must. And the same fault still lives on one road neither commit touches: a visitor who goes ashore.

The seventh reading, 23 December 2026: carried fault 303, the boats' men. Read on `claude/trial-2` at 34431751, tree f1f0bca0, beside its first parent, 5aa66fce. TRIED means I ran it and saw it. READ means I had it from the code.

## 0044a55d, THE BOAT TO THE FIRST SHIP BY HER NAME: FAIL

**M1, a must, new with this commit. A consort told to send her boat to herself sends it to the flagship.** TRIED on both builds.
- Aboard the Lynx: "send the boat to the Lynx with the master". Before: refused, "not to her own". Now: taken, and the boat goes to the Amazon and puts the Lynx's master aboard her.
- "to us", "to her", "to the ship" and "to our ship" go the same road: they are no longer refused as her own. In my run they were stopped only because the Amazon had drifted beyond a boat's pull.
- *Why:* `hull_named` gives back the World for two things: the first ship's id, and the giver's own ship by her own name or "us". The new line turns both into `world.players`.

**M2, a must. Once the player has taken command of another ship, the boat goes to the wrong ship.** TRIED.
- The player leaves the Amazon and takes the Lynx. Aboard the Swift, "send the boat to the Amazon" goes to the **Lynx**. So does "to the Swift", her own name.
- Aboard the Lynx, "to the Amazon" is still refused as her own, the fault the commit is for.
- *Why:* `world.players` is the player's ship now. The game's first ship is `world.first_hull`, and only that one keeps the id "the ship".

*A mend, tried in a throwaway copy:* where the target is the World, take `world.first_hull` only if the name was known and its id is hers; otherwise leave it as it was, the giver's own. Every case above then came right, and the two order tests of the file passed. The tests want a case for each: a consort's own name, "us", and the first ship after a command has passed.

*The rest of question f.* In a World of one ship, `players` is that ship. An older save has no `_players`, and the class gives None, so it is the first ship too (READ). The first ship by her own name, or "us", is still refused as her own (TRIED).

## ab8a8c49, EACH MAN BY HIS ID AND HIS SHIP: PASS WITH FINDINGS

It does what it says. With both boats out at once, each visitor came to the right ship and the flag's captain never left her deck. On the parent, the same orders took him.

**S1, a should, older than this commit. A visitor who goes ashore sends the host's captain in his place, and is himself left in no ship.** TRIED on both builds, by the player's own typed words.
- Captain Bowen, the player, visits the Swift at anchor off Falmouth and types "go ashore". The Swift's launch lands **Captain Pope**, her own captain, on the quay. Bowen is left "in the boat", with no boat out, in no ship.
- The shore's errands look in the ship's own company by id, and "captain" is hers. So they are not safe for the reason the builder gives.
- A model visitor who has the deck at home is refused in words. The player is not.
- I do not call it a must on this commit, for it moved nothing there. **But fault 303 should not be closed with it open**, and it can happen to the owner in play.

**S2, a should. The `[replayed]` case of the captain's test proves nothing.** TRIED.
- With the old fault planted it still passes. The scene puts the visitors aboard by a call that is no order, so a replay never brings them; the boats are refused, and everybody is at home because nobody left.
- The road itself is sound. I made the visits by orders alone, saved with both boats out, and opened it both ways: the same men in the same ships, and the same log digest in all three ships.
- *A scene that serves:* the two frigates at 5 30.5 W and 5 30.3 W, each captain sent over in his own boat, then sent for when both boats are home.

**S3, a should. A man the boat cannot match is left in no ship for good.** TRIED, two ways.
- *From new to old and back.* A save made here with a boat out, played on by the parent and saved again, then opened here. The old build changes `people` and leaves `people_of`; the lengths agree and the ships do not. Captain Bowen was left in a boat that had come home.
- *A home changed while he sits in her.* The old code landed him; the new does not. I did this by calling the registry. I found no order that reaches it.
- *Mend:* at "back", where the exact match finds nobody, fall back on the old look-up.

**M1, a may.** Five of the new tests take over the suite's five seconds and are not in `SLOW_TESTS`: 15.3, 11.0, 11.0, 10.9 and 10.2 s, run by themselves. The `[replayed]` case took 5.3. Of the two old marks one is right, 13.1 s; the other took 2.9.

**M2, a may, older.** `prizes._free_people`, called while the prize's master is away in a boat, puts him "in the cabin" of no ship, on both builds. I called it directly; I did not find it in play.

## THE QUESTIONS

**a. Can the lists come apart?** Not in a game played on this build. READ.
- All three pairs are set together in `_boat_to_trip`. The landing, the fetch and `_out_of_the_boat` keep both. A lost boat, and a boat come home, are made new.
- The shore's errands write the ids alone, and never read `each()`.
- `joining` is by id alone, but on a transfer it is everybody in her.
- Where the lengths differ, the conduct is the old one. Where they agree and the men do not, see S3.

**b. Older saves.** TRIED: five stages, each with its checkpoint and by its acts alone, made on each build and opened on both, 40 openings.
- Made before, opened here: **nobody lost, nobody in no ship.** Men in the boats are read as they were; a boat still outward takes the wrong man, as that build does.
- Made here, opened by the parent: men in the boats come home right. Boats still outward take the wrong man. **As the builder says.**
- By the acts: the same end from either build's save. But only the men sent out by orders were a true trial there, for the reason in S2.

**c. Determinism: no pin moved that I tried.** The merchant passage 3238f4ed0f59a9d2 and gate 6a's intent df452077bf7d1012: the old digests, and no line parts. Truth 7-401 passes. TRIED. The other pinned days I did not sail.

**d. Where is None passed?** Only from `each()`, where the lists disagree in length: an old save. In a new game every boat sent to a ship is told. READ.

**e. The boat lost.** TRIED outward, alongside and pulling back, with a third ship's visitor sent for.
- Now he is the one picked up. On the parent it was the host's captain, for the parent's boat had taken him.
- Nobody was picked up who was not in her, and nobody was left who was.

**g. Other places by id alone.**
- The shore's errands: S1. TRIED.
- `movement._in_the_boat_at_the_side` reads the boat's ids alone, but only for a shore errand not yet away. READ, harmless as far as I see.
- `prizes.burn` tells the prize master by his id alone, where `_free_people` and the captive's record ask his name too. READ, not tried.
- `send the boat ashore with` a visitor is refused in words. TRIED.

**h. The fault planted,** the two `_is_of` checks taken out of `in_boat` and `aboard_her`: 5 failed, 4 passed. Failing:
- the captain's test, played and from its checkpoint;
- two boats out at once;
- two captains in one boat;
- the boat lost.

Not failing: `[replayed]` (S2), the two older tests, and the first ship's name, which is the other commit's.

## RUN

Linux, Python 3.13, `--slow`, on the stage:
- `test_boat_names.py` and `test_between_hulls.py`: **22 passed**.
- `test_determinism.py`, `test_checkpoint.py`, `test_company_moved.py`, `test_aboard_another.py`, `test_ship_changed.py`: **151 passed**.
- `test_known_truths.py` with `-k "7_401 or boat or visitor or aboard_another or captive"`: **27 passed**.

No file of the game was changed but in a throwaway copy, put back. No save of the owner's was used.

## NOT CHECKED

The rest of the truths and of the slow tier. Letters, captives and a prize's boats by play. A squadron of seven. A model at a captain's station: I used the suite's scripted stand-in once. Windows.
