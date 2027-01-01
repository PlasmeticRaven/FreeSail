# The glass on the sail that was said: 2207fc8e. The play's side

**PASS. No must. The must of 2607bf20 is cured.**

Read: 2207fc8e88cb854116354e6f08d1614b29da3398. Set against the trunk be78f8265 and, for the must, 2607bf203. Linux, Python 3.11.18. By orders and the lookout's own lines, in scenes I laid; no model was run. Scripts and outputs in `reader/scripts/glass/`.

## 1. The close ship

An enemy's frigate three cables off, a second ship at two miles and a half, a speck beyond nine, all on one bow. 22 orders that take a sail by words, by 13 wordings (286 in all).

- **Every reply is the trunk's, word for word.** "The sail", "a sail", "a ship", the kind, and either with the quarter or the point, take the close one.
- **But not the bare "the ship".** `give chase to the ship`, `lay her aboard: the ship`, `make out the ship` and `take a bearing of the ship` go to the far ship, on the trunk too. With a quarter or a point said, "the ship" is the close one. So "the nearest" is not yet true of "the ship" alone. For later.
- **Is she named in the reply?** The chase, the glass, the hail and the bearing name her kind. `engage` says only "Engage a frigate to starboard: the mark a frigate", which does not tell which of two frigates. The same on the trunk.

## 2. The distance among the exact words

**This count replaces the one in my early word (25 in 77, never, 7), which was wrong.** The lookout looks about him once a minute, and I had moved the ships every second, so what I called 260 places was some twenty sightings. Here each place has its own look, and real time passes after it.

300 places: an enemy's frigate closing at eight knots, a friend's frigate within 14 degrees of her and keeping her place from us, both between three cables and two miles. The order is `engage`, in the lookout's whole line for the enemy. **How often it goes to the FRIEND:**

| How old the words are | Trunk | 2607bf20 | 2207fc8e |
|---|---|---|---|
| The two said apart (281 places): just read | 103 | 30 | **0** |
| a minute | 92 | 30 | **12** |
| two minutes | 81 | 35 | **23** |
| three minutes | 99 | 62 | **50** |
| five minutes | 123 | 107 | 101 |
| The two said ALIKE (19 places): just read | 9 | 9 | 9 |
| a minute | 9 | 9 | 14 |
| two minutes | 4 | 4 | **17** |
| three minutes | 5 | 5 | 16 |
| five minutes | 13 | 13 | 18 |

The chase goes the same way: said apart, 70 on the trunk and 0 here in words just read, and 51 and 4 at a minute. Nothing answers, and the order is refused, equally often on all three: 22 places at two minutes, 35 at three, 58 at five.

**So, to your question, can it lay guns or a chase on a friend?** Yes.

- **Taken together it is a gain at every age:** of the 300 places, 112 to 9 in words just read, 101 to 26 at a minute, 85 to 40 at two, 136 to 119 at five.
- **But where the two are said alike and she has since closed, it is WORSE than the trunk.** The enemy no longer fits the distance said and the friend still does, so the rule picks the friend; the trunk took the nearer, who is the enemy. 19 places of 300.
- The same happens less often to two said apart: the enemy, "distant a mile", is at nine cables three minutes later, and a friend is now the one at "a mile". I saw both `engage` and the chase go to the friend there, and the trunk take the enemy. "The French frigate" took the enemy every time.

I do not call it a must, for over the whole road the gain is larger than the loss at every age, and words just read are never wrong where the two can be told apart. Weigh that yourself: this is the nearest thing to one I found.

Where nothing in sight fits the words, the order says so: "Nothing in sight answers to ...".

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

## Should, and worth a number soon

- **An order given of an enemy may go to a ship whose friendly colours the lookout has made out, and nobody is asked.** In words just read, where the two are said alike, 9 times in 19 on every tree; in older words, as the table shows. The friend's British ensign was in the lookout's own line. For `engage`, `chase` and the boarders, passing over a ship made out a friend while another answers, or asking, would end it. The keys' door already refuses two alike ("Two sail in sight answer to ..."); the typed order does not.
- `engage`'s reply could say her quarter and colours, so that a wrong mark is seen before the guns speak.

## Tests

The eight files, slow cases in: 307 passed, none failed.

## Not played

- The boat's own road with a friend and an enemy; lanterns at night; fog.
- A save or a replay made before this hash. What I found at 2607bf20 (the checkpoint goes on with the same sail; the replay may take another and says it has parted) I did not try again.
- The page, and a seated model.
