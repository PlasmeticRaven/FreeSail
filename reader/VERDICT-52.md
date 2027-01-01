# VERDICT-52: 83335b2c (`claude/charts-st-malo`, carried fault 571): a wear queued for a course she has come round to

**NOT YET on 83335b2c0a9605238bff32e9a518c2807e2186dc: one must.** Read 1 January 2027, Python 3.11.18, Linux, beside its parent 1e1909b2a. Every game is the frigate at anchor in Carrick Road, a fair northerly, `get under way`, the orders a minute apart while the hands are at the anchor.

## THE MUST (TRIED on both trees): the captain's last course is lost, and the log says she lays it

| Orders | Trunk | Hash |
|---|---|---|
| **`steer SW`, `steer SE by S`** | worn round, on SE by S, afloat | **"The wear is not wanted: she lays SE by S (146°) by the helm." She steers SW, 225, and is aground seven minutes later** |
| `steer SE by S`, `steer SSE` | worn off it again, aground | "she lays SSE (158°) by the helm"; she steers 146 to the end |
| `steer SE by S`, `steer E` | worn off it again, on WNW | "she lays E (90°) by the helm"; she steers 146 to the end |
| `wear ship`, `steer SE by S` | worn twice, aground | "she lays SE by S (146°) by the helm"; she steers 67, aground |
| `steer SE by S`, `steer SW`, `steer SE by S` | worn off it again, aground | both wears let go; she steers 225, aground |

**The first is worse than the trunk, by two plain orders and a change of mind.** In the others the trunk loses her too, but no line there says the order was done.

- **Why:** `course_laid_meanwhile` (`freesail/orders/navigation.py`) gives the helm the course only where the helm has no heading on that tack. It takes any heading it finds there for a LATER order. It may be an earlier one: the course given before, the one the wear in front ended on, or the heading a wear by name left.
- **And the line says "she lays" of the manoeuvre's course,** whatever the helm is steering. In `steer SE by S`, `steer SW` the helm is rightly left on SW, and the line still says she lays SE by S.
- **What it wants:** to know whether the helm was given a course after this manoeuvre was ordered. If not, give her this one. If so, say that the later course stands. I have not built or tried a cure.
- **The new tests do not meet it:** they give the same course twice, or the later one after the wear has begun.

## 1. The fault, and its kin (TRIED)
- **Righted:** `steer SE by S` once, twice and three times end alike: one wear, on her course, afloat. On the trunk twice and three times put her on the mud.
- **By name:** `steer SE by S` then `wear ship`: the wear by name is done on both trees, never let go.
- **Then `heave to`, or `let go the anchor`:** the second wear is let go and she heaves to or anchors on the larboard tack, afloat; on the trunk she was aground first.
- **Then `keep her full and by`:** the later order is lost on both trees: she is given SE by S. (Edge.)
- **A standing order that steers every two minutes; a course shaped and then steered:** the same on both trees; the rule is not reached.
- **Every pair of four first orders (or none) and seven second ones, 35 games, wind north:** the last course ordered is not hers in six on the trunk and three on the hash; aground 16 and 20. The four more aground are not all this rule's fault: a ship that keeps the course she was given in Carrick Road may well find the shore.
- **The captains (READ):** a captain aboard his own crewed ship gives the same orders to the same queue, so the rule, and the must, reach him too. I did not get one to it in play.

## 2. Is anything left half done? (TRIED) No
The ship told twice beside the ship told once, at 9, 15 and 25 minutes: 424 readings of her yards, sails and gear alike, her crew alike, her hands piped down, nothing waiting. The line is said once for each wear let go, in the second its turn comes; told three times, it is said twice.

## 3. Head to wind and going astern
From five headings near the wind, with way astern or none: the same on both trees, but in each she came round without a tack or a wear waiting, so the rule was not reached. It is held by the builder's own test of the rule itself, which passes here.

## 4. Saves (TRIED)
- **Both wears waiting, saved on the trunk:** opened here by its checkpoint and by its journal alone, both go to one same day, one wear, afloat. It says it goes on "under this build's rules". Nothing says it parts, and nothing has parted yet.
- **Saved after the second wear had run, its journal alone:** it parts, as the builder read it would, and says so, between 10:32 and 10:36, "another game's from the same beginning". With its checkpoint it opens as it was.

## 5. Tests
`tests/test_queued_wear.py`: 7 passed. I made no plants of my own: the rule they would test has to change.

**Not checked:** the pinned days, the pilot's hundred games, an officer's course by leave, other ships and ports, the whole suite.

Probes: `reader/probes/p56/`.
