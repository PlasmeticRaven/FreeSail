# The reader's twenty-seventh verdict: a guess answered as a name of no ship (carried fault 175, bc86b6ab)

Read and played on the stage e61435ab (tree d29d6058), against 24081281 for the mirror (382b0228) and b074ef51 for the three small commits, on Python 3.11.18. OBSERVED unless I say READ or INFERRED. Models were stand-ins; no agent program was started.

My measure: two seas alike but for one brig's name, Fly on one and Quorra on the other. The same words, "the Fly", are typed on both. Nothing the asker can read may differ.

**FAIL: two musts, one should, two mays.** For the captain, at the page, the typed prompt and the captain's station, the mirror is right to the letter, and so are its saves. It fails at every other station, and for a player asleep.

## MUST

**M1. At any station but the captain's, the answer still tells that the ship exists.** The master, with a Fly 40 miles off and out of sight, says "take possession of the Fly":

- *a Fly on the sea:* "No ship named 'the fly' is in sight.", and nothing in the log;
- *no Fly:* "The master may not take possession of the Fly without the captain: it is the captain's to give.", and a line in the log.

| asked at | five cables off | 40 miles off |
|---|---|---|
| the officer's station, a model with the deck | 13 of 65 forms differ | 9 of 65 |
| the lookout's | 14 | 9 |
| the master's | 14 | 9 |
| the officer's **seat**, a player with the deck | 13 | 9 |

At the seat without the deck it is the same, seen through `ui.server.Driver` itself. The cause: such a refusal is written as `agent.refused`, and `_AS_OF_NO_SHIP` (`api/sail_keys.py`) takes only `order.rejected` and `query.`, so the door's old sentence stands. The tests ask only the captain's station. *Least mend, tried in a copy:* add `"agent.refused"` to that tuple. All eight counts above fall to nought, and the seat's saves open alike. A test should ask the officer's station and the seat.

**M2. A guess does not wake a sleeping player; a made-up name does.** `sleep` answers "Your next order wakes you". Then "make out the Fly", a sail five cables off:

- *a Fly:* refused, still asleep in the cabin, told nothing;
- *no Fly:* refused in the same words, awake, "You wake, on the quarterdeck."

It tells the two apart, and the game's promise is broken. The waking happens on the copy alone (`World.submit`, `needs.heard_order`). *Least mend:* wake the player in the game too, before the copy is made, and in the replay of the kept line (`replay._give`). Look at it again when the sleep's branch (87dfbf87) comes in, which changes that same call.

## SHOULD

**S1. Five plants that no test caught.** The first three are M1's own roads:

| planted | ran |
|---|---|
| the page's own road for a seat dropped (`server.py`, `give=`) | 15 passed |
| the typed prompt's road for a seat dropped (`console.py`) | 7 passed |
| the station's own tool dropped, the plain order given instead (`tools.py`) | 2 passed |
| the page sends the answer though it is in the log, so it shows twice | 16 passed |
| the kept line's data not decoded in a replay | 4 passed; I saw no line it would change |

For these I ran the tests chosen by name, not the whole files.

## MAY

1. With the clock stopped by a fault in the game, a made-up name is told "The clock is stopped…", and a guess is told that nothing in sight answers. Nothing is written for either. One line at the head of `refused` would do it.
2. The save file itself tells the two apart: a guess is kept as a line, a made-up name as an order. The report says so. I know no door that shows it to a player.

## The questions, in order

**(1) By play at each door, in sight and far.** 65 forms. The page, the typed prompt and the captain's station: answer, log (words, actor, data), journal and book the same, none differing at five cables or 40 miles. The standing orders' entry: 720 compared, none differing. A model captain of another ship: the same.

*Saved and opened.* Eight orders at the page, at the prompt, at the seat, by a model captain in its own turns, and by a consort's model captain. By checkpoint, by the acts and by the transcript: each line there once, under its asker, with its data, the log the same, and the same five minutes on.

**(2) The three things not run.**
- *The seated player's road:* it fails, M1. What it does keep replays well.
- *The page:* in Chromium, a refused guess stands once in the page's log, a reading once, both once after a reload, and the two pages read alike.
- *A station's kept act:* replayed by both roads, the line once, under the captain; also on the consort, whose own log is the same by the acts.

