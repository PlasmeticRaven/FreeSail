# Verdict 80: package 148's delta above `bb0cf2697`, `f09c2142d`

**PASS.** No must. All three hold by my own play, and the rewritten test passes by name.

Read on Python 3.11, with the probes of Verdict 78 run again on this tree. Every door's program was a stand-in script of mine; no command-line agent program was started and no model was called.

## The opening's list (OBSERVED)

Every scenario file, started through the harbour and read at tick 0, after 1 s and after 10 minutes.

- At tick 0 `tender.yaml` lists the Raven, and no other scenario lists anybody. `the-channel-observed.yaml`, which named eight that were only "a sail", names none.
- The Raven is still listed at 1 s and at 10 minutes, without a gap. After the opening the only other name in any scenario is the player's own prize, the Deux Frères of `prize-home.yaml`.

## A name hailed (OBSERVED)

- The Two Brothers, hailed, gives her true name: not listed. The Renard, hailed, calls herself the Active: not listed. The list now gives the same answer for both, so it tells no liar.
- The private signal answered right still lists: the Medusa and the Nimble in `squadron.yaml`, by 960 s. The Sparrow, not yet known, is not listed.
- **Nothing is listed that the deck has not for certain**, in any of these.

## The program that is not there (OBSERVED)

All four kinds of door, from a harbour that ignores Ctrl-C and from one that does not: the start is refused with the same error and words in both. The stop's rows are those of Verdict 78: a door that hears it says its last line and ends at once, one that never hears is ended after its wait.

## The rewritten test

`test_the_harbours_list_of_captains_names_only_ships_the_deck_knows_by_name`: **PASS.** It still holds that the tender is listed at the opening and while the game runs, and that the privateer is not. In place of the assertion on the opening's old rule by nation, which is gone, it holds the hail (true and false) and the private signal.

## What ran

`tests/test_harbour.py`, slow in, four workers: **88 passed**, the browser's among them.

## Shoulds and edges

- The opening's rule reads the scenario's order by its exact words (`ship "<name>": under the orders of the ship`). Any other way of writing that order would leave the tender off the page until the clock runs; she can still be seated by hand. Only `tender.yaml` has such an order today.

## Not checked

The whole suite, Linux CI, Windows.
