"""The Juno goes down (the game's own function, called) while hands are between her and us: who is where, whose books, what each deck is told, and a save after. sinks.py K DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("if __name__")[0]; exec(src)
from freesail.world.water import WaterState
def sink(w,h):
    with w.as_hull(h): h.water._founder(WaterState(),w.clock.tick)
def case(name,orders,wait,after=()):
    w,j=scene(); print('\n==',name)
    for o,who,k in orders: say(w,o,w.hulls['juno'] if who else None); w.run(k)
    t=w.clock.tick; census(w,'before'); sink(w,j); w.run(wait); census(w,'after'); news(w,t)
    for o in after: say(w,o)
    w.run(3000); census(w,'later'); print('   list:',[x for x in w.submit('the people').text.split('.') if 'hands' in x]); news(w,t+wait,6); return w
case('ours lent and in her',[('send the boat to the Juno with ten hands',0,2000)],300,['send the boat to the Juno for our hands'])
case('our boat on the way out with a loan',[('send the boat to the Juno with ten hands',0,200)],600)
case('our boat pulling back with hers',[('send the boat to the Juno for ten hands',0,650)],600,['send the boat to the Raven with ten hands','send the boat to the Juno with her hands','send the boat to the Raven with her hands'])
case('hers in our watches',[('send the boat to the Juno for ten hands',0,2000)],300,['send the boat to the Raven with two hands'])
case('her boat on the way to us with a loan',[('send the boat to the Amazon with ten hands',1,250)],900)
case('her boat going back with ours lent',[('send the boat to the Juno with ten hands',0,1400),('send the boat to the Juno with Mr Pearce',0,0)],1500)
case('our lieutenant in her boat, and hands of ours coming home in it',[('send the boat to the Juno with Mr Pearce',0,1400),('send the boat to the Amazon with Mr Pearce',1,200)],900)
