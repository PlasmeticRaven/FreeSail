# VERDICT 97: package 152's line at its new tip, `01ef92183`

| hash | what | verdict |
|---|---|---|
| `01695b7a1` | the join | **PASS** (VERDICT-94) |
| `94889d012` | 667 | **PASS** (VERDICT-95) |
| `1dfac0a74` | 667's successor | **PASS** |
| `06823947d` | 414, re-stacked | **PASS**: the same change as `e2224fdae` by its patch id, which passed in VERDICT-96 |
| `858592ef5` | 672, re-stacked | **PASS**: the same change as `c5fb34c6e`, likewise |
| `01ef92183` | 684 | **PASS** |
| `158330a08` | 669 | **PASS** (VERDICT-96) |

"The trunk" is aa2c68df7. Everything below was played on the tip, which holds all of the line. OBSERVED is what I played, by stand-in models; READ is what I have from the code alone. Python 3.11, Linux; no real agent program, model or client was started.

## 667's successor

**The scene of the must (OBSERVED).** A model's captain of the brig X, under a director's seat, comes aboard us in the boat by their own order. `unseat: X` is given three ways: as an input, as the director's order at the console, and by a model at the director's station with its own tool; each at the whole minute and 37 seconds past it. In all six the captain is stood down, the seat ends, and both replays have every ship's log, the director's log and the seats as played.

**My forty saves of the twelve games, and the trunk's forty,** opened once more on the tip by checkpoint, by journal and as another build's: every one as played, and each played on, saved and replayed by both roads as played.

**While our officer commands the launch the post is held (OBSERVED).** Another model asks for it at each of the three doors.
- Refused in words the game had: "The station of the officer of the watch is held by ..., through the API door; a station that is held is taken by nobody else."
- Nothing is left behind: the save, the consent records and the desk are as they were.
- The other model may have the lookout. The officer's own door, come again, is given the officer's station in the launch.

**An older save in which two had it (OBSERVED).** On the trunk two come to have it only after a load, when the desk no longer knows the first. Such a save, made so by the trunk:
- It opens as played, by checkpoint and by journal, and both are there.
- The first officer's door is let in again, in the launch. The second's is refused, in the game's words: the officer in the launch has the post. On the trunk it was the other way about.
- When the launch is hoisted in, the officer who was in her is gone from the ship's list with no word said, and the second has the post. THAT IS THE TRUNK'S OWN: it does the same. See the list.

## 684

**Where a seat's door is seated, and what is counted (OBSERVED).** With the captain in the launch, and come aboard the X: `seat: ... as officer` is given for the officer of his own ship; the door is seated there, by the API, the bridge and the local runner; the hour is counted there, and goes on when he is home; `unseat:` reaches it. `as captain` is refused, as held by the player; `as captain of X` is given. Both replays of all eight games are the play's.

**A game of before (OBSERVED).** Fifty-six such saves, from the trunk and from 858592ef5, some ordered as an input and some at the director's console:
- By checkpoint: all as played.
- By journal and as another build's: every ship's log, the seats and their holders are as played in all of them. The director's log is as played but for two things: one phrase, this hash's own, under the next heading; and, where he had gone home, the minute in which the launch's seat ended, which the trunk's own replay of that save has wrong in the same way.

**A model that HOLDS the seat given for the launch's officer (OBSERVED),** when its door comes again: it is let in where it was, in the launch, and told "Taken again under the director's seat: 0.0 of 1 hours used on the owner's key", and it is counted there. So a seat of before stands as it stood. (On the trunk, in play, it ends when he goes home and the launch is hoisted in. I did not play that on the tip.)

## For the lead to weigh: the claim is not quite true, and I hold it no must

