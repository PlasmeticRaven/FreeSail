"""After the recall: can a taking boat be stopped at all; whose are her hands once their going home is recalled, or the Juno is gone when the boat comes; hands of hers lent on. recall-after.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read())
print('== recalled, and recalled again'); w,j=scene(); w0=replay.trial_copy(w,raising=True); say(w,'send the boat to the Juno for twenty hands')
for k in range(4): w.run(150); say(w,'recall the boat'); w.run(330); count(w,j)
say(w,'heave in the boat'); say(w,'hoist in the boat')
print('== her hands, their going home recalled'); w=w0; j=w.hulls[j.id]; w1=replay.trial_copy(w,raising=True); say(w,'send the boat to the Juno for twelve hands'); home(w); count(w,j,'taken'); say(w,'send the boat to the Juno with her hands'); w.run(120); say(w,'recall the boat'); home(w); count(w,j,'recalled'); say(w,'send the boat to the Juno with her hands'); 
print('   our list says of them:',[x for x in w.submit('the people').text.split('.') if 'hands' in x]); say(w,'send the boat to the Juno for our hands')
print('== the second load of two standing down as the boat is recalled on the second trip'); w=w1; j=w.hulls[j.id]; w2=replay.trial_copy(w,raising=True); say(w,'send the boat to the Juno for twenty hands'); home(w); say(w,'send the boat to the Juno with her hands'); w.run(1300); count(w,j,'second trip'); say(w,'recall the boat'); home(w); count(w,j,'recalled')
print('== a loan recalled on the second trip'); w=w2; j=w.hulls[j.id]; w3=replay.trial_copy(w,raising=True); say(w,'send the boat to the Juno with fifteen hands'); w.run(1300); count(w,j,'second trip'); say(w,'recall the boat'); home(w); count(w,j,'recalled'); say(w,'send the boat to the Juno for our hands'); home(w); count(w,j,'called home')
print('== boat lost with a load: lent, taken, going home'); 
for name,first,o,wait in (('lent',None,'send the boat to the Juno with fifteen hands',200),('taken','','send the boat to the Juno for twenty hands',700),('ours coming home','send the boat to the Juno with ten hands','send the boat to the Juno for our hands',700)):
    c=replay.trial_copy(w3,raising=True); jj=c.hulls[j.id]
    if first: say(c,first); home(c)
    t=c.clock.tick; say(c,o); c.run(wait); count(c,jj,name); W(c,'aboard: the boat swamped'); c.run(120); count(c,jj,'after'); told(c.players,t); told(jj,t); print('   mustered:',[x for x in c.submit('the people').text.split('.') if 'hands' in x])
