"""A ship whose file is the player's own, saved by one tree; then the file is gone (or is another ship's), and the save is opened. Also a game with no frigate in it. gone-file.py K make|open DIR"""
import sys,os,shutil; A=sys.argv[:]; src=open(A[1]+'/rigs.py').read().split("if A[2]=='make'")[0]; exec(src)
mine=O/'mine.yaml'; AFTER=['go aloft',60,'go on deck',60,'put her about',600]
def alone(path):
    t=open(K_+'/road.yaml').read().replace('data/ships/frigate-36.yaml',str(path)); i=t.index('# The tender:'); k=t.index('\norders:'); t=t[:i]+t[k:]; t=t.replace('  - let go the best bower','  - set plain sail')
    f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); f.write(t); f.close(); sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf); os.unlink(f.name); w.run(300); return w
if A[2]=='make':
    for n,path in (('mine-frigate',mine),('cutter-alone','data/ships/cutter.yaml'),('frigate-alone','data/ships/frigate-36.yaml')):
        if path==mine: shutil.copy('data/ships/frigate-36.yaml',mine)
        w=alone(path); do(w,['steer south east',600],True); replay.save_and_say(w,O/(n+'.json')); a=sig(w); do(w,AFTER,True); json.dump([json.loads(json.dumps(x)) for x in (a,sig(w))],open(O/(n+'.truth'),'w')); print(n,a,w.ship.spec.source)
else:
    def op(n,tag):
        T=json.load(open(O/(n+'.truth')))
        for road in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
            try: 
                how=road
                if road=='checkpoint': w,r=replay.load_report(O/(n+'.json'),ship_factory); how=r.how+' '+str([x for x in vars(r).values() if isinstance(x,str) and 'could not' in x])[:260]
                else: w=replay.replay(json.load(open(O/(n+'.json'))),ship_factory,road=road)
            except Exception as z: print('==',n,tag,road,'REFUSED',type(z).__name__,str(z)[:260]); continue
            j=lambda x: json.loads(json.dumps(sig(x))); s=j(w)==T[0]; g=given(w.ship); g.pop('now'); do(w,AFTER,True); print('==',n,tag,road,'by',how,'same at the save',s,'played on the same',j(w)==T[1],g,flush=True)
            if road=='checkpoint':
                f=O/(n+'-'+tag.replace(' ','-')+'-again.json'); replay.save_and_say(w,f)
                try: x,r=replay.load_report(f,ship_factory); print('     saved again and opened',r.how,j(x)==j(w))
                except Exception as z: print('     saved again and opened: REFUSED',str(z)[:200])
    for n in ('cutter-alone','frigate-alone'): op(n,'as it was')
    op('mine-frigate','file there'); keep=mine.read_text(); mine.unlink(); op('mine-frigate','file gone')
    mine.write_text('not: [a ship'); op('mine-frigate','file spoilt'); shutil.copy('data/ships/seventy-four.yaml',mine); op('mine-frigate','file now a 74'); mine.write_text(keep)
