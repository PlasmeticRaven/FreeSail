PASS WITH FINDINGS. Every shipped scenario ends the same on the commit as on its parent, the pause falls from about seven seconds a ship to under one, and what a consort's lookout loses is only sail that was never there; there is no MUST.

Read and sailed 65eb5d3f beside its parent e09eddae. My reading is the play; the code's side is the other reader's. Python 3.11.18, Linux, four sailings at a time. No model was seated and no command-line agent program was started.

## In plain words

- I sailed nineteen shipped scenarios on both codes, six to fourteen hours each. Every ship is in the same place, on the same heading, at the same speed, at every ten-minute mark.
- `prize-home` ends as it did: the prize takes the ground at the same second, and is still aground when I stopped.
- The old way was worse than was thought. The thrown-away ships carried the real traders' numbers, so a lookout who had "hailed" one never hailed the real trader of that number. A real smack two cables off went by with no word. She is hailed now.
- One case does go otherwise: `captive`, if the player turns the trade on, which it does not ship with. A frigate action ends two and a half hours sooner, and other traders sail. That is the luck of the draw falling otherwise, and not a fault of this mend.
- Behind that case is an older oddity: the one World's trade draws its luck from whichever ship is being followed.

## MUST

None.

## SHOULD

**S1. The mend is not without effect on the real sea, and its note should say so.** OBSERVED.
- The commit's words are that every ship's place, heading and speed are the same. That is so wherever the player's own ship is the one followed. In `captive` with `business: on` it is not.
- There the ship followed is the *Didon*, who is crewed. `Business._rng` (`freesail/world/business.py`, line 282) takes `self.world.rng`, and that is the followed ship's. The old temporary World had already drawn from the *Didon*'s own `business` stream; now it is fresh. So the real trade is drawn otherwise from 3,600 s: a *Fortuna* on the old code, and not on the new.
- **Shown:** with the trade made to draw from the World's first ship, old and new give the same trade for the hour I sailed.
- It can come wherever the followed ship is not the first: a captive, a player who has taken another command, `follow` (the last two INFERRED).
- Least mend: a sentence in the tuning notes and the fault's entry.

**S2. The trade's luck should be the World's own.** Older than this commit, and for the lead to place.
- By S1's cause, following another ship changes which traders put to sea. The least mend is `self.world.first_hull.rng` in `Business._rng`. It moves any day that follows another ship with the trade on.

## MAY

**M1. In the second she is crewed a consort's station is told "nothing in sight" with her squadron a cable off.** The *Nimble* and the *Sparrow* are told so on both codes, and now the *Medusa* too. At the next minute she sees them. A captain crewed while investigating a stranger so gets "No sail in sight to make out." once, where the old code had a ship made out that was not there. OBSERVED. Least mend: her first look taken after she is in the real sea.

## 1. Every shipped scenario, how it ends

"The same" is the same ships, place, heading, speed and state at every ten minutes, and the same events of taking the ground, anchoring, striking and sinking.

**The trade is on in nine shipped scenarios,** and only there can this line do anything: elsewhere the field was empty already.

| Scenario, hours | Ships crewed | How it ends, on both |
|---|---|---|
| `prize-home`, 14 | the prize | the *Amazon* anchors at 28,423 s; the prize takes the ground on mud at 31,364 and is aground at the end. **The same** |
| `dispatches-falmouth`, 14 | four fishermen | the *Sherbourne* anchors at 30,162 and again at 47,481. The same |
| `merchant-ship`, 14 | one trader | the player's ship at anchor; the trader takes the ground three times, from 23,720. The same |
| `merchant-schooner-plymouth`, 14 | two traders | at anchor; the two take the ground three times and twice, from 7,051. The same |
| `smack-falmouth`, 12 | one trader | at anchor; the trader takes the ground at 6,739. The same |
| `merchant-brig`, 14 | one trader | at anchor. The same |
| `merchant-cutter`, 12; `lugger-roscoff`, 14; `the-channel-observed`, 12 | none | the same |

**Those that crew ships or sail in company, with no trade as shipped:** `squadron` 10 h, `convoy` 10, `convoy-six` 8, `blockade` 10, `captive` 8, `encounter` 8, `first-action` 6, `tender` 8, `exercising-the-great-guns` 6, `spithead` 8. Every ship and every log is the same, line for line.
- The squadron keeps together, the *Nimble* and the *Sparrow* straggling and coming up. The convoys arrive nowhere in that time and nobody is lost; the *Friendship* straggles. The *Renard* strikes in `first-action`. In `captive` the *Didon* is still beating for Brest, the *Amazon* her prize in company. Nobody takes the ground.

