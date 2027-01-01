"""Her boat is swamped; she is then sent to another ship, to the shore, for water. Fault 15's road. lost-boat.py K DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
w,j=scene(); say(w,'the boat'); W(w,'aboard: the boat swamped')
for o in ('the boat','send the boat to the Juno','send the boat to the Juno with Mr Pearce','send the boat to the Juno with ten men','send Mr Pearce to the Juno','send the boat ashore','go to the boat','take me to the Juno','go aboard the Juno'): say(w,o)
w.run(1200); say(w,'the boat'); print('  ',at(w)); census(w,'after'); save(w,'lost-boat'); print('ended well')