"An older game is replayed as played: every ship's log, the director's and the seats." Where the order was given by THE DIRECTOR'S OWN ROAD with the captain in the launch, the replay's entry in the director's log says of it that "it reached the player's own ship (the Amazon)", where the play said that "it reached the ship the player is aboard (the Amazon's launch)". The trunk replays that entry as played. So the hash makes a replay say a small thing that was not so.

I hold it no must: the order, the seat, its station and every ship's log are right, a checkpoint has it right, and the loader says that one entry differs.

WHY (READ): `orders._touch_seat` asks `_resolve` for the target without the words of the play, which `hold` now gives it.

LEAST MEND (not tried): give `_touch_seat` the played words, as `hold` has them (`_played_words`).

## The rest: a list, holding nothing

1. The phrase above.
2. **A save of this hash in an older copy.** By its checkpoint: as played. By its journal alone, with the seat ordered while the captain was away, the older copy reads the order by its own rule: the order's line in the play log names another ship, the seat goes to an officer of the hull he was in, and ends. The save opens and is not refused, and the loader says so in words: "Its replay parted from the game as it was played", between which hours, and how many of the director's entries differ. An older copy can hardly do better, and with the checkpoint beside it nothing is lost.
3. Two officers of one post, in an older save: when the launch comes home one of them is gone with no word. The trunk's own.
4. VERDICT-96's list stands.

## What ran

Slow in, on the tip: `test_taken_captains_seat`, `test_seat_orders_while_he_is_away`, `test_seat_kept_while_he_is_away`, `test_unseat_replays_by_acts`, `test_players_station_at_the_door`, `test_seat_again`, `test_director_door`, `test_boat_command`, `test_boat_director`, `test_kept_seat`, `test_director_limits`: 346 passed.

## Not checked

The known truths, the trials, the long suite, Windows. The harbour starting a door for a seat ordered from the launch. An officer who leaves the prize again. 669 merged with this tip: I merged it with the line before its re-stacking (VERDICT-96).

## The probe

It stands on the first part of VERDICT-95's probe, kept beside it as `fo.py`.

```python
# 667's successor and 684: make F | open F | post | oldpost F
_a=__import__("sys").argv; MODE0=_a[2]; _F=_a[3] if len(_a)>3 else "/nonexistent"
import tempfile as _t; _a[2:]=["open",_F if MODE0 in("make","open","oldpost") and len(_a)>3 else _t.mkdtemp()]
exec(open(__file__.replace("ls.py","fo.py")).read().split('if MODE=="make":')[0])
from test_between_hulls import _brig_alongside
from freesail.agents import mcp_server as M
from test_kept_seat import read_whole
V="made-up-the-second-7"
D.uncallable_seat=lambda *a,**k:""
DIR=lambda w,x:D.direct(w,x,by="the test",road=D.INPUT)
def order(g,x,src):
    with g.driver.lock:
        if src=="input": e=g.world.world_order(x,"the director"); return e.data.get("result"),e.text.replace("World order (the director): ","")[:190]
        return "told",str(DIR(g.world,x))[:190]
def door(g,st,kind,ship="",m=W2):
    try:
        if kind=="mcp":
            b=M.Bridge(GameClient("http://localhost:8000",st,http=g.http,ship=ship),m,wait=0.0,slice_s=0.05,tell_owner=lambda t:None); f=b.serve("state",{}); 
            try: read_whole(b,f)
            except Exception: pass
            return b,(b.phase+" | "+f.replace("\n"," ")[:150])
        c=GameClient("http://localhost:8000",st,http=g.http,ship=ship); a=c.station(m,kind); return c,a.get("phase")+" | "+str(a.get("words"))[-170:]
    except Exception as e: return None,"REFUSED "+str(e)[:200]
def where(w): return sorted((str(i),k,h.model_name[-9:],"rel" if h.agent.released else "HELD",h.agent.samples) for i,x in w.hulls.items() for k,h in (x.__dict__.get("agents") or {}).items())
def away(src,at):
    w,_b,x=_brig_alongside(); g,w=begin(w); consent.Record(V,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent"); grant(w)
    for o in ("go to the boat","out oars"): w.submit(o)
    w.run(70)
    if at=="X":
        w.world_order('ship "X": order heave to for two watches',"the owner"); w.submit("come alongside the X"); w.run(1100); w.submit("go aboard the X"); w.run(200)
        assert w.own is x,w.followed
    return g,w,x
def home(g,at):
    if at=="X": g.driver.submit("go to the boat"); g.driver.tick(60)
    g.driver.submit("come alongside"); g.driver.tick(900); g.driver.submit("come aboard"); g.driver.tick(200)
if MODE0=="make":
    for at in ("launch","X"):
        for src in ("input","console"):
            for kind in ("api","mcp","runner"):
                if src=="console" and kind!="api": continue
                n=f"{at}-{src}-{kind}"; g,w,x=away(src,at); print("==",n,"followed",w.followed); print("  ",order(g,f"seat: {W2} as officer for 1 hours",src)); print("  ",{k:v.get("hull") for k,v in director_seats(w).items()}); put(w,n+"-1ordered"); c,r=door(g,"officer",kind); print("   the door:",r[:230]); print("   stations",where(w)); g.driver.tick(130); put(w,n+"-2seated"); print("  ",order(g,f"seat: {W2} as captain for 5 samples",src),"\n  ",order(g,f"seat: {W2} as captain of X for 5 samples",src)); g.driver.tick(61)
                home(g,at); print("   home",str(w.followed),SE(w),where(w)); put(w,n+"-3home"); print("  ",order(g,"unseat: officer, enough",src),"\n  ",order(g,"unseat: officer, again",src)); g.driver.tick(70); put(w,n+"-4given_up"); print("  ",DL(w)[-3:],"\n   roads",roads(w),flush=True)
elif MODE0=="open":
    for p in sorted(F.glob("*.json")):
        was=json.loads((F/(p.stem+".txt")).read_text())
        for how in ("checkpoint","journal","another's"):
            t=pathlib.Path(tempfile.mkdtemp()); d=json.loads(p.read_text()); (t/"a.json").write_bytes(p.read_bytes()); how=="checkpoint" and shutil.copy(p.with_suffix(".checkpoint"),t/"a.checkpoint")
            if how=="another's": (t/"a.json").write_text(json.dumps(d|{"build":ANOTHER,"builds":[ANOTHER]}))
            try:
                w,r=replay.load_report(t/"a.json",ship_factory,replay_anyway=True); o=[p.stem,how,r.road,cmpr(snap(w),was)]
                if how=="checkpoint":
                    if "2seated" in p.stem:
                        g,w=begin(w); _,x=door(g,"officer","api"); o+=["| its door comes again:",x[:200],where(w),SE(w)]; w.run(200); o+=["on",SE(w)]
                    else: w.run(200)
                    o+=["| on",roads(w)]
                print(*o,flush=True)
            except Exception as e: print(p.stem,how,"ERR",repr(e)[:260],flush=True)
elif MODE0=="unseat":
    from test_director import seat_director
    from freesail.agents import Fake
    for src in ("input","console","tool"):
        for at in (0,37):
            w=hove_to_world(); a=destination(w.position,200.0,900.0); la,lo=a.lat_deg,-a.lon_deg; w.world_order(f'ship: a merchant brig "X" of Britain at {int(la)} {la%1*60:.2f} N {int(lo)} {lo%1*60:.2f} W, bound for Falmouth, intent: bound for Falmouth'); w.run(120)
            g,w=begin(w); grant(w); order(g,f"seat: {W2} as captain of X for 99 samples","input"); c,_=door(g,"captain","api","X"); x=w.vessels.find("X").crew; him=x.people.captain; sent=0
            while w.clock.tick<3000 and str(him.hull)!=str(w.own.id):
                g.driver.tick(1); t=w.clock.tick
                if t%60==at and not sent: sent=G[0]=give(c,call("submit_order",text="send the boat to the frigate with the captain"))
                elif t%60==(at+1)%60 and G[0]: G[0]=0; give(c,idle)
            play(g,c,w.clock.tick+200,at,["sound the well"]); g.driver.tick((at-w.clock.tick)%60)
            if src=="tool":
                seat_director(w,Fake([Reply(calls=(call("world_order",text="unseat: X, the watch is relieved"),))],when_done=Reply())); 
                for _ in range(700):
                    g.driver.tick(1)
                    if not director_seats(w): break
            else: print("  ",order(g,"unseat: X, the watch is relieved",src))
            g.driver.tick(70); print("== given up on the visit by",src,at,HE(w),SE(w),[e.kind for e in w.log.all() if e.kind in("agent.stopped","world.order")][-2:],"roads",roads(w),flush=True)
elif MODE0 in ("post","oldpost"):
    def scene():
        w=_brig_alongside()[0]; g,w=begin(w); consent.Record(V,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent"); c,_=door(g,"officer","api"); n=0
        for text in ("go to the boat","out oars"):
            for _ in range(900):
                if w.clock.tick%60==0 and give(c,call("submit_order",text=text)): break
                g.driver.tick(1)
            give(c,idle); g.driver.tick(20)
        g.driver.tick(130); return g,w,c
    if MODE0=="post":
        for kind in ("api","mcp","runner"):
            g,w,c=scene(); b=json.loads(json.dumps(w.save())); b.pop("sail_salt",None); rec=sorted(p.name for p in (g.tmp/"consent").glob("*")); ns=len(g.driver.desk.seats); _,r=door(g,"officer",kind,m=V); a=json.loads(json.dumps(w.save())); a.pop("sail_salt",None); print("==",kind,"our officer",where(w),"\n   another asks for the post:",r[:260],"| nothing left:",a==b,rec==sorted(p.name for p in (g.tmp/"consent").glob("*")),len(g.driver.desk.seats)-ns)
            _,r=door(g,"lookout",kind,m=V); print("   asks for the lookout:",r[:90]); _,r=door(g,"officer","api"); print("   the officer's own door again:",r[-120:],where(w)); g.driver.tick(60); print("   roads",roads(w),flush=True)
        if len(_a)>3 and "make" in sys.argv: pass
    else:
        if sys.argv[1].endswith("/o"):
            g,w,c=scene(); t=pathlib.Path(tempfile.mkdtemp()); replay.save_to_file(w,t/"z.json"); w=replay.load_report(t/"z.json",ship_factory)[0]; g,w=begin(w); consent.Record(V,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent"); _,r=door(g,"officer","api",m=V); print("   another asks:",r[-90:],where(w)); g.driver.tick(300); put(w,"two-had-it"); print("  ",roads(w))
        else:
            p=F/"two-had-it.json"; was=json.loads((F/"two-had-it.txt").read_text())
            for how in ("checkpoint","journal"):
                t=pathlib.Path(tempfile.mkdtemp()); shutil.copy(p,t/"a.json"); how=="checkpoint" and shutil.copy(p.with_suffix(".checkpoint"),t/"a.checkpoint"); w,r=replay.load_report(t/"a.json",ship_factory,replay_anyway=True); print("==",how,r.road,cmpr(snap(w),was),where(w)); g,w=begin(w); consent.Record(V,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent")
                for m in (V,W2): print("  ",m,"comes again:",door(g,"officer","api",m=m)[1][-220:],where(w))
                for o in ("come alongside","come aboard"): g.driver.submit(o); g.driver.tick(900)
                print("   the boat home",where(w)); e=g.driver.submit("stand down the officer"); print("  ",getattr(e,"text",e),where(w)); g.driver.tick(100); print("   roads",roads(w),flush=True)
```
