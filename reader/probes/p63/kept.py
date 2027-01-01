"""V62: every kept save's checkpoint in the tests: who is left with a boat of no file, and what is said. From a tree's root."""
from pathlib import Path
from freesail.core import replay
from freesail.core.gained import ships_of
for p in sorted(Path("tests/fixtures").rglob("*.checkpoint")):
    try: h,w=replay.read_checkpoint(p)
    except Exception as e: print(p.stem,type(e).__name__,str(e)[:80]); continue
    said=[x for x in h.get("given",[]) if "vessel" in x]
    print(p.stem[:44],[(s.name,sum(not b.file for b in s.spec.boats),len(s.spec.boats)) for s in ships_of(w)],[x.split("every boat of ")[-1][:60] for x in said],"| all said",len(h.get("given",[])))
