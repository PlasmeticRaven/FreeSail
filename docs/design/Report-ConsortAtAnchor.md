# A ship said to lie at anchor lies there

The ships session, 26 December 2026. Standard cases 2, 3, 4 and 6, item 8 of the first playing (nudges
785 to 787). On 0335b5bf.

**What was played.** In `tender` the Raven, whose errand is to lie in Brixham road in our company, was
333 m from us at the start, 1,159 m in half an hour, 2,858 m in an hour and 6,119 m in two. She had never
an anchor down: every ship with a free intent was made lying to.

**What is said now.** `lies: at anchor` of a scenario's ship, and `at anchor` as a clause of the
director's `ship:` order. It is said and never guessed: a ship of whom it is not said is made as she was.
Refused in words: any other way of lying; with an `intent:`, for her captain would weigh and sail by it;
and in more than thirty fathoms by the chart, the director's own figure for an anchor ordered. `tender`
says it of the Raven.

**Four places had to be smoothed for it, found by playing her the whole two hours:**

- a captain at anchor weighs after an hour of daylight (`FarCaptain._work`). One with a free intent has
  nowhere to weigh for: he lies there till he is told, by a signal, an order or her captain's station;
- the same captain at full detail got under way on the tide and put her ashore (`Captain._in_port`): the
  same rule;
- **any far ship riding at an anchor came to full detail with her sails set and no anchor down**, and
  sailed out of the road. The state that lays a ship at her anchor (`command.laid_at_her_anchor`) was
  there, for a ship the player takes up; `crews.promote` asks it now for every ship, and the second road
  is gone (`command.woken_at_her_anchor` laid her again, and she had the stream's way on her:
  `tests/test_laid_afloat.py`, on the first of these commits);
- entering the state `at anchor`, a ship put her anchor by as the plan to go on with, and weighed to her
  anchor again (`resolve_state`). What was put by as she anchored is kept.

**Whether she rides at an anchor is said by the body that sails her, both ways** (the officer's reader's
must on d5307c25: a brig met at anchor, left, weighed asleep, and met again under nine sails with her best
bower on the ground):

- waking, a ship whose far body rides at no anchor has none down (`command.weighed_as_she_slept`);
- going to sleep, one that weighed since she was met is not at her anchor still: her far plan kept it, and
  she stood where she was and was laid at an anchor when met again (`crews.demote`);
- weighing asleep with nothing put by, she had a plan of none, which is a voyage over, and a ship out of the
  world: her plan is laid afresh (`signals.py`; the director's hand in `crews.py` did it already).
- **An edge, left:** put to sleep in the minutes her anchor is being catted, and anchored asleep, her hands
  finish the catting as she wakes, and she is under way.

**Played now,** far off and at full detail: two hours in the road and she has not moved a hundred metres;
our boat takes Mr Pearce to her and fetches him home; at `make the signal to weigh` she weighs, and is in
the world still. `tests/test_consort_at_anchor.py`, eight.

**Meant, and met by the play reader:** a merchant said to lie at anchor with no intent did not weigh in three
hours of daylight, where on the trunk she sailed about with no anchor down. One with nowhere to go stays till
she is told.

**Pinned days:** none moves. No figure of any test that was there before is changed by this, nor by the two
hashes above it (the first five minutes; told whoever has the deck).

**One set of decisions for the two captains,** asked by the lead: 20 methods are written twice, 348 lines in
`Captain` and 351 in `FarCaptain`. The eight or nine that only look and judge could be one in a small hash
each; `_work`, `_plan` and `_in_port` are a package. Standard cases 9, 10, 11 and 15 would show it.

**One road still by itself** (the officer's reader): `crews.station_world`, by which `--ship` at a door and a
seat in another ship make a ship at full detail that has no World yet, does not come to `crews.promote`, and
she has no anchor down. The same on the trunk; its mend is one line, tried by the reader.

**Beside it, not built:** `hail the Raven: come to an anchor` brings back her name and port and does
nothing (package 151's: a captain who can be asked). In `tender` as shipped, `keep station on the Amazon`
is refused for a seated captain by the scenario's own cap: two words, once 443 is on the trunk.
