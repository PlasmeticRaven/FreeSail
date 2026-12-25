# ruff: noqa
"""A scripted model at the prize's captain's station: is it told, woken, and once each? What it is shown;
a door gone silent; and a parting by order. python held_prize.py <near|silent|slow|detach|dissolve|signal> <hours>"""
import sys
from company import start, prize
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import captain
from freesail.agents.model import Reply
n,hours=sys.argv[1],float(sys.argv[2])
w=start(50.06,-4.965) if n!="far" else start(49.98,-4.965); h=prize(w); sq=w.squadrons.commanded_by(w.players.id); turns=[]
def act(last,_):
    if "tool_results" in last: return Reply()
    log=[(e.get("kind"),str(e.get("text"))) for e in (last.get("log") or [])]
    turns.append((w.clock.tick,str(last.get("reason"))[:150],[t for k,t in log if str(k).startswith(("prize","ship.parted","captain.state","crew."))],last.get("notices")))
    if n=="silent" or (n=="back" and w.clock.tick<4200): return Reply()
    if n=="slow": return Reply(text="Carrying on.",calls=(call("stand_by",until="eight bells"),)) if len(turns)%2 else Reply()
    return Reply(calls=(call("stand_by",until="eight bells"),))
m=Harness(h,captain(SamplingPolicy.in_lockstep(600,"notable","urgent"),3600,world=h),Fake([act],loop=True),save=lambda *_:None); m.model_name,m.door="the fake","runner"; m.start()
def st(): c=h.captain; print(w.clock.tick,c.state,"seated",c.seated,"stand_in",c.stand_in,"held",c.held,"books",h.standing.books_loaded(),"station",h.ship.extra.get("station") is not None,"in set",h.id in sq.members,"legs",[l.words for l in c.legs],"anchor",h.at_anchor,flush=True)
hold="hold" in sys.argv
if hold: w.submit("heave to")
st()
if n in("detach","dissolve","signal"):
    w.run(60)
    e=w.world_order(f'squadron "{sq.name}": '+("detach Deux Frères" if n=="detach" else "dissolve"),"the reader") if n!="signal" else w.submit("make the signal part company")
    print("  ORDER",e.kind,e.text[:200])
t0=w.clock.tick; last=None
while w.clock.tick<hours*3600:
    w.run(60); k=(h.captain.state,h.captain.stand_in,h.id in sq.members,h.at_anchor,tuple(h.standing.books_loaded()))
    if k!=last: st(); last=k
print("HER LOG",[(e.tick,e.kind,str(e.severity).split(".")[-1],e.text) for e in h.log if e.kind.startswith(("prize.","ship.parted","agent.deck","agent.nudged","ship.aground")) and e.tick>121])
print("TURNS",len(turns)); [print("   ",t) for t in turns if t[2] or "way" in str(t[3]) or (n=="back" and t[0]>3600)][:10]
print("PLAYER",[(e.tick,e.text) for e in w.log if e.kind.startswith(("squadron","prize.")) and e.tick>121])
print("SIGNALS",[(e.tick,e.kind,e.text[:170]) for e in h.log if e.kind.startswith("signal")][:8]); print("HIS",[(e.tick,e.kind,e.text[:120]) for e in w.log if e.kind.startswith("signal")][:8])
