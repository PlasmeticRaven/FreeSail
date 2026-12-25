**(1) NOT YET** by 6e2282ca: the mended test in `tests/test_orders_places.py` (312900f8). It keeps what its name says, and its new words are true. But it was also the one test I can find that held the rule of hail between ship and shore, and no test holds that now. One must, two lines to mend.

**(2) PASS** by d6b103b6: a dead man of ours keeps no ship; a living one still does.

Python 3.11.18, scripted stand-ins only. No file of the game was changed: every plant is laid on from outside, in the running program. All tried unless marked read.

## (1) The player on the quay

**What it protected before:** from the quay, `send the boat ashore` is refused; and a word to the mate is refused by the rule of hail (`stations._within_hail`: "he is out of hail").

**What it protects now:** the first as before; the word to the mate is refused by the place (`movement.out_of_hearing`), with the way back named; and no boat is away after it, which is new.

**Are the new words true?** Yes, by my own play of the scene. Nine orders from the quay (the boat three ways, the mate told three ways, the mate called, `weigh`, `heave the log`): all refused, and no boat stirred. Then `come aboard` sent the boat and brought the captain off, and another time `hire a waterman` did.

| Plant | the test |
|---|---|
| the player ashore can send the ship's boat, and is heard aboard | fails |
| only the boat's own refusal taken away | fails |
| only the place's refusal taken away | fails |
| the refusal said, and the boat goes all the same | fails, by the new line |
| nothing refuses a word to the mate | fails |
| **the rule of hail taken away** | **passes; on the trunk it fails** |

### MUST

**M1. The rule of hail has no test left.** It is not dead: it is what answers the other way about. With the captain on the quay, our officer, seated aboard, says `tell Mr Travers: all is well`:
- as the game is: refused, "Mr Travers is ashore at Falmouth, on the quay, and you are on the quarterdeck: he is out of hail. A letter by the boat reaches him, or go where he is."
- with the rule taken away: the captain on the quay is told it, from the quarterdeck, and no test I ran says so.

How I looked: the words "out of hail" are asked for in no test of this rule; and I ran the ten tests that have both the shore and a `tell`, `ask` or `say to` in them, with a note taken each time the rule refused anybody. It never did.

- **Least mend,** in the same test, while the captain is ashore: seat our officer (`seat_player(w, "officer")`), route a `tell` to the captain, and ask for `order.rejected` and "he is out of hail". I played those lines on 6e2282ca: refused in those words, and taken with the rule away.

## (2) The dead man

It is as I asked: the dead are passed over, the player's own person among them.

| Aboard a trader the business drew, far off | alive, an hour | then |
|---|---|---|
| our master, her voyage's end in Brest | kept | marked dead: gone within the hour |
| our master, her course ended at sea | kept | the same |
| our master, past the edge | kept | the same |
| our officer, whose station was let go there, past the edge | kept | fetched home by the boat: gone within a minute of being past the edge again |

`tests/test_crews.py` with the slow ones: 52 passed. Its two new cases are the voyage's end and the edge, each with the master dead.

## What I did not check

- The whole suite. A test that holds the rule of hail without the words I looked for could be in it; the builder can settle that by taking the rule away and running all.
- Anything else in 6e2282ca. A real death aboard another ship (I marked it). Windows; a real model.
