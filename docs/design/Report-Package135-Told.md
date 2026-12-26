# Package 135: who is in a model's picture, told by what an eye finds (report)

The view's builder, 25 December 2026, for the lead: nudge 551, the four shoulds of the reader's
verdict 19; and carried fault 427, the view's reader's should on 907a22c6.

**Branch** `pkg-135-told`. **To take: 17d7f044,** one hash (nudges 679, 686, 694 and 698), with
the trunk at 10afb4b7 in it. It holds the join of the seven (6e810da1, its own report beside
this), the four shoulds, carried fault 427, the mended test of 256, the reader's should on 253,
and the reader's words. All its readers have passed it: the view's reader whole (verdict 32, no
must and no should), the second reader on the words, and both of 256's test.

**It changes nothing of how a ship is sailed,** by the rules or by hand (nudge 691): no order, no
captain and no force is touched.

## In a line

A ship is said to be in the picture when she can be picked out of it at natural size. That turned
out to hang on whether she touches another ship, more than on how strong her mark is.

## What the model reads, old beside new

| Case | Old words | New words |
|---|---|---|
| a frigate standing clear, 2.4 miles off by the eye | not in it, "so small or so faint" | in the picture |
| a cutter in among a 74's spars | in the picture | not in it; she "is covered, in whole or in part, by another ship" |
| a ship who just touches a nearer one, nothing before her | in the picture | "is not easily told from what she touches in it, a ship or this one's gear" |
| a cutter wholly behind a hill | "so small or so faint" | "cannot be seen: the land is in the way" |
| the time runs out with seven told of twelve | "not the time to tell which of them the picture has" | "at least 7 are in the picture; there was not the time to look for the other 5" |

## 1. The line, found by looking

![Eight pieces of pictures at their natural size, four of them with a ship who is now said to be in
the picture and four with one who is not](pictures/package135-told/who-is-in-it.webp)

Five sets of pictures, 140 in all, each looked at once by a fresh subagent on my own model. It had
the pictures alone, 1280 by 720, shuffled, some with nobody in them, and was told not to enlarge
or measure. It wrote down how many ships it made out, where, and how sure it was. The words of
this page on the same pictures, beside the old line on the same marks:

| Set | Pictures | New: the same as the looker | one fewer | one more, that the looker doubted | one more | Old: the same | one fewer | one more, doubted | one more |
|---|---|---|---|---|---|---|---|---|---|
| 1. near the edge, by day and at dusk | 28 | 25 | 2 | 1 | 0 | 19 | 8 | 0 | 1 |
| 2. half hidden, or against another ship | 27 | 26 | 1 | 0 | 0 | 14 | 1 | 3 | 9 |
| 3. touching or near, small to large | 33 | 30 | 3 | 0 | 0 | 23 | 0 | 5 | 5 |
| 4. fresh, and half hidden by the land | 25 | 23 | 1 | 1 | 0 | 16 | 0 | 5 | 4 |
| 5. beyond this ship's own gear | 27 | 25 | 2 | 0 | 0 | 23 | 0 | 4 | 0 |
| **all** | **140** | **129** | **9** | **2** | **0** | **95** | **9** | **17** | **19** |

**The two let in and doubted:** a frigate at dusk by the eye ("a thin dark dash ... perhaps a
ship's hull") and a cutter 33 pixels large ("a distant ship by my guess"). **The nine left out:**
six who touch or are partly behind a nearer ship or our own gear, one two pixels off a nearer
ship, and two very pale ones at 6.7 and 7 miles by the glass. The looker found eight of them "on
looking" and one at once.

**The rule they gave.** `whatIsSeen` in `client/painter.js`; the figures are judgement, by the
looks.

| She | is in the picture from a mark of |
|---|---|
| touches another ship, or has her within 3 pixels | 2,000,000 |
| touches only this ship's own gear | 500,000 |
| touches nothing (the land may hide a part of her) | 20,000, the old line |
| touches nothing, and four fifths or more of her show, 20 pixels or more | 2,500 |

- **Touching is what matters.** A farther ship against a nearer one's side or sails was taken for
  a headsail or a spar of hers up to a mark of 1.6 million. From 1.75 million up every one was
  found. The old line let them in from 20,000, so it claimed ships that nobody would find.
- **Our own gear is known for ours,** and a ship beside it is told from it sooner. I had held it
  to the same line as another ship. An old test failed on that, and the fifth set settled it.
- **The land confuses nobody.** Ships a quarter and more above a hill were all found.
- **A speck of 11 or 15 pixels** was found, and was "perhaps a ship". The lead's rule keeps it
  out.
- **Two who touch and are neither of them large** look like one ship. The plainer is in the
  picture, and the other is not told from her. My first form of the rule had neither. The fourth
  set of pictures showed it.

## 2. What was told is not thrown away

The page tells each ship as soon as she can be told, the nearest first. When the time is out it
gives those it has told and counts the rest. A test cuts the telling after every number of
drawings from none to all: each ship is told as she is with all the time, or as one not looked
for.

**On the reader's cluster** (twelve drawn of fourteen, ten seconds' wait, this machine) nothing
was told at first even so. The picture itself is not ready before 4.2 seconds: 2.4 of them go to
building the twelve ships. So the bare sea is now drawn once, as soon as a ship wants it, and the
telling may run to six tenths of the wait, for a half before. The cluster is now told whole in 5.3
seconds, or as "at least 8 are in the picture; ... there was not the time to look for the other
3". With eight seconds' wait it is still not told, and says so.

