# The door musters nobody, read at 7f4d0d13

`claude/pkg-148-outside-door`, the one commit above 9acae0f4 (`_askers_own` in `freesail/api/sail_keys.py`). Python 3.11, Linux; every probe on both trees.

**PASS by 7f4d0d13. No must, no should.**

## (a) A visitor still names his own ship: yes, in play and at the first line of an opened game

Tried, each asked in play and as the first line of the game opened by its checkpoint, by its acts and by its transcripts. The answers are the same as 9acae0f4's everywhere, and the visited deck was mustered every time.

| who, where, how he came | at | told his own ship's bearing |
|---|---|---|
| the player, aboard a brig, by our boat | page, prompt | yes, all four |
| the player, aboard OUR PRIZE, by our boat | page, prompt | yes, all four |
| the brig's captain, a model, aboard us, by her boat | his station's door | yes, all four |
| the brig's officer, a model, aboard us, by her boat | his station's door | yes, all four |
| our officer, a model, aboard the brig, by our boat | his station's door | yes, all four |
| the brig's captain aboard a third ship, moved by hand | his station's door | yes, in play and by the checkpoint (a move by hand is in no replay) |

A made-up name is "not in sight" in each. Our officer who HAS the prize is of the prize from then on, and names the Amazon, whose name that deck has had: the same on both trees.

Why no visitor can meet an unmustered deck: a ship with people of her own is mustered as she is made, so only the player's ship can be unmustered; and any seat taken, on any ship, musters her too (tried: the player's seat at three stations, a model at four, a model aboard another ship). The player himself goes across by an order, which musters her. The mark is kept in the checkpoint.

## (b) The door musters nobody by any other road that an asker can reach

536 readings in a game nobody has mustered (67 lines by eight askers, each read by `door_order` and with the switch set): 9acae0f4 mustered at 469, 7f4d0d13 at 30. The 30 are five lines of the hail's kind (`hail the ...`, `say to the ...`) by six askers AT A STATION, through `signals` and `stations.holder`; whoever is at a station has mustered the company by being seated. By the player at the prompt, "captain", there were none, and none by a standing order. It is not this commit's road, and was there before it.

## (c) The same day

The named test passes at 7f4d0d13 and fails at 9acae0f4 (`assert not w.people._built`), run on both. A day of three lines at the page and at the prompt, 900 seconds, replayed by its acts and by its transcripts: the same log, the same skill of the master's, no parting.

## What ran

`test_sail_keys_guards`, `test_sail_keys`, `test_sail_keys_orders`, by `-k "visitor or guards or musters or door or key"`: 198 passed.

## Not checked

Windows; an older build's save with a visitor in it; the whole run; 5e3cc047's words and the report.

## The probes

