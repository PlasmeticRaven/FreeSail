# VERDICT-55: f9c2b7f3 (`claude/pkg-154-sight-across-land`): an observer's eye and the weather

**NOT YET on f9c2b7f36ef270989b292026c6a507f6fc138be6: one must, in worlds of an observer alone.** Near looks are mended and right. A far look now destroys the weather, which its base does not. Read 1 January 2027, Python 3.11.18, Linux, beside its parent 4bf28458b.

## THE MUST (TRIED on both): one minute's look at Lisbon changes the Channel's weather for half a day

An observed world with the climatology's weather, two ships in the Channel. The eye looks elsewhere for one minute and comes back. The wind of the ships after it:

| The look | After a minute | 6 h | 12 h | a day |
|---|---|---|---|---|
| none; or off Brest | 345, 25 kn | 317, 31 kn | 319, 16 kn | 113, 5 kn |
| Lisbon, or the Straits, on the parent | the same | the same | the same | the same |
| **Lisbon, or the Straits, on the hash** | **246, 20 kn** | **280, 17 kn** | **313, 12 kn** | 112, 5 kn |

- **The worst I met:** an hour's look at 45 N 20 W. All four of the weather's systems were dropped, and both ships lay in 1 knot of wind for the three hours I watched after the eye was back.
- **Why:** with the easting, the eye now carries the weather's centre with it (`World._observe_weather` calls `systems.locate`, `weather.py:1046`). A system left more than 900 km behind that centre is dropped for good (`_advance_seeded`), and another is drawn only when its time comes.
- **How far:** looks of 240 and 530 km lost nothing in an hour; one of 740 km lost one system of four.
- **The cause is proved:** in a scratch copy I kept an observer's eye from calling `locate`. The looks at Lisbon and the Straits then change nothing. That is a proof and not a mend: whoever mends it must say whose place the next system is drawn about.
- **How narrow:** it needs a world with no ship of the player's and unpinned weather. The one such scenario shipped pins its wind. If that makes it an edge, that is the lead's to rule; I call it a must because the hash's own words are "an observer's eye moves no ship's weather", and its parent does better here once the eye is back.

## What is right (TRIED)
- **Near looks:** on the parent an hour's look at 8 30 W turned the ships' wind from 334, 28 kn to 6, 42 kn while the eye was away. On the hash it stays within a degree and a knot of what it is when the eye comes back.
- **The sky shown is the eye's own place's:** the wind and the sky served agree with the systems' at that place, to 7 degrees and a knot and a half two minutes after the look. On the parent they stayed the start's.
- **Saves:** a world with the eye far off, opened by its checkpoint and by its journal alone: the same log, ships' wind and sky, and the two go on alike for half an hour.
- **What else reads the easting (READ):** in an observer's world only the weather, the glass and the director's weather orders (how near a system is). No log, chart or reckoning does.

**Tests:** `test_pinned_sky.py` and `test_observer.py`, slow ones in: 34 passed and none failed, the last of 35 still running as this was pushed. The new one on the eye asks where a place lies on the plane, for one look of three hundred miles, and sails no minute after it, so it does not meet the must.

**Not checked:** the trunk itself (the parent is above it), a directed observed game, the regimes, the whole suite.

Probes: `reader/probes/p59/`.
