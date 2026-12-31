# ruff: noqa
"""A game saved at the owner's exit, opened by its checkpoint, by the replay, and as another build's (by the acts): is the note there, and is it said of nobody that he chose to leave? python roads.py <save.json> <note>"""
import sys,json,shutil,tempfile
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
f,N=Path(sys.argv[1]),sys.argv[2]
for road in ("checkpoint","replay","acts"):
    d=json.loads(f.read_text()); q=Path(tempfile.mkdtemp())/"g.json"
    if road=="acts": d["build"]=another={"name":"another","rules":"0"*16}; d["builds"]=[another]
    q.write_text(json.dumps(d)); road=="checkpoint" and shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
    try: g,r=replay.load_report(q,ship_factory)
    except Exception as e: print(road,"RAISES",type(e).__name__,str(e)[:300]); continue
    for n,h in g.agents.items(): print(road,r.how,n,"| note",sum(N in e.text for e in h.journal.entries),"| released",h.agent.released,repr(h.agent.released_reason),"| final",getattr(h.agent,"final",None),"| entries",[e.kind for e in h.journal.entries][-3:],[t[:200] for t in r.words if "parted" in t])
