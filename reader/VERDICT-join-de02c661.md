**FAIL** on de02c661 (stage `claude/trial-3` at d66f6533, beside 24eda90b on 9acc5a0e): most of my findings are closed, but three musts stand. Orders nobody aboard can hear are still carried out, a visitor to a ship whose captain is a model still cannot eat or sleep, and a word to a visiting officer sends that officer's own ship to sea.

The lead has ruled on the first and stopped this reading at 06:27, since the tip is to be named again; this is what I had sailed by then. All three are older than this tip. The third is where the officer's leave and the visitors meet.

Played on Python 3.11.18, with scripted stand-ins only and orders typed at the page's road. No file of the game was changed.

## In plain words

- From the quay you can no longer send your ship to sea by the order book, by a word to the officer, or by "you may weigh". You are told plainly that you are too far off to be heard.
- You can still have a glass sent aloft from the quay, and put the whole crew on half rations from the boat.
- As a visitor you now eat, drink and sleep for yourself, if the game holds your host. If a model does, you can do none of the three.
- If you tell a visiting officer of another ship to weigh, nothing happens in yours. The officer goes home and weighs that ship's anchor on your word.
- Leave you give your officer lasts while you are ashore and is the same when you come back. Nobody tells you what was done meanwhile.

## MUST

**M1. Her captain is still obeyed by people who cannot hear.** Each line typed in a fresh copy of the scene. (Sent as the early word.)

| Typed | from the quay | from the boat, once away |
|---|---|---|
| `the glass on her`, `the glass on the frigate` | done: "The glass aloft makes out the ship ..." | done |
| `take a fix`, `work up the reckoning`, `allow no set`, `observe an azimuth` | done | done |
| `make her out`, `heave the lead`, `heave the log`, `sound the well`, `set the reckoning to ...` | refused | done |
| `short allowance` | refused | done: "The people take it sullenly" |

- c45d66c0 says no glass goes aloft at a word from the quay. `make her out` is refused; `the glass on her` does the same thing.
- **Cause (read):** `movement.check` asks `_not_from_the_shore` only where the person is on the shore, so the boat is never asked; and NOT_FROM_THE_SHORE lacks the glass, the fix, the azimuth, the working-up and the set.
- **Least mend:** ask it wherever `out_of_hearing` answers, and add those verbs. Whether a captain may work up the reckoning from own notes ashore is for you to rule.

**M2. A visitor aboard a ship whose captain a model holds cannot eat, drink or sleep** (the last row of my table on 24eda90b; fault 365 is not closed there).
- `eat`, `drink`, `how am i`, all day: "At the prompt you are the owner, not the captain, while a model holds the captain's station ...". That is machinery, and untrue of a visitor.
- After twelve hours the visitor came home "thirsty and hungry", having last eaten at 10:00.
- **Cause (read):** `NeedsKeeper.stationed` leaves out the person at the prompt whenever a model holds the captain's station.
- **Least mend:** leave out her own captain there, and not a visitor.

**M3. A captain's word to a visiting officer is obeyed in the officer's own ship.** The *Lynx*'s captain sends Mr Newton, the officer of the watch and a model, to the *Amazon* in the boat. The player, Captain Bowen of the *Amazon*, says `tell Mr Newton to weigh`.

| Step | What the game does |
|---|---|
| the reply | "The officer of the watch, of the lynx, aboard the amazon may weigh, by the captain's word." |
| Mr Newton tries it in the *Amazon* | refused: "a visitor gives no order of her deck" |
| Mr Newton goes home and tries it in the *Lynx* | "By the officer of the watch, at the captain's word: weighing." **The *Lynx* weighs and is under way.** |
| the same without Captain Bowen's word | refused: "the anchor is let go and weighed by the captain" |

- This gives Captain Bowen the voice of the *Lynx*'s captain, which your ruling on fault 343 forbids. The *Lynx* weighs on 24eda90b too.
- New on this tip: the reply that the visitor "may weigh", which is false, and the leave kept in the visitor's own list and carried home.
- **Least mend:** a word to a visitor gives no leave, and is not looked for as one when the visitor is home.

