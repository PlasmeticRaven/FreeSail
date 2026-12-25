24eda90bf (the join) PASS WITH FINDINGS (one MUST, older than the join; one more for your ruling): both my musts on the sixth are closed and I found no way round the one place; but a visitor's `sleep` puts her captain to bed, and her own captain on the quay can still send the ship to sea through the order book.

Read and played on `claude/trial-9` at 9acc5a0e (tree 69041d6d), beside the trunk, be8fab3c. **Python 3.11.18**, Linux. Orders were typed at the page's road (`ui.server.Driver.submit`). The scene: Falmouth; the player is Captain Bowen of the *Amazon*, a visitor in the *Lynx*, Captain Pope; a stand-in model at her officer's station. No save of the owner's was opened. My scripts are in `reader/scripts/`. "Tried" is what I ran; "read" is not.

## In plain words

- The one place holds. I typed some ninety lines as a visitor, aboard and again from the quay. None worked her deck, her book or her stores.
- What it lets through as the visitor's own is not always the visitor's own. "Sleep" is meant for one body and lands on another.
- A signal made to one ship moves that ship and no other.

## MUST

**M1 (older; the same on the trunk). A visitor's needs are her captain's.** Tried.

| Typed by Captain Bowen | Reply | Who |
|---|---|---|
| `sleep`, aboard the *Lynx* | "You turn in below, in the cabin." | Captain **Pope** goes to the cabin and sleeps; Bowen is on the quarterdeck, and `where am i` says so |
| `eat`, `drink` | "you eat on the quarterdeck" | Pope's meal; Bowen's needs are never touched |
| `eat`, from the quay | "you eat on the **quarterdeck**" | Pope |
| `sleep`, from the quay | "You turn in below, in the cabin." | Pope, in his ship |
| `eat`, with a model at her captain's station | "At the prompt you are the owner, not the captain..." | nobody; the visitor can neither eat nor sleep |

- The next order typed brings Captain Pope back to the quarterdeck.
- From the quay by one's own ship it is right: "You eat ashore".
- **Cause (read):** `NeedsKeeper.person_of("captain")` takes the prompt's person from `stationed()`, which gives the followed ship's captain. It does not ask `person_of_actor`, as the rest does.
- **Least mend:** ask it. It is the sleep mend's own file.
- **My error:** in my verdict on d0ee5acf I called these "the visitor's own". I had read the replies and not looked whose body moved. That line is corrected there.

## FOR YOUR RULING

**R1. Her own captain on the quay sends her to sea by the book.** Tried. `weigh`: "You are ashore at Falmouth, on the quay; come aboard to work the ground tackle." `standing order "w": every glass then weigh`: "entered in the book". At the half-hour the *Amazon* weighs and is gone. Then:
- `come aboard`: "The ship does not lie at Falmouth; no boat of hers can take you off."
- `hire a waterman`: "She lies at no port: there is no waterman to hire."
- `standing order "x": every glass then come to an anchor` is taken too, by a ship out of sight.

The same by `draft` and `post the book`. You ruled that a captain gives no order of her deck from the quay, and this is one, by the door that was shut to a visitor. The captain asked for it, so I leave the grade to you. If the book is to stay open from the quay, for a captain who writes and sends it off, the least is to refuse it once she is out of the port.

## SHOULD

**S1. The waterman is paid by the wrong ship** (on your list for later). Tried, since you asked whether a visitor on the quay still spends her purse. **By this one door, yes:** £100 to £99 19s in the *Lynx*'s purse, the *Amazon*'s £10 untouched. With the *Lynx*'s purse empty the visitor is refused, though the *Amazon*'s is not. Coal, stores, hands, a pilot, a chart, a cable: all refused, and the purse did not move.

**S2. `make her out` from the quay by her own captain** still sends a glass aloft, and `ask the lookout` is answered, though `heave the log` and the officer are out of hail. The visitor is refused both.

**S3. A ship answers a signal that is not to her.** Tried. The *Swift*, under the *Lynx*'s orders, reads the visitor's "weigh" made to the *Amazon* alone, and hoists the answering pendant to it. She does not weigh. By the builder's own reason for refusing a visitor `answer the signal`, the pendant "tells the fleet that she has read an order and will obey it".

