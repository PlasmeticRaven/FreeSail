# out of her set while hove to for weather, or lying to, her station held under it (`saved_plan`): what is she when it is taken up again?
import sys,math; sys.path.insert(0,'.')
from tests.test_squadrons import convoy_world
from freesail.world.brains import resolve_state
for road in ('dissolve','detach'):
    w,sq,h=convoy_world(); w.run(180); a,b=[w.vessels.get(m) for m in sq.members[1:3]]
    for v in (a,b): v.saved_plan=list(v.plan); v.plan=[('lie_to',math.inf)]; v.state='hove to for weather'
    a.brain.state='hove to for weather'; a.brain.planned=True
    for o in (['squadron "the convoy": dissolve'] if road=='dissolve' else [f'squadron "the convoy": detach {v.name}' for v in(a,b)]): w.world_order(o,'t')
    resolve_state(b,'on passage',None); 
    if a.brain.state=='hove to for weather': a.brain._enter('on passage')
    print(road,'the station taken up again',a.plan[:1],b.plan[:1]); w.run(900)
    for v in (a,b): print('  ',v.name,'on the sea',v in w.vessels.vessels and not v.done,v.state,v.speed_kn,v.plan[-1:],flush=True)
