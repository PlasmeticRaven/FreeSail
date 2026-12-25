# A reader's scenes

They only read and print; they change nothing of the game. Models in them are scripted stand-ins.

Set `S` to this folder and run from the root of a worktree of the stage, on Python 3.11:
`S=/path/to/reader/scripts python $S/h/v.py da`

- `h/`: two or three ships in a port, visitors, boats and the shore. `p.py` puts the ships there; `q.py` has `typed`, the page's own road for an order, and `to_quay`; `t.py`, `v.py` type a visitor's lines (`v.py da` aboard, `dq` from the quay); `v3.py` who is moved by `eat` and `sleep`, and what her own captain can do from the quay.
- `r/`: one ship at sea, the captain's place minute by minute. `a.py write|noon|sleep|called topsail-schooner`; `e.py r1` a night's sleep by every road of a load.
- `xebec/`: carried fault 362; `xw4.py fm 45 0.0`.

Each file reads the ones before it by name, so keep them together.
