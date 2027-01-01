# Report: the ships' guns (`claude/ships-guns`)

The plan is `docs/design/Plan-Ships-Guns.md`. The newest entry is first.

## 1 January 2027: the reading, the plan and the first pictures

- **Base.** Cut from the trunk at f9174eb4, with `origin/claude/ships-boat-look` (978512ee) merged.
- **Piece A is drafted for every ship and shown**; nothing is named. The plan has the pictures, the
  measures of fault 466 before and after, the frame's time before and after, and every function
  changed.
- **One question for the owner**: the carriages in plain wood, as now, or in dull red
  (`pictures/ships-guns/carriage-colour.webp`).
- **Run so far**, by the builder, on the draft: the new `tests/test_guns_drawn.py`, 34 passed. On
  earlier states of the same draft: the action, ports, plates, eye, rounds, scene and ships-in-sight
  tests, 326 passed and 14 failed, all fourteen one slip (a page with no stylesheet), mended, and that
  file then 18 passed; the depth checker, the boat's view, the told picture and the mends of package
  109, 50 passed. **Not run yet**: the slow tests, the remaining browser tests, the whole suite and
  GitHub's shards.
- **References.** Seen: the Greenwich model of a 36-gun frigate, the *Hermione*'s waist, and the
  sheets ZAZ2561, ZAZ2564 and ZAZ2565 at the size Greenwich shows on its pages. **Not seen**: the
  *Unicorn*'s gun deck, which Wikimedia refused to this machine (too many requests). No other
  reference was used. None is in the repository.
- **Piece B** is not begun beyond looking at her sheets.
