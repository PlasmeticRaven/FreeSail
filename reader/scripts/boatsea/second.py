import sys; M0=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/sunk.py').read())
M=M0
from tests.test_ship_changed import fly_taken_up
def s2(w,me): print('     he: hull',me.hull,'where',me.where,'aboard',me.aboard,'| followed',w.own.id if w.own else None,'| player hull',w.players.id if w.players else None,'| boats',[x for x in w.hulls if 'boat' in x or 'launch' in x or ':' in x])
w,fly,me,e=fly_taken_up(); print(e.text[:160]); own=w.own; w.run(1200); s2(w,me)
if M=='aboard':   # his second ship sinks with him aboard: then her boat
    sink(own); t=w.clock.tick; w.run(120); print('## sunk with him aboard'); s2(w,me); q(w,'where am I','the ship','go to the boat'); w.run(60); s2(w,me); q(w,'come aboard','come alongside','return aboard','pull for the ship','the boat alongside'); w.run(1500); s2(w,me); q(w,'come alongside the Amazon'); w.run(1500); s2(w,me); q(w,'where am I','come aboard','pull for the quay'); w.run(1500); s2(w,me); show(own,t,pat); print(' all logs:'); [show(x,t,('gone down','hoist','aboard')) for x in list(w.hulls.values()) if x is not own]
if M=='boat':   # he is in her boat as she sinks
    q(w,'go to the boat'); w.run(60); s2(w,me); sink(own); t=w.clock.tick; w.run(120); q(w,'come aboard','come alongside','where am I','pull for the quay'); w.run(1500); s2(w,me); [show(x,t,('gone down','hoist','aboard','launch')) for x in list(w.hulls.values())]
if M=='ashore':
    q(w,'let go the anchor'); w.run(600); q(w,'go ashore'); w.run(2400); s2(w,me); sink(own); t=w.clock.tick; w.run(3600); q(w,'come aboard','return aboard','where am I'); w.run(1800); s2(w,me); [show(x,t,pat) for x in list(w.hulls.values())]
