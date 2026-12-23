ab8a8c49 PASS WITH FINDINGS; 0044a55d PASS WITH FINDINGS (two MUSTs): each captain now comes home in the right boat, over every save and load I tried, but a consort told to send her boat to her own name now sends it to the player's ship, and once the player has taken another ship, a boat sent to the first ship by name goes to the wrong one.

Read and played at 34431751 (`claude/trial-2`), beside its parent 5aa66fce. Mine is the play; the code and the saves are the other reader's. Python 3.11.18, Linux. The models were scripted stand-ins. No save of the owner's was opened. "Tried" is what I ran; "read" is not.

## In plain words

- The fault is cured. On the parent, a boat sent for a visiting captain took the flagship's own. Here each captain is brought home to the right ship, one boat or three at once, and takes orders there again.
- "Come aboard" given by a visiting captain is safe to use. It brought each one home in every scene where the ships lay within a mile.
- The second commit opened a new hole. "Send the boat to the Lynx", said aboard the *Lynx*, used to be refused. Now the boat goes to the flagship.
- An older save plays on as it would have, wrong man and all, and nobody is left out of every ship.
- One place the mend does not reach does leave a man nowhere: a visiting officer who goes ashore in the host's boat.

## MUST

**M1 (0044a55d). A boat sent to the giver's own ship goes to the player's.** Tried; new.
- Three frigates, the *Amazon* the player's, the *Lynx* and the *Swift* within half a mile. Aboard the *Lynx*: `send the boat to the Lynx with the boatswain`. "Order: send the boat to the Lynx with the boatswain." The boat goes to the *Amazon*, and the boatswain is left aboard her.
- The same aboard the *Swift* for `send the boat to Swift ...`, `... to the ship ...` and `... to us ...`.
- On the parent all four are refused: "The boat is sent to another ship, not to her own."
- When the player's ship is beyond a mile, the *Lynx* is told that "the frigate is a mile and a half off".
- **Cause:** `hull_named` answers with the asking world both for the first ship and for the giver's own ship, and the new line takes every such answer for the first.
- Least mend: tell the two apart by the sail that was named (`known.id`), and leave "her own" refused.

**M2 (0044a55d). When the player commands another ship, the first ship's name finds the player's.** Tried; new.
- The game of `test_company_moved`: the first ship is the *Sherbourne*, and the player has taken up the *Fly*. A third ship, the *Swift*, sure of the *Sherbourne*'s name as in the builder's own test: `send the boat to the Sherbourne with the boatswain`. The boat goes to the *Fly*, and the boatswain with her.
- On the parent it was refused, as the fault says. When the deck is not sure of her name the right ship is found, on both.
- **Cause:** the comment says "the World's first ship"; the code takes `world.players`, which is the player's ship, whichever that is. `world.first_hull` is the first.

## SHOULD

**S1 (older; the builder names it as left). A visitor who goes ashore from the host is left nowhere, and the host's own man is put ashore for the visitor.** Tried.
- `naval-cruise` at Plymouth, the *Lynx* near by, her first lieutenant a visitor aboard the *Amazon*, held by a stand-in model. `go ashore` is accepted.
- At forty minutes the *Amazon*'s first lieutenant, who was on her quarterdeck, is ashore at Plymouth. The visitor is "in the boat" and in no ship, and was so still at the hour, with the boat pulling back empty. The visitor's `come aboard` answers "Nobody is named at the ... station".
- It is the same fault by the shore's road: the boat finds "first_lieutenant" in the host's company. A captain would go the same way (read).
- It is not of these commits, and I do not hold it against them. It is the only way I found to leave someone in no ship, and I would mend it next. Until then, no visitor should be sent ashore from another ship.

**S2 (ab8a8c49). The builder's "replayed" case tries nothing.** Tried.
- `test_a_boat_sent_for_a_visiting_captain...[replayed]` puts the captains aboard the frigate by hand, and that is not in the journal. In the replay they never left their own ships, no boat goes, and "each captain is at home" is true of itself.
- The behaviour is right: I made the visits by the captains' own orders and replayed those (point d). It is the test that wants it.
- Least mend: the visits made by an order, and the test to ask that the boats are out in the loaded game.

**S3 (older). A visiting captain can give away the host captain's letter.** Tried.
- The *Amazon*'s captain writes a letter and keeps it. The *Lynx*'s captain, aboard: `give the letter to Mr Harvey`. "The letter to Mr Pearce is in Mr Harvey's keeping."
- `orders/free.py` and `things.reach_why` ask only `thing.keeper == person.id`. The thing knows its keeper's ship (`keeper_home`), and `things._keeps` reads it. Least mend: `_keeps` in both.

