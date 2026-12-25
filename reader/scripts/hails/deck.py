from lib import *
w=load(make()); h=seat(w,officer,(lambda l:(lambda a,b:l.pop() if l else Reply()))([sb('eight bells')])); w.submit('you have the deck'); w.run(2); print('has deck',h.agent.has_deck); s=h.stand_by('a hail'); print(s); at=w.clock.tick
while clock(w)<'12:01:00': w.run(60)
print([(t['stamp'],t.get('reason')) for t in woke(h,at)][-2:])
