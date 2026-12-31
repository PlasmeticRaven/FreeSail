# NOTE: how fast and how steadily she is drawn to roll

31 December 2026. The trunk's code (be78f8265) and 8d83fdec beside it, Python 3.11, headless Chromium. Measured from the drawn angle, twenty a second; three draws of the sea for each figure. Nothing built.

## The answer for the owner
**The eye is right: in a calm and in an ordinary sea she is drawn rolling much too fast for her size.** The game's own figure for the frigate's roll is 8.2 seconds from one side to the same side again. The picture swings her in about 3.2 seconds in the calm, 4 in a one-metre sea, 4.5 in a metre and a half, and 7 in a gale. Only the gale is near her own.

**And the game's speed multiplies it.** The page rolls her on the game's clock. Played at 10x, she goes side to side and back in 0.3 seconds of real time; at 60x faster than the page can draw, which looks like shaking. I do not know what speed the owner was playing at.

**8d83fdec makes the calm's roll smaller, and hardly slower:** a third of the size, 3.4 seconds for 3.2. It does cure one thing whole: where the ripples cross the swell, the trunk shakes her about once a second, and that is gone.

**On the game against the picture:** the game's single figure is not a claim that every roll is alike. It stands for her heavier rolls. The picture is right that rolls vary; it is wrong in how quick they are.

## 1. The period
**What the engine holds.** A natural period from her beam and her stability, 2 pi (0.40 beam) / sqrt(g GM) (`freesail/physics/motion.py:165`):

| Ship | Beam, m | GM, m | Period, s |
|---|---|---|---|
| 36-gun frigate | 11.7 | 1.30 | 8.2 |
| seventy-four | 14.25 | 1.36 | 9.8 |
| brig | 8.6 | 0.95 | 7.1 |
| cutter | 5.8 | 1.10 | 4.4 |

The engine uses it for one thing: how far a sea of a given period rolls her (`motion.py:273`). It then keeps only the size. The motion words, the guns' "on the roll" and the hands aloft all read the size and none reads the period. The period is served to the page.

**What the page draws,** side to the same side, seconds, over two minutes (range over three draws of the sea):

| Sea | | Frigate, trunk | Frigate, 8d83fdec | 74, trunk | Brig, trunk | Cutter, trunk |
|---|---|---|---|---|---|---|
| *her own period* | | *8.2* | *8.2* | *9.8* | *7.1* | *4.4* |
| the owner's calm | beam on | 3.2 | 3.3-3.4 | 3.2 | 3.2 | 3.2-3.3 |
| | head on | 2.7-2.9 | 2.9-3.1 | 2.7-2.9 | 2.7-2.9 | 2.7-2.9 |
| 1 m wind sea | beam on | 3.3-4.3 | 4.5-5.3 | 3.2-4.3 | 3.6-4.5 | 3.7-4.0 |
| | head on | 2.3-2.4 | 3.0-3.1 | 2.3-2.4 | 2.3-2.5 | 2.5-2.8 |
| 1.5 m, swell 1.2 m | beam on | 3.9-4.8 | 5.4-6.1 | 3.9-4.8 | 4.3-4.6 | 3.8-4.5 |
| | head on | 3.0-3.1 | 3.6-3.9 | 2.9-3.1 | 3.1-3.3 | 3.4-3.7 |
| gale, 5 m, swell 2 m | beam on | 6.9-7.9 | 6.9-8.0 | 7.3-8.0 | 6.1-6.9 | 4.7-5.5 |
| | head on | 6.2-6.9 | 6.2-7.3 | 6.8-7.9 | 5.6-6.8 | 4.6-4.9 |

**Whose period is it? The passing waves', as she meets them.** Each drawn wave gives her a swing at its own meeting period, and her roll is their sum (`client/shipgl.js`, `responseOf` and `motionAt`). Her own period only sets how strongly each wave counts. That is why a frigate, a seventy-four and a cutter roll at the same 3.2 seconds in the calm. It is also why she cannot find her own period in a small sea: the longest wave drawn has a period a quarter longer than the sea's main one, so in a 1 m sea none comes near 8 seconds.

