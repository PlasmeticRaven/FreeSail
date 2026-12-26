# Verdict 33: a ship with someone seated aboard kept in full, in the harbour's forms (ce9ecded), and what the start gives kept in the save (1f59b4e3)

Two commits on the trunk at 10afb4b7. Python 3.11.18, Linux.

**PASS for ce9ecded (443 and 259). PASS for 1f59b4e3 (444).** No must. One should, on 443's words. Two for later.

## SHOULD

1. **The start's form: "as the scenario says" can give what the scenario does not say** (443; `client/harbour.html:132`). TRIED in the browser: with the settings at "fully crewed however far off", the form opens so. I put it back to "as the scenario says" and started a scenario with no word of it: the game had `always`. The hint below does say "your settings' choice first", so the page is not silent, but the choice's own words say otherwise. **Least mend:** that option's words, "as your settings or the scenario say". What it does need not change: "only within those miles" is there to refuse the settings' choice, and it works.

## 443, by the questions asked

- **(a) In all three places, and it does what the scenario's line does** (TRIED). The form comes before the settings, and the settings before the scenario, both ways round. Other words are refused plainly. A save opened takes it too.
- **Left unchosen, nothing moves** (TRIED). A smack's game and the convoy of six, begun with nothing said on the trunk and on 1f59b4e3, have no word of it in the record. Loaded by the checkpoint, the orders and the acts, their logs are the same on both. No shipped scenario's file is in the diff. A settings file of before reads as "as the scenario says" (the builder's test, which passes here).
- **The maker** (TRIED in the browser). A file that says `always`, `by the cap` or even `Always` is shown as it is and saved again byte for byte.
- **(b) The words are true.** The cap still counts her, and two more whose captains are models (READ, `crews.switch`). When it takes hold: at a start and at a save's opening, never in a game in play (TRIED). The cost (TRIED, my machine, other work running): none 620 game seconds a second; four such ships by the cap 440; four kept in full 114. That is a fifth of the first and a quarter of the second, so "about a fifth" is fair.
- **(c) What the option does is not changed** (READ): `freesail/world/crews.py` is not in either diff.

## 444, the forms' side

- **(d) The record has what the forms gave** (TRIED), the three together, one alone, and a cap of none. The convoy begun at six within five miles was, on the trunk, played by its orders and its acts as the game of three. Now all three roads give the one game, and it is the same game the trunk played live. The new test fails on ce9ecded at the record, as its builder says.
- **(e) What the loader says of the remainder is true and plain, where it says it** (TRIED). The tender's day, begun with nothing said, opened under six within five miles and played on, its checkpoint taken away: "Its replay parted from the game as it was played between Morning watch (05:10), tick 600, and Morning watch (05:20), tick 1200", and "The save keeps a log of the Raven, crewed as a ship of her own in the game as it was played; its replay never crewed her: the game is not the one played." Both are so. It does not always say it: see the first below.

## FOR LATER (neither is these commits' doing)

- **The loader is silent the other way about** (TRIED; `replay.py`, `_missing_hulls`, looks one way only). The convoy begun with nothing said, opened under a cap of none, played on 900 s, its checkpoint gone: the replay crewed the Vengeur, whom the play never crewed, and had her about a tenth of a mile from where the play had her. The loader said nothing of any parting, our own log being the same. So the 444 report's "The loader says so" holds only where the save has a ship the replay has not, or a log it keeps differs. For package 138's builder.
- Where it does say it, it cannot tell the player why: that the save was opened under other settings than it was begun with. The opening is no act, as the report says.

## Tests run

`tests/test_harbour.py` and `tests/test_settings.py` whole on 1f59b4e3, slow ones in, two workers: 161 passed. On ce9ecded, 443's tests and the round trips: all passed.

## Not checked

Windows; the console's and the server's flags from a real command line (READ only); a real model at a station (the ships I timed had stand-ins); a save of 1f59b4e3 opened by an older build. When I last looked, the push check of 1f59b4e3 was still running.

The probes are in `reader/probes/p31`.