```python
# is the visited deck mustered, and does a visitor name his own ship there: in play, and at the first line of a game opened by each road
import os,sys,re,json,io,pathlib,tempfile; sys.path.insert(0,os.environ["TREE"])
from freesail.agents import tools,Harness,Fake,SamplingPolicy
from freesail.agents.model import Reply
import freesail.agents.agent as AG
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.api import sail_keys as SK
from freesail.world import movement as M, crews as K
from freesail.ui.server import Driver
from freesail.ui.console import Console
from tests.test_between_hulls import _brig_alongside,_run_until
from tests.test_visitor_ashore import call
quiet=lambda: Fake([lambda l,t: Reply()],loop=True)
def seat_(hull,mk,send=None):
    st=[send] if send else []
    def act(l,t):
        if "tool_results" in l or not st: return Reply()
        return Reply(calls=(call("submit_order",text=st.pop()),))
    h=Harness(hull,getattr(AG,mk)(SamplingPolicy.in_lockstep(300,"urgent"),world=hull),Fake([act],loop=True)); h.model_name,h.door="fake","runner"; h.start(); return h
built=lambda w:{i:h.people._built for i,h in w.hulls.items()}
def own_name(w,p): return M.hull_of(w,p.home).ship.name
def find(w,name): return next(p for p in w.registry.persons() if p.name==name)
def ask(w,name,door):
    p=find(w,name); own=own_name(w,p); other=[v.name for v in w.vessels.vessels if v.name!=own and str(v.id)!=str(p.hull)]
    b=built(w); deck=built(w).get(p.hull); qs=[f"what is the bearing of the {n}" for n in (own,"Zyx",*other[:1])]
    if door=="page": d=Driver(w); d.hold(); d.emit_snapshot=lambda *a,**k:None; r=[(lambda e:e.text if e else None)(d.submit(q)) for q in qs]
    elif door=="prompt":
        r=[]
        for q in qs: o=io.StringIO(); c=Console(w,out=o); c.handle_line(q); r.append(" ".join(o.getvalue().split())[-60:])
    else:
        aboard,h=M.harness_of(w,p); r=[str(tools.call(h.world,h.station.name,"submit_order",{"text":q})) for q in qs]
    return f"deck mustered {deck} | "+" | ".join(str(x)[-62:] for x in r)
def roads(lab,w,name,doors):
    print("##",lab,"| in play mustered",built(w))
    f=pathlib.Path(tempfile.mkdtemp())/"g.json"; replay.save_to_file(w,f); d=json.loads(f.read_text())
    mk={"play":lambda:w,"checkpoint":lambda:replay.load_report(f,ship_factory)[0],"acts":lambda:replay.replay(json.loads(json.dumps(d)),ship_factory,road=replay.BY_ACTS),"transcript":lambda:replay.replay(json.loads(json.dumps(d)),ship_factory,road=replay.BY_TRANSCRIPT)}
    for dr in doors:
        for r in ("checkpoint","acts","transcript","play"):
            try: print("  ",dr,r,ask(mk[r](),name,dr),flush=True)
            except Exception as x: print("  ",dr,r,"RAISE",type(x).__name__,str(x)[:200],flush=True)
def s1():
    w,b,hull=_brig_alongside(); w.run(60); me=w.people.captain; e=w.submit("send the boat to the brig with the captain"); _run_until(w,lambda: me.hull==hull.id,1.5); roads("the player aboard the brig",w,me.name,("page","prompt"))
def s2(mk="captain"):
    w,b,hull=_brig_alongside(); w.run(60); h=seat_(hull,mk,"send the boat to the frigate with the captain" if mk=="captain" else None); m=hull.stations.holder(h.station.name)
    if mk!="captain": w.world_order(f"person: {m.name} comes aboard the {w.ship.name}")
    _run_until(w,lambda: m.hull==w.own.id,1.5); roads("the brig's "+mk+" aboard us",w,m.name,("station",))
def s3(how):
    w,b,hull=_brig_alongside(); e=w.world_order('ship: a frigate "Lynx" of Britain at 49 30 N 5 29.5 W, bound for Falmouth'); print(e.text[:100]); w.run(61); K.station_world(w,"Lynx"); lynx=w.vessels.find("Lynx").crew; h=seat_(hull,"captain"); m=hull.stations.holder("captain")
    before=built(w); e=w.world_order(f"person: {m.name} comes aboard the Lynx"); print("third hull before",before,e.text[:120]); w.run(5); roads("the brig's captain aboard a third ship nobody has asked for",w,m.name,("station",))
def s4():
    w,b,hull=_brig_alongside(); w.run(60); h=seat_(w,"officer"); m=w.stations.holder(h.station.name); e=w.world_order(f"person: {m.name} comes aboard the X"); print(e.text[:120],"brig before"); w.run(5); roads("our officer aboard the brig",w,m.name,("station",))
def s5():
    from tests.test_prizes import _frigate
    w=_frigate(7); w.submit("set plain sail"); w.submit("heave to"); lat,lon=w.position.lat_deg+0.2/60,abs(w.position.lon_deg)
    at=f"{int(lat)} {lat%1*60:.2f} N {int(lon)} {lon%1*60:.2f} W"; w.world_order(f'ship: a merchant brig "X" of France at {at}, bound for Brest'); w.world_order('ship "X": intent bound for Brest'); w.run(61); w.world_order('ship "X": order heave to for a watch'); w.run(120); w.world_order('ship "X": order strike the colours'); w.run(5); w.world_order("person: Mr Ward comes aboard as officer of the watch")
    h=seat_(w,"officer"); w.run(10); print(w.submit("take possession of her").text[:120]); m=next(p for p in w.registry.persons() if M.harness_of(w,p) and M.harness_of(w,p)[1] is h); print("he",m.name,"home",m.home,"hull",m.hull,h.station.name); roads("our officer, a prize's captain",w,m.name,("station",))
for f in (s1,s2,lambda:s2("officer"),lambda:s3(""),s4,s5):
    try: f()
    except Exception as x: import traceback; traceback.print_exc(limit=-3)
```

