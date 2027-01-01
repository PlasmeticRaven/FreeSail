from hands import *
from tests.test_hands_lent_and_taken_off import beside, COMPANY
def own(w,men): at=heads(w); return dict(collections.Counter(at[id(x)][0].split(" ")[0] if at.get(id(x)) else "GONE" for x in men))
part=sys.argv[1]
if part=="rescue":
    w,v,j=beside("a merchant brig","Nancy"); here=w.position
    from freesail.world import crews as K
    for t in (f'ship: a frigate "Juno" of Britain at 50 {(here.lat_deg-50)*60-.15:.2f} N 5 {(abs(here.lon_deg)-5)*60:.2f} W, bound for Falmouth, intent: bound for Falmouth','ship "Juno": order come to an anchor'): print(w.world_order(t).text[:120])
    w.run(600); juno=K.station_world(w,"Juno")[1]; s=Watch(w); s.say("begin"); A=list(crew(w.players).sailors); N=list(crew(j).sailors); J=list(crew(juno).sailors); t0=w.clock.tick
    j.water.state.pumps_lost_tick=w.clock.tick; o(w,"send the boat to the Nancy for her people"); s.run(9000,10); s.say("rescued"); print("   Nancy's",own(w,N))
    for n in ("ten","twenty","thirty"): o(w,f"send the boat to the Juno with {n} hands"); s.run(4800,10); print("   Nancy's",own(w,N),"ours",own(w,A),"lent",lent(w))
    with w.as_hull(juno): print("   Juno:",w.submit("the people").text[-160:])
    print("   ours:",w.submit("the people").text[-260:]); log(w,t0)
if part=="third":
    w,v,j=beside("a frigate","Juno"); w.world_order(COMPANY.format("Juno")); s=Watch(w); A=list(crew(w.players).sailors); J=list(crew(j).sailors)
    for n,m in (("twenty","twenty"),):
        o(w,f"send the boat to the Juno for {n} hands"); s.run(4800,10); print("   Juno's",own(w,J),"ours",own(w,A)); o(w,f"send the boat to the Juno with {m} hands"); s.run(4800,10); print("   Juno's",own(w,J),"ours",own(w,A),lent(w))
        o(w,"send the boat to the Juno for our hands"); s.run(4800,10); print("   Juno's",own(w,J),"ours",own(w,A),lent(w)); o(w,"send the boat to the Juno with her hands"); s.run(4800,10); print("   at the end Juno's",own(w,J),"ours",own(w,A),lent(w)); print("   ",w.submit("the people").text[-100:])
if part=="order":
    w,v,j=beside("a frigate","Juno"); w.world_order(COMPANY.format("Juno")); s=Watch(w); A=list(crew(w.players).sailors); J=list(crew(j).sailors); t0=w.clock.tick
    for t in ("send the boat to the Juno for twenty hands","send the boat to the Juno with twenty hands","send the boat to the Juno with her hands","send the boat to the Juno for our hands"):
        o(w,t); s.run(4800,10); s.say("then"); print("      by birth: Juno's",own(w,J),"ours",own(w,A)); print("      our list:",[x for x in w.submit("the people").text.split(". ") if "hands of" in x])
        with w.as_hull(j): print("      her list:",[x for x in w.submit("the people").text.split(". ") if "hands of" in x])
    o(w,"send the boat to the Juno with her hands"); log(w,t0)
