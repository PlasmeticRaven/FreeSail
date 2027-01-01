# Report: carried fault 571, a wear queued for a course she has come round to

*The chart session, 1 January 2027. The mend is 83335b2c and its successor above it, which answers the must of its
readers: the captain's last course. On the trunk, apart from standard case 7's; either merges without the other.
Code: `course_laid_meanwhile`, `belay_for_a_later_course` and `give_judged_course` in `freesail/orders/navigation.py`, the first asked by
`Runner._start_waiting` in `freesail/evolutions/runner.py`, the second by every order to the helm (`orders/verbs.py`, `_helm`) and every course
shaped; `let_go_held_course` and `last_course_given` beside them; `TackScript._to_the_course` and `CourseToSteer.heading` in `freesail/evolutions/scripts.py`.
Tests: `tests/test_queued_wear.py`, forty-nine.*

## The fault, by a player's own orders

A frigate at anchor in Carrick Road, a fair northerly, twelve knots, 14 June 1805, ten in the morning.

1. `get under way`. The anchor comes up, and the hands are at it for four minutes and more.
2. `steer SE by S`, for the eastern channel. "She is worn round for it. 'Wear ship' will follow 'get under way', which the
   hands are still at."
3. `steer SE by S` once more, a minute later. The same words.

On the trunk two wears wait. The first takes her round to her course in six minutes. In the same second the second begins, takes
her off it again through west, and **she is on the mud of the western shore fifteen minutes after the first order.**

The pilot does the same to her: he gives his course again as the bearing of his mark draws (two of the hundred games
at Falmouth in case 7's report).

## The cause

A course across the wind is the helm's order, and how to get there is the engine's judgement: it puts a tack or a wear in the
hands' queue. The judgement is made when the order is given and never again. By the time the turn comes she may have
been worn by the one before it, or have come round of herself, or been boxed off.

## What is done now

When the turn of such a tack or wear comes, the course is looked at once more:

- **The helm alone lays it:** the manoeuvre is let go, the helm has the course, and the log says so: "The wear is not wanted: she lays
  SE by S (146°) by the helm." The hands are piped down if nothing else wants them.
- **The course lies too near the wind, and she lies by the wind on the tack it was for:** let go; "she lies by the wind on the larboard tack".
- **Her head is nearer the wind than she lies close-hauled:** her sails do not draw and the helm lays nothing. The manoeuvre is hers still
  and is begun, as before; unless a boxing off waits behind it, ordered later, which fills her on the tack of her
  course: then the manoeuvre is let go, she is boxed off, and **the course is held for her and given her after it.** (At first it
  was let go with nothing held, and boxed off she was kept by the wind for good.)
- **The course still lies across the wind:** begun, as before.

## The last course the captain gives is the one she is left steering

The reader's must on the first commit. It gave the helm the waiting course only where the helm held none on that tack, and took any it held for
a later order. It may be an earlier one. Nothing recorded which order came last, so the rule guessed.

**Nothing has to be guessed if only the last order waits.** An order to the helm, once it is taken, belays every tack or wear not yet begun
for another course, and the log says so: "Belayed the wear for SE by S (146°), not begun: she is to steer SW (225°)." So when a turn comes, what has
waited is for the last course given, and that course is always given to the helm. "She lays" is said of nothing else. It is the rule
a course held for want of way has gone by since package 37m.

The reader's four, in Carrick Road with a fair northerly, a minute apart while the hands are at the anchor:

| Orders | 83335b2c: steers, and says | Now: steers, and says |
|---|---|---|
| `steer SE by S`, `steer SSE` | 146°; "she lays SSE (158°)" | **158°**, one wear; the wear for SE by S belayed |
| `wear ship`, `steer SE by S` | 67°; "she lays SE by S (146°)" | **146°**; worn by name, then "she lays SE by S (146°) by the helm" |
| `steer SE by S`, `steer SW`, `steer SE by S` | 225°; "she lays SE by S (146°)", twice | **146°**; the first wear belayed, the second let go: "she lays SE by S (146°)" |
| `steer SE by S`, `steer SW` | 225°; "she lays SE by S (146°)" | **225°**; "Belayed the wear for SE by S (146°), not begun: she is to steer SW (225°)." |

What counts as a later order: a course by the compass or in points, `keep her full and by`, a word to the wheel, a course shaped, a chase's, a
station's. What does not: the same course given again (the wear waits on), an order refused, and what the helm does of itself (putting
her by the wind till she has way for the course). Until she is wearing, whether the wear waits for its turn or for its hands, a later course belays it. Once she is wearing, a later course on the tack she is going to is handed to the wear, as
before this fault.

## A course given while she is being put about

Two more were lost on the trunk, and were met by the sequences below. Both are mended here.

