# Carried fault 444: what the harbour gives a new game is in its save

**What was wrong.** The crewed cap and range of the start's form, the settings or the flags were laid
on the World (`world.crewed_settings`) and written nowhere in the save. Its checkpoint had them. A
replay of its orders, or of its acts, was played at the scenario's own numbers, or at three ships
within four miles: other ships were awake, and their logs were not the same. The choice of carried
fault 443 would have gone the same way.

**What is so now.** Of a NEW game all three are written into the game's own scenario record
(`Scenario.crewed`), over the file's own, as the sea's traffic (`business`) always was: one place,
`console.start_world`, which the console, the server and the harbour share. Of a save opened they are
laid on the World, as before.

| Begun | Its record | By the checkpoint | By the orders | By the acts |
|---|---|---|---|---|
| a scenario, 6 within 5 miles, always | all three | as played | as played (before: 3 within 4) | as played (before: 3 within 4) |
| a bare ship, a cap of none | the cap | as played | as played | as played |
| a scenario, nothing said | no word of it | as played | as played | as played |

"As played": the same numbers, our log's digest, and each other ship's.

**Asked by the lead (nudge 710), and by the view's reader.**

- *An older save without the record* opens and replays as it did: nothing that reads a save is changed.
- *No shipped scenario's file moves*, and no known truth: none starts a game by these flags with a
  number given and then saves it. A game begun with nothing said has no new word in its record.
- *The remainder, not mended here.* A save opened under OTHER settings and played on is right by its
  checkpoint; by its orders or acts alone it is played at what it was begun with, since the opening is
  no act. One trial: a scenario begun with nothing said, played 600 s, opened under 6 within 5 miles,
  played on 900 s. By the checkpoint six ships in full, and every log the same; by the orders, three.
  In a second (opened at 300 s, played on 600 s, the checkpoint gone) the loader said "Its replay parted from the game
  as it was played between ... tick 410, and ... tick 480. From there the Boreas's log is another
  game's from the same beginning", and named each ship it had never crewed.
- *Where the loader does NOT say so* (the view's reader): the other way about. A save opened under a
  cap of none and played on: the replay crews ships that play never did, and it names none of them. In
  one trial, opened at 30 s, it crewed the Renard, the Aeolus and the Boreas and said only that our own
  log had parted; where ours is the same it says nothing at all. The lead's to rule with the remainder.

**Test.** `tests/test_harbour.py::test_fault_444_what_the_start_gives_a_new_game_is_in_its_save`: by a
scenario and by a bare ship, by every road of a load; a part of the numbers alone; nothing said; and
the remainder, pinned as it is. Without the mend it fails at the record.
