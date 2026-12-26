# Verdict 38: carried fault 404, a convoy whose leader is gone in is let go (b99d9011)

The rule in `freesail/world/squadrons.py` (9005ac05 and after). Beside it, the trunk at 61a9b619. Python 3.11.18, Linux. Read by rules 10 and 11. The three scenes laid anew are another reader's.

**PASS for b99d9011.** No must.

## The ordinary road, played

**1. The player is the commodore, takes the convoy in to Falmouth and anchors.** `convoy` and `convoy-six` from their own starts, with the wind put to south-west so that it could be fetched in a day. The player's orders alone: steer, trim the sails, come to an anchor. The game said "at anchor in Falmouth, the outer road". Then five hours at anchor.

| | The trunk | b99d9011 |
|---|---|---|
| `convoy`, four brigs | they lie to one or two cables from us, and stay | the same |
| `convoy-six`, six brigs, a set under us | they lie to within half a mile of us, "in company", and stay | the same |

**So on this road the rule does nothing, and nothing is worse.** A player at anchor is not done with the sea: the commodore may weigh again, and the brigs wait. They do not go in to the port, and nobody says a word of it. (`convoy` is no set at all: its brigs are only "in company with the ship".) The fault itself, ships standing on over the land, does not come about here on either tree.

**2. A convoy under another ship, met on a shipped day.** Thirty-six hours each, both trees:

| Day | The trunk | b99d9011 |
|---|---|---|
| `dispatches-falmouth` | the Scorpion goes in to Falmouth at 25 hours 24 minutes; her seven are 13 miles north of the port two hours later, over Cornwall, and at 51° 12' to 51° 17' N by the end, still "in company" | let go in the next minute, a few cables from the road; all seven gone in within 26 minutes, each last seen within two cables of a road or the mooring |
| `the-channel-observed` | the six are 57 to 72 miles north by the end | let go at 26 hours 25 minutes; none is on the sea at the end |

What the builder claims of these two is so.

## The pinned day that moved

`the-channel-observed`: the new is truer. The six go in to the port they were bound for, where before they crossed Cornwall. The ships about Brest are the same on both trees to the end. In my run the player's own log is the same to the letter; the one more sail that the builder's comparison found did not show in it.

## A leader not gone in

Three hours each, a convoy of five under the Harpy, both trees (TRIED, `rev.py`):

- **Hove to, and lying at an anchor:** nobody is let go. They keep their stations.
- **Carried out of sight, twelve miles off:** let go as "lost to the set, beyond the flags' reach", and bound for the Start. That is the old rule, and the same on both.
- **Taken by a French frigate:** the new rule lets nobody go. The frigate goes on to take the rest, as on the trunk. One brig that keeps clear of her on the trunk is taken here; I did not trace why, and the two trees differ in more than this rule.
- **Gone:** on the trunk they stand on in company of nobody; here all five are let go in the next minute and sail for the Start.

## Saves

- **Made on the trunk with a set in company, opened here** (TRIED). `the-channel-observed` saved at 25½ hours: it opens by its checkpoint and goes on; the commodore goes in at the same minute and the six are let go and go in. `convoy-six` saved at anchor: it opens, and all are as they lay.
- **Made here just after a set is let go** (TRIED): a small convoy bound for Plymouth, played till its commodore was in. By the checkpoint, the orders and the acts every ship is in the same place with the same plan, and the same again half an hour on. The player is told "M0 has parted company with the trade", and so of each.

## Tests

`test_company_left_asleep`, `test_squadrons`, `test_mends_75` and `test_far_last_list` whole, slow ones in: passed. The push check of b99d9011 (51918771223) is green.

## Edges, one line each

- With the player as commodore, at anchor in the port the convoy was bound for, no ship of it ever goes in by herself; the same on the trunk.

## Not checked

The other ten days with a set; the known truths; Windows; a model at a member's station beyond the builder's tests; `convoy` in its own north-easterly.

The probes are in `reader/probes/p39`.
