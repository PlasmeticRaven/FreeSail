# The reader's thirtieth verdict: the mirror's new road (carried fault 175, 8a4ad114), before its join

Read at 8a4ad114, on Python 3.11.18. OBSERVED unless I say READ. Models were stand-ins; no agent program was started. No consent file is touched.

**No must and no should at 8a4ad114.** The word PASS waits for the join's hash, as you ruled, with every scene of a sleeping player.

*Two hashes.* Before your word of 12:33 reached me I had taken up dd97bf83, two commits higher. It differs from 8a4ad114 only in the sleeper's waking and its tests. What ran there is marked **[dd97]**.

My measure, as before: two seas alike but for one brig's name, Fly on one and Quorra on the other, and the words "the Fly" typed on both.

## My two musts on the mirror

Both are gone. At the officer's, the lookout's and the master's stations 0 of 65 forms differ, at five cables and at 40 miles, where it was 13 or 14 and 9. The seat's I asked through the page's own driver and through the prompt: none. The sleeper I asked at the page alone: woken on both seas.

## Every form at every door, 65 forms each

Compared after each form: the answer, the log whole (words, actor, data), the journal, and that the switch is off. At the end: where every ship is, how she heads, and both whole logs.

| | differ |
|---|---|
| the page; the page at the officer's seat with the deck | 0 |
| the prompt; the prompt at the officer's seat | 0 |
| **the lookout's seat**, page and prompt; the master's seat, prompt | 0 |
| a richer sea (a consort under our orders, a French cutter whose name is had, a chase of her in hand) at the page, the prompt and the officer's seat | 0 |
| a model captain and a model officer in another ship near us | 0 |
| **a prize:** ours lying beside the stranger; from the prize's own deck; the stranger another ship's prize | 0, 0, 0 |
| **a boat:** the player down in the launch | 0 |
| **a model aboard a sleeping hull:** captain, officer, lookout | 12, 4, 4: see "for later" |

## The rest of my part

- **A standing order's firing.** 55 forms on the twin seas, 165 pairs: entered before the ship comes and after, at five cables, and at eighty yards. None differs, in the entry, the firing's lines or the sea. The entry itself: 720 pairs at the page, the station and the prompt, none.
- **The page**, in Chromium **[dd97]**: each refusal once, a reading once, both once after a reload; the two pages read alike.
- **The kept line and the refusal's words** **[dd97]**. Eight orders at the page, the prompt, the officer's seat, and by a model captain in its own turns: each line once, in that order's own words, under the asker. Saved and opened by checkpoint, by acts and by transcript: the same log, and the same five minutes on.
- **The switch.** Off after each of the forms above. Off too after an order that raised inside it, at the page, the seat and another ship's station, and the next order is answered as ever **[dd97]**.
- **"Belay that" and its like** after a guess and after a made-up name: the same.

**Plants, seven, all caught [dd97]:** the switch not set at the page, the prompt, the station, the firing; the page and the prompt reading before the player is woken; an outer order's switch left standing. (The two on waking go with `heard`.)

**Tests [dd97]:** `test_sail_keys_orders`, `test_sail_keys`, `test_sail_keys_guards`, `test_sail_keys_named`, whole, the slow too: 191 passed.

## FOR LATER

**Aboard a sleeping hull a guessed name is still obeyed.** "the bearing of the Fly": "SE by S (142°)", where a made-up name is "not in sight". The same at edf500e8, and the trunk has the same lines (READ): `name_known` answers yes for any hull in the far shape. It is carried fault 129. Its reason, that such a hull "keeps no look", was not so in my scene: her lookout had the brig among its sightings.

## Not checked

