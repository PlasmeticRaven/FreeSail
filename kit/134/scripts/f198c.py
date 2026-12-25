"""Fault 198, a MEASURE and no build: a far ship on a leg at sea reads the ten minutes ahead of her, over
the ground with the stream, against the chart's shore. install("watch") records and changes nothing;
install("act") has her go about, or bear to the nearest clear course, or keep her place.
Counters by ship in REC."""
import math, time
from freesail import units
from freesail.world import ships as SH
from freesail.world.geo import bearing_and_distance, destination
from freesail.world.sights import greenwich_time
NM=units.NAUTICAL_MILE
NEAR=3.0*NM; AHEAD_S=600.0; BERTH=0.5*NM; HOLD_S=1200.0
REC={}; COST=[0,0.0,0,0.0]   # near readings n, seconds; line readings n, seconds
MODE="watch"; ORIG=None
def rec(v): return REC.setdefault(v.id,{"name":v.name,"min":0,"beat":0,"near3":0,"beat_near3":0,"beat_near1":0,"foul_beat":0,"foul_lay":0,"foul_both":0,"over":0,"over_beat":0,"over_lay":0,"first_foul":None,"first_over":None})
def in_port(world,at):
    for p in (getattr(getattr(world,"dealings",None),"ports",None) or {}).values():
        a=p.anchorage.position
        if bearing_and_distance(at,a)[1]<=bearing_and_distance(a,p.outer_road.position)[1]+NM: return True
    return False
def clear(world,here,course,kn,wf,room,most=BERTH,ahead=AHEAD_S):
    e=units.knots_to_ms(kn)*math.sin(math.radians(course)); n=units.knots_to_ms(kn)*math.cos(math.radians(course))
    tide=getattr(world,"tide",None)
    if tide is not None:
        se,sn=tide.stream_at(here,greenwich_time(world)); e+=se; n+=sn
    to=here.advanced(e*ahead,n*ahead); berth=min(most,0.8*room)
    t=time.perf_counter(); hit=world.chart.line_shore(here,to,berth); COST[2]+=1; COST[3]+=time.perf_counter()-t
    return hit is None
def tick(self,world,dt):
    if self.done or not self.plan or self.plan[0][0]!="to" or self.detail!="far" or self.pace_override_kn is not None or world.chart is None: return ORIG(self,world,dt)
    r=rec(self); r["min"]+=dt/60; here=self.position
    t=time.perf_counter(); got=world.chart.coast_distance(here); COST[0]+=1; COST[1]+=time.perf_counter()-t
    room=math.inf if got is None else got[0]
    wf,wms=self._wind_at(world); kn_w=units.ms_to_knots(wms); keep=self.tack; brg,dist=bearing_and_distance(here,self.plan[0][1])
    course=self._course_for(brg,wf,kn_w); tack=self.tack; self.tack=keep
    d=world.chart.depth_at(here)
    if d is not None and d<0:
        r["over"]+=dt/60; r["over_beat" if tack else "over_lay"]+=dt/60; r["first_over"]=r["first_over"] or world.clock.tick
    if tack: r["beat"]+=dt/60
    held=getattr(self,"_f198",None)
    if room>=NEAR:
        self.__dict__.pop("_f198",None); return ORIG(self,world,dt)
    r["near3"]+=dt/60
    if tack: r["beat_near3"]+=dt/60; r["beat_near1"]+=(dt/60 if room<NM else 0)
    port=in_port(world,here)
    if port and not tack: return ORIG(self,world,dt)  # a port's track, from mark to mark, is its own
    most=units.CABLE if port else BERTH
    speed=self.pace_kn(course,wf,kn_w)
    foul=not clear(world,here,course,speed,wf,room,most)
    if foul and dist<AHEAD_S*units.knots_to_ms(max(1.0,speed)) and not tack:
        # her mark is nearer than the ten minutes: read to the mark
        berth=min(most,0.8*room); foul=world.chart.line_shore(here,self.plan[0][1],berth,skip_end_m=2*units.CABLE) is not None
    if foul:
        r["foul_beat" if tack else "foul_lay"]+=dt/60; r["first_foul"]=r["first_foul"] or world.clock.tick
    if MODE=="watch": return ORIG(self,world,dt)
    # within ten miles of the end of her plan and no nearer it by a quarter mile in two hours: today's way in
    end=next((q[1] for q in reversed(self.plan) if q[0]=="to"),None)
    if end is not None:
        far=bearing_and_distance(here,end)[1]; best=getattr(self,"_f198best",None)
        if best is None or best[2]!=(end.lat_deg,end.lon_deg) or far<best[0]-0.25*NM: self.__dict__["_f198best"]=best=(far,world.clock.tick,(end.lat_deg,end.lon_deg))
        if far<=10*NM and (getattr(self,"_f198free",False) or world.clock.tick-best[1]>7200):
            if not getattr(self,"_f198free",False): self.__dict__["_f198free"]=True; r["freed"]=world.clock.tick
            return ORIG(self,world,dt)
    beat=self.polar.beat_deg(kn_w); use=None
    if d is not None and d<0: return ORIG(self,world,dt)  # over the land already: never held there
    # the look ahead shortened where the ten minutes are foul both ways: short boards, as in a narrow water
    LOOKS=((AHEAD_S,most),(300.0,min(most,units.CABLE)),(120.0,min(most,0.5*units.CABLE)))
    if tack:
        if held and world.clock.tick<held[1]: tack=held[0]
        for ahead,b in LOOKS:
            for t2 in (tack,-tack):
                c2=(wf+t2*beat)%360
                if clear(world,here,c2,self.pace_kn(c2,wf,kn_w),wf,room,b,ahead):
                    use=c2
                    if t2!=tack: self.__dict__["_f198"]=(t2,world.clock.tick+(HOLD_S if ahead==AHEAD_S else ahead))
                    break
            if use is not None: break
        if use is None: use="hold"
    elif foul:
        use="hold"
        for ahead,b in LOOKS:
            for off in range(0,100,10):
                done=False
                for sg in (1,-1):
                    c2=(course+sg*off)%360
                    if off and abs(units.rad_to_deg(units.wrap_pi(math.radians(c2-wf))))<beat: continue
                    if clear(world,here,c2,self.pace_kn(c2,wf,kn_w),wf,room,b,ahead): use=c2; done=True; break
                if done: break
            if use!="hold": break
    if use is None: return ORIG(self,world,dt)
    if use=="hold": r["foul_both"]+=dt/60; return None
    self._course_for=lambda *a,_c=use: _c
    try: return ORIG(self,world,dt)
    finally: del self.__dict__["_course_for"]
def install(mode):
    global ORIG,MODE
    MODE=mode
    if ORIG is None: ORIG=SH.Vessel.tick; SH.Vessel.tick=tick
    REC.clear(); COST[:]=[0,0.0,0,0.0]
