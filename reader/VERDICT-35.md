# Package 148's join, read at 7415622a

`claude/pkg-148-outside-door`, the line 8a4ad114..7415622a, on Python 3.11, on a copy of my own. No client, model or agent program was started.

**PASS by 7415622a. No must, no should.**

## (a) The three joins

3d412624, 5422864c, 8d2ee746, the door's side, each hunk of `git show --cc` read. Both sides' conduct stands.

- **Neither side's own lines** are the ones the lead ruled: `needs.from_his_cot` and `_asleep_who_orders` (a question that wakes nobody, by which `heard_order` answers), the mark `FROM_HIS_COT` while the door reads and taken out in the `finally`, its row in the register. `sail_keys.heard` and its driver's line are gone.
- **The door still tells a guess from nothing** (tried). Twin seas, a ship called Fly or the same called otherwise, 65 forms: answers, logs and journals alike at the page, the prompt, the seats, a near ship's captain and officer, a prize's deck and the boat.
- **The sleeper** (tried): 67 forms at the page and the prompt, the captain's and two seats, five in all: none differ, the waking alike. "Wear ship" from the cot is obeyed (the test, run). Five lines on each of two seas, saved asleep or woken, read by the checkpoint, the acts and the transcript and run an hour on: the same log, place and hours awake, and no line of a waking is written.
- **The glass from below** answers by the place before any name or key (the tests; a plant at the page is caught).
- **8d2ee746's one conflict** (`call`): the order's reading and the trunk's `focused_on` are both whole and do not touch. A plant that lets a guessed name through `focused_on` is caught by the trunk's own test, and it passes here.

## (b) The door's two mends: each does what it says

- **931e3e4a, a visitor's question.** Tried further than its test: ten scenes (a visiting captain, a visiting officer, ours aboard her, the player a visitor at the page and at the prompt, the quay, the boat, the visited deck, a seat), 73 forms each on twin seas: none differ, the logs whole alike.
- **64c8f58d, a man's own ship.** Told her bearing by her name at the page, the prompt and a station's door; the visited deck's own captain is told "not in sight" of the visitor's ship by name. A third ship bearing his own ship's very name changes nothing: he is told his own. A visiting captain's guess and his own ship's bearing, saved and read by three roads: the same logs, no parting, and only the third ship in the act's mark.
- **Their tests fail without them:** the place's check put back; his own ship left out; leave given to the whole deck. All caught.
- Not caught, and nothing to mend: the actor not passed to `as_of_no_ship` at the page, the prompt or the door (three plants). It tells only for one line that names both his own ship and a guess, and no order open to a visitor that I found does so with another answer.

## (c) Others' tests changed

I put the same fault into the trunk (29c4e423) and into the join, and ran the changed test on each.

| what is broken | changed test | trunk | join |
|---|---|---|---|
| the refused order that was to bring him is not found | 7-997 e | 2 of 3 fail | the same 2 |
| a visitor's acts said nothing of | 7-997 e | 3 fail | 3 fail |
| a chart given in a boat | painter, handed nothing | 2 fail | 2 fail |
| the view not told it is from a boat | painter, in a boat | 3 fail | 3 fail |
| a visitor taken for having a watch | turns in with no watch | fails | fails |
| his ship left as seated | commanded again | fails aboard us | the same |
| a visiting captain not seen as one | hails (two tests) | 2 fail | the same 2 |

- **"The frigate" for her name:** the order is only how he comes aboard; every assertion stands. In each he must still arrive, or the test fails.
- **`w.run(60)`: the reason is sound.** The order or the seating was in the second the hull was made, before her lookout had looked. In `three_ships` all are still seated in one second together; in `_in_a_boat` the minute is before the order. Nothing asserted rests on the first second.
- **`_brig_alongside(at=...)`:** the default is the place she had, letter for letter; one caller gives another. No other test's brig moves.
- **`two_visitors(by_name)`, `visited_by_name`:** without the argument the body is as it was but for "the frigate"; only 7-997 e reads the new one.
- **7-997 e:** compared by the syntax tree with 29c4e423 and with 9c5348f7's parent: two lines differ, both the fixture's name. The assertions are word for word.
- 7-997 l and g, and `test_seated_later`: read only for this. Three faults of mine in the old notes failed 7-997 l and g on neither tree, so they show nothing either way; the changed lines there touch no assertion.

## For later, a line each

