# Verdict 26: the hands that come are written, and wake nobody (96c0f7c6)

One commit on 34d10dcb (f6d6fd3d and its report). Python 3.11.18, stand-in models only.

## The result

**PASS for 96c0f7c6.** No must. Two shoulds, both small, neither in the way of the stage's whole run.

## What was asked (TRIED, but where it says READ)

| | |
|---|---|
| (a) The line written, nobody woken | An officer standing by for a glass, eight bells, ten minutes, a sail sighted: the line comes once, at the second the work is begun; the same stand-by stands, no turn is taken; the line is in the next turn's log. The ten minutes end at their own time |
| (b) No hands at the order's turn | Told and woken in the same second, by all four stand-bys |
| (c) The relief | Another model seated after the officer stands down, or the same model seated again, is told nothing and woken by nothing; the orders of a second seating are told to it |
| (d) A save while the order waits, and one after the lines | By checkpoint, transcript and acts: the same log with its data, and the same lines and wakes to 1500 seconds on |
| (d) A save of d046defb | Below |
| (e) The guide's sentence | True, but for one lost clause: the second should |
| (f) `test_trials_144.py --slow` | `casualty-leak` and `casualty-spar`, each with the rules and with the stand-in: 4 passed, in six and a half minutes. The pins and the stand-in's file are untouched by the commit (READ) |

**A save of d046defb.** Saved *before* a waking for hands: by its checkpoint and by a replay the lines are written and only the waking for want of hands comes. Saved *after* three such wakings and loaded without its checkpoint: **it does not part.** The loader takes another build's save by its orders with "its stations as they played", so the old wakings stand in the log where they were, and it says so truly. Only the transcript road, which the loader does not take for another build's save, leaves them out. So what the builder told you of a parting is not what a player meets; what happens is better.

## SHOULD

**1. Woken by a want that is past** (TRIED; `Harness._hands_in`, `freesail/agents/harness.py`). While a model's call is on its way, the turn of its order comes without hands, and seventeen seconds later the hands come. Its `stand_by` then ends at once with "There are not the hands for your order: Not hands enough on deck to brace the square sail yard ... (while your call was on its way)", when they are at it. The parent took the latest line and said rightly that the order was in hand. The commit now passes over that later line. It is a needless turn with an untrue head, at a door with a slow model only; the lines themselves are in its log in their order.

Least mend: going back through the lines, a `waiting` line is passed over where a `manned` line of the same `evolution` and `subject`, told to the same station, came after it. Tried in a copy: that stand-by stands, and the waking of (b) is as it was.

**2. The guide** (READ; `docs/agents/Harness.md`, "The hands for it"). "that ends the stand-by of whoever gave it" is not so of an officer asleep below, whom the code leaves asleep. The parent's sentence ended "a sleeper it leaves asleep", and the clause went out with the rest. Least mend: put it back after "whoever gave it".

## What I ran

The scenes above, each under a time limit; the trials as in (f), two workers.

## What I did not check

The whole suite, the other situations of truth 7-923, and the rest of `tests/test_officer.py` (the builder's); a sleeper in play; any real model.
