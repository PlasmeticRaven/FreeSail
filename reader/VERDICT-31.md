# Verdict 31: the words of a ship not in the picture (77f9816b)

One commit on 240bfdc0. Python 3.11.18.

## The result

**NOT YET for 77f9816b: one must, very small, of one letter's kind.** The words are the ones I proposed, and they are true. The plural that was added breaks a sentence beside them.

## MUST: "the land are in the way" (TRIED)

`_of_more` (`freesail/ui/painter.py`) turns the first "and is " of a line into "and are ". The land's line has one inside a word: "the l**and is** in the way". So of two ships or more beyond the land a model now reads:

> 2 lie that way and cannot be seen: the land are in the way.

240bfdc0 says it rightly. No test asks the land's line of more than one ship, so none tells of it. The sense is not lost; it is a must because it is this commit's own, is worse than its parent, and goes to a model as it stands.

**Least mend** (tried in a copy: every line right, of one and of several): change it at the head of the line alone,

    words = f"and are {words[7:]}" if words.startswith("and is ") else words

and one line more in the test of the words: two beyond the land, "2 lie that way and cannot be seen: the land is in the way".

## The questions

- **Are the words true whoever looks?** Yes, of one ship and of several: "covered, in whole or in part, by another ship" and "not easily told from what she touches". I read all five lines of one, two and four ships; the land's is the only one wrong.
- **Is anything else changed?** No (READ). Two files, the words and their tests; no file of the page, and no line that decides who is in the picture.
- **Does the test fail with the old words?** Yes (TRIED): three tests fail, the new sentences' among them. On the commit itself the tests of the words, of a ship behind another, of the sliver and of the land all pass.

Not run: the rest of the file and all others. Not checked: Windows.
