"""The cap on opentelemetry-api, as merged at ed1ddf13: the record, the carried line, nudge 157.

Run from the repository's root: python3 -I record_cap.py
"""

import io

MERGE = "ed1ddf13"

p = "docs/dev/M7-WorkPackages.md"
s = io.open(p, encoding="utf-8").read()
head = "\n## Package 70: the combat core ("
assert s.count(head) == 1
record = f"""
### A cap on a library of the server's: opentelemetry-api below 1.46, as merged (2026-12-04)

**Merged at {MERGE}**, the lead's own mend of one line and its comment, in `pyproject.toml`'s `server` extra: `"opentelemetry-api<1.46"`. No line of the game, no test, no data.

**The break, which came from outside.** opentelemetry-api, a library fastapi depends on, published its 1.46.0 on 4 December at about 17:20 UTC. It makes the arguments of `get_logger` after the name keyword-only; fastapi 0.165.1, then the latest, passes them by position in its telemetry middleware. On any fresh install, every request to the game's server then raised "TypeError: get_logger() takes 1 positional argument but 3 positional arguments (and 1 keyword-only argument) were given", and 198 tests of the fast tier, each one that serves a page, failed on Linux and on Windows alike. Machines already installed held 1.45.x and were sound; the downloads were sound, their locks pinning 1.45.2.

**Found by the builder of package 128's second step**, whose branch's check went red on all six jobs an hour and a half after the release, and who neither re-ran it nor mended it but showed the cause: the two runs' installed libraries differing in that one line; the 198 passing under 1.45.3 and failing under 1.46.0 on the same tree; two of them failing so on the trunk before any of its work; a bare fastapi app with one route answering 200 under the one and raising under the other. The lead verified it from the red job's own log and the index.

**The gate.** Staged on the trunk as tree 0b1533e2: lint clean; `tests/test_downloads.py`, which holds the locks to the extras, passing; the cloud's whole run 218 green on every job, the pace job on its second attempt (its first failed four of sixteen on a slow runner; the cap changes no code of the game); the fast tier whole on Linux and on Windows green (run 1642), every page-serving test with it. The merged tree is the gated tree but for documents of the lead's.

**To lift:** when a fastapi that passes those arguments by keyword is out, or an opentelemetry-api that takes them by position again; the comment in `pyproject.toml` says so, and `docs/dev/CarriedForward-M7.md`, section 3, carries it.
"""
s = s.replace(head, record + head)

assert s.rstrip().endswith("**To the *Concepción*'s builder:** nothing is owed by you."), s[-200:]
note = (
    f"\n\n**2026-12-04, 23:27 UTC (nudge 157): THE CAP HAS JOINED THE TRUNK AT {MERGE}. A BRANCH THAT HOLDS IT HAS ITS CHECKS GREEN AGAIN.** `pyproject.toml`'s `server` extra now reads `\"opentelemetry-api<1.46\"`: both cloud tiers were green on it, the fast tier on Linux and on Windows with every page-serving test. Merge the trunk when you next merge (never a rebase); a fresh install from a tree that holds it is sound. **The tartane's builder and the engine's builder: do nothing.** Your two hashes are staged on a tree that already holds the cap (nudge 156) and your branches stay as they are while they are at the gate. **The ships session:** `claude/pkg-90` takes the cap when it next takes the trunk; not before the tartane is decided."
)
s = s.rstrip() + note + "\n"
io.open(p, "w", encoding="utf-8").write(s)

p = "docs/dev/ShipsNudge.md"
s = io.open(p, encoding="utf-8").read()
i = s.index("Latest note: ")
assert "Nudge number: 156." in s[i:]
io.open(p, "w", encoding="utf-8").write(
    s[:i]
    + f"Latest note: 2026-12-04, 23:27 UTC (THE CAP HAS JOINED THE TRUNK AT {MERGE}: opentelemetry-api below 1.46 in the server's extra; a branch that holds it has its checks green again; the tartane's and the engine's builders do nothing, their hashes being staged on a tree that holds it; nudge 156 stands). Nudge number: 157.\n"
)

p = "docs/dev/CarriedForward-M7.md"
s = io.open(p, encoding="utf-8").read()
a = "\n\n## 4. Older faults on today's ships, found since the cut"
assert s.count(a) == 1
line = (
    f"\n\nSince the gate, not a fault of the game's and to be undone: **the server's extra caps `opentelemetry-api` below 1.46** (4 December, merged at {MERGE}; the record \"A cap on a library of the server's\"). Its 1.46.0 broke fastapi 0.165.1's telemetry middleware, and with it every request to the game's server on a fresh install. To lift when a fastapi that passes those arguments by keyword is out; the downloads' locks are then resolved again by `tools/bundle.py lock`."
)
s = s.replace(a, line + a)
io.open(p, "w", encoding="utf-8").write(s)
print("written")
