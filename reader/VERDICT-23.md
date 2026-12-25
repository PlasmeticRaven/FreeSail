# The reader's twenty-third verdict: one sentence and one test of the view pilots (76163b37)

Read and run on the stage 1755671a (tree 242fbe57), on Python 3.11.18, against 8e9a2144. OBSERVED unless I say READ or INFERRED. No real agent program was started, and no model called.

**PASS. No must, no should, one may.** The should of my twenty-second is closed.

**1. The test.** With the clause taken out of the description, `test_the_tool_says_that_not_every_game_answers_its_three_words` fails. Caught.

**2. The clause's new words.** "from_deck, focused_on and glass are not answered in every game, by how its owner started it: where they are not, they are refused, in words." True in each way a game can be started:

| | the three words |
|---|---|
| `--picture orbit` | answered |
| `--picture webgl` | refused: "This game draws no picture from the deck or of a thing in sight …" |
| `--picture plain`, the default | refused, the same |
| no painter at all | refused: "This game has no painter …" |

They tell a model nothing it should not know. What it can do with them is plain: ask once, and read the refusal. They no longer name a "new view" that a model cannot know of.

**3. The cost at a seating.** The tool's words are 1,654 characters, 8 fewer than before: some 415 tokens still. (INFERRED from four characters to a token.)

**4. The words when the painter runs out of time.** I took its share of the time away and drew the scene of my twenty-second: four ships in sight, and two the lookout has not.

> "4 other ships are in sight; there was not the time to tell which of them the picture has. They lie 15 degrees from the bow to starboard, 121 degrees from the bow to starboard, 165 degrees from the bow to larboard, 50 degrees from the bow to starboard."

- **Nothing in them is unearned.** The count is the lookout's own; the two unseen ships are neither counted nor placed. No name, kind or nation. The bearings are what "the bearing of" gives for the asking.
- The other new words, "cannot be seen: another ship is in the way", are said of a ship that is in the lookout's sight already (READ: only ships in sight are handed to the page).

My comparison of a hidden name with a name of no ship, all 7,056, still finds no plain name that differs. An accented one is still open here, as you know, until carried fault 355's mend is beside it.

## MAY

1. Where more are in sight than are drawn, and few are drawn, the words place some and say "They lie", as if all: "6 other ships are in sight; … They lie 10 degrees …, 50 degrees …, 160 degrees …" for six ships with three drawn. (I gave the words' own function those figures.) "The nearest lie" is said only where more than four are drawn (`painter.py`, `_about`).

## Tests run on the stage

`test_picture_gl`, `test_pictures`, `test_painter`, whole: **45 passed**, none failed.

## Not checked

Whether the count is true of what is drawn, and the time a crowded picture takes: the other reader's. The rest of the suite.