**At the page itself** (`tender.yaml`, at anchor, own period 8.2 s), in real seconds: 2.9 at 1x, 0.30 at 10x, 0.11 at 60x, where some 26 pictures a second cannot follow the swing. The last is no true period, only what reaches the eye.

## 2. "Constantly"
**The drawn roll does grow and die away.** Her greatest angle in each 12 seconds, the frigate beam on, over twenty minutes, one draw:

| Sea | Most | Middle | Least | A group about every |
|---|---|---|---|---|
| the owner's calm | 0.72 | 0.42 | 0.10 | 44 s |
| 1 m wind sea | 3.46 | 2.18 | 0.85 | 35 s |
| 1.5 m, swell 1.2 m | 5.99 | 3.90 | 1.49 | 43 s |
| gale | 28.9 | 16.0 | 4.5 | 44 s |

So there are groups and lulls, but no rest: in a 1 m sea she is hardly ever under a third of her most. At 10x a group and its lull pass in four or five seconds.

**The engine has none of this.** It holds one size, moved toward what the sea gives with a time constant of 90 seconds, and no swing, moment or lull. In a steady sea on a steady heading it stands still.

## 3. "Jittered rapidly in the very calm sea"
The calm has two sets of waves: a "swell" 0.27 m high in waves 12 to 18 m long, and ripples of a centimetre. What she follows depends on how they lie (the frigate, trunk):

| In the calm | Trunk | 8d83fdec |
|---|---|---|
| swell and ripples from nearly the same side, on her beam (the page draws the swell alone) | 0.65 degrees every 3.2 s | 0.21 degrees every 3.4 s |
| swell on her beam, ripples ahead | about the same, every 3.1 s | every 3.3 s |
| **swell astern, ripples on her beam** | **about 0.2 degrees every 1.0 s** | 0.03 degrees every 3.6 s |

**So the owner's words are exact: in the last case she follows the tiny waves themselves,** ripples well under a metre long, once a second. Six tenths of her roll there is one such ripple. 8d83fdec takes that away altogether, and there it does change the period, by leaving only the longer waves.

She is not quite without inertia. Her own period cuts each short wave's effect to about a sixth. But it cuts the size alone and never slows the swing, so she keeps time with every wave. 8d83fdec cuts the size again; it slows the swing only where ripples were driving it.

**Where the 3 seconds comes from: the engine's sea.** It works a swell's period from the swell's present height, 6 seconds times the root of it (`freesail/world/sea.py:90`), so as a swell dies it also quickens: 8.5 seconds at 2 m, 3.1 at 0.27 m.

## 4. Would her inertia allow it?
**By the game's figures:** the frigate's own roll is 8.2 seconds. To swing her in 3.2, the sea must push about five and a half times as hard as she rights herself at that angle, (8.24 / 3.2) squared less one. The engine finds that push by taking the slope of a wave 15 m long as if it tilted her whole beam of 11.7 m at once.

**By my own reckoning, from no book:**
- A ship pushed steadily by short waves does move at their time and not her own, but very little. Left alone, or in a mixed sea with some waves near her own period, she rolls near her own period. So "a ship rolls at her own period whatever the waves" is nearly right for a mixed sea and not a law.
- A wave 15 m long lifts both sides of an 11.7 m beam together and can hardly tilt her. So 0.65 degrees every 3.2 seconds is not believable for a frigate. 0.2 is nearer, and in life the eye would see almost nothing.
- A real old swell keeps its long period as it sinks. In a calm after a blow I would expect a slow, small roll near 8 seconds, not a quick one.
- In the 1 m and 1.5 m seas, 4 to 5 seconds is too quick for a frigate; in the gale 7 to 8 is right. For the cutter, whose own period is 4.4, the picture is about right in most seas.

**One line, not built:** to make her swing at her own period, draw the roll as a few swings close about `roll_period_s`, beating together for the groups and lulls and sized to the engine's roll, and leave the passing waves to the water. The cost: her roll would no longer keep time with the waves seen beside her.

**Not checked:** a scenario played for hours, other ships in sight, the view from her deck, any browser but Chromium. The owner's calm is made from its figures (0.27 m, 3.13 s), not from the owner's save.

Probes: `reader/probes/p47/`.
