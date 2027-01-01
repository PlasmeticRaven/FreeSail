"""S-B by orders: lent, called home, taken off, sent home, whose word; what each deck is told. sb.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read())
def part(name): print('\n=====',name)
part('1. lent and called home, and the count'); w,j=scene(); count(w,j,'start'); t=w.clock.tick
say(w,'send the boat to the Juno with fifteen hands'); home(w); count(w,j,'lent'); say(w,'the people'); say(w,'the people',j); say(w,'send the boat to the Juno for five of our hands'); home(w); count(w,j,'five home'); say(w,'send the boat to the Juno for our hands'); home(w); count(w,j,'all home'); told(w.players,t,('company','boat.stayed')); told(j,t,('company',))
part('2. taken off and sent home'); t=w.clock.tick; say(w,'send the boat to the Juno for twenty hands'); home(w); count(w,j,'taken'); say(w,'the people'); say(w,'send the boat to the Raven with her hands'); say(w,'send the boat to the Raven with ten hands'); home(w); r=K.station_world(w,'Raven')[1]; count(w,r,'ten lent on to the Raven'); count(w,j); say(w,'send the boat to the Juno with her hands'); home(w); count(w,j,'sent home'); told(w.players,t,('company','boat.stayed')); told(j,t,('company',)); told(r,t,('company',))
part('3. her captain lends, by her own boat'); t=w.clock.tick; say(w,'send the boat to the Amazon with ten hands',j); 
for k in range(80): w.run(30)
count(w,j,'hers to us'); print('   her boat',j.dealings.boat.away); told(w.players,t,('company','boat')); told(j,t,('company','boat'))
part('4. whose word: not in company, a neutral, an enemy')
for nat,co in (('britain',False),('united-states',False),('france',False)):
    w,j=scene(nation=nat,company=co); 
    for o in ('send the boat to the Juno for ten hands','send the boat to the Juno for her people','send the boat to the Juno for her hands','send the boat to the Juno with ten hands','transfer ten hands from the Juno to the Amazon'): say(w,o)
    home(w); count(w,j,nat)
part('5. all her people off a sound ship in company'); w,j=scene(); t=w.clock.tick; say(w,'send the boat to the Juno for her people'); home(w,40000); count(w,j,'people'); told(w.players,t,('company','boat.stayed','person')); told(j,t,('company','person')); say(w,'the people'); w.run(600); say(w,'send the boat to the Juno with her hands'); home(w,40000); count(w,j,'sent home')
