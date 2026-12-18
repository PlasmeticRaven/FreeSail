# The WebGL pilot: the model's pictures (f) and the seaway (h), on the owner's machine (6 December 2026)

Both were looked at on the coordinating machine, on the owner's own card (`ANGLE (NVIDIA, NVIDIA
GeForce RTX 4090 Direct3D11)`, a device pixel ratio of 1). The pilot's branch,
`claude/pkg-90-webgl-pilot`, is never to be merged. The scenarios and the launcher are scratch
files, never committed.

## 1. The model captain's picture at the pilot's standard (experiment (f), at 1368120a)

The frigate *Amazon* (`data/ships/frigate-36.yaml`) off Cartagena, seed 7, from
1805-06-14T16:30. The wind is N at 8 kn, and she heads E at 4 kn under plain sail. The British
brig-sloop *Wasp* starts a cable and a half on her starboard beam, and the merchant brig
*Two Brothers* to the northward. The game was served by
`python -m freesail.ui.pilot_ships --pilot-ships --scenario <file>`. The page was loaded at
`?picture=pilot&view=webgl&orbit=1&light=1&shadow=1&aback=1&coast=1&ships=1&flash=1&smoke=1&cloth=1`.

Each picture was taken with `FreeSailApp.picture("ship", facing)` from the page's console, and
posted to a small catcher on the same machine. The clock was held for each.

`pictures/1-model-pictures-day-dusk-night.jpg`: four of them side by side.
- **Day, 16:46:** from starboard, 48° from the bow, with the merchant brig small on the horizon.
- **Dusk, 19:51:** from the starboard beam.
- **Night, 21:56:** from the larboard quarter, her stern lantern lit (`hoist the top lights`).
- **Night, 4 s after her reef-topsails signal broke out** (the night book's four lights and a
  rocket): the lanterns at her three mastheads and her ensign staff, the rocket's stars falling
  at the frame's top.

**The times on this card:** 25 to 140 ms a picture at the default ×2, from the request to the
picture made. The viewer's software card took 650 to 950 ms for the same.

**Seen in them, sent to the viewer:**
- **Seen once:** the very first picture after the page loaded (tick 30, ×2) was drawn about
  twice too large, cropped to its top-left corner (`pictures/2-...`). The next pictures in the
  same pose were right (`pictures/3-...`). Two fresh reloads, one with the picture taken at
  once, did not bring it back.
- **The caption runs off the frame's right edge** at the quarter facings: pictures 1, 3 and 4 of
  the sheet (picture 1 taken from 48°, not 45°).
- **The rocket's burst sits at the frame's top edge,** over the caption and partly out of the
  frame.
- **The dusk picture at 19:51 reads as dark as the night at 21:56.**
- **The console's own caption** says "(to leeward)" for any facing while the live view is at its
  default. The tool's request sends its own words (`facing_words`), so a model's picture is not
  touched.
- **For the lead:** her ensign stays flying by night.

## 2. The seaway (experiment (h), at 8cdae525)

The same frigate and ships from 17:30, the wind raised to N 16 kn. A south-westerly gale's swell
was written into the sea's hourly record before the start by a scratch launcher, as the viewer's
own was. The sea served: "a confused sea, the swell from the south-westward", the wind sea
1.06 m at 4.1 s, the swell 2.06 m from 225° at 8.6 s. The page was at
`?view=webgl&light=1&ships=1&coast=1&orbit=1&sea=1&flash=1&smoke=1&cloth=1&shadow=1&aback=1`.
The owner played it directly.

`pictures/4-seaway-from-astern-heel-4-to-starboard.jpg`: her from right astern in the orbit, the
waves to the horizon, her heel 4° to starboard as she rolls.

**The owner's note**, verbatim (Part F, row V-g34):

> "Really good, I wish I more detail to say, but everything is striking me in how well it's
> working. Further rumination and testing will surely show problems, but for now, very very
> good."
