a2ecafd43 PASS WITH FINDINGS (two MUSTs): my must is closed on the road I found it on, but when the ship visited has sailed and the player's own boat brings the player home, the prompt stays with the ship that left; and a visitor can still have a ship under way by a standing order, which is older.

The delta only, played on `claude/trial-3` at 9dc47e8a (tree ae3506c6). Mine is the play. Every order quoted for the player was typed at the page's road (`ui.server.Driver.submit`), but for the first boat, sent through the World as the builder's tests do. The model is a scripted stand-in giving orders at its station. Falmouth: the player's ship is the *Amazon*, Captain Bowen; the other is the *Lynx*, Captain Pope. No save of the owner's was opened. "Tried" is what I ran; "read" is not.

## In plain words

- From the quay the player is now the player. "Weigh" is refused, "come aboard" brings the boat, and saves keep it so.
- One road home is broken. If the ship you visited sails, "come aboard" rightly brings your own ship's boat. You step aboard your own ship, and the game goes on speaking to you as the captain of the other, now at sea. She takes your orders. I found no word that brings you back, and a save keeps it.
- The same road leaves a model with no voice at all.
- A visitor aboard is refused "weigh", and may write in that ship's book "every glass then weigh". Half an hour later she weighs.

## MUST

**M1 (this commit's road). Home by their own ship's boat, the player keeps the other ship's prompt.** Tried.

The *Lynx* visited, `go ashore`, and the *Lynx* sails.

| Typed | Reply |
|---|---|
| `come aboard` (on the quay) | "Order: come aboard." The *Amazon*'s launch goes in; "Captain Bowen came aboard from the boat", in the *Amazon*'s log |
| `where am i` | "aboard the Lynx, on the quarterdeck" |
| `set the royals` | taken; the *Lynx* sets them |
| `go below`, `come on deck` | Captain Pope goes and comes |
| `beat to quarters` | the *Lynx* beats to quarters |
| `come aboard` | "You are aboard already, on the quarterdeck" |
| `send the boat to the Amazon with the captain` | taken; Captain Pope goes down into the boat |

Captain Bowen stands on the *Amazon*'s deck throughout, and nothing typed reaches that ship. `follow` is refused at the page, as ruled. Saved there and opened, by the checkpoint and by the replay, it is the same.

*A model,* the *Lynx*'s lieutenant visiting the *Amazon*, the *Amazon* gone. `come aboard` brings the *Lynx*'s boat, and Mr Newton is on her deck. The station is still "of the lynx, aboard the amazon". `where am i`: "the ship is not in a world". `come aboard` and `go ashore`: "Nobody is named at the ... station". The *Lynx* has no officer's station held.

- **New here:** on 67f16a90 the player could not get this far, since `come aboard` was refused.
- **Cause (read):** the shore's boat puts a person of her own company aboard by `Dealings._aboard_again`, which for one at home sets `aboard` and the place and goes no further. Only `movement.put_aboard` moves the prompt and the station.
- **Least mend:** in `_aboard_again`, a person of this ship whose prompt or station is in another goes by `put_aboard`, as a visitor does.
- **The test:** `test_the_ship_he_visited_gone_his_own_ships_boat_brings_him_off` asks where the body is and stops. Ask it `where am i` and `set the royals` as well, and the same of the model.

**M2 (older; your point 5). A visitor gives the ship orders through her book.** Tried, no switch and no world order.
- Aboard the *Lynx* as a visitor: `set the royals` is refused ("a visitor aboard another ship gives no order of her deck"). `standing order "x": every glass then set the royals` answers "entered in the book", and at the next half-hour "By standing order 'x': setting the royals".
- `standing order "w": every glass then weigh`: "All hands up anchor!", and the *Lynx* goes to sea. She lists it as given by "the captain".
- `belay the standing order "x"` is taken too. I belayed my own; I read nothing that would spare hers.
- From the quay, the same: the order is entered in the *Lynx*'s book.
- It is the same on 2867348f, so not of this commit. By your ruling it is another ship's captain's voice in normal play.
- **Cause (read):** a standing order is read before the vocabulary's orders, so the place's check never sees it. A captive has a refusal of their own there (`captive_at_prompt`). Least mend: a visitor has one too, and so has a visitor ashore.

## SHOULD

**S1. From the quay some orders still reach the ship visited.** Tried. `heave the log`: "Order: heave the log", and "Hands to the log" aboard the *Lynx*. `make her out`: her glass goes aloft. Aboard her as a visitor both are refused, so the quay is freer than the deck. `buy provisions` from the quay is stopped only by the *Lynx*'s empty purse. A captain ashore from their own ship may do the first as well; that is older. Least mend: the visitor's check asked of a visitor ashore too.

**S2. The waterman.** Tried.
- The fare for the player comes from the *Lynx*'s purse. With £10 in the *Amazon*'s and nothing in the *Lynx*'s: "the purse holds nothing, not £0 1s". With £5 in the *Lynx*'s, she pays.
- With the *Lynx* gone and the *Amazon* at anchor there: "She lies at no port: there is no waterman to hire". `come aboard` looks for the player's own ship now; the waterman should do the same.
- Aboard as a visitor, `hire a waterman` is refused as an order of the deck, though `go ashore` is the visitor's own.

**S3. In whose boat.** Tried. `where am i`, in the *Lynx*'s launch: "in the Amazon's boat". In a waterman's boat: the same. A model in the *Amazon*'s launch: "in the Lynx's boat". The words take the ship the person is of. This commit is what lets a visitor read them.

**S4. "Say" from the quay.** Tried. `say good day, sir` answers "The captain, on the quarterdeck: good day, sir", in the *Lynx*'s log. Aboard her as a visitor it is rightly "Captain Bowen, a visitor of the Amazon", and from the quay by one's own ship "The captain, ashore at Falmouth, on the quay".

**S5 (older, told before). A visiting captain with a model still cannot go ashore:** "You have the deck as the captain, of the lynx, aboard the amazon". It is booked; so a model captain meets none of the rest.

## MAY

**Y1.** When neither ship lies at the port, `come aboard` says "A letter, or a passage in another, is the way", and `write a letter to the Amazon: come for me` leaves the letter in the captain's own keeping. Honest, and a dead end until a ship comes back.

**Y2.** `places`, from the quay, still lists the quarterdeck, the cabin and the hold.

## 1. The steps, for the player

Tried. Every reply not given above made sense.

| Step | Prompt | Orders of the deck |
|---|---|---|
| on the quay, the *Lynx* at anchor | Bowen's, "ashore at Falmouth, on the quay" | refused: `set the royals`, `weigh`, `beat to quarters`, the boats, a hail, a signal, `send for` |
| `go to the counting house`, `the prices` | Bowen goes; the prices are told | |
| `come aboard`, the *Lynx* there | fetched to the *Lynx*, "a visitor, of the Amazon" | refused |
| `come aboard` again | home; the prompt is the *Amazon*'s | taken by the *Amazon* |
| her boat away when asked | "The launch is away; wait for her at the quay"; taken when she is back | refused |
| the *Lynx* gone, the *Amazon* there | fetched home | **M1** |
| the *Amazon* gone, the *Lynx* there | fetched to the *Lynx* | refused |
| both gone | told so (Y1) | refused |
| by a waterman, the *Lynx* there and in funds | back aboard the *Lynx*, a visitor | refused |

## 2. The steps, for a model

Tried, a visiting lieutenant. In the boat: "You are in the boat; the boat brings you aboard". On the quay: "ashore at Falmouth, on the quay"; `set the royals` refused as a visitor's; `come aboard` taken. Home by the host's launch: the officer of the watch's own station again, and `set the royals` taken. So there is always a word that brings it off, and after M1's road there is no word for anything.

## 3. The first boat, at the page

Tried. The refusal is right. `send the boat to the Lynx with the captain`, her name not had: "Nothing in sight answers to 'lynx'; the strangers: a frigate on the starboard quarter, bearing NW by N, distant two cables...". The reply gives the words to use, and these are taken:

- `send the boat to the frigate with the captain`
- `... to the frigate on the starboard quarter ...`, `... abeam to larboard ...`, `... bearing NNW ...`: with two frigates by, each went to the right one
- `hail the frigate`, then `send the boat to the Lynx with the captain`: she answers with her name, and the name is taken

Two that miss: `the nearest frigate` and `the other frigate` are answered "The captain goes ashore by his own word, 'go ashore'...", which is no answer to what was asked (older; a may). With two frigates in sight, `the frigate` goes to the nearer without saying which.

## 4. Saves

Tried, each by the checkpoint and by the replay: in the launch going in, on the quay, in the launch coming off. In a waterman's boat, by the checkpoint. Every one opens with the same persons in the same places and the same prompt, refuses `weigh`, and carries the passage on to its end.

## 5. Other roads to another captain's voice

M1, M2 and S1. `follow` at the page is refused in plain words. `tell`, `ask` and `send for` from the quay are refused as out of hail.

## Tests

- `test_visitor_ashore.py` and `test_boat_names.py` with `--slow`: 32 passed.

## Not checked

- The code's side, and saves made by older builds.
- The player at a seat rather than at the prompt; a captive; a real model.
- A sleeping host; three ships at one port with the player's own among them and gone.
- Every order of the grammar from the quay: I typed some forty.
