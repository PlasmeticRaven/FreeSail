from lib import *
# the kedge and the boat together, by typed orders
for s,a,b,h,k,f,to in (('frigate-36',50.152,-5.045,13,1.0,90,'E'),('cutter',50.1628,-5.0267,12,2,90,'S'),('cutter',50.15216587742906,-5.0527227561749495,14,0,90,'E')):
    for o in (('k',),('k','t'),('t','k'),('t',)):
        w=mk(s,(a,b),h,k,f); w.run(5); print('##',s,round(a,4),o)
        for x in o:
            if x=='k':
                e=w.submit(f'lay out the kedge to the {to}'); print('   kedge ->',e.kind,e.text[:130]); w.run(1200); e=w.submit('heave in the kedge to 20 fathoms'); print('   heave ->',e.kind,e.text[:130])
            else: e=w.submit('tow her with the boat'); print('   tow ->',e.kind,e.text[-210:]); w.run(60)
        t=w.clock.tick; r=run(w,150); L=[(x.tick//60,x.text[:110]) for x in w.log if x.kind=='ship.afloat'][:2]; print('   afloat at',L,'again',r[1],'end aground',r[2]); print('   notes',[(x.tick//60,x.text[:150]) for x in w.log if x.kind in('boat.no_farther','boat.points','ground.kedge_home')][:4])
