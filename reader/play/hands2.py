from hands import *
from tests.test_hands_lent_and_taken_off import beside, COMPANY
from freesail.world.water import WaterState
part=sys.argv[1]
def founder(w,j):
    print("  ** she founders, tick",w.clock.tick)
    with w.as_hull(j): j.water._founder(j.water.state, w.clock.tick)
def own(w,men): at=heads(w); return collections.Counter(at[id(x)][0].split(" ")[0] if at.get(id(x)) else "GONE" for x in men)
if part=="mix2":
    w,v,j=beside("a frigate","Juno"); w.world_order(COMPANY.format("Juno")); s=Watch(w); t0=w.clock.tick; A=list(crew(w.players).sailors); J=list(crew(j).sailors)
    o(w,"send the boat to the Juno for forty hands"); s.run(6000,10); s.say("forty of hers"); print("   hers now",own(w,J),"ours",own(w,A))
    o(w,"send the boat to the Juno with sixty hands"); s.run(9000,10); s.say("sixty lent"); print("   hers now",own(w,J),"ours",own(w,A)); exec("with w.as_hull(j): print(chr(32)*3+\"Juno:\",w.submit(\"the people\").text[-130:])") 
    o(w,"send the boat to the Juno for our hands"); s.run(9000,10); s.say("ours home"); o(w,"send the boat to the Juno with her hands"); s.run(7500,10); s.say("hers home"); print("   hers now",own(w,J),"ours",own(w,A))
if part=="sink":
    w,v,j=beside("a merchant brig","Nancy"); s=Watch(w); t0=w.clock.tick; s.say("begin"); o(w,"send the boat to the Nancy with fifteen hands"); s.run(2700); s.say("fifteen lent"); o(w,"send the boat to the Nancy for her people"); j.water.state.pumps_lost_tick=w.clock.tick
    o(w,"send the boat to the Nancy for her people"); s.run(700); s.say("first load in the boat"); founder(w,j); s.run(200); s.say("gone"); s.run(3000); s.say("after"); o(w,"the people"); print("  named",dict(named(w))); o(w,"the boat"); log(w,t0)
if part=="draw":
    w,v,j=beside("a merchant brig","Nancy"); s=Watch(w); t0=w.clock.tick; j.water.state.pumps_lost_tick=w.clock.tick; o(w,"send the boat to the Nancy for her people"); s.run(1500); s.say("one load aboard")
    o(w,"weigh anchor"); o(w,"set plain sail"); s.run(5400,10); s.say("drawn off"); o(w,"the boat"); o(w,"the people"); o(w,"where is the Nancy"); print("  named",dict(named(w))); log(w,t0)
if part=="prize":
    w=F.begin("z-prize"); w.run(900); s=Watch(w); s.say("begin"); t0=w.clock.tick
    for t,r in (("the prize",0),("the prisoners",0),("send the boat to the Deux Freres with ten hands",2700),("the prize",0),("send the boat to the Deux Freres for our hands",2700),("the prize",0),("the prisoners",0),("send the boat to the Deux Freres for her hands",2400),("the prisoners",0),("the prize",0)): o(w,t); r and s.run(r); r and s.say("after")
    print("  named",dict(named(w))); log(w,t0)
