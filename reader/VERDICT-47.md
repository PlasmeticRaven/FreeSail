# Verdict 47: the tow off the ground, the successor (carried fault 630), its figures, at a1cb85815: PASS

No must. On the delta from 712c8c940, for the figures and the line in the physics. OBSERVED means I ran it and saw it; READ means read from the code. The trunk is f96d78994.

## The line in `physics/integrate.py`, plainly

**(i) The lead's reading is right: no equation of the ship is changed.** What is new is where an outside force is made fast.
- *With the flag absent every result is the trunk's.* READ: the lever is then 1.0, and the figure multiplied by it is itself. OBSERVED: a frigate and a cutter towed afloat in an air, on four bearings, 1,800 seconds each: place, way, turn and heading the same **to the last bit** on both trees.
- *The flag is set only by the tow off the ground.* READ: `boats.py` writes it in two places, both only for a tow begun while she is aground, where the way lies abaft her beam. **But it is not dropped as she floats:** it stays for the ten minutes that her people tow her clear. So for that time it does act on a ship afloat, as it is meant to. Then the line goes to her stem.

**(ii) The stern's lever is right in sign and in size.** OBSERVED: 500 newtons to starboard, a second, on a frigate lying still: made fast at the stem her head goes to starboard, at the stern to larboard, by the same amount to five figures, and her way sideways is the same. Half her length is the hawse's figure turned about; a line from a stern port is made fast there, within a few feet.

**(iii) Nothing else that her motion is reckoned by is changed.** READ: that is the only file under `physics/` in the commit, and the only line of code in it. `resistance`, `sway_damping`, `surge_mass` and `sway_mass` are called and never written to. She is moved over the ground by `ground.py`, as she was already.

## The stream

**Right in kind and in size.** OBSERVED, by the hull's own figures, on the frigate: a knot on her side is 21.7 kN, forty-three launches; half a knot 5.4; a knot end on 0.7, more than one launch. So a boat holds her against a stream only end on, and only a little one. The signs are right (READ): held by the ground, the stream's way past her is her own turned about.

**My scene, Falmouth's stream turned about.** OBSERVED. It was "towed off, and afloat again" and seven strikes more. Now the boat "lies on her oars and does not draw her: the stream or the next bank would have her on the ground again", and she floats by herself at 26.9 minutes, as alone, with the one strike she has alone. As the stream really runs there: off in 6.2 minutes for 24.9, and no strike after.

## My three shoulds: closed

1. The stream: above.
2. The jolly boat draws her the slower: 7.2 minutes for the launch's 6.2, where they were alike (OBSERVED).
3. The boat's pull along the kedge's cables: only what of it lies along them is counted (READ).

## Does it ever bring her off where she should hold, or keep her?

**No, in all I tried.** OBSERVED: 24 places of my own at random on Falmouth's banks, five ships, four headings, airs to three knots, the flood making:

| sooner | the same | later | left aground | refused |
|---|---|---|---|---|
| 16, by 4 to 26 minutes | 4 | 0 | 0 | 4 |

After she was off she struck again no more often than alone, and in two places less. Against eight knots of wind, and on the ebb, no gain. Against five it does now take her off, where it did not before: it finds another way, and one that the wind does not stop.

## An edge

The line can speak too soon: a cutter and a lugger whose boat "does not draw her", and who were "to float by herself", were in the end "towed off by her boat".

**What ran:** `test_ground.py` and `test_tow.py`, slow ones too, 31 passed. Not the play, nor the sunk ship's boats. The scripts are in `reader/tow-off-47/`.
