# ruff: noqa
"""Edges of the new input kind. python edge.py write <file> | read <file> ...
write: a game with a seat through the second command-line door, one through the first, one with no director's seat, are saved beside <file>. read: each is opened by whatever build is on the path, by its checkpoint and by the replay; and one with a kind nobody knows."""
import sys; sys.argv,A=[sys.argv[0],"claude"],sys.argv[1:]
import json, shutil
from pathlib import Path
import seat as M
from freesail.core import replay
from freesail.api.session import ship_factory
base=Path(A[1]); base.mkdir(exist_ok=True)
if A[0]=="write":
    for via in("claude","codex","none"):
        M.via=via; w,_s,_d=M.game("driver"); replay.save_to_file(w,base/f"{via}.json")
    # refused orders: no entry
    M.via="claude"; w=M.granted(M.directed(),base); w.consent_records_dir=str(w.consent_records_dir); n=len(w.inputs); e=w.world_order(M.order("lookout").replace(M.SEATED,"nobody-granted"),"the director"); print("refused:",e.data["result"],[k for x in w.inputs[n:] for k in x if k=="seat_door"])
    e=w.world_order(M.order("lookout"),"the director"); e=w.world_order(M.order("lookout"),"the director"); print("twice, the second",e.data["result"],"entries",sum("seat_door" in x for x in w.inputs))
    d=json.loads((base/"none.json").read_text()); d["inputs"].append({"tick":d["end_tick"],"seat_window":{}}); (base/"unknown.json").write_text(json.dumps(d))
    from tests.test_captains import world_at
    from datetime import timedelta
for f in sorted(base.glob("*.json")):
    for cp in(1,0):
        q=base/"t"/f.name; q.parent.mkdir(exist_ok=True); shutil.copy(f,q); q.with_suffix(".checkpoint").unlink(missing_ok=True)
        if cp and f.with_suffix(".checkpoint").exists(): shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
        try: g,r=replay.load_report(q,ship_factory); print(f.stem,r.how,"seats",[(s.get("door"),s.get("number")) for s in g.director_seats.values()],"entries",sum("seat_door" in e for e in g.inputs),[h.log.digest()[:8] for h in g.hulls.values()])
        except replay.ReplayRefused as e: print(f.stem,"REFUSED:"," ".join(e.report.words)[-190:])
        except Exception as e: print(f.stem,"RAISES",type(e).__name__,str(e)[:150])
