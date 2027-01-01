# ruff: noqa
"""Random walks: one model at three stations by many chats: it asks, says yes, leaves plainly by any chat it has had, stands down; the game runs on, is saved, ended and opened again in the program, or its program is started again. After every plain leaving with no yes since: asked before it is seated, at every station it does not hold. argv: from to"""
import random,json
from again import *
ATS=("officer","captain","watcher"); NAMES={"officer":OFF,"captain":"captain","watcher":"watcher"}; bad=0; tries=0
def heldat(w): return {k for k,n in NAMES.items() if n in w.agents and not w.agents[n].agent.released}
for seed in range(int(sys.argv[1]),int(sys.argv[2])):
    R=random.Random(seed); s,w=start(); g=s.g; tmp=Path(tempfile.mkdtemp()); chats=[("officer",s.b)]; owed=False; trail=[]
    for i in range(14):
        act=R.choice(["leave","leave","yes","yes","stand","tick","reopen","program","leave old"]); w=g.driver.world; note=""
        if act in("leave","leave old","stand") and chats:
            at,b=(R.choice(chats) if act=="leave old" else chats[-1]); x=out(b,"stand_down" if act=="stand" else "opt_out"); note=at+": "+x[:45]
            if act!="stand" and ("left the game" in x or "withdrawal" in x): owed=True
        elif act=="yes":
            free=[a for a in ATS if a not in heldat(w)]
            if free:
                at=R.choice(free); b=br(g,at)
                try: y=yes(b)
                except Exception as e: print('RAISED',seed,i,at,type(e).__name__,str(e)[:160],trail); bad+=1; break
                note=at+" "+y; tries+=1
                if owed and y.startswith("unasked:station"): print("UNASKED",seed,i,at,trail[-6:]); bad+=1
                if "asked, yes" in y and b.phase==P.STATION: owed=False
                chats.append((at,b))
        elif act=="tick": g.driver.tick(R.choice([1,70]))
        elif act=="reopen":
            (tmp/"saves").mkdir(exist_ok=True); p=Path(g.driver.save(f"s{i}").data["path"]); r=g.http.post("/api/harbour/start",json={"load":str(p),"lose_unsaved":True}); note=str(r.status_code)
        elif act=="program":
            p=Path(tempfile.mkdtemp())/"s.json"; replay.save_to_file(w,p,checkpoint=True); road=R.choice(["cp",replay.BY_TRANSCRIPT,replay.BY_ACTS]); v=replay.load_report(p,ship_factory)[0] if road=="cp" else replay.replay(replay.load_file(p),ship_factory,road=road)
            if v.log.digest()!=w.log.digest(): print("DIGEST",seed,i,road,trail[-5:]); bad+=1
            t=Path(tempfile.mkdtemp()); consent.Record(KS.WEIGHTS,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent"); g=Game(t,world=v); note=str(road)
            for _,b in chats: b.game.http=g.http
        trail.append((act,note,"owed" if owed else ""))
        if act.startswith("leave") and owed:
            w=g.driver.world
            for at in ATS:
                if at in heldat(w): continue
                h=w.agents.get(NAMES[at]); n=h.agent.seatings if h else 0; b=br(g,at); KS.read_whole(b,b.serve("state",{})); tries+=1
                if b.phase!=P.CONSENT: print("UNASKED AFTER LEAVING",seed,i,at,b.phase,trail[-6:]); bad+=1
    print(".",end="",flush=True)
print("walks",sys.argv[1:],"askings",tries,"bad",bad)
