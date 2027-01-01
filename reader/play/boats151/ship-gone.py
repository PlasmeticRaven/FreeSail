"""S-A's second must and its should: a visitor aboard us whose own ship is gone is sent about and sent for; a dead man. ship-gone.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read())
def at(p): return f'{p.name}: hull {p.hull}, home {p.home}, {p.where}, pending {p.pending and p.pending[0]}'
for how in ('foundered','voyage ended'):
    print('==',how); w,j=scene(); m=next(p for p in j.people.all if p.role=='mate' or 'second lieutenant' in p.role); say(w,f'send the boat to the Amazon with {m.name}',j)
    for k in range(50): w.run(30)
    print('  ',at(m))
    if how=='foundered':
        from freesail.world.water import WaterState
        with w.as_hull(j): j.water._founder(WaterState(),w.clock.tick)
    else: print('  ',j.vessel.put_out())
    w.run(130); print('   her hull there',j.id in w.hulls,at(m))
    W(w,f'person: "{m.name}" goes to the cabin'); w.run(600); print('   ten minutes on',at(m)); W(w,f'person: "{m.name}" goes on deck'); w.run(120); print('  ',at(m)); say(w,f'send for {m.name}'); w.run(300); say(w,f'where is {m.name}'); W(w,f'person: "{m.name}" goes to the gunroom'); w.run(20); c=replay.trial_copy(w,raising=True); w.run(100); c.run(100); q=next(p for p in c.registry.persons() if p.name==m.name and p.home==m.home); print('   a copy on the way',at(m),'|',at(q)); told(w.players,w.clock.tick-3000,('person',))
print('== dead'); w,j=scene(); g=w.people.find('the gunner'); g.dead=True; W(w,f'person: "{g.name}" goes to the cabin'); say(w,f'send for {g.name}')
print('== two of one name'); W(w,'person: "Mr Davies" goes on deck'); W(w,'person: "Mr Davies of the Juno" goes to the cabin')
