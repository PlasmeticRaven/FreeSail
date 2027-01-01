# Which sail is meant (carried fault 565), the successor: 05b55c77b. The play's side

**NOT YET. One must.** My five on 9c4fd5e7e are answered, and over my whole count neither the guns nor the boarders fall on a friend once.

Read: 05b55c77b30926d3fddb9279d7fdf9f5edc16a5b, beside the trunk 24bb47386 and, where the orders by words are compared, the glass 2207fc8e8. Linux, Python 3.11.18. By orders, in scenes I laid; no model was run. Scripts and outputs: `reader/scripts/glass/` (`away`, `col`, `count5`, `door5`, `edge5`, `save5`, `plants5`).

## The must: the ship the guns were laid on, five miles off, and an enemy alongside

We engage a French frigate at half a mile. In twenty minutes she draws away. A second French frigate comes up on the same bow to three and a half cables. Nothing has cleared the guns' mark.

| Order | 2207fc8e8 | 05b55c77b |
|---|---|---|
| `engage the frigate to starboard` | the one alongside | **"She is engaging a frigate (... distant five miles, under French colours) to starboard already."** |
| `lay her aboard: the frigate` | the one alongside | **the helm put for the one five miles off** |

- **Every time,** with the first ship gone to 1.2, 2, 3 and 5 miles, and after `hold your fire`. The boarders' order goes so even after the guns and the quarters have been secured and beaten to again, for the mark outlives that.
- **Nothing is asked.** The guns are not laid on the enemy alongside, and the company is told that it is engaging already.
- **It is the rule as it is written,** "the ship the guns are laid on is the one meant wherever she answers the words". In the askings it was made for, the ship engaged was the near one. Here she is not.
- **The least mend, to be ruled on:** she is meant unasked only where no other that answers is much nearer, by the same twice; else ask. The builder's own test of the rule would stand, for its other ship is never so near.
- **Until then** "the nearer frigate" takes the right one, for the guns and the boarders.

## My five on 9c4fd5e7e

| | Now |
|---|---|
| 1. The must: `lay her aboard: the French frigate`, or the Renard, to the British one | **Cured.** 70 places, 12 of them alike in every word: always the enemy, by colours and by name. The struck ship is no longer taken |
| 2. A sail showing no colours, in the enemy's old line | **Cured.** Asked every time; she was taken 6, 30, 59 and 115 times in 300 |
| 3. The keys: an enemy by her own key refused 8 and 12 times in 36 | **Cured.** 36 in 36 for the guns, the boarders, the chase and making out; the same with the guns already laid on the friend beside her |
| 4. Two alike in every word can be fought by no words | **Cured.** "The nearer", "the farther", "the second nearest", "the third nearest French frigate", and the question says so |
| 5. `take a bearing of` by the true distance; twice as far, and the struck ship, held by no test | **Cured.** The bearing goes by the lookout's; each is held |

## The count

The same 300 places and five ages: an enemy's frigate closing, a second near her bearing, the order in the lookout's line for the enemy. The second is a friend, then a neutral (Danish), then a ship showing no colours. **The same figures for all three, and for the guns and the boarders alike:**

| Age of the words | To the second ship | Asked | Nothing answers | To the enemy |
|---|---|---|---|---|
| just read | **0** | 19 | 0 | 281 |
| a minute | **0** | 50 | 0 | 250 |
| two | **0** | 66 | 22 | 212 |
| three | **0** | 87 | 35 | 178 |
| five | **0** | 131 | 58 | 111 |

It asks a little oftener than 9c4fd5e7e did (44, 54, 80 and 124 from a minute on), since words a few minutes old are now asked about.

**The chase is not under this rule,** and takes a frigate under British colours, not known for ours, as often as the glass does: in old words, up to 119 in 300. "Gave chase to a frigate on the starboard bow" does not say whose she is, where the guns' and the boarders' replies now do. **Should:** the same words in the chase's reply.

## The rest of its words, played

- **A neutral alone** is taken, and the reply says "under Danish colours" before a gun is fired. With an enemy by, she is asked about, and "the nearer" that is the Dane is not given.
- **Our own colours alone:** "Only a friend answers to 'frigate' ... say 'the British frigate' if you mean her", and that takes her.
- **Plain `lay her aboard`:** the guns' mark, the chase in hand, the enemy beyond a near friend; two enemies alike, asked.
- **False colours:** nothing told that she has not shown.
- **A save of 2207fc8e8,** the guns on the enemy, opened by the checkpoint: says it is another build's, and the orders go on with her.

**Edge:** of a Dane it says "Only a friend answers". She is no enemy, and no friend either.

## The three changed files of tests

The trunk's three files on this code: 18 cases red. What each protected, and now:

| | What it protected | Now |
|---|---|---|
| `_orders`: the farther of two alike is refused | never the other ship | **Held, and more:** she is taken as "the farther"; with that word taken away, refused as before |
| `_orders`: the boat's four | never the other ship | Held: pulled for the one whose key it is |
| `_orders`: carried out on her, five | she is found by her distance | Held; the two laid on one point, so that the distance is needed |
| `_pairs`: three | the order is not given to the other | Held, with "the farther" taken away |
| `_ours`: the consort fired into when the liar is gone | by her name never | **Held, and tighter:** nor by her kind; "our consort the Active" takes her |
| `_ours`: no name, never for ours | `chase her`, `lay her aboard` | Held. One thing turned about: the liar, passed for a friend by the hail, is no longer laid aboard. Right |
| `_ours`: two of one name | the nearer | Held for every order but the boarders, who now ask |

**Truth 7-141:** its test is not touched, and passes. **The primer's chapter 25:** the line is true of the game. It leaves out the last step, the near enemy where there is neither mark nor chase.

| Planted | Red |
|---|---|
| the true distance back | 3 |
| the boarders given words again | 5 |
| twice made four times; one and a half | 1; 1 |
| a struck ship may be meant | 2 |
| the ship engaged is not the one meant | 1 |
| words of a few minutes ago not kept | 1 |
| the boarders' door asks the chase's finder | 2 |
| a key with no "nearer" or "farther" | 8 |
| the chase may take one of ours | 2 |
| one under our own colours taken alone | 6 |

Nothing planted went unseen. (`test_sail_by_name.py`, and of the other three the cases of two alike, of ours and of the keys.)

**Tests on Linux, slow cases in:** the four files, 305 passed, none failed.

## Not played

- A fight carried to the grapple; night and fog; the page; a seated model; standing orders that engage; the joining above 3b8de5d7b; a replay of an older save.
