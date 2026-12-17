# The owner's further notes of play, 17 December 2026

The owner played on from 10 to 16 December, in the local play folder built from the WebGL pilot, and on 17 December handed the lead the notes file grown from thirty-five notes to fifty-three, with eleven new saved games beside the ten already held: a cutter out of L'Orient to Santander, a seventy-four against a sixty-four, two saves of a frigate's cruise, the merchant schooner aground at Scilly, a cutter under a model captain, two saves of the *Robert Dawley* (one stuck, one at her voyage's end), a second three-decker encounter, a boarding action in the *Prince de Neufchatel*, and a privateer schooner anchored at Roscoff. **The saves are not committed:** a downloaded save is kept with the lead and read only as data or through the game's own loader.

- Notes 1 to 35 are word for word those of 10 December and are in `docs/playtests/2026-12-10-owner-notes-and-saves/README.md`, with their triage beside them. Notes 36 to 53, below, are new and are the owner's, word for word.
- The lead's reader was put on the new notes and saves the same day; its triage will be committed beside this file as `TRIAGE.md` when it is in. Until then nothing below has been placed in a package.
- What becomes of each note (its package, or where it is carried) will be in `docs/dev/M7-WorkPackages.md` and `docs/dev/CarriedForward-M7.md`.

## The owner's notes 36 to 53

    36. First turn after handover with local model processes particularly slowly. Could be a quirk of my particular setup, but worth a look.
    37. Director's truth call serves every port's price regardless of argument, heavy on sample size. Director needs good tools for observing the world freely and efficiently. Follow any ship, get chart views arbitrarily showing full truth, constrained truth calls within range of followed ship or arbitrary point.
    38. Drafted books on the cutter do not appear in ship's papers, could be artifact of the specific scenario config I played, or a real fault.
    39. Stern chasers, and moving guns to empty ports.
    40. Rules-based captains/ships to use their staysails between the masts (currently it seems they basically don't)
    41. The small arms can be served out, but cannot be stowed and the small-arms men stood down.
    42. Say to the captain aboard a ship with a captain stationed by the director did not wake the captain, despite the order being accepted properly. (m8-frigate-cruise)
    43. More specific wording for lights: not just "a light", but some idea of what it is. A shore light or lighthouse might be distinguishable from a small lantern, or whatever the light actually is.
    44. Some baselines for stations being woken: on every notable event by default for stations besides director, only toggled off with a warning to keep it on unless absolutely sure of nothing happening. Guns being fired anywhere in sight or perception a notable event. A signal being read a notable event.
    45. Captains at far detail seem to sleep forever when turned in below, asleep until called.
    46. Ability to lay out, heave short, and weigh the kedge multiple times while aground. Ability to drop anchor while aground to use kedge + small bower to warp, for example. Towing while aground.
    47. Send the boat ashore with *person's name* using a director-seated station and a person made in the scenario has them stuck in the boat upon return.
    48. A click on the chart should give the coordinates at the clicked point, as well as the charted depth if known (for future charts with uncharted depths). The model might request the same.
    49. Models tend to see a square sail shaking transiently during full and by, and overreact, losing ability to point to windward and truly stay full and by. Perhaps needs a clamp on sensitivity of reporting that a sail is shaking in the readings, or some other, more elegant solution.
    50. Claude Code CLI compatibility, especially for more flexible seating than the desktop app, which requires the config to be edited and the app restarted to add or remove seats, currently?
    51. Is the game clock and in-game time implicitly a chronometer? Is this a design gap worth addressing?
    52. Enemy/out of sight station information to be hidden by default.
    53. News will be an important feature for the world. News is a valuable commodity, and should travel and be traded, and used by the world and the director for the spread of information. This relies on a clean control of the information without leaking where it is not actually perceptible or known.
