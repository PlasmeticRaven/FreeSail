# VERDICT 78: package 154's bundle's successor, my two musts, 63d103f9470b448d469400368f8e0f91cb48686f

**NOT YET, by the one must that is closed in part.** Must 2 is closed.

Python 3.11.18, Linux. Each try was made on this hash and on 888a5e5e9.

## Must 2, `take possession`: CLOSED

TRIED in my own scenes. Behind the head, in the fog and by night she is answered "Nothing in sight answers
to 'renard'", struck or not. With no name, she 0.7 of a mile off in a fog and struck unseen: "No ship has
struck to us within a boat's pull". As it clears she is told as struck.

## Must 1, `the enemy` and `the range`: CLOSED IN MY SCENES, OPEN FOR A SHIP HEARD OR SEEN BY HER LIGHT

In the three scenes of VERDICT-77 the reading is "a merchant brig." and no more, and the log and the reading
agree. But there she was past hearing, and showed no light. TRIED now:

| Engaged and out of sight | The lookout has | `the enemy`, `the range` |
|---|---|---|
| fog of a cable, 3 cables off | "a drum heard in the fog ... bearing N", no distance | "a frigate, 4.1 cables abeam to larboard", "4 cables" |
| the same, 4.5 and 9 cables | the same | "5.8 cables", "10.2 cables" |
| the same, 16 cables, unheard | nothing | "a frigate." (right) |
| night, 2 miles, a lantern I set in her | "a light abeam to larboard" | "a merchant brig, 24.5 cables abeam to larboard" |
| she strikes there | the same light | "struck", and the log at once: "The sail has struck her colours!" |

So in a fog fight, where the ships are near, the range is still told. And the bundle's sentence, that by
night beyond a mile she is not known to have struck, does not hold of a ship that shows a light. It is the
same on 888a5e5e9, where I did not try it.

`_estimate_m` (`freesail/api/action_readings.py`) takes any sighting of her, a sound or a light among them.
`has_of`, by which `known_struck` and `_watch_struck` go, calls her in sight by her light alone. A mend, in
words: the reading goes by her as a sail only, and that she has struck is known only of a ship whose hull is
seen.

## Does the commit open anything new?

Nothing found. TRIED: two frigates fought for 25 minutes, by day and by night within sight: the whole log is
the same, line for line, on both hashes (223 and 228 lines). In the same fight with a fog come down, the
lines part only as the commit says: what went and at whom, with no fall of shot, and no true name.

**Edge:** a ship that struck unseen is told, as she shows, as "The sail has struck her colours!" of one the
deck had called a brig or a frigate: the line comes before the look that finds her again.

## Tests

TRIED, the slow ones in: `test_hidden_not_told`, `test_each_her_own_sky`, `test_sight`, `test_prizes`,
`test_sail_by_name`, `test_sail_keys_ours`, `test_lookout`, `test_signal_guns`, `test_far_action`,
`test_hails`, `test_fight`: **488 passed, none failed, none skipped.**

Not checked: player B's must, the pinned days, Windows, a browser, the whole suite.
