# ruff: noqa
"""A seat of hours over a load, by every reading of a save I find; read twice; saved after by three roads; released and taken again after the load; the tick of the load itself; a seat on another station at once."""
import sys,json,argparse,tempfile
from pathlib import Path
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/"tests")]
from test_seat_hours_over_a_load import *  # noqa
from test_agent_api import _door,_reply,_granted,WEIGHTS,Game
from test_seat_hours_over_a_load import _ten_minutes_of_a_seat,_told,_marks
def held(w): return director_seats(w).get(KEY)
def say(w): return _told(w) if held(w) else "the seat is gone"
def sw(path,until=None): return console.start_world(argparse.Namespace(load=str(path),until=until,replay_anyway=True,scenario=None))[0]
def game(t,w,g): x=Game(t,world=w); x.world.consent_records_dir=str(g.records); return x
def roads(w,what):
    data=json.loads(json.dumps(w.save())); out=[]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        c=replay.replay(data,ship_factory,road=r); out.append((c.log.digest()==w.log.digest(),director_seats(c)==director_seats(w),say(c)==say(w)))
    print("    ",what,"the two replays: log, seats, hours",out)
def T(): return Path(tempfile.mkdtemp())
what=sys.argv[1]
if what=="roads":
    t=T(); g,p=_ten_minutes_of_a_seat(t); print("saved with",say(g.world))
    for n,f in (("start_world, the checkpoint",lambda:sw(p)),("start_world --until 300",lambda:sw(p,300))):
        w=f(); m=_marks(w); x=game(t,w,g); x.driver.tick(3600); print("  ",n,"|",m,"| an hour with nobody:",say(w)); roads(w,n)
    c=p.with_suffix(".checkpoint"); [q.unlink() for q in p.parent.iterdir() if q!=p]; w=sw(p); print("   start_world, no checkpoint:",w.loaded_from,_marks(w)); x=game(t,w,g); x.driver.tick(3600); print("      an hour:",say(w)); roads(w,"replayed")
    import io,contextlib
    con=console.Console.__new__(console.Console) if hasattr(console,"Console") else None; print("   classes",[n for n in dir(console) if "onsole" in n])
if what=="twice":
    t=T(); g,p=_ten_minutes_of_a_seat(t); w=sw(p); g2=game(t,w,g); s=g2.driver.save("at-once"); print("saved in the second of the load:",say(w),_marks(w)); roads(w,"at once")
    w2=sw(Path(s.data["path"])); print("   read again:",_marks(w2)); g3=game(t,w2,g); g3.driver.tick(1200); s=g3.driver.save("later"); w3=sw(Path(s.data["path"])); print("   and again twenty minutes on:",_marks(w3),say(w3)); g4=game(t,w3,g); a=_door(g4,"officer",WEIGHTS); print("   taken:",a["words"][-90:]); _reply(g4,"officer",a["key"],"",("stand_by",{"until":"ten minutes"})); g4.driver.tick(600); print("   ten minutes on:",say(w3)); roads(w3,"then"); s=g4.driver.save("third"); w5=sw(Path(s.data["path"])); print("   read a fourth time:",_marks(w5)[2:]); g5=game(t,w5,g); g5.driver.tick(3000); print("   fifty minutes:",say(w5)); roads(w5,"last")
if what=="released":
    for how in ("the captain","unseat","same second"):
        t=T(); g,p=_ten_minutes_of_a_seat(t); w=sw(p); g2=game(t,w,g); 
        if how!="same second": g2.driver.tick(1200)
        if how=="the captain": w.submit("stand down the officer of the watch"); g2.driver.tick(60); print(how,"|",say(w),"released",w.agents[OFFICER].agent.released); g2.driver.tick(300); print("    five minutes on:",say(w))
        elif how=="unseat": print(how,"|",w.world_order("unseat: officer, he is not there").text[-160:],"|",say(w))
        else:
            a=_door(g2,"officer",WEIGHTS); print(how,"|",_marks(w),say(w)); _reply(g2,"officer",a["key"],"",("stand_by",{"until":"ten minutes"})); g2.driver.tick(600); print("    ten on",say(w)); g2.http.post("/api/agents/officer/release",json={"reason":"the door closed","key":a["key"]}); g2.driver.tick(90); print("    dropped, 90 s:",say(w)); s=g2.driver.save("dropped"); w2=sw(Path(s.data["path"])); print("    read with the station released:",_marks(w2)[2:],say(w2)); g3=game(t,w2,g); g3.driver.tick(200); a=_door(g3,"officer",WEIGHTS); print("    taken 200 s on:",say(w2),a["words"][-90:]); w=w2
        roads(w,how)
if what=="double":  # unattended, then released by a drop that is no word, then taken
    t=T(); g,p=_ten_minutes_of_a_seat(t); w=sw(p); g2=game(t,w,g); g2.driver.tick(600); print("   ",w.agents[OFFICER].stand_down("the door closed",by="the agent API")); 
    for k in (60,240): g2.driver.tick(k); print("   released",k,say(w),held(w))
    a=_door(g2,"officer",WEIGHTS); print("   taken:",say(w),held(w)); roads(w,"double")