**The same scenarios with the trade turned on,** as a player can from the harbour:

| Scenario, hours | Ending |
|---|---|
| `squadron` 12, `convoy` 12, `convoy-six` 10, `blockade` 14, `encounter` 10, `naval-cruise` 14 | the same |
| `captive` 10 | **not the same:** the *Didon* fights the frigate *Snake* on both, takes her, and she sinks. The *Snake* strikes at 29,100 s before, at 20,580 now. At the end the *Amazon* is some forty-five miles from where she was |

- In `captive` the action parts as it begins: the *Snake*'s place differs by 13,800 s, and the *Didon*'s captain shifts to the other battery at 13,800 for 13,740. The two lookouts' guesses had differed since each was crewed (that this is the cause is INFERRED; the trade's draw had parted too).

## 2. The consorts' own logs

The nine with the trade on and the seven with it turned on crewed 20 ships. Six logs are the same, and fourteen part. Each parts first in the second she is crewed.

**Is every parted line a hail of a sail not on the real sea, or what follows from her guesses?** Nearly. These are the kinds:
1. **The false hails go,** with "makes out nothing more of", the glass on them, and "is out of sight" a minute later.
2. **Marks of the land are hailed in their room.** They are true.
3. **Real sail is hailed that was not before.** The false ships had real numbers (`business-1`, `business-2`), and the lookout keeps what is hailed by number. In `dispatches-falmouth` the *Union*, crewed at 16,140 s, had a real smack two cables off and another at three. The old log never hails them; the new does at 16,200.
4. **Distances are guessed otherwise,** "three miles" for "four", since the false hails had drawn from her lookout's stream.
5. **What her captain says or does on those guesses:** lines of the rule of the road a minute sooner or later, and in the *Union* one helm order, "bear away two points", at 16,440 for 16,500.

**Does her sailing part?** I traced her place, heading and way each second, old beside new:

| | Ships | Parted |
|---|---|---|
| `dispatches-falmouth` to 18,600 s | three | none, the *Union*'s order among them: she was in stays, and it changed nothing |
| `blockade`, trade on, to 9,000 s | two | none |
| `squadron`, trade on, to 18,000 s | three | none |

- In `captive` with the trade on it does part, as above. So it can: the guesses reach her captain's judgement.

## 3. The real trade

- **The same,** in every scenario of point 1 but `captive` with the trade on: the same traders, by number, name, place, heading and speed, at every ten minutes to the end.
- In `captive`: S1.

## 4. What a station aboard a consort is served

All 119 readings, as she is crewed and at 120 and 180 s, in `squadron` with the trade on and in `prize-home`:
- **The *Medusa*, as she is crewed:** five readings differ, the lookout's, what is in sight, and the strangers'. Old: "a sail on the starboard bow, bearing NNE, distant four leagues", who is not there. New: "nothing in sight". The other 114 are the same.
- **The *Nimble*, the *Sparrow*, the *Deux Frères*:** all 119 the same.
- **A minute later and after:** all the same.
- **Nothing phantom is left.** In the runs of points 1 and 2 no new log hails a sail in the second she is crewed, and her lookout's memory holds none. The old memory kept the false number for good.

## 5. The pause

Real seconds, four sailings at once on four cores:

| | Old | New |
|---|---|---|
| `squadron` with the trade on, three crewed at tick 60: the whole second | 25.3 (19.1 alone) | 9.2 (5.3 alone) |
| each of them, crewed | 5.2 to 7.0 | 0.5 to 1.0 |
| `prize-home`, the prize | 11.9 | 0.5 |
| `captive` with the trade on, two ships | 16.2, 15.8 | 0.7, 1.9 |

- About half of what is left of that second is not the crewing: scenarios that crew nobody then take 3 to 6 s at tick 60 with the trade on.

## Tests

- `tests/test_crews.py`, `test_business.py`, `test_squadrons.py` and `test_prize_scenarios.py`, on the commit, with `--slow`: 68 passed, none failed, none skipped.
- The new test, `test_a_ship_crewed_where_the_trade_is_on_peoples_no_sea_of_her_own`, fails on the parent e09eddae, as it should.

## Not checked

- The owner's own squadron scenario of seven ships, which I do not have.
- The code's side: saves, and what else the temporary World makes.
- Windows. The stage with 7b9e1395. The whole run.
- Which pinned days crew a ship with the trade on: I sailed scenarios, not the tests' days.
- The thirty or so shipped passages with one ship and no trade, where the line can do nothing.
- A real station's turn aboard a consort: I read its readings, and seated nobody.
- Scenarios past the hours given.
