# ruff: noqa
"""A fault planted inside the hearing: an older save opened by checkpoint against a plain replay of it.
The fault is raised part-way, after some leave is already changed; and once for each of three saves."""
import sys, shutil
from pathlib import Path
from freesail.core import replay
from freesail.world import reports
from freesail.api.session import ship_factory
from officer_scenes import stands
D=sys.argv[1]
from world_same import flat
d=Path(D)
real=reports.disallow_by_name, reports.keep_captains_word, reports.allow_by_name
def boom(*a,**k): raise KeyError("planted part-way")
for n in ("plain","so2","m2a"):
    q=d/f"fb_{n}.json"; shutil.copy(d/f"{n}.json",q)
    v,plain=replay.load_report(q,ship_factory)
    door=reports.heard_at_load
    def part(world,_d=door): _d(world); boom()
    reports.heard_at_load=part
    try: w,r=replay.load_report(d/f"{n}.json",ship_factory)
    except Exception as e: print(n,"SHUT",type(e).__name__,str(e)[:300]); continue
    finally: reports.heard_at_load=door
    a,b=flat(v.__dict__),flat(w.__dict__); diff=[k for k in {*a,*b} if a.get(k,"-")!=b.get(k,"-")]
    print(n,"|",plain.how,"|",r.how,"digest same",v.log.digest()==w.log.digest(),"fields",len(a),"differ",len(diff),[(k[-70:],str(a.get(k))[:40],str(b.get(k))[:40]) for k in sorted(diff)[:6]],stands(v),stands(w))
    print("   said:",[x[:210] for x in r.words if "told her" in x])
# saves of the first station packages, which no other build may replay
from tests.test_checkpoint import _the_37d_save, _playtest_save, PLAYTEST_SAVES
def boom2(world): raise KeyError("planted")
reports.heard_at_load=boom2
for p in (_the_37d_save(), *(_playtest_save(n) for n in sorted(PLAYTEST_SAVES))):
    try: print(Path(p).name, replay.load_report(p,ship_factory)[1].how)
    except replay.ReplayRefused as e: print(Path(p).name,"REFUSED:"," ".join(e.report.words)[:420])
