from hands import *
from tests.test_hands_lent_and_taken_off import beside, COMPANY
from freesail.world.water import WaterState
part=sys.argv[1]
if part=="loan":
    w,v,j=beside("a frigate","Juno"); s=Watch(w); s.say("begin"); t0=w.clock.tick
    o(w,"send the boat to the Juno with twenty hands"); s.say("sent"); s.run(300); s.say("5 min"); o(w,"the boat"); o(w,"recall the boat"); s.run(1500); s.say("recalled"); log(w,t0); t0=w.clock.tick
    o(w,"send the boat to the Juno with twenty hands"); s.run(900); s.say("first load over"); o(w,"recall the boat"); s.run(3600); s.say("loan done"); o(w,"the people"); log(w,t0); t0=w.clock.tick
    with w.as_hull(j): print("  Juno:",w.submit("the people").text[-170:])
    o(w,"send the boat to the Juno for five of our hands"); s.run(1800); s.say("five home"); o(w,"send the boat to the Juno for our hands"); s.run(4500); s.say("all home"); log(w,t0)
if part=="mixed":
    w,v,j=beside("a frigate","Juno"); print(w.world_order(COMPANY.format("Juno")).text[:120]); s=Watch(w); s.say("begin"); t0=w.clock.tick
    o(w,"send the boat to the Juno for twelve hands"); s.run(3000); s.say("twelve of hers with us"); o(w,"send the boat to the Juno with fifteen hands"); s.run(4500); s.say("fifteen lent while we have hers")
    hers={x.id for x in crew(j).sailors}; o(w,"send the boat to the Juno for our hands"); s.run(4500); s.say("ours home"); o(w,"send the boat to the Juno with her hands"); s.run(4500); s.say("hers home"); o(w,"the people"); log(w,t0)
if part=="prize":
    w=F.begin("z-prize"); w.run(900); s=Watch(w); s.say("begin"); t0=w.clock.tick
    o(w,"the prize"); o(w,"the prisoners"); o(w,"send the boat to the Deux Freres with ten hands"); s.run(2700); s.say("ten lent to the prize"); o(w,"the prize"); o(w,"send the boat to the Deux Freres for our hands"); s.run(2700); s.say("home"); o(w,"the prize"); o(w,"the prisoners"); o(w,"send the boat to the Deux Freres for her hands"); s.run(2400); s.say("her hands"); o(w,"the prisoners"); log(w,t0)
if part=="sink":
    w,v,j=beside("a frigate","Juno"); s=Watch(w); t0=w.clock.tick; o(w,"send the boat to the Juno with fifteen hands"); s.run(2700); s.say("fifteen lent"); 
    print("  makes water:",w.world_order("aboard the Juno: a seam found working").text[:150]); j.water.state
    o(w,"send the boat to the Juno for her people")