- The player SEATED at our officer's station and put aboard another ship: the page finds no seat (`World.player_seat` is the other hull's), and answers from our deck as our captain. The same on 29c4e423. I moved him by hand (`put_aboard`), not by a boat.
- Aboard a hull asleep at far detail a guessed name is still answered: carried fault 129, known, unchanged.

## What ran

`test_sail_keys_orders`, `test_visitor_ashore`, `test_between_hulls`: 271 passed. `test_replies_placed`, `test_painter`, `test_hails`, `test_seated_later`, `test_clock_fault`: 343 passed. Two of `test_picture_gl`. No consent file is touched by this line.

## Not checked

The shared core's resolved places (the journals' reader's); faults 430 and 431; the report's prose; the page in a browser; the other tests of the whole run; the naming commit above this hash.

## The probes

The visitors, the quay and the boat (over my earlier `q1.py`, in VERDICT-30):

```python
# visitors, the quay, the boat: twin seas (a third ship called Fly, or the same called Quorra, whose name no deck has had), every form
from q1 import *
import q1
from tests.test_visitor_ashore import at_falmouth,_run_until
from freesail.world import movement as M
nm=lambda e:"None" if e is None else e.kind+"|"+e.text
def sea(name,pre=None):
    w,lynx=at_falmouth(); wo(w,f'ship: a frigate "{name}" of Britain at 50 9.5 N 5 2.0 W, bound for Brest'); w.run(60); return w,lynx
def pg(w): d=Driver(w); d.hold(); d.emit_snapshot=lambda *a,**k:None; return lambda l: nm(d.submit(l))
def pr(w):
    o=io.StringIO(); c=Console(w,out=o)
    def ask(l): o.seek(0); o.truncate(0); c.handle_line(l); return o.getvalue()
    return ask
def visitor_model(name,mk="captain"):
    w,lynx=sea(name); h=model(lynx,getattr(AG,mk)); m=lynx.stations.holder(h.station.name); M.put_aboard(w,m,w.own,"quarterdeck"); assert h.visiting and h.world is w.own or h.world.ship is w.ship
    return w,(lambda l: str(tools.call(h.world,h.station.name,"submit_order",{"text":l}))),[w,lynx]
def ours_abroad(name):
    w,lynx=sea(name); h=model(w,AG.officer); m=w.stations.holder(h.station.name); M.put_aboard(w,m,lynx,"quarterdeck"); return w,(lambda l: str(tools.call(h.world,h.station.name,"submit_order",{"text":l}))),[w,lynx]
def visitor_player(door,seat=None):
    def f(name):
        w,lynx=sea(name)
        if seat: seat_player(w,seat,"browser" if door is pg else "console")
        me=w.stations.holder(w.player_seat.station.name) if seat else w.people.captain
        M.put_aboard(w,me,lynx); assert me.hull==lynx.own.id!=me.home; return w,door(w),[w,lynx]
    return f
def quay(door,where):
    def f(name):
        w,lynx=sea(name); me=w.people.captain; w.submit("go ashore"); _run_until(w,lambda: me.where==where,3.0); return w,door(w),[w,lynx]
    return f
def deckof(name):  # the visited deck's own captain, a visitor beside him
    w,lynx=sea(name); h=model(lynx,AG.captain); M.put_aboard(w,lynx.stations.holder("captain"),w.own,"quarterdeck"); return w,pg(w),[w,lynx]
q1.S.clear(); q1.S.update({"visiting captain":visitor_model,"visiting officer":lambda n:visitor_model(n,"officer"),"our officer aboard her":ours_abroad,"player visitor page":visitor_player(pg),"player visitor prompt":visitor_player(pr),"seat officer visitor page":visitor_player(pg,"officer"),"on the quay page":quay(pg,"shore"),"on the quay prompt":quay(pr,"shore"),"in the boat":quay(pg,"boat"),"visited deck page":deckof})
OWN={"own bearing":"what is the bearing of the Lynx","own glass":"the glass on the Lynx","own chase":"chase the Lynx","own hail":"hail the Lynx: what ship is that?","own boat":"send the boat to the Lynx","both":"take a fix on the Lynx and the {}","ours":"what is the bearing of the Amazon","ours chase":"chase the Amazon"}
if __name__=="__main__":
    for k in q1.S:
        if any(x in k for x in sys.argv[1].split(",")): go(k,{**FORMS,**OWN})
    # what each says of his own ship
    for k in q1.S:
        if any(x in k for x in sys.argv[1].split(",")):
            w,ask,_=q1.S[k]("Fly"); print("OWN",k,"|",*[f"{l}: {ask(OWN[l])[:120]!r}" for l in ("own bearing","own chase","ours")],flush=True)
```

