# Verdict 47: the tip 24a6b20f (32d1f57f's delta and the struck colours), 26 December 2026

**NOT YET: two musts.** It takes the place of verdict 46, which was on 32d1f57f. The second must of that one (`test_flags.py`)
is mended here by the test's words; the first stands.

## MUST 1: standard case 13, worse than the trunk: struck, and nobody ever comes

`first-action`, the player's order "steer south" at one time and "strike the colours" at another (`taken.py`), the
trunk (0335b5bf) beside the tip:

| Order at, struck at | Trunk: taken by | Tip: taken by |
|---|---|---|
| 310 s, 500 s | 740 | 740 |
| 400 s, 700 s | 940 | 940 |
| **310 s, 700 s** | **2080** | **never, to 6100** |
| **310 s, 900 s** | **2220** | **never, to 6300** |
| 310 s, 1200 s | 2640 | 3960 |
| 0 s, 700 s | 940 | 1420 |
| 0 s, 900 s | 1140 | 2100 |
| 0 s, 1200 s | 1440 | 3120 |

In the rows that begin at 310 s and 400 s the two games are the same up to the striking, so the mend alone parts them. (In
those that begin at 0 s the trunk's rules captain has her still, by the first five minutes' old rule.)

WHY, by the 310 and 700 game: she heaves to as she should. The Renard is then to leeward of her, the wind west. Her captain renews the chase every three
minutes, and each time she goes full and by on the same starboard tack, heading 167, while the cutter bears WSW and
then west. She never goes about. At 1,300 s she is 1,983 metres off, at 6,000 s seven thousand, "taking possession" all the while. On the trunk the
cutter ran on to the southward and the Renard came up with her. So the mend is right in itself, and it uncovers an older fault in
the captor: she does not beat up to a ship that lies to windward. I TRIED NO MEND. The place is
`Captain._take_possession` and the chase it orders: for a mark that lies to, go about when the mark is abaft the beam to windward.

## MUST 2: a trunk game in which a reading was asked for below still parts by the replay

As in verdict 46: "go below", "what is the depth", saved on the trunk, in `encounter` and in `first-action`; the new ending
is in the replay's log and not in the game's, and the player is told it is "another game's". The words alone. The mend, tried on 32d1f57f, in
`prompt._elsewhere` after `walk = ...`: `if getattr(world, "begun_with", None) is None: walk = ""`. With it the
worlds of `test_flags` and of truth 7-373 (begun by no scenario) answer in the trunk's words, so both
tests' changes go back.

## SHOULD: the test of the older save's striking cannot fail

`test_a_save_from_before_strikes_as_it_was_played`: with the rule for older saves taken out (`if True:`), all nine tests pass. At 60 s
she has no head sail or topsail set, and "heave to" is refused ("No head sail is set to haul to windward ..."), rule or no rule.
Least mend: strike at 400 s; there the heaving to is taken. The other new test is good: with the mend out, it fails.

## What was asked

- **An older save, struck with the player on deck** (`strike.py`; trunk saves struck at 700 s and saved at 800 and at 2,000, one struck before he
  had the deck, one saved before the striking): all four the same by both roads, and on to 3,000 s. The tip's own four: the same.
- **An enemy that strikes to us.** The Renard, her own captain in command: she heaves to, on the trunk and here alike, and is
  taken. With her captain standing aside: on the trunk she sails on at 4 to 5 knots; here she
  heaves to. SO: this mend touches a struck ship that sails on only where her deck is not her rules captain's. If fault
  489's cutter had her own captain, or was asleep far off (another captain's code, not changed), it does not touch it. I have not seen that
  fault's game.
- **Struck in the midst of a tack:** she finishes, heaves to, and is taken.
- **The parts of 32d1f57f:** as in verdict 46: the opening line, the word and the older saves' rules are right.

EDGE: where the heaving to is refused (no head sail or topsail set), it is not tried again (`struck_lying_to` is marked first): she sails
on. The rules captain's own road had that before.

## What ran, and what did not

`test_told_whoever_has_the_deck.py`, run only with a plant in: eight of nine pass with the mend out, nine with the older saves' rule out. NOT run on this tip: any other test file, ruff, the page. The two plants above, and
the four of verdict 46 on 32d1f57f.
