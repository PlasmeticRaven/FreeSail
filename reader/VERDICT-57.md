# VERDICT-57: 188c69f7 (`claude/pkg-154-sight-across-land`): an observer's look, the successor of f9c2b7f3

**PASS on 188c69f7831f546687d5b741309042fd6910ce30. The must of VERDICT-55 is mended. One should, about `follow` and not `look at`.** Read 1 January 2027, Python 3.11.18, Linux, beside 4bf28458b, f9c2b7f36 and the trunk at 3b8de5d7b.

## 1. The looks (TRIED), beside a world where nobody looked
- **Lisbon, the Straits and Brest, for a minute:** the ships' wind is the unlooked world's a minute, six hours, twelve hours and a day after. So it is by an hour's looks at 8 30 W, 12 30 W, 15 30 W, 20 30 W and 45 N 20 W, while the eye is away and for three hours after.
- **Out, farther out, and home again:** the same at every step, to the last figure I print. The eye's own sky is that of its place.
- **Saves:** with the eye at 45 N 20 W, opened by checkpoint and by journal: the same log, ships and sky, and the two go on alike.
- **The square** I left to the builder's test, which passes.

## 2. A world with a ship of the player's (TRIED): nothing is changed
Two games under the climatology's weather, on 4bf28458b and on this hash, every minute's place, wind, sky, glass and every log written down: **the two files are the same to the byte.**
- At anchor in Carrick Road, the launch hoisted out and pulling away, then a brig-sloop, a cutter and our own ship followed in turn: 41 minutes, four ships' logs.
- Under way off the Lizard in 27 knots, the same two followed: 65 minutes.

## 3. THE SHOULD (TRIED): `follow` to a ship more than 900 km off. It is NOT as on the trunk
One ship off the Wolf, another at 45 N 19 W; the far one followed for two minutes, and let go.

| The near ship's (or our own) wind | after a minute | an hour | some hours |
|---|---|---|---|
| Observed world, nobody followed (the hash) | 334, 27 kn | 329, 28 kn | 317, 30 kn |
| The same, on the trunk, the far ship followed | untouched by it | untouched | untouched |
| 4bf28458b | 250, 24 kn | 255, 24 kn | 287, 24 kn |
| **this hash** | **250, 24 kn** | **263, 1 kn** | **275, 1 kn** |
| **A player's own frigate, this hash, the far ship followed** | **252, 24 kn** | 254, 27 kn | 263, 24 kn |
| The same, on the trunk | 346, 26 kn | 336, 30 kn | 319, 31 kn |

- **Why:** since 4bf28458b a followed ship's place on the plane is her true one, so the weather's centre goes to her, and the systems left behind are dropped. The trunk reads every followed hull as if she were near the start, which is wrong too, but drops nothing.
- **In an observed world it is a little worse here than on the parent:** the centre then stays with the ship nearest it, which is the far one, and nothing new is drawn about the near ship. She lay in one knot of wind for the seven hours I watched.
- **I hold it for no must:** it needs two ships of one game 900 km apart, and the follower's order. No scenario shipped that I know of has that. But "older design and not touched" is not so: the trunk does not do it. The same rule would mend it: the centre moves with a ship, and not with who is watched.

## 4. Tests
`test_pinned_sky.py` and `test_observer.py`, slow ones in: 39 passed. The new ones sail on after the look and hold every system and both ships' weather to the figure, which the old one did not.

**Not checked:** the twelve pinned days; a save of the trunk's observed world opened here; the whole suite.

Probes: `reader/probes/p59/` (`after.py`, `how.py`, `eye.py` again; `player.py`, `follow.py`, `pf.py` new).
