# d52.py TREE DAY: a pinned day sailed, its log kept whole; at each line that a sail is out of sight or shut in, where she truly is
import sys,os,json,math; S='SCRATCH'; t,day=sys.argv[1:3]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from freesail.world import lookout as L, sight
from freesail.world.geo import Position,bearing_and_distance
K=sight.HORIZON_NM_PER_ROOT_METRE; rec=[]; o=L.Lookout._sails
def land(w,here,there,eye):
    from freesail.world.ships import _ground_and_tide
    g,tide=_ground_and_tide(w)
    if g is None: return None
    layer=g.layer; b,d=bearing_and_distance(here,there); n=max(2,int(d/50)); D=d/1852; best=-99; where=None
    for k in range(1,n):
        f=k/n; p=Position(here.lat_deg+f*(there.lat_deg-here.lat_deg),here.lon_deg+f*(there.lon_deg-here.lon_deg)); r,c=layer.global_index(p.lat_deg,p.lon_deg); h=float(layer.value(math.floor(r+.5),math.floor(c+.5)) or 0)-tide
        if h<=0: continue
        x=f*D; z=eye+D*D/K**2+D*((h-eye)/x-x/K**2)
        if z>best: best=z; where=(round(p.lat_deg,3),round(p.lon_deg,3),round(h),round(x,1))
    return round(best,1),where
def f(self,w,found,fresh,heading):
    said=dict(self._sail_said); known=dict(self._sail_known); last=dict(self._last_had) ; out=o(self,w,found,fresh,heading)
    for x in out:
        if 'out of sight' in x[2] or 'shut in' in x[2]:
            i=str(x[3].get('id')); fid='sail:'+i; v=w.vessels.get(i); own=w is not None
            r=dict(tick=w.clock.tick,text=x[2],id=i,level=said.get(fid),known=known.get(fid),day=str(w.daylight),vis=w.conditions.visibility_nm,eye=round(self.height_of_eye_m,1),last_nm=round(last[fid].distance_m/1852,2) if fid in last else None)
            if v is not None and v.position is not None:
                b,d=bearing_and_distance(w.position,v.position); r.update(name=v.name,kind=v.kind,what=v.what,done=v.done,nm=round(d/1852,2),brg=round(b),reach=round(K*(math.sqrt(self.height_of_eye_m)+math.sqrt(v.height_m)),2),mast=round(v.height_m,1),land=land(w,w.position,v.position,self.height_of_eye_m),rel_heading=round(math.degrees(heading)%360))
            rec.append(r)
    return out
L.Lookout._sails=f
if day.startswith('trial'):
    import tests.test_captain_trials as T; w=T.trial(day)
else:
    import tests.test_known_truths as T
    if day=='merchant': r=T.the_scenario_whole(T.GATE_5C_MERCHANT,36,T.GATE_5C_MERCHANT_SAVE_TICK)
    elif day=='cruise': r=T.the_scenario_whole(T.GATE_5C_CRUISE,48,T.GATE_5C_CRUISE_SAVE_TICK)
    elif day=='intent': r=T.the_scenario_whole(T.GATE_6A_INTENT,36,T.GATE_6A_INTENT_SAVE_TICK)
    else: r=T.the_passage_under_the_fake_captain(T.GATE_5C_MERCHANT,36,T.GATE_6A_FAKE_CAPTAIN_ORDERS)
    w=r[0] if isinstance(r,tuple) else r
json.dump(dict(digest=w.log.digest()[:16],log=[e.to_dict() for e in w.log],rec=rec),open(f'{S}/out52/{t}-{day}.json','w'),default=str); print(t,day,w.log.digest()[:16],len(w.log),len(rec),flush=True)