**(3) Can the copy leak?** I found no way. For 25 guesses at each of the page, the seat and the captain's station, near and very near (the boat, hails, firing and engaging among them), I held the kept line back and compared the whole of the game's saved state before and after. It was the same bytes each time. Python's own random state did not move, and no file was opened for writing, no socket and no program. "Belay that" after a guess finds the same work as after a made-up name.

**(4) The three small commits.** All four of my last plants are caught now:

| planted | |
|---|---|
| an id let through at the firing | 1 fails |
| only chase and keep station asked | 8 fail |
| only the first order asked | 1 fails |
| an officer's order not asked | all 4 cases fail |

The mirror's own: the line not kept, 3 fail; the copy not made blind, 4; a station's line kept twice, 1; the replay losing the asker, 1; the old sentence everywhere, 3.

**(5) The two restated tests: nothing given up but the reversed rule.** In `test_sail_keys.py`, "no line names her" became: the only lines that hold her id or name are the asker's own refused orders, and as many as for the made-up name. In `test_sail_keys_orders.py`, "no refusal logged" became: the log's new lines are the other sea's, whole; the answer is printed once, where it was only "printed" before. The second is stronger than it was.

## Not checked

The copy's timing, and the door's old sentence where no copy can be made (named as known); my older must (its own hash comes next); Windows; a whole suite. The surgeon's and other stations were not asked. No consent file is touched. I ran `test_sail_keys_orders`, `test_sail_keys` and `test_sail_keys_pairs` whole: 179 passed.

## The probes

