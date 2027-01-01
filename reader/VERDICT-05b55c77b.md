# Player A, reading: 05b55c77b, which sail is meant (carried fault 565, the successor of 9c4fd5e7e)

VERDICT: **NOT YET. One must.** Both of my musts on 9c4fd5e7e are mended, and the guns went to no friend in 329 orders.

Played on `05b55c77b30926d3fddb9279d7fdf9f5edc16a5b` beside the trunk `24bb47386`, 1 January 2027. At the console and by `fight.py`, the same seven
scenes, eight ways of saying her and forty minutes as before. The stations were a stand-in's; no model was started.

## MUST. Under false colours beside a British ship, the question cannot be answered in the words it asks for

`fa` (`round565.py`): our consort the Medusa ahead, the French Gloire coming down; of herself she shifts to British colours. Six minutes in:

| the captain says: engage ... to starboard | the answer |
|---|---|
| the frigate | two sail: "say which, by her colours, her bearing or her distance, or as the nearer or the farther" |
| the frigate on the starboard bow, bearing SW, distant a mile (the Gloire's line that moment, and hers alone) | the same question |
| the farther frigate | "Only a friend answers ...: say 'the British frigate' if you mean her" |
| the British frigate | the same question |
| the French frigate; the enemy; her | nothing in sight; no enemy |
| the farther British frigate (no message offers it) | the guns are laid on her |

The same with a British stranger for the consort (`fd`, `ff`; `fe` in the count), and for `lay her aboard: <her line>` (`ff`). Her name takes her, where he knows
it. By key a sail has the words that work among her own (`key565.py`, read, not ordered), so it is the captain who types that is stopped.

**Worse than the trunk:** in `ff` the trunk lays the guns on the Gloire by this line, and in `fd` by "the frigate". **Worse than 9c4fd5e7e:** see the count.
**Read:** in `Lookout.meant`, a sail alone answering who shows colours not at war with us brings in every other of her kind, even when the words are her whole line now.

## The count again

| | 9c4fd5e7e | 05b55c77b |
|---|---|---|
| orders for the guns and the boarders | 330 | 329 |
| asked | 84 | 165 |
| asked with the guns already on the enemy | 60 | 1 |
| guns or boarders on a friend | 1 | **0** |
| answered with her line of that moment, and still not taken | 5 of 79 | **79 of 86** |
| fights in which the guns were never laid on her | 8 of 40 | **23 of 40** |

- **The repeated asking is gone.** The one left is right: the enemy's old line, which another ship now fits as well.
- **Every second word that failed is the must:** `fa` 15 of 15, `fd` 49 of 49, `fe` 15 of 15. In `fb` and `ff`, 7 of 7 were taken.
- **An hour against three French frigates with a consort by** (`g-h3`): asked once by "the frigate", twice by her quarter, never by "the enemy". A captain
  would bear that. With `the frigate` the guns stay on the one engaged while another comes closer, and every reply says which she is.

## What was asked, by play (`g565.py`)

- **Must 1, mended** (`ff1`, `both565.py`): the plain `lay her aboard`, and `lay the enemy aboard`, go to the ship the guns are on, under British colours too; with
  none engaged and no enemy made out, refused in true words.
- **Must 2, mended** (`hole.py`): the enemy's old line is asked about in all four cases, by the guns and by the boarders. `fc1`: no brig of our own convoy is taken.
- **A neutral alone** is taken, and the reply has "under Danish colours" before a gun is fired. When he fires: "Fired into a frigate, a Danish vessel by
  her colours, no enemy of ours: every port and ship that hears of it will hold us pirates". `her` and `the enemy` do not take her.
- **A neutral and an enemy alike**, three distances: asked; "the nearer" that is the Dane is refused and "the Danish frigate" offered, which works.
- **One of ours alone:** never taken. Our consort only by `our consort the Medusa`; a British stranger by `the British frigate` or her name, as the message says.
- **A struck ship:** neither taken nor asked about, and alone she is said to have struck. Once she is our prize she is asked about, as "our own prize".
- **No colours** (her captain hauls them down): asked about beside an enemy, by the boarders too; alone she is taken, "her colours not made out".

## Shoulds and edges

- SHOULD: the guns once on a neutral, "the frigate" stays the neutral when an enemy comes up nearly as near, and `lay her aboard: the frigate` steers for the
  Dane six cables astern with the Frenchman at seven on the bow. The reply does say "under Danish colours". It is the ruling's own edge: the ship engaged,
  but no enemy.
- EDGE: "the nearer frigate" that shows no colours is taken with an enemy by; a neutral in her place is not.
- EDGE: the chase's refusal quotes the order's "to": "Only a friend answers to 'to the frigate'".

## Plants and tests

- **Plants** (`plant565b.py`, one broken at a time, against `tests/test_sail_by_name.py`): ten of ten RED: the ship engaged asked about; one of ours
  alone taken; a neutral given as the nearer; the line of a minute ago forgotten; no colours counted an enemy; ours chased; the struck counted; "her" without
  the mark; the boarders given by words again; the reply that names none.
- No test holds the must.
- **Tests** (`--slow`): `tests/test_sail_by_name.py`, 55 passed. The files of the keys, the lookout, hails, fights and the
  known truths were begun and stopped by me after 73 of some 1,700, none failed: a run of many hours here, for a hash that has its must. Left out: `test_nothing_served_holds_a_vessels_id...`, stopped unfinished
  after twenty minutes on the hash; on the trunk it does not end in seven minutes either.

## Not played

A real model; the page; the order by key with a friend under the same colours; grappling with a friend by; the trunk's count was not run again (the one of 31 December stands: 39 on a friend in 246).
