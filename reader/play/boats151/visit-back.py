"""His own ship's boat carries him to the Juno (out), or brings him home from her (home), when his ship founders. Where does the boat put him. visit-back.py K DIR out|home look|stay [save]"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
w,j=scene(alone=True,company=False); f=w.first_hull
def st(tag): b=f.dealings.boat; print('  ',tag,w.clock.tick,at(w),'| gone',f.__dict__.get('gone_from_the_sea'),'| her boat away',b.away,b.phase,flush=True)
def seams(n): [w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE) for k in range(n)]
if 'out' in A: seams(900); w.run(1500-w.clock.tick)
say(w,'send the boat to the Juno with Captain Bowen')
if 'home' in A:
    while str(bowen(w).hull)!='juno': w.run(30)
    while f.dealings.boat.away: w.run(30)
    st('aboard the Juno'); print(w.follow('Amazon').text); seams(1350); w.follow('Juno'); say(w,'come aboard')
    while bowen(w).where!='boat' and not f.ship.extra.get('foundered'): w.run(5)
st('in her boat')
if 'look' in A: print(w.follow('Raven').text)
while not f.ship.extra.get('foundered') and w.clock.tick<9000: w.run(5)
st('foundered'); w.run(5)
if 'save' in A: save(w,'vb',3000)
for k in (1,2,5,15,40): w.run(60*k); st('on')
for o in ('where am I','come aboard'): say(w,o)
for h in w.hulls.values():
    for e in h.log:
        if 'gone down' in e.text or 'Amazon' in e.text and e.tick>1500: print('   TOLD IN',h.id,e.tick,e.severity.name,e.kind,'|',e.text[:200])
news(w,int(f.ship.extra['foundered'])-60,12); print('ended well')
