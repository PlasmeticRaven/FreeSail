# bcb5446c8: a station taken again under its seat is counted on (547), with 548

*Player-reader B, 31 December 2026, from 22:57 UTC. Linux, Python 3.11.18. Everything behind the tests' own stand-ins; no program and no model of any maker was started.*

## Verdict: PASS

**What ran:** `test_director_door.py`, `test_seat_taken_again.py`, `test_harbour.py`, `test_kept_seat.py` and `test_agent_api.py` whole (ten slow tests left out), none failed. My probes are `reader/play/probe-547-*.py`, run from the top of a checkout.

## 4. Fault 547, played on both

"Trunk" is be78f8265.

| Road | Trunk | bcb5446c8 |
|---|---|---|
| 10 samples, 4 used, the door dropped and back at once | 1 of 10; two admissions; stood down after **14** samples in all | 5 of 10; one admission; stood down at **10** |
| 2 hours, 0.8 used, the same | 0.0 of 2; two admissions; stood down at tick **10,200** | 0.8 of 2; one; stood down at **7,200** |
| 4 of 10, saved, read again, the door back | 0 of 10; two admissions | 4 of 10; one; stood down at **10** |
| A second seat at a station that had 3 samples before it, 3 of 5 used, saved, read again | 0 of 5; stood down after 8 of its own | 3 of 5; stood down after its own **5** |
| The voice of a person nobody holds, 6 samples: dropped, then saved and read again | 10 samples in all | **6** |

The save was read by its checkpoint and by replay on the hash, with the same count. In every case the seats of the voyage are counted once a seat. The second seat, given after the first was spent, is counted as its own, rightly.

**A save made after a taking again,** which no test of the hash tries: with samples and with hours, replayed by both roads and opened by its checkpoint, the same seat, admissions, count and log digest; and the door back once more, the count still goes on to its own end.

## 5. The two sentences, whole

The owner's window, on a taking again:

> Taken again under the director's seat: 5 of 10 samples used on the owner's key.

The station's brief, on a taking again:

> The director seats you here under the owner's grant, for 10 samples counted from the seat's first admission (4 of 10 samples used so far), run on the owner's key; when they are spent the game stands you down with the reason.

A FIRST taking's note is word for word the trunk's:

> The director seats you here under the owner's grant, for 10 samples counted from now, run on the owner's key; when they are spent the game stands you down with the reason.

The brief says 4 and the window 5, and both are true: the taking's own sample comes between them. After a save the two agree.

## 6. An older save with two admissions

Made truly by the trunk (the door dropped and taken again there, then saved), not written by hand. Opened by checkpoint and by replay, on the trunk and on the hash: all four give the same seat, both admissions, 3 of 10 samples and one log digest, that of the game as played.

## 7. Fault 548, and the grace

The hash's own two tests, run on the code before it (24bef9abd): the session that ended of itself keeps its launch, and the grace is given with another seat waiting; both red. On the hash: the launch let go at the tending that finds it, the second seat's session started as seat 2, nothing told of a door not started. With nobody waiting the grace is given as before.

I did not measure the reader's twenty seconds again.

## 8. Plants

| Breakage | Caught by |
|---|---|
| Every taking an admission, as before | the three trials of 547 |
| 548's branch out | its own test |
| The grace given all the same | the case where another seat waits |
| The brief says "counted from now" on a taking again | the trial within the minute |

## Edges

- A seat whose budget is spent, dropped and taken again before the game's next look (once a minute), has one sample more for each taking: 13 of 10 after three such drops at one stopped tick, and stood down at the look. The look was once a minute before this hash.
- An older save's taking again says "from the seat's first admission" where the count is from its second.

## Not done

Windows; a seat aboard another ship; the slow tests; `test_mcp_server.py` (cut off by my time limit); the fast tier whole.
