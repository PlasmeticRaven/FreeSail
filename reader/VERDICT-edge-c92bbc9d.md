**PASS** for 399 and for 408 by c92bbc9d (two commits over 4fb3889f). My must is closed, and what I closed before stays closed. A ship is kept while a man of ours is in her and goes when he has left. No must; one should, about a dead man.

Python 3.11.18, scripted stand-ins only. No file of the game was changed. All tried unless marked read.

## In plain words

- A ship taken to sea again after her voyage sails on when her captain lets go, and goes when she arrives.
- A ship nobody takes to sea again still goes when the last station is given up.
- A man of ours is no longer lost with a brig that ends her voyage.

## 399: the new course (0534493d)

| The brig Nancy, her voyage over under an officer, then a captain's `shape a course for Falmouth` | 4fb3889f | c92bbc9d |
|---|---|---|
| ended in port at Brest; the captain lets go last | gone in two minutes | sails on |
| the same; the officer last | not run | sails on |
| ended at sea; the captain last | gone | sails on; 14.5 hours later she is in at Falmouth, and gone |
| the same; the officer last | gone | sails on |
| her new course runs out at sea, nobody in her (each ending) | not run | gone within the hour |
| **no new course**, the officer lets go, in port and at sea | gone | gone |

- From Brest I left her sailing 36 hours: she was off the Lizard, still on her way. That she goes in there is by the sea scene and the builder's test.
- **Saved while she sails on her new course,** nobody in her: by checkpoint, by transcript and by acts, the same logs and the same ship at the same place, and half an hour on still at the same place as the game itself.
- **Woken and asleep again after her voyage is over:** in port she goes as before. At sea she takes up her passage again, bound for her own port, where 4fb3889f put her out. That is what "judged afresh" says, and I find it right: she does not lie to for good.

## 408: a man of ours aboard (c92bbc9d)

| Sent over by the boat to a trader the business drew, then far off | kept | then |
|---|---|---|
| our master, her voyage's end in Brest | yes | see FOR LATER: the boat brings the wrong man |
| our master, her course ended at sea | yes | the same |
| our officer, whose station was let go there, past the edge | yes | brought home by the boat: **she goes within a minute** of being past the edge again |

## SHOULD

**S1. A dead man of ours keeps her for ever.** I marked our master dead aboard her: an hour on she was still kept in Brest. Death does not take a person off the ship he is in, and our own sick list goes by our muster, the men away among them (read). I did not play a road to it; a man sent over sick is the likely one.
- **Least mend:** in `_has_one_of_ours`, pass over a person who is dead.

## Your questions: is a ship kept that should go?

- **A man turned over to her for good:** no. With her as his home she went within ten minutes.
- **A prize of ours with a prize crew:** her prize crew do not keep her. The prize master's home is the prize, and nobody in her had ours for a home. In company with us, past the edge, she was not put out in half an hour, on the trunk or here, so that is not this rule's doing.
- **The court's end is outside this rule (read):** sentenced, a prize is gone from the sea whoever is in her. A man of ours visiting her then would go with her, as on the trunk.

## FOR LATER, the same on the trunk

- `send the boat to the Anna Maria for Mr Harvey`, our master, brings off **her** master, Mr Wright: the two bear one post, and the boat finds its man by the post (read). No wording I tried brought ours home, so a brig kept for him is kept until another road is found. (The officer came home, since she has no first lieutenant.)
- A captain's course towards the land, far off, and the captain then let go: she sails on over it. From off Falmouth to north of Cornwall in five hours.

## What else I ran

- `tests/test_crews.py` with the slow ones, one worker: 50 passed, none failing.
- `test_prizes.py`, `test_company_moved.py` and `test_business.py` with the slow ones, one worker: 111 passed, none failing.
- The business for a day with nobody aboard: 30 ships drawn, and every end, place, plan and log line the same as on 1d6a3639.

## What I did not check

- The new course given by the player from her captain's seat.
- A real death aboard another ship; a prize retaken with a man of ours in her; the court's sentence, played.
- The whole suite; Windows; a real model.
