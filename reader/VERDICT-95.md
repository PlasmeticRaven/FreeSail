# VERDICT 95: package 152's `94889d012` (667): the saves' road

**PASS.** A director's seat goes with the one who holds it, is counted there, and every game I saved of it replays.

"The trunk" is 587809b65; "the join" is 01695b7a1. OBSERVED is what I played, by stand-in models at the owner's-key door; READ is what I have from the code alone. I read the commit whole.

## The seat's holder moved, and the saves about it (OBSERVED)

Two moves:
- **Into a prize:** our officer, under a seat, becomes her prize master. By 300 samples, 30 samples and 1 hour.
- **On a visit:** the brig X's captain, under a seat, comes aboard us in the boat by their own order, and goes home again. By 300 samples, 40 samples and 1 hour.

Each twice: the model gives an order between two ticks AT the whole minute, and 37 seconds past it. In the prize they gave 15 to 33 orders after the taking, aboard us on the visit 12.

- **The seat is counted where they are.** In the prize it ends at 30 samples, and at the hour, and they are stood down there. On the trunk the seat ended at the next look and they were asked on, 46 samples by the end, with nothing counting.
- **Both replays of all twelve games are the play's** in every ship's log, the director's log, the seats and the holder's count.
- **Saved before, during (seven seconds after the move), after, and late or home.** I opened forty of those saves here (all but the visit by 300 samples) by checkpoint, by journal and as another build's: all as played. Each opened by checkpoint was played on, saved and replayed by both roads: all the play's.

**Harder orders, all right, and all replayed by both roads:**
- The session drops during the visit, the director says `seat again:`, and the door comes while the captain is still aboard us, or after they have gone home: counted on from where it stood, and ended when spent.
- A trunk save whose session comes back after the load, and who then goes into the prize: the mark is written as the session returns, and the seat goes with them and is ended there when spent. (By samples, twice. By the hour I saw it counted in the prize, and my time limit cut it before its end.)

## A trunk save opened here (OBSERVED)

The trunk's forty saves of the same games, by the three roads: all as the trunk played them, the seat's ending among it. Played on, saved and replayed: the play's.

## The mark, and an older copy: PLAYED AGAIN WITH THIS HASH (OBSERVED)

The same forty saves made here, opened by the trunk's code and by the join's, with the same answer from both:
- **The save opens**, by checkpoint and by journal. Nothing is refused.
- **Every ship's log is as played**, in all of them.
- **The director's log is not, once the holder has moved.** By the journal the seat ends at the minute after the move, "its station was released", and the loader says that one entry differs, and where. By the checkpoint it is as saved, and the seat ends at the next look.
- Played on in that copy, the holder has no seat and is counted by nothing, as the builder says.
- Played on there, saved, and opened there by its journal: the loader goes by the acts, every ship's log is the play's, and it says again that one entry of the director's differs. (I tried two such.)

The builder's account of it is true of this hash.

## The rest: a list, holding nothing

1. FORCED by the transcript, which the loader does not do for a save of two builds, a marked save played on in an older copy parts in our own log where the seat had been spent in the prize. The same kind of edge as in VERDICT-93 and VERDICT-94.
2. The report says an older copy "passes over" the mark. So it does; there is no word to the player that a seat is lost by it, beyond the loader's one line. The lead has ruled on this.

## What ran

Python 3.11, Linux, stand-ins only; no real agent program, model or client was started. Slow in, which its builder had not run: `test_taken_captains_seat`, `test_seat_again`, `test_seat_taken_again`, `test_kept_seat`, `test_seat_hours_over_a_load`, `test_unseat_replays_by_acts`, `test_seat_ends_on_a_bell`, `test_captain_away`, `test_captain_away_from_a_prize`, `test_director_door`, `test_prizes`, `test_seat_on_another_ship_replays`: 325 passed. No consent file is in the diff.

## Not checked

The known truths, the trials, the long suite, Windows. The harbour's door on a visit, beyond its own test. A prize lost or retaken with the seat's holder aboard her. Two seats whose holders change places.

## The probe

`make` on one tree, `open` on another. The seat order goes to the game itself; the door is a stand-in client at the owner's-key door.

