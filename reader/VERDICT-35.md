NOT YET for 571's successor, 5adc0782d, apart from the must that is already ruled. One more must, and one road for the same commit. What was asked of me beside them stands.

The thirty-fifth reading, 1 January 2027: `claude/charts-st-malo` at 5adc0782d, beside the trunk 24bb47386. OBSERVED means I ran it and saw it; INFERRED, that I read it in the code. Linux, Python 3.11.18. The wind is pinned at N, twelve knots, and the ship is the frigate, except where said.

## THE MUST. OBSERVED, on both trees.

**A course given while she is being put about can leave her in irons for good, where the trunk brings her to it.**

At sea on the larboard tack, all her plain sail drawing: `steer NW`, two minutes, `steer NE`.

| | what comes of it, three quarters of an hour on |
|---|---|
| the trunk | "She has way on her now: NE ... she is put about": full and by on ENE, 5.6 knots |
| 5adc0782d | she tacks, and in the same second is worn for NE with no way on her: "Could not wear: she came round and lies 36° off the wind in irons". Heading 40°, going astern at 0.9 of a knot, and so she stays |

With 45 seconds between she ends in irons too, and so she does from the starboard tack with `steer NE`, `steer NW`; in those the trunk does no better (it loses the order, or fails the same wear). The report names the kind among its seven, for starboard alone, and not that the trunk does better on the other tack.

**Why.** A course held `TILL_ROUND` is given her the second the tack is done, when she has hardly any way. The judgement finds her too slow to stay and wears her, and a wear from no way fails.

**Least mend, one line, tried in a copy:** in `keep_course_pending`, the course held till she is round is ready when no going-about is in hand **and she has three knots of headway**. She waits five seconds to a minute and a half, is put about, and ends on the last course in all six games that I tried, at 3.9 to 6 knots. The twenty-four tests of the file pass with it. It should take most of the report's seven with it.

## FOR THE SAME COMMIT

**1. A course dead before the wind:** my early word, which you have ruled in. The mend is in `mends-tried.diff`.

**2. A wear or a tack by name, waiting behind a going-about in hand, takes her off the last course, and the log does not say so.** OBSERVED, the topsail schooner and the lugger: on the starboard tack `steer NE`, 45 seconds, `wear ship`, 45 seconds, `steer SE by S`. The course is given to the tack in hand, and she ends it on SE by S; then the wear by name begins, and leaves her on WNW for good. On the trunk too. The ruling is that a manoeuvre by name is always done, and it is; but a course was given after it, and the claim is that she is left steering that. Least mend: once such a manoeuvre is done, she is given the last course again, as she is in the report's own `wear ship`, `steer SE by S`.

## (a) The ninth: an edge, not a must

OBSERVED: `steer W by N`, `steer S by E`, `steer NW`, two minutes apart. She is on the mud thirteen minutes from the first order, and the trunk leaves her afloat steering S by E. NW given alone on the trunk takes her ashore as well, at 36 minutes.
- **She is where her captain sent her.** Carrick Road has no water to the NW, and the trunk floats because it lost the order without a word.
- **It is not quite what a ship would do.** NW comes half a minute after the wear has begun, when her head has hardly moved: an officer would right the helm and not wear her clean round and back. To belay a going-about that has not yet passed the wind would be the better seamanship. I would number that and not ask it here.

## (b) The seven

OBSERVED for the three kinds: the one at the anchor says that the course is held, and steers it once she has way; a missed tack says "Missed stays"; a failed wear says "Could not wear", and how she lies. Each says what is so. The third kind is the must above.

## (c) What the builder had not sailed. OBSERVED.

Forty games for each ship, of two to five orders drawn by lot, 2 to 120 seconds apart: courses, words to the wheel, points, full and by, heave to and fill away, a tack and a wear by name, and a course taken back two and three times. Off Carrick Road's anchor, and at sea on either tack with the hands at work. Not ending on the last course that she took:

| | trunk | 5adc0782d |
|---|---|---|
| the frigate | 7 | 1 |
| a lugger | 2 | 1 |
| a topsail schooner | 9 | 2 |
| a xebec | 13 | 7 |
| a tartane | 12 | 3 |
| a cutter | 7 | 2 |

- **A course taken back three times, and a word to the wheel between two:** right in every game.
- **A heave to between two courses:** the second course is refused in words, "She is hove to; fill away before giving her a course". True, and as on the trunk.
- **Of the sixteen left,** six are one sequence, which every ship fails by one of the two roads of the last section; most of the others are missed stays, and said; one, the schooner's, has no waiting wear in it and is the same on the trunk.
- No game of the 240 goes aground here that stays afloat on the trunk.

## (d) The one pinned day. OBSERVED. I pass it.

The gale off Ushant gives 1,752 lines and `f124558b58d8c6d5` on the trunk, and 1,716 and `f78572663942abf3` here. The first 1,210 lines are the same. They part at 52,620 as the report says: he shapes W, and the trunk begins the wear for SW by S forty seconds after, where here it is belayed and said. Never aground on either. `test_captain_trials.py` passes whole. The test still holds what it did: the states, the day's length, the digest. Truth 7-923's share I did not sail; 0.915 for 0.866 is what such a day would give.

## (e) Saves. OBSERVED, sound.

Three games saved with a wear waiting for a course taken back, with a wear by name waiting, and with a course held till she is round. Each opens by the checkpoint and by its acts to the same queue, and goes on a quarter of an hour as the game never saved did. The trunk's own three open here too; the third's replay parts where the later course was given, and the loader says so.

## (f) Plants. OBSERVED.

Seven of mine, and all seven caught: two courses held for one within thirty degrees; a shaped course and a chase that belay nothing; points not read; a missed tack that forgets the later course; a held course given at once; the older course kept as she pays off; a word to the wheel that belays nothing.

## NOT TRIED

Windows; the whole slow suite; truth 7-923; any wind but twelve knots, save ten games with a shifting one.

The scripts are in `reader/queued-wear-35/`.
