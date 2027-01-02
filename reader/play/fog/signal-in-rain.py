"""The rain comes over the Sparrow, a consort two miles ahead, before it comes over us. A signal made to her while she is in it and we are not; and one from her. signal-in-rain.py K [save]"""
import sys,json; K=sys.argv[1]; SAVE='save' in sys.argv; exec(open(K+'/where.py').read()); from freesail.core import replay; from freesail.api.session import ship_factory
d=dict(systems=[dict(name='the low',kind='low',radius_km=500,fronts=dict(warm_deg=120,cold_deg=250),track=[dict(at='1805-06-10T00:00',x_km=0,y_km=100,hpa=1003),dict(at='1805-06-18T00:00',x_km=0,y_km=100,hpa=1003)])],climatology=False,background=dict(hpa=1015,gradient_hpa_per_100km=0.6,high_toward_deg=180))
w=game(K+'/../sight/busy-sea.yaml',weather=d,start='1805-06-12T11:10',squadrons=[]); w.submit('heave to'); w.run(600); s=next(v for v in w.vessels.vessels if v.id=='sparrow')
from freesail.world import knowledge; e=w.world_order('squadron: "the watch" of Britain under the ship with the Sparrow, keep the offing',source=knowledge.OWNER_SOURCE); print(e.data.get('result'),e.text[:150])
def say(o): e=w.submit(o); print(f'  [{w.clock.tick}] > {o} -> {e.kind} | {e.text[:230]}')
def news(t): [print('     ',h.id,e.tick,e.kind,e.text[:210]) for h in w.hulls.values() for e in h.log if e.tick>=t and e.kind.startswith(('signal','squadron','lookout.sail_lost'))]
from freesail.world.geo import bearing_and_distance as bd
for when in (1260,1980,2280,3000):
    w.run(max(0,when-w.clock.tick)); t=w.clock.tick; print('==',when,'rain over',[h.id for h in w.hulls.values() if h.conditions and h.conditions.weather=='rain'],'the Sparrow',round(bd(w.position,s.position)[1]/1852,2),'miles; in our list',any(x.feature.modern=='sparrow' for x in w.lookout.sightings))
    say('make the signal to close'); say('the strangers') if when==1980 else None
    if when==1980 and SAVE:
        f='/tmp/claude-0/s/844017601523/scratchpad/w5/sr-'+os.path.basename(os.getcwd())+'.json' if 'os' in globals() else '/tmp/claude-0/s/844017601523/scratchpad/w5/sr.json'; replay.save_and_say(w,f); y=replay.trial_copy(w,raising=True); y.run(900); g=lambda w:[(e.tick,e.text) for h in w.hulls.values() for e in h.log]
        for r in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
            x=replay.load_report(f,ship_factory)[0] if r=='checkpoint' else replay.replay(json.load(open(f)),ship_factory,road=r); x.run(900); print('   SAVED with the signal flying, by',r,'the same',g(x)==g(y))
    w.run(290); news(t); say('the signals')
print('ended well')
