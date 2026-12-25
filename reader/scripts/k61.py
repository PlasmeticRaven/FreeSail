"""Saves between builds, for the kept seat; no part of the kept seat's own is imported. k61.py make <dir> | load <dir>"""
import sys, json, shutil, tempfile, pathlib, re
import test_mcp_server as TM
from freesail.agents import consent, mcp_server as M
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
WHO=TM.WEIGHTS; O="officer of the watch"; tmp=lambda: pathlib.Path(tempfile.mkdtemp())
def st(w): return json.loads(json.dumps(sorted((h.ship.name,n,a.model_name,"let go" if a.agent.released else "held",bool(a.agent.has_deck),a.agent.stand_by.words if a.agent.stand_by else None,a.agent.seatings,len(a.journal.entries),0) for h in w.hulls.values() for n,a in h.agents.items())))
def yes(t): consent.Record(WHO,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent")
def br(G): return M.Bridge(GameClient("http://localhost:8000","officer",http=G.http),WHO,wait=0.0,tell_owner=lambda x:None)
def whole(b,x):
    o=[x]
    while "and the result is not whole" in o[-1]: o.append(b.serve("state",{}))
    return "\n".join(o)
d=pathlib.Path(sys.argv[2])
def br2(G,name,who=WHO): return M.Bridge(GameClient("http://localhost:8000",name,http=G.http),who,wait=0.0,tell_owner=lambda x:None)
if sys.argv[1]=="make6":
    """the same model opts out at the watcher's, is let go at the officer's after it, and is seated there again: the old rule asked nothing"""
    d.mkdir(exist_ok=True); t=tmp(); yes(t); G=TM.Game(t); m={}
    a=br2(G,"officer"); whole(a,a.serve("state",{})); w=br2(G,"watcher"); whole(w,w.serve("state",{})); G.driver.tick(60); w.serve("opt_out",{"reason":"Not now."}); G.driver.tick(60); a.serve("stand_down",{"note":"All well."}); a.close(); G.driver.tick(60)
    c=br2(G,"officer"); f=whole(c,c.serve("state",{})); print("seated again with nothing asked:",c.phase); c.serve("submit_order",{"text":"say all is well"}) if c.phase=="station" else None; c.serve("stand_by",{"until":"a glass"}); G.driver.tick(120)
    replay.save_to_file(G.world,d/"six.json"); m["six"]=(st(G.world),G.world.log.digest()); (d/"marks").write_text(json.dumps(m)); print(m["six"][0])
elif sys.argv[1]=="changed":
    t=tmp(); yes(t); G=TM.Game(t); a=br2(G,"officer"); whole(a,a.serve("state",{})); G.world.submit("you have the deck"); replay.save_to_file(G.world,t/"c.json"); b=br2(G,"watcher","model-two"); whole(b,b.serve("state",{})); print("consent open",b.phase); old=G.world; new=replay.replay(json.loads((t/"c.json").read_text()),ship_factory); G.driver.world=new
    whole(b,b.serve("answer",{"text":"Yes."})); print("yes: phase",b.phase,"| seated in the game put away","watcher" in old.agents,"| in hand","watcher" in new.agents); a.serve("submit_order",{"text":"set the royals"}); print("the living door's order in the old",any("royals" in e.text for e in old.log.all()),"| in the new",any("royals" in e.text for e in new.log.all()))
elif sys.argv[1]=="make":
    d.mkdir(exist_ok=True); t=tmp(); yes(t); G=TM.Game(t); m={}
    def sv(n): G.driver.tick(30); replay.save_to_file(G.world,d/f"{n}.json"); m[n]=(st(G.world),G.world.log.digest())
    b=br(G); whole(b,b.serve("state",{})); G.world.submit("you have the deck"); b.serve("stand_by",{"until":"eight bells"}); G.driver.tick(60); sv("a at the station"); b.close(); G.driver.tick(60); sv("b its door closed"); c=br(G); whole(c,c.serve("state",{})); G.driver.tick(60); sv("c seated again"); (d/"marks").write_text(json.dumps(m)); [print("  ",n,a) for n,(a,_) in m.items()]
else:
    m=json.loads((d/"marks").read_text())
    for n,(a,dg) in m.items():
        for road in ("checkpoint","replay"):
            t=tmp(); shutil.copy(d/f"{n}.json",t/"g.json")
            if road=="checkpoint": shutil.copy(d/f"{n}.checkpoint",t/"g.checkpoint")
            try: g,r=replay.load_report(t/"g.json",ship_factory)
            except Exception as e: print("==",n,road,"STOPS",type(e).__name__,str(e)[:300]); continue
            A=[[*x[:8],0] for x in a]; same=st(g)==A; lg=g.log.digest()==dg; yes(t); G=TM.Game(t,g); b=br(G); f=whole(b,b.serve("state",{})); print("==",n,"|",r.how,getattr(r,"road",""),"| log",lg,"| seats",same or st(g),"| brief",TM.BRIEF in f if hasattr(TM,"BRIEF") else "This is a message from the harness of FreeSail" in f,"|",[re.sub("rules [0-9a-f]+","rules",x)[:140] for x in r.words])
