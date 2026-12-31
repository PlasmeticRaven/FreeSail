src=open('probe-547-roads.py').read().split("print('== A")[0]; exec(src)
import shutil,sys
for bud,secs in (('10 samples',600),('2 hours',900)):
    t,g,a=start(bud); sb(g,a['key'],3,secs); drop(g,a['key']); b=_door(g,'officer',WEIGHTS); sb(g,b['key'],2,secs); p=t/'k.json'; replay.save_to_file(g.world,p)
    want=(director_seats(g.world)[K],adm(g.world),used(g.world),g.world.log.digest()); print(bud,want[2],want[3][:16],'inputs',len(g.world.inputs))
    import json; data=json.loads(json.dumps(g.world.save()))
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        c=replay.replay(data,ship_factory,road=road); got=(director_seats(c)[K],adm(c),used(c),c.log.digest()); print('  ',road,'same' if got==want else ('DIFF',got))
    c,_=replay.load_report(p,ship_factory); print('   checkpoint','same' if (director_seats(c)[K],adm(c),used(c),c.log.digest())==want else 'DIFF')
    g2=Game(t,world=c); g2.world.consent_records_dir=g.records; x=_door(g2,'officer',WEIGHTS); print('   back again',used(g2.world),adm(g2.world)); out(g2,x['key'],'end'); 
