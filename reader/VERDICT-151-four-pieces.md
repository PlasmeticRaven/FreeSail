# Package 151's stack, four pieces of seven

*Player-reader B, 1 January 2027, 06:15 to 06:39 UTC. Linux, Python 3.11. Beside them the trunk's code tip 24bb47386. The door's reader's VERDICT-57 read first. Stations held by the repository's own stand-in; no model, no program of any maker; I took no seat.*

| | Hash | Piece | Verdict |
|---|---|---|---|
| 3 | 82f22a162 | 514, a boat sent by the lookout's words, and recalled | **PASS**, one should |
| 4 | 637162f21 | 530, people parted from their ship | **PASS**; the should is met |
| 5 | eaeca0685 | 516 S-A, the director moves a person aboard | **PASS**; both musts and the should are met; one question to rule |
| 7 | 33599466b | 516 S-B, hands lent and taken off | **NOT YET: three musts** |

**The scene** (`reader/play/boats151/road.yaml`): the `tender` scenario with a frigate more: the Amazon, 264 people, at anchor in Brixham road; the Juno, 264, in company, and the Raven, 30, at anchor two cables off. Everything by orders, but where a line says otherwise.

## (7) S-B: three musts

**MUST 1. A boat sent to take hands off cannot be recalled.** `send the boat to the Juno for twenty hands`; 150 ticks on, `recall the boat`: "recalled ... she pulls back". She comes alongside at 1050 and goes away again at 1050, and by 3510 the twenty are aboard us. Recalled four times running, she went out four times. The same with `for our hands`, and with `for her people`: recalled, and three hours later she had brought off 92 and was still plying. By reading: `recall_boat` empties `landing` and `fetching` and not `take`, so the "back" stage finds more to come and `_take_again` sends her.

**MUST 2. Her hands become ours for good when the boat taking them home comes back with them.** Twelve of hers in our watches, `send the boat to the Juno with her hands`, 120 ticks, `recall the boat`: we have 276, she 252, and no mark that they are hers. `with her hands` is then refused, "None of the Juno's hands are in our watches", and `the people` names none. The same of the second load of two recalled on its way, and the same with no recall at all when the Juno left the sea meanwhile ("found no ship where the Juno lay"). By reading: `send_hands_home` drops `hands_of` as the boat leaves, and nothing puts it back.

**MUST 3. Men taken off, or ours coming home, vanish with a lost boat, and no log says so.** Twelve of the Juno's in the boat pulling back, `world: aboard: the boat swamped`: both logs are silent of them ("The launch swamped alongside. A new one is the yard's."), and the two ships muster 516 where they had 528. Ten of ours on their way home: 518. Going OUT with a loan it is right: "twelve hands picked up by her own side", and the count is whole.

**What is right in it:**

- Lent in two loads, five called home, then the rest; twenty taken off and sent home; ten lent by the Juno's own captain in her own boat: **the count is 528 at every step**, and the marks with it.
- **Whose word.** A ship not in company, a neutral and an enemy are each refused for ten hands, her hands and her people, in words that say why. A captain the stand-in holds is asked in his own log, our boat is not sent, and his own order then brings them.
- **Each line is in the log of the ship it belongs to:** "lent" and "went down into the Amazon's boat" in hers, "taken off" and "came home" in ours, "asks for" in the held captain's.
- **Saves:** six, each in the middle (a loan with the first load away, and between loads; hands taken, in the boat and on the second trip; her hands going home; her people): by checkpoint, by transcript and by the acts, the same at the save, and after 4,000 ticks more the same end and both ships' logs line for line.

**Edges.** `for her people` empties a sound frigate in company, her captain the last, in eight hours, and nobody objects. Ten hands lent to the Raven took five of the Juno's along with ours; called home they were the Juno's again.

## (3) 514: PASS

- **Recalled on each errand** (played on (7), which holds it). With a man, for a man, and with a load of a loan: she comes back with whoever is in her, the men told off stand down, the count whole. Ashore with a man, ashore for nobody, and with the kedge: refused, "she is not recalled from that, and comes back when it is done", and she does.
- **Two frigates in sight:** `the frigate` is refused and both are named; each by the lookout's whole words goes to her own, and the line says where she lies. `hail the boat` says what serves. On the trunk `the frigate` is taken with two in sight and the line does not say which.

**SHOULD: "the nearest frigate" sends the boat to the quay.** `send the boat to the nearest frigate with Mr Pearce`: taken, and six minutes later "The launch away for the quay at Brixham with Mr Pearce, for the prices and what news there is." He is gone most of an hour. The same for `the other frigate` and for a ship no longer on the sea. The trunk does the same; but this piece is the one that now answers "say which", and these are the words a captain will say. Any words after "send the boat to" that name no sail and no shore want a refusal.

**Edges.** With no boat away `recall the boat` says "No boat of hers is away as a vessel to bring alongside". A boat recalled is still said to be "alongside from the Juno".

## (4) 530: PASS

- Mr Pearce and the gunner left in the Juno, and the Amazon under sail for an hour and a half to eleven miles: **one line**, at a mile, with both named, on (4) and on (5).
- The reader's count, by the function as they did it: two ships at 0.99 and 1.01 miles by turns, **one line in the hour** where there were 31; the same between 0.51 and 1.2. Between 0.45 and 1.2, each crossing tells it again, as it is meant to.
- The prisoner and the prize's man I did not play; the piece's own tests hold them and passed.

## (5) S-A: PASS

- **Must 1, met.** The Juno's officer held by a stand-in: `goes to the hold`, `goes on deck`, `to the cabin`, `goes aboard the Amazon by the boat`: each refused, "the director moves no held person", and twenty-five minutes on he had not stirred. The same of him as a visitor aboard us. Our own held officer: refused in every form, aboard us or aboard the Juno.
- **Must 2, met.** The Juno's second lieutenant aboard us and the Juno gone, foundered (by her own function called) and with her voyage ended: he goes to the cabin, on deck and to the gunroom, each a minute on the way, and can be sent for. A copy taken while he was on his way ended the same.
- **Its should, met:** a dead man is refused, "he goes nowhere". The captain's `send for` still passes the word for him.

**TO RULE: the narrowing leaves one way to move a held man.** The Juno's held officer on a visit aboard us: `person: "Mr Gregory" comes aboard the Juno` is **done**, and he is on her quarterdeck. The trunk does the same. Our own held people are refused in that form. So of the `comes aboard` form it is another ship's held visitor alone who is carried, and only home. Whether the must forbids that is yours.

**Edge.** Two of one name in one ship: "Say which, with his ship"; said with his ship, "Nobody named Mr Davies of the Juno is among the people of any ship".

## Tests

On 33599466b, the stack's seven files, `test_company_moved`, `test_between_hulls`, `test_captain_away` and `test_boat_director`: 191 passed, none failed; 23 slow ones left out by the tier.

## Not done

The other three pieces; a prize's hands; hands lent and wounded; a boat lost to a shot; a ship making water beyond her pumps (its test passed); the slow tier; the whole suite; Windows.

*My plays: `reader/play/boats151/`, each `python FILE.py FOLDER` from a worktree's top.*
