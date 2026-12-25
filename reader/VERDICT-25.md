# Verdict 25: carried fault 395, a far ship out of her set (3a5f16c5)

One commit on 96c23cc1. Python 3.11.18, no model and no outside program. "Judgement" is a ship with a captain's intent of her own; "goal" is one with only the goal she was given.

## The result

**PASS for 3a5f16c5.** By every road named, a far ship let go is on the sea hours on, and bound where the report says. A save made after it holds her in the same place by checkpoint and by both replays. No must. One should, of one line.

## The roads (TRIED)

My own sea: a convoy under a far brig-sloop, a second under the player's ship, six leagues south of the Lizard, wind north-east 12 knots, all at far detail, bound for the Start. In each set one ship with a judgement and one with a goal, let go at ten minutes and sailed for four hours and more.

| Road | Base 96c23cc1, both sets | 3a5f16c5, after four hours |
|---|---|---|
| Detached by order | three of the four gone | all four on the sea, alone, bound for the Start |
| Dissolved by order | all four gone | the same |
| "The convoy to disperse": the player's own signal by his order, and the far commodore's hoist | all four gone | the same |
| Lost, the set with no port | all four gone | the same |
| Released, "under the orders of nobody" (one of each set) | both gone | both on the sea, alone, bound for the Start |
| Taken into a new set, one its commander | both gone | she leads for the Start, the other at her station |
| Joined to a set too far off to keep | the two with a judgement gone | lost to it, and bound for the Start by the set's port |
| Given the command, with a judgement | she is gone | she leads for the Start, the others on her |
| Given the command, with a goal | she is gone | the same |

- **Saved ten minutes after each,** and loaded by checkpoint, by transcript and by acts: every ship in the same place, state and plan, and the same again after an hour more (all three, each road).
- **Let go close to her port** (off Plymouth, near the player's ship; dissolved): all go in to Plymouth, the one with a judgement after a beat of some eight hours. The same three loads agree. On the base the four are gone within two minutes, detached.
- **Let go while hove to for weather,** her station kept under it: she takes up her own voyage. On the base three of the four so tried are gone.

## A ship awake (TRIED)

The set under the player's ship at full detail, by each road, one hour: detached, dissolved, lost, given the command by each, joined to another, released by order. Every hull's log, and every ship's place, state and plan, are the same as on 96c23cc1. The hoist to them was asked for, but none had left the set within the hour, so by signal I have it only as the release by order, which is the same code.

## The shipped days (TRIED)

`blockade`, `convoy` and `portugal`, 24 hours each on 3a5f16c5, the ship lying to her scenario alone, with no `.orders` file given. I marked each way the mend lays, and each ship that leaves a set. **It lays none, and no ship leaves a set, in any of the three.** So neither place the commit touches comes to act. I did not sail the same days on the base to hold log against log.

`convoy` and `portugal` have no set at all, at the start or at any hour. The report's "five begin with a set" is three: `blockade`, `convoy-six` and `squadron`.

## SHOULD: a ship with a goal alone keeps her old board (TRIED)

`_lay_her_own_way`, the branch for `body.goal` (`freesail/world/squadrons.py`). `brain._plan()` and `fill away` both lay a new voyage with `tack` put to nothing, so that she takes the board that points nearer. This branch leaves it. A ship on the other board to get to her station, let go by the signal with the Start to windward, stood on north by west: after four hours she was 70.2 miles from it, where she began at 69.5 and her fellows had made five miles. It is no more than a should: she goes about by herself in some seven hours, and is no worse off by the next day.

Least mend: `body.tack = 0.0` beside the plan laid there. Tried: she turns for the Start in the same minute.

## FOR LATER (the same on the trunk)

- A division detached under a far ship with no captain's judgement: she keeps a station leg on nobody and stands on away from the convoy, 83 miles off the Start after four hours from 67; the same on the base for the hour I compared.

## What I ran

The scenes above, each under a time limit. Tests, two workers: `test_company_left_asleep.py` whole, 12 passed; and with it `test_squadrons.py` and `test_prize_home.py`, 90 in all: 89 passed, none failed, and one slow one was still running when my forty minutes for them ran out.

## What I did not check

The whole suite; the builder's ten breakages; `convoy-six` and `squadron` for the day (the builder's); the shipped days with their orders files; the held station beyond the builder's own test (READ: she lies to by the rule in `Vessel.tick`); a trader with a whole company asleep beyond the builder's own test; a game with a real model.