## a. A boat for a visiting captain

Tried: both consorts' captains aboard the *Amazon*, each ship's boat sent for her own, with the visitors on the quarterdeck, in the cabin and in the gunroom; the host on deck or below; with and without models.
- **Here:** every captain is at home, the *Amazon*'s never left her, and each model's station is its own again.
- **On the parent:** in all four scenes the *Lynx*'s boat brought away the *Amazon*'s captain and left her own.

## b. Boats out at once

- **Three boats round a ring** (the *Lynx*'s captain in the *Swift*, the *Swift*'s in the *Amazon*, the *Amazon*'s in the *Lynx*): all home, each at the right station, and `set the royals` is taken from each. The parent did this one rightly too.
- **Crossing:** the *Lynx*'s and the *Swift*'s captains each sent to the other's ship, and the *Amazon*'s to the *Lynx*. Each arrives where sent. `Come aboard` brings the first two home and they give orders again. The third was refused, first for the boat being away and then because the ships had drifted two miles apart: the game's rule and not a fault.

## c. Two in one boat; a boat lost

- Two captains fetched in one boat: both arrive in the *Lynx*, her own at her station and the *Swift*'s a visitor, with models and without. The host stays.
- **Lost pulling out,** nobody in her: nobody is taken from anywhere.
- **Lost with the *Swift*'s captain in her,** the *Lynx*'s boat, while the *Ajax*'s boat was out for her own captain: picked up by the *Amazon*, still a visitor with the station. The *Ajax*'s captain comes home untouched.
- One ship cannot send another's captain on to a third unless that captain is aboard her: refused in words, rightly.

## d. "Come aboard", hard

- **By the captains' own orders throughout,** with a model at every captain's station, giving orders in its replies. Two captains go to the *Amazon* in their own boats. The *Lynx*'s says `come aboard`, and the *Amazon*'s launch takes that captain home. The *Swift*'s officer sends the *Swift*'s boat for the other. Both boats are out at once.
- **Saved and loaded** with both out, at 30, 700 and 1,000 seconds: by the checkpoint, by the plain replay, and by the acts. **In all nine every captain and station is as played at the load, and all are home at the end.**
- Afterwards each captain gives a deck order aboard the home ship, and it is taken.
- **One at a time:** right each time. The second captain was refused when the ships had drifted beyond a mile. The owner should know that: hove to, my ships drew apart by a mile in under half an hour, and a boat takes that long.

## e. The first ship by her name

- Aboard a consort, by the first ship's name: accepted, and the boat goes to her, with the *Lynx* followed or not. Aboard the first ship herself: refused as her own.
- The two holes are M1 and M2.

## f. Older and newer saves

Tried: five saves with boats out, made on the parent and opened here, and the other way, each from its checkpoint and played on for the boats' whole trip.

| The save | Made on the parent, opened here | Made here, opened on the parent |
|---|---|---|
| sent for the *Lynx*'s captain, going | the *Amazon*'s captain brought away, as the parent does | the same wrong man |
| the same, coming back | the *Amazon*'s captain, in the boat already, goes to the *Lynx* | the right captain, home |
| sent for both, going | the *Amazon*'s and the *Swift*'s | the same wrong man |
| both, coming back | the same two | the right two |
| two boats, one each way | the *Amazon*'s captain to the *Lynx*; the *Swift*'s home | the same |

- **Nobody is in no ship** at the end of any of the ten.
- So the builder's account is right. An older save with a boat still *going* takes the wrong captain after the mend too. By point d, "come aboard" given in that ship should bring such a captain home; I did not try it on these saves.

## g. Elsewhere by id alone

- **Tried:** the shore's errands (S1); a thing's keeper (S3).
- **Read:** `movement._in_the_boat_at_the_side` asks whether "captain" is among the boat's people. A visitor in one boat could be read as in the host's boat at her side, and so allowed `belay that`.
- **Read:** `People.remove` lets fall whatever is kept by "captain", whichever ship's, when a captain is moved to another company; and `People.captain`'s list of what a person keeps is by id too. `orders.py` (two places) gives a thing to the first person with the id.
- **Read, and sound:** the court, the prize master and the captive are looked for by name with the id; a person rehomed is given a new id.

## Tests

- `test_boat_names.py`, `test_between_hulls.py`, `test_door_follows.py` and `test_company_moved.py`, with `--slow`: 112 passed.
- My own: four scenes of a, three of b, four of c, nine loads of d and the earlier ones, ten saves of f, twelve orders of e.

## Not checked

- Windows; the whole run; the known truths; the code's side.
- Seven ships: I used three and four.
- A captive's or a prize's boat; a transfer of the company with two men of one post.
- A real model.
