import sys; src=open('probe-547-roads.py').read().split("print('== A")[0]; exec(src)
import shutil
if sys.argv[1]=='make':
    t,g,a=start('10 samples'); sb(g,a['key'],3); drop(g,a['key']); b=_door(g,'officer',WEIGHTS); sb(g,b['key'],2); shutil.rmtree('/tmp/older',ignore_errors=True); Path('/tmp/older').mkdir(); replay.save_to_file(g.world,Path('/tmp/older/k.json')); print('made',used(g.world),director_seats(g.world)[K],adm(g.world),g.world.log.digest()[:16])
else:
    for road in ('checkpoint','replay'):
        p=Path('/tmp/older/k.json') if road=='checkpoint' else Path('/tmp/older/r.json')
        if road=='replay': shutil.copy('/tmp/older/k.json',p)
        back,rep=replay.load_report(p,ship_factory); print(road,used(back),director_seats(back)[K],adm(back),back.log.digest()[:16])