```python
# the asker's own ship and a third of the same name, whose name no deck has had: whose bearing is told
from z1 import *
def brg(a,b):
    import math; dn=b.lat_deg-a.lat_deg; de=(b.lon_deg-a.lon_deg)*math.cos(math.radians(a.lat_deg)); return round(math.degrees(math.atan2(de,dn))%360)
for k,own,q in (("player visitor page","Amazon",OWN["ours"]),("player visitor prompt","Amazon",OWN["ours"]),("our officer aboard her","Amazon",OWN["ours"]),("visiting captain","Lynx",OWN["own bearing"]),("visiting officer","Lynx",OWN["own bearing"])):
    r=[]
    for n in (own,"Quorra"):
        w,ask,_=q1.S[k](n); vs=[(v.name,str(v.id)) for v in w.vessels.vessels]; r.append([ask(l).strip()[-60:] for l in (q,q.replace("what is the bearing of","the glass on"),"what is the bearing of the frigate")])
    third=[v for v in w.vessels.vessels if v.name=="Quorra"][0]
    print(k,vs,"SAME" if r[0]==r[1] else "DIFFERS",*r,sep="\n   ",flush=True)
```

```python
# a visitor's questions (his own ship; a guess; a made-up name) in a game saved and read by every road; twin seas
from z1 import *
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.agents.model import Reply
from tests.test_visitor_ashore import _run_until
from tests.test_visitor_ashore import call
import tempfile,pathlib
LINES=["what is the bearing of the Fly","what is the bearing of the Lynx","chase the Fly","what is the bearing of the Lynx"]
res=[]
for name in ("Fly","Quorra"):
    w,lynx=sea(name); st={"i":0,"sent":0}
    def act(last,turns):
        if "tool_results" in last: return Reply()
        if not st["sent"]: st["sent"]=1; return Reply(calls=(call("submit_order",text="send the boat to the frigate with the captain"),))
        if h.visiting and st["i"]<len(LINES): st["i"]+=1; return Reply(calls=(call("submit_order",text=LINES[st["i"]-1]),))
        return Reply()
    h=Harness(lynx,AG.captain(SamplingPolicy.in_lockstep(300,"urgent"),world=lynx),Fake([act],loop=True)); h.model_name,h.door="the fake","runner"; h.start()
    _run_until(w,lambda: st["i"]>=len(LINES),3.0); w.run(120)
    acts=[(a["station"],a["order"]["order"],a["order"].get("not_had")) for a in w.station_acts if "order" in a]; print(name,"asked",st["i"],*acts,sep="\n   ")
    f=pathlib.Path(tempfile.mkdtemp())/"g.json"; replay.save_to_file(w,f); d=json.loads(f.read_text()); out={}
    G=[("checkpoint",lambda: replay.load_report(f,ship_factory)[0])]+[(r,(lambda r=r: replay.replay(json.loads(json.dumps(d)),ship_factory,road=r))) for r in (replay.BY_ACTS,replay.BY_TRANSCRIPT)]
    for r,mk in G:
        g=mk(); out[str(r)]=([g.hulls[i].log.digest()==x.log.digest() for i,x in w.hulls.items()],replay.parting_words(d,g,None))
    print("  ",out); t=json.dumps(h.transcript,default=str); res.append([re.findall(r"The bearing of the [A-Za-z]+: [^\"\\]*",t)])
print(res)
```

```python
from z1 import *
w,lynx=sea("Fly"); seat_player(w,"officer","browser"); s=w.player_seat; me=w.stations.holder(s.station.name); print("seat",s.station.name,s.order_actor,me.name)
M.put_aboard(w,me,lynx); print("after: w.player_seat",getattr(w,"player_seat",None) is s,"lynx's",getattr(lynx,"player_seat",None) is s,"| seat's world",getattr(getattr(s,"world",None),"id",None) if hasattr(s,"world") else "-", s.station.name,s.order_actor,s.agent.state)
ask=pg(w)
for l in ("where am i","what is the bearing of the Amazon","what is the bearing of the Lynx","what is the bearing of the Fly"): print("  ",l,"->",ask(l)[:200])
```
