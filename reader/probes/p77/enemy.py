"""V77: the readings of the enemy engaged, when she is hid by the land, a fog and the night, and strikes there; and `take possession` of her by name. From a tree's root."""
import sys; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p75/served.py").read().split("w,v=scene(); g=Log")[0])
from freesail.world.geo import destination
def tell(w,tag):
    print('  ',tag,'| rule',has(w,v),'| lookout',bool(seen(w).get('renard')),'| page enemy',{k:w.readings['enemy'].get(k) for k in ('words','struck','range_m','relative')})
    print('      asked: the enemy |',w.submit('the enemy').text[:150],'| take possession |',w.submit('take possession of the Renard').text[48:170])
def at(w,d): p=destination(w.position,150.0,d*1852); return (p.lat_deg,p.lon_deg)
for how in ('land','fog','night'):
    w,v=scene(); g=Log(w); w.submit('beat to quarters'); w.run(600)
    hold(w,v,at(w,1.2),2); print('==',how,'|',w.submit('engage the brig on both sides').text[:110]); tell(w,'in sight')
    if how=='land': place=(49.97,-5.17)
    else:
        place=at(w,2.0)
        if how=='fog': w.game_scenario.sky={"weather":"fog","visibility":"a cable"}
        else:
            while w.daylight!='night': hold(w,v,place,30)
    hold(w,v,place,3); g.new(); tell(w,'hidden'); v.struck=True; hold(w,v,place,3); tell(w,'struck there'); print('   log',[x for x in g.new(kinds=('action','lookout.s'))][-3:],flush=True)
