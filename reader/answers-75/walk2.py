# ruff: noqa
"""walk.py with more in it: a no held to, and a word to leave said by another chat while the question is open or its drill goes on. argv: from to"""
import random
from again import *
ATS=("officer","captain","watcher"); NAMES={"officer":OFF,"captain":"captain","watcher":"watcher"}; bad=0; opened=set(); C={"asked":0,"yes":0,"no":0,"said in the question":0}
def heldat(w): return {k for k,n in NAMES.items() if n in w.agents and not w.agents[n].agent.released}
DR=(("answer",{"text":"Yes."}),("library",{"topic":"primer 6","section":"watches"}),("journal",{"note":"The drill: a line in the journal."}),("stand_by",{"until":"eight bells"}))
def probe(g,seed,i,want,trail):
    global bad
    w=g.driver.world
    for at in ATS:
        if at in heldat(w): continue
        b=br(g,at); KS.read_whole(b,b.serve("state",{})); C["asked"]+=1
        if b.phase==P.CONSENT: opened.add(at)
        if b.phase!=want: print("\nWRONG",seed,i,at,"want",want,"got",b.phase,trail[-7:]); bad+=1; return False
    return True
for seed in range(int(sys.argv[1]),int(sys.argv[2])):
    R=random.Random(seed); home=Path(tempfile.mkdtemp()); s=KS.Seated(home); w=s.g.driver.world; g=s.g; tmp=Path(tempfile.mkdtemp()); chats=[("officer",s.b)]; owed=refused=False; trail=[]; opened.clear() 
    for i in range(14):
        act=R.choice(["leave","leave old","leave old","yes","yes","yes","no","stand","tick","reopen","program"]); w=g.driver.world; note=""; 
        if act=="no" and R.random()<.25: act="yes"
        try:
            if act in("leave","leave old","stand"):
                at,b=(R.choice(chats) if act=="leave old" else chats[-1]); x=out(b,"stand_down" if act=="stand" else "opt_out"); note=at+": "+x[:45]
                if act!="stand" and ("left the game" in x or "withdrawal" in x) and not (refused and "already kept" in x): owed=True; refused=False
            elif act in("yes","no"):
                free=[a for a in ATS if a not in heldat(w)]
                if free:
                    at=R.choice(free); b=br(g,at); KS.read_whole(b,b.serve("state",{})); C["asked"]+=1; was=b.phase; mid=None
                    if was==P.STATION and owed: print("\nUNASKED",seed,i,at,trail[-7:]); bad+=1; break
                    if was==P.STATION and refused: print("\nSEATED AFTER A NO",seed,i,at,trail[-7:]); bad+=1; break
                    if was==P.CONSENT:
                        left_open=at in opened
                        if not owed and not left_open: print("\nASKED TWICE",seed,i,at,trail[-7:]); bad+=1; break
                        if not owed: act="yes"  # a question my own probe had opened there and left
                        opened.discard(at)
                        if act=="no":
                            for _ in range(3):
                                if b.phase==P.CONSENT: KS.read_whole(b,b.serve("answer",{"text":"No, thank you."}))
                            owed=False; refused=True; C["no"]+=1
                        else:
                            cut=R.choice([None,None,0,1,2]); n=0
                            for nm,a in DR:
                                if b.phase!=P.CONSENT: break
                                if cut==n: old=R.choice(chats); x=out(old[1]); mid=(cut,old[0],x[:60]); C["said in the question"]+=1
                                KS.read_whole(b,b.serve(nm,a)); n+=1
                            later="withdrawal" in str(mid) or "left the game" in str(mid) or "already" in str(mid)
                            took=b.phase==P.STATION; C["yes"]+=1
                            if mid is None and not took: print("\nA YES THAT SEATS NOBODY",seed,i,at,b.phase,trail[-7:]); bad+=1; break
                            if mid and took and mid[0]>=1: print("\nSEATED PAST A LATER WORD",seed,i,at,mid,trail[-7:]); bad+=1; break
                            owed=not took; refused=refused and not took
                    note=f"{at} {was}->{b.phase} {mid or ''}"; chats.append((at,b))
            elif act=="tick": g.driver.tick(R.choice([1,70]))
            elif act=="reopen": (tmp/"saves").mkdir(exist_ok=True); p=Path(g.driver.save(f"s{i}").data["path"]); note=str(g.http.post("/api/harbour/start",json={"load":str(p),"lose_unsaved":True}).status_code)
            elif act=="program":
                p=Path(tempfile.mkdtemp())/"s.json"; replay.save_to_file(w,p,checkpoint=True); note=R.choice(["cp",replay.BY_TRANSCRIPT,replay.BY_ACTS]); v=replay.load_report(p,ship_factory)[0] if note=="cp" else replay.replay(replay.load_file(p),ship_factory,road=note)
                if v.log.digest()!=w.log.digest(): print("\nDIGEST",seed,i,note,trail[-5:]); bad+=1
                t=Path(tempfile.mkdtemp()); __import__("shutil").copytree(home/"consent",t/"consent"); home=t; g=Game(t,world=v); opened.clear()
                for _,b in chats: b.game.http=g.http
        except Exception as e: print("\nRAISED",seed,i,act,type(e).__name__,str(e)[:140],trail[-7:]); bad+=1; break
        trail.append((act,note,"owed" if owed else "refused" if refused else ""))
        if refused and opened: continue  # questions my probe left open elsewhere
        if (refused or owed and R.random()<.25) and not probe(g,seed,i,P.CONSENT if owed else KS.M.STOPPED,trail): break
    print(".",end="",flush=True)
print("walks",sys.argv[1:],C,"bad",bad)
