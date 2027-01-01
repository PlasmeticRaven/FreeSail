# Verdict 78: package 148's bundle, `bb0cf2697`

**PASS.** No must. 632, 636 and 640 do what the report says, by my own play. Both changed tests pass by name.

Read on Python 3.11 against its own merge of the trunk (`2455dcf6d`, "before" below). Every door's program was a stand-in script of mine; no command-line agent program was started and no model was called. OBSERVED is what I ran; READ is what I only read.

## 632: a director's seat of hours that ends on a bell (OBSERVED)

- **Ends on a bell** (taken at the first second, and at 1,800 s): the play writes the stand-down and then the bell, and the replay by the acts now does too. Before, it parted there.
- **Does not end on a bell** (taken at 60 s and at 417 s): as before.
- **Also right:** two stations (officer and lookout) stood down in the same second with a bell after both; a journal line, an owner's order, or a turn left open in the second before.
- **The three roads:** each of these ten games was saved one second before the stand-down, in its second, one second after and five minutes after, and each save replayed by the transcript and by the acts. The log's digest and the inputs are the play's on both roads, and by the acts the record of acts is whole. I opened no checkpoint file: nothing in the diff writes one or reads one (READ).
- **When and why a seat stands down is unchanged.** Every one of these games, played before and after the mend, gives the same log digest. In play the hook does nothing (READ): it is set only while a replay runs.

## 636: the harbour's list of captains (OBSERVED)

I started every scenario file through the harbour (21 have other ships on the sea) and read the list at tick 0, after 1 s and after 10 minutes.

- **After the opening it names no ship the deck has not earned.** The hidden enemy is never listed; the one name that appears in ten minutes of any of them is the player's own prize's, in `prize-home.yaml`.
- **The scene the builder did not play, by hail:** the Two Brothers, hailed within four cables, answers with her name and is listed at the next minute's look.
- **The same by the private signal:** in `squadron.yaml` the Medusa and the Nimble are listed when they have answered it, by 960 s. The Sparrow, not yet known, is not.
- **A liar:** the Renard, hailed, calls herself the Active. Neither name is listed.
- **A seat taken at the opening is not lost** when its row goes: the station stays in the harbour's answer as held, and the page writes held stations and the doors apart from that table (READ). A ship not listed is still seated by hand.

**A friend of our own nation offered in the first second and not after: a SHOULD, not a must.** It is better than before, where every ship was named always. But the clock stands at tick 0 until the player starts it, so the player may read that list at leisure, and it names ships that are only "a sail" to the lookout: eight in `the-channel-observed.yaml`, six in `dispatches-falmouth.yaml`. Least mend: at the opening list only a ship under the player's orders or of the player's own company, as the scenario file gives it. The tender's test would hold that.

## 640: a door stopped (OBSERVED)

The harbour's Door, all four kinds, started from a process that ignores Ctrl-C and from one that does not.

- **Ctrl-C ignored:** the door now hears the stop, says its last line and ends with its own code, at once (about 1 s for the API door). Before, it was killed after 6 to 7 s without its last line.
- **Ctrl-C not ignored:** the same rows as before for every kind.
- Same process number, arguments, folder and environment through the added line. A door that ends of itself, and one that never hears, close as before.

## The two changed tests

- `test_only_a_seated_station_is_held_and_the_game_refuses_a_hostile_captains_seat`: **PASS.** What it protects, the refusal of her seat asked for by name, is asserted as before. Only the list's row changed, and the new value is the mend itself.
- `test_truth_7_772_in_the_browser_a_game_is_ended_and_the_next_offers_its_own_stations`: **PASS.** It still holds that every station of the next game is offered as its own and nothing of the last game's choices is kept. Seven rows is right: the eighth was the hidden enemy's.

## What ran

`test_harbour`, `test_seat_ends_on_a_bell`, `test_directors_last_word`, `test_seat_hours_over_a_load`, slow in, four workers: **111 passed**, the browser's among them. No consent file is in the diff.

## Shoulds and edges

1. The opening's rule by nation (above).
2. The list can give a liar away: after a hail an honest stranger is listed and a false one is not. So a player who hails "the Active" and looks at the harbour's page may learn that the name is false. Before, the true name stood there outright.
3. Where Ctrl-C is ignored and the door's program is not there at all, the door now starts and ends with code 1 and a Python traceback as its last lines, where before the start itself was refused ("No such file"). Only on that road.

## Not checked

The whole suite, Linux CI, Windows, a real harbour server started as a background job, and a seat of hours of another ship's captain ending on a bell.

## The probes

Run from the tree read, each under a time limit, in a clean environment whose PATH holds only decoys. Each takes the tree's path as its first argument.

