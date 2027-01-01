# VERDICT-59: 5adc0782 (`claude/charts-st-malo`, carried fault 571): the last course a captain gives, the successor of 83335b2c

**NOT YET on 5adc0782db4c53abe029d4dfadb941762a218df1: one must, worse than the trunk.** What was wrong in 83335b2c is mended. Second reader, by orders given as a captain gives them; read 1 January 2027, Python 3.11.18, Linux, beside the trunk at 3b8de5d7b and its own parent bc0064036, which has the first mend in it.

## THE MUST (TRIED on both): a course SHAPED, given last, is lost to the course before it
The frigate at sea under plain sail, the wind north, on W by N; the second order 45 seconds after the first, the third 30 seconds on.

| Orders | Trunk ends on | Hash ends on |
|---|---|---|
| `steer SE by S`, `steer W by N`, `shape a course for ushant` | 160, the course shaped | **281, W by N** |
| the same, `shape a course for the lizard` | by the wind for it, ENE | **281, W by N** |
| `tack ship`, `steer W by N`, `shape a course for ushant` | 285 (the trunk loses it too) | 281, W by N |

- **What she says:** "Shaped a course for Ushant ... steer SSE", and when she has worn round for it: "She has come round: W by N (281°) lies across the wind from her head ...; she is worn round for it." Nothing says the shaped course is given up.
- **Why:** a course on the tack she is leaving is now held till she has come round (`course_pending`, `TILL_ROUND`). `steer`, full and by and the words to the wheel let a held course go (`_put_the_helm`). A course shaped goes by `give_judged_course`, which does not. A chase's and a station's go by the same door (READ).
- **The cure is proved:** in a scratch copy, one line, `give_judged_course` letting the held course go before it gives its own. All three rows then end on the course shaped.

## TWO SHOULDS, of the same held course (TRIED)
- **An order in points.** `steer SE by S`, `steer W by N`, `bear away two points`: she answers "steer SSE (158°)" and ends on W by N, and says so of W by N. The trunk ends on SE by S. So the last is lost on both, and the report counts points among the later orders.
- **`let go the anchor`.** With W by N held, and the anchor ordered: she has come round, a wear for W by N is queued behind the anchor, and she is still at it as she lies there, "Could not wear: she would not come round", fourteen minutes on. On the trunk she anchors and that is all. An order to anchor, as an order to heave to, should let the held course go. (`heave to` does well: she is hove to and stays so.)

## 1. My scenes of 83335b2c, played again in Carrick Road (TRIED): all right

| Orders | Ends on | Says |
|---|---|---|
| `SW`, `SE by S` | 146, afloat | "The wear is not wanted: she lays SE by S (146°) by the helm." True |
| `SE by S`, `SSE` | 158, one wear | "Belayed the wear for SE by S (146°), not begun: she is to steer SSE (158°)." |
| `SE by S`, `E` | 90 by the helm; put about, and slow to gather way | the wear belayed, for E |
| `wear ship`, `SE by S` | 146 | worn by name, then "she lays SE by S" |
| `SE by S`, `SW`, `SE by S` | 146 | belayed for SW; then "she lays SE by S" |
| the same taken back three times, ending on `SW` | 225, and on the mud, where SW leads | each said once |
| `SE by S`, `keep her full and by` | by the wind | "the helm has a later order" |

**The words:** each belaying is said once, names the course it was for and the one she has, and is plain. "She lays" was said of the last course given and of no other, in every game.

## 2. The builder's four not sailed (TRIED)
- **Taken back three times:** above.
- **A word to the wheel between:** before the wear is begun it belays it (the builder's test). While she is going round, `steady` is answered "steer SSW (204°)" and lost to the wear, on both trees. Edge.
- **Other rigs, four pairs each:** a lugger, a tartane, a cutter and a xebec end on the last course. The tartane was left on the first by the trunk in one. The xebec misses stays twice for `E` and keeps her tack, the same on both, and says so. A brig ends on the last in all four, where the trunk left her on the first in one.
- **Heave to between:** she is worn round and hove to; the course given after it is refused, "She is hove to; fill away before giving her a course".

## 3. Others who give courses (TRIED)
- **The officer with the deck,** by the captain's leave, between the captain's own: four games, each ends on the last given. The trunk loses it in three.
- **The pilot,** given the conn before, between and after the captain's courses at the anchor: his last course is hers, and she is clear of the ground in all three. His course changes by a point a minute as his mark draws, so he has five wears belayed in five minutes, five lines. True, and a little long.
- **A squadron astern, the signal made to tack in succession,** and our course changed twice behind it: we end on the last (in the squadron the parent ends on the first). The ships astern go the same way as on the parent, to the degree: for forty minutes in the convoy, and for thirty in the squadron, whose ships then work their stations while we are elsewhere.
- **A course corrected by a point** every 20, 40, 60 and 90 seconds for a quarter of an hour: the wear is not put off by it; the same as the parent in three ships.

## 4. Tests
`test_queued_wear.py`, `test_trials_144.py` and `test_captain_trials.py`, slow ones in: run twice, and my own time limit stopped both among the long days: the second time 123 had passed, 94 in a hundred, and none was red. The rest I did not see end. They play every later order with the wear not begun, and every order by the compass with it begun; a course shaped with the wear begun and another held is what none plays.

**Not checked:** a chase or a station given with a course held (READ only), the pins and the grid (the first reader's), saves with a course held, the whole suite.

Probes: `reader/probes/p62/` (with `p56/kin.py`).
