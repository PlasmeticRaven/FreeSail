**NOT YET: ONE MUST.** With a figure in a port's file, a ship whose plan is laid to seaward of a channel mark turns back for it. A mend is tried. It bites only where a file has the figure, and no file has one yet.

**The claim that nothing shipped moves is right.** Nine shipped days are the same, trunk beside stage: every ship's place at every minute, and every log.

Read: de87fd5f against the trunk be8fab3c, sailed on your stage 4ede30f8. Python 3.11.18, four cores, scratch copies. TRIED = I sailed or ran it. READ = I read it and reasoned. The figures were in copies of the ports' files, in a temporary folder. The ship is the schooner, 14 knots, seed 7, unless said. My scripts are in `reader/scripts/`, the names ending in 35.

## MUST

**M1. She turns back for a mark that is behind her. TRIED at Falmouth**, with the ruled mark (50.1424 N 5.0250 W) and 0.2 (`back35.py`). `freesail/world/captains.py`, `Planner.legs_for`.

| | today's file | mark and 0.2 |
|---|---|---|
| Weighs from the **outer road**, a mile seaward of the mark, bound for Brest, wind W | SSE, four miles off | shapes N by E, back into the harbour; still doing so 53 minutes on |
| Half a mile past the mark, new orders for Plymouth, wind NW | SSE | beats back to the mark in 24 minutes, a third of a mile from the Black Rock, and goes out again |
| The same, wind W | not sailed | turns N by W; 43 minutes on, two miles off and still trying |
| Past the mark, the player steers her for one minute, then `captain: carry on` | not sailed | turns NNW; still trying 46 minutes on |

- The last is the one that a player will meet. READ: the same comes after an order of the director's over the captain's head, when its time is out.
- The cause: a plan laid in the port's waters begins with the whole way to sea. Today every mark within two miles counts as reached at once, and that is what has carried her past those behind her.

*Mend, tried:* in `legs_for`, after the way to sea is laid, drop the first mark while it is a `channel` mark and she lies on the far side of it, towards the mark that follows:

```python
while len(legs) > 1 and legs[0].kind == "channel" and _behind(legs[0], legs[1], start):
    legs.pop(0)

def _behind(mark, after, at):
    onward, _ = bearing_and_distance(mark.position, after.position)
    here, _ = bearing_and_distance(mark.position, at)
    return abs(units.wrap_pi(math.radians(here - onward))) < math.pi / 2.0
```

All four scenes then go to sea, and twelve tests of the plans and the channel pass, the commit's own four among them. **Look at it with the chart session:** from her own berth it drops the first mark at eight ports of the 63 that have a channel mark. At four that mark is the berth itself or all but (Favignana, Havre, Palermo, San Fiorenzo), and it is a gain (carried fault 349). At St Malo it is 0.05 mile off. At **Toulon, Maddalena and Hyères** it is a real mark, 0.9, 1.6 and 4.8 miles off, and may be wanted.

## SHOULD

**S1. "Laid again at a point off" is held by no test. TRIED.** I took the call out of `_passage`, and the commit's four tests in `test_captains.py` pass. The function is tested, but not that anybody asks it. The builder's page says that each part taken out made a test fail.
And it is worth holding. Ten winds at Falmouth, with it and without:

| wind | with the rule | without |
|---|---|---|
| ENE, E | clear | **ashore** |
| NE | **ashore on the Black Rock** | clear |
| the other seven | the same | the same |

**S2. "Stands on until the road is clear" does nothing at 57 of the 96 ports with a way to sea. READ, and counted** (`g35.py`). It asks that the leg after the last mark is of the kind `out`, the outer road. Where the track names no outer road, as at Dartmouth and St Mary's, she turns at once. By the charts it matters now at two of them: Poole (Old Harry) and St Malo (Les Jardins), where the line from the last mark passes a charted danger within a cable. At none but Portsmouth is there a last mark with a foul line to an outer road, where the rule works. Falmouth will be the second. One rule for whatever follows the last mark would be simpler, and would hold everywhere.

**S3. A figure that is not a number is refused, but not by name. TRIED** (`b35.py`). `near` or `0,2` gives "could not convert string to float"; an empty value or a list gives "float() argument must be ...". No port, no track, no key. A chart-maker with 127 files will not know which. The older `least_m` does the same (READ).

## MAY

