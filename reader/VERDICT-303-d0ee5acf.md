f88509f7 (carried fault 303's sixth, read at d0ee5acf) PASS WITH FINDINGS (two MUSTs): both my musts on the fifth are closed, but a visitor can still write a sheet of standing orders and post it in the ship's book, in her captain's name, and she goes to sea; and a visitor's signal is obeyed by the ships under her captain's orders.

This reads the SIXTH commit alone; the rest of d0ee5acf has other readers. Played on `claude/trial-9` at 8e9589ca (tree fe64e651). Every order for the player was typed at the page's road (`ui.server.Driver.submit`), but for the first boat. Falmouth: the player is Captain Bowen of the *Amazon*, visiting the *Lynx*, Captain Pope, with a stand-in model at her officer's station. No save of the owner's was opened. "Tried" is what I ran; "read" is not.

## In plain words

- Home again, the player is home: prompt, orders and saves.
- The front door of the *Lynx*'s order book is shut to a visitor. The side door is open: write the orders as a book, and post the book.
- Signals need a ruling. A visitor may make any signal from her, and a ship that takes the *Lynx*'s orders does what it says.

## MUST

**M1. A visitor posts a sheet of orders in her book, and she obeys it.** Tried, aboard the *Lynx* and from the quay alike.

| Typed | Reply |
|---|---|
| `standing order "w": every glass then weigh` | refused, rightly |
| `draft a book "to sea": standing order "w": every glass then weigh` | "Captain **Pope** drafted a book, 'to sea': a standing-orders sheet of 1 order, in the library with his mark." |
| `post the book "to sea"` | "Captain Pope posted the sheet 'to sea': Standing order 'w' entered in the book: every glass then weigh." |
| half an hour | "By standing order 'w': weighing." "The best bower is aweigh." The *Lynx* is out of port. |

- Captain Pope was on the quarterdeck throughout and wrote nothing. Any book a visitor drafts bears Captain Pope's name, a harmless note too.
- **Cause (read):** in `orders.handle` the `books` branch refuses a captive and has no visitor's refusal beside it, as its neighbours now have. `HER_CAPTAINS` in the test has neither line.
- **Least mend:** refuse the visitor there. If a visitor is to keep a note, it must bear the visitor's name.
- `give the book "cargo" to the boat` is refused already.

**M2, for your ruling. A visitor's signal is her captain's order to the ships under her.** Tried.
- The *Swift* under the *Lynx*'s orders (`ship "Swift": under the orders of the Lynx`, the only world order in it). The visitor types `make the signal to weigh`. The *Swift*'s log: "By the captain, in port: weighing anchor (the signal from the commander: Weigh)."
- With no ship under her orders there is no harm: the *Amazon* and others read it and do nothing. The *Swift* under the *Amazon*'s orders does not obey a signal the player makes from the *Lynx*, rightly.
- You said a should at most unless it gives the visitor her captain's voice. Here it does, in a squadron. If you hold that the captain lends the flags by courtesy, it is a should.

**On signals, what a visitor in life could do.** A visiting captain asks, and her captain or her signal officer has the hoist made. It is her signal, made by her people. The common wants are few: call my boat, speak to my own ship, tell my ship to do something. A visitor would not order the general chase from another's halyards, unless senior and commanding both. So the narrowest rule that serves: a visitor may signal to the visitor's **own ship**, and hail. The numerary signals that order a squadron are her captain's.

## SHOULD

**S1. "Ask" is not in the visitor's own name.** Tried. `tell` and `say` are: "Captain Bowen, a visitor of the Amazon, on the quarterdeck, to the officer of the watch: ...". But `ask the officer of the watch how she sails` reaches the model as "**a question from the captain**", and the log has no speaker. The officer answers his own captain. The builder's list has "ask" with the other two.

**S2. A visitor hauls down her private signal.** Tried. `show the private signal` is refused as her captain's to order; `haul down the signal` took down "the private signal, a blue flag at the mizen topmast head", which the *Lynx* had made herself. Least mend: a visitor hauls down only what the visitor made.

**S3 (my should on the fifth, and not in your list of what is left).** From the quay `heave the log` and `make her out` are still done aboard the *Lynx*; aboard her they are refused.

**S4. A file of orders is "read" and is not.** Tried. `read the standing orders from data/scenarios/merchant-passage.orders`, as a visitor: "Read 42 standing orders", and not one is in her book. The refusals work; the sentence is untrue.

## MAY

**Y1.** The refusal is one sentence for everything, some sixty words long, and says "gives no order of her deck" of the colours, the book and the officer's leave alike. It is true, it is in the world's words and it says what to do instead. It never says the one thing a visitor would do: speak to her captain. "Ask Captain Pope" would be shorter and truer.

**Y2.** The refusal tells the visitor to "hail her" to reach the visitor's own ship. `hail the Amazon: send my boat` is answered with a name and a port, and nothing comes of it.

**Y3.** `come aboard` now brings the player's own ship's boat when the visited ship's is out, and says only "Order: come aboard." The player finds out which ship on arriving. A word would do: "the Lynx's launch is away; the Amazon's is sent".

**Y4.** The older save: the player is put right, and the *Lynx*'s captain, whom the old fault had landed instead, is still on the quay. By the old rules that is where the captain was.

## 1. My two musts on the fifth

**Closed,** tried.
- **Home by the player's own boat, the *Lynx* at sea:** `where am i` "aboard the Amazon, on the deck"; `set the royals`, `heave the log`, `go below`, `beat to quarters` are all done by the *Amazon*, and the *Lynx* sails on. Saved and opened by both roads, the same.
- **The standing order:** refused aboard and from the quay, with `belay`, `standing orders`, and a sentence of the book by its name. (M1 is another door.)
- **Planted again,** in memory only: with `_voice_elsewhere` answering no, three tests fail (`..._gone_his_own_ships_boat...`, `..._her_boat_lost...`, `..._a_model_home_by_its_own_ships_boat...`). With `visitor_at_prompt` answering nothing, two tests fail in the file, at the place of the two cases of the book. With the load's mend taken out, one fails.

## 2. The builder's list, each line typed

**May, aboard the *Lynx*.**

| Line | What came |
|---|---|
| `say`, `tell` (officer, captain, Captain Pope) | in the visitor's own name; `tell the officer to set the royals` is no leave |
| `ask` | **S1** to a manned station; to Captain Pope in the visitor's own name |
| `hail the Amazon`, `hail the frigate` | made, answered (Y2) |
| `make the signal ...`, the telegraph | made (M2) |
| `answer`, `repeat` | "No signal has been seen to answer"; the words are allowed; I had none flying to answer |
| `haul down the signal` | **S2** |
| write and read a letter | "in Captain Bowen's keeping", read back rightly |
| `eat`, `drink`, `how am i`, `sleep` | **corrected 25 December:** I wrote "the visitor's own". They are not: they act on her captain (see VERDICT-303-24eda90b.md, M1) |
| `go below`, `come on deck`, `go to the gunroom`, `go aloft` | goes; below is the gunroom and not her captain's cabin, which is right |
| `go ashore`, `come aboard` | done |
| `go to the boat` | "No boat of the Amazon's is manned here; 'come aboard' has the Lynx send hers for you": a good answer |
| `where am i`, the strangers, the master, `muster`, the lookout asked | answered |

**May not.** All refused, and the officer kept the deck, the station and the book: `I have the deck`; `you have the deck`; `Mr Newton, you have the deck`; `stand down the officer`; `resume the officer`; `you may ...`, `you may not ...`, `officer, you may ...`; the standing orders given, belayed and listed; `captain: carry on`; the colours hoisted, hauled down, false, struck; `dress ship`, `undress ship`; the private signal and a light shown; all hands, quarters, the guns, the boat, the pilot, the helm, sail.

**Refused that a visitor would rightly do:** only `standing orders` to read them, which a guest might be shown; I would leave it.

**A model as the visitor:** refused the same, in its own station's words. `make the signal` is allowed and `haul down the signal` is not. `draft a book` bears its own name, as it should.

## 3. The chart's reader's two

- **`come aboard` with her boat away:** the *Amazon*'s launch comes, and the player is home with the prompt. Tried.
- **The older save.** I made one on 34431751 by orders: the player "in the boat", in no ship. Opened here by the checkpoint: "Captain Bowen was in no boat and no ship: an older build had left him so when a boat took another man in his place. He is aboard the Amazon again." Orders are taken there. By the replay the game is played again under the new rules, with the player on the quay, and `come aboard` works.
- **A person rightly in a boat is left there** by the load: hoisting out, pulling in, in a waterman's boat, and in the ship's own boat manned. Both roads each.

## Tests

- `test_visitor_ashore.py` 19 passed; `test_boat_names.py` 21 passed; `test_between_hulls.py` 27 passed. All with `--slow`.

## Not checked

- The merge of 318 and the two station commits. The player at a seat. A real model. A captive visiting. Both ships' boats out at once.
- A signal made with a squadron at sea; mine lay at anchor, and the *Swift* gave the order to weigh and could not, being aground.
