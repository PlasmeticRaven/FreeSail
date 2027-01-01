"""530 counted in an hour of play: who the word is of, when it is said, and again. parted.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read())
def lines(h,t=0): return [(e.tick,e.text) for e in h.log if e.kind=='person.parted' and e.tick>=t]
def d(w,j): from freesail.world.geo import bearing_and_distance as b; return b(w.players.position,j.position)[1]/1852
w,j=scene(); say(w,'send the boat to the Juno with Mr Pearce and the gunner'); home(w); w0=replay.trial_copy(w,raising=True)
print('== we sail and leave them'); 
for o in ('set the topsails','weigh anchor'): say(w,o)
w.run(900); say(w,'steer east'); say(w,'set plain sail'); t=w.clock.tick
for k in range(20): w.run(300); print('  ',w.clock.tick,f'{d(w,j):.2f} miles',len(lines(w.players)),'line(s) ours,',len(lines(j)),'hers')
print(lines(w.players))
print('== in and out of a mile, by our own helm, two hours'); w=w0; j=w.hulls[j.id]
for o in ('set the topsails','weigh anchor'): say(w,o)
w.run(900); say(w,'steer east'); out=True; log=[]
for k in range(240):
    w.run(60); m=d(w,j)
    if out and m>1.12: w.submit('steer west' if k%2 else 'wear ship'); out=False
    elif not out and m<0.9: w.submit('steer east'); out=True
    if k%10==0: log.append(round(m,2))
print('   miles every ten minutes',log); print('   lines',len(lines(w.players)),[x[0] for x in lines(w.players)])
