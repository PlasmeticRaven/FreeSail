exec(open(__import__('os').environ['S']+'/qy/q.py').read())
from freesail.core import replay as P; from freesail.api.session import ship_factory
F=Path(os.environ['S'])/'qy'
if M=='mk':
    w=at_anchor_in(CARRICK_ROAD); w.run(60); print(w.submit('send the jolly boat ashore').text[:90]); w.run(900); P.save_to_file(w,F/'t3.json'); P.checkpoint_path(F/'t3.json').unlink(); print('away',w.dealings.boat.away); P.checkpoint_path(F/'t1.json').unlink(missing_ok=True)
else:
    for n in('t1','t3'):
        g,r=P.load_report(F/f'{n}.json',ship_factory); c=g.people.captain; print('##',n,r.how,'him',c.where,c.hull,'boat away',g.dealings.boat.away,g.dealings.boat.boat_name); print({k:str(v)[:400] for k,v in vars(r).items() if v not in (None,'',[],(),False)})
        log(g,0,'order.rej|person.ash|boat.away|order.acc|boat.hoist',n=150)
