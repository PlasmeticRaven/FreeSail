# Where each ship's lookout stands, and should (a table)

The view's builder, 25 December 2026, for the lead and the owner: carried fault 356 (nudges 523 and
535). Nothing is built. The heights are the ship files' and the horizons the game's own reckoning.

## In a line

By the owner's word the lookout stands where a person truly could, on the given ship, and the
horizon comes down with it. **By that rule ten hulls come down, not three,** the schooners by far
the most. Sixteen shipped scenarios sail one of the ten.

![Eight ships in profile, each at its own scale, with the lookout's eye as it is in red and as
proposed in blue: the tartane, the xebec, the smack and the polacre; the cutter, the schooner, the
hermaphrodite brig and the lugger](pictures/package135-lookouts/where-the-lookouts-stand.webp)

## The rule

The lookout stands on the highest thing aboard her that a source, her own plan or her build gives a
person to stand on. The eye is 1.65 m above it. Where nothing of the kind is on record above the
place it is now, it does not move.

## The ten that come down

In nautical miles, by the earth's curve alone. **The game's weather shuts in nearer:** see "What a
player would notice", below.

| Ship | The eye | The sea's horizon | A sail 30 m high | Should stand on | Rests on |
|---|---|---|---|---|---|
| the two schooners | 29.0 to 18.5 m | 11.2 to 8.9 | 22.6 to 20.3 | the main crosstrees | a witness of a like mast |
| tartane, coastguard tartane | 17.3 to 10.5 m | 8.6 to 6.7 | 20.0 to 18.1 | the great yard's slings, at the hounds | judgement |
| lugger | 24.9 to 19.8 m | 10.4 to 9.3 | 21.8 to 20.6 | her main lower masthead | judgement |
| cutter | 22.6 to 18.6 m | 9.9 to 9.0 | 21.3 to 20.4 | the crosstrees, on the lower cap | a source |
| hermaphrodite brig | 30.0 to 26.2 m | 11.4 to 10.7 | 22.8 to 22.0 | the fore topmast crosstrees | her own plan |
| smack | 14.8 to 12.5 m | 8.0 to 7.3 | 19.4 to 18.7 | the hounds, 33 ft above the deck | judgement |
| the two xebecs | 18.5 to 18.2 m | 9.0 to 8.9 | 20.3 to 20.3 | the main yard's slings | judgement |

**What the sources bear:**

- **The cutter.** Steel (1794) gives some cutters crosstrees and a cap with a topmast above, which
  is how her file is built. Fincham (1843) lets a cutter's crosstrees down upon the cap itself.
  Above them is a light topmast with no crosstrees on record.
- **The schooners.** The eye now is at the very tip of the main topmast, a bare pole. Steel fixes a
  schooner's topmasts in iron rings, abaft the lower mastheads. Cobb (1841) sailed in a vessel
  whose main mast was rigged as a schooner's, with the crosstrees "the first landing place", and
  there the man sent to the masthead stood.
- **The hermaphrodite brig.** That vessel is hers. Cobb's man was on her main crosstrees, but at
  night, in a storm, with the upper mast housed: that would be 23.4 m. Her fore mast is a brig's,
  and her plan shows crosstrees at the fore topmast head. They are the higher, so I take them.
- **The lugger.** Steel fixes her topmasts as a schooner's, and by her file they are struck in a
  breeze. No source names a place to stand on, so I set the eye level with the lower masthead.
- **The smack.** Mast and topmast are one stick, and the shrouds end at the hounds.
- **The tartanes.** Above the great yard there is 8 m of bare pole. But Lescallier (1791) hangs her
  shrouds from the head of the mast, so a man may have got higher. The least sure of the ten.
- **The xebecs.** Block mastheads, with the yard slung 1.9 m under the head. Falconer (1780, YARD)
  has the men climb a lateen yard by its woldings, so it did bear them.

## The sixteen that stay

- **The two polacres,** 29.5 and 29.8 m: Lescallier and Steel both give the pole mast a rope ladder
  from its head down to the lower rigging.
- **Nine square-rigged ships:** the three-decker, the seventy-four, the sixty-four, the razee, the
  frigate, the corvette, the brig, the merchant brig and the bilander. The main topmast head, with
  crosstrees under it.
- **The five boats:** a man standing in her.

## What it would touch

