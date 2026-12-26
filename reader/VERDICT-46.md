# Verdict 46: the three shoulds mended, 32d1f57f, 26 December 2026

**NOT YET.** Read alone, over 431f7d58. The three mends are right. The refusal's new ending has two faults, and
one mend of two lines took both away when I tried it. Both were in 431f7d58 too, which I passed in verdict 45: I
missed them there.

## MUST 1: a trunk game in which a reading was asked for below parts by the replay

The new ending ("...: come on deck to have it.") is given in a save from before, too, and the answer stands in the
log. `below.py`: on the trunk, `encounter` and `first-action`; "go below", "what is the depth", "come on
deck", saved. Opened on 32d1f57f by the replay, both say "Its replay parted from the game as it was played ... From
there the Amazon's log is another game's". By the checkpoint both are the same. Going below and asking is ordinary play, and the report says of
such a save "its replay is the game it was". HOW GRAVE: the words alone. In `encounter`, one line of 117 differs, and the ship
is in the same place five minutes on; but the player is told that his game is another.

## MUST 2: a standing test fails

`tests/test_flags.py:353`, `test_the_flags_of_command_come_down_by_their_names_and_the_flags_read_what_flies`:
`w.submit("the flags").text.endswith("you are in the cabin.")`. It passes on the trunk and fails here, for the same
cause as truth 7-373's.

## The least mend of both, tried

In `prompt._elsewhere`, after `walk = ...`:

    if getattr(world, "begun_with", None) is None:
        walk = ""  # a game of a save from before is answered as it was

Both saves are then the same by both roads. `test_flags.py`, and the files of the first five minutes and of who has the deck, pass whole; and
truth 7-373's test passes WITH THE TRUNK'S OWN WORDS, so its change could be taken back. (Those two tests play a world
that no scenario began, which has no count. The new ending is held by `test_noon_comes_...`, in `first-action`.)

## What was asked

- **My two saves** (`captain: stand aside` typed and refused on the trunk, at 100 s and at 660 s): the same by both roads, and
  on to the end.
- **The Didon's log in `captive`:** the line is not in it, nor in any ship's but the player's own, in `encounter`, `squadron` and
  `first-action`.
- **Is the new ending a true change, made on purpose?** Yes. The report of the hash gives it, with its reason, and it is true
  where I tried it: from the cabin and the hold "come on deck", from the tops "come down", and `come on deck` then
  gives the reading.
- **Does truth 7-373's test hold what it held?** Yes. It still asserts the whole sentence of both answers, that no figure is given, that the
  glass and the heading answer below, that the deck gives the depth, and that a standing order reads the ship. Only the ending is
  added, whole. PASS for the test, though with the mend it need not change.
- **The older saves' test:** the word, the reply and the noon, each rule taken out by itself: it fails each time. The opening line's
  own-ship rule taken out: both its cases fail.

EDGE: from the tops, "The barometer: the glass hangs in the cabin ...; you are in the tops: come down to have it." On deck he has not
come to the cabin yet, by the words; I did not try whether the deck gives it.

## What ran, and what did not

Whole: `test_flags`, `test_told_whoever_has_the_deck`, `test_first_five_minutes`: all pass but the one named. Ruff clean on the files changed.
NOT FINISHED in my time: `test_knowledge`, `test_officer`, `test_painter` (stopped by my own limit part way, no failure
shown till then). Not run: the rest of the suite, so another test that ends on the old words may be there; a search
of the tests for "you are in the" shows none. Not checked: the page.
