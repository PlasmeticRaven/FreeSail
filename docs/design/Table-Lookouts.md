# Where each ship's lookout stands, and should (a table)

The view's builder, 25 December 2026, for the lead and the owner: carried fault 356 (nudge 523).
Nothing is built. The heights are the ship files' and the horizons the game's own reckoning.

## In a line

**Three ships want their lookout lowered, not seven: the smack and the two tartanes.** On the two
polacres a person could stand at the masthead after all, and on the two xebecs the difference is
0.3 m. I had said that nobody could stand at the tip on any of the seven; on the polacres that was
wrong.

![Four ships in profile, each at its own scale, with the lookout's eye as it is in red and as
proposed in blue: far lower on the tartane, a little lower on the smack, hardly lower on the xebec,
and the same on the polacre](pictures/package135-lookouts/where-four-lookouts-stand.webp)

## The seven, and what it costs each

The eye is 1.65 m above what the lookout stands on. Distances are in nautical miles, in clear
weather; where the weather shuts in nearer than that, nothing changes.

| Ship | The eye now | Should stand | The eye then | The sea's horizon | A sail 30 m high |
|---|---|---|---|---|---|
| tartane, coastguard tartane | 17.3 m | at the hounds, where the great yard is slung | 10.5 m | 8.7 to 6.7 | 20.0 to 18.1 |
| smack | 14.8 m | at the hounds, 33 ft above the deck | 12.5 m | 8.0 to 7.3 | 19.4 to 18.7 |
| xebec, merchant xebec | 18.5 m | on the main yard at its slings | 18.2 m | 8.9 to 8.9 | 20.4 to 20.3 |
| polacre | 29.5 m | at the masthead, on the rope ladder | the same | 11.3 | 22.7 |
| polacre of war | 29.8 m | the same | the same | 11.4 | 22.7 |

**Why, ship by ship:**

- **The polacres: a source.** Lescallier (1791, p. 371) and Steel (1794, POLACRE) both give the pole
  mast a rope ladder from its head down to the lower rigging.
- **The xebecs: judgement.** Their files give block masts with no top and no crosstrees, the yard
  slung 1.9 m under the head. I would leave them as they are: 0.07 of a mile is not worth a day
  moved.
- **The smack: judgement.** Mast and topmast are one stick, and the shrouds end at the hounds.
- **The tartanes: judgement, and the least sure.** Above the great yard the mast is 8 m of bare
  pole. But Lescallier (p. 377) has her shrouds hung from the head of the mast, and says that a
  galley's mast of the same kind had a cage behind its head, a sort of top. He gives the tartane
  none.

**That a lookout did go to the very top is on record.** The French order of 1802 (Audibert
Ramatuelle, article 118) has the man with the best sight at the end of the masts in fine weather. If
the masts are feared for, he comes down to the fore yard.

## The other nineteen

| Vessels | The eye now | Should stand |
|---|---|---|
| three-decker, seventy-four, sixty-four, razee, frigate, corvette | 50.0, 43.8, 40.2, 38.7, 35.9, 29.0 m | as now: the main topmast head |
| brig, merchant brig, bilander | 24.1, 24.1, 18.3 m | as now: the same |
| hermaphrodite brig, the two schooners, lugger, cutter | 30.0, 29.0, 24.9, 22.6 m | as now, by the owner's words; see below |
| the five boats | 1.9 to 2.1 m | as now: a man standing in her |

**The last five ships are a doubt I name and would leave.** Their main topmasts are light poles, and
I have found no crosstrees recorded at their heads. Of the hermaphrodite brig there is a witness:
Cobb (1841) tells of a man sent to the masthead who stood on the main crosstrees. That was at night
in a storm, with the upper mast housed, so it does not say where he stood in fine weather. By her
file that is about 23 m, against the 30 m of today.

## What step 2 would then be

- **Three ships: the smack and the two tartanes.** Every other ship keeps her height to the last
  figure.
- **How far she sees, and not how far she is seen.** Today one figure does three things. It is the
  lookout's eye, the height of her masthead as others raise it over the horizon
  (`ships.rig_height_m`), and the measure of her length in a fight (`combat/action.py`). Lowered
  plainly, it would also make a tartane harder to see. So the eye gets a figure of its own, and the
  other two keep theirs.
- **It reaches the game's own vessels too.** A tartane or a smack that the game sails looks out from
  the same height, so she would see a little less far.
- **By a search of the scenario files, one shipped scenario names any of the seven:**
  `smack-falmouth`. I have not counted the days and truths that would move; that is step 2's work.

**The question for the owner:** may the game's lookout on these three come down to the hounds, and
see a mile or two less in clear weather? If the tartanes seem too much, the smack can be done alone.

**Named and not asked for:** the game's lookout stands at one height in all weathers, where the
order of 1802 brings the man down in bad.