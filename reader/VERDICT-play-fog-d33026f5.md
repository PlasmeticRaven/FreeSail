PASS. Package 153's fog signal and the three lines on be78ec4cc, d33026f59112d99a2360098b2beeb8dfba9af104. No must.

Python 3.11.18. `tests/test_signal_guns.py` passes here. Scripts: `reader/scripts/signalguns/` (`play.py`, `p2.py`, `fog.py`).

**The three lines, each closed by play**
1. *The shot drawn with an enemy near.* A frigate by night with the player in command, a French frigate seven cables off and seen, every gun secured with shot in it: no shot drawn, and "No gun fired for the signal (four guns): her guns are loaded with shot." The same for the cutter's fog signal with a French cutter seen at five cables, and at quarters with nobody by.
2. *The untrue two minutes.* Two signals ordered together with shot in the guns: one line, "about six minutes", by night and in fog.
3. *Guns loaded again before the signal is due.* None fires: "every gun of hers cast loose is loaded", and the *Harpy* hears nothing.

**The fog signal** ("six guns slow, and two minutes after two quick"; the cutter, the *Harpy* a mile off in fog, a cable's sight). Seconds from the order:

| The cutter's guns | Ready | She is told | The *Harpy* reads the whole signal |
|---|---|---|---|
| secured and empty | 121 | six guns made ready, about two minutes | 180 |
| secured, shot in them, no enemy seen | 361 | the shot drawn, about six minutes | 420 |
| cast loose and empty | at once | no more than the signal made | 60 |
| cast loose and loaded | none fired | told at 30: every gun cast loose is loaded | never |
| at quarters, secured, shot in them | none fired | told at 30: her guns are loaded with shot | not in her log |
| an enemy seen, secured, shot in them | none fired | the same | not in her log |
| an enemy seen, secured and empty | as the first row | as the first row | 240 |

- She reads it rightly each time: "to lie to on the starboard tack". In the rows with an enemy seen the sight is a mile, not a cable.
- An enemy 160 yards off in a cable's fog, whom the lookout has not seen, does not stop the shot being drawn. That is right: nobody aboard knows of her.
- **Two together in fog** (to heave to, and to tack): all eight guns and all three are fired, one line to the captain, both read rightly, at 180 with the guns empty and at 420 with shot in them.
- **A save** 70 seconds after two fog signals were ordered, the guns half made ready: checkpoint, replay and `until` each play on to the same log as the ship that was not saved, and the *Harpy* reads both at 180.

**A line each, none holding the hash:**
- The shot is out of all six guns from the first second of the six minutes. An enemy who comes in sight after that finds them empty, and the signal goes on. Beaten to quarters, cast loose and loaded, she had her round shot in again and the signal fired none, and said so.
- By night, guns found empty while an old signal still flies fire it late: the *Harpy* read one "four guns" twice, two minutes apart. It was so before.

**Not checked:** a fog signal from a ship of the line, or with a real model in command.
