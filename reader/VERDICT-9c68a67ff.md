# Player A, reading: 9c68a67ff, a hull for every boat of every ship

VERDICT: **PASS. No must.** Shoulds below; the first is for the owner's own games.

Played as second reader on `9c68a67fff744e2fe25fdfc2b8766178079b6b9a` beside the trunk `24bb47386`. Python 3.11.18. By orders, typed at the
console through a pty or given to the same World; no model, agent program or desktop client.

## 1. Each boat by her name

Eleven ships, 29 boats (cutter, merchant brig, topsail schooner, bilander, smack, corvette, polacre of war, frigate, seventy-four,
three-decker, hermaphrodite brig; `b-*.txt`): `go to the <boat>`, `give way`, `pull for SE`, five minutes, `return to the ship`.
**Every one went out with the hands her list gives, made three to four knots, came back by herself and was hoisted in**, the captain in
command again. Where the trunk says "has no file of her own", none is refused now. `the boats` lists them rightly.
`go to the cutter` in the frigate, which has two, takes the first. A name she has not ("the gig") is refused with the list of hers.

## 2. Which is "the boat"

As the rule says. Against the trunk only the polacre of war changes among ships that could: her long-boat (9 of 71) for her jolly boat; she
tows the better for it, 1.15 knots for 0.79. None leaves a ship unworkable, but for a reason that is itself a fault: see should 2. The bilander's
long-boat takes seven of her nine, her only boat.

## 3. The tow in a calm (`towall.py`; half a knot of wind; knots after 10, 20, 40 and 90 minutes)

| ship, tons | boat | knots | on the trunk |
|---|---|---|---|
| smack, 46 | the boat | 1.05 1.08 1.04 0.97 | refused |
| topsail schooner, 211; privateer schooner the same | the long-boat | 0.70 0.97 0.95 0.86 | refused |
| bilander, 229 | the long-boat | 0.78 1.08 1.07 0.99 | refused |
| hermaphrodite brig, 288 | the long-boat | 0.29 0.80 0.84 0.76 | refused |
| corvette, 470 | the launch | 0.25 0.78 0.87 0.79 | refused |
| razee, 1925 | the launch | 0.18 0.13 0.51 0.62 | refused |
| sixty-four, 2170 | the launch | 0.17 0.10 0.46 0.60 | refused |
| seventy-four, 2600 | the launch | 0.16 0.10 0.38 0.57 | refused |
| three-decker, 4440 | the launch | 0.11 0.13 0.16 0.44 | refused |
| frigate, 1270 (as before) | the launch | 0.14 0.46 0.74 0.73 | the same |

All ten move; the heavier the slower and the longer in starting, and the men tire. Believable to me beside the frigate's. Her head came to the NE
ordered; `the boat alongside` cast off and hoisted in, every time, and she was taken out again. `steer SE` in tow does not turn the
boat: fault 541, not this hash's.

## 4. Two boats of one ship

One at a time, as known. In the boat: "You are in the Bess's pinnace already." From the ship, one towing: "The Bess's launch is away, a cable off; she
comes alongside first": true and plain. But:
- SHOULD, both trees: one on an errand, he is told "**The jolly boat is away already** (the launch away to the merchant brig ...)": untrue of the boat
  he named, and against itself. In the merchant brig, her jolly boat towing, `send the boat` says "The long-boat is away already": she is on the booms.
- SHOULD, both trees: one lost, ALL are lost. The jolly boat cut adrift: "The boat: the launch lost", and `go to the boat`: "The launch is lost:
  cut adrift on the 12th". A frigate has six. It matters more now that there are six to be had; it goes with each boat's own record.

## 5. A visit, an errand, a landing (`g-*.txt`, five ships at anchor in Torbay)

- **A visit** by the cutter, the yawl, the barge, the long-boat, the pinnace: alongside the Raven, aboard as a visitor, back into the boat, home: right in all five.
- **An errand** with an officer and for him again (frigate, seventy-four): right. It goes in the launch by the script, as before.
- **A landing** by the script: right. By the captain in the boat (`pull for the quay`): aground short of it, fault 585; he sits there till the flood.
- SHOULD, both trees: `send the cutter ashore` (the yawl, the barge, the pinnace) is taken, and THE LAUNCH goes, with no word that another was sent.

## 6. Saves

- A save with such a boat pulling (five ships) or towing (three): by the checkpoint and both replays the same, and the same 15 minutes and more on,
  the boat home.
- **SHOULD, the first: an older game does not get the new boats.** A trunk save of the corvette opened by its checkpoint: `go to the jolly boat`, "has no file of
  her own to be a vessel by", and `tow her with the boat` refused, for as long as that game is played. Replayed from its orders, she has them. The owner's
  long games open by the checkpoint. Nothing is damaged; they are as they were.
- A trunk save of the polacre of war in tow: by the checkpoint the jolly boat tows on; replayed, the long-boat does, and the load says so truly.

## More shoulds

2. **The boat's people are in two places** (both trees, `h1`, `h2`): seven of the bilander's nine in the long-boat, towing, and "Only five hands to the mainsail; there
   are no more on deck": twelve men of nine. So "the boat her people can spare" costs the ship nothing yet.
3. **The towing boat cannot be chosen**: `tow her with the long-boat to the N` is read as a bearing ("'with the long boat to the n' is not a bearing"). A merchant
   brig tows with her jolly boat's four oars and cannot call for the long-boat's six, now that she could.
4. `hoist out the barge`: "The barge stays griped on the booms; the launch stands for all her boats here": untrue now that `go to the barge` takes her out.
5. Two boats are "the boat" in the merchant brig and the polacre: `go to the boat` and the tow take the jolly boat; `the boat`, `veer the boat astern` and the
   errands the long-boat.
6. The primer, chapter 26, still says that only some boats have a file and "The rest ... cannot be taken: the refusal says so".

Edges: a boat is hoisted out and manned in no time by `go to` and by the tow, where the errand takes five minutes (both trees); back aboard, the frigate's captain
is "on the deck", not the quarterdeck.

## Tests

`--slow`, two workers: the boat files (`test_boat_*`), `test_tow`, the changed hull and deck files, `test_between_hulls` and `test_visitor_ashore`:
still running when this was sent. The pinned days were not run.

## Not played

The brig, the xebec and the three tartanes by each boat (the tow only); a boat under her lug; a sea; the page; a seated model's captain in such a boat.
