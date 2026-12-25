# Carried fault 375: HELD for a later gate (nudge 580). Not to be merged or read yet

Kept so that it is not lost: a mend and its tests, as they stood when the plan put the fault outside
gate 8b. Nothing is counted; no wide run was made. From the trunk at d565e11e.

**The fault, by play over 49 pairs of ships.** Two of the game's captains speak, and each is to read the
other's nation in the answer. The answers are cut out of the one line they are written in, at every
quotation mark. A ship whose **own** answer holds an apostrophe ("His Majesty's sloop", "On the King's
service") learns nothing of the ship that hailed her: 20 pairs of the 49.

**A plain mend does harm.** "On the King's service" is what a cruiser of **any** nation answers to "whither
bound?", and it is read as a British ship's. With the answers read whole and no more, 18 pairs of 49
learn a **wrong** nation: a French sloop is taken for one of ours. The cutting hid it.

**The trunk does that today at our own captain's hail** (played): "what ship is that, and whither bound?"; "The
French national sloop Raven. And what ship is that? On the King's service."; and he has her for British, and no
enemy.

**What is here:** the exchange is handed over in its four parts and never read back out of the line; and "on the
King's service" counts for a nation only where the answer names no other. All 49 pairs are right. No
spoken line is changed. Fourteen tests in `tests/test_hailed_nation.py`, of which twelve fail on the trunk.

**For the lead when it is taken up:** the words themselves. A French or an American cruiser that is asked only
"whither bound?" still answers "On the King's service.", and is still taken for British. That is a served
word in `data/captains/hail.yaml`, and wants a ruling.
