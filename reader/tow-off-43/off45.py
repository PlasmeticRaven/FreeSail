import sys,os,math; S='SCRATCH'; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import ground as G
def go(boat=None,lat=50.152,lon=-5.045,hr=14.0,kn=1.5,wd=90.,drawn=.25,wait=10.,ship='frigate-36',head=270.,chart='channel-west',day=12,mins=150,stream=None,kedge=None):
    G.DRAWN_MS=drawn; G.BOAT_WAITS_KN=wait
    w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,day,int(hr),round(hr%1*60)),wind_from_deg=wd,wind_speed_kn=kn,gustiness=0.,variability=0.,ship_heading_deg=head,ship_speed_kn=0.,position={"lat_deg":lat,"lon_deg":lon},chart=chart)); w.run(5)
    if not w.ground.aground: return 'not aground'
    t0=w.clock.tick; said=''
    if boat is not None: r=w.submit('tow her with '+boat); said=r.kind+' '+r.text[-160:]
    d=[0,0]; g=w.ground; old=type(g)._drawn_along; x0=(w.ship_x,w.ship_y); st=[]
    import types
    def da(self,b):
        s=w.tide_state; st.append((s.stream_east_ms*math.sin(b)+s.stream_north_ms*math.cos(b))/.5144); return old(self,b)
    g._drawn_along=types.MethodType(da,g)
    for k in range(mins*6):
        w.run(10); off=[e for e in w.log if e.kind=='ship.afloat']
        if off: break
    dist=math.hypot(w.ship_x-x0[0],w.ship_y-x0[1]); g.__dict__.pop('_drawn_along',None)
    w.run(900); again=sum(e.kind=='ship.aground' for e in w.log)-1
    return dict(off=off and (round((off[0].tick-t0)/60,1),off[0].text[7:45]) or None,drawn_m=round(dist,1),ticks=len(st),stream_along_kn=(round(min(st),2),round(max(st),2)) if st else None,strikes_after=again,said=said[:0] if off else said)
if __name__=='__main__':
    which=sys.argv[1]
    if which=='judge':
        print('alone',go()); 
        for d in (.01,.03,.0625,.125,.25,.5,1.): print('drawn',d,go('the boat',drawn=d),flush=True)
        for x in (.5,2,5,10,20,50): print('waits',x,go('the boat',wait=x),flush=True)
        for k in (0.,1.,1.5,2,2.5,3,4,5,8): print('wind',k,go('the boat',kn=k),flush=True)
        for k in (3,5,8): print('wind from W (fair for her)',k,go('the boat',kn=k,wd=270.),'alone',go(kn=k,wd=270.),flush=True)
    if which=='field':
        for lat,lon in ((50.152,-5.045),(50.152,-5.047),(50.150,-5.046),(50.154,-5.046),(50.156,-5.044),(50.16,-5.03),(50.1695,-5.03),(50.148,-5.048)):
            for hr in (8,10,13,14,15,16,17.5):
                a=go(lat=lat,lon=lon,hr=hr,mins=240)
                if a!='not aground': print(lat,lon,hr,'ALONE',a,'BOAT',go('the boat',lat=lat,lon=lon,hr=hr,mins=240),flush=True)
