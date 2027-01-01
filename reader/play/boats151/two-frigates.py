"""514: a boat sent by the lookout's words with two frigates in sight; the words of the line; the hails; a ship no longer there. two-frigates.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read())
w,j=scene(company=False); P='Mr Pearce'
def t(o,run=0):
    c=replay.trial_copy(w,raising=True); n=len(list(c.log)); say(c,o); c.run(5); [print('        ',e.text[:260]) for e in list(c.log)[n:] if e.kind=='boat.away']; return c
print('== one frigate'); t(f'send the boat to the frigate with {P}'); t(f'send the boat to the Juno with {P}')
W(w,'ship: a frigate "Cygnet" of Britain at 50 24.60 N 3 30.25 W, bound for Torbay, intent: bound for Torbay',False); W(w,'ship "Cygnet": order heave to for a watch',False); w.run(125); print([ (s.feature.name,round(s.bearing_deg),round(s.judged_m)) for s in w.lookout.sightings if s.seen_as=='sail'])
print('== two frigates')
L=[x for x in w.submit('the lookout').text.split(';') if 'frigate' in x]; print(L)
for o in [f'send the boat to the frigate with {P}',f'send the boat to the nearest frigate with {P}',f'send the boat to the other frigate with {P}',f'send the boat to the Juno with {P}',f'send the boat to the Cygnet with {P}','send the boat to the frigate for the boatswain',f'send {P} to the frigate']: t(o)
import re
for x in L:
    q=re.sub(r'^.*Sail ho! ','',x).strip(); q=q[0].lower()+q[1:]; t(f'send the boat to {q if q.startswith("the") else "the"+q[1:]} with {P}'); 
c=t(f'send the boat to the Juno with {P}'); c.run(100)
for o in ('hail the boat: come back','hail the launch','call the boat back','where is Mr Pearce'): say(c,o)
say(w,'hail the boat'); say(w,'recall the boat'); say(w,'call the boat back')
print('== the Juno gone from the sea'); j.vessel.put_out(); w.run(70)
for o in (f'send the boat to the Juno with {P}','send the boat to the Juno for Mr Gregory'): t(o)