More scenes, put in place of its own from `s1` or `s2` on:

```python
def lynxsea():
    w,b,hull=_brig_alongside(); w.world_order('ship: a frigate "Lynx" of Britain at 49 30 N 5 29.5 W, bound for Falmouth'); w.world_order('ship "Lynx": intent bound for Falmouth'); K.station_world(w,"Lynx"); return w,hull,w.vessels.find("Lynx").crew
def s3(hold):
    w,hull,lynx=lynxsea(); m=hull.people.captain; print("## third hull; mustered at first",built(w)); 
    if hold=="sea": w.run(61); h=seat_(hull,"captain"); print("mustered before he goes",built(w)); M.put_aboard(w,m,lynx); print("mustered the moment he is aboard",built(w)); w.run(120); roads("the brig's captain aboard a third ship (by the function every road has)",w,m.name,("station",))
def s2b():
    w,b,hull=_brig_alongside(); w.run(60); h=seat_(hull,"officer"); m=hull.stations.holder(h.station.name); print("mustered",built(w)); hull.submit(f"send the boat to the frigate with {m.name}",actor="the captain"); _run_until(w,lambda: m.hull==w.own.id,1.5); roads("the brig's officer aboard us, by her boat",w,m.name,("station",))
def s4():
    w,b,hull=_brig_alongside(); w.run(60); h=seat_(w,"officer"); m=w.stations.holder(h.station.name); print(w.submit(f"send the boat to the brig with {m.name}").text[:100]); _run_until(w,lambda: m.hull==hull.id,1.5); roads("our officer aboard the brig, by our boat",w,m.name,("station",))
def s5():
    from tests.test_prizes import _frigate
    w=_frigate(7); w.submit("set plain sail"); w.submit("heave to"); lat,lon=w.position.lat_deg+0.2/60,abs(w.position.lon_deg)
    at=f"{int(lat)} {lat%1*60:.2f} N {int(lon)} {lon%1*60:.2f} W"; w.world_order(f'ship: a merchant brig "X" of France at {at}, bound for Brest'); w.world_order('ship "X": intent bound for Brest'); w.run(61); w.world_order('ship "X": order heave to for a watch'); w.run(120); w.world_order('ship "X": order strike the colours'); w.run(5); w.world_order("person: Mr Ward comes aboard as officer of the watch"); w.run(5); print(w.submit("take possession of her").text[:80]); w.run(60)
    x=w.vessels.find("X").crew; h=seat_(w,"officer"); m=w.stations.holder(h.station.name); print("he",m.name,"mustered",built(w),w.submit(f"send the boat to the X with {m.name}").text[:120]); _run_until(w,lambda: m.hull==x.id,1.5); roads("an officer of ours visiting the prize",w,m.name,("station",))
for f in (s2b,lambda:s3("sea"),s4,s5):
    try: f()
    except Exception as x: import traceback; traceback.print_exc(limit=-3)
```

