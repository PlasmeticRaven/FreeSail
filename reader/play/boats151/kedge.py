"""Every ship file with boats: `lay out the kedge to the north`, in the boat's own words: taken, by which boat, or refused. kedge.py K"""
import sys,glob; K_=sys.argv[1]; exec(open(K_+'/scene.py').read()); import yaml,tempfile,os
S=open(K_+'/road.yaml').read().split('\nships:')[0]
for f in sorted(glob.glob('data/ships/*.yaml')):
    try: d=yaml.safe_load(open(f))
    except Exception: continue
    if not isinstance(d,dict): continue
    s=S.replace('data/ships/frigate-36.yaml',f)+'\norders:\n  - let go the best bower\n'
    t=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); t.write(s); t.close()
    try:
        sf=load_scenario(t.name); w=make_scenario_world(sf); begin(w,sf)
    except Exception as e: print(f'{os.path.basename(f):34} not begun: {str(e)[:60]}'); os.unlink(t.name); continue
    os.unlink(t.name); w.run(60); bs=getattr(w.ship.spec,'boats',None) or []
    if not bs: continue
    a=w.submit('lay out the kedge to the north'); out=[]
    for k in range(40):
        w.run(60); b=w.players.dealings.boat
        if b.away: out=[b.phase,b.boat_name]; break
    last=[e.text[:170] for e in w.log if 'kedge' in e.text and e.tick>=60 and not e.text.startswith('Order:')][:2]
    print(f'{os.path.basename(f):34} boats {[(x.name,x.tons) for x in bs]} | {a.kind} | away {out} | {last if not out or a.kind=="order.rejected" else ""} {a.text[:200] if a.kind=="order.rejected" else ""}',flush=True)
