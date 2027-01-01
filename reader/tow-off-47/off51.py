import sys,os,math,random; S='SCRATCH'; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd())
import dataclasses
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import ground as G
import freesail.world.tide as TD
C=next(c for c in vars(TD).values() if isinstance(c,type) and hasattr(c,'at')); o=C.at; F=[1.]
def at(self,*a,**k):
    s=o(self,*a,**k); return dataclasses.replace(s,stream_east_ms=s.stream_east_ms*F[0],stream_north_ms=s.stream_north_ms*F[0])
C.at=at
def go(boat=None,lat=50.152,lon=-5.045,hr=14.0,kn=1.5,wd=90.,ship='frigate-36',head=270.,chart='channel-west',day=12,mins=240):
    w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,day,int(hr),round(hr%1*60)),wind_from_deg=wd,wind_speed_kn=kn,gustiness=0.,variability=0.,ship_heading_deg=head,ship_speed_kn=0.,position={"lat_deg":lat,"lon_deg":lon},chart=chart)); w.run(5)
    if not w.ground.aground: return None
    t0=w.clock.tick; kind='alone'
    if boat is not None: r=w.submit('tow her with '+boat); kind='refused' if r.kind=='order.rejected' else 'towed'
    for k in range(mins*6):
        w.run(10)
        if any(e.kind=='ship.afloat' for e in w.log): break
    off=[e for e in w.log if e.kind=='ship.afloat']; n=sum(e.kind=='ship.aground' for e in w.log); w.run(900)
    return dict(kind=kind,off=off and round((off[0].tick-t0)/60,1) or None,by='boat' if off and 'boat' in off[0].text else 'herself',strikes_after=sum(e.kind=='ship.aground' for e in w.log)-n,still=w.ground.aground,said=[e.text[:120] for e in w.log if e.kind in('boat.no_farther',)][:1])
if __name__=='__main__':
    if sys.argv[1]=='turn':
        for f in (1.,0.,-.5,-1.):
            F[0]=f
            for b in (None,'the boat','the jolly boat'): print('stream x',f,b,go(b),flush=True)
        F[0]=1.
        for k in (0.,3.,4.,5.,8.): print('wind',k,go('the boat',kn=k),flush=True)
        print('ebb, 8h',go('the boat',hr=8.)); print('ebb, 10h',go('the boat',hr=10.))
    else:
        R=random.Random(int(sys.argv[2])); n=0
        while n<int(sys.argv[3]):
            a=dict(lat=R.uniform(50.145,50.158),lon=-R.choice([R.uniform(5.036,5.060),R.uniform(5.012,5.022)]),hr=R.choice([11.,12.,13.,14.]),kn=R.choice([0.,1.5,3.]),wd=R.choice([0.,90.,180.,270.]),ship=R.choice(['frigate-36','brig','cutter','corvette-20','lugger']),head=R.choice([0.,90.,180.,270.]))
            x=go(None,**a)
            if not x or x['off'] is None or x['off']<8: continue
            y=go('the boat',**a); n+=1; print(n,{k:(round(v,4) if isinstance(v,float) else v) for k,v in a.items()},'ALONE',x['off'],x['strikes_after'],x['still'],'| BOAT',y['kind'],y['off'],y['by'],y['strikes_after'],y['still'],y['said'],flush=True)
