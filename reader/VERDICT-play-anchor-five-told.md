# Three small hashes, played: the anchoring, the first five minutes, told whoever has the deck

**PASS, all three.** No must.

| | the tip I judge | what I played it on |
|---|---|---|
| 1. The anchoring | 9b05298b | the two hours in `tender` and the taking up on 9b05298b; cases 2, 3, 4 and 6 on d5307c25 |
| 2. The first five minutes | 84e8a6f8 | `convoy` and `dispatches-falmouth` on 84e8a6f8; all of it on aa505e83 |
| 3. Told whoever has the deck | 0ffc3973 | 0ffc3973 |

The trunk's code 0335b5bf was played beside each. Python 3.11.18. Everything was typed at the game's own console through a pty, as a player would, unless marked; no file of the game was changed, and no real model was seated. My scripts are in `reader/scripts/play/`, with what the game said.

## 1. The anchoring: PASS

**`tender`, two hours, then the boat.**

| | the trunk | 9b05298b |
|---|---|---|
| the glass on the Raven, at the start | hove to | at anchor |
| after two hours, `send the boat to the Raven with Mr Pearce` | "three miles and a half off, beyond a boat's pull"; six miles at full detail | alongside in 8 minutes, back in 21; "Mr Pearce went aboard the Raven" |
| `send the boat to the Raven for Mr Pearce` | refused | "Mr Pearce came aboard from the boat" |
| `make the signal to weigh` | no answer | "The cutter hoists the answering pendant"; far off she is then hove to; at full detail "at anchor, her anchor coming up", and under way in 12 minutes |

The same with `crewed: {cap: 2, range_nm: 4}`.

**The standard cases in `tender`:**
- **2, a visit:** there and back, 8 minutes each way. On the trunk the Raven was carrying me off under way, and the way home was 18 minutes. Nobody aboard says a word, as on the trunk.
- **3, an officer sent:** works. **On the trunk, sent at two minutes, Mr Pearce could not be fetched at forty: "The Raven is a mile off, beyond a boat's pull".** Here the officer came home.
- **4, a visitor:** her master comes in our boat. The rest is as player A found it.
- **6, two boats:** no order of mine brought a boat of hers, so it was not played.

**Taken up at her anchor.** The schooner Fly in ordinary at Falmouth, by my own scenario file: `go to the boat`, `come alongside the Fly`, `take command of her`. An hour and a half later the best bower is still down with 72 fathoms out, and by the reckoning she is where she was. `weigh`: aweigh in 15 minutes; `set plain sail`: she makes sail. The trunk the same, with 40 fathoms out.

**A trader in port near us, brought to full detail (by a script):** she lies at her anchor, does her business, weighs and sails. On the trunk she had no anchor down and was aground within the hour.

Edges:
- `hail the Raven: send a boat` is answered "Aye aye: heaving to." by a ship at anchor: the trunk's words. She stayed at her anchor.
- A merchant I laid at an anchor outside a port, on a voyage, and brought to full detail lay there three hours of daylight without weighing (by a script). On the trunk she sailed about with no anchor down.

## 2. The first five minutes: PASS

An order in the first minute, past five minutes, `captain: carry on`, and an order in the minute after:

| | the trunk | 84e8a6f8 |
|---|---|---|
| `encounter`, `steer north` | not played by me | stands aside at once; still the player's past 300 s |
| `convoy`, `steer south` | at 10:05 "By the captain, on passage: shaping a course ..." | stands aside at once; the player's still at 10:07 |
| `prize-home`, `steer north-east` | the same, at 10:02 and 10:05 | the same |
| `dispatches-falmouth`, `steer south` | the same, at 05:06 and again to 05:18 | the player's at 05:27; not aground |
| then `captain: carry on` | "is not standing aside; he commands her" | "carries on", and shapes a course within the minute |
| an order 20 to 30 s after that | taken | stands aside again, said |

- `make tea`, a question and a reading do not take her from her captain; `heave the log` does.
- An order before the clock is started takes her too. The opening line is then not said, and need not be.
- With `--standing-orders`, which gives the player's own book at the start, the captain keeps her, as on the trunk.

**The opening line, as it reads:**

> Captain Bowen has the ship, to convoy the trade from Falmouth to the Start; any order of yours takes her from him, and 'captain: carry on' gives her back.

It is said in all twelve scenarios that give an intent: "to keep the station off the Lizard within 10 miles", "bound for Falmouth", "to trade copper ore from Falmouth to Plymouth", "to cruise off the Lizard within 10 miles".

**As a player new to the game:**
- **Is it true?** Yes, at the captain's prompt, in every one.
- **Does it tell me what to do?** Yes: that I need do nothing, that I may simply order, and how to give her back.
- **What puzzled me: who is Captain Bowen?** `the people` has "Captain Bowen: in command", and `where am I` says I stand on the quarterdeck: Captain Bowen is me. The line has me taking my own ship from myself. "Stands aside at your order" had this on the trunk already.
- **Where it stands:** in the first second after the clock starts, under a dozen lines of hands aloft. It is marked with a star, and I had to look for it.

Edge: with `--seat officer` the same line is said, and there it is not true. `trim the sheets` is answered "The officer of the watch has not the deck (the captain has it)". Least mend: say it only where the prompt is the captain's.

## 3. Told whoever has the deck: PASS

**The private signal.**

| | the trunk | 0ffc3973 |
|---|---|---|
| `first-action`, her captain makes the signal, I take the deck at 660 s (`steer south`) | the reply is seen; not a word that it is wrong | at 10:12 "The cutter answers the private signal wrong: a stranger under false colours, an enemy." |
| the same, the deck mine from the first minute, and `make the private signal` mine at 10:10 | the captain had taken her at 10:05 and beat to quarters | the same line at 10:13; **"The guns: 6 12-pounder carronades; secured" at 10:25** |
| `encounter`, `steer north` at 330 s | nothing said | the same line at 10:15; the guns secured at 10:25 |

Nothing was done over my head by it: no drum, no hail, no course. In the first game the hands went on casting loose the guns, which her captain had ordered before I took the deck, as on the trunk.

**The noon.** `first-action`, the ship left to her captain; the cutter strikes at 11:43.

| at 12:10 | the trunk | 0ffc3973 |
|---|---|---|
| `where am I` | "in the gunroom" | "on the quarterdeck" |
| `the enemy` | "to be had on deck or aloft; you are in the gunroom" | "a cutter, 8.4 cables on the larboard bow, struck" |
| `the prize` | refused the same way | "no prize" |

The log says at noon "Mr Bowen works the day's work where he stands."; at 12:25 all is still so. Below by my own order: "The enemy: to be had on deck or aloft; you are in the cabin: come on deck to have it." I did, and had it.

**`captain: stand aside`** is taken: "Mr Bowen stands aside at your order ('captain: stand aside'); the deck is yours, and her guns are secured; 'captain: carry on' gives her back to him." Said again: "Mr Bowen stands aside already; the ship is yours." In `tender`: "She has no rules-based captain to stand aside; the ship is yours." On the trunk each is refused as "an order to the world".

Edge: "She has no rules-based captain" is the builder's word and not a player's.

## Tests

On 0ffc3973, which carries all three: `test_told_whoever_has_the_deck.py` 6 passed, `test_first_five_minutes.py` 7 passed. `test_consort_at_anchor.py` and `test_laid_afloat.py`, with the slow ones, were stopped together by my time limit after 59 passed and none failed; the first's six are among them.

## What I did not check

- The browser page; the saves and the replay (another reader's); a real model.
- The whole suite; Windows.
