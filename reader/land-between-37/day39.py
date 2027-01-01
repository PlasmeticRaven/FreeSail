# day39.py TREE DAY : a pinned day sailed; on 154's tree every answer of the land asked again by a line of sight of my own, off the chart's own heights
import sys,os,json,math,random; S='SCRATCH'; t,day=sys.argv[1:3]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import tests.test_known_truths as T
asked=[]; W={}
if t!='b0':
    from freesail.world import sight,ships
    from freesail.world.geo import Position,destination,bearing_and_distance
    from freesail import units
    real=sight.sees; R=random.Random(3)
    K=sight.HORIZON_NM_PER_ROOT_METRE
    def mine(layer,here,there,eye,tide):
        # the greatest height over the water at her place that the ground hides, sampled every 25 m, the end cells left out
        b,d=bearing_and_distance(here,there); n=max(2,int(d/25)); D=d/1852; best=-9; where=None; cache={}
        def cell(p): r,c=layer.global_index(p.lat_deg,p.lon_deg); return math.floor(r+.5),math.floor(c+.5)
        ends={cell(here),cell(there)}
        for k in range(1,n):
            f=k/n; p=Position(here.lat_deg+f*(there.lat_deg-here.lat_deg),here.lon_deg+f*(there.lon_deg-here.lon_deg)); rc=cell(p)
            if rc in ends: continue
            g=cache.get(rc)
            if g is None: g=cache[rc]=float(layer.value(*rc) or 0.0)
            if g<=tide: continue
            x=f*D; drop=x*x/K**2; h=eye+( (g-tide)+0 - eye - 0)*1.0
            # the line from the eye touching the ground at x, over a curved sea: height over the water at D
            z=eye+D*D/K**2+D*((g-tide-eye)/x-x/K**2)
            if z>best: best,where=z,(round(p.lat_deg,4),round(p.lon_deg,4),round(g,1),round(x,1))
        return best,where
    def sees(eye_m,body,distance_nm,visibility_nm,daylight,here=None,ground=None,tide_m=0.0,light_nm=None):
        a=real(eye_m,body,distance_nm,visibility_nm,daylight,here,ground,tide_m,light_nm)
        if a!='beyond' and ground is not None and here is not None and distance_nm>.3 and (a!='whole' or R.random()<.03):
            z,wh=mine(ground.layer,here,body.position,eye_m,tide_m); me='shut in' if z>=body.height_m else 'topsails' if z>body.deck_m else 'whole'
            asked.append((W['w'].clock.tick if 'w' in W else -1,str(getattr(body,'id','')),str(getattr(body,'name',''))[:30],a,me,round(z,1),round(body.deck_m,1),round(body.height_m,1),round(eye_m,1),round(distance_nm,2),wh))
        return a
    sight.sees=sees
    for m in (ships,sys.modules.get('freesail.world.orders'),sys.modules.get('freesail.world.boats')):
        if m is not None and getattr(m,'sees',None) is real: m.sees=sees
import freesail.world.scenarios as SC
o=SC.make_scenario_world
def mk(*a,**k): w=o(*a,**k); W['w']=w; return w
SC.make_scenario_world=mk
if day=='merchant': r=T.the_scenario_whole(T.GATE_5C_MERCHANT,36,T.GATE_5C_MERCHANT_SAVE_TICK)
elif day=='cruise': r=T.the_scenario_whole(T.GATE_5C_CRUISE,48,T.GATE_5C_CRUISE_SAVE_TICK)
elif day=='intent': r=T.the_scenario_whole(T.GATE_6A_INTENT,36,T.GATE_6A_INTENT_SAVE_TICK)
else: r=T.the_passage_under_the_fake_captain(T.GATE_5C_MERCHANT,36,T.GATE_6A_FAKE_CAPTAIN_ORDERS)
w=r[0] if isinstance(r,tuple) else r
json.dump(dict(digest=w.log.digest()[:16],log=[[e.tick,e.kind,str(e.actor),e.text] for e in w.log],asked=asked),open(f'{S}/out39/{t}-{day}.json','w')); print(t,day,w.log.digest()[:16],len(w.log),len(asked))
