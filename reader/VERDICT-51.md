# Verdict 51: a ship's own sweeps, without the sailing fixes, at 629438f6d: PASS

No must. **Both changes in tests: PASS, by name, below.** One ship is lost here that the trunk keeps, from that start, and I say plainly below why I do not hold it a must. "The trunk" is 44a10808d, the thirteenth merge. OBSERVED means I ran it and saw it; READ means read from the code. My probes read and print; nothing of the tree was changed.

## The pilot who comes late: which is it?

**Both. Twenty minutes of it are the truth of far ships at their true pace. Three quarters of an hour are a fault of the captain's, which 578 has uncovered. It is on the trunk, and it wants a number. It is not the sweeps' must.**

OBSERVED, the scene itself (the brig, 14:00, wind W 2.5 knots, on the last legs into Falmouth), minutes from the beginning:

| | the pilot aboard | he is given the conn | told to anchor |
|---|---|---|---|
| This hash | 58 | **110** | 205 |
| This hash, 578 taken out in memory | 38 | 46 | 139 |
| The trunk, no sweeps, with 578 or without | never | never | 110, off the mouth: the wind does not serve |

- **The pilot is right to come at 58.** His cutter is at her own sweeps and makes 1.85 knots, where she ran at 4. He is twenty minutes later, and not ninety.
- **Then he stands on deck for fifty-two minutes with nothing to do.** READ: the captain gives the pilot the conn only as he lays a leg of the way in (`_shape_leg`, `captains.py`). He laid the last one at 45. The pilot of before came at 38, in time for it; this one comes after, and waits till the course is laid again. By then she is up under St Anthony's Head with the Lugo rock four cables ahead; he turns her round and takes her an hour back to the outer road.
- **It is the trunk's too, in a fair breeze.** OBSERVED on the trunk, the brig in 5 knots, wind E: the leg laid at 35, the pilot aboard at 36 and never given the conn, at anchor at **257**. With the conn given him as he comes aboard (my rough mend, in memory): at anchor at **107**.
- **The mend must not go alone.** With it on this hash, in the scene itself, he takes her over the Black Rock: that is carried fault 566, the old track. With Falmouth's way in (9e21b90df) joined too, she anchors at 130.

## The two changes in tests

- **`tests/test_sweeps.py`, the brig's anchoring scene, 240 minutes for 150: PASS.** It is a limit and not a figure held; what is checked after the order is the same, and it holds. But its comment gives the whole delay to the cutter's pace, and that is a third of it. When the captain's fault is mended the scene can go back to about 150.
- **Truth 7-1190, the brig's sweeps "laid in": PASS.** Only the sentence is changed; every check is as it was. Our brig carries sweeps now, and the old words were untrue of her.

## The sweeps, by play

- **My two musts of verdict 44 are closed.** OBSERVED. *Told to anchor, she stops:* brig, xebec and cutter, four airs, sail set and bare, 24 runs: at anchor in 3 to 9 minutes, and never run on more than a sixth of a mile (it was half a mile). *No leg judged by the wind:* of the brig, the xebec and the cutter on the last legs in 2.5 knots, four winds, eleven of twelve come to anchor, the brig and the xebec in the wind at N among them.
- **Captains off the Manacles, the Lizard and the Dodman**, eight hours, 0.5 and 2.5 knots, 72 games each: **aground 8 on the trunk, 1 here.** The one is the cutter off the Lizard after seven hours: her men make a knot, the ebb runs two and a quarter, and he does not anchor for it.
- **Steered:** the brig's kin the xebec at the Manacles at two in the morning, 120 runs, every one on her course and none aground.
- **A player's orders,** OBSERVED: at anchor `sweep her` is refused, with the order that serves; hove to or anchored, the men lie on them and the deck is told; at quarters 26 hands go to their guns, fourteen of the sixteen sweeps stay manned, and `man the sweeps` fills them after; a tack is refused for want of way; too much way on, they are refused.
- **A game saved on the trunk, opened here:** six ships, a player's and a captain's, by checkpoint and by orders, 24 openings. Every one goes on; the brig and the cutter are told that they have theirs now, and get them out. A captain's game replayed from its orders parts from the old one and says from what minute.

## The one ship lost that the trunk keeps, and why it is no must

OBSERVED: the cutter on the last legs, wind W 2.5 knots, strikes the Black Rock at 130 minutes with the pilot conning her. On the trunk she anchors off the mouth at 136. Her builder found her too, and says so. **The sweeps only bring her where the pilot's old track runs over the rock: it is carried fault 566.** With 9e21b90df joined she anchors at 128 (OBSERVED). Over the same twelve starts the trunk strands two others, the brig in the wind at E and the xebec in it at S, and both are safe here. **If this is to be merged before 566's mend, know that she is there; if you hold her a must, it is 566's to close.**

## Shoulds, holding nothing

- The captain's fault above, for a number: the pilot aboard after the last leg is laid is not given the conn.
- No cutter comes off to a ship making less than a knot (`PILOT_COMES_OFF_OVER_KN`). OBSERVED: on the trunk, in 1.5 knots, three brigs of four never see a pilot, and were not in after five hours. A becalmed ship is the one that wants him.
- A captain does not anchor for a foul tide stronger than she can make, in water he could anchor in: the cutter off the Lizard.

**What ran:** the above; `tests/test_sweeps.py` whole with the slow ones, 148 passed; truths 7-1188 to 7-1193, 6 passed. **Not sailed by me:** the 27 long days and the three trials' files (your runners'), the join with the sailing fixes, a fight at the sweeps with shot flying, far ships at their sweeps but for the pilot's cutter and 7-1190's xebec, the seven other ships that carry them by play on this hash, Windows. The rest of the diff I read by its changes since 84c51b0cc, which I had read whole. The scripts are in `reader/sweeps-alone-51/`.
