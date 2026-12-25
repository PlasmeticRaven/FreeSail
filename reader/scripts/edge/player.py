# the player in her: by hand put aboard a drawn ship far off, seated or not, at the voyage's end and the edge; then gone from her. And the player's own ship far off, nobody in her
from lib import *
from freesail.agents.seat import seat_player
which=sys.argv[1]; S_=lambda w,v:(f'done={v.done} over={getattr(v,"voyage_over",lambda:"-")()} {str(v.plan[:1])[:50]} at {pos(v)} {v.crew and v.crew.shape}')
for seated in(True,False):
    w=sea(); w.submit('heave to'); v=drawn(w); _,crew=K.station_world(w,v.name); v.position=w.position.advanced(0.0,900.0); w.run(61)
    him=w.stations.holder(seat_player(w,'officer',door='browser').station.name) if seated else w.people.captain
    w.world_order(f'ship "{v.name}": order heave to for a watch'); e=w.submit(f'send the boat to the {v.name} with {him.name}')
    for _ in range(120):
        w.run(30)
        if str(him.hull)==v.id and not w.dealings.boat.away: break
    print('== seated' if seated else '== no seat',T(e,80),'| aboard',him.hull==v.id,'followed',w.followed)
    if not seated: w.follow('the ship')
    K.demote(w,v); v.brain.over_head=None; a=w.first_hull
    if which=='edge': v.position=Position(49.2,w.business.bounds[2]-0.06); v.plan=[('to',Position(49.2,w.business.bounds[2]-2.0),'W')]
    else: v.position=w.ports.ports['brest'].anchorage.position; w.world_order(f'ship "{v.name}": intent bound for Brest'); v.brain.state,v.plan='in port',[('anchor','brest')]
    w.run(3600); print('   an hour on:',S_(w,v),'| he is in',him.hull,him.where,'| our own ship',a.ship.name in [h.ship.name for h in w.hulls.values()],len(w.hulls))
    M.put_aboard(w,him,a,'quarterdeck'); w.run(180); print('   he is home (by hand):',S_(w,v),D(w,v).ended,'| he',him.hull,him.where)
