# Report: carried fault 571, a wear queued for a course she has come round to

*The chart session, 1 January 2027. One commit on the trunk, apart from standard case 7's; either merges without the other.
Code: `course_laid_meanwhile` in `freesail/orders/navigation.py`, asked by `Runner._start_waiting` in
`freesail/evolutions/runner.py`. Tests: `tests/test_queued_wear.py`, seven.*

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
  course: then the manoeuvre is let go and she is boxed off.
- **The course still lies across the wind:** begun, as before.
- **A course the helm has been given since,** on the same tack, is the later order and is left to her.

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
| case 7 alone | 55 | 25 | 13 | 7 |
| case 7 with this commit | **57** | 24 | **12** | 7 |

On the trunk not one game of the hundred moves by a minute: its pilot, given a ship at her anchor, does nothing, and where he has her under way his wears are
wanted when their turn comes. With case 7 three move. Two that were lost go out: at anchor in Carrick Road with a fair northerly, in 53 minutes, and in the outer
road with the wind south-west, in 29. One that lay at anchor is lost: the wear let go, she is boxed off on to the right tack, as she should be, and the
pilot then brings her up a cable to windward of the Black Rock and she swings on to it. That is his choice of a berth, which reads the water by the chart and not the rocks; it
is carried fault 581. **Given to him at her anchor, none of the twenty is lost:** thirteen go out, seven wait.

**Every port in two winds, 254 games,** on the trunk and on the trunk with this commit: out 175, waiting 9, under way 7, aground 38, lost before he had her 25, the same on both. **One
game of them moves,** Port Orotava with a fair wind. On the trunk she was worn round to her course NNW, held it two minutes, and was taken off it again by a second
wear to the eastward, and counted as out at ten minutes by her distance from the road alone; now the second wear is let go and she is out at seventeen, on her course.

## Pinned days and known truths

Only a day in which the rule lets a tack or a wear go can move, and nothing else in this commit runs at all. Of the 354 games above Orotava's alone shows it on the
trunk. Which of the suite's pinned days are is **not known as this is written**: the sailing files are running here with a spy on the rule that writes down each test it
acts in, and the whole suite is running in the cloud on this code (run 348, Linux). What they find goes to the lead, old beside new, and the stage's whole run judges it
again.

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

Ten, each rule taken out by itself in a copy, and the seven tests asked: never asked at all; let go though the course lies across the wind; one ordered by name let go too; let
go in irons; a box off not given way to; the helm's later course taken from her; the course not given her; steered by compass where she should be kept by the
wind; the hands not piped down; nothing said. All ten are caught. Three were not at first: two wanted a test, and the third showed that the by-name
rule stood in two places, and it stands in one now.

## The tests

Python 3.11. `tests/test_queued_wear.py`, seven, and the guards by name on this commit. The five that sail a day were run on the trunk, and each fails there by that day;
the other two ask the rule itself, which the trunk has not.
