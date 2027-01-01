from lib import *
m=sys.argv[1]
if m=='ebb':   # she takes the ground on the ebb, drifting or standing on at a knot or two, and the tow is asked at once, and ten minutes after
    for s,a,b,h in (('frigate-36',50.1585,-5.0285,5),('frigate-36',50.1559,-5.0495,6),('cutter',50.1604,-5.0286,7),('cutter',50.1503,-5.0443,7),('frigate-36',50.1527,-5.046,6),('cutter',50.1645,-5.0253,7)):
        for wait in (0,600):
            w=mk(s,(a,b),h,1.0,90); 
            for _ in range(300):
                if w.ground.aground: break
                w.run(30)
            if not w.ground.aground: print(s,a,b,h,'never aground'); break
            t=w.clock.tick; w.run(wait) if wait else None; g=grip(w); e=w.submit('tow her with the boat'); r=run(w,90); print(s,a,b,'struck at',t//60,'m',"ebb" if not w.tide_state.rising else "flood",'asked after',wait//60,'grip',g,'-> off',r[0],'again',r[1],'|',e.text[-230:])
if m=='kedge':
    for s,a,b,h,k,f in (('frigate-36',50.152,-5.045,14,1.5,90),('cutter',50.1628,-5.0267,12,2,90),('frigate-36',50.1507,-5.0469,13,0,90),('frigate-36',50.152,-5.045,13,8,90)):
        for o in ((),('tow her with the boat',),('lay out the kedge to the E',),('lay out the kedge to the E','tow her with the jolly boat' if s!='cutter' else 'tow her with the boat'),('tow her with the boat','lay out the kedge to the E')):
            w=mk(s,(a,b),h,k,f); w.run(5); print('##',s,a,b,h,k,o,'aground',w.ground.aground)
            for x in o: e=w.submit(x); print('   >',x,'->',e.kind,e.text[-200:]); w.run(900 if 'kedge' in x else 30)
            if any('kedge' in x for x in o): e=w.submit('heave taut on the kedge'); print('   > heave',e.kind,e.text[:120])
            t=run(w,180); print('   off after',t, [x.text[:110] for x in w.log if x.kind=='ship.afloat'][:2])
if m=='save':
    from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
    for s,a,b,h,k,f,at in (('frigate-36',50.152,-5.045,14,1.5,90,600),('cutter',50.15216587742906,-5.0527227561749495,14,0,90,3900)):
        w=mk(s,(a,b),h,k,f); w.run(5); w.submit('tow her with the boat'); w.run(at); p=Path(os.environ['S'])/'of/s.json'; R.save_to_file(w,p); st=lambda g,x: print('  ',x,g.clock.tick,g.ground.aground,g.ground.drawn,g.log.digest()[:12],[e.tick for e in g.log if e.kind=='ship.afloat'][:3]); st(w,'saved'); w.run(3000); st(w,'on')
        for how in('checkpoint','replay','until'):
            if how=='replay': R.checkpoint_path(p).unlink()
            g,r=R.load_report(p,ship_factory,**({'until_tick':300} if how=='until' else {})); print('##',how,r.how,' / '.join(r.words)[:120]); g.run(3000) if how!='until' else None; st(g,how)
if m=='wind':
    for k in (0,1,2,3,4,6,10):
        w=mk('frigate-36',(50.152,-5.045),14,k,90); w.run(5); print(k,w.submit('tow her with the boat').text[-175:]); w=mk('frigate-36',(50.152,-5.045),14,k,270); w.run(5); e=w.submit('tow her with the boat'); print('   from W',e.text[-120:], run(w,60)[0])
    w=mk('frigate-36',(50.152,-5.045),14,2,90); w.run(5); w.submit('set plain sail'); w.run(900); print('sails set',w.submit('tow her with the boat').text[-175:],run(w,60)[0]); w=mk('frigate-36',(50.152,-5.045),14,2,90); w.run(5); w.submit('tow her with the boat'); q(w,'tow her to the N','steer 90','the boat alongside','tow her with the boat to the W','tow her with the boat to the E','send the boat ashore','the boat'); 