- **Y1. NE at Falmouth is ashore on this stage. TRIED**, from the builder's own berth, on the course 158, and on the file's 169. The builder's table has it clear with the figure, and aground without. I have it the other way about. The trunk's charts were taken in after that table was made, so I would sail the table again.
- **Y2. St Mary's, wind NNW, 0.4: ashore with the figure, clear without. TRIED.** The builder's one wind there had it mended.
- **Y3. The figure can be finer than her reckoning. TRIED.** She passes marks by her own account, which I saw a tenth of a mile out in a channel. At 0.05, as for Dartmouth, Poole, Palma and Ferrol, she goes by the mark's beam or not at all.
- **Y4. `in` and `to_sea` do not mean the same by "the marks".** Coming in, a figure replaces 0.4. Going out, it replaces two miles *and* makes her steer for marks that she never steered for. Where the track begins at the outer road, it falls on the marks beyond it: put into Falmouth's file *without* the new mark, it bids her pass within a fifth of a mile of 50 00 N 4 57 W, eight miles out. And where a track has one mark, or the road and one mark, it does nothing and nobody is told: 33 ports. A line when the file is read would serve for both.
- **Y5.** An unknown key beside it is refused with "a note says least_m and tide and reached_nm". It reads as if all three were wanted.

## What you asked

**1. Nothing shipped moves.** READ: with no figure no leg is ever a `channel`, and the only lines that run and differ are the reading of the figure itself and one that forgets a mark never set. TRIED, trunk beside stage, all the same: merchant-intent (26 hours), dispatches-falmouth, tender, the-faro, merchant-passage (14), prize-home, lugger-roscoff, gate-4c-day (12), convoy (10). In four of them the tracks of Falmouth, Plymouth, Brest or Morlaix were planned by; in four a ship weighed. In none did a crewed ship come to her anchor in port.

**2. With a figure.**
- *Falmouth out,* 13 winds. Clear in eight. Ashore in NE, ESE, S and SW: S and SW within a minute of today's time, before the mark can matter. SE: beating still after two and a half hours, as today.
- *Where she passes it,* she passes within 0.2 or abeam. **She never turned back for it on one passage out; she does on a new plan (M1).**
- *A mark to windward* (SE): she beats, is laid for it again some twenty times in two hours, and is no nearer than 0.56 mile. She does not circle for it. She does not give up either, and nothing says so. Beating out is your part (ii).
- *Dartmouth out,* 0.05, winds NNW, N, W, ENE: ashore in all within six minutes, before any course is shaped. The same without it.
- *St Mary's out,* 0.4: clear in NE; ashore in NNW, W and SSE.
- *Coming in,* the pilots ashore. Falmouth: winds W and S, passes the mark at 0.10 and 0.17 and goes in clear of the rock; E and N, she anchors, "the wind does not serve". Set to the east of the mark: she passes it abeam, and does not go back. Dartmouth: on the Blackstone or the mud before the first mark, with the figure or without. St Mary's: past the first mark in a west wind, then on the Woolpack; the other three winds ashore too soon to judge, or anchored.

**3. The three things.**
- No course while getting under way: taken out, a test fails.
- Laid again at a point off: **none fails** (S1).
- Standing on: taken out, a test fails; and so where she would stand on for ever.
- I took out four more: the course at `under way`, passing abeam, the figure coming in, and the last mark left alone. A test fails for each.

**4. The bounds.** TRIED, on both tracks. Refused, with the file, the track, the key and the bounds: 0, -0.2, 0.51, `true`, not-a-number, infinity, and any figure on `from_sea` or another track. Taken: 0.5, and `"0.2"` in quotes. An unknown key beside it: refused by its name. A word, an empty value, a list: S3.
*A save of the trunk* loaded here, by its checkpoint and by replay: merchant-intent at 45 minutes and dispatches-falmouth at 50, sailed 90 minutes on, are the trunk's own game, ship for ship and log for log. TRIED.

**5. More brittle?** Three places, all above. Two rules for "past the last mark" where one would do (S2). A plan that relied on the two miles without saying so (M1). And one key whose meaning turns on where the outer road stands in the list (Y4).

## Not checked

- A frigate or a cutter; other seeds; gusts; the pilot aboard with the conn, going out.
- A ship who wakes or falls asleep in the channel with a figure (your 370 is beside it).
- The commit's tests but those named; the other shipped days; the rest of the suite; Windows.
- Any real model, and any saved game of the owner's.