- **A course on the tack she is leaving.** `steer SE by S`, and 45 seconds on, with the wear begun, `steer W by N`. The helm took it and the
  wear took the helm: she ended on SE by S. Now it is held: "she is to come round first". When the wear or the tack is done the course is judged
  again, and she is put about for it if it wants that.
- **A course on the new tack, given as her head pays off after stays.** The tack had taken its course a moment before, and ended on that one. Now it takes the later.

## A held course is let go by whatever door the next order comes

The must of the second reading. `steer SE by S`, 45 seconds, `steer W by N` (held for her till she is round), half a minute, `shape a course for Ushant`:
she ended on W by N, where the trunk steers the course shaped. So she did with `bear away two points`, and with `let go the anchor` she was worn at
her anchor. The lead's rule: **a held course is let go by every order that gives her another course or ends her sailing, by whatever door it comes.**

There is one function for it, `navigation.let_go_held_course`. The doors were found by one search of `freesail/`, for every place that gives the helm a course or starts a
manoeuvre:

| Door | Where it is let go | The test orders |
|---|---|---|
| a course by the compass; full and by; a word to the wheel (`helm a-weather`, `steady`, `luff`) | `verbs._put_the_helm` | `steer S`, `keep her full and by`, `helm a-weather` |
| points, while she is being put about | the same | `bear away two points`, `steer two points to larboard`, `steer ten points to larboard` |
| a course shaped, or a way by marks | `give_judged_course` | `shape a course for Ushant` |
| a chase | the same | the function itself, with a course held |
| a station | the same | the same test |
| the pilot | he gives his orders as the captain does, by `steer` | as the first row |
| a manoeuvre by its name | `verbs._ship_evolution` | `heave to`, `lie a-try`, `scud`, `tack ship`, `wear ship`, `box her off` |
| an anchor: `let go`, `come to an anchor`, `moor` | `ground_tackle.execute` | `let go the anchor`, `come to an anchor` |

Each was ordered half a minute after W by N was held, and the log read for twenty-five minutes: W by N is given her by none. An anchor ordered also belays a tack or
a wear waiting for a course: "Belayed the wear for SE by S (146°), not begun: she is to come to her anchor."

**Points are reckoned from the course she was last given.** While she is being put about her head is on its way from one course to another, and the helm's own course
is the manoeuvre's. `bear away two points` was reckoned from that, said, and lost, on the trunk too. Now it is two points from the last course given (the one held, or the one she is being put about for; put about by
name, the course she will lie by the wind), and is judged and kept as any course is. One assertion of `tests/test_ships.py` held the old way ("left to the helm as it always was") and is turned: `bear away a point`
in the middle of a tack for SW is now "steer SW by S (214°)", and she ends on it.

**A course dead before the wind lies on either tack** (the chart's reader's find; the trunk's own, and mended here by the lead's word, one line in `CourseToSteer.heading`). Wind at N, going round from the starboard
tack to the larboard: `steer SE`, half a minute, `steer S`. The course's side of the wind was read as minus a half turn, "on the other tack", and she was left full and by on ENE. Within half a point of dead
astern a course is hers on the tack she has. The reader's five and a course a point off on each side, which still wears to its own side, are tests.

What is left as it was:

- A course held **for want of way**, not for a wear, is not let go by points: she bears away to get the way. That is package 37m's rule, and its test.
- A word to the wheel lets go the held course, and does not stop a wear in hand. So on the trunk.
- A way by marks whose mark is reached in the few minutes a course is held gives her the next mark's course over it. By reading, not sailed.

## Every sequence of two courses, and a sample of three

`steer` two and three times, 45 seconds and two minutes apart, from ten courses round the compass: the pairs, and forty of the eight hundred
threes drawn by lot. Twelve knots at north, the frigate, each game sailed three quarters of an hour more or till she grounds. 583 games:

| Where the orders begin | games | she ends on the last course | not |
|---|---|---|---|
| As the anchor leaves the ground, or three minutes and a half after | 187 | 186 | 1, and said: SE by S, NE, SW: held for her till she has way, and she has none yet |
| The first before it has left it, the others after | 132 | 132 | 0 |
| At sea, starboard tack | 132 | 128 | 4: NE, then NW (after E as well): worn for it with no way on her, "Could not wear: she came round and lies 47° off the wind in irons"; she lies on the tack of NW, held by compass |
| At sea, larboard tack | 132 | 130 | 2: NE, then NW or W by N: "Missed stays", and she keeps the course before it. So on the trunk, by the lead's ruling of 4 December on a tack that misses |

"She lays" is said of the last course given and of no other. In the seven the log tells what became of it. (The first two rows were sailed on
3c3c05d4, the others on b062faf7. What came after touches orders in points, the other doors and a course within half a point of dead before the wind, and none of the ten is one.)

