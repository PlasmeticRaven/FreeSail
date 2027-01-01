import sys; M=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/succ.py').read())
from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
f=Path(os.environ['S'])/'bt/tr.json'
if M=='make':
    w,_=make(G2,consort=None); w.run(900); 
    while w.clock.tick<9000: w.run(60)
    w.submit('heave to'); w.run(600); print(w.submit('go to the boat').text[:80]); w.run(300); R.save_to_file(w,f); print('saved',w.clock.tick,books(w.__dict__['_own']))
else:
    g,rep=R.load_report(f,ship_factory,replay_anyway=True); print(rep.how,' / '.join(rep.words)[:600]); print(B.the_sea(g)); g.run(4*3600); o=g.__dict__['_own']; show(o,9000,('boat','launch','command','drown','lost')); print(books(o),g.people.captain.name); g.run(600); q(g,'where am I','the captain')
