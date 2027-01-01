"""Recalled on each errand: every kind of boat that is away, called back while pulling. recall.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read()); new=hasattr(__import__('freesail.world.dealings',fromlist=['x']).Dealings,'lend_hands') if hasattr(__import__('freesail.world.dealings',fromlist=['x']),'Dealings') else False
w0,j0=scene()
def case(name,first,orders,wait=150,after=3000):
    c=replay.trial_copy(w0,raising=True); j=c.hulls[j0.id]; print('==',name); 
    for o in first: say(c,o); home(c)
    t=c.clock.tick; count(c,j,'before')
    for o in orders: say(c,o)
    c.run(wait); count(c,j,'pulling'); say(c,'recall the boat'); say(c,'recall the boat'); home(c); count(c,j,'home'); c.run(after); count(c,j,f'{after//60} min on')
    told(c.players,t); told(j,t); say(c,'the people') if first else None; return c,j
case('a visitor carried',[],['send the boat to the Juno with Mr Pearce'])
case('a man fetched',['send the boat to the Juno with Mr Pearce'],['send the boat to the Juno for Mr Pearce'])
case('ashore',[],['send the boat ashore with Mr Ward'])
case('ashore, for nobody',[],['send the boat ashore'])
case('kedge',[],['lay out the kedge to the north'])
case('hands lent',[],['send the boat to the Juno with fifteen hands'])
case('hands taken off',[],['send the boat to the Juno for twenty hands'])
case('her people',[],['send the boat to the Juno for her people'])
case('our hands called home',['send the boat to the Juno with fifteen hands'],['send the boat to the Juno for our hands'])
case('her hands sent home',['send the boat to the Juno for twenty hands'],['send the boat to the Juno with her hands'])