**Nine go aground that the trunk leaves afloat, and it is the captain's last course that takes each there.** Every game at the anchor that this code grounds was sailed on
the trunk too, 134 of them: the trunk puts 125 ashore, and has lost the last course in 34. The nine are afloat on it because she is steering another. **Beside each, the last course given alone on the trunk, at the same tick:** Carrick
Road has no water to the SW, W by N or NW.

| Orders, and how far apart; the first as the anchor leaves the ground (a), or 3½ minutes after (b) | The trunk: she steers | The last course alone, on the trunk | This code |
|---|---|---|---|
| SE, SW; 45 s (b) | SE, afloat | SW: aground at 9 min | aground at 9 min |
| SE, SW; 2 min (b) | SE, afloat | SW: 7 | 7 |
| SE by S, SW; 45 s (b) | SE by S, afloat | SW: 9 | 9 |
| SE by S, SW; 2 min (b) | SE by S, afloat | SW: 7 | 7 |
| S by E, W by N; 45 s (b) | S by E, afloat | W by N: 19 | 19 |
| S by E, W by N; 2 min (b) | S by E, afloat | W by N: 17 | 17 |
| SE by S, SE, W by N; 2 min (a) | SE, afloat | W by N: 18 | 18 |
| W by N, S by E, NW; 45 s (b) | S by E, afloat | NW: 35 | 35 |
| W by N, S by E, NW; 2 min (b) | S by E, afloat | NW: 31 | **8** |

The last is the one that is sooner. NW comes half a minute after she has begun to wear for S by E: she comes round for that, is worn back for NW, and the two wears
carry her over the ground between. The log says each. **What a captain has to do to avoid it is to give NW before the wear begins.** That game with the last order at five times after S by E:

| NW given after | The wear | This code | The trunk |
|---|---|---|---|
| 45 s, 75 s | not begun: belayed | aground at 34, 33 min | NW lost: on S by E, afloat |
| 90 s, 2 min, 3 min | begun: she comes round first | 10, 9, 8 | the same |

On the trunk he has to give NW again when she has come round, or it is never hers; and then she is aground at 11 and 10 minutes. No other game that is afloat on the trunk is aground here.

## A tack or a wear ordered by its name is never let go

The lead's question before it was built. `wear ship` and `tack ship` take no course (the grammar refuses one), and only
`verbs.manoeuvre_for_course`, which the helm's judgement calls, puts a course in the manoeuvre's record (`course_deg`). The rule
asks for that record first and answers nothing without it. So a player's `wear ship`, a captain's, and the
watch's `put her about` are done whatever she lays when their turn comes. A test orders one behind two queued for a course.

## Old beside new