- **The eye gets a figure of its own.** Today one figure is also how tall she is seen from afar
  (`ships.rig_height_m`) and the measure of her length in a fight (`combat/action.py`). Those two
  stay as they are, on every ship.
- **The deck view's masthead and the game's lookout read that one figure,** so that they cannot
  part.
- **The game's own ships of these hulls** look out from it too.
- **Sixteen scenarios start the player in one of the ten.** In the cutter: `biscay-north`,
  `biscay-south`, `dispatches-falmouth`, `first-action`, `leak`, `merchant-cutter`. In the schooner:
  `directed-passage`, `falmouth-to-corunna`, `gate-5b-passage-schooner`, `madeira`,
  `merchant-intent`, `merchant-passage`, `merchant-schooner-plymouth`, `portugal`. And
  `lugger-roscoff` and `smack-falmouth`.
- **Seven more name a cutter or a schooner among the other ships:** `convoy-six`, `encounter`,
  `merchant-brig`, `merchant-ship`, `naval-cruise`, `squadron`, `tender`.
- **Seven pinned days move,** listed below, by the figure they record and nothing else. No height is
  written yet.

## What a player would notice

**Hardly anything, and I had told the owner otherwise.** I gave the loss by the earth's curve alone,
two miles and a quarter for the schooners. But the game's clearest weather lets a sail be seen 12
miles off and no farther (`weather.VISIBILITY_NM`), and from every one of the lower heights the
lowest-rigged ship is still over the horizon at 14.

- **A sail is sighted no later** in any weather, from any of the ten.
- **No light of 1805** is seen less far.
- **A mountain over 300 m** is the one thing seen past 12 miles by day, in clear weather.
  It is raised later by the whole loss: 2.3 miles from the schooners, 1.9 from the tartanes, 1.1
  from the lugger, 0.9 from the cutter, 0.7 from the hermaphrodite brig and the smack, 0.1 from the
  xebecs. The chart has 103.
- **The lowest of the land,** a river's mouth or a flat point: 13 to 70 of the chart's 1,087 lower
  marks, by as much at most.
- **Three scenarios have no weather of their own,** all three the cutter's: `dispatches-falmouth`,
  `first-action` and `leak`. There a sail 30 m high is sighted 0.9 of a mile nearer.

## The pinned days that move

The ten figures were tried on a copy, never committed, over the 3,443 tests that sail one of the ten
hulls or read a lookout's height. **Every day that moves is the topsail schooner's,** her eye 18.5 m
for 29.0. The cutter's, the smack's, the lugger's, the tartanes' and the xebecs' days are the same
to the last line.

| The day | Its log's digest, old | New |
|---|---|---|
| truth 77, the merchant half: the passage from Falmouth to Brest | df9e0d2e3f011897 | 1edf29d6e3a20eea |
| the merchant passage at seed 7, its own constants | the same day | the same |
| truth 78: the fake captain commands that passage | 9ab5c2beb3aca2a3 | 4467d8a4be167100 |
| the merchant hauls off from a privateer and waits in the road | 71086bd222bea759 | 0bb23d30df7536eb |
| in thick weather near the land the merchant runs for the road | 4603ff694a4b1e21 | 52de7a4b87e05d48 |
| the schooner on an intent alone at seed 7 | 22afe7363d153f4c | 365637e2ca38510c |
| the schooner with her octant, the log every two hours | 3180be129f92d576 | 1b24525ac789c6e2 |

- **What is different, in words: nothing is sighted later in any of the seven.** Each sighting
  records the height of the eye beside it, 18.5 for 29.0, and that figure is in the digest. With the
  old figure in that one record and the new height everywhere else, all of them give their old
  digests. The passage was also laid side by side: the same 3,157 lines, at the same moments, in the
  same words.
- **One more pin is the height itself,** in `tests/test_lookout.py`: it moves by design.
- **Not tried:** truth 7-779's second half and a hull laid up at her anchor, two very long days.
- **One failed on both trees,** truth 7-159, a floor on the pace that this machine is too slow for.

## The owner's answer

"Yes, all ten" (25 December, V-g66), given on this table and its picture. The owner had been told
that the schooners lose the most, two miles and a quarter, and rest on one witness of a like mast.

**Named and not in it:** the French order of 1802 (Audibert Ramatuelle, article 118) has the lookout
at the end of the masts in fine weather and brings the man down to the fore yard when the masts are
feared for. The game's lookout keeps one height in all weathers.
