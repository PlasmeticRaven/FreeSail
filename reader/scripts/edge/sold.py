# by orders alone: a world whose ports are Brest only; a trader from Falmouth to Brest, put on the sea by a world order; an officer aboard, or nobody
from lib import *
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from tests.test_brains import FRIGATE
from freesail.world import business as B
for held in(True,False):
    w=make_world(7,FRIGATE,Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=14.0,gustiness=0.0,variability=0.0,position={'lat_deg':48.2,'lon_deg':-5.4},region='channel-west',ports=['brest'],nation='france'))
    e=w.world_order('ship: a merchant brig "Nancy" of France at 48 19 N 4 40 W, bound for Brest, intent: trade 40 tons of tin from Falmouth to Brest'); print(T(e,200)); v=w.vessels.find('Nancy'); br=w.ports.ports['brest']
    if v is None: continue
    n=[]; T0=B.transact
    def t(*a,**k): r=T0(*a,**k); n.append(r); return r
    B.transact=t
    if held: _,crew=K.station_world(w,'Nancy'); h=seat(crew,officer)
    p=lambda: round(br.market.price('tin',w.clock.ship_time,w.nations,br.nation),2)
    p0=p(); last=None; t0=None
    for k in range(48*6):
        w.run(600); s=(v.done,v.brain.state,v.brain.intent.done)
        if s!=last: print('  ',w.clock.ship_time.strftime('%d %H:%M'),s,'sales',len(n),'tin £',p()); last=s
        if n and t0 is None: t0=w.clock.tick
        if t0 and w.clock.tick-t0>3*3600: break
    print('officer aboard' if held else 'nobody aboard','| tin at Brest',p0,'->',p(),'| the cargo sold',len(n),'times; done',v.done); B.transact=T0
