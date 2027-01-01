"""Prints every line of a shipped scenario played aboard, in the boat and aboard again, and what each awake ship has in sight by the minute."""
import sys; sys.path.insert(0,'.')
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
sf=load_scenario(sys.argv[1]); w=make_scenario_world(sf); begin(w,sf); first=w.own; n={}
def out(tag):
    for h in list(w.hulls.values()):
        L=list(h.log); [print(h.id,e.tick,e.kind,e.text) for e in L[n.get(h.id,0):]]; n[h.id]=len(L)
    print('SEES',w.clock.tick,tag,w.conditions.visibility if w.conditions else None,[(h.id,[(s.feature.id,round(s.distance_m)) for s in h.lookout.sightings if s.seen_as=='sail']) for h in w.hulls.values() if h.lookout])
def run(k,tag):
    for _ in range(k): w.run(60); out(tag)
run(3,'aboard'); print('>',w.submit('heave to').text); run(14,'aboard'); e=w.submit('go to the boat'); print('>',e.kind,e.text); went=e.kind!='order.rejected'; run(8,'boat' if went else 'aboard'); print('>',w.submit('come aboard').text if went else 'not sent'); run(8,'after'); print('WENT',went,'back',w.own is first,'digest',first.log.digest()[:16])
