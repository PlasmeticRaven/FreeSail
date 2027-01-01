import sys,os,math; sys.path.insert(0,os.getcwd())
from datetime import datetime,timedelta
import tests.test_known_truths as TK
from tests.test_brains import put
from freesail import units
from freesail.world.geo import destination,bearing_and_distance,Position
from freesail.world import boats as B
T0=datetime(1805,6,12,10,0)
def wx(*pairs,frm=225): return [{'at':(T0+timedelta(minutes=m)).isoformat(),'from_deg':frm,'knots':k} for m,k in pairs]
def make(pairs,ship='data/ships/frigate-36.yaml',consort='brig-sloop',at=(49.5,-5.5),off_nm=.5,**kw):
    w=TK._sea_at(*at,ship,T0,crewed={'cap':3},sea=True,weather=wx(*pairs),**kw); h=None
    if consort:
        o=destination(w.position,90.0,off_nm*1852); v=put(w,consort,'britain',{'lat_deg':o.lat_deg,'lon_deg':o.lon_deg},'bound for Falmouth',intent='keep the station off the Lizard within 30 miles',name='Harpy'); w.run(60); h=v.crew; h.submit('heave to')
    w.submit('set plain sail'); w.submit('heave to'); w.run(300); return w,h
def show(w,t0=0,pat=None,n=230):
    for e in w.log:
        if e.tick>=t0 and (e.severity.name in('URGENT','NOTABLE') or (pat and any(p in e.text.lower() for p in pat))) and (pat is None or any(p in e.text.lower() for p in pat)): print(f'      [{e.tick}] {e.severity.name[:3]} {e.kind}: {e.text[:n]}')
def q(w,*o,n=300):
    for x in o: e=w.submit(x); print(f'   > {x} -> [{e.kind}] {e.text[:n]}')
def sea(w): r=B.the_sea(w); return r
