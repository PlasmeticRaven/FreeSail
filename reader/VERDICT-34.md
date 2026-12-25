PASS

# The ships session's merged tip 6e2282ca: the delta over 312261d2, three things

Read and run at that hash, Python 3.11, beside 312261d2. Every model in it is a script; no agent program was started, no model's API called, no consent file touched. My scripts are in `merged-34/`.

**MUST: none.** One should, on the new line of (1).

## (1) MY S1 OF VERDICT-32: PASS, with one should

(Played.) The Lynx's captain, a scripted model, lets his station go aboard the Amazon. Her own log has it in that second, once, and notable: "The captain's station of this ship was let go aboard the Amazon (stood down by its own word: to rest); the rules-based captain commands her." Her officer, with her deck, has a turn the second after, with that line for the reason, before any order by the rules' captain.
- *Our officer, with our deck,* is told what was told before, and truly; our log has no second line.
- *Let go at home after the visit:* her own usual line, once, and not the new one.
- *Saves:* by checkpoint, and by replay down both of its roads: the same words, once, and the same two logs.
- With the line taken out (plant F), the builder's test fails.

**SHOULD. The line is not true of a ship whose captain has no intent.** (Played.) The other way about: OUR captain, a scripted model, visits the Lynx and lets his station go there. The Amazon was given no intent, as in any game begun without one. Her log says "the rules-based captain commands her". He does not: `commands` is false, and he gave no order in the hour I sailed. Our officer, with the deck, reads it at the next turn. With an intent given ("bound for Plymouth") the line is true. A consort cannot be so: without an intent there is no captain's station to seat in her.
*Least mend, tried in a copy (`trial_mend34.py`):* say so only where `cap.active`; else "the station may be taken again." Both scenes then read right, and the builder's two cases pass.

## (2) THE MENDED TEST: PASS, no catch given up

(Tried.) `test_the_player_ashore_is_out_of_hail_of_the_ship_and_cannot_send_her_boat`.
- *What it protected:* from the quay he cannot send the ship's boat by an order; a word to the mate is refused, with a true reason; he moves about the port.
- *What it protects now:* the same. The reason it asks for is the place's, "too far off for anybody aboard ... to hear you", and it asks besides for the way back ("'come aboard' brings a boat for you") and that no boat is away. The two lines on the boat order and the port are not touched. The new words are true, and are what the game says; on 312261d2 the old test is red for its words alone, the order being refused there too.

| plant | the mended test |
|---|---|
| the refusal of "send the boat" from the shore taken out | fails, though the place's own refusal still stops the boat |
| nobody aboard is out of his hearing | fails: the mate's own "he is out of hail" comes back |
| both: he CAN send the ship's boat ("Order: send the boat ashore.") | fails |

## (3) d1e05c7c: PASS. Cured where it was found, and voyages still end

(Sailed.) A merchant brig, awake, sails some nine miles into Falmouth and comes to her anchor, on both builds.

| who has her | 312261d2: the voyage ended | 6e2282ca |
|---|---|---|
| her own captain: "bound for", "run home to", "carry this letter to" Falmouth | at 4,380 s, all three | **the same second, and her log the same to the last word** |
| a model at the station, paused | 4,380 s, under him | open while he is held; ended when he lets go, and she is gone in as before |
| the deck lent to the book | the same | the same as above |
| lent, and taken back by an order of his | ended before he had her back | still open when he has her again; ended when he lets go |
| paused, then put to sleep, let go asleep | not run | open for two hours asleep; ended, and gone in, when he lets go |

- *Found at Brest:* the builder's test of it fails on 312261d2's code and passes here; with `_leg_reached`'s half undone (plant E) it fails again.
- *A ship that never ends hers:* I found none. A held ship's stays open for as long as she is held, which is the rule.
- *A door gone silent:* my run had her beating to seaward when the hour was up, so it did not reach port. The mark is the same one that a pause sets (read).
- `move_to` telling a prize's rules' captain who has her: by the builder's test, by every road; I made no scene.

## FOR LATER

- "he is out of hail", said of a man aboard to a player who can be nowhere near him, is now asked for by no test that I could find.

## WHAT RAN

`test_orders_places`, `test_crews`, `test_captain`, `test_visitor_ashore`, `test_door_follows`, with their slow tests, 2 workers: 137 passed.

## NOT CHECKED

- The rest of 6e2282ca, by your brief. A trader's voyage under a stand-in in play. A real prize taken by an officer with a seat. The rest of the suite.
