# The glass on the sail that was said: 2207fc8e. The play's side

**PASS. No must. The must of 2607bf20 is cured.**

Read: 2207fc8e88cb854116354e6f08d1614b29da3398. Set against the trunk be78f8265 and, for the must, 2607bf203. Linux, Python 3.11.18. By orders and the lookout's own lines, in scenes I laid; no model was run. Scripts and outputs in `reader/scripts/glass/`.

## 1. The close ship

An enemy's frigate three cables off, a second ship at two miles and a half, a speck beyond nine, all on one bow. 22 orders that take a sail by words, by 13 wordings (286 in all).

- **Every reply is the trunk's, word for word.** "The sail", "a sail", "a ship", the kind, and either with the quarter or the point, take the close one.
- **But not the bare "the ship".** `give chase to the ship`, `lay her aboard: the ship`, `make out the ship` and `take a bearing of the ship` go to the far ship, on the trunk too. With a quarter or a point said, "the ship" is the close one. So "the nearest" is not yet true of "the ship" alone. For later.
- **Is she named in the reply?** The chase, the glass, the hail and the bearing name her kind. `engage` says only "Engage a frigate to starboard: the mark a frigate", which does not tell which of two frigates. The same on the trunk.

## 2. The distance among the exact words

**It is a gain, by count.** An enemy's frigate closing at eight knots and a friend's frigate within 14 degrees of her, 260 places between three cables and two miles. The order is given in the lookout's whole line for the enemy. In 77 of the 260 the two are said apart:

| The order, and how old the words | Trunk: enemy / friend / refused | 2207fc8e: enemy / friend / refused |
|---|---|---|
| `engage`, just read, or a minute old | 52 / 25 / 0 | **77 / 0 / 0** |
| `engage`, three minutes old | 42 / 25 / 10 | 60 / 7 / 10 |
| chase, just read, or a minute old | 56 / 21 / 0 | **77 / 0 / 0** |
| chase, three minutes old | 48 / 19 / 10 | 62 / 5 / 10 |

**Can it still lay guns or a chase on a friend?** Yes, in two ways:

- **With old words, and here the trunk is right where this is wrong.** The enemy is said "distant a mile" and closes; three minutes later she is "nine cables" and a friend of her kind is the one at "a mile". `engage` and the chase go to the friend; the trunk took the enemy. I do not call it a must: words three minutes old, and over the whole count it is wrong 7 times to the trunk's 25. Saying "the French frigate" took the enemy every time.
- **Where the lookout's lines for the two are the same**, with any words. See the should.

Where nothing in sight fits the words, the order is refused: "Nothing in sight answers to ...".

## 3. The seven changed cases

**They still protect what they did:** the farther of two alike, asked for by her key, is refused, and never guessed at. They were laid again because a distance between the two now tells them apart. The boat's four also hold the new half: told apart, she is pulled for the one whose key it is.

Plants, on `test_sail_by_name.py`, `test_sail_keys_pairs.py` and the two cases of the two alike in `test_sail_keys_orders.py`, slow cases in (68 tests, green unplanted):

| Planted | |
|---|---|
| **the guess: the order given though another answers** | **all seven red, and one more** |
| the key's first words taken unasked | all seven red, and two more |
| the distance out | 5 red |
| the point out | 1 red (nothing caught it at 2607bf20) |
| the quarter out | 1 red |
| all the exact words out | 6 red |
| the distance turned about | 5 red |
| the whole of 2607bf20's reading | 3 red on `test_sail_by_name.py`, my must's own cases among them |

## 4. The models' door

**The keys are still hers alone.** 40 pairs laid at random, half of them close together; each ship's key in `chase`, `make out`, `hail` and `take a bearing of`, 320 orders on each tree.

| | Trunk | 2207fc8e |
|---|---|---|
| to the other ship | 0 | **0** |
| the two said alike: hers / refused | 36 / 36 | 36 / 36 |
| the two said apart: hers / refused | 164 / 84 | **236 / 12** |

The farther of two can now be reached by her key where the trunk refused. I asked the door a seated model's order goes through; no model was seated.

## Should, the same on the trunk, and worth a number

- **Two alike in every word, and nobody is asked.** An enemy's frigate and a friend's, the lookout's line the same for both: `engage` in that line went to the friend 10 times in 10, her British colours flying. The chase went to the friend 3 times in 10. The keys' door already refuses such an order ("Two sail in sight answer to ..."); the typed order does not. Passing over a ship whose friendly colours are made out, or asking, would end it, and so would a reply that says her quarter and colours.

## Tests

The eight files, slow cases in: 307 passed, none failed.

## Not played

- The boat's own road with a friend and an enemy; lanterns at night; fog.
- A save or a replay made before this hash. What I found at 2607bf20 (the checkpoint goes on with the same sail; the replay may take another and says it has parted) I did not try again.
- The page, and a seated model.