## 3. The land is a reason of its own

She is drawn with nothing about her but the land. Hidden so, the land is in the way. Showing
against it but too faint, she is too faint, and the land is not blamed.

## 4. The first drawing's cost

The page guessed it by reading the picture back, 16 ms. The real cost was 157 to 1,018 ms. It is
now two fifths of what the picture's own drawing took, until two of the telling's are made; in 60
pictures the first took from a twentieth to two fifths of that. After them it is the dearest yet.

**The reader's flicker is gone too.** The drawing's reach in depth is held while ships are taken
out, so near edges no longer change with the farthest ship. `client/shipgl.js` has two lines for
it.

## 5. No picture from her deck is today's (carried fault 427)

Commit 397c6c72, beside the shoulds. Where the browser gave no WebGL2 for the second drawing of a
picture lost on the way, or none ever, one asked from her deck was today's: the ship seen from off
her side, under the words "What is seen from her deck". Now none is given, in words, for one from
her deck or of a thing in sight, by whatever road the WebGL's is not to be had. It is one
condition where every road ends, in place of the one I had on the last road alone. The orbit's
picture has today's in its place as before.

`test_a_picture_from_her_deck_is_never_todays_seen_from_off_her` holds both roads, and failed on
both before the mend.

## 6. The mended test of 256 (nudges 678 and 679)

Commit 53f1f79b, tests only; the mend is the ship session's.
`test_a_page_slow_to_draw_keeps_to_the_present` failed by the plain view on a quick machine with a
graphics card, nine times of nine, and the page was right: it drew the held moment once, some 0.67
s after the hold, and had nothing more to draw.

| The old assertion | The new |
|---|---|
| there is a drawing begun more than 0.75 s after the hold, and each such is of the held moment | the held moment is shown by a drawing begun within 2.25 s, and each begun more than 0.75 s after is of the held moment |

The figures are the plain view's; each is a half, and one and a half, of what a drawing takes.
Nothing the old one held is given up but the asking for a late drawing. On the page as it was
before 256 the new lines fail by themselves all three ways: the hold came 8.4 and 12.1 s late,
where they allow 2.25 and 1.05.

## 7. The ship's own shadows with her boat in tow (the reader's should on 253, nudge 686)

Commit 240bfdc0. A boat in tow stands on the water where she lies, by a line of her own. In the
sun's map that line was set for all that was drawn, and the spars, laid there as upright for being
heeled already, were lifted and tilted by it. It is put back before them, as the reader tried it,
and so before the flags' cloth as well.

A test holds it, `test_the_ships_own_shadows_are_the_same_with_her_boat_in_tow_and_with_none`: the
ship drawn with her boat in tow beside the ship with none, in the served sea. Old, 300 of her
53,971 pixels were lit by shadows not in their places. Now none are.

## 8. Words that do not deny what may be seen (nudge 694)

Commit 77f9816b. One who touches another is in the picture only from a strong mark. The reader,
looking blind, told both apart in ten of sixteen pieces where the page has the second in one, and
the words then said that she "cannot be seen". The line isn't moved. The words are:

| She | Old | New |
|---|---|---|
| touches another ship, or this one's gear | "cannot be told from what she touches in it" | "is not easily told from what she touches in it" |
| is behind another ship | "cannot be seen: another ship is in the way" | "is covered, in whole or in part, by another ship" |

Of more than one they say "are" and "they touch". In 77f9816b that was looked for anywhere in the
words, and of two ships beyond a hill it gave "the land are in the way" (the reader's must, nudge
698). Commit 17d7f044 looks for it at their head alone, and
`test_why_a_ship_is_not_in_the_picture_is_said_of_one_and_of_more` holds all five sentences whole,
of one ship and of two.

