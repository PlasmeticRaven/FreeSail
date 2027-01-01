import sys,os,math,re,collections; sys.path.insert(0,os.getcwd())
from datetime import datetime,timedelta
from freesail.core.world import Scenario
from freesail.api.session import make_world
from freesail import units
from freesail.world.geo import destination,bearing_and_distance,Position
def sea(ship='brig',at=(49.95,-5.20),hour=10,kn=0.0,frm=180,day=12,wx=None,**kw):
    ps={k:v for k,v in dict(ships=kw.pop('ships',None),fit=kw.pop('fit',None),crewed=kw.pop('crewed',{'cap':4,'range_nm':40.0})).items() if v is not None}
    if wx: ps['weather']=wx
    sc=Scenario(start_time=datetime(1805,6,day,hour,0),wind_from_deg=frm,wind_speed_kn=kn,gustiness=0.0,variability=0.0,position={'lat_deg':at[0],'lon_deg':at[1]},region='channel-west',ports=['falmouth','plymouth','brest'],nation=kw.pop('nation','britain'),**ps,**kw)
    return make_world(7,f'data/ships/{ship}.yaml',sc)
def W(*pairs,hour=10,day=12,frm=180): 
    T=datetime(1805,6,day,hour); return [{'at':(T+timedelta(minutes=m)).isoformat(),'from_deg':frm,'knots':k} for m,k in pairs]
def q(w,*o,n=330):
    for x in o: e=w.submit(x); print(f'   > {x} -> [{e.kind}] {e.text[:n]}')
def kn(w): return round(units.ms_to_knots(w.ship.dyn.u),2)
def sw(w): s=w.ship.extra.get('sweeps'); return None if s is None else dict(out=s.out,man=s.manned,st=s.stroke,h=round(s.hours,2))
def log(w,t0=0,pat=None,sev=('URGENT','NOTABLE'),n=260):
    for e in w.log:
        if e.tick>=t0 and ((pat and re.search(pat,e.text+e.kind)) or (not pat and e.severity.name in sev)): print(f'      [{e.tick}] {e.severity.name[:3]} {e.kind}: {e.text[:n]}')
def ship(desc,name,nation,at,intent,colours='shown',**kw): return dict(id=name.lower(),description=desc,name=name,nation=nation,position={'lat_deg':at[0],'lon_deg':at[1]},goal=kw.pop('goal','patrolling off the Lizard within 40 miles'),intent=intent,colours=colours,**kw)
