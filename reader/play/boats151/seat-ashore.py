"""An officer's seat aboard, he ashore, she founders: a save a minute on by the checkpoint: which lines part. seat-ashore.py K DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/first-lost.py').read().split("census(w,'start')")[0].replace("A=sys.argv[:]","A=[sys.argv[0],sys.argv[1],sys.argv[2],'ashore']"); exec(src)
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
say(w,'go ashore'); f_=O/'s.json'
while not w.first_hull.ship.extra.get('foundered'): w.run(60)
for lab in ('foundered','a minute on','after the follows'):
    replay.save_and_say(w,f_); print('==',lab,w.clock.tick,at(w),'officer released',h.agent.released); g=replay.trial_copy(w,raising=True); c=replay.load_report(f_,ship_factory)[0]; L=lambda x:{i.id:[(e.tick,e.kind,e.text) for e in i.log] for i in x.hulls.values()}
    for tag,m in(('at the load',0),('ten minutes',600)):
        g.run(m); c.run(m); a,b=L(g),L(c)
        for k in a:
            p,q=a[k],b.get(k,[])
            if p!=q: print('  ',tag,k,len(p),len(q),'| game only:',[x for x in p if x not in q][:5],'| load only:',[x for x in q if x not in p][:5])
    w.run(60); 
    if lab=='a minute on': [print(w.follow(x).text) for x in('the ship','Juno','Raven')]
print('ended well')
