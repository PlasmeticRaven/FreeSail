import os,sys; exec(open(os.environ['S']+'/b2s/lib.py').read())
from freesail.world import hail; from freesail.world import signals as S
M=sys.argv[1]
if M=='liar':
    import collections; res=collections.defaultdict(set)
    nat=w0=None
    for kind in ('merchant brig','privateer schooner','brig-sloop','corvette','lugger'):
        for own,goal in (('France','bound for Brest'),('France','trading wine from Brest to Roscoff'),('France','cruise for prizes off the Lizard within 10 miles'),('Britain','bound for Falmouth'),('Britain','cruise for prizes off Ushant within 20 miles'),('Britain','trading coal from Falmouth to Plymouth'),('Spain','bound for Corunna')):
            w=sea(); e=w.world_order(f'ship: a {kind} "X" of {own} at 49 33 N 5 30 W, bound for Falmouth, intent: {goal}','t')
            if e.data.get('result')!='done': e=w.world_order(f'ship: a {kind} "X" of {own} at 49 33 N 5 30 W, {goal}','t')
            if e.data.get('result')!='done': res['not laid'].add((own,goal,e.text[:130])); continue
            v=w.vessels.find('X')
            for shown in ('britain','france','spain','united-states','denmark'):
                if shown==own.lower(): continue
                c=S.vessel_locker(v).colours; c.nation,c.state=shown,'false'
                try: c.adjective={'britain':'British','france':'French','spain':'Spanish','united-states':'American','denmark':'Danish'}[shown]
                except Exception: pass
                a=' / '.join(hail.answer_by_table(w,v,x) for x in ('what ship is that?','where are you bound?','where are you from?'))
                names=[p for p in w.ports.ports.values() if p.name in a and w.nations.at_war(str(p.nation),shown)]
                res['ENEMY PORT NAMED' if names else 'clean'].add((kind,own,goal,'as '+shown,','.join(p.name for p in names),a[:260]))
    for k,v in res.items():
        print(k,len(v)); [print('    ',x) for x in sorted(map(str,v))[:90]]
if M=='dutch':
    for d in ((1806,6,4),(1806,6,5),(1807,8,1)):
        for k in ('corvette','frigate','merchant brig'):
            w=sea(when=datetime(*d,10,0)); e=w.world_order(f'ship: a {k} "X" of the Batavian Republic at 49 30.3 N 5 29.8 W, bound for Falmouth','t'); v=w.vessels.find('X'); print(d,k,'|',' / '.join(hail.answer_by_table(w,v,x) for x in ('what ship is that?','where are you bound?','heave to')),'|',e.text[:110])
if M=='say':
    for ship in (FR,'data/ships/merchant-brig.yaml'):
        w=sea(ship); w.submit('heave to'); wo(w,'ship: a brig-sloop "Harpy" of Britain at 49 30.1 N 5 29.9 W, bound for Falmouth','ship: a lugger "Fly" of Britain at 49 30.0 N 5 30.2 W, bound for Falmouth'); w.run(90); print('##',ship,[x['words'][:80] for x in w.readings['strangers']['items']])
        for o in ('say to the master of the brig: where bound?','say to the captain of the Harpy: where bound?','say to the master of the brig, where bound?','say to the master of the lugger: what ship is that?','say to the captain of the sloop: where bound?','say to the master of the schooner: where bound?','say to the master of the frigate: well done','say to the master of this brig: well done','say to the master of our ship: well done','say to the master: where bound is the brig?','tell the master of the brig to heave to','say to the captain of the top: well done','say to the captain of the foretop: well done','say to the captain of No. 3 gun: well done','say to the master of the brig and the purser: where bound?','say to the mate of the brig: where bound?','say to the captain of the marines: well done','ask the master of the brig where bound','say to the Captain of the Brig: where bound?'): q(w,o,n=190)