## MAY

**Y1.** "Ask Captain Pope for it ('tell the captain ...')" is the right thing to say, and with the game's own captain nothing comes of asking. Captain Pope is told and does not answer.

**Y2.** The telegraph's reply does not say it is to the *Amazon* alone, where the numerary's does. It is: the *Amazon* reads it as "to us".

**Y3.** A player commodore who makes "the ships astern to make more sail" makes it to all, and all four make sail. The rules' commodore makes it to the straggler. I did not look for words that would let a player do the same.

## 1. My two musts on the sixth

**Closed,** tried.
- **The book:** `draft a book`, `draft the book`, `write a book`, `draft a note`, `post the book`, `post the sheet`: all refused, aboard and from the quay. Nothing in her book; she lay at anchor an hour after.
- **The signal:** the *Swift* under the *Lynx*'s orders. The visitor's `make the signal to weigh`: "to the Amazon alone by her pennants". The *Swift* does not weigh; the *Amazon* reads "to us". Then the *Lynx*'s own general signal, and the *Swift* weighs.

## 2. Is it one place

By play, yes.

- **Typed:** orders bare, polite, addressed ("captain, weigh", "officer: weigh"), joined to a permitted one ("go below; weigh", "hail the Amazon and weigh"), timed ("every glass then weigh"), and `captain: carry on` five ways. The joined ones are taken as the words of a hail or a remark, and nothing is done.
- **`take command`** of her is let through the one place and refused after it: "The Lynx is the King's; she is given by an order, not taken". So is `transfer`: "The Lynx is not yours to man".
- **A file of orders** by the page's button goes by the same road (read), and counts what was taken.
- **Seated:** the player at the *Amazon*'s officer's station, put aboard the *Lynx*: `weigh`, the standing order, the books, stores and allowance all refused; the signal goes to the *Amazon*; `eat` is the visitor's own there.
- **Orders before stepping off:** a standing order given in the *Amazon*, or in her boat on the way, stays the *Amazon*'s and fires there. None went to the *Lynx*.
- **Her purse:** S1 alone.

## 3. What is the visitor's

All these still serve: look and ask (the strangers, the reckoning, the master, the muster, the purse, the books); `say`, `tell` and now `ask` in the visitor's own name; hail; signal and haul down one's own; write and read letters; the gunroom, the tops, the deck; ashore, the places, the market, the tavern; `come aboard`, `hire a waterman`. **Not:** eat, drink, sleep (M1).

Nothing else is refused that a visitor would rightly do. The refusal is true, short enough, and names the right captain, Pope.

## 4. Her own captain from the quay

- **Refused:** the deck, sail, anchor, lead, log, allowance, quarters, signals, colours, the officer (out of hail).
- **Taken:** the market, hands entered, letters, readings, the book (R1).
- **To get home:** `come aboard`; with the boat stove, `hire a waterman`, and home in 40 minutes. With the boat stove **and** an empty purse there is nothing, not even word to a ship lying by: a letter can be written and cannot be sent. That took my own hand on the boat and the purse to make.
- **Left with no way home:** then, and after R1.

## 5. A signal made to one

- **To one:** as above; and the builder's test, that the straggler alone makes sail, passes.
- **General:** in the convoy of four, "the convoy to make sail" and "the convoy to anchor" obeyed by all four, by play.

## Tests

- `test_visitor_ashore.py`, `test_boat_names.py`, `test_between_hulls.py`, `test_squadrons.py`, with `--slow`: 103 passed.
- Known truths by the words convoy, squadron, signal, and 7-159 and 7-260, with `--slow`: 20 passed, 1 failed. **The failure is my machine:** 7-159 is a test of pace, and wants 500 ticks a second. Alone, three times each: the trunk 393, 434, 449; the stage 474, 356, 416. It fails on both, and I see no slowing.

## Not checked

- The seats and the acts. A real model. A squadron at sea. A sleeping host. Older saves with this tip.
- Every verb of the vocabulary: I typed what I could think of, not the table.
