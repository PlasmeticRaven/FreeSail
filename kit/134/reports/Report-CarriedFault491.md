# Carried fault 491: `send the prize to Falmouth`

Package 134, 26 December. Standard case 12 (a prize brought home), bin 1. A hash of its own, above 492. The order is in `freesail/orders/prize.py`; it parts her by the road that 221 made (`squadrons.py`).

## 1. The fault

There was no plain way to send a prize in. Player B tried `send the prize to Falmouth`, `send the prize into Falmouth`, `tell Mr Ward to go in and anchor` and `say to Mr Ward: go to Falmouth`, and all four were refused. The prize was let go only by rule: two leagues off her port, with the land close, or with her captor at an anchor. A captor who had other business had to sail her home himself, and two prizes of player B's never came in.

## 2. The order

| What is said | What it does |
|---|---|
| `send the prize to Falmouth`, `send her into Falmouth` | she parts company and is bound for that port |
| `send the prize in`, `send her in` | the same, for the port she is for already |
| `send the Deux Frères to Plymouth` | by her name, or by the key of her sail at the page |

She answers at once, "The Deux Frères is ordered into Falmouth: she parts company, to make her own way", and her prize master sails her in by his own passage, near or far, to the outer road, where the court sits on her.

**It is refused in words, and nothing is changed,** where we have no prize; the ship named is none of ours; the port is not known, or is not open to our nation; she is in already, or parted already for that port; or she cannot be made out from the deck, for the order goes by hail or by signal.

**One road where there were two:** the set's own rule for letting a prize go and this order now part her by one function, `Squadron.let_go_in`. Nothing of the rule's behaviour changes. A prize with a model at her captain's station is told of the order, as she is told of the rule.

## 3. Case 12, played to its end

`prize-home` as shipped, the order given at 10:04, 29 miles off:

@@COURT

## 4. The tests

- `tests/test_prize_home.py`: the prize sent in by each form of the order; sent to another port she is bound there; each refusal, and that it changes nothing; no order got to a prize that is not seen; a model at her captain's station is told; and, slow, `prize-home` as shipped: sent in at once, she comes to her road alone and the court is named.
- `tests/test_sail_keys_orders.py` and `tests/test_visitor_ashore.py`: the order's row in the two tables that every order with a ship in it must stand in.
- The primer's chapter 27 has a paragraph and the two forms.

**What was run:** @@RUN

## 5. What moves

No shipped day gives the order, so none moves by it. `tests/test_prizes.py` and the rest of `tests/test_prize_home.py` hold the rule's own road, unchanged.