```python
# 667: a director's seat whose holder goes to another ship. make|open folder
import sys; T,MODE,F=sys.argv[1:4]; sys.path[:0]=[T,T+"/tests"]
import json,pathlib,tempfile,shutil
from test_mcp_server import Game
from test_replies_placed import first_action,call
from test_crews import hove_to_world
from test_captain_away import ANOTHER
from freesail.world.geo import bearing_and_distance, destination
from freesail.agents import consent,director as D
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.agents.harness import harnesses_of
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import seats as SS
from freesail.world.orders import director_seats
W2="made-up-of-the-seat-9"; F=pathlib.Path(F); F.mkdir(parents=True,exist_ok=True)
ROWS=lambda w:{str(getattr(h,"id",i)):[(e.tick,e.kind,e.text) for e in h.log.all()] for i,h in w.hulls.items()}
DL=lambda w:[(e.tick,e.text) for e in D.log_of(w).entries]
def SE(w): return {k:(SS.used_words(w,k,v),(lambda h:h and (h.station.name,h.agent.released,str(getattr(h.world,"id","")or getattr(h.world.own,"id",""))))(SS.holder_of_seat(w,k,v))) for k,v in director_seats(w).items()}
def HE(w): return sorted((h.station.name,h.model_name,h.agent.released,h.agent.samples) for _,h in harnesses_of(w) if h.model_name==W2)
snap=lambda w:json.loads(json.dumps([ROWS(w),DL(w),SE(w),HE(w)]))
def cmpr(a,b):
    if a[0]!=b[0]:
        k=next(k for k in b[0] if a[0].get(k)!=b[0][k]); x,y=a[0].get(k,[]),b[0][k]; d=next(((p,q) for p,q in zip(y,x) if p!=q),(len(y),len(x)))
        return ["LOG",k,str(d)[:260],"same lines" if sorted(x)==sorted(y) else ""]+[a[i]==b[i] or ("now",a[i] if i>1 else [e for e in a[i] if e not in b[i]],"play",b[i] if i>1 else [e for e in b[i] if e not in a[i]]) for i in (1,2,3)]
    r=[a[i]==b[i] or ("now",a[i] if i>1 else [e for e in a[i] if e not in b[i]],"play",b[i] if i>1 else [e for e in b[i] if e not in a[i]]) for i in (1,2,3)]
    return "ALL" if r==[True]*3 else ["logs same"]+r
def roads(w):
    s=snap(w); d=json.loads(json.dumps(w.save())); return [cmpr(snap(replay.replay(json.loads(json.dumps(d)),ship_factory,road=q)),s) for q in (replay.BY_TRANSCRIPT,replay.BY_ACTS)]
def begin(w):
    t=pathlib.Path(tempfile.mkdtemp()); g=Game(t,w); w=g.world; consent.Record(W2,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent"); w.consent_records_dir=str(t/"consent"); return g,w
def grant(w): w.scenario.director={"models":[W2],"seats":3,"seats_in_voyage":9}; D.set_brief(w,"quiet-passage",source="t")
def put(w,n): replay.save_to_file(w,F/(n+".json")); (F/(n+".txt")).write_text(json.dumps(snap(w))); print("  ",n,w.clock.tick,SE(w),HE(w),flush=True)
def give(c,x):
    try:
        if c.turns(wait=0).get("floor")=="model": c.reply(Reply(calls=(x,))); return 1
    except Exception as e: return 0
    return 0
idle=call("stand_by",until="1 minute")
G=[0]
def play(g,c,until,at,words,n=[0]):
    w=g.world
    while w.clock.tick<until:
        g.driver.tick(1); t=w.clock.tick
        if t%60==at: G[0]=give(c,call("submit_order",text=words[(t//60)%len(words)])); n[0]+=G[0]
        elif t%60==(at+1)%60 and G[0]: G[0]=0; give(c,idle)
    return n[0]
if MODE=="make":
    only=sys.argv[4:] 
    for bud in ("300 samples","30 samples","1 hours"):
      for at in (0,37):
        b=bud.replace(" ","_"); n=f"prize-{b}-at{at}"
        if only and only[0] not in n: continue
        g,w=begin(first_action()); grant(w); g.driver.tick(60); R=next(h for h in w.hulls.values() if getattr(h.ship,"name","")=="Renard")
        with g.driver.lock: assert w.world_order(f"seat: {W2} as officer for {bud}","the director").data["result"]=="done"
        c=GameClient("http://localhost:8000","officer",http=g.http); c.station(W2,"api"); print(n); O=["sound the well","ask the lookout what is in sight"]
        k=play(g,c,880,at,O); put(w,n+"-1before"); play(g,c,901,at,O)
        with w.as_hull(R): R.submit("strike the colours")
        while w.clock.tick<1500 and not (R.agents.get("captain") and R.agents["captain"].model_name==W2): play(g,c,w.clock.tick+1,at,O)
        print("   in the prize at",w.clock.tick); play(g,c,w.clock.tick+7,at,O); put(w,n+"-2during"); k=play(g,c,1500,at,O); put(w,n+"-3after"); k0=k; k=play(g,c,5400,at,O); print("   orders in the prize",k-k0); put(w,n+"-4late"); print("   orders",k,DL(w)[-1:],"roads",roads(w),flush=True)
    for bud in ("300 samples","40 samples","1 hours"):
      for at in (0,37):
        n=f"visit-{bud.replace(' ','_')}-at{at}"
        if only and only[0] not in n: continue
        w=hove_to_world(); a=destination(w.position,200.0,900.0); la,lo=a.lat_deg,-a.lon_deg; w.world_order(f'ship: a merchant brig "X" of Britain at {int(la)} {la%1*60:.2f} N {int(lo)} {lo%1*60:.2f} W, bound for Falmouth, intent: bound for Falmouth'); w.run(120)
        g,w=begin(w); grant(w)
        with g.driver.lock: e=w.world_order(f"seat: {W2} as captain of X for {bud}","the director"); assert e.data["result"]=="done",e.text
        c=GameClient("http://localhost:8000","captain",http=g.http,ship="X"); c.station(W2,"api"); x=w.vessels.find("X").crew; print(n); O=["sound the well","ask the lookout what is in sight"]
        play(g,c,240,at,O); put(w,n+"-1before"); sent=0; him=x.people.captain
        while w.clock.tick<3000 and str(him.hull)!=str(w.own.id):
            g.driver.tick(1); t=w.clock.tick
            if t%60==at: G[0]=give(c,call("submit_order",text="send the boat to the frigate with the captain" if not sent else "sound the well")); sent=sent or G[0]
            elif t%60==(at+1)%60 and G[0]: G[0]=0; give(c,idle)
        print("   aboard us",str(him.hull)==str(w.own.id),w.clock.tick,[e.text[:100] for e in x.log.all() if "boat" in e.text][-2:]); play(g,c,w.clock.tick+7,at,O); put(w,n+"-2during"); k0=play(g,c,w.clock.tick,at,O); k=play(g,c,w.clock.tick+1500,at,O); print("   orders aboard us",k-k0); put(w,n+"-3after")
        with g.driver.lock: w.world_order(f"person: {him.name} comes aboard the X")
        play(g,c,w.clock.tick+300,at,O); put(w,n+"-4home"); print("  ",DL(w)[-1:],"roads",roads(w),flush=True)
else:
    for p in sorted(F.glob("*.json")):
        if len(sys.argv)>4 and sys.argv[4] not in p.stem: continue
        was=json.loads((F/(p.stem+".txt")).read_text())
        for how in ("checkpoint","journal","another's"):
            t=pathlib.Path(tempfile.mkdtemp()); d=json.loads(p.read_text()); (t/"a.json").write_bytes(p.read_bytes()); how=="checkpoint" and shutil.copy(p.with_suffix(".checkpoint"),t/"a.checkpoint")
            if how=="another's": (t/"a.json").write_text(json.dumps(d|{"build":ANOTHER,"builds":[ANOTHER]}))
            try:
                w,r=replay.load_report(t/"a.json",ship_factory,replay_anyway=True); o=[p.stem,how,r.how,r.road,cmpr(snap(w),was),[x[:140] for x in r.words if "differ" in x or "parted" in x]]
                if how=="checkpoint": w.run(200); o+=["| on 200 s",SE(w),roads(w)]
                print(*o,flush=True)
            except Exception as e: print(p.stem,how,"ERR",repr(e)[:260],flush=True)
```
