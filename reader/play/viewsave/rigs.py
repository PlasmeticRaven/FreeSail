"""The saves' part of the frigate's view trial: games saved by one tree and opened by another, by three roads, played on and saved and opened again. What each ship is given is listed beside her spars. rigs.py K make|open DIR"""
import sys,os,tempfile,json,pathlib,hashlib; A=sys.argv[:]; K_=A[1]; exec(open(K_+'/scene.py').read()); O=pathlib.Path(A[3]); O.mkdir(parents=True,exist_ok=True)
from freesail.api import queries
def sea(ship):
    t=open(K_+'/road.yaml').read().replace('NATION','britain').replace('data/ships/frigate-36.yaml',f'data/ships/{ship}.yaml'); t=''.join(l for l in t.splitlines(True) if 'under the orders of the ship' not in l and not l.startswith('world_orders:')).replace('  - let go the best bower','  - set plain sail')
    f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); f.write(t); f.close(); sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf); os.unlink(f.name); w.run(300); return w
AF=['go aloft',60,'the strangers','go on deck',60,'put her about',900,'the spars',60]
CASES={'frigate-sailing':('frigate-36',['steer south east',600,'go aloft',300]),'frigate-aloft-tacking':('frigate-36',['go aloft',120,'go to the main top',60]),'frigate-mast-gone':('frigate-36',['steer south east',300,'cut away the mainmast',900]),'frigate-wreck-cleared':('frigate-36',['steer south east',300,'cut away the mainmast',900,'clear the wreck',5400]),'frigate-jury':('frigate-36',['steer south east',300,'cut away the mainmast',900,'clear the wreck',5400,'rig a jury mainmast',9000]),'frigate-foremast-gone':('frigate-36',['steer south east',300,'cut away the foremast',900]),'frigate-jury-stands':('frigate-36',['steer south east',300,'cut away the mainmast',900,'clear the wreck',5400,'rig a jury mainmast',13500]),'merchant-brig':('merchant-brig',['steer south east',600]),'cutter':('cutter',['steer south east',600]),'74':('seventy-four',['steer south east',600])}
if not hasattr(replay,'save_and_say'): replay.save_and_say=lambda w,f: replay.save_to_file(w,f)
def do(w,os_,quiet=False):
    for o in os_:
        if isinstance(o,int): w.run(o); continue
        e=w.submit(o); quiet or print('    ',w.clock.tick,'>',o,'->',e.kind,'|',e.text[:150])
def sig(w): return dict(tick=w.clock.tick,at=[round(w.position.lat_deg,9),round(w.position.lon_deg,9)],head=round(w.ship.dyn.heading,9),logs=[h for h in sorted((k,len(x.log),hashlib.sha1(str([(e.tick,e.kind,e.text) for e in x.log]).encode()).hexdigest()[:12]) for k,x in w.hulls.items())])
def given(ship):
    return {s.id:('top' if getattr(s,'top',None) else '')+('+channel' if getattr(s,'channel',None) else '') for s in ship.spec.spars if s.cls=='mast'}|{'walls':getattr(ship.spec.hull,'bulkheads_m',None),'now':{k:{a:(round(getattr(v,a),1) if isinstance(getattr(v,a),float) else str(getattr(v,a))) for a in ('wrecked','sent_down','jury') if hasattr(v,a)} for k,v in ship.spars.items() if v.cls=='mast' and 'top' not in k and 'royal' not in k}}
def drawn(w): return {k:hashlib.sha1(json.dumps(queries.ship_graph(h.ship),sort_keys=True,default=str).encode()).hexdigest()[:10] for k,h in sorted(w.hulls.items())}
if A[2]=='make':
    for n,(ship,os_) in CASES.items():
        if len(A)>4 and n not in A[4].split(','): continue
        try: w=sea(ship)
        except Exception as z: print('==',n,'no scene',str(z)[:160]); continue
        print('==',n); do(w,os_); print('    ',given(w.ship)); replay.save_and_say(w,O/(n+'.json')); a=sig(w); do(w,AF,False); json.dump(json.loads(json.dumps([a,sig(w)])),open(O/(n+'.truth'),'w')); print('    made',a['tick'],a['logs'],flush=True)
else:
    for f in sorted(O.glob('*.json')):
        if 'again' in f.name or not (O/(f.stem+'.truth')).exists(): continue
        T=json.load(open(O/(f.stem+'.truth'))); seen={}
        for road in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
            try:
                how=road
                if road=='checkpoint': w,r=replay.load_report(f,ship_factory); how=r.how; said=[str(x)[:420] for x in vars(r).values() if x and not isinstance(x,(int,bool))]
                else: w=replay.replay(json.load(open(f)),ship_factory,road=road); said=''
            except Exception as z: print('==',f.stem,road,'REFUSED',type(z).__name__,str(z)[:400],flush=True); continue
            j=lambda x: json.loads(json.dumps(sig(x))); s0=j(w)==T[0]; d=drawn(w); print('==',f.stem,'asked',road,'opened by',how,'| same at the save',s0,'' if s0 else (j(w),T[0]),'|',given(w.ship)); road=='checkpoint' and print('     said',said)
            for h in w.hulls.values(): h is not w.hulls.get('the ship') and print('      ',h.id,given(h.ship))
            do(w,AF,road!='checkpoint'); s1=j(w)==T[1]; print('     played on, same as where it was saved:',s1,'' if s1 else (j(w),T[1])); seen[road]=d
            if road=='checkpoint':
                g=O/(f.stem+'-again-'+os.path.basename(os.getcwd())+'.json'); replay.save_and_say(w,g); w.run(300); a=j(w)
                for r2 in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
                    try: x=replay.load_report(g,ship_factory)[0] if r2=='checkpoint' else replay.replay(json.load(open(g)),ship_factory,road=r2); x.run(w.clock.tick-x.clock.tick); print('     saved again, by',r2,'the same game',j(x)==a,flush=True)
                    except Exception as z: print('     saved again, by',r2,'REFUSED',type(z).__name__,str(z)[:300])
        print('     drawn alike by every road:',len({json.dumps(v) for v in seen.values()})==1,seen if len({json.dumps(v) for v in seen.values()})!=1 else '',flush=True)
