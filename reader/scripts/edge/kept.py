# the must's scene by orders alone; each log line a minute after; saved while kept, by every road; the officer lets go by its own reply; and what then
from lib import *
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from tests.test_brains import FRIGATE
from freesail.world import business as B
w=make_world(7,FRIGATE,Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=14.0,gustiness=0.0,variability=0.0,position={'lat_deg':48.2,'lon_deg':-5.4},region='channel-west',ports=['brest'],nation='france'))
print(T(w.world_order('ship: a merchant brig "Nancy" of France at 48 19 N 4 40 W, bound for Brest, intent: trade 40 tons of tin from Falmouth to Brest'),120)); v=w.vessels.find('Nancy'); br=w.ports.ports['brest']; _,crew=K.station_world(w,'Nancy'); go=[0]
def act(l,t):
    if go[0]==1: go[0]=2; return reply("",call("stand_down",note="Nothing in hand."))
    return reply("",call("stand_by",until="a glass"))
h=seat(crew,officer,[act]); n=0
while not v.brain.intent.done and n<200: w.run(600); n+=1
sold=lambda x:dict(x.ports.ports['brest'].market.net_sold); t0=w.clock.tick; print('voyage over',w.clock.ship_time,'sold',sold(w),'over',getattr(v.brain.intent,'over','-'),v.plan[:1]); k=len(crew.log); s0=len(getattr(v,'story',())); w.run(4*3600)
print('4 h on: sold',sold(w),'done',v.done,'| her log since:',[(e.kind,T(e,70)) for e in list(crew.log)[k:]][:8],'story lines',len(getattr(v,'story',()))-s0,[x for x in list(v.story)[-2:]])
def logs(x): return {q.ship.name:[(e.tick,e.kind,e.text) for e in q.log] for q in x.hulls.values()}
def roads(x,l):
    p=Path(tempfile.mktemp(suffix='.json')); R.save_to_file(x,p); d=json.loads(p.read_text()); out=[]
    for r in('checkpoint',R.BY_TRANSCRIPT,R.BY_ACTS):
        y=R.load_report(p,ship_factory)[0] if r=='checkpoint' else R.replay(d,ship_factory,road=r); u=y.vessels.find('Nancy'); print('  ',l,r,'logs same',logs(y)==logs(x),'sold',sold(y),'Nancy',u and (pos(u),u.done,u.brain.intent.over,u.plan[:1])); out.append((r,y))
    return out
ys=roads(w,'kept'); go[0]=1; m=0
while not v.done and m<60: w.run(60); m+=1
print('let go: gone after',m,'min; released',h.agent.released,'| in hulls',v.id in w.hulls,'| our log',[T(e,90) for e in list(w.log)[-3:]]); w.run(600); roads(w,'gone')