```python
# 632
# 632: seats ending on a bell and not; two at once; a door's act in that second; samples' budget; a captain of another ship; a save and a checkpoint on each side
import sys,pathlib,tempfile,json
sys.path.insert(0,sys.argv[1]); sys.path.insert(0,sys.argv[1]+"/tests")
from test_mcp_server import Game
from test_kept_seat import read_whole
from freesail.agents import consent,director as D,mcp_server as M
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.orders import director_seats
WS=["made-up-model-of-the-watch-8","made-up-model-of-the-deck-9"]
def go(off,sts,budget="1 hours",extra=None,more=300,mid=()):
    g=Game(pathlib.Path(tempfile.mkdtemp())); w=g.world
    for m in WS: consent.Record(m,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent")
    w.consent_records_dir=str(g.tmp/"consent"); w.scenario.director={"models":WS,"seats":2,"seats_in_voyage":4}; D.set_brief(w,"quiet-passage",source="the test")
    if off: g.driver.tick(off)
    bs=[]
    for m,st in zip(WS,sts):
        with g.driver.lock: e=w.world_order(f"seat: {m} as {st} for {budget}","the director")
        if e.data["result"]!="done": print("  refused",e.text[:200]); return
        b=M.Bridge(GameClient("http://localhost:8000",st,http=g.http),m,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); read_whole(b,b.serve("state",{}))
        if extra!="open": b.serve("stand_by",{"until":"eight bells"})
        bs.append(b)
    dig={}
    end=off+3600+more; 
    for t in sorted({off+3599,off+3600,off+3601,*mid,end}):
        g.driver.tick(t-w.clock.tick)
        if extra=="journal" and t==off+3599: [b.serve("journal",{"note":"The last second."}) for b in bs]
        if extra=="owner" and t==off+3599: w.submit("make sail")
        dig[t]=(json.loads(json.dumps(w.save())),w.log.digest(),[(e.tick,e.kind,e.text) for e in w.log.all()])
    out=[]
    for t,(d,dg,rows) in dig.items():
        for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
            c=replay.replay(json.loads(json.dumps(d)),ship_factory,road=r); s=c.save()
            ok=(c.log.digest()==dg,s["station_acts"]==d["station_acts"],s.get("inputs")==d.get("inputs"),list(director_seats(c)))
            out.append((t-off-3600,"T" if r==replay.BY_TRANSCRIPT else "A",ok[0],ok[1],ok[2]))
    rel=[(e.tick-off,e.kind) for e in w.log.all() if e.kind in("agent.stopped","clock.bell") and e.tick-off>=3590][:5]
    print("taken",off,sts,budget,extra,rel,"| ALL SAME" if all(x[2] and x[3] and x[4] for x in out if x[1]=="A") and all(x[2] and x[4] for x in out) else [x for x in out if not all(x[2:])],[dig[end][1][:10]],flush=True)
for off in (0,1800,417,60): go(off,["officer"])
go(0,["officer","lookout"]); go(1800,["officer","lookout"],extra="journal"); go(0,["officer"],budget="2 samples",more=0)
for off in (0,1800): go(off,["officer"],extra="journal")
go(0,["officer"],extra="owner"); go(0,["officer"],extra="open")

# 640 (second argument: ignored, or default)
import sys,json,signal,time,tempfile,os,pathlib
mode=sys.argv[2]; signal.signal(signal.SIGINT, signal.SIG_IGN if mode=="ignored" else signal.default_int_handler)
sys.path.insert(0,sys.argv[1])
from freesail.ui.harbour import Door
T=tempfile.mkdtemp()
hears=("import time,sys,os\ntry:\n    print('up',os.getpid(),sys.argv[1:],os.getcwd()==os.path.realpath(%r),os.environ.get('MARK'),flush=True)\n    time.sleep(600)\nexcept KeyboardInterrupt:\n    print('released the station',flush=True)\n    sys.exit(int(%r))\n"%(T,"3"))
deaf="import time,signal\nsignal.signal(signal.SIGINT,signal.SIG_IGN)\nprint('up',flush=True)\ntime.sleep(600)\n"
self_="print('up',flush=True)\nraise SystemExit(4)\n"
os.environ["MARK"]="m"
for kind in ("api","local","codex","claude"):
    for nm,ch in (("hears",hears),("ends itself",self_),("no such program",None))+((("deaf",deaf),) if kind in("local",) else ()):
        try:
            d=Door("d1",kind,"watcher",[sys.executable,"-c",ch,"a b","--x"] if ch else ["/no/such/program-here"],cwd=T)
        except Exception as e: print(mode,kind,nm,"RAISES",type(e).__name__,str(e)[:90]); continue
        u=time.monotonic()+20
        while not d.output()[0] and time.monotonic()<u: time.sleep(.05)
        if nm=="ends itself" or ch is None:
            while d.running and time.monotonic()<u: time.sleep(.05)
            time.sleep(.5)
        same=d.output()[0] and str(d.proc.pid) in d.output()[0][0]
        b=time.monotonic(); d.stop(); print(mode,kind,nm,"took",round(time.monotonic()-b,1),"pid its own",bool(same),"code",d.code,d.state()["state"],[x[-110:] for x in d.output()[0]][-3:],flush=True)

# 636: every scenario (second and third arguments: a share of them)
import sys,pathlib,tempfile,math,glob
sys.path.insert(0,sys.argv[1]); sys.path.insert(0,sys.argv[1]+"/tests")
from test_harbour import Port,PageClient
names=sorted(glob.glob(sys.argv[1]+"/data/scenarios/*.yaml"))[int(sys.argv[2])::int(sys.argv[3])]
for f in names:
    f="data/scenarios/"+f.split("/")[-1]; t=pathlib.Path(tempfile.mkdtemp()); p=Port(t)
    try:
      with PageClient(p.app) as c:
        r=c.post("/api/harbour/start",json={"scenario":f})
        if r.status_code!=200: print(f,r.status_code,r.text[:80]); continue
        cap=lambda: c.get("/api/harbour/state").json()["game"]["captains"]
        w=p.driver.world; own=w.own.id
        allv=[(v.name,v.nation) for v in w.vessels.vessels if v.id!=own]
        a=cap(); 
        with p.driver.lock: w.run(1)
        b=cap()
        with p.driver.lock: w.run(600)
        d=cap(); dist={v.name:round(math.hypot(v.x-w.vessel.x,v.y-w.vessel.y)/1852,1) for v in w.vessels.vessels if v.id!=own} if allv and hasattr(w.vessel,"x") else ""
        if allv: print(f.split("/")[-1],w.scenario.nation,"| ships",len(allv),"| tick 0",a,"| 1 s",b,"| 10 min",d,"| dropped:",[(n,dist and dist.get(n),w.lookout.sail_name("sail:"+next(v.id for v in w.vessels.vessels if v.name==n))) for n in a if n not in d],flush=True)
    except Exception as e: print(f,repr(e)[:200],flush=True)

# 636: a seat taken at the opening
import sys,pathlib,tempfile
sys.path.insert(0,sys.argv[1]); sys.path.insert(0,sys.argv[1]+"/tests")
from test_harbour import Port,PageClient
def G(f):
    p=Port(pathlib.Path(tempfile.mkdtemp())); c=PageClient(p.app); c.__enter__(); c.post("/api/harbour/start",json={"scenario":f"data/scenarios/{f}.yaml"}); return p,c,p.driver.world
p,c,w=G("squadron"); st=lambda:c.get("/api/harbour/state").json()
r=c.post("/api/agents/captain",json={"model_name":"made-up-b","door":"api","ship":"Medusa"}); print("seat Medusa's captain at the opening",r.status_code,str(r.json())[:200])
for n in (0,120):
    with p.driver.lock: w.run(n) if n else None
    s=st(); print(w.clock.tick,s["game"]["captains"],"| stations",[x for x in s["stations"] if "aptain" in str(x)][:3] if isinstance(s["stations"],list) else str(s["stations"])[:400])
r=c.post("/api/agents/captain",json={"model_name":"made-up-c","door":"api","ship":"Nimble"}); print("by hand, unlisted:",r.status_code,str(r.json())[:160])

# 636: a name learned by hail (zz-near.yaml is encounter.yaml with both strangers laid within three cables)
from freesail import units
from freesail.world.geo import destination
st=lambda:c.get("/api/harbour/state").json()["game"]["captains"]
for who,word in (("Two Brothers","brig"),("Renard","cutter")):
    p,c,w=G("zz-near"); v=w.vessels.find(who)
    with p.driver.lock: w.run(60); w.run(60)
    print(who,"| before the hail",st())
    with p.driver.lock: e=w.submit("hail the "+word+": what ship is that"); print("  ",str(getattr(e,"text",e))[:160])
    last=None
    for k in range(14):
        with p.driver.lock:
            if k==10: v.position=destination(w.position,200.0,40*units.NAUTICAL_MILE)
            w.run(15)
        x=(st(),w.lookout.ident_name("sail:"+v.id),w.lookout.sail_name("sail:"+v.id))
        if x!=last: print("  ",w.clock.tick,"away" if k>=10 else "",x); last=x
    print("  ",[e.text[:170] for e in w.log.all() if e.kind.startswith("hail")][-3:])
```
