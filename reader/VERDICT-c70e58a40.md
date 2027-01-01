# Player A, reading: c70e58a40, which sail is meant (565, the successor of 05b55c77b), on the delta

**PASS. No must.** 1 January 2027, `c70e58a4013815b5f5e689fd359c3a8daa87e48e`. My must, the play reader's and the neutral are closed, and what worked still works.

## The musts, played

- **The question is answerable in its own words.** `fa`: the Gloire's line lays the guns on her at once. `fd`, where the two lie alike in quarter, point, distance and colours, the question asks only
  for "the nearer or the farther", which works; her line said again gets "say 'the nearer British frigate' or 'the farther British frigate'", which work.
- **No friend taken unasked**, in the whole count and in every scene below.
- **The enemy engaged, unless another is much nearer** (`last565.py far`): the mark at nine cables and another at three: asked, by the guns, by `lay her aboard: the frigate` and by plain `lay her aboard`;
  answered as the nearer, or by `engage her`, the near one. The far one at two miles or more was not first engaged close and drawn off: that is the builder's test, read only.
- **The guns on a neutral** (`last565.py dane`): with the enemy come up, "the frigate" is asked about; `the French frigate` takes her; after that nothing is asked.

The same seven fights, eight ways of saying her:

| | 9c4fd5e7e | 05b55c77b | c70e58a40 |
|---|---|---|---|
| asked | 84 | 165 | **27** |
| of those, with the guns on the enemy | 60 | 1 | 1 |
| on a friend | 1 | 0 | **0** |
| answered with her line and still not taken | 5 of 79 | 79 of 86 | 5 of 22, all in `fd` at the one moment the two read alike |
| fights in which the guns were never laid on her | 8 of 40 | 23 of 40 | 8 of 40 |

Those eight are by "her", "the enemy" and "the French frigate" while she flies British colours. Three enemy frigates and a consort: ten askings in eight fights of forty minutes, every answer taken.

## What worked before

- **One enemy in sight, forty minutes** (`last565.py one`): chase, engage, lay aboard, her line, "the enemy": nothing is asked, and mark and helm are the trunk's at every order.
- An answer four minutes late, by the line as it was told, still names her; seven minutes late it is asked afresh.

## Tests

`test_sail_by_name.py` and the three files of the keys' orders, `--slow`: 190 run and none failed when this was written; GitHub's three Linux shards are green on the hash (the lead).

## Small

- "The farther frigate", where the far one is made out only as "a ship", takes the one near: the Dane at two cables with the Frenchman at two miles; the reply names her. As on 05b55c77b. A consort or a British ship is not taken so.

Not played: the page, a seated station, a real model.