**The hundred games at Falmouth** (the frigate given to the pilot in Carrick Road and the outer road, five winds, two hours of the tide, five ways of being given; as in
case 7's report):

| | out | at anchor, or under way still | aground | lost before he had her |
|---|---|---|---|---|
| the trunk | 31 | 33 | 29 | 7 |
| the trunk with this commit | 31 | 33 | 29 | 7 |
| case 7 (6718ad4b2) alone | 55 | 25 | 13 | 7 |
| case 7 (6718ad4b2) with the first commit | **57** | 24 | **12** | 7 |

On the trunk one game of the hundred moves, by a minute: in the outer road, the wind north, he had ordered S by E and then SSE, and the tack for the first was made after the second and laid her
head WNW; it is belayed now, and she falls off on to SSE. The rest are the same to the minute: its pilot, given a ship at her anchor, does nothing, and where he has her under way his wears are
wanted when their turn comes. With case 7 three move. Two that were lost go out: at anchor in Carrick Road with a fair northerly, in 53 minutes, and in the outer
road with the wind south-west, in 29. One that lay at anchor is lost: the wear let go, she is boxed off on to the right tack, as she should be, and the
pilot then brings her up a cable to windward of the Black Rock and she swings on to it. That is his choice of a berth, which reads the water by the chart and not the rocks; it
is carried fault 581. **Given to him at her anchor, none of the twenty is lost:** thirteen go out, seven wait. (Case 7 has a successor of its own, sailed above both commits of this; its report has
those figures.)

**Every port in two winds, 254 games,** on the trunk and on the trunk with this commit: out 175, waiting 9, under way 7, aground 38, lost before he had her 25, the same on both. **One
game of them moves,** Port Orotava with a fair wind. On the trunk she was worn round to her course NNW, held it two minutes, and was taken off it again by a second
wear to the eastward, and counted as out at ten minutes by her distance from the road alone; now the second wear is let go and she is out at seventeen, on her course.

## Pinned days and known truths

Only a day in which a tack or a wear is let go, or belayed for a later course, can move. Of the 354 games above two show it on the trunk.

**One pinned day moves, held by two tests: the gale with sea room off Ushant.** At 52620 her captain shapes W for his station, with a wear for
SW by S, the course before it, waiting its turn. The trunk wore her for that one all the same and left her on the larboard tack, heading N by W, with W ordered. Now it is belayed,
she stands W on the tack she is on, and she is on her station for more of the day. Every line before it is the same.

| | the trunk | now |
|---|---|---|
| `test_captain_trials.py`, the trial: lines | 1,752 | 1,716 |
| its digest | `f124558b58d8c6d5` | `f78572663942abf3` |
| its first states (five), and never aground | | the same |
| truth 7-923, `gale-sea-room` under the rules: on her station | 0.866 of the day | 0.915 |
| spars and sails lost; hove to; aground | 0; twice; never | the same |

The whole suite was run in the cloud on the first commit's code (run 348, 32dfeb980): of its six slow shards the third is red by these two and nothing else, the second by the
browser probe's wait of a second and a half (carried fault 550; "step 11 'hold': sent to none, expected driver"), the fifth is green, and the others had not ended when this was written. The
successor belays where the first commit let go, so a day it did not move this one may; its own whole run is asked with its push.

## A game saved with the wear waiting

The game above saved on the trunk a minute after the second order, both wears waiting, and opened on this commit:

| Opened by | On the trunk, fifteen minutes on | On this commit, fifteen minutes on |
|---|---|---|
| its checkpoint | two wears, aground, `7d00261b1d62b481` | one wear, the other let go and said, on her course, `d631f6bd75ace2ac` |
| its journal, replayed | the same | the same |

On either tree the two roads open to one tick, one queue and one day. A save made after such a wear had run opens from its checkpoint
as it was; its journal alone, replayed, should go by the new rule from that moment (by reading, not tried). A test saves and opens the
same game by both roads within the commit.

## Found beside it, and not built

Both are numbered by the lead and come next, each in its own hash.

- **A box off waits its turn behind the anchor: carried fault 579** (the other two of the four games). Ordered while the hands cat and fish the
  anchor it is done some four to six minutes after, and she goes astern a cable or two meanwhile. What it wants: its turn
  before the catting and fishing, the anchor left hanging at the cathead while she is boxed off, as work that answers her
  helm already goes before sail not yet being set (`Runner._turn_order`). That is a rule of the hands' work, for every ship.
- **"She has gathered way, -3.6 knots, her sails drawing": the cause of carried fault 62,** the helm that wears a ship with sternway on her. A course held till she has way is given her when she has a knot of way, and a knot
  astern is counted as well (`navigation.keep_course_pending` and the judgement read the speed without its sign). The
  frigate weighed under her topsails alone, head to wind, was put about going astern at three knots and a half.

## The first form, and why it was changed

The first form let the manoeuvre go whenever the course lay on the tack she was on. Of the hundred games at Falmouth it
lost two that the trunk takes out: she lay four points off the wind going astern at three knots, the wear was her way out of it, and the helm could lay
nothing. The rule of the sails' drawing is from those two games, and a test holds it.

## Plants

Each rule taken out by itself in a copy of the code, and the tests asked. **Thirty-nine on this code, all caught**, ten of them on the doors, the points and the course dead before the wind. Three were not at first and have a test each now: a course held for a boxing off given her before she
has way; a going-about whose hands are called and which is not begun, not counted among those a later course belays; a shaped course the helm alone lays, not given to the helm.

The first commit's were ten, and its seven tests: never asked at all; let go though the course lies across the wind; one ordered by name let go too; let
go in irons; a box off not given way to; the helm's later course taken from her; the course not given her; steered by compass where she should be kept by the
wind; the hands not piped down; nothing said. All ten are caught. Three were not at first: two wanted a test, and the third showed that the by-name
rule stood in two places, and it stands in one now.

## The tests

Python 3.11, on this commit's code. `tests/test_queued_wear.py`, forty-nine, and the fifteen guards by name; `tests/test_ships.py`; and the files that order a tack, a wear, a heave-to, an anchor or a
course (`test_lying_to`, `test_standing`, `test_anchor`, `test_handling_133`, `test_evolutions`, `test_orders`, `test_reckoning`, `test_words_and_waits`, `test_settee`, `test_rig_words`,
`test_checkpoint_of_a_ship`). `tests/test_captain_trials.py` whole, the slow ones in, and truth 7-923's gale with sea room and lee shore under the rules, with the pins above: they stand as they were
before the doors. The first commit's five that sail a day were run on the trunk, and each fails there by that day.
Falmouth's hundred and the 254 were sailed on 5adc0782, before the doors, and not one of the 354 ended otherwise or at another minute than on the first commit. The whole fast tier is the push check's.
