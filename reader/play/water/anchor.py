"""At anchor with a stated current running: who drags off over the ground? The Amazon herself, a crewed consort at anchor, a far ship at anchor. anchor.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read()); from freesail.world import knowledge
KN=float(sys.argv[2]) if len(sys.argv)>2 else 2.0
S=[dict(id='nancy',description='merchant brig',name='Nancy',nation='britain',position='50 08.9 N 5 01.8 W',lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='lie at an anchor and wait'),
   dict(id='medusa',description='frigate',name='Medusa',nation='britain',position='50 09.3 N 5 02.4 W',lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='lie at an anchor and wait')]
for cap in ((3,0) if KN==2.0 else (3,)):
    w=sea((KN,90.0),S,pos='50 09.1 N 5 02.2 W',cap=cap,orders=('let go the best bower',)); w.run(300); V=w.sea_vessels.vessels
    a={'the Amazon':w.first_hull.position,**{v.name:v.position for v in V if v.name in('Nancy','Medusa')}}; w.run(3600); b={'the Amazon':w.first_hull.position,**{v.name:v.position for v in V if v.name in('Nancy','Medusa')}}
    for k in a: v=w.sea_vessels.find(k); e=a[k].offset_to(b[k]); print(f'cap {cap}: {k} ({"crewed" if v is not None and v.crew is not None else "far" if v else "the first hull"}) moved over the ground in an hour {e[0]/1852:.2f} E {e[1]/1852:.2f} N miles', '| anchored' if v is None or True else '')
    print('   the Amazon says',w.submit('the anchor').text[:160],'|',[(e.tick,e.text[:110]) for e in w.log if e.severity.name=='URGENT' or 'ground' in e.text.lower()][:4])
    for v in V:
        if v.crew is not None: print('   ',v.name,[(e.tick,e.kind,e.text[:110]) for e in v.crew.log if e.kind.startswith(('ship.','ground','anchor','lookout.land'))][:6])
