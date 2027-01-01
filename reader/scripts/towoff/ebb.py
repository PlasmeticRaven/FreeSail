from lib import *
# refusals in words: on the ebb, is there water within a cable she could float in now? and my two level places
for a,b in ((50.361413,-4.167123),(50.363821,-4.131371)):
    w=mk('cutter',(a,b),3,0,90); w.run(5); e=w.submit('tow her with the boat'); print(a,b,e.kind,e.text[-170:]); t=run(w,200); w=mk('cutter',(a,b),3,0,90); w.run(5); print('   towed',t[:3],'alone',run(w,200)[:3])
R=random.Random(7); n=0; c=None
while n<int(sys.argv[1]):
    s=R.choice(('cutter','frigate-36')); box=R.choice(((50.135,50.165,-5.065,-5.015),(50.325,50.365,-4.19,-4.10))); p=(R.uniform(*box[:2]),R.uniform(*box[2:])); h=R.choice((6,7,8,9,10,18,19,20))
    w=mk(s,p,h,R.choice((0,3)),90); w.run(5)
    if not w.ground.aground or w.tide_state.rising: continue
    u=w.ground._by_the_chart(w.position)
    if u is None: continue
    d0=w.ship.hull.spec.draught_m
    if d0-(u+w.tide_height_m)>.9: continue
    n+=1; e=w.submit('tow her with the boat'); best=None
    for r in (10,20,40,70,100,140,185):
        for br in range(32):
            x=w.ground._by_the_chart(w.position.advanced(r*math.sin(br*math.pi/16),r*math.cos(br*math.pi/16)))
            if x is not None and x+w.tide_height_m>=d0+.02 and best is None: best=(r,br*11.25,round(x+w.tide_height_m-d0,2))
    print('EBB',s,round(p[0],5),round(p[1],5),h,'short by %.2f'%(d0-u-w.tide_height_m),e.kind,'| floats now at',best,'|',e.text[-230:][:230]); sys.stdout.flush()