## Tests

- `tests/test_picture_told.py`, new: six, in Node with no browser, on a drawn world of rectangles.
  They say which ship is told how. Twelve old or wrong forms were put in one at a time, and each
  failed at least one of them: one line for all, touching not asked, our own gear taken for
  another ship and another ship for our own gear, wholeness not asked, specks let in, the land not
  told, neither of a pair, time run out taken for faint, and three more.
- `tests/test_picture_gl.py`: two ships standing clear, the sliver between the 74's masts, the
  ship beyond the land with the land and without, the first guess, and the words. No old case
  moved.

**Run on this tree:**

| What | How it ended |
|---|---|
| its own two files, the pictures, the painter, every `test_ship_gl*`, the page's keys, the view's payload, the in-world words, the doors that hand a picture on (`test_api_door`, `test_mcp_server`) | 645 passed |
| the page that keeps to the present; the browser plans; the picture's budget (1.5 s); each alone | 8, 13 and 1 passed |
| the guards that read the whole tree, and the harbour | 1,290 passed |
| 34abc76c's check, with Windows (run 51855618447) | all six shards green: on Linux 3,966, 4,075 and 5,012 passed, on Windows 3,965, 4,075 and 5,010 |
| on 240bfdc0: every `test_ship_gl*`, the pictures, the painter, the page's keys, the harbour, the sea and her boat | 740 passed |
| on 240bfdc0: the page that keeps to the present; the browser plans; the picture's budget; each alone | 8, 13 and 1 passed |
| on 240bfdc0: the guards that read the whole tree | 1,216 passed |
| on 77f9816b: the pictures, the painter, the doors that hand a picture on, the agents, her boat and the ships in sight | 530 passed |
| on 17d7f044: the pictures, the painter, the doors that hand a picture on, the in-world words | 310 passed |
| on 17d7f044: the clock's fault, with its page; the sails' keys at every door | 72 and 6 passed |
| 17d7f044's one check, with Windows (run 51876162124) | below, shard by shard |
| lint and format | clean |

**With twelve ships a picture** took 4.4, 4.4 and 4.2 s in three rounds by turns, and on the join
alone 4.7, 4.2 and 4.2, for a limit of 5.

**The check of 17d7f044, shard by shard.** Each shard was collected here on the same commit, and
its list compared, by the test's name, with the junit file the shard left. The three together are
the fast tier's 13,296 tests, each once.

| Shard | Collected | Ended | Passed | Skipped | Expected failure | Failed | Collected and not ended |
|---|---|---|---|---|---|---|---|
| Linux 0 | 4,091 | 4,091 | 4,010 | 81 | 0 | 0 | none |
| Linux 1 | 5,069 | 5,069 | 4,929 | 139 | 1 | 0 | none |
| Linux 2 | 4,136 | 4,136 | 4,119 | 17 | 0 | 0 | none |
| Windows 0 | 4,091 | 4,091 | 4,010 | 81 | 0 | 0 | none |
| Windows 1 | 5,069 | 5,069 | 4,928 | 140 | 1 | 0 | none |
| Windows 2 | 4,136 | 4,136 | 4,117 | 19 | 0 | 0 | none |

On Windows 189 of the names have a ship's file written with a backslash; read with a plain stroke
they are the same names.

**What the check does not cover.** On each system 229 of the tests it skips want a browser, and
the check's machines have none while the suite runs; one is put in afterwards for the picture's
budget alone. So a green check says little of the page. The page is covered by the runs above,
with a browser, on 240bfdc0 and on 17d7f044 (between the two only a model's words about a picture
changed, with their tests), and by the second reader's runs on Windows with a graphics card: 2,323
passed on 240bfdc0, 56 on 77f9816b and 8 on 17d7f044.

**Not run on this hash:** 1,332 of the 1,535 slow tests, the long days among them, the known
truths and `test_laid_afloat`'s slow ones. The other 203 ran here, on 240bfdc0 or above it. No
order, no captain and no force on a ship is touched.

## What is not done

- The rule was fitted to these looks. The reader's own blind look is the first on pictures it has
  not seen.
- The looker is a model, as the reader is, and knew that ships might be about.
- Ships through the 8 and 20 times glasses at the very end of sight (6.7 to 7 miles) are refused,
  and the looker found them "on looking". To let them in needs another measure of a large pale
  shape. I left the old one, since it errs on the safe side.
- A ship against the land by night was not tried. The looks were at pictures drawn with no
  graphics card; on a card only the tests were run.
- Carried fault 146 stands (truth 7-284 on Python 3.13).
