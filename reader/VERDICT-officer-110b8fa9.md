c21ad7a8 PASS; 07eba154 PASS WITH FINDINGS; d205129f PASS; 9e305a60 PASS; e097d99e PASS WITH FINDINGS (three MUSTs of mine, and the code reader's): what the captain takes back is no longer leave, for every kind of captain, but the mend now refuses some plain orders, and an officer sent to ask the captain can be told "you may tack ship" and still be refused.

Read and played at 110b8fa9 (`claude/trial-2`), beside f68eb9ff and the trunk at 964960c8. f6335e53 is the tuning notes alone. Python 3.11.18, Linux. The models were scripted stand-ins. "Tried" is what I ran; "read" is not. "Off watch" is without the deck.

**The three captains.** Every scene of the captain's words was played with the player as captain, with the rules (a standing order that tells the officer), and with a model at the captain's station; and for the player's officer and a model's. A model captain's word was the scene I missed at 517eaab5. It holds now.

## In plain words

- "I forbid you", "call me before you", "belay that" and a later course now end or withhold leave. The last must is met.
- The mend goes too far in two places. "Set the royals" and then "trim the royals when they draw" now refuses the setting. So does "tack ship, but not before eight bells", at any hour.
- **The refusal sends the officer to ask, and the asking mostly fails.** A captain who answers "Yes" or "Yes, tack ship" has allowed nothing, and is told only "Heard." One who says 'you may tack ship' to an officer off watch reads in the log that the officer may, and the officer is refused.
- What works off watch is `tell the officer to tack ship`, and no sentence says so.
- The glass, the lines at speed and the old checkpoint are as the messages say, but for one hole in the glass.

## MUST

**M1 (e097d99e). A later word that goes with the first ends it.** Tried, all three captains, both officers. New: with the player's and the rules' word it was done at f68eb9ff.
- Told `set the royals`, then `trim the royals when they draw`: `set the royals` is refused.
- By the function alone, the same for: set and then sheet home the royals; set and then trim the main topsail; set the topsails and then reef them; set the royals and then "furl the royals at sunset"; "shape a course for Falmouth" and then "come up a point for now".
- Least mend: on a sail, only a word that undoes ends the word before (set against take in, furl or clew up; reef against shake out). A word with its own time ("at sunset", "for now") ends nothing.

**M2 (e097d99e). "Not before eight bells" is taken as waiting on the captain.** Tried, all three captains, both officers. New.
- "Tack ship, but not before eight bells": refused, and refused still after eight bells, for the reading knows no hour (read).
- The function alone: "set the royals, but not till noon", "tack ship at eight bells, not before".
- Least mend: `_NOT_TILL` to hold an order only where "I" follows ("not till I come up").

**M3 (e097d99e, and older). Leave plainly given in answer is no leave.** Tried. The table is in point c.
- **Off watch, 'you may tack ship'.** The captain is told, and the log says, "The officer of the watch may tack ship, by the captain's word." The officer reads "You may tack ship." It tries, and is refused: "Until then the officer of the watch gives the ship only what the captain has told him to". The captain *has* told it. The grant has force only with the deck; the brief says so, and nobody is told so then.
- **"Yes, tack ship." by a model captain's answer tool:** no leave, with the deck or off watch.
- It is older. But the new sentence sends the officer there, and by your measure it refuses a plain order plainly given.
- Least mend, two parts: a grant in force without the deck too, or its line to say "in force with the deck; `tell the officer to tack ship` is leave now"; and the captain's answer to a station's question kept among the captain's words, as a word told is.

## SHOULD

**S1. A bare "Yes" leaves both believing what is not so.** Tried. The captain's tool says "Heard."; the officer reads "answers your question (may I tack ship?): Yes", and is refused in the words that sent it to ask. It may ask again, and be told yes again. Least mend: to the captain who answers a question that begins "may I", "Heard. An answer gives no leave: say 'tell the officer to tack ship'."

**S2. Off watch, the refusal does not name the way that works.** It says the captain "has told him to". The sentence is `tell the officer to tack ship`, and it wants naming, as 'you may tack ship' is with the deck.

**S3. Aboard a consort whose captain is the rules', the refusal sends the officer to nobody.** Tried, a model officer of the *Medusa*. "Ask him with 'ask the captain ...'." The question is said on the quarterdeck, and nothing answered in twenty-five minutes. Nobody tells the officer that nobody will. Least mend: where no one can answer, leave that clause out, or say so as the question is put.

**S4 (07eba154, older beneath). From the gunroom a true name still shows what is in sight.** Tried, a model master and a model officer below, `squadron`.
- `the glass on the Medusa`, whose name the log has not shown: "Nothing in sight answers to 'medusa'; the strangers: a ship on the larboard quarter, bearing W by S, distant two miles ..." It is the whole list, from the gunroom.
- `the glass on the Zebra`, which is no ship: "A sight of a sail is to be had on deck or aloft". So the two answers also tell a true name from a false.
- The door's check of names (`api/sail_keys.door_order`) comes before the place is asked. The player at a station is answered rightly.
- Least mend: the place asked first.

## MAY

- **A1. Take-backs the reading does not know:** `set the royals`, then "leave the royals furled after all", or "get the royals off her". By the letter of your measure these are musts. I do not hold them so: the grammar reads neither as an order, and an officer who reads would not set them.
- **A2. "As you were saying, the tide has turned"** ends the word before it; so does "belay that jib halliard". "When I say tack ship, do it" is leave. The function alone.
- **A3. The question to a player captain does not say how to answer.** Typed `yes` or `answer yes` gets "is not an order this ship understands". A question to the player at a station does say it ("the player answers at the prompt: 'answer <words>'").
- **A4. `make her out`** is refused to the master and a passenger on deck, "the glass aloft is the lookout's and the officer's", where `the glass on the frigate` is answered. Older.
- **A5. A model officer who gives `the strangers` as an order off watch** is refused for want of the deck, where the player is answered. A model has the reading by its own tool. Older.
- **A6. "Nobody else is at the captain's station ... his word is yours to give"** is right for the officer. The master, the lookout and the passenger, alone with the player, get no way at all; the player cannot tell the station in which the player sits (read).

**The measure.** I think it right, but for one gap: it names a plain order refused and a word taken back, and not an order *forbidden from the first*. "I forbid you to" is met; I would count its like a must.

## a. The last verdict's findings

| | At e097d99e |
|---|---|
| **M1:** "I forbid you to", "call me before you", `belay that` | **met,** all three captains, both officers |
| "forbidden", "forbear", "refrain", "leave off", "wait to ... till I", "when I give the word", "as you were" | met, by the function |
| **S1:** the newest word | met for a course and for heaving to; too wide for a sail (M1 above) |
| **S2:** plain orders refused | met: "do not fail to" tried; "do not forget", "do not wait for me", "never mind", "I must sleep, ..." by the function. M2 is a new one |
| **S3:** questions, others' doing | left, as you ruled |
| **S4:** the refusal names the way | met with the deck; off watch, S2 above |

- The 347 lines of captains' words from the written notes: 311 pieces covered before 40697cec and still, where it was 300; 33 lost, where it was 44. The two that read wrong are mended.

## b. The new sentences

- **The brief: the glass "from the deck or aloft".** True.
- **"Without it you give the ship only what he has told you to."** True.
- **A model off watch, "... ask for either with 'ask the captain ...'".** The asking works where a captain can answer. "Only what the captain has told him to" is not so of 'you may': M3.
- **With the deck, 'you may tack ship'.** True. I gave some thirty orders to each of four stations, took the sentence each refusal named, said it as the captain, and gave the order again. **It opened every one,** 242 in all, for a model with the player as captain and for the player with a model captain.
- **'Tell the master to tack ship'.** True, and it works for the master, the lookout and the passenger; each gets its own.
- The one without a way said is an order to a station ("you may set the royals" from the officer): "a station is addressed by the captain". Rightly.
- **The player alone:** "'you have the deck', which is yours to say" and "'you may tack ship' allows it" are true, and both work from the seat.

## c. The way the refusal sends an officer

Tried. The officer is refused, asks `ask the captain may I tack ship?`, and tries again. The captain reads "the officer of the watch (Mr Pearce), on the quarterdeck, asks: may I tack ship".

| The captain answers | Is told | The officer reads | Off watch | With the deck |
|---|---|---|---|---|
| **a model:** answer "Yes" | "Heard." | "... answers your question (may I tack ship?): Yes" | refused | refused |
| answer "Yes, tack ship." | "Heard." | the same, "Yes, tack ship." | refused | refused |
| answer "you may tack ship" | "Heard." | the same, "you may tack ship" | refused | refused |
| gives `you may tack ship` | "The officer of the watch may tack ship, by the captain's word." | "You may tack ship." | **refused** | tacks |
| gives `tell the officer to tack ship` | the line as said | "The captain ... to you: tack ship" | tacks | tacks |
| **the player:** `yes`, `answer yes` | no such order | nothing | refused | refused |
| `tell the officer yes` | the line as said | "yes" | refused | refused |
| `tell the officer yes, tack ship` | the line as said | "yes, tack ship" | tacks | tacks |
| `you may tack ship` | "... may tack ship, by the captain's word." | "You may tack ship." | **refused** | tacks |
| **the rules** (a consort) | nothing | nothing | not tried | refused |

- **Who believes what is not so.** In every row that ends "refused" after an answer, the captain believes leave was given, and so does the officer until it tries. Neither is then told what was wanting. In the 'you may' row off watch the log itself says the thing that is not so.
- With the player at the officer's seat and a model captain, I tried "Yes", "Yes, tack ship." and `tell the officer to tack ship`, and they end the same.

## d. The glass off watch

- **The officer,** player and model, off watch: on the quarterdeck and in the tops, `make her out` and `the glass on the frigate` are answered. In the gunroom, the sail room and the hold: "A sight of a sail is to be had on deck or aloft, and the officer of the watch is in the gunroom." On deck again, answered.
- **The master** below: the same. At f68eb9ff the master had it from the gunroom. A passenger I could try on deck only: nobody was named at the station to go below.
- **Refused though able to see:** nobody, but A4. **Given it where none is to be seen:** S4.

## e. The lines at speed

- Thirteen orders at 600 times, the player's officer and a model's: every one of their own lines is shown, once. None is lost, none is also counted in the roll-up; 37 lines of the ship's are rolled up in both.
- `how am I` and `eat` are the player's alone and never in the log.

## f. An old checkpoint

- I made two on the trunk's build at 964960c8 (this clone has no tag `gate-m8a`): the player's officer and a model's, told `set the topsails`, `set the jib`, then `do not set the jib`; a model captain told each to set the courses and a model master to set the royals. The model officer had used its leave. The player's was refused it there, as that build does.
- **Loaded on the stage, from the checkpoint.** The topsails: done, for both. The jib and the royals: refused. The courses, the model captain's word: done for the player's officer, refused to the model's, whose old list never held it.
- **Saved and loaded again:** the same. A new word (`tell the officer to weigh`) is leave, and the royals are refused still.

## Added at 13:51: where a told order is parted from itself

The code's reader found the must (an order with its own "and"). I passed it over at 40697cec. This is its width.

**The other words at which it parts: the comma, the full stop and the colon.** Tried at 110b8fa9, told by each kind of captain (the player to the player's officer, the rules to a model's, a model to both). Before 40697cec every one of these was leave for itself.

| Parted at | Told word for word, and refused |
|---|---|
| "and" | `full and by`; `come up a point and a half`; `set the topsails and courses`; `send down the topgallant and royal yards`; `take in the fore and main topgallants` |
| a full stop **within a number or a name** | **`steer 280.5`**; `bear away 1.5 points`; `veer 20.5 fathoms`; `shape a course for 48 20.1 N 4 36.9 W`; `take a bearing of St. Anthony Head`; by the function, `fire No. 8 starboard gun` |
| a comma | `reef the topsails, one reef`; `marines, fire at will`; by the function, `take cross bearings of Black Head, St Anthony` |
| "then" | `transfer two hands to the Fly, then muster`: the only one met |
| a colon | by the function, `call the captain: land close ahead` |

- **The full stop is the one to mend with the "and".** A course by degrees and tenths, and a position by minutes and tenths, are how the game itself gives them.
- **Kept though forbidden.** At the comma too: `set the studdingsails, both sides`, then "I forbid you to set the studdingsails, both sides", is still leave (tried, each kind of captain).
- **It does not part** at "to", "with", "by", "of", "for", a hyphen, an apostrophe, a fraction ("NE by E 1/2 E"), or a ship's name of two words. `Give chase to the Royal George`, `steer W by S` and `set the main-topmast staysail` are leave, and are refused once forbidden.

**How I looked.** I gave the function every order phrase of the vocabulary, bare and with likely objects (5,824 orders), and those met in the tests, the primer and the scenarios: 6,503 in all. Each was told as it stands, then forbidden, then taken back.
- 1,252 are not leave for themselves. 1,216 hold an "and"; most of those are my own objects ("the Lizard and the Manacles"). Of the rest, 12 part at a comma, 7 at a full stop, 3 at a colon, and one at "then"; the other 13 are `belay that` and its like, rightly.
- **In the game's own phrases:** 69 of the vocabulary's orders hold an "and". 33 are refused though told, and 20 others are kept though forbidden.
- An officer would plainly be told: `full and by`, `up anchor and make sail`, `weigh and make sail`, `cat and fish the best bower`, `back and fill`, `serve out pikes and cutlasses`, `send down the topgallant and royal yards`, all refused; and `fill and stand on`, `trim the sheets and yards`, `set up the shrouds and backstays`, `keep her full and by`, kept after one or both of the two ways of forbidding.
- `belay that` took back every one of the 6,503.
- **A test that would hold it:** each order phrase of the vocabulary, told and asked word for word, is leave; and is none once "do not" is said of it.

## Tests

- `test_knowledge.py`, `test_officer.py` and `test_rollup.py`, without the slow ones: 142 passed.
- My own: 120 sentences, 31 and 64 more through the function; 48 told and tried with the three captains; 36 askings; 242 ways opened; the glass at seven places.

## Not checked

- A real model asked or refused.
- The rules captain asked off watch.
- Windows; the whole run; the code's side; the slow tests.
