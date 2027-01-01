# Package 153, group A: the deck and the captain's leave: 45a25527

**NOT YET.** One must, on the plain yes. The deck, the sick berth, "Aye, you may ...", the answering pendant and the accents are good.

Played on 45a25527 beside the trunk's be78f8265, the same orders to both, the officer of the watch's station held by a scripted stand-in without the deck, and the officer's words given as orders from that station. Python 3.11.18. Scripts and what the game said: `scripts/leave153/` (lt the trunk, la the hash).

## The must: a yes to what was no asking is leave

The captain's plain yes is taken for leave after any words of the officer's that name one order, whether or not they ask for it. The trunk gives no leave for any of these. The hash gives it for all:

| The officer to the captain | The captain | the hash |
|---|---|---|
| "shall I call you before we tack ship?" | "Yes" | may tack ship |
| "is it too dark to tack ship?" | "Yes" | may tack ship |
| "is it dangerous to set the royals?", "is there too much wind to set the royals?" | "Yes" | may set the royals |
| "must I wait to tack ship?" | "Yes" | may tack ship |
| "do you mean to tack ship yourself, sir?" | "Yes" | may tack ship |
| "did you order the hands to take in the royals?" | "Yes" | may take in the royals |
| "it would be a mistake to tack ship", "I am loath to tack ship" | "Aye" | may tack ship |
| "the frigate is about to tack ship" | "Very well" | may tack ship |
| "I have ordered the watch to take in the royals" | "Very well" | may take in the royals |
| "I should be sorry to cut away the mainmast" | "Very well" | may cut it away |

By the model's own door too: asked "whether it is too dark to tack ship", the captain's `answer` "Yes" gives leave to tack.

- **Why a must:** it is worse than the trunk on an ordinary road, tried on both. "Very well" is a captain's answer to every report, and several of these are the opposite of leave.
- **What softens it:** the log says it at once, "The captain's yes is taken for leave ... to tack ship, this once", and "belay that" takes it back.
- **Least mend, for the builder to judge:** take a yes only where the officer's words ASK for the order. `_HE_ASKS_TO` in `world/leave.py` is the beginning of that question. A form the grammar takes for a whole order passes without it, and its bare "to" lets in "too dark to".

## Each thing played

| | the trunk | the hash | what a captain meant |
|---|---|---|---|
| "may I", "permission to", "if I may", "leave to", "shall I", "I should like to", "with your leave I shall"; then "Aye", "Yes, sir", "Make it so", "Very well", "Do so", "Carry on" | no leave | leave, once, and said | yes |
| ... then "No", "Wait", "Why?", "Not on any account", "Aye, when the tide serves", "Yes, yes, but call me first" | none | none | yes |
| "Aye, you may tack ship", "At once, you may ..." | refused, "names no station" | leave | yes |
| "the flying jib can be taken in", "the royals may be set", "... are to be taken in" | none | leave | yes |
| "I doubt the royals can be set", "do you think the royals can be set?" | none | none | yes |
| "soundings with the lead if you like" | none | leave | yes |
| the signal by its words, then by No. 314, and the other way | none | leave | yes |
| *Espiègle* told, *Espiegle* ordered, and the other way; for another man | refused; refused | leave; refused | yes |
| "I want Mr Harvey, send for him" | nobody by name | Mr Harvey | yes |
| "you may send for him", nobody named | anybody | refused, "say whom" | yes |
| "you may fire", then a shot across her bows | none | leave | yes |
| the deck and leave to work the ship: `answer the signal`; the private signal | refused; refused | may; refused | yes |
| "do not", "I forbid you to", "never", "call me before you", "not on any account" | none | none | yes |

**The deck.** The captain goes to the cabin, the gunroom, the sick berth or the hold: "the deck is given to Mr Pearce", and the officer has it. Coming on deck takes nothing back; "I have the deck" does. Taken back while the captain is below, it is not given again by going from the cabin to the sick berth. An officer who is sick or paused is not given it: "Mr Pearce cannot take the deck, and nobody has it." Going aloft gives nothing. In the sick berth the trunk says "the captain below wounded"; the hash does not.

**Nobody seated:** the cabin's line is as it was. To the gunroom and the sick berth the line has "; the deck is the officer of the watch's" after it, which is new and true.

## Saves

- **Made on the hash:** the same by the checkpoint and by the replay, the yes and the deck with them.
- **Made on the trunk, by the replay:** the load says that it parted, between which ticks, and in the officer's notes.
- **Made on the trunk, by the checkpoint: SHOULD.** The report says that an older save's "send for him" is now leave for nobody and the officer is told to ask by name. That is so by the replay. By the checkpoint it is not: `you may send for him` stands among the officer's grants, and the officer may still send for Mr Harvey, and for Mr Ward, with nothing said. No worse than the trunk, but the claim is untrue.

## The two changed tests, and the plants

They hold that a yes is leave after three ways of asking, and that "Yes, by and by" is none. **What they gave up:** the old ones held that a bare yes was never leave, and nothing now holds that a yes to a question that was no asking is none. The ruling in 296 as it stands asks only that one order be NAMED; the must above is what comes of that, so the ruling wants the word "asks" too. Nothing that forbids was loosened in them.

`test_captains_leave_153.py` passes whole (slow and all), and the fast cases of `test_knowledge.py`.

| Planted in the new test file's way | |
|---|---|
| a yes of any words; a "no" in the asking let by; two orders, the first taken; the yes not spent; accents not folded; a sick officer given the deck; "say to" read as leave | caught |
| **anybody's last words, and not that officer's to the captain** | **not caught** |
| **an older save's "him" is anybody** | **not caught** |
| **the deck given to a sleeping officer** | **not caught** |
| **the deck given on going from one place below to another** | **not caught** |

## Edges, one line each

- "Aye", and then "No, wait", "wait" or "not yet": the leave stands; only "belay that" or the order forbidden by name ends it. "You may tack ship" and then "no, wait" is the same on the trunk.
- After "may I tack ship?": "By all means", "Yes, once", "Aye, at once" and "You may" give nothing.
- "the royals can be set if it moderates", "... tomorrow", "... once we have weathered the point" are leave at once, as "set the royals if it moderates" is on the trunk.
- `draft a book` takes the captain to the cabin, and so gives the deck away.

## For later (the same on the trunk)

- "make the signal No. 314", and then "do not make the signal of distress": the leave stands.

## Not played

- An officer asleep or ashore as the captain goes below; a captain wounded in truth (the builder's test has it); two officers' stations held.
- The American book; the signals by night and in fog.
- A real model, and the player seated as the officer under a model captain.