The join, and with it every sleeping player; the older saves (the journals' reader has them); a whole suite; Windows; a timing.

## The probes

```python
# ---- q1.py
# the mirror's new road: twin seas (a brig called Fly, or the same called Quorra), every form, at doors the first reader left, and in richer scenes
from m1 import F,X
import os,sys,json,re,traceback
from freesail.ui.server import Driver
from freesail.ui.console import Console
from freesail.agents import tools,Harness,Fake,SamplingPolicy,reply
import freesail.agents.agent as AG
from freesail.agents.seat import seat_player
from freesail.world import crews as K, ships as SH
from freesail.world.geo import Position
from tests.test_crews import hove_to_world
from p20 import at_sea
import io
FORMS={**F,**X}
def wo(w,t):
    e=w.world_order(t); assert e.data.get("result")=="done",(t,e.text[:200])
def at(w,dn,de): p=w.position; return f"{p.lat_deg+dn/60:.4f} N {abs(p.lon_deg+de/38.7):.4f} W"
def ident(w,v,name):
    f=next(s.feature.id for s in w.lookout.sightings if str(s.feature.modern)==v.id); w.lookout._sail_ident={**getattr(w.lookout,"_sail_ident",{}),f:{"name":name,"how":"by hail","tick":w.clock.tick}}
def model(c,mk): h=Harness(c,mk(SamplingPolicy.in_lockstep(600,"urgent"),world=c),Fake([reply("")],loop=True),save=lambda *a:None); h.model_name,h.door="a stand-in","mcp"; h.start(); return h
def seenw(w,name,dn=-.35,de=.35,bound="Falmouth"): wo(w,f'ship: a merchant brig "{name}" of Britain at {at(w,dn,de)}, bound for {bound}')
# scenes: return (world, ask(line)->answer, list of logs' worlds)
def rich(w,name):
    seenw(w,name); wo(w,f'ship: a brig-sloop "Active" of Britain at {at(w,.4,.2)}, cruising off the Lizard, intent: cruise off the Lizard within 5 miles'); wo(w,'ship "Active": under the orders of the ship'); wo(w,f'ship: a cutter "Union" of France at {at(w,.2,-.5)}, bound for Brest'); w.run(61); ident(w,w.vessels.find("Union"),"Union")
def page(name,seat=None,scene=None,prep=()):
    w=at_sea("frigate-36",10); (scene or (lambda w,n: (seenw(w,n),w.run(61))))(w,name)
    d=Driver(w); d.hold()
    if seat: seat_player(w,seat,"browser")
    for p in prep: d.submit(p); w.run(3)
    return w,(lambda l:(lambda e:"None" if e is None else e.kind+"|"+e.text)(d.submit(l))),[w]
def prompt(name,seat=None,scene=None,prep=()):
    w=at_sea("frigate-36",10); (scene or (lambda w,n: (seenw(w,n),w.run(61))))(w,name)
    if seat: seat_player(w,seat,"console")
    o=io.StringIO(); c=Console(w,out=o)
    for p in prep: c.handle_line(p); w.run(3)
    def ask(l): o.seek(0); o.truncate(0); c.handle_line(l); return o.getvalue()
    return w,ask,[w]
def other(name,shape,mk,sea="near"):
    w=hove_to_world(); w.run(1); P=("49 30.4 N 5 31 W","49 30.1 N 5 30.6 W") if shape=="full" else ("49 00 N 6 30 W","48 59.7 N 6 29.6 W")
    wo(w,f'ship: a merchant brig "X" of Britain at {P[0]}, bound for Falmouth'); wo(w,'ship "X": intent bound for Falmouth'); wo(w,f'ship: a merchant brig "{name}" of Britain at {P[1]}, bound for Falmouth'); _,c=K.station_world(w,"X"); w.run(61); h=model(c,getattr(AG,mk)); w.run(61)
    if mk=="officer": tools.call(c,"captain","submit_order",{"text":"you have the deck"})
    assert c.shape==shape,c.shape
    return w,(lambda l: str(tools.call(c,h.station.name,"submit_order",{"text":l}))),[w,c]
def prizedeck(name):
    from tests.test_sail_keys_ours import world_at
    w=world_at(49.5,-5.5,papers={"service":"kings"}); 
    for o in ("set plain sail","heave to"): w.submit(o)
    wo(w,'ship: a merchant brig "Hope" of France at 49 30 N 5 29.4 W, bound for Brest'); wo(w,'ship "Hope": intent bound for Brest'); w.run(61); wo(w,'ship "Hope": order heave to for a watch'); w.run(60); wo(w,'ship "Hope": order strike the colours'); w.run(5); e=w.submit("take possession of her"); assert e.kind=="prize.taken",e.text
    wo(w,f'ship: a merchant brig "{name}" of Britain at 49 29.8 N 5 29.6 W, bound for Falmouth'); w.run(121); return w
def ourprize(name): w=prizedeck(name); d=Driver(w); d.hold(); return w,(lambda l:(lambda e:"None" if e is None else e.kind+"|"+e.text)(d.submit(l))),[w]
def inprize(name):
    w=prizedeck(name); _,c=K.station_world(w,"Hope"); h=model(c,AG.captain); w.run(61); return w,(lambda l: str(tools.call(c,h.station.name,"submit_order",{"text":l}))),[w,c]
def heprize(name):
    w,a,l=page(name); wo(w,f'ship: a frigate "Hortense" of France at {at(w,-.6,.6)}, bound for Brest'); wo(w,f'ship "{name}": a prize of the Hortense'); w.run(61); return w,a,l
def boat(name):
    from tests.test_sail_keys_named import _brig_off_the_launch
    w,d,v=_brig_off_the_launch(); v.name=name; return w,(lambda l:(lambda e:"None" if e is None else e.kind+"|"+e.text)(d.submit(l))),[w]
DK=("you have the deck",)
S={"page":lambda n:page(n),"page rich, chase in hand":lambda n:page(n,scene=rich,prep=("chase the Union",)),"page rich, deck given":lambda n:page(n,"officer",rich,DK),
"seat lookout page":lambda n:page(n,"lookout"),"seat lookout prompt":lambda n:prompt(n,"lookout"),"seat master prompt":lambda n:prompt(n,"master"),"seat officer prompt":lambda n:prompt(n,"officer",prep=DK),"prompt rich":lambda n:prompt(n,scene=rich),
"X near captain":lambda n:other(n,"full","captain"),"X near officer":lambda n:other(n,"full","officer"),"X asleep captain":lambda n:other(n,"far","captain"),"X asleep officer":lambda n:other(n,"far","officer"),"X asleep lookout":lambda n:other(n,"far","lookout"),
"our prize beside":ourprize,"on the prize's deck":inprize,"she is another's prize":heprize,"boat":boat}
def go(k,forms=FORMS):
    r=[]; bad=0; n=0; ex=[]
    try: A,B=S[k]("Fly"),S[k]("Quorra")
    except Exception as x: print("SCENE",k,"RAISE",type(x).__name__,str(x)[:250],flush=True); traceback.print_exc(limit=-2); return
    nz=lambda t: str(t).replace("Quorra","Fly").replace("quorra","fly")
    for f,t in forms.items():
        line=t.replace("{}","the Fly"); o=[]
        for w,ask,L in (A,B):
            m=[len(x.log.all()) for x in L]; j=[len(x.journal) for x in L]
            try: a=ask(line)
            except Exception as x: a="RAISE "+type(x).__name__+str(x)[:120]
            o.append((nz(a),[[(e.kind,nz(e.text),e.actor,nz(json.dumps(e.data,sort_keys=True,default=str))) for e in x.log.all()[q:]] for x,q in zip(L,m)],[nz(x.journal[q:]) for x,q in zip(L,j)],SH.not_had_now() is None))
        n+=1
        if o[0]!=o[1] or not o[0][3] or not o[1][3]: bad+=1; ex.append((f,[(str(p)[:220],str(q)[:220]) for p,q in zip(*o) if p!=q][:1]))
        for w,_,_ in (A,B): w.run(3)
    s=[[(round(v.position.lat_deg,7),round(v.position.lon_deg,7),round(v.heading_deg,3)) for v in w.vessels.vessels]+[round(float(w.ship.heading),5)] for w,_,_ in (A,B)]
    print(f"{k:28} forms {n} differ {bad} | seas in step {s[0]==s[1]} | whole logs {[ [(e.tick,e.kind,nz(e.text)) for e in x.log.all()] for x in A[2]]==[[(e.tick,e.kind,nz(e.text)) for e in x.log.all()] for x in B[2]]}",*[f"\n      {e}" for e in ex[:4]],flush=True)
if __name__=="__main__":
    for k in S:
        if any(x in k for x in sys.argv[1].split(",")): go(k)
# ---- q2.py
from q1 import *
from freesail.api import sail_keys as SK
from freesail.world import lookout as LK
for mk in ("captain","officer"):
  for l in ("the bearing of the Fly","chase the Fly","make out the Fly","send the boat to the Fly","hail the Fly: what ship is that?","take possession of the Fly","shape a course for the Fly"):
    r=[]
    for n in ("Fly","Quorra"):
        w,ask,L=other(n,"far",mk); c=L[1]; v=w.vessels.find(n); k=SK.name_known(c,v); g=SK.door_order(c,l,"the captain"); r.append((k,LK.name_had(c,v,SK.observer_of(c)),[ (s.feature.id,s.feature.name) for s in getattr(c.lookout,"sightings",())][:3],g[1] and g[1][:60],ask(l)[:170]))
    print(mk,l,"SAME" if r[0][4]==r[1][4] else "DIFFERS",*r,sep="\n   ",flush=True)
# ---- q4.py
# the switch after an order that raised, at each door; and the next honest order after it
from q1 import *
for k in ("page","seat officer prompt","X near captain"):
    w,ask,L=S[k]("Fly"); c=L[-1]; T_=type(c); real=c.ship.handle_order; seen=[]
    def boom(t,real=real): seen.append(SH.not_had_now() is not None); raise RuntimeError("x")
    c.ship.handle_order=boom
    try: r=ask("make out the Fly")
    except BaseException as x: r=type(x).__name__
    c.ship.handle_order=real
    print(k,"| raised under the switch",seen,"| came out as",str(r)[:80],"| switch after",SH.not_had_now(),"| next:",ask("the time")[:60],flush=True)
# ---- m1n.py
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
    if guess is not None and SK.by_a_key(line): return SK.refused(w,line,guess,a).text
    with SK.as_of_no_ship(w,guess): e=s.route(g)
    return e.text if e is not None else "None"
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
# ---- m5n.py
# seas made by world orders (kept in the save), so that a replay has the ship: a guess and a made-up name saved and opened by three roads, each door; and a model station's own acts
from m1n import *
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
    for dn in ("seat",):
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
# ---- q3.py
# the sleeping player: twin seas, every form, at the page, the prompt and three seats; and natural sleepers saved after one line, by three roads
from q1 import *
from freesail.core import replay
from freesail.api.session import ship_factory
import tempfile,pathlib
def who(w): 
    s=getattr(w,"player_seat",None); return w.stations.holder(s.station.name) if s is not None and not s.agent.released else w.people.captain
def forms(door,seat):
    mk=page if door=="page" else prompt; bad=0; r={}; told={}
    G=[mk(n,seat) for n in ("Fly","Quorra")]
    for w,_,_ in G: told[id(w)]=[]; w.needs.listeners.append(lambda e,t=told[id(w)]: t.append(e.text))
    ex=[]; woke=0
    for f,t in {**FORMS,"key":"chase sail-00000000","keybook":'standing order "x": at sunset then chase sail-00000000'}.items():
        o=[]
        for w,ask,_ in G:
            p=who(w); w.needs.take_in_hand(p).awake_h=18.0; p.where="quarterdeck"; ask("sleep"); a0=p.needs.asleep; told[id(w)].clear(); n=len(w.log.all()); a=ask(t.replace("{}","the Fly"))
            o.append((a.replace("Quorra","Fly"),a0,p.needs.asleep,p.where,list(told[id(w)]),[(e.kind,e.text.replace("Quorra","Fly"),e.actor) for e in w.log.all()[n:]],SH.not_had_now() is None)); w.run(2)
        woke+=o[0][1]=="below" and not o[0][2]
        if o[0]!=o[1]: bad+=1; ex.append((f,[(str(p)[:200],str(q)[:200]) for p,q in zip(*o) if p!=q][:2]))
        r[f]=o[0]
    print(door,seat,"forms",len(r),"differ",bad,"woken",woke,"still asleep",[k for k,v in r.items() if v[2]][:6],ex[:3],flush=True)
def roads(door,seat,line,name):
    w,ask,_=(page if door=="page" else prompt)(name,seat); w.run(3900) ; ask("sleep"); p=who(w); a0=p.needs and p.needs.asleep; ask(line); st=lambda g:(lambda q:(q.needs and q.needs.asleep,q.where))(who(g)); w.run(60); f=pathlib.Path(tempfile.mkdtemp())/"g.json"; replay.save_to_file(w,f); d=json.load(open(f)); s=st(w); dg=w.log.digest(); w.run(3600); out={}
    for road in ("checkpoint","acts","transcript"):
        try:
            g=replay.load_report(f,ship_factory)[0] if road=="checkpoint" else replay.replay(json.loads(json.dumps(d)),ship_factory,road=replay.BY_ACTS if road=="acts" else replay.BY_TRANSCRIPT); a=st(g)==s and g.log.digest()==dg; g.run(3600); out[road]=(a,st(g)==st(w) and g.log.digest()==w.log.digest(),abs(who(g).needs.awake_h-who(w).needs.awake_h)<1e-6)
        except Exception as x: out[road]=type(x).__name__+str(x)[:100]
    print("ROADS",door,seat,name,line[:44],"| slept",a0,"after",s,"woke lines",len(w.log.of_kind("needs.woke")),"|",out,flush=True)
if sys.argv[1]=="forms":
    for d,s in (("page",None),("prompt",None),("page","officer"),("prompt","master"),("prompt","officer")): forms(d,s)
else:
    for d,s,l in (("page",None,"make out the Fly"),("page",None,'standing order "x": at sunset then chase sail-00000000'),("page","officer","chase the Fly"),("prompt","master","take possession of the Fly"),("prompt",None,"hail the Fly: what ship is that?")):
        for n in ("Fly","Quorra"): roads(d,s,l,n)
# (m4, m5, m6, m9, br and tw25 are in VERDICT-27.md)
# ---- ent25.py
from tw25 import *
import io
from freesail.ui.console import Console
def prompt(w,line): o=io.StringIO(); Console(w,out=o).handle_line(line); return o.getvalue()
def look(w,n,j,i,line,door):
    a=door(w,line); a=a.text if hasattr(a,"text") else str(a)
    from freesail.standing import grammar
    bk=[r.text for r in w.standing.book.rules]; rd=w.submit("the book").text if False else w.submit("standing orders").text
    return (a,[(e.kind,e.text) for e in w.log.all()[n:] if not e.kind.startswith("agent.")],w.journal[j:],w.inputs[i:],bk,rd)
bad=0;tot=0
extra={"accent":"chase {A}","id":"chase {I}","id2":"make out sail {I}","half":"chase the Fl","keynone":"chase sail-00000000"}
forms={**F,**extra}
for dn,door in (("page",T._at_the_page),("station",T._at_the_station),("prompt",prompt)):
    for nm in (.5,40.0):
        A,B=T._sea(("Fly",),nm),T._sea(("Quorra",),nm)
        if dn=="station": T._at_the_station(A,"the wind"),T._at_the_station(B,"the wind")
        for k,f in forms.items():
            vid=next(q for q in A.vessels.vessels if q.name=="Fly").id
            f=f.replace("{A}","the Flŷ").replace("{I}",vid if k.startswith("id") else "")
            for tr in ("every 3 minutes","at sunset"):
                line=f'standing order "x": {tr} then '+f.replace("{}","the Fly"); tot+=1
                x=[look(w,len(w.log.all()),len(w.journal),len(w.inputs),line,door) for w in (A,B)]
                if k.startswith("id"): pass
                if x[0]!=x[1]: bad+=1; print("DIFF",dn,nm,k,tr,[ (str(p)[:260],str(q)[:260]) for p,q in zip(*x) if p!=q][:2])
                for w in (A,B):
                    for r in list(w.standing.book.rules): w.standing.book.rules.remove(r)
print("entries compared",tot,"differ",bad)
```
