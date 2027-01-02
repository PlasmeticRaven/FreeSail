# err49.py TREE AGENT(fake|rules) [SITUATION]: a situation of the regatta sailed whole, its track each ten minutes and its lines
import sys,os,json,math,pathlib; S='SCRATCH'; t,a=sys.argv[1:3]; c=sys.argv[3] if len(sys.argv)>3 else 'errand'; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import tests.test_trials_144 as T; RG=T.RG
import freesail.core.world as WM
course=RG.load_course(next(p for p in T.SITUATIONS if p.stem==c)); track=[]
o=RG.course_world
def cw(*x,**k):
    w=o(*x,**k); w.log.subscribe(lambda e: track.append((e.tick,round(w.position.lat_deg,4),round(w.position.lon_deg,4))) if w.position and (not track or e.tick-track[-1][0]>=300) else None); return w
RG.course_world=cw
w,j=(RG.run_rules if a=='rules' else RG.run_fake)(course,say=lambda x:None); row=RG.score(course,w,j,a,label='x')
json.dump(dict(digest=w.log.digest()[:16],log=[[e.tick,e.kind,str(e.actor),e.text] for e in w.log],track=track,row={k:row.get(k) for k in('ended_by','ended_tick','measures')}),open(f'{S}/out54/{t}-{c}-{a}.json','w'),default=str); print(t,c,a,len(w.log),row.get('ended_by'),row.get('ended_tick'),row.get('measures'))
