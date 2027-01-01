import sys; M=sys.argv[1]; sys.argv=['x','none']
exec(open(sys.path[0]+'/edge5.py').read())
from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
f=Path(os.environ['S'])/'gl/s5.json'
if M=='make':
    w=make=setup([('enemy','frigate','france',33,.5),('friend','frigate','britain',35,.5)]); g(w,'engage the French frigate to starboard'); print([i['words'].split(':')[0] for i in w.readings['strangers']['items']]); R.save_to_file(w,f); print('saved',w.clock.tick)
else:
    for how in('checkpoint',):
        w,rep=R.load_report(f,ship_factory,replay_anyway=True); print('##',rep.how,'|',' / '.join(rep.words)[:300])
        for o in('engage the frigate to starboard','lay her aboard: the frigate','lay her aboard','lay her aboard: the British frigate'): g(w,o,False,200)
        w.run(200); g(w,'lay her aboard: the frigate',False,200)
