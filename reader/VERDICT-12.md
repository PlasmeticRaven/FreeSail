PASS WITH FINDINGS: 5398beb7, the line that the lugger is not fought (truth 7-200). No must, no should, one may.

Four lines added to one test, read by `git show 5398beb7` and tried at that commit; Linux, Python 3.13. My should of the eleventh is met. **TRIED** or **READ** is said of each.

## The plants. TRIED, the whole walk each time

| Planted | Before the line | Now |
|---|---|---|
| nothing | passes | passes |
| the tender engages her, seven rounds, none hitting | **passed** | **fails, at the new line** |
| the same, with the new line taken out | | passes: so it is the line that catches it |
| *new:* the tender fights and hits her, and she does not strike | not tried | **fails, at the new line** |
| the tender fights her and she strikes | failed: the tender is not home in 18 hours | fails, at the same place as before |
| a rig made out at one mile and not four | failed, at the making out | fails, at the same place |

So all three of mine are caught. The first is caught by the new line. The other two fail sooner, at an earlier line, and never come to it.

## Is anything given up or loosened?

No. READ: four lines are added, and none is taken out or changed. Truth 7-200 still asks all it asked at my eleventh reading.

## Can an honest walk fail it?

**Not as the test sails it.** READ: only four places in the game write what the line reads:
- a far round, and a far ship's striking: a fight;
- a shot that hits a ship at far detail: a hit;
- **a ship put to sleep from full detail**, which is no fight. See the may.

A signal's gun, or any gun with powder alone, writes nothing there. No gun is fired for a salute anywhere that I found in the orders or the signals.

**MAY: ask for the rounds, and not that `damage` is empty.** When a ship at full detail is put to sleep, the game writes her hurts down, and writes them when there are none: noughts, and the time. TRIED, with a frigate woken and put to sleep and no shot fired: her `damage` is not empty, and the new line would fail her.
- It cannot happen in this walk. The scenario has `crewed: {cap: 0}`, so nobody is ever woken, and the test says so of the tender at its start.
- It would happen in an honest walk with the cap raised, if the tender or the lugger were woken as they passed and slept again.
- `not ship.damage.get("rounds") and not ship.damage.get("hits")` would ask what the comment says, and no more.

## Its time and tier

- **Slow tier**, as it was, by its own entry in `tests/conftest.py`.
- 376 s here with three other walks beside it; 235 s at my eleventh reading, beside two. The line itself costs nothing: it looks at two ships once.

## The report above it, 2e3589f0

READ. What it says of my trials is right, and so is its own: seven rounds, the failure at the new line, and the pass without it.

## What I ran, and did not

- `python -m pytest -p no:cacheprovider --slow tests/test_known_truths.py -k truth_7_200`: 1 passed.
- Five planted walks, by the same test called from a script of mine; the counts are in the table.
- **Not checked:** the rest of the file, the whole suite, Windows, Dartmouth's chart, and a walk with a ship woken in it.
