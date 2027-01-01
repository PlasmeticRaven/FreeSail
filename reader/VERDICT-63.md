# VERDICT-63: f3969c80, a boat in a sea she cannot live in (carried faults 222 and 584)

`claude/ships-scratch-boat-sea-3`, read above 026f9b99. 1 January 2027, Python 3.11.18, Linux.

**I passed f3969c803cd5f8b720d4776fbaac37db8d5d8a2d with four shoulds, and that was too kind: the play reader has two musts on it which I did not find** (a captain lost with a swamped boat is dead in name only: the command unsaid and to the wrong officer, a seated captain neither released nor told; and `take possession` sends a prize crew across in a sea that refuses `send the boat`). My first should is the edge of the first. What follows is what I tried, and stands for that alone.

## 1. The ordinary road (TRIED, the wind's own sea and nobody setting it)
A cutter in 24 knots, the player in her boat of fifteen feet, the sea getting up past the limit by itself:
- **Told** once, in the minute the sea passes two metres and a half, to the boat and to the ship, each in its own words. **Swamped** six hundred ticks after to the second. The view goes back to the ship, `go to the boat` is refused ("swamped on the 12th"), and the next officer has the command.
- **Saved while she is caught out, and again after:** the checkpoint, the journal alone, the transcript and the acts each give the same log; the four saves from inside the ten minutes, played on, lose her at the same tick.
- **On the parent** the same boat lay an hour in a heavy sea and nothing was said. That save opened here by its checkpoint: told in the next minute, lost ten after. By its journal it parts at the order refused now, and says so.
- **A sea standing at the limit** (19.3 and 19.8 knots, gusty, a day): no telling and untelling. In one she is never told; in the other told once after sixteen hours, and lost.
- **A port's water** (Falmouth's two miles, a very heavy sea, the boat moved by my hand): in, nothing; out, told; in again, "out of the worst of it"; out again, told again with a fresh ten minutes, and lost.

## 2. Refused, and not (TRIED)
- **From a ship that swims:** the launch and the jolly boat refused in a very heavy sea, and `send the boat to` another ship, for the frigate and the cutter. In a heavy one the frigate's launch and her jolly boat of twenty feet both go.
- **From one that has gone down:** nobody refused; told at the next minute, lost ten after, and the game goes on.
- **On an errand as the sea gets up:** she comes home as she would have; the rule is for a boat manned as a vessel. Towing her ship: told in the ship, and lost ten minutes after.
- **The two places a boat's length is kept** (her ship's file, her own hull) fall on the same side of twenty feet for every boat of every ship.

## 3. Served and drawn (TRIED at the page)
The warning and the loss stand in the log in red, once each. After the loss the ship is drawn again and the served boat is "lost". The lookout has "The boat ... is out of sight" within the minute; until then her mark stands where she was. No page error.

**Stand-in seats** in a consort's launch and on her deck: both woken at the warning and at the loss, each by its own line; the lost captain's is asked nothing after that.

## 4. THE SHOULDS
1. **The player lost in the boat is not told so.** The page's last word is "The Sherbourne's boat swamped in a heavy sea; her people lost into the water." The line that names him ("Mr Bowen lost with her") is in the ship's log and never reaches the page, because the page follows the ship again only after it is said. The player is Mr Pearce from then, and nothing says that either. `_lost_with_her` names them in her own log only where the ship is gone; naming them always would mend the half of it.
2. **From a ship that has gone down she is told to go back to her:** "'Come alongside' has her hoisted in", and in the ship "Run down to her, and have her alongside and hoisted in". It is the road the owner's rider is for. And it works: `come alongside` has the launch hoisted into the foundered frigate, and her people safe there from the sea. That she can be is the trunk's; the advice is new.
3. **The primer's new sentence says more than is so:** "No boat is hoisted out or sent to another ship in such a sea while her ship swims." `lay out the kedge` in a very heavy sea has the launch hoisted out, away with the kedge, and home in thirteen minutes.
4. **One boat lost is every boat lost.** The launch swamped, `go to the jolly boat` answers "The jolly boat is lost: swamped on the 12th". A boat cut adrift does the same already; but no sea had ever taken one, so it will be met now, and worst from a ship going down with five boats left.

**Edges:** a boat unmanned on her painter astern is taken by no sea, as before, and may not be hoisted in from a heavy one ("she would be stove against the side"), when a manned one is.

## 5. The tests
Every boat's file of tests, the tow's, and the primer's that speak of chapter 26 or a boat: 367 passed, none red. The change to `test_tow.py` is a helper that takes the sea; its tests are as they were.

**My plants in `boats.py` and `dealings.py`,** the new file and the tow's run on each: seven of nine caught (no port's water; a ship going down refused; only one foundered counted as going down; the errand not refused; nine minutes for ten; the boat's own hull asked for the sea, 6 red; a boat named that does not live in it). **Two not:**
- **The ten minutes not begun afresh** when the sea goes down and gets up again: she would be lost at once the second time, untold. The game does it rightly (section 1); nothing holds it.
- **The errand's refusal naming a boat that lives in it,** which the errand cannot send.

**Not checked:** the sources for the limits and the ten minutes; a passage of a day with a consort's boat out; the whole suite.

Probes: `reader/probes/p64/`.
