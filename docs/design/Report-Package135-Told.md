# Package 135: who is in a model's picture, told by what an eye finds (report)

The view's builder, 25 December 2026, for the lead: nudge 551, the four shoulds of the reader's
verdict 19. One hash on the join of the seven.

## In a line

A ship is said to be in the picture when she can be picked out of it at natural size. That turned
out to hang on whether she touches another ship, more than on how strong her mark is.

## What the model reads, old beside new

| Case | Old words | New words |
|---|---|---|
| a frigate standing clear, 2.4 miles off by the eye | not in it, "so small or so faint" | in the picture |
| a cutter in among a 74's spars | in the picture | not in it, another ship is in the way |
| a ship who just touches a nearer one, nothing before her | in the picture | "cannot be told from what she touches in it, a ship or this one's gear" |
| a cutter wholly behind a hill | "so small or so faint" | "cannot be seen: the land is in the way" |
| the time runs out with seven told of twelve | "not the time to tell which of them the picture has" | "at least 7 are in the picture; there was not the time to look for the other 5" |

## 1. The line, found by looking

![Eight pieces of pictures at their natural size, four of them with a ship who is now said to be in
the picture and four with one who is not](pictures/package135-told/who-is-in-it.webp)

Five sets of pictures, 140 in all, each looked at once by a fresh subagent on my own model. It had
the pictures alone, 1280 by 720, shuffled, some with nobody in them, and was told not to enlarge or
measure. It wrote down how many ships it made out, where, and how sure it was. The words of this
page on the same pictures, beside the old line on the same marks:

| Set | Pictures | New: the same as the looker | one fewer | one more, that the looker doubted | one more | Old: the same | one fewer | one more, doubted | one more |
|---|---|---|---|---|---|---|---|---|---|
| 1. near the edge, by day and at dusk | 28 | 25 | 2 | 1 | 0 | 19 | 8 | 0 | 1 |
| 2. half hidden, or against another ship | 27 | 26 | 1 | 0 | 0 | 14 | 1 | 3 | 9 |
| 3. touching or near, small to large | 33 | 30 | 3 | 0 | 0 | 23 | 0 | 5 | 5 |
| 4. fresh, and half hidden by the land | 25 | 23 | 1 | 1 | 0 | 16 | 0 | 5 | 4 |
| 5. beyond this ship's own gear | 27 | 25 | 2 | 0 | 0 | 23 | 0 | 4 | 0 |
| **all** | **140** | **129** | **9** | **2** | **0** | **95** | **9** | **17** | **19** |

**The two let in and doubted:** a frigate at dusk by the eye ("a thin dark dash ... perhaps a ship's
hull") and a cutter 33 pixels large ("a distant ship by my guess"). **The nine left out:** six who
touch or are partly behind a nearer ship or our own gear, one two pixels off a nearer ship, and two
very pale ones at 6.7 and 7 miles by the glass. The looker found eight of them "on looking" and one
at once.

**The rule they gave.** `whatIsSeen` in `client/painter.js`; the figures are judgement, by the
looks.

| She | is in the picture from a mark of |
|---|---|
| touches another ship, or has her within 3 pixels | 2,000,000 |
| touches only this ship's own gear | 500,000 |
| touches nothing (the land may hide a part of her) | 20,000, the old line |
| touches nothing, and four fifths or more of her show, 20 pixels or more | 2,500 |

- **Touching is what matters.** A farther ship against a nearer one's side or sails was taken for a
  headsail or a spar of hers up to a mark of 1.6 million. From 1.75 million up every one was found.
  The old line let them in from 20,000, so it claimed ships that nobody would find.
- **Our own gear is known for ours,** and a ship beside it is told from it sooner. I had held it to
  the same line as another ship. An old test failed on that, and the fifth set settled it.
- **The land confuses nobody.** Ships a quarter and more above a hill were all found.
- **A speck of 11 or 15 pixels** was found, and was "perhaps a ship". The lead's rule keeps it out.
- **Two who touch and are neither of them large** look like one ship. The plainer is in the picture,
  and the other is not told from her. My first form of the rule had neither. The fourth set of
  pictures showed it.

## 2. What was told is not thrown away

The page tells each ship as soon as she can be told, the nearest first. When the time is out it
gives those it has told and counts the rest. A test cuts the telling after every number of drawings
from none to all: each ship is told as she is with all the time, or as one not looked for.

**On the reader's cluster** (twelve drawn of fourteen, ten seconds' wait, this machine) nothing was
told at first even so. The picture itself is not ready before 4.2 seconds: 2.4 of them go to
building the twelve ships. So the bare sea is now drawn once, as soon as a ship wants it, and the
telling may run to six tenths of the wait, for a half before. The cluster is now told whole in 5.3
seconds, or as "at least 8 are in the picture; ... there was not the time to look for the other 3".
With eight seconds' wait it is still not told, and says so.

## 3. The land is a reason of its own

She is drawn with nothing about her but the land. Hidden so, the land is in the way. Showing against
it but too faint, she is too faint, and the land is not blamed.

## 4. The first drawing's cost

The page guessed it by reading the picture back, 16 ms. The real cost was 157 to 1,018 ms. It is now
two fifths of what the picture's own drawing took, until two of the telling's are made; in 60
pictures the first took from a twentieth to two fifths of that. After them it is the dearest yet.

**The reader's flicker is gone too.** The drawing's reach in depth is held while ships are taken
out, so near edges no longer change with the farthest ship. `client/shipgl.js` has two lines for it.

## Tests

- `tests/test_picture_told.py`, new: six, in Node with no browser, on a drawn world of rectangles.
  They say which ship is told how. Twelve old or wrong forms were put in one at a time, and each
  failed at least one of them: one line for all, touching not asked, our own gear taken for another
  ship and another ship for our own gear, wholeness not asked, specks let in, the land not told,
  neither of a pair, time run out taken for faint, and three more.
- `tests/test_picture_gl.py`: two ships standing clear, the sliver between the 74's masts, the ship
  beyond the land with the land and without, the first guess, and the words. No old case moved.
- **Run on this tree:** the two files above whole, 41 passed; `test_painter`, `test_pictures`,
  `test_page_keys`, `test_ship_gl` and `test_harbour`, 157 passed; `test_in_world`, 98.

## What is not done

- The rule was fitted to these looks. The reader's own blind look is the first on pictures it has
  not seen.
- The looker is a model, as the reader is, and knew that ships might be about.
- Ships through the 8 and 20 times glasses at the very end of sight (6.7 to 7 miles) are refused,
  and the looker found them "on looking". To let them in needs another measure of a large pale
  shape. I left the old one, since it errs on the safe side.
- A ship against the land by night, and a graphics card, were not tried.
- Carried fault 146 stands (truth 7-284 on Python 3.13).
