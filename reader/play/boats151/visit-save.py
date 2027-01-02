"""He is aboard another ship as a visitor and his own founders: a save at each step, by three roads, and the first lines in which each road parts from the game. visit-save.py K DIR [cabin] [ashore]"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
w,j=scene(alone=True,company=False)
def ck(tag,more=60):
    f=O/'v.json'; replay.save_and_say(w,f); g=replay.trial_copy(w,raising=True); g.run(more); print('==',tag,w.clock.tick,at(w),flush=True)
    for road in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try: c=replay.load_report(f,ship_factory)[0] if road=='checkpoint' else replay.replay(json.load(open(f)),ship_factory,road=road)
        except Exception as z: print('   ',road,'REFUSED',type(z).__name__,str(z)[:300]); continue
        s=at(c)==at(w); c.run(more); L=lambda x:{h.id:[(e.tick,e.kind,e.text) for e in h.log] for h in x.hulls.values()}; a,b=L(g),L(c); print('   ',road,'same at the save',s,'logs',a==b)
        if not s: print('       THERE:',at(c))
        for k in sorted(set(a)|set(b)):
            p,q=a.get(k,[]),b.get(k,[])
            if p!=q:
                i=next((i for i,(x,y) in enumerate(zip(p,q)) if x!=y),min(len(p),len(q))); print('      ',k,'first parts at',i,'of',len(p),len(q),'| game:',str(p[i:i+2])[:330],'| road:',str(q[i:i+2])[:330])
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
if 'ashore' in A: say(w,'go ashore'); w.run(120); print(w.follow('Juno').text); w.run(60); ck('ashore, looking at the Juno'); print(w.follow('Raven').text)
else: say(w,'go to the launch'); say(w,'come alongside the Juno')
w.run(500)
while not w.first_hull.ship.extra.get('foundered'): w.run(60)
ck('foundered'); w.run(120); ck('gone')
if 'cabin' in A: say(w,'go to the cabin'); w.run(5); ck('in the cabin')
say(w,'come aboard'); w.run(600); ck('ten minutes on'); print('ended well')
