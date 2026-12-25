# a model that left for good, after any load: asked at every door, at its own station and another, and what the tables show
import json,sys,pathlib,threading
sys.path.insert(0,'.')
from tests.test_leaving_for_good_holds import *
from tests.test_leaving_for_good_holds import _held,_leaves
from freesail.agents.remote import Desk,DeskError,DOORS
import freesail.api.queries as queries
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
w=frigate_world(); w.run(30); h=_held(w,WATCH,GONE); w.run(60); L=_leaves(w,h); w.run(20)
p=tmp/'game.json'; replay.save_to_file(w,p); d=json.loads(p.read_text()); print('seated 30 left',L,'end',w.clock.tick)
def show(tag,mk):
    g=mk(); snap=json.dumps(queries.snapshot(g),default=str)
    i=[snap[max(0,k-0):k+260] for k in [snap.find('"station": "officer of the watch"')] if k>=0]
    row=[(s['station'],s['model_name'],s['state']) for s in Desk(threading.RLock(),lambda:g,saves_dir=tmp/'s',records_dir=tmp/'r',say=lambda x:None).stations()]
    out={}
    for door in DOORS:
        for st in (WATCH,'second officer','captain'):
            g=mk(); D=Desk(threading.RLock(),lambda:g,saves_dir=tmp/'s',records_dir=tmp/'r',say=lambda x:None)
            try: r=D.station(st,{'model_name':GONE,'door':door}); out[door,st]='LET IN '+str(r.get('phase'))
            except DeskError as e: out[door,st]='refused' if 'left this game for good' in e.words else str(e.status)+' '+e.words[:120]
            except Exception as e: out[door,st]=type(e).__name__+str(e)[:80]
    print('##',tag,'| table',row,'| page',i,'|',{v:sum(1 for x in out.values() if x==v) for v in out.values()})
for to in (20,30,60,119,120,None):
    for r in ROADS:
        def mk():
            b=dict(ANOTHER) if r==replay.BY_ACTS else d['build']; q=tmp/'g.json'; q.write_text(json.dumps(d|{'build':b,'builds':[b]})); return replay.load_report(q,ship_factory,until_tick=to)[0]
        show((to,r),mk)
from freesail.ui.console import start_world
import argparse
show('checkpoint, end',lambda: start_world(argparse.Namespace(load=str(p),until=None,replay_anyway=False))[0])