```python
# ---- tw25.py
import os,sys; R=os.environ["TREE"]; sys.path.insert(0,R)
import tests.test_sail_keys_orders as T, tests.test_sail_keys_pairs as Q
from freesail.api import sail_keys as SK
from freesail.core.events import Severity
E='standing order "x": every 3 minutes then {}'
F=dict(Q.DECK); F.update({f"boat:{k}":v for k,v in Q.BOAT.items()})
F.update({"send boat":"send the boat to {}","send boat with":"send the boat to {} with the mate","signal":"signal to {}: heave to","make sig":"make the signal to {} to heave to","private":"show {} the private signal","alongside":"come alongside {}","lay alongside":"lay her alongside {}","engage":"engage {}","fire at":"fire at {}","fire into":"fire a broadside into {}","shot across":"fire a gun across the bows of {}","follow":"follow {}","steer for":"steer for {}","close":"close with {}","bear down":"bear down on {}","avoid":"keep clear of {}","go aboard":"go aboard {}","board":"board {}","speak":"speak {}","hail2":"hail {}","identify":"identify {}","colours":"show our colours to {}","fix":"take a fix by {} and the Lizard","range":"the range of {}","dist":"the distance of {}","course":"shape a course for {}","anchor":"anchor off {}","tow":"take {} in tow","tell":"tell {} to heave to","ask":"ask {} her name","prize":"send a prize crew to {}","report":"report {}","log":"note in the log that {} is in sight","nested":'standing order "y": every 3 minutes then chase {}',"two":"set the jib; chase {}; take in the jib","two2":"chase {}; the bearing of {}","when":"chase {} and hoist our colours"})
def norm(s,n):
    import re
    for a in (n,n.lower(),n.upper()): s=s.replace(a,"@")
    return re.sub(r"[ \t]+"," ",s)
def state(w):
    s=w.ship
    return (round(float(s.heading),6),tuple(round(getattr(w.position,k),7) for k in("lat_deg","lon_deg")),[ (round(float(v.heading_deg if hasattr(v,"heading_deg") else 0),4),str(getattr(v,"intent","")).replace(v.name,"@")) for v in w.vessels.vessels],w.navigation and str(getattr(w.navigation,"chasing",None)),str((s.extra or {}).get("chase"))[:80])
def run(form,ship,said,nm,when,cond="every 3 minutes",secs=560,give=False,door=T._at_the_page):
    w=T._sea((), nm) if when=="before" else T._sea((ship,),nm)
    n=len(w.log.all()); line=f'standing order "x": {cond} then '+form.replace("{}",said)
    e=door(w,line); a=e.text if hasattr(e,"text") else str(e)
    if when=="before": T._brig(w,ship,150.0,nm)
    if give: T._gives_her_name_as(w,next(v for v in w.vessels.vessels if v.name==ship),ship) if when!="before" else None
    w.run(secs); return w,a,[(x.tick,x.kind,str(x.actor),x.text) for x in w.log.all()[n:]]
if __name__=="__main__":
    lo,hi=int(sys.argv[1]),int(sys.argv[2]); items=list(F.items())[lo:hi]
    for k,f in items:
        for when,nm in (("after",.5),("before",.5),("after",.04)):
            r=[]
            for ship,said in (("Fly","the Fly"),("Quorra","the Fly")):   # the same words; she is so called, or not
                try: w,a,L=run(f,ship,said,nm,when); r.append((norm(a,"zz"),[(t,kk,ac,x.replace(ship,"@SHIP") if ship=="Quorra" else x) for t,kk,ac,x in L],state(w)))
                except Exception as x: r.append(("RAISE "+type(x).__name__+str(x)[:80],[],None))
            a,b=r
            entry=a[0]==b[0]; log=[y for y in a[1] if y not in b[1]][:2],[y for y in b[1] if y not in a[1]][:2]; done=a[2]==b[2]
            mark="ok  " if entry and not log[0] and not log[1] and done else "DIFF"
            fires=[(kk,x[:90]) for t,kk,ac,x in a[1] if "standing order" in ac.lower() or "standing order" in x.lower()][1:2]
            print(mark,k,when,nm,"| entry same",entry,"| state same",done,"|",("" if mark=="ok  " else f"ONLY FLY {log[0]} ONLY OTHER {log[1]}")[:700],"|",a[0][:70] if not a[1] else fires,flush=True)
# ---- m1.py
# twin seas: the same words, a ship so called or not; answer, log, journal, book, inputs; then saved and opened by three roads
from tw25 import *
import io,json,pathlib,tempfile,contextlib
from freesail.ui.console import Console
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.agents.seat import seat_player
def prompt(w,line): o=io.StringIO(); Console(w,out=o).handle_line(line); return o.getvalue()
def seated(w,line):
    # as ui.server.Driver.submit does for a player seated at a station
    s=w.player_seat; a=s.order_actor; g,guess=SK.door_order(w,line,a)
    if guess is not None: return SK.refused(w,line,guess,a,give=lambda c,said:c.player_seat.route(said)).text
    e=s.route(g); return e.text if e is not None else "None"
DO={"page":lambda w,l:T._at_the_page(w,l).text,"station":T._at_the_station,"prompt":prompt,"seat":seated}
X={"accent":"chase the Flŷ","half":"chase the Fl","fire":"fire at the Fly","gun":"fire a gun at the Fly","hailq":"hail the Fly","boat2":"send the boat to the Fly with a letter","sayto":"say to the Fly: good day","sleepy":"make out the Fly and tell me","bk":"standing orders","jrn":"the log"}
def inp(e):
    if "line" in e: return ("LINE",e["line"].get("actor"),e["line"]["kind"],e["line"]["text"])
    return ("ORDER",e.get("actor"),e.get("order"),"")
def run(dn,nm,keep=None):
    A,B=T._sea(("Fly",),nm),T._sea(("Quorra",),nm); bad=tot=lines=0
    for w in (A,B):
        if dn=="seat": seat_player(w,"officer"); w.submit("you have the deck")
        if dn=="station": T._at_the_station(w,"the wind")
    for k,f in {**F,**X}.items():
        line=f.replace("{}","the Fly"); tot+=1; r=[]
        for w in (A,B):
            n,j,i=len(w.log.all()),len(w.journal),len(w.inputs)
            try: a=DO[dn](w,line)
            except Exception as x: a="RAISE "+type(x).__name__+str(x)[:100]
            r.append((a,[(e.kind,e.text,e.actor,json.dumps(e.data,sort_keys=True,default=str)) for e in w.log.all()[n:]],[x for x in w.journal[j:]],[x.text for x in w.standing.book.rules],str(state(w)[0:2]))); lines+=sum("line" in e for e in w.inputs[i:]) if w is A else 0
        if r[0]!=r[1]: bad+=1; print("DIFF",dn,nm,k,[(str(p)[:330],str(q)[:330]) for p,q in zip(*r) if p!=q][:2],flush=True)
        for w in (A,B): w.run(5)
    print("==",dn,nm,"forms",tot,"differ",bad,"kept lines",lines,"log same",[(e.tick,e.kind,e.text) for e in A.log.all()]==[(e.tick,e.kind,e.text.replace("Quorra","Fly")) for e in B.log.all()],flush=True)
    d=pathlib.Path(tempfile.mkdtemp()); 
    for nme,w in (("Fly",A),("Quorra",B)):
        p=d/(nme+".json"); replay.save_to_file(w,p); dg=w.log.digest(); K=lambda g:[(e.tick,e.kind,e.text,e.actor) for e in g.log.all() if e.kind.startswith(("order.rejected","query."))]
        live=K(w); w.run(120); dl=w.log.digest(); out={}
        for road in ("checkpoint","acts","transcript"):
            try:
                if road=="checkpoint": g,rep=replay.load_report(p,ship_factory); how=rep.how,[x for x in rep.words if "part" in x]
                else: g=replay.replay(json.load(open(p)),ship_factory,road=replay.BY_ACTS if road=="acts" else replay.BY_TRANSCRIPT); how="replay"
                same=g.log.digest()==dg; kl=K(g)==live; g.run(120); out[road]=(how,same,kl,"later",g.log.digest()==dl)
            except Exception as x: out[road]=("ERR",type(x).__name__,str(x)[:200])
        print("  saved",dn,nm,nme,"refusals and readings",len(live),out,flush=True)
if __name__=="__main__":
    for dn in sys.argv[1].split(","):
        for nm in (.5,40.0): run(dn,nm)
# ---- m3.py
# can the copy leak? the game's own pickled state before and after, the line itself held back; files, sockets, programs watched
from m1 import *
from freesail.core.replay import checkpoint_bytes
import hashlib
W=[]
def hook(ev,args):
    if ev=="open" and isinstance(args[1],str) and any(c in args[1] for c in "wax+"): W.append(("open",str(args[0])[-80:]))
    elif ev=="open" and args[1] is None and isinstance(args[2],int) and args[2]&3: W.append(("open",str(args[0])[-80:]))
    elif ev in("socket.connect","subprocess.Popen","os.system","os.exec","os.posix_spawn","os.mkdir","os.rename","os.remove"): W.append((ev,str(args)[:80]))
sys.addaudithook(hook)
h=lambda w: hashlib.sha256(checkpoint_bytes(w)).hexdigest()[:12]
for dn in ("page","seat","station"):
    for nm in (.04,.5):
        w=T._sea(("Fly",),nm); 
        if dn=="seat": seat_player(w,"officer"); w.submit("you have the deck")
        if dn=="station": T._at_the_station(w,"the wind")
        rd=type(w).record_driver; n=tried=0; bad=[]; import random; 
        type(w).record_driver=lambda self,*a,**k: type("E",(),{"text":"held back"})()
        tc=replay.trial_copy; made=[0]
        def tcc(*a,**k): made[0]+=1; return tc(*a,**k)
        replay.trial_copy=tcc
        assert h(w)==h(w),"the state's bytes are not steady"
        for k,f in {**F,**X}.items():
            line=f.replace("{}","the Fly"); g,guess=SK.door_order(w,line,"captain")
            if guess is None: continue
            tried+=1; W.clear(); a=h(w); st=random.getstate()
            try: DO[dn](w,line)
            except Exception as x: bad.append((k,"RAISE",str(x)[:100]))
            if h(w)!=a: bad.append((k,"STATE"))
            if random.getstate()!=st: bad.append((k,"RANDOM"))
            if W: bad.append((k,list(W)[:3]))
        type(w).record_driver=rd; replay.trial_copy=tc
        print(dn,nm,"guesses tried",tried,"copies made",made[0],"bad",bad,flush=True)
# ---- m4.py
from m1 import *
from freesail.agents import tools, Harness, Fake, SamplingPolicy, call, reply
from freesail.agents.agent import officer
from freesail.ui.server import Driver
print("### the server's own Driver, a player at the officer's seat; one sea has a Fly, 40 miles off or five cables")
for nm in (.5,40.0):
  for form in ("take possession of the Fly","chase the Fly","send the boat to the Fly","hail the Fly: what ship is that?"):
    r=[]
    for ship in ("Fly","Quorra"):
        w=T._sea((ship,),nm); seat_player(w,"officer"); d=Driver(w); n=len(w.log.all()); e=d.submit(form); r.append((e.kind,e.text[:150],[(x.kind) for x in w.log.all()[n:]]))
    print(nm,form,"SAME" if r[0]==r[1] else "DIFFERS",*r,sep="\n     ",flush=True)
print("### a model at the officer's station (its own tool)")
for form in ("take possession of the Fly","chase the Fly","send the boat to the Fly","hail the Fly: what ship is that?","make out the Fly"):
    r=[]
    for ship in ("Fly","Quorra"):
        w=T._sea((ship,),.5); H=Harness(w,officer(SamplingPolicy.in_lockstep(600,"notable","urgent"),world=w),Fake([reply("")],loop=True)); H.start(); n=len(w.log.all()); a=str(tools.call(w,H.station.name,"submit_order",{"text":form})); r.append((a[:200],[(x.kind,x.text[:80]) for x in w.log.all()[n:]]))
    print(form,"SAME" if r[0]==r[1] else "DIFFERS",*r,sep="\n     ",flush=True)
print("### the player asleep on deck's call, the ship near: a guess and a made-up name")
for ship in ("Fly","Quorra"):
    w=T._sea((),.5); told=[]; w.needs.listeners.append(lambda e:told.append(e.text)); w.submit("how am i"); w.run(4*3600); w.submit("sleep"); w.run(600); T._brig(w,ship,150.0,.5); w.run(60); c=w.people.captain; told.clear(); a=DO["page"](w,"make out the Fly"); print(ship,"| answer:",a[:120],"| asleep after:",repr(c.needs.asleep),c.where,"| told:",told,flush=True)
# ---- m5.py
# seas made by world orders (kept in the save), so that a replay has the ship: a guess and a made-up name saved and opened by three roads, each door; and a model station's own acts
from m1 import *
from tests.test_knowledge import OFF_THE_LIZARD
from freesail.agents import Harness,Fake,SamplingPolicy,call,reply
from freesail.agents.agent import captain,officer
from p20 import at_sea
def sea(name):
    w=at_sea("frigate-36",10); la,lo=w.position.lat_deg-.006,w.position.lon_deg+.006
    e=w.world_order(f'ship: a merchant brig "{name}" of Britain at {la:.4f} N {abs(lo):.4f} W, bound for Falmouth'); assert e.data.get("result")=="done",e.text; w.run(61); return w
FORMS=("chase the Fly","hail the Fly: what ship is that?","send the boat to the Fly with the master","the bearing of the Fly","make out the Fly","take possession of the Fly","engage the Fly","lay her aboard: the Fly")
def roads(w,lab):
    p=pathlib.Path(tempfile.mkdtemp())/"g.json"; replay.save_to_file(w,p); dg=w.log.digest(); K=lambda g:[(e.tick,e.kind,e.text,e.actor,json.dumps(e.data,sort_keys=True,default=str)) for e in g.log.all() if "Fly" in e.text]; live=K(w); w.run(300); dl=w.log.digest(); out={}
    for road in ("checkpoint","acts","transcript"):
        try:
            if road=="checkpoint": g,rep=replay.load_report(p,ship_factory); how=rep.how,[x[:90] for x in rep.words if "part" in x]
            else: g=replay.replay(json.load(open(p)),ship_factory,road=replay.BY_ACTS if road=="acts" else replay.BY_TRANSCRIPT); how="replay"
            same=g.log.digest()==dg; kl=K(g); g.run(300); out[road]=(how,"same log",same,"lines same",kl==live,"goes on as played",g.log.digest()==dl)
        except Exception as x: out[road]=("ERR",type(x).__name__,str(x)[:300])
    print("  ",lab,"lines with Fly",len(live),"each once",len({x[:3] for x in live})==len(live),out,flush=True); return live
if __name__=="__main__":
    print("### typed doors")
    for dn in ("page","prompt","seat"):
        L=[]
        for nme in ("Fly","Quorra"):
            w=sea(nme)
            if dn=="seat": seat_player(w,"officer"); w.submit("you have the deck")
            for f in FORMS: DO[dn](w,f); w.run(7)
            L.append(roads(w,dn+" "+nme))
        print(dn,"pair the same but for M1's kind:",[x[2][:70] for x in L[0] if x not in L[1] and nme!="x"][:6])
    print("### a model captain's own turns: its orders given through its harness, its acts kept")
    for nme in ("Fly","Quorra"):
        w=sea(nme); H=Harness(w,captain(SamplingPolicy.in_lockstep(120,"notable","urgent"),world=w),Fake([x for f in FORMS for x in (reply("",call("submit_order",text=f)),reply(""))]+[reply("")]*200)); H.model_name,H.door="the fake","runner"; H.start(); w.run(1500)
        acts=[a for a in w.station_acts if "Fly" in json.dumps(a,default=str)]; print(nme,"acts that hold the words",[[k for k in a if k in("line","order")] for a in acts][:20],"inputs that do",sum("Fly" in json.dumps(e,default=str) for e in w.inputs)); roads(w,"model captain "+nme)
# ---- m6.py
# does the next order find a difference: words that point back to the last order, after a guess and after a made-up name
from m1 import *
BACK=("belay that","avast","again","do that again","the first","belay the last order","what was my last order","standing orders","how am I")
for dn in ("page","station"):
  for g in ("chase the Fly","send the boat to the Fly","hail the Fly: heave to"):
    for b in BACK:
        r=[]
        for ship in ("Fly","Quorra"):
            w=T._sea((ship,),.5); DO[dn](w,"take in the topgallants"); w.run(2); DO[dn](w,g); w.run(2); n=len(w.log.all()); a=DO[dn](w,b); w.run(60); r.append((a,[(e.kind,e.text.replace("Quorra","Fly")) for e in w.log.all()[n:]]))
        print("same" if r[0]==r[1] else "DIFF",dn,"|",g,"|",b,"|",r[0][0][:110],"" if r[0]==r[1] else ("<<>> "+r[1][0][:200]+str([x for x in r[0][1] if x not in r[1][1]][:2])+str([x for x in r[1][1] if x not in r[0][1]][:2])),flush=True)
# ---- m7.py
from m1 import *
for dn in ("page","station"):
  for first in ("wear ship","reef the topsails","all hands"):
   for g in ("chase the Fly","send the boat to the Fly"):
    for b in ("belay that","avast","belay the last order"):
        r=[]
        for ship in ("Fly","Quorra"):
            w=T._sea((ship,),.5); x=DO[dn](w,first); w.run(2); DO[dn](w,g); w.run(2); n=len(w.log.all()); a=DO[dn](w,b); w.run(60); r.append((a,[(e.kind,e.text.replace("Quorra","Fly")) for e in w.log.all()[n:]]))
        print("same" if r[0]==r[1] else "DIFF",dn,"|",first,"->",x[:40],"|",g,"|",b,"|",r[0][0][:120],"" if r[0]==r[1] else ("<<>> "+r[1][0][:200]),flush=True)
# ---- m8.py
# another hull's model captain guesses at a sail its deck has not had
from m5 import *
from tests.test_between_hulls import _brig_alongside
for nme in ("Fly","Quorra"):
    w,_b,hull=_brig_alongside(); e=w.world_order(f'ship: a merchant brig "{nme}" of Britain at 49 28 N 5 28 W, bound for Falmouth'); print(e.data.get("result")); w.run(61)
    H=Harness(hull,captain(SamplingPolicy.in_lockstep(120,"notable","urgent"),3600,world=hull),Fake([x for f in FORMS for x in (reply("",call("submit_order",text=f)),reply(""))]+[reply("")]*200)); H.model_name,H.door="the fake","runner"; H.start(); w.run(1500)
    print(nme,[(e.kind,e.text[:110]) for e in hull.log if "Fly" in e.text and "World order" not in e.text],"in the player's log",sum("Fly" in e.text and "World order" not in e.text for e in w.log)); roads(w,"consort "+nme)
    print("  her own log's digest by the roads:",end=" "); d=json.loads(json.dumps(w.save())); g=replay.replay(d,ship_factory,road=replay.BY_ACTS); print(g.vessels.find("X").crew.log.digest()==w.vessels.find("X").crew.log.digest(),flush=True)
# ---- m9.py
from m1 import *
from freesail.agents import tools, Harness, Fake, SamplingPolicy, reply
from freesail.agents.agent import officer
import freesail.agents.agent as AG
print("### models at stations, the deck given: guess and made-up name; every form")
def st(w,mk):
    H=Harness(w,mk(SamplingPolicy.in_lockstep(600,"notable","urgent"),world=w),Fake([reply("")],loop=True)); H.start(); return H
for nm in (.5,40.0):
  for name in ("officer","lookout","master","navigator","surgeon"):
    mk=getattr(AG,name,None)
    if mk is None: continue
    A,B=T._sea(("Fly",),nm),T._sea(("Quorra",),nm); n=d=0
    try: HA,HB=st(A,mk),st(B,mk)
    except Exception as x: print(name,"not seated",str(x)[:80]); continue
    if name=="officer": A.submit("you have the deck"); B.submit("you have the deck")
    for k,f in {**F,**X}.items():
        r=[]
        for w,H in ((A,HA),(B,HB)):
            m=len(w.log.all())
            try: a=str(tools.call(w,H.station.name,"submit_order",{"text":f.replace("{}","the Fly")}))
            except Exception as x: a="RAISE "+str(x)[:100]
            r.append((a,[(x.kind,x.text,x.actor) for x in w.log.all()[m:]]))
        n+=1
        if r[0]!=r[1]:
            d+=1
            if d<5: print("DIFF",name,nm,k,"|",r[0][0][:160],r[0][1][:1],"<<>>",r[1][0][:200],r[1][1][:1])
        A.run(3); B.run(3)
    print(name,nm,"forms",n,"differ",d,flush=True)
# ---- br.py
# the page in a browser: a refused guess shown once in the page's log
from m1 import *
import threading,time,uvicorn
from freesail.ui.server import Driver,create_app
from playwright.sync_api import sync_playwright
out=[]
for ship,port in (("Fly",18761),("Quorra",18762)):
    w=T._sea((ship,),.5); d=Driver(w); s=uvicorn.Server(uvicorn.Config(create_app(d),host="127.0.0.1",port=port,log_level="error")); threading.Thread(target=s.run,daemon=True).start(); time.sleep(3)
    with sync_playwright() as p:
        b=p.chromium.launch(args=["--no-sandbox"]); pg=b.new_page(); pg.goto(f"http://127.0.0.1:{port}/"); pg.wait_for_timeout(4000)
        box=pg.locator("input[type=text]:visible, textarea:visible").first; print("box",box.get_attribute("id"),box.get_attribute("placeholder"))
        for line in ("chase the Fly","hail the Fly: what ship is that?","the bearing of the Fly","chase sail-00000000"):
            box.fill(line); box.press("Enter"); pg.wait_for_timeout(1500)
        t=pg.inner_text("body"); r={k:t.count(k) for k in ("('chase the Fly')","('hail the Fly","sail-00000000')")}; r["lines with fly"]=[x[:150] for x in t.split("\n") if "fly" in x.lower() or "sail-0" in x]; print(ship,r); out.append(r)
        pg.reload(); pg.wait_for_timeout(3000); t=pg.inner_text("body"); print("  after a reload",{k:t.count(k) for k in ("('chase the Fly')","('hail the Fly","sail-00000000')")}); b.close()
    s.should_exit=True
print("pages alike",out[0]==out[1])
```
