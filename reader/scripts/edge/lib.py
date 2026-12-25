import sys,os,json,tempfile,hashlib; sys.path.insert(0,os.getcwd())
from pathlib import Path
from freesail.agents import Fake,Harness,Reply,SamplingPolicy,call,reply,tools
from freesail.agents.agent import captain,officer
from freesail.core import replay as R
from freesail.api.session import ship_factory
from freesail.world import crews as K, movement as M
from freesail.world.business import Position
from tests.test_brains import world_at
def T(x,n=170): return ' '.join(str(getattr(x,'text',x)).split())[:n]
def seat(crew,make,acts=None):
    h=Harness(crew,make(SamplingPolicy.in_lockstep(600,'notable','urgent'),world=crew),Fake(acts or [],loop=bool(acts),when_done=reply("",call("stand_by",until="eight bells"))),save=lambda a,b:None); h.model_name,h.door='the fake','runner'; h.start(); return h
def sea(**k): return world_at(49.5,-5.5,business='on',**k)
def drawn(w,kind='trade',i=0):
    live={v.id:v for v in w.vessels.vessels}; l=[live[d.id] for d in w.business.drawn if d.id in live]; return [v for v in l if v.brain is not None and v.brain.intent and v.brain.intent.kind==kind][i]
def D(w,v): return next(d for d in w.business.drawn if d.id==v.id)
def pos(v): return f'{v.position.lat_deg:.3f} {v.position.lon_deg:.3f}'
def st(w,v): c=v.crew; return f'done={v.done} in world={v in w.vessels.vessels} hull={v.id in w.hulls} at {pos(v)} plan {str(v.plan[:1])[:60]} ended={D(w,v).ended if any(d.id==v.id for d in w.business.drawn) else None!r}'
