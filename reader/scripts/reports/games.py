# the same games on either tree: every ship's log line for line, and the save. games.py <game> <out>
import sys,os,json,hashlib; sys.path.insert(0,os.getcwd())
from collections import Counter
from datetime import datetime
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply
from freesail.agents.agent import officer
from freesail.agents.seat import seat_player
from freesail.world import reports as RP
from tests.test_brains import world_at
g,out=sys.argv[1:3]; night='night' in g
from freesail.api.session import make_world
from freesail.core.world import Scenario
from tests.test_brains import FRIGATE
w=make_world(7,FRIGATE,Scenario(start_time=datetime(1805,6,12,21,30) if night else datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=14.0,gustiness=0.0,variability=0.0,position={'lat_deg':49.5,'lon_deg':-5.5},region='channel-west',ports=['falmouth','plymouth','brest'],nation='britain',business='on'))
T=lambda e:e.kind+' '+' '.join(e.text.split())[:110]
def say(t,f=None): e=(f or w.submit)(t); print('  >',t,'=>',T(e)); return e
def model():
    h=Harness(w,officer(SamplingPolicy.in_lockstep(600,'notable','urgent'),world=w),Fake([],when_done=reply("",call("stand_by",until="eight bells"))),save=lambda a,b:None); h.model_name,h.door='the fake','runner'; h.start(); return h
def stir():   # things for the officer to see and say
    for i,(d,a,b) in enumerate((('frigate','49 31 N','5 28 W'),('merchant brig','49 26 N','5 38 W'),('cutter','49 33 N','5 33 W'))):
        w.run(300); print('  *',T(w.world_order(f'ship: a {d} "S{i}" of {"France" if i==0 else "Britain"} at {a} {b}, bound for Falmouth')))
    w.run(300); print('  *',T(w.world_order('weather: a gale from the north'))); w.run(1800); print('  *',T(w.world_order('weather: a breeze from the west')))
if night: w.run(3600*0)
say('set plain sail'); h=s=None
if 'model' in g: h=model()
if 'seat' in g: s=seat_player(w,'officer',door='browser')
if 'visit' in g:   # the captain sent aboard another ship: the command devolves; and comes back
    print('  *',T(w.world_order('ship: a merchant brig "V" of Britain at 49 30 N 5 29 W, bound for Falmouth'))); w.world_order('ship "V": intent bound for Falmouth'); w.run(61); print('  *',T(w.world_order('ship "V": order heave to for a day'))); say('heave to'); say('send the boat to the V with the captain'); w.run(2400); print('  his body',w.registry and [p.hull for p in w.registry.persons() if p.name.startswith('Captain')][:2]); say('come aboard'); w.run(2400); w.follow('the ship'); say('set plain sail')
if 'below' in g or 'sleep' in g: say('go below')
if 'sleep' in g: say('turn in'); w.run(3900); say('turn in'); w.run(120); from freesail.world import knowledge as KN; print('  asleep',KN.is_asleep(w,w.people.captain))
stir(); w.run(3600)
if 'turns' in g:   # held, paused, resumed, let go, held again; the captain up and down between
    h=model(); w.run(900); h.pause('a test'); w.run(1800); h.resume() if hasattr(h,'resume') else None; w.run(900); say('come on deck'); w.run(900); say('go below'); w.run(1800); h.stand_down('enough',by='its own word'); w.run(3600)
if 'sleep' in g: w.run(3*3600)
if 'land' in g: say('come on deck'); say('steer north'); say('go below'); w.run(4*3600)
w.world_order('weather: a gale from the south-east'); w.run(1800 if 'sleep' in g else 7200); say('come on deck'); w.run(1800)
logs={q.ship.name:[(e.tick,str(e.severity),e.kind,e.actor,e.text,json.dumps(e.data,sort_keys=True,default=str)) for e in q.log] for q in w.hulls.values()}
save=json.loads(json.dumps(w.save(),default=str)); [save.pop(k,None) for k in('build','builds')]
people=[(p.id,p.where,p.up,p.aboard,p.occupied) for p in w.registry.persons()]
c=Counter(e.kind for e in w.log); json.dump([logs,people,save],open(out,'w'),default=str,sort_keys=True)
print(g,'lines',sum(map(len,logs.values())),{k:v for k,v in c.items() if k.startswith('report.') or 'command' in k},'log',hashlib.sha1(json.dumps(logs).encode()).hexdigest()[:12],'people',hashlib.sha1(json.dumps(people).encode()).hexdigest()[:8])
for e in w.log:
    if e.kind.startswith('report.'): print('   ',e.tick,e.text[:120])
