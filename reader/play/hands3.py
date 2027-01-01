from hands import *
from tests.test_hands_lent_and_taken_off import beside, COMPANY
w,v,j=beside("a merchant brig","Fly","France"); s=Watch(w); s.say("begin"); t0=w.clock.tick
o(w,"send the boat to the Fly for her people"); o(w,"send the boat to the Fly with ten hands"); o(w,"send the boat to the Fly for five hands")
o(w,'ship "Fly": a prize of the Amazon',True); s.run(1200); s.say("taken"); w.submit
def both(t):
    print("  --",t); o(w,"the prize"); o(w,"the prisoners"); print("     hers:",F.re.sub(r"\s+"," ",j.people.__class__.__name__)); 
    with w.as_hull(j): print("     her people:",w.submit("the people").text[:700]); print("     her prisoners:",w.submit("the prisoners").text[:200])
    print("     named",dict(named(w)))
both("taken"); o(w,"send the boat to the Fly with ten hands"); s.run(2400); s.say("ten lent"); both("ten lent")
o(w,"send the boat to the Fly for our hands"); s.run(2400); s.say("ours home"); both("ours home")
o(w,"send the boat to the Fly for her hands"); s.run(4200); s.say("her hands"); both("her hands"); o(w,"the people")
o(w,"send the boat to the Fly for her people"); s.run(4200); s.say("her people"); both("her people"); o(w,"the people"); log(w,t0)
