# Package 151's bundle, `4e66a5657`

Player B, 1 January 2027. By play, under Python 3.11, with the trunk's fourth merge 1eed84bda beside it. Stand-ins only; nothing of the game changed. The plays are in `reader/play/boats151/`.

**NOT YET, by one must, in part (2), one boat under one name. Parts (1), (3) and (4) hold.**

## The must
**A trunk save of a merchant brig with her boat in tow, or cut adrift, is damaged when its checkpoint is opened here** (`old-brig.py`, `longboat.py`). On the trunk `veer the boat astern` veers her long-boat; here "the boat" is the jolly boat, and the save does not name which was meant.
- **In tow:** the long-boat tows on, and cannot be got in. `hoist in the boat`: "The jolly boat is aboard". `hoist in the long-boat` and `cut the long-boat adrift`: "The long-boat stays griped on the booms", when she is in the water. On the trunk the same save takes `hoist in the long-boat`, and she is in.
- **Cut adrift before the save:** it is the jolly boat that is now said to be lost, and the long-boat that was cut adrift is in tow again.
- **Not damaged:** the boat away across, ashore or with the kedge, or manned: she is named by her id in the save, and does her errand as the long-boat. By transcript and by acts the jolly boat takes her place in every case.
- By its rule the polacre is the same. I did not run her.

## My three musts on 33599466b: closed
Played again as I played them (`recall.py`, `recall-after.py`, `saves.py`).
1. Recalled from the taking off, the boat comes home and is not sent again.
2. Her hands, their going home recalled, are in our watches and on her books still, on the first load and on the second.
3. Men in a lost boat are picked up and counted, and each deck is told.

The count is 528 after every one of them. Six saves in the middle, three roads each: the same at the save, the same end, both logs line for line.

## The owner's first check: the captain in his boat when his ship founders
Played with the Juno, a second ship of which he has taken command; she sinks of her own leaks while he is in her launch (`boat-alone.py`).

| Asked | Answer |
|---|---|
| Is he told? | Yes, once: "The Juno has gone down. This is the Juno's launch, a boat of no ship now; in her: Captain Bowen; Captain Bowen has her." with what serves |
| Can he command her? | Yes: he pulls, and steers for a ship and for the quay. `come alongside` and `pull for the ship` say the Juno is gone |
| Can he come alongside another ship? | Yes: he goes aboard the Amazon. On the trunk he is refused, "She is no ship's boat" |
| Can he land? | Yes: "On the beach at Torbay, four cables from the town". On the trunk the launch takes the ground short of it and never comes off |
| Is everybody counted once? | Yes, after each step: the men by whose books they are on, the named people by where they are, nobody listed twice |
| Saves | Five, by three roads each: the ship gone, pulling for the Amazon, aboard her, pulling for the quay, landed. All fifteen are the same at the save, and ten minutes on the same place and every log the same |

**But he is no longer the player's man.** From her sinking, the game takes the player's person to be Mr Pearce, who has the Amazon. Typed in the boat, `go to the cabin` is answered "The captain went below to his cabin", and from then `steer south` is refused, "You are in the cabin". When Captain Bowen goes aboard the Amazon the drivers stay in the empty launch. The trunk does the same, so it is no must of this bundle. It wants a number.

**His first ship sunk** is carried fault 583 and is as it was: nobody in the boat is told, and `come alongside` still pulls for her.

## Also played, and right
- **The Juno sunk under seven different loans and boats** (`sinks.py`): ours in her, ours on the way out, hers in our boat, hers in our watches, hers in her own boat, our lieutenant crossing each way. Ours in her are told as lost; every other man is in a muster and on the right books.
- **A prize** (`prize.py`): her crew is counted by the men in her, 21, 31, 26, none and 20 as they came and went. Her hands and her people are refused, in words that serve.
- **Six trunk saves of the frigate** with a boat away or manned, by three roads each: every one comes home with everybody in her.
- **The kedge** in every ship file with boats: laid out, in the merchant brig and the polacre by the jolly boat.
- **The quay and home again** in his own launch: landed, off, and hoisted in.

## The tests of others that changed
| Test | |
|---|---|
| `test_held_work.py`, a boat stove | **PASS.** It asks for the errands' boat itself and holds its refusal. Only the name moved |
| `test_held_work.py`, a boat lost | **PASS.** The same |
| `test_boat_towed.py`, the merchant brig's row | **PASS.** It holds which boat is towed, on which file and how fast, for the boat that is now towed |
| `test_boat_towed.py`, the polacre's row | **PASS.** The same |

The two launches' rows, 6.0 and 5.8 knots, are held nowhere now; no order tows those boats any more. None of the four could have seen the must: each begins a new game.

## Tests run
`test_held_work`, `test_boat_towed`, `test_whose_books`, `test_hands_lent_and_taken_off`, `test_the_boat_is_one`, `test_boat_of_a_ship_that_is_gone`, `test_boat_to_the_quay`, `test_ours_in_a_ship_that_ends`, `test_boat_command` and `test_between_hulls`, fast tier: 477, none failed.

## Should, and edges
- `send the long-boat ashore` in the merchant brig sends the jolly boat, and only the "away" line says so. `hoist out the long-boat` is refused. Of her works only `go to the long-boat` reaches her by her name.
- The primer's chapter 26 still says that the one boat is "the largest she carries".
- A boat pulled on to a beach says "She has taken the ground" and "She is off, and afloat again" every ten seconds for as long as she is pulled at it, each a notable line. Coming off the beach at Torbay she said it four times.
- From the quay or the beach the captain cannot go ashore out of his boat: `go ashore` says "She is under way; bring her to an anchor". The trunk says the same.
- The hands of a ship that has sunk stay "on their own ship's books" in our watches, and `the people` calls them "another ship's". They can be neither lent nor sent home.
- With every hand called home, a prize is said to have "a prize crew of no".

## Not done
- The captain of the lost ship held by a model: its own tests hold that, and passed.
- A boat swamped after her ship is gone, known to be for later; the director's moves; Windows; the slow tier.