## SHOULD

1. **A visiting model captain is told to hand over a deck that is not there** (the same on 24eda90b). Asleep below: "The captain, of the lynx, aboard the amazon has the deck: a man does not turn in on watch. Hand the deck over first". After `hand_over` the captain sleeps, and comes home to "the deck your book's": the deck of the *Lynx* is lost by a night's visit.
2. **A visitor's refusal offers what cannot be had** (new). "The captain allows it with 'tell the captain, of the lynx, aboard the amazon to weigh'". Said so, the player is told the visitor may weigh, and the visitor is refused.
3. **Nobody tells the captain what was done while away** (older). The officer veered cable from 84 to 112 fathoms. The page showed nothing ashore, and on the return only "The captain has the command again; Mr Pearce gives it back." The cable's own reading is right when asked.

## MAY

1. No hail can be made from the boat or the quay, near or far: "you must be aboard and on deck to give an order of the deck". It was so before.
2. `muster` from the quay and the boat gives who is on deck and how tired they are, though the anchor, the stores and the well are kept from one ashore.
3. `sleep` on the quay answers "You turn in below, ashore."
4. In the boat still at the ship's side, `you may weigh` with no officer seated answers "a model's door seats one first (docs/agents/Harness.md)". That is the older line, and is machinery.

## The points

**1. My findings on 24eda90b.**

| Finding | Now |
|---|---|
| M1, needs: aboard, on the quay, and ashore from one's own ship | closed; the host's body is not touched |
| M1, needs: a model at her captain's station | **open** (M2) |
| R1, the standing order, the sheet, from the quay | closed; the *Amazon* still lay at anchor and the captain got a boat |
| S1, the waterman's shilling | not looked at again |
| S2, `make her out`, `ask the lookout` | closed from the quay, open by another wording and from the boat (M1) |
| S3, the *Swift* answers a signal not to her | closed: she reads it and hoists nothing |

**2. From the quay and the boat.** 114 lines typed from each, then every one of the 603 verbs of the vocabulary. The words to the officer and the master, the leaves, "I have the deck", the standing orders and the sheets are refused in one plain sentence that says why and how to get back. What a captain may do ashore is still taken: the market, stores, hands, a waterman, letters, a draft of a book, eat, drink and sleep. What gets through is M1.

**3. A visitor, a day and a night.**
- **The player in the *Lynx*, her captain the game's:** ate, drank, slept and woke in the visitor's own body, and came home with the same hours. Nothing twice and nothing lost.
- **Her captain a model:** M2.
- **A model captain in the *Amazon*:** ate and drank there, was refused her deck, and slept only after SHOULD 1. The player's own meals and sleep were not touched. Home again, the visitor's own orders were taken.

**4. The leave and the boat.**
- **At Falmouth:** leave to veer cable was given, the captain went ashore, the officer veered, and the captain came back. The leave stood as given throughout, was used after the return, and ended when taken back.
- **At sea:** with the captain in another ship the command passes to the officer, who then needs no leave: to fill away and heave to were done "in command". The leave was unchanged.
- From the boat and the quay a leave can be neither given nor taken back, and the player is told so.
- **The wind did not change:** neither scene keeps weather, and it refused my order for it. So I have not seen a leave used because the wind shifted.
- What the captain is told: SHOULD 3.

**5. A day with a boat in it.** The dispatches from Falmouth, nine hours: anchored, the boat ashore for a cargo, and orders typed through the day. The log is the same on both trees, 192 lines, one digest. It is a scenario's day, not one of the suite's pinned days.

## Tests

`test_visitor_ashore`, `test_boat_names`, `test_between_hulls` and `test_squadrons`, with `--slow`, on the stage: 112 passed.

## Not checked

- The words of the leave, the journals and the seam in the code: other readers have them.
- A prize's captain home without a post. A real model. The player seated as an officer and visiting: the replies are the same as on 24eda90b, and I went no further.
- Coming home at sea: the ships drifted more than a mile apart and no boat could be sent.
- Saves of these scenes.
