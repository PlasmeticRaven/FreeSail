# A reader's scenes

They only read and print; they change nothing of the game. Models in them are scripted stand-ins.

Set `S` to this folder and run from the root of a worktree of the stage, on Python 3.11:
`S=/path/to/reader/scripts python $S/h/v.py da`

- `h/`: two or three ships in a port, visitors, boats and the shore. `p.py` puts the ships there; `q.py` has `typed`, the page's own road for an order, and `to_quay`; `t.py`, `v.py` type a visitor's lines (`v.py da` aboard, `dq` from the quay); `v3.py` who is moved by `eat` and `sleep`, and what her own captain can do from the quay.
- `r/`: one ship at sea, the captain's place minute by minute. `a.py write|noon|sleep|called topsail-schooner`; `e.py r1` a night's sleep by every road of a load.
- `xebec/`: carried fault 362; `xw4.py fm 45 0.0`.

Each file reads the ones before it by name, so keep them together.
- `hails/`: carried fault 346, the frigate Amazon and the brig Nancy two cables off, a stand-in director. `a.py` every wording of a stand-by against the player's hail and the officer's; `b.py` sixteen hails; `c.py` answers and other waits; `d.py` held ships and standing orders; `e.py` what the pages are sent; `g.py` two scenario days with hails (run it on two trees and compare the digests); `r.py` replays by both roads; `i.py`, `j.py` a director at work; `k.py` following another ship. `i.py` also opens a checkpoint `hl/old.ckpt` written by the trunk. Run with this folder on `PYTHONPATH`.
- `hails/` too: `u.py` what each wording is taken for, at the director and an officer; `near.py` those meant for a sail within hail; `pre.py` hails before the director sits, by every road; `m2.py` a captain out and home, the boat home too; `dup.py` two hails alike in one minute. `sleep/sick.py` the surgeon's patient called.
- `hails/`, the second combined stage: `say2.py` some 1,430 wordings of a sail within hail; `sleep_hail.py` which of them an officer sleeps through; `down.py` a visiting captain's model stood down; `comp.py`, `comp2.py` who hails whom (run on two trees); `mutc.py` a pytest plugin that breaks the company rule; `bells.py`, `bells2.py`, `deck.py` a wait for a hail and eight bells.
- `hails/fuzz.py`, `fuzzcmp.py`, `f3.py`: some 138,000 sayings made of parts, and 270 plain ones, put to the reader of a stand-by alone, on three trees.
- `join/`: the joined tip at Falmouth. `say.py quay|boat|side` everything a player might say; `verbs.py`, `one.py` the vocabulary from the boat and the quay; `night.py game|model` a visitor's day and night; `guest.py x`, `guest2.py x`, `guest3.py x` another captain aboard the player's ship; `guest5.py x` a visiting officer told to weigh, sent and brought home by typed orders (`guest4.py` by hand); `leave.py sea|port`, `home.py port` the officer's leave with the captain away; `day.py <scenario> <hours> <file>` a day with a boat, for comparing two trees.
- `sleep/`: `danger.py shore <ship> "steer north" [cabin]` a sleeper and a landfall the sea makes; `danger.py night cruise` a night of a scenario; `roads.py <ship> deck|cabin` that waking by every road of a load; `t897.py deck|cabin|again|seat` the truth 7-897 line by line; `oldsave.py write|read <ship> <folder>` saves made on an older tree and opened on a newer.
- `sleep/` too: `beds.py <ship>` four beds, every way of being called, and the next order; `twice.py` called again and again; `oldcot.py write|read` and `oldcall.py write|read` an older save of a sleeper below (write on the trunk, read on the stage; they keep it in `$S/s/sv2`); `hurt.py`, `grave.py`, `dressed.py` a wounded captain asleep and called.
