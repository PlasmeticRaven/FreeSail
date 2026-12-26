# What is told, and where the player's person is, hang on no one's deck

The ships session, 26 December 2026. Carried faults 495 and 496, and `captain: stand aside` (nudges 795
and 797). One commit above fault 488's (`Report-FirstFiveMinutes.md`).

**495. A wrong answer to the private signal.** Played in `first-action`: the cutter's captain challenges
the stranger at 654 s, and the player takes the deck. She answers with a guess at 720; nothing said it was
wrong. The verdict was made only in the rules captain's own minute (`signalling.near_minute`). Now whoever
has the deck, "The cutter answers the private signal wrong: a stranger under false colours, an enemy."
within the minute (`signalling.told_on_deck`), once. What her captain would do by a verdict, the hands to
quarters, the hail in doubt, the next nation's signal, is not done over the head of whoever has her.

**496. The player's person below at noon.** `first-action` gives the player a cutter, whose captain is her
master. From 12:00 to 12:30, the rules captain having her, he was in the gunroom working the day's
reckoning, with no line in the log, and `the enemy` was refused him. The ruling of 14 November (package 115
D4 (c)) kept him where he stood only when the player had the deck; the owner's note 14 of 24 December
(carried fault 314) is that whoever is played comes and goes by his own word. Now no routine moves him, and
the log says "... works the day's work where he stands."

- The refusal of a reading not to be had where he is says how he comes to it: "to be had on deck or aloft;
  you are in the cabin: come on deck to have it."

**`captain: stand aside`,** beside `captain: carry on`: "Mr Bowen stands aside at your order ...; the deck
is yours". Refused in words where he stands aside already, or she has no intent.

**Saves.** A save with no `begun_with` (of any build before 488) keeps the master's old hours and says no
more of a reply than its build did, by the same mark, and `captain: stand aside` is refused in it as it was:
its replay is the game it was (the officer's reader found the word alone without the rule).

**Shared core:** `captains.py`, `signalling.py`, and beyond them `reckoning.py` (whose person is moved),
`orders/__init__.py` (the word) and `orders/prompt.py` (the refusal's ending).

**Tests:** `tests/test_told_whoever_has_the_deck.py`, seven; truth 7-373's words in `tests/test_knowledge.py` take the
refusal's new ending.
