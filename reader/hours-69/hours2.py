# ruff: noqa
"""The console's own `replay FILE`, played on; a voice's seat of hours over a load; `seat again:` and `unseat:` of a marked seat; what a save must have for an older copy to refuse it."""
import sys
from pathlib import Path
sys.argv=[sys.argv[0],"none"]; exec(open(Path(__file__).with_name("hours.py")).read())
print("== the console's `replay FILE`, and played on with nobody at the station"); t=T(); g,p=_ten_minutes_of_a_seat(t); said=[]
import io
from freesail.api.session import make_world
con=console.Console(Game(T()).world,out=io.StringIO()); con.handle_line(f"replay {p}"); w=con.world; print("   read:",_marks(w),say(w)); con.handle_line("tick 3600"); print("   an hour on:",say(w),"| the officer's station released:",w.agents[OFFICER].agent.released_reason); print("   the director's log:",[e.text[-130:] for e in __import__("freesail.agents.director",fromlist=["x"]).log_of(w).entries][-1:])
print("== `seat again:` and `unseat:` of a marked seat"); w=sw(p); g2=game(t,w,g); g2.driver.tick(1200)
for o in ("seat again: officer","seat again: officer of the watch",f"seat: {WEIGHTS} as officer for 2 hours"): print("  ",o[:34],"->",w.world_order(o,"the director").text[:330])
print("   budget line:",seats.spending_words(w)[:220])
print("== a voice's seat of hours")
t=T(); g=Game(t); _granted(g,WEIGHTS,seats=3); g.world.world_order('person: supercargo "Mr Pentreath" aboard in the cabin'); print("  ",g.world.world_order(f"seat: {WEIGHTS} as Mr Pentreath for 1 hours").text[:150]); a=_door(g,"Mr Pentreath",WEIGHTS); _reply(g,"Mr Pentreath",a["key"],"",("stand_by",{"until":"ten minutes"})); g.driver.tick(600); g.world.consent_records_dir=str(g.records); s=g.driver.save("voice"); w=sw(Path(s.data["path"])); g2=game(t,w,g); print("   read:",_marks(w),seats.spending_words(w)[-80:]); g2.driver.tick(3600); print("   an hour on:",seats.spending_words(w)[-80:]); d=json.loads(json.dumps(w.save())); print("   replays",[replay.replay(d,ship_factory,road=r).log.digest()==w.log.digest() for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS)])
print("== saves for an older copy"); out=Path(tempfile.gettempdir())/"old-saves-69"; import shutil; shutil.rmtree(out,ignore_errors=True); out.mkdir()
def put(w,n): 
    replay.save_to_file(w,out/f"{n}.json")
def with_cp(x,n): s=x.driver.save(n); q=Path(s.data["path"]); [shutil.copy(f,out/f.name) for f in q.parent.glob(n+".*")]
t=T(); g,p=_ten_minutes_of_a_seat(t); with_cp(g,"1-hours-never-read-again")
w=sw(p); x=game(t,w,g); with_cp(x,"2-hours-read-and-saved-at-once"); x.driver.tick(600); a=_door(x,"officer",WEIGHTS); x.driver.tick(60); w.world_order("unseat: officer, his time is done"); x.driver.tick(120); with_cp(x,"3-hours-read-the-seat-long-given-up")
t=T(); g,p=_ten_minutes_of_a_seat(t,budget="10 samples"); w=sw(p); x=game(t,w,g); x.driver.tick(60); with_cp(x,"4-samples-read-and-saved")
t=T(); g,p=_ten_minutes_of_a_seat(t); g.world.submit("stand down the officer of the watch"); s=g.driver.save("r"); w=sw(Path(s.data["path"])); x=game(t,w,g); x.driver.tick(60); with_cp(x,"5-hours-station-released-read-and-saved")
t=T(); g=Game(t); _granted(g,WEIGHTS,seats=2); g.world.world_order(f"seat: {WEIGHTS} as officer for 1 hours"); g.driver.tick(60); g.world.consent_records_dir=str(g.records); s=g.driver.save("n"); w=sw(Path(s.data["path"])); x=game(t,w,g); with_cp(x,"6-hours-never-admitted-read-and-saved")