```python
# our own company not yet mustered when another ship's man comes aboard us
from freesail.world.scenarios import load_scenario,make_scenario_world
def fresh(ship_by="run"):
    w=make_scenario_world(load_scenario("data/scenarios/naval-cruise.yaml"),seed=7); p=w.position
    at=f"{abs(p.lat_deg)+.4/60:.4f} {'N' if p.lat_deg>0 else 'S'} {abs(p.lon_deg)+.3/60:.4f} {'E' if p.lon_deg>0 else 'W'}"
    e=w.world_order(f'ship: a merchant brig "Xyl" of Britain at {at}, bound for Falmouth'); print(e.text[:90]); w.world_order('ship "Xyl": intent bound for Falmouth'); print("mustered after the ship is put",built(w)); K.station_world(w,"Xyl"); return w,w.vessels.find("Xyl").crew
for mk in ("captain","officer"):
    w,x=fresh(); print("her hull made",built(w)); h=seat_(x,mk); m=x.stations.holder(h.station.name); print("seated",built(w)); w.run(3); print("run 3 s",built(w))
    b0=built(w); M.put_aboard(w,m,w.own); print("## the brig's",mk,"aboard us, ours before",b0["the ship"],"the moment he is aboard",built(w)["the ship"],"visiting",h.visiting); print("  ",ask(w,m.name,"station"))
    f=pathlib.Path(tempfile.mkdtemp())/"g.json"; replay.save_to_file(w,f); print("   checkpoint",ask(replay.load_report(f,ship_factory)[0],m.name,"station"))
# a man with no seat (the player as the captain) gone from a ship newly made; and the mark forced off, to show what the new line would do
w,x=fresh(); h=seat_(x,"captain"); m=x.people.captain; w.run(3); M.put_aboard(w,m,w.own); w.people.__dict__["_built"]=False; print("## the mark put off by hand:",ask(w,m.name,"station"))
from tests.test_prizes import _frigate
w=_frigate(7); w.submit("set plain sail"); w.submit("heave to"); lat,lon=w.position.lat_deg+0.2/60,abs(w.position.lon_deg)
at=f"{int(lat)} {lat%1*60:.2f} N {int(lon)} {lon%1*60:.2f} W"; w.world_order(f'ship: a merchant brig "X" of France at {at}, bound for Brest'); w.world_order('ship "X": intent bound for Brest'); w.run(61); w.world_order('ship "X": order heave to for a watch'); w.run(120); w.world_order('ship "X": order strike the colours'); w.run(5); print(w.submit("take possession of her").text[:80]); w.run(60)
c=w.vessels.find("X").crew; me=w.people.captain; print("we send",w.submit("send the boat to the X with the captain").text[:100]); _run_until(w,lambda: me.hull==c.id,1.5); roads("our captain, the player, aboard our prize",w,me.name,("page","prompt"))
```

```python
# does the door's reading muster anybody: every form, every sort of asker, a company not yet mustered; and the page's and prompt's day replayed by its acts
import sys,traceback; from q1 import *
from freesail.api import sail_keys as SK
from freesail.world.scenarios import load_scenario,make_scenario_world
from freesail.core import replay
from freesail.api.session import ship_factory
import tempfile,pathlib
from freesail.world.people import People
def fresh(): return make_scenario_world(load_scenario("data/scenarios/naval-cruise.yaml"),seed=7)
w=fresh(); name=[v.name for v in w.vessels.vessels if v.name!=w.ship.name][0]; print("a ship on the sea",name,"mustered",w.people._built)
who=[]; real=People._build
def spy(s):
    if not s._built: who.append([f"{f.filename.rsplit('/',1)[-1]}:{f.lineno}" for f in traceback.extract_stack(limit=9)][:-1])
    return real(s)
People._build=spy; n=0; bad=[]
for actor in ("captain","the captain","the officer of the watch","the master","the lookout","the officer of the watch (the player)","the master (the player)","standing order 'x'"):
    for f,t in {**FORMS,"key":"chase sail-00000000","plain":"wear ship"}.items():
        line=t.replace("{}","the "+name); n+=1; who.clear()
        g,guess=SK.door_order(w,line,actor)
        with SK.as_of_no_ship(w,guess or "x",actor): pass
        if w.people._built: bad.append((actor,f,who[0] if who else None)); w.people._built=False; w.people.registry.by_home[w.people.hull_id]=[]
from collections import Counter; print("readings",n,"by asker",Counter(b[0] for b in bad),"by road",Counter(str(b[2][-4:]) for b in bad))
People._build=real
for door in ("page","prompt"):
    w=fresh(); o=io.StringIO(); d=Driver(w); d.hold(); d.emit_snapshot=lambda *a,**k:None; c=Console(w,out=o)
    for l in (f"what is the bearing of the {name}",f"chase the {name}","take a sight for the longitude"): d.submit(l) if door=="page" else c.handle_line(l)
    w.run(900); f=pathlib.Path(tempfile.mkdtemp())/"g.json"; replay.save_to_file(w,f); dt=json.loads(f.read_text())
    print(door,"replayed the same day",{r:(lambda g:(g.log.digest()==w.log.digest(),g.navigation.master.skill==w.navigation.master.skill,replay.parting_words(dt,g,None)))(replay.replay(json.loads(json.dumps(dt)),ship_factory,road=r)) for r in (replay.BY_ACTS,replay.BY_TRANSCRIPT)})
for st in ("officer","master","lookout"):
    w=fresh(); seat_player(w,st,"browser"); print("the player seated",st,"mustered",w.people._built)
for mk in ("captain","officer","lookout","master"):
    w=fresh(); model(w,getattr(AG,mk)); print("a model at",mk,"mustered",w.people._built)
```
