# Carried fault 147: a tack or a wear goes before a cast of the lead

By package 134's builder, 26 December 2026. Laid on the guard (carried faults 374 and 413 and the way-off rule, beb32bf4a), which has a first part of this fault in it: a captain calls off his own cast.

## In brief

- **The fault.** An order to tack or to wear waited behind a cast of the lead, in hand or still waiting for its two hands. With the land close ahead she ran on for as long.
- **The owner's word,** asked on 26 December whether an order to tack or to wear should go ahead of a cast of the lead, as the orders to anchor and to heave to do: "As proposed."
- **The mend.** The cast is taken off the hands and the turn begins at once. The log says so: "Belayed heaving the lead: the hands are wanted to tack."
- **It is one rule in one place** (`LETS_CASTS_BE`, in `freesail/evolutions/runner.py`), beside the anchor's (313) and the heave-to's (413).

## 1. What it does

- **Whoever gives the order:** the player, an officer, a captain by the rules, a passage, or a course for which she has to go about.
- **By each way that she is worn:** wear, wear short round, and box-haul. The house already counts the last two with the wear.
- **Either lead,** the hand lead and the deep-sea lead, in hand or waiting.
- **A cast ordered after the turn** is not dropped for it. It waits its turn as before, and is hove when she is about.
- **An order that is refused** drops nothing: she who cannot be tacked goes on with her cast.
- **A station that stands by for the sounding** is told and woken by the line that says why none will come, as for the anchor (`cast_let_be`, in `freesail/api/readings.py`).

## 2. What it does not do

- **The log and the lunar are not dropped.** The owner's word is of the lead. A tack given with the log in hand waits for it as it did, 40 seconds at the most in what was tried. The lunar holds nothing against a tack.
- **The bracing of the yards** still keeps a turn waiting. The question put to the owner says that this is a second matter and is not settled by it.

## 3. The cost

One who orders the lead and then a tack loses the cast, and has to order it again. A captain by the rules in soundings heaves the hand lead every glass: a cast lost so is not hove again till the next glass. @@LOST

## 4. What moves

@@MOVES

## 5. The tests (`tests/test_anchor_first.py`)

| Test | Before the mend |
|---|---|
| Tack, wear, wear short round and box-haul, each with either lead just ordered: she is put about in the next second, and one line says that the cast is gone (eight cases) | fails: the turn waits |
| The log in hand keeps its place, and the turn follows it (two cases) | passes: it keeps the mend to the lead |
| The lead ordered after the tack is hove when she is about | passes: the same |
| A tack that is refused drops no cast | passes: the same |
| An officer standing by for the sounding is woken when she is tacked or worn (two cases) | fails: no word comes till the lead is in |
| What a cast is let be for is known to whoever waits for it | cannot be asked |

**One test is turned round.** `test_fault_413_a_tack_or_a_wear_waits_for_the_cast_as_before` asked that the cast stay in hand and the turn wait, with the schooner under way and the lead just ordered. That was the rule until the owner answered. The first line of the table asks the contrary of the same scene, and the test is gone.

@@CHECKS
