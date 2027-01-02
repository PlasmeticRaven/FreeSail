"""690. A consort (the Raven) or a stranger (the Juno, French) founders near us while we look on from our own deck. What our deck and hers say, second by second; her end; then a hash of every log but hers, for the other tree. near.py K DIR raven|juno [chase]"""
import sys,hashlib,collections; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
WHO=A[3]; w,j=scene(alone=True,company=False,nation='france' if WHO=='juno' else 'britain'); N=WHO.capitalize()
if WHO=='raven': W(w,'ship "Raven": under the orders of the ship')
say(w,'send the boat to the Juno' if WHO=='juno' else 'send the boat to the Raven with Mr Pearce'); w.run(600)
print(w.follow(N).text); h=w.hulls[WHO]
for k in range(900 if WHO=='juno' else 300): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
w.follow('Amazon')
while w.clock.tick<12000 and not h.ship.extra.get('foundered'): w.run(1)
t=h.ship.extra.get('foundered'); print('FOUNDERED',t)
if t:
    for k in range(5):
        w.run(30); print('  ',w.clock.tick,'in the world',WHO in w.hulls,'done',h.vessel.done,'speed',round(float(getattr(h.ship.dyn,'speed',0)),2),'| our strangers:',w.submit('the strangers').text[:200])
    w.run(5400)
    print('HERS SINCE:'); [print('    ',e.tick,e.kind,e.text[:170]) for e in h.log if e.tick>=t][:25]
    print('OURS OF HER:'); [print('    ',e.tick,e.severity.name,e.kind,e.text[:200]) for e in w.first_hull.log if e.tick>=t and (N in e.text or 'boat' in e.kind or 'gone down' in e.text)][:20]
print('OTHERS',[(i,len(x.log),hashlib.md5(repr([(e.tick,e.kind,e.text) for e in x.log]).encode()).hexdigest()[:10]) for i,x in w.hulls.items() if i!=WHO]); print('ended well')
