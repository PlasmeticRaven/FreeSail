# under way on the new course by typed orders and stand-ins of the page's kind only: saved under way after both have let go, each road; then sails in to Falmouth and is she gone, once
from lib import *
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from tests.test_brains import FRIGATE
w=make_world(7,FRIGATE,Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=14.0,gustiness=0.0,variability=0.0,position={'lat_deg':49.2,'lon_deg':-5.4},region='channel-west',ports=['falmouth'],nation='france'))
print(T(w.world_order('ship: a merchant brig "Nancy" of France at 49 58 N 5 01 W, bound for Falmouth, intent: bound for Falmouth'),120)); v=w.vessels.find('Nancy'); _,crew=K.station_world(w,'Nancy'); go=[0]
S_=lambda x:(lambda u:u and (pos(u),u.done,getattr(u,'kept_with','-'),u.brain.intent.over,str(u.plan[:1])[:60]))(x.vessels.find('Nancy'))
off=lambda l,t: (reply("",call("stand_down",note="Nothing in hand.")) if go[0]>=1 else reply("",call("stand_by",until="a glass")))
n=[0]
def cap(l,t):
    n[0]+=1
    if n[0]==1: return reply("",call("submit_order",text="steer south"))
    if go[0]>=2: return reply("",call("stand_down",note="Nothing in hand."))
    return reply("",call("stand_by",until="a glass"))
h=seat(crew,officer,[off]); k=0
while not v.brain.intent.over and k<200: w.run(300); k+=1
print('voyage over',w.clock.ship_time,S_(w)); c=seat(crew,captain,[cap]); w.run(3600); print('an hour under a captain',S_(w)); go[0]=1; w.run(2400); go[0]=2; w.run(2400); print('both gone',h.agent.released,c.agent.released,S_(w)); w.run(1800); print('sails on',S_(w))
def logs(x): return {q.ship.name:[(e.tick,e.kind,e.text) for e in q.log] for q in x.hulls.values()}
p=Path(tempfile.mktemp(suffix='.json')); R.save_to_file(w,p); d=json.loads(p.read_text())
for r in('checkpoint',R.BY_TRANSCRIPT,R.BY_ACTS):
    y=R.load_report(p,ship_factory)[0] if r=='checkpoint' else R.replay(d,ship_factory,road=r); a=logs(y)==logs(w); s=S_(y)==S_(w); y.run(1800); print('  ',r,'logs same',a,'ship same',s,'| half an hour on',S_(y))
w.run(1800); print('   the game itself, half an hour on',S_(w))
