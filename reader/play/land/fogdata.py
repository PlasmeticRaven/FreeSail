"""The fight the fog hides (fogfight's and fight's): every value the page is served, every reading and every line's data, each minute she is hidden, searched for her name, her id, her true range and bearing, and whether she has struck. fogdata.py K anchor|sail|land"""
import sys,json,re,collections; exec(open(sys.argv[1]+'/scene.py').read().replace('seed=7','seed=3')); from freesail.world.geo import destination; from freesail.api import queries,sail_keys,readings as RD; C=sys.argv[2]
at=parse_position('50 09.1 N 5 02.2 W') if C=='anchor' else Position(49.60,-5.30); e=destination(at,0.0 if C=='anchor' else 150.0,(0.75 if C=='anchor' else 0.5)*185.2); P=lambda p: dict(lat_deg=round(p.lat_deg,6),lon_deg=round(p.lon_deg,6))
if C=='anchor': w=game(P(at),heading=270,ships=[dict(id='renard',description='brig-sloop',name='Renard',nation='france',position=P(e),lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='lie at an anchor and wait',colours='shown')],wind=(270,10),vis='a cable',orders=['let go the best bower'],cap=4); w.run(300)
else: w=game(P(at),heading=110,speed=5,ships=[dict(id='renard',description='brig-sloop',name='Renard',nation='france',position=P(e),course_deg=110,speed_kn=4,goal='bound for 49 20 N 4 00 W',intent='passage to 49 20 N 4 00 W',colours='shown')],vis='a cable',orders=['set plain sail'],cap=4)
v=w.vessels.get('renard'); [say(w,o) for o in ('beat to quarters','cast loose the guns')]; w.run(420 if C=='anchor' else 5); [say(w,o) for o in ('engage her on both sides','fire as they bear','small arms fire at will','veer to ninety fathoms' if C=='anchor' else 'steer 130')]
found=collections.Counter(); ex={}
def walk(x,path,tr):
    if isinstance(x,dict):
        for k,y in x.items(): hit(k,path+'.KEY',tr); walk(y,path+'.'+str(k),tr)
    elif isinstance(x,(list,tuple)): [walk(y,path+'[]',tr) for y in x]
    else: hit(x,path,tr)
def hit(x,path,tr):
    k=None
    if isinstance(x,str) and 'renard' in x.lower(): k='HER NAME OR ID'
    elif isinstance(x,float) and x>20 and abs(x-tr[0])<max(1,.004*tr[0]): k='her true range'
    elif isinstance(x,(int,float)) and not isinstance(x,bool) and 'range' in path and x>50: k='a range'
    elif isinstance(x,bool) and x and 'struck' in path: k='struck'
    if k: found[(k,path)]+=1; ex.setdefault((k,path),(w.clock.tick,str(x)[:120]))
hidden=0; n=len(w.log)
for k in range(60):
    w.run(60); new=w.log[n:] if isinstance(w.log,list) else list(w.log)[n:]; n=len(w.log)
    if 'whole' in str(has(w,v)): continue
    hidden+=1; hidden==3 and print('   PAGE lookout:',json.dumps(sail_keys.served(w,w.readings['in_sight']),default=str)[:700]); b,d=bearing_and_distance(w.position,v.position); tr=(d,b)
    if hidden%5==1:
        q=[(x.seen_as,round(x.distance_m),{a:getattr(x,a) for a in dir(x) if 'estim' in a or 'judg' in a}) for x in w.lookout.sightings if 'renard' in str(getattr(x.feature,'modern','')).lower() or 'Renard' in str(x.feature)]
        print('  ',w.clock.tick,'truth',round(d),'m',round(b),'| the enemy:',w.readings['enemy'].get('words') if w.readings['enemy'] else None,'| range',w.readings['range'],'| the lookout has of her:',str(q)[:260])
    snap=json.loads(json.dumps(sail_keys.served(w,queries.snapshot(w)),default=str)); walk(snap,'PAGE',tr)
    for x in new:
        y=json.loads(json.dumps(sail_keys.served(w,x.to_dict() if hasattr(x,'to_dict') else dict(kind=x.kind,text=x.text,data=x.data),x.tick),default=str)); walk(y.get('data'),f'LINE {x.kind} data',tr); walk(y.get('text'),f'LINE {x.kind} text',tr)
    for rid,r in RD.REGISTRY._rows.items():
        try: val=w.readings[rid]
        except Exception: continue
        walk(json.loads(json.dumps(val,default=str)),'READING '+rid,tr)
    if k%6==0:
        c=replay.trial_copy(w,raising=True)
        for o in ('the enemy','the range','the guns','the small arms','the strangers','the lookout','the action','the prizes','the captain','the bearing of the enemy','the damage','the butcher\'s bill','the marines'):
            t=c.submit(o); walk(t.text,'ANSWER '+o,tr); walk(json.loads(json.dumps(t.data,default=str)),'ANSWER DATA '+o,tr); k==18 and print('    ',o,'->',t.text[:200])
print('hidden for',hidden,'minutes; she has struck in truth',v.struck)
for k,c in sorted(found.items()): print('FOUND',k,c,'first',ex[k])
print('lines while hidden:'); [print('   ',x.tick,x.kind,x.text[:150],json.dumps(x.data,default=str)[:220]) for x in [x for x in w.log if x.kind.startswith(('action','hail'))][:30]]
print('ended well')
