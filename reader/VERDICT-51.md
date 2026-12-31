# Verdict 51: night signals read by a light, 98e3c772, 31 December 2026

**PASS**, two shoulds. Played by orders beside 610bd3de, whose game code and data are be78f8265's own.

**Functions it touches** (for package 154): `Lookout._sails` in `freesail/world/lookout.py`, one branch added before the test for a sail; and
`_fit_for_a_signal` in `freesail/world/signals.py`. No other. The light itself is made where it was, in `Vessels.sightings` (`ships.py`).

## 1. Two ships in company

`night.py`, signals made and read each way, a lantern at each stern:

| By night | Trunk | Hash |
|---|---|---|
| half a mile (a sail) | read | read |
| a mile and a half (a light) | nothing | seen, and read a minute later |
| 2.8 miles (a light) | nothing | seen, and read |
| 3.3 miles | nothing | nothing |

By day, at a half, one and a half and three miles: the same lines on both.

- **The owner's case** (`consort.py`): the Harpy under our orders, her own captain in command, 1.8 miles off, our lantern lit. On the trunk our signal
  to tack does nothing. Here: "The sail makes a signal ...", "... the fleet is to tack together", she bends on her answer, and her captain gives
  the order to tack.
- **A stand-by for "a signal seen":** a scripted captain of hers slept on, on the trunk; here he is woken two minutes after our order. I tried no officer of our own ship.
- **By lights and guns:** the book's signal to tack is both. With no gun cast loose the lights alone are up, our log says no gun was fired, and she
  reads "four guns and two lights" all the same (as on the trunk within a mile). I tried no signal of guns alone, that being 534.

## 2. By day nothing changes

`encounter`, `squadron`, `convoy`, `channel-east` (at night), `gate-5b-passage`, `smack-falmouth`, `spithead`, 40 minutes each: every hull's log the
same, digest for digest (`day.py`).

## 3. What is told of a stranger

Nothing not earned, in what I tried. A French frigate's light at a mile and a half: "The sail makes a signal: one gun, a rocket, and a minute after two guns, a signal we cannot
read: not of our book." No name, no rig, no nation; her id goes out as a key, and `make her out` is refused. A private signal from a friend's light and from an enemy's are told in the same words,
and neither is recognised by it. (Our ship had no table of her own in that scene, so the answer due to a challenge was not tried.)

## 4. The blank gun

`load with blank cartridge` before the guns load themselves, then the signal: no line that no gun was fired, on the trunk "every gun of hers cast loose is
loaded". Guns loaded with round fire none, as before. COST: nothing. 7,505.1 lb of powder, 3,160 cartridges and forty blanks before the signal, and
the same after. That was the rule already for an empty gun. AN ENEMY does not take it for fire: nothing goes in the record of who fired on whom, and the Frenchman a mile and a half off
logs a signal he cannot read, and no shot. (Her captain was standing aside; I did not try one in command.)

## SHOULD 1: a light is called "the sail"

"The sail makes a signal", while `the strangers` answers "no sail in sight" at the same minute. Least mend, tried: in `_signals_of`, `if s.seen_as ==
"light": who = "the light"`; both files of the signals' tests pass with it. Where two consorts show lights, neither wording says which.

## SHOULD 2: no test holds that a light tells nothing of her

With the level given as 3 for 0, so that a mere light is named by her rig, all of `test_signal_guns.py` passes. Least mend: assert the words of the line in the new test's lantern case.
The other four plants are caught: a light not read; a blank not fit; shot fit; a light seen at nine miles.

## EDGES

- A ship that shows no lantern is not read beyond a mile even while her signal's own lights are up. The new test holds it so. It matters in play: the
  consort's rules captain shows none ("her lights: none"), so her answer is not seen by us at 1.8 miles; and with our own lantern out our signal is lost, and nothing tells the player so. The trunk's; worth a number.
- `signal.unfired` still says "every gun of hers cast loose is loaded", where it is now "loaded with shot", and does not say that a blank would serve.
- A gun that has loaded itself with round keeps it, so the blank must be ordered in the first minutes. The order's own reply says so.

- An older save (`old.py`; a trunk game by night in company, our signal made at 1.7 miles): by the checkpoint it opens the same and goes on by the new rule. By the replay
  it PARTS where the signal is now read, and says so with the ship and the ticks. No worse than the anchoring's in verdict 45, which was taken so. The hash's own save is the same by both roads.

## What ran, and what did not

`test_signal_guns.py` and `test_signals.py`, slow ones too: all passed. Ruff clean on the three files. NOT CHECKED: fog; the far-off consort asleep; the page and the view; the whole suite.
